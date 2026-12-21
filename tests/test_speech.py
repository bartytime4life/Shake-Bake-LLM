"""Synthetic PCM and executable fixtures; never records a microphone."""

import base64
import copy
from concurrent.futures import Future
import hashlib
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from shake_bake.contracts import Refusal
from shake_bake.gui import Controller, DEMO, WorkbenchServer
from shake_bake import speech
from test_text_prepare import CANDIDATE, LocalFixture, ORIGINAL


def request(pcm=b"\0\1" * 8000, identifier="a" * 32):
    return {"request_id": identifier, "audio": {"format": "pcm_s16le", "sample_rate": 16000,
            "channels": 1, "pcm_base64": base64.b64encode(pcm).decode("ascii")}}


class SpeechTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.executable, self.model = self.root / "whisper-cli", self.root / "ggml-synthetic.bin"
        self.model.write_bytes(b"synthetic local weights")
        self.write_executable("print('  Keep exactly 3 examples. 世界  ')")

    def write_executable(self, body):
        self.executable.write_text("#!/usr/bin/python3\n" + body + "\n", encoding="utf-8")
        self.executable.chmod(0o700)

    def backend(self, **kwargs):
        return speech.SpeechBackend(self.executable, self.model, **kwargs)

    def session(self):
        session = speech.SpeechSession(self.backend(), self.root)
        self.addCleanup(session.close)
        return session

    def wait(self, session, identifier):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            result = session.get(identifier)
            if result["state"] not in speech.ACTIVE:
                self.assertTrue(result["audio_discarded"])
                return result
            time.sleep(.01)
        self.fail("synthetic speech worker did not finish")

    def test_strict_pcm_contract_refuses_before_launch(self):
        self.assertEqual(speech.decode_request(request())[1], b"\0\1" * 8000)
        for mutation in (lambda p: p.update(command="echo unsafe"),
                         lambda p: p.update(request_id="other"),
                         lambda p: p["audio"].update(sample_rate=True),
                         lambda p: p["audio"].update(channels=2),
                         lambda p: p["audio"].update(pcm_base64="?"),
                         lambda p: p["audio"].update(path="/tmp/private.wav")):
            bad = request(); mutation(bad)
            with self.assertRaises(Refusal):
                speech.decode_request(bad)
        for pcm in (b"\0" * 7998, b"\0" * 8001, b"\0" * (speech.MAX_PCM_BYTES + 2)):
            with self.assertRaises(Refusal):
                speech.decode_request(request(pcm))
        maximum = request(b"\0" * speech.MAX_PCM_BYTES)
        self.assertLess(len(json.dumps(maximum).encode()), speech.MAX_REQUEST_BYTES)
        self.assertEqual(len(speech.decode_request(maximum)[1]), speech.MAX_PCM_BYTES)

    def test_config_requires_owner_absolute_files_outside_source(self):
        with self.assertRaisesRegex(Refusal, "speech_absolute_paths_required"):
            speech.SpeechBackend("whisper-cli", self.model)
        with self.assertRaisesRegex(Refusal, "speech_backend_inside_source"):
            self.backend(roots=[self.root])
        with self.assertRaises(Refusal):
            speech.SpeechBackend(self.root, self.model)
        self.executable.chmod(0o600)
        with self.assertRaises(Refusal):
            self.backend()

    def test_real_child_has_fixed_arguments_sanitized_environment_and_exact_pcm(self):
        self.write_executable("""import sys,os,wave,json,hashlib
args=sys.argv[1:]
with wave.open(args[args.index('-f')+1],'rb') as audio:
 data=audio.readframes(audio.getnframes())
 result={'params':list(audio.getparams()),'pcm_sha256':hashlib.sha256(data).hexdigest()}
result.update(args=args,environment=sorted(os.environ),cwd=os.getcwd())
print(json.dumps(result))""")
        session = self.session()
        with patch.dict(os.environ, {"SHAKE_BAKE_TEST_SECRET": "never-in-child"}):
            identifier = session.start(request())["task_id"]
            result = self.wait(session, identifier)
        self.assertEqual(result["state"], "DONE")
        decoded = json.loads(result["transcript"])
        self.assertEqual(decoded["params"][:3], [1, 2, 16000])
        self.assertEqual(decoded["pcm_sha256"], hashlib.sha256(b"\0\1" * 8000).hexdigest())
        self.assertTrue(decoded["args"][1].startswith("/proc/self/fd/"))
        self.assertEqual(decoded["args"][4:], ["-nt", "-np", "-ng", "-l", "en", "-t", "4"])
        self.assertNotIn("SHAKE_BAKE_TEST_SECRET", decoded["environment"])
        self.assertNotIn("PYTHONPATH", decoded["environment"])
        self.assertEqual(decoded["cwd"], str(self.root))
        self.assertEqual(result["receipt"]["model_sha256"], hashlib.sha256(self.model.read_bytes()).hexdigest())
        self.assertEqual(result["receipt"]["qualification"], "unqualified")
        self.assertEqual(result["receipt"]["duration_ms"], 500)
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ["ggml-synthetic.bin", "whisper-cli"])

    def test_retained_request_ids_deduplicate_and_conflicts_refuse(self):
        session = self.session()
        first = session.start(request())
        self.assertEqual(session.start(request())["task_id"], first["task_id"])
        result = self.wait(session, first["task_id"])
        self.assertEqual(result["transcript"], "  Keep exactly 3 examples. 世界  \n")
        self.assertEqual(session.start(request())["task_id"], first["task_id"])
        with self.assertRaisesRegex(Refusal, "voice_request_id_conflict"):
            session.start(request(b"\0\2" * 8000))
        self.assertNotIn("audio", vars(session.jobs[first["task_id"]]))

    def test_parent_exit_stops_owned_speech_process(self):
        marker = self.root / "owned-child.pid"
        self.write_executable(f"import os,time\nopen({str(marker)!r},'w').write(str(os.getpid()))\ntime.sleep(20)")
        code = f"""import time
from pathlib import Path
from shake_bake.speech import SpeechBackend,SpeechSession
session=SpeechSession(SpeechBackend({str(self.executable)!r},{str(self.model)!r}),Path({str(self.root)!r}))
session.start({request()!r})
time.sleep(20)
"""
        parent = subprocess.Popen([sys.executable, "-B", "-P", "-c", code], stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=self.root,
            env={**os.environ, "PYTHONPATH": str(Path(speech.__file__).resolve().parents[1])})
        try:
            deadline = time.monotonic() + 3
            while not marker.exists() and time.monotonic() < deadline:
                time.sleep(.01)
            self.assertTrue(marker.exists())
            child = int(marker.read_text()); parent.kill(); parent.wait(timeout=2)
            status = Path(f"/proc/{child}/stat")
            def child_running():
                try:
                    return status.read_text().split()[2] != "Z"
                except (FileNotFoundError, ProcessLookupError):
                    # Exit/reaping can remove procfs between lookup and read.
                    return False
            deadline = time.monotonic() + 2
            while child_running() and time.monotonic() < deadline:
                time.sleep(.01)
            self.assertFalse(child_running())
        finally:
            if parent.poll() is None:
                parent.kill(); parent.wait(timeout=2)

    def test_owner_thread_releases_previous_audio_request_while_idle(self):
        controller = self.controller()
        controller.call("voice_start", request())
        frame = sys._current_frames()[controller._thread.ident]
        while frame is not None and frame.f_code.co_name != "_run":
            frame = frame.f_back
        self.assertIsNotNone(frame)
        self.assertIsNone(frame.f_locals.get("payload"))
        self.assertIsNone(frame.f_locals.get("item"))

    def test_cancelled_queued_audio_request_is_released_without_execution(self):
        controller = self.controller(); future = Future(); future.cancel()
        controller._queue.put((future, "voice_start", request()))
        deadline = time.monotonic() + 1
        while not controller._queue.empty() and time.monotonic() < deadline:
            time.sleep(.01)
        frame = sys._current_frames()[controller._thread.ident]
        while frame is not None and frame.f_code.co_name != "_run":
            frame = frame.f_back
        self.assertIsNotNone(frame)
        self.assertIsNone(frame.f_locals.get("payload"))
        self.assertIsNone(frame.f_locals.get("item"))
        self.assertEqual(controller._speech.state()["recent"], [])

    def test_identity_drift_refuses_without_running_changed_backend(self):
        session = self.session()
        self.model.write_bytes(b"replaced weights")
        result = self.wait(session, session.start(request())["task_id"])
        self.assertEqual((result["state"], result["code"]), ("ERROR", "speech_backend_changed"))
        self.assertNotIn("transcript", result)

    def test_identity_changed_during_run_discards_transcript(self):
        self.write_executable("import os,sys,time\nos.write(1,b'Untrusted changed output')\ntime.sleep(.3)")
        session = self.session()
        identifier = session.start(request())["task_id"]
        time.sleep(.15); self.model.write_bytes(b"changed during inference")
        result = self.wait(session, identifier)
        self.assertEqual(result["code"], "speech_backend_changed")
        self.assertNotIn("transcript", result)

    def test_cancel_reaps_process_and_discards_audio_and_transcript(self):
        marker = self.root / "synthetic.pid"
        self.write_executable(f"import os,time\nopen({str(marker)!r},'w').write(str(os.getpid()))\ntime.sleep(20)")
        session = self.session(); identifier = session.start(request())["task_id"]
        deadline = time.monotonic() + 2
        while not marker.exists() and time.monotonic() < deadline:
            time.sleep(.01)
        self.assertTrue(marker.exists())
        pid = int(marker.read_text())
        self.assertEqual(session.discard(identifier)["state"], "CANCELLING")
        result = self.wait(session, identifier)
        self.assertEqual(result["state"], "DISCARDED")
        self.assertNotIn("transcript", result)
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)

    def test_supervisor_enforces_deadline_without_browser_polling(self):
        self.write_executable("import time\ntime.sleep(20)")
        session = self.session()
        with patch.object(speech, "DEADLINE_SECONDS", .1):
            identifier = session.start(request())["task_id"]
            time.sleep(.5)
            result = session.get(identifier)
        self.assertEqual((result["state"], result["code"]), ("TIMED_OUT", "speech_timeout"))
        self.assertTrue(result["audio_discarded"])

    def test_invalid_empty_control_utf8_and_output_flood_are_not_transcripts(self):
        for body in ("print('   ')", "import os\nos.write(1,b'bad\\x00text')",
                     "import os\nos.write(1,b'\\xff')", "print('x'*7000)", "print('x'*200000)"):
            with self.subTest(body=body):
                self.write_executable(body); session = self.session()
                result = self.wait(session, session.start(request())["task_id"])
                self.assertEqual(result["state"], "ERROR")
                self.assertNotIn("transcript", result)

    def test_expiry_runs_without_polling_and_discard_clears_completed_text(self):
        session = self.session(); identifier = session.start(request())["task_id"]
        self.assertEqual(self.wait(session, identifier)["state"], "DONE")
        self.assertNotIn("transcript", session.discard(identifier))
        active = session.start(request(identifier="b" * 32))["task_id"]
        with session.lock:
            session.jobs[identifier].completed -= speech.RETENTION_SECONDS + 1
            session.pause()  # Discard also purges the expired earlier handle.
        self.assertEqual(self.wait(session, active)["state"], "DISCARDED")
        self.assertNotIn(identifier, session.jobs)
        with session.lock:
            session.jobs[active].completed -= speech.RETENTION_SECONDS + 1
        time.sleep(1.1)
        self.assertEqual(session.jobs, {})

    def controller(self, **kwargs):
        controller = Controller({"starter-demo": DEMO}, speech_executable=self.executable, speech_model=self.model,
                                allow_trials=True, **kwargs)
        self.addCleanup(controller.close)
        return controller

    def test_missing_backend_and_pause_are_actionable_and_do_not_launch(self):
        controller = Controller({"starter-demo": DEMO})
        self.addCleanup(controller.close)
        self.assertIsNone(controller.call("voice_state")["backend"])
        with self.assertRaisesRegex(Refusal, "speech_backend_not_configured"):
            controller.call("voice_start", request())
        configured = self.controller()
        configured.call("settings", {"enabled": False})
        with self.assertRaisesRegex(Refusal, "local_ai_disabled"):
            configured.call("voice_start", request())
        with self.assertRaisesRegex(Refusal, "speech_configuration_pair_required"):
            Controller({"starter-demo": DEMO}, speech_executable=self.executable)

    def test_voice_blocks_text_source_shared_and_failure_checks_and_pause_cancels(self):
        self.write_executable("import time\ntime.sleep(20)")
        controller = self.controller()
        identifier = controller.call("voice_start", request())["task_id"]
        source = {"project_id": "starter-demo", "task_kind": "code", "task": "Find the greeting"}
        for operation, payload in (("start", source), ("text_start", {"request_id": "b"*32, "input": ORIGINAL, "candidate": CANDIDATE}),
                ("adapter", {"method": "start_task", "arguments": source, "projects": ("starter-demo",)}),
                ("troubleshoot", {"project_id": "starter-demo", "command": "python app.py", "error_output": "Error"})):
            with self.subTest(operation=operation), self.assertRaisesRegex(Refusal, "helper_busy"):
                controller.call(operation, payload)
        controller.call("settings", {"enabled": False})
        self.assertEqual(self.wait(controller._speech, identifier)["state"], "DISCARDED")
        controller.call("settings", {"enabled": True})
        self.assertTrue(controller.call("start", source)["task_id"])

    def test_active_text_blocks_voice_then_voice_works_after_cancellation(self):
        fixture = LocalFixture(); self.addCleanup(fixture.close); fixture.release.clear()
        controller = self.controller(port=fixture.port)
        identifier = controller.call("text_start", {"request_id": "b"*32, "input": ORIGINAL, "candidate": CANDIDATE})["task_id"]
        self.assertTrue(fixture.entered.wait(3))
        with self.assertRaisesRegex(Refusal, "helper_busy"):
            controller.call("voice_start", request())
        controller.call("text_cancel", identifier)
        identifier = controller.call("voice_start", request())["task_id"]
        self.assertEqual(self.wait(controller._speech, identifier)["state"], "DONE")

    def test_http_reuses_cookie_origin_csrf_and_only_voice_has_audio_body_budget(self):
        controller = self.controller()
        server = WorkbenchServer(("127.0.0.1", 0), controller)
        thread = threading.Thread(target=lambda: server.serve_forever(poll_interval=.01), daemon=True); thread.start()
        self.addCleanup(thread.join, 2); self.addCleanup(server.server_close); self.addCleanup(server.shutdown)
        connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=3)
        self.addCleanup(connection.close)
        def send(method, path, payload=None, headers=None, *, headers_only=False):
            body = json.dumps(payload) if payload is not None else None
            if headers_only:
                # An oversized length is refused before reading the body. Do not
                # race that early close by eagerly sending a large test payload.
                connection.putrequest(method, path)
                for name, value in (headers or {}).items():
                    connection.putheader(name, value)
                connection.putheader("Content-Length", str(len(body.encode("utf-8"))))
                connection.endheaders()
            else:
                connection.request(method, path, body, headers or {})
            response = connection.getresponse(); return response.status, response, response.read()
        status, response, _ = send("GET", "/platform")
        self.assertEqual(status, 200)
        cookie = response.getheader("Set-Cookie").split(";")[0]
        auth = {"Cookie": cookie, "Origin": f"http://127.0.0.1:{server.server_port}",
                "Content-Type": "application/json", "X-SB-CSRF": server.csrf_token}
        self.assertIn("microphone=(self)", response.getheader("Permissions-Policy"))
        self.assertEqual(send("POST", "/api/voice/tasks", request())[0], 403)
        self.assertEqual(send("POST", "/api/voice/tasks", request(), {**auth, "Origin": "https://example.invalid"})[0], 403)
        status, _, raw = send("POST", "/api/text/tasks", request(b"\0\1"*200000), auth, headers_only=True)
        self.assertEqual(status, 400)
        self.assertEqual(json.loads(raw)["error"], "request_size")
        status, _, raw = send("POST", "/api/voice/tasks", request(b"\0\1"*200000), auth)
        self.assertEqual(status, 202, raw)
        identifier = json.loads(raw)["task_id"]
        result = self.wait(controller._speech, identifier)
        self.assertEqual(result["state"], "DONE")
        self.assertEqual(send("GET", f"/api/voice/tasks/{identifier}", headers=auth)[0], 200)
        self.assertNotIn(b"transcript", send("POST", f"/api/voice/tasks/{identifier}/discard", {}, auth)[2])
        for path in ("/voice.js", "/voice-worklet.js"):
            self.assertEqual(send("GET", path)[0], 200)


if __name__ == "__main__":
    unittest.main()
