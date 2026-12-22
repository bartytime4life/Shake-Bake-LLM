"""Optional Linux observations and explicit private benchmark history."""
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import stat
import subprocess

from .contracts import Refusal


def canonical(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(record):
    return hashlib.sha256(canonical(record).encode()).hexdigest()


def observe():
    """Host totals and GPU 0, never attributed to a specific process."""
    point = dict(ram=None, vram=None, utilization=None, temperature=None)
    try:
        fields = {}
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith(("MemTotal:", "MemAvailable:")):
                fields[line.split(":")[0]] = int(line.split()[1])
        used = fields["MemTotal"] - fields["MemAvailable"]
        if used >= 0:
            point["ram"] = used // 1024
    except (OSError, ValueError, KeyError, IndexError):
        pass
    try:
        raw = subprocess.check_output([
            "/usr/bin/nvidia-smi", "--id=0",
            "--query-gpu=memory.used,utilization.gpu,temperature.gpu",
            "--format=csv,noheader,nounits"], timeout=1.5, text=True,
            stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
        values = raw.strip().split(",")
        if len(values) == 3:
            for key, value, maximum in zip(("vram", "utilization", "temperature"),
                                           values, (1000000, 100, 200)):
                if value.strip().isdigit() and 0 <= int(value) <= maximum:
                    point[key] = int(value)
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    return point


def archive(directory, record=None):
    """Read recent verified rows or store exactly one server-owned receipt."""
    if directory is None:
        raise Refusal("history_disabled")
    path = Path(directory) / "engine-runs.sqlite3"
    try:
        parent = path.parent.lstat()
        if not stat.S_ISDIR(parent.st_mode) or stat.S_IMODE(parent.st_mode) != 0o700 or parent.st_uid != os.getuid():
            raise Refusal("private_directory_required")
        try:
            fd = os.open(path, os.O_NOFOLLOW | os.O_NONBLOCK | os.O_RDWR |
                         (os.O_CREAT if record is not None else 0), 0o600)
        except FileNotFoundError:
            if record is None:
                return []
            raise
        try:
            info = os.fstat(fd)
            if (not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600
                    or info.st_uid != os.getuid() or info.st_nlink != 1):
                raise Refusal("private_history_required")
        finally:
            os.close(fd)
        uri = path.absolute().as_uri() + ("?mode=ro" if record is None else "?mode=rw")
        with closing(sqlite3.connect(uri, uri=True, timeout=2)) as db, db:
            db.execute("PRAGMA trusted_schema=OFF")
            db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 262144)
            if record is not None:
                payload = dict(record)
                key = payload.pop("sha256")
                if payload["running"] or digest(payload) != key:
                    raise Refusal("invalid_receipt")
                db.execute("CREATE TABLE IF NOT EXISTS runs(sha TEXT PRIMARY KEY, body TEXT NOT NULL)")
                db.execute("INSERT OR IGNORE INTO runs VALUES (?,?)", (key, canonical(payload)))
                if db.execute("SELECT body FROM runs WHERE sha=?", (key,)).fetchone() != (canonical(payload),):
                    raise Refusal("history_mismatch")
                return {"saved": key}
            records = []
            for key, body in db.execute("SELECT sha,body FROM runs ORDER BY rowid DESC LIMIT 25"):
                data = json.loads(body)
                if not isinstance(data, dict) or digest(data) != key:
                    raise Refusal("history_mismatch")
                records.append(dict(data, sha256=key))
            return records
    except (OSError, sqlite3.Error, ValueError, TypeError, KeyError) as error:
        if isinstance(error, Refusal):
            raise
        raise Refusal("history_unavailable") from None
