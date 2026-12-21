"""Explicitly configured, bounded local whisper.cpp transcription on Linux.

No discovery, model download, network transport, shell, or audio history.
Only configure trusted executable/model files; this is not an executable sandbox.
"""

import base64
import binascii
from dataclasses import dataclass, field
import hashlib
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import wave

from .contracts import Refusal

SAMPLE_RATE = 16000
MAX_SECONDS = 120
MAX_PCM_BYTES = SAMPLE_RATE * 2 * MAX_SECONDS
MAX_REQUEST_BYTES = (MAX_PCM_BYTES // 3 + 1) * 4 + 256
MAX_OUTPUT_BYTES = 65536
DEADLINE_SECONDS = 180
RETENTION_SECONDS = 300
ACTIVE = frozenset({"RUNNING", "CANCELLING"})


def _identity(fd):
    info = os.fstat(fd)
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _digest(fd, stop=None, deadline=None):
    os.lseek(fd, 0, os.SEEK_SET)
    digest = hashlib.sha256()
    while True:
        if stop is not None and stop.is_set():
            raise Refusal("speech_cancelled")
        if deadline is not None and time.monotonic() >= deadline:
            raise Refusal("speech_timeout")
        chunk = os.read(fd, 1024 * 1024)
        if not chunk:
            break
        digest.update(chunk)
    os.lseek(fd, 0, os.SEEK_SET)
    return digest.hexdigest()


class SpeechBackend:
    def __init__(self, executable, model, *, roots=()):
        self.paths = []
        self.pins = []
        for index, value in enumerate((executable, model)):
            path = Path(value).expanduser()
            try:
                if not path.is_absolute():
                    raise Refusal("speech_absolute_paths_required")
                path = path.resolve(strict=True)
                if any(path == root or root in path.parents for root in roots):
                    raise Refusal("speech_backend_inside_source")
                fd = self._open(path, index)
                try:
                    before = _identity(fd)
                    digest = _digest(fd)
                    if before != _identity(fd):
                        raise Refusal("speech_backend_changed")
                finally:
                    os.close(fd)
            except Refusal:
                raise
            except (OSError, RuntimeError, ValueError):
                raise Refusal("speech_backend_unavailable") from None
            self.paths.append(path)
            self.pins.append((before, digest))

    @staticmethod
    def _open(path, index):
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        info = os.fstat(fd)
        maximum = (256 if index == 0 else 2048) * 1024 * 1024
        if (not stat.S_ISREG(info.st_mode) or info.st_mode & (stat.S_ISUID | stat.S_ISGID) or not 0 < info.st_size <= maximum
                or (index == 0 and not os.access(path, os.X_OK))):
            os.close(fd)
            raise Refusal("speech_backend_unavailable")
        return fd

    def open_pinned(self, stop=None, deadline=None):
        descriptors = []
        try:
            for index, (path, pin) in enumerate(zip(self.paths, self.pins)):
                fd = self._open(path, index)
                descriptors.append(fd)
                if _identity(fd) != pin[0] or _digest(fd, stop, deadline) != pin[1] or _identity(fd) != pin[0]:
                    raise Refusal("speech_backend_changed")
            return descriptors
        except Exception as error:
            for fd in descriptors:
                os.close(fd)
            if isinstance(error, Refusal) and error.code in ("speech_cancelled", "speech_timeout"):
                raise
            raise Refusal("speech_backend_changed") from None

    def verify(self, descriptors, stop=None, deadline=None):
        for fd, pin in zip(descriptors, self.pins):
            if _identity(fd) != pin[0] or _digest(fd, stop, deadline) != pin[1] or _identity(fd) != pin[0]:
                raise Refusal("speech_backend_changed")

    def receipt(self):
        return {"backend": "whisper.cpp/whisper-cli", "executable": self.paths[0].name,
                "executable_sha256": self.pins[0][1], "model": self.paths[1].name,
                "model_sha256": self.pins[1][1], "language": "en", "cpu_only": True,
                "threads": 4, "sample_rate": SAMPLE_RATE, "channels": 1,
                "format": "pcm_s16le", "deadline_seconds": DEADLINE_SECONDS,
                "qualification": "unqualified", "interpretation": "unverified"}


def decode_request(payload):
    if (not isinstance(payload, dict) or set(payload) != {"request_id", "audio"}
            or not isinstance(payload["request_id"], str)
            or not re.fullmatch(r"[a-f0-9]{32}", payload["request_id"])):
        raise Refusal("invalid_voice_request")
    audio = payload["audio"]
    if (not isinstance(audio, dict) or set(audio) != {"format", "sample_rate", "channels", "pcm_base64"}
            or audio["format"] != "pcm_s16le" or type(audio["sample_rate"]) is not int
            or audio["sample_rate"] != SAMPLE_RATE or type(audio["channels"]) is not int
            or audio["channels"] != 1 or not isinstance(audio["pcm_base64"], str)
            or len(audio["pcm_base64"]) > (MAX_PCM_BYTES // 3 + 1) * 4):
        raise Refusal("invalid_voice_audio")
    try:
        pcm = base64.b64decode(audio["pcm_base64"], validate=True)
    except (ValueError, binascii.Error):
        raise Refusal("invalid_voice_audio") from None
    if not 8000 <= len(pcm) <= MAX_PCM_BYTES or len(pcm) % 2:
        raise Refusal("voice_duration_limit")
    return payload["request_id"], pcm


@dataclass
class _VoiceJob:
    identifier: str
    request_id: str
    input_sha256: str
    created: float
    state: str = "RUNNING"
    completed: float | None = None
    audio_discarded: bool = False
    discarded: bool = False
    result: dict | None = None
    code: str | None = None
    stop: threading.Event = field(default_factory=threading.Event)
    thread: threading.Thread | None = None


class SpeechSession:
    """Owner controller serializes starts; worker and sweeper guarantee cleanup."""

    def __init__(self, backend, scratch):
        self.backend, self.scratch = backend, scratch
        self.jobs = {}
        self.lock = threading.RLock()
        self.closed = threading.Event()
        self.sweeper = threading.Thread(target=self._sweep, daemon=True, name="shake-bake-speech-retention")
        self.sweeper.start()

    def _purge(self):
        for identifier, job in list(self.jobs.items()):
            if job.completed is not None and time.monotonic() - job.completed >= RETENTION_SECONDS:
                del self.jobs[identifier]

    def _sweep(self):
        while not self.closed.wait(1):
            with self.lock:
                self._purge()

    def busy(self):
        with self.lock:
            return any(job.state in ACTIVE for job in self.jobs.values())

    def state(self):
        with self.lock:
            self._purge()
            return {"backend": self.backend.receipt() if self.backend else None,
                    "max_seconds": MAX_SECONDS, "retention_seconds": RETENTION_SECONDS,
                    "recent": [{"task_id": job.identifier, "request_id": job.request_id,
                                "state": job.state} for job in self.jobs.values()]}

    def start(self, payload):
        request_id, pcm = decode_request(payload)
        digest = hashlib.sha256(pcm).hexdigest()
        with self.lock:
            self._purge()
            if self.closed.is_set():
                raise Refusal("workbench_closed")
            if self.backend is None:
                raise Refusal("speech_backend_not_configured")
            for job in self.jobs.values():
                if job.request_id == request_id:
                    if job.input_sha256 != digest:
                        raise Refusal("voice_request_id_conflict")
                    return {"task_id": job.identifier, "state": job.state}
            if self.busy():
                raise Refusal("helper_busy")
            while len(self.jobs) >= 8:
                del self.jobs[next(iter(self.jobs))]
            job = _VoiceJob(uuid.uuid4().hex, request_id, digest, time.monotonic())
            self.jobs[job.identifier] = job
            job.thread = threading.Thread(target=self._work, args=(job, pcm), daemon=True, name="shake-bake-transcribe")
            job.thread.start()
            return {"task_id": job.identifier, "state": job.state}

    @staticmethod
    def _terminate(process):
        if process is None:
            return
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        # Keep the service busy until the OS confirms exit. A timeout here must
        # never become a false audio-deletion confirmation.
        process.wait()

    def _work(self, job, pcm):
        streams, descriptors, process = [], [], None
        outcome, result, code = "ERROR", None, "speech_failed"
        try:
            deadline = job.created + DEADLINE_SECONDS
            descriptors = self.backend.open_pinned(job.stop, deadline)
            for _ in range(3):
                streams.append(tempfile.TemporaryFile(dir=self.scratch))
            with wave.open(streams[0], "wb") as audio:
                audio.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
                audio.writeframes(pcm)
            duration_ms = len(pcm) * 1000 // (SAMPLE_RATE * 2)
            pcm = None
            streams[0].flush(); streams[0].seek(0)
            if job.stop.is_set():
                raise Refusal("speech_cancelled")
            environment = {"PYTHONPATH": str(Path(__file__).resolve().parents[1]),
                           "PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
            process = subprocess.Popen([sys.executable, "-B", "-P", "-S", "-m", "shake_bake.speech_runner",
                str(os.getpid()), str(descriptors[0]), str(descriptors[1]), str(streams[0].fileno())],
                stdin=subprocess.DEVNULL, stdout=streams[1], stderr=streams[2], env=environment,
                cwd=self.scratch, close_fds=True, pass_fds=(*descriptors, streams[0].fileno()), start_new_session=True)
            while process.poll() is None:
                if job.stop.wait(.05):
                    raise Refusal("speech_cancelled")
                if time.monotonic() >= deadline:
                    outcome = "TIMED_OUT"
                    raise Refusal("speech_timeout")
            if job.stop.is_set():
                raise Refusal("speech_cancelled")
            if process.returncode != 0:
                if process.returncode == -signal.SIGALRM:
                    outcome = "TIMED_OUT"
                    raise Refusal("speech_timeout")
                raise Refusal("speech_failed")
            self.backend.verify(descriptors, job.stop, deadline)
            streams[1].seek(0)
            raw = streams[1].read(MAX_OUTPUT_BYTES + 1)
            transcript = raw.decode("utf-8")
            if (not transcript.strip() or len(raw) >= MAX_OUTPUT_BYTES or len(transcript.encode("utf-8")) > 6000
                    or any(ord(char) < 32 and char not in "\r\n\t" for char in transcript)):
                raise Refusal("speech_invalid_transcript")
            result = {"transcript": transcript, "receipt": {**self.backend.receipt(), "duration_ms": duration_ms,
                      "elapsed_ms": round((time.monotonic() - job.created) * 1000)}}
            outcome, code = "DONE", None
        except Refusal as error:
            code = error.code
            if code == "speech_timeout":
                outcome = "TIMED_OUT"
        except (OSError, UnicodeError, subprocess.SubprocessError, wave.Error):
            code = "speech_failed"
        finally:
            try:
                with self.lock:
                    if process is not None and process.poll() is None:
                        job.state = "CANCELLING"
                self._terminate(process)
            finally:
                pcm = None
                for stream in streams:
                    stream.close()
                for fd in descriptors:
                    os.close(fd)
                with self.lock:
                    cancelled = job.stop.is_set() or job.discarded
                    job.state = "DISCARDED" if cancelled else outcome
                    job.result = None if cancelled else result
                    job.code = "speech_cancelled" if cancelled else code
                    job.audio_discarded = True
                    job.completed = time.monotonic()

    def _lookup(self, identifier):
        self._purge()
        if not isinstance(identifier, str) or identifier not in self.jobs:
            raise Refusal("unknown_or_expired_task")
        return self.jobs[identifier]

    def get(self, identifier):
        with self.lock:
            job = self._lookup(identifier)
            return {"task_id": job.identifier, "state": job.state, "code": job.code,
                    "audio_discarded": job.audio_discarded, **(job.result or {})}

    def discard(self, identifier):
        with self.lock:
            job = self._lookup(identifier)
            job.discarded, job.result = True, None
            job.stop.set()
            job.state = "CANCELLING" if job.state in ACTIVE else "DISCARDED"
            return self.get(identifier)

    def pause(self):
        with self.lock:
            for identifier, job in list(self.jobs.items()):
                if job.state in ACTIVE:
                    self.discard(identifier)

    def close(self):
        self.closed.set()
        self.pause()
        for job in list(self.jobs.values()):
            job.thread.join(timeout=2)
        self.sweeper.join(timeout=2)
        with self.lock:
            self.jobs.clear()
