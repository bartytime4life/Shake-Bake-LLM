"""Private, offline teaching records. Stored/model text never executes or approves itself."""

from contextlib import nullcontext
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import secrets
import sqlite3
import stat

from .contracts import Refusal
from .text_prepare import input_identity, validate_input

FORMAT = "shake_bake_teaching_v1"
MAX_RECORD_BYTES = 262144
MAX_EXPORT_BYTES = 2097152
TABLES = {
    "meta": "CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)",
    "revisions": "CREATE TABLE revisions (id TEXT PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('case','preset')), family TEXT NOT NULL, revision INTEGER NOT NULL, parent TEXT REFERENCES revisions(id), payload TEXT NOT NULL, sha256 TEXT NOT NULL, origin TEXT NOT NULL, created TEXT NOT NULL, UNIQUE(family,revision))",
    "attempts": "CREATE TABLE attempts (id TEXT PRIMARY KEY, attempt_key TEXT NOT NULL UNIQUE, case_id TEXT NOT NULL REFERENCES revisions(id) ON DELETE CASCADE, preset_id TEXT NOT NULL REFERENCES revisions(id), payload TEXT NOT NULL, sha256 TEXT NOT NULL, origin TEXT NOT NULL, created TEXT NOT NULL)",
    "observations": "CREATE TABLE observations (id TEXT PRIMARY KEY, attempt_id TEXT NOT NULL REFERENCES attempts(id) ON DELETE CASCADE, payload TEXT NOT NULL, sha256 TEXT NOT NULL, origin TEXT NOT NULL, created TEXT NOT NULL)",
    "contributions": "CREATE TABLE contributions (id TEXT PRIMARY KEY, target_id TEXT NOT NULL REFERENCES revisions(id) ON DELETE CASCADE, payload TEXT NOT NULL, sha256 TEXT NOT NULL, origin TEXT NOT NULL, created TEXT NOT NULL)",
    "citations": "CREATE TABLE citations (contribution_id TEXT NOT NULL REFERENCES contributions(id) ON DELETE CASCADE, attempt_id TEXT NOT NULL REFERENCES attempts(id) ON DELETE CASCADE, PRIMARY KEY(contribution_id,attempt_id))",
    "decisions": "CREATE TABLE decisions (id TEXT PRIMARY KEY, contribution_id TEXT NOT NULL UNIQUE REFERENCES contributions(id) ON DELETE CASCADE, decision TEXT NOT NULL CHECK(decision IN ('accept','reject')), reviewer TEXT NOT NULL, reason TEXT NOT NULL, revision_id TEXT REFERENCES revisions(id) ON DELETE CASCADE, created TEXT NOT NULL)",
}


def _text(value, maximum=1000, empty=False):
    if not isinstance(value, str) or (not empty and not value.strip()) or len(value) > maximum:
        raise Refusal("lab_invalid_record")
    return value


def _keys(value, required):
    if not isinstance(value, dict) or set(value) != set(required):
        raise Refusal("lab_invalid_record")


def _json(value, limit=MAX_RECORD_BYTES, depth_limit=16):
    def walk(item, depth=0):
        if depth > depth_limit:
            raise Refusal("lab_invalid_record")
        if isinstance(item, dict):
            if any(not isinstance(key, str) for key in item):
                raise Refusal("lab_invalid_record")
            for child in item.values():
                walk(child, depth + 1)
        elif isinstance(item, list):
            for child in item:
                walk(child, depth + 1)
        elif item is not None and type(item) not in (str, int, float, bool):
            raise Refusal("lab_invalid_record")
    try:
        walk(value)
        raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        if len(raw.encode("utf-8")) > limit:
            raise Refusal("lab_record_too_large")
        return raw
    except Refusal:
        raise
    except (ValueError, TypeError, UnicodeEncodeError, RecursionError):
        raise Refusal("lab_invalid_record") from None


def _origin(value):
    _keys(value, ("kind", "name"))
    if value["kind"] not in ("human", "model", "import"):
        raise Refusal("lab_invalid_record")
    _text(value["name"], 256)
    return _json(value, 2048)


def _identifier(value):
    if not isinstance(value, str) or not re.fullmatch("[a-f0-9]{32}", value):
        raise Refusal("lab_invalid_identifier")
    return value


def _digest(value):
    if not isinstance(value, str) or not re.fullmatch("[a-f0-9]{64}", value):
        raise Refusal("lab_invalid_record")


def _revision(kind, payload):
    if kind == "case":
        _keys(payload, ("input", "criteria", "split"))
        validate_input(payload["input"])
        if payload["split"] not in ("development", "reserved"):
            raise Refusal("lab_invalid_record")
        if not isinstance(payload["criteria"], list) or not 1 <= len(payload["criteria"]) <= 32:
            raise Refusal("lab_invalid_record")
        for criterion in payload["criteria"]:
            _text(criterion)
    elif kind == "preset":
        _keys(payload, ("design", "settings", "notes"))
        _text(payload["design"], 128)
        _text(payload["notes"], 4000, empty=True)
        if not isinstance(payload["settings"], dict):
            raise Refusal("lab_invalid_record")
        _json(payload["settings"], 16384)
    else:
        raise Refusal("lab_invalid_record")
    return _json(payload)


def _number(value):
    if value is not None and (type(value) not in (int, float) or value < 0 or value > 1e15 or not math.isfinite(value)):
        raise Refusal("lab_invalid_record")


def _attempt(payload, original):
    _keys(payload, ("input_sha256", "outcome", "identity", "outgoing", "response", "usage", "timing", "failure"))
    if payload["input_sha256"] != input_identity(original):
        raise Refusal("lab_attempt_input_mismatch")
    if payload["outcome"] not in ("completed", "refused", "failed", "timed_out", "cancelled", "unavailable"):
        raise Refusal("lab_invalid_record")
    identity = payload["identity"]
    _keys(identity, ("provider", "model", "digest", "runtime", "source"))
    for key in ("provider", "model", "source"):
        _text(identity[key], 256)
    if identity["runtime"] is not None:
        _text(identity["runtime"], 128)
    if identity["digest"] is not None:
        _digest(identity["digest"])
    _text(payload["outgoing"], 96000, empty=True)
    if payload["response"] is not None:
        _text(payload["response"], 96000, empty=True)
    if payload["outcome"] == "completed":
        _text(payload["response"], 96000)
        if payload["failure"] is not None:
            raise Refusal("lab_invalid_record")
    else:
        _text(payload["failure"], 4000)
    if payload["usage"] is not None:
        if not isinstance(payload["usage"], dict) or len(payload["usage"]) > 32:
            raise Refusal("lab_invalid_record")
        for key, count in payload["usage"].items():
            _text(key, 64)
            if count is not None and (type(count) is not int or count < 0):
                raise Refusal("lab_invalid_record")
    _keys(payload["timing"], ("wall_seconds", "correction_seconds"))
    for value in payload["timing"].values():
        _number(value)
    return _json(payload)


def _observation(payload):
    _keys(payload, ("definition", "kind", "value", "unit", "source", "notes", "artifact_sha256"))
    if not isinstance(payload["definition"], str) or not re.fullmatch(r"[a-z][a-z0-9_.-]{0,62}\.v[1-9][0-9]{0,3}", payload["definition"]):
        raise Refusal("lab_invalid_record")
    kind, value = payload["kind"], payload["value"]
    if kind == "measurement":
        _number(value)
    elif kind in ("judgment", "visual"):
        if value not in ("pass", "fail", "unknown"):
            raise Refusal("lab_invalid_record")
    elif kind == "acoustic":
        if value not in ("encoded", "decoded", "failed", "unknown"):
            raise Refusal("lab_invalid_record")
    else:
        raise Refusal("lab_invalid_record")
    for key, maximum in (("unit", 32), ("source", 256), ("notes", 4000)):
        _text(payload[key], maximum, empty=key == "notes")
    if payload["artifact_sha256"] is not None:
        _digest(payload["artifact_sha256"])
    elif kind == "visual":
        raise Refusal("lab_visual_evidence_required")
    return _json(payload)


class TeachingStore:
    """One owner-selected connection. Public methods accept data, never SQL or paths in data."""

    def __init__(self, directory, *, create=False, source_roots=()):
        self.db = self.directory = self.lock = self.file = None
        if os.name != "posix" or not hasattr(os, "O_NOFOLLOW"):
            raise Refusal("lab_private_store_requires_posix")
        import fcntl
        path = Path(directory).expanduser()
        if not path.is_absolute():
            raise Refusal("lab_absolute_directory_required")
        resolved = path.parent.resolve() / path.name
        if any(Path(root).resolve() == resolved or Path(root).resolve() in resolved.parents for root in source_roots):
            raise Refusal("lab_store_inside_source")
        try:
            if create:
                path.mkdir(mode=0o700, exist_ok=True)
            self.directory = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            info = os.fstat(self.directory)
            if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
                raise Refusal("lab_directory_must_be_private_0700")
            self.lock = os.open("teaching.lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600, dir_fd=self.directory)
            self._private_file(os.fstat(self.lock))
            try:
                fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise Refusal("lab_store_in_use") from None
            new = False
            try:
                flags = os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK
                self.file = os.open("teaching.sqlite3", flags, dir_fd=self.directory)
            except FileNotFoundError:
                if not create:
                    raise Refusal("lab_store_not_initialized") from None
                self.file = os.open("teaching.sqlite3", flags | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=self.directory)
                new = True
            self._private_file(os.fstat(self.file))
            self.db = sqlite3.connect((path / "teaching.sqlite3").as_uri() + "?mode=rw", uri=True, timeout=2)
            self.db.row_factory = sqlite3.Row
            if new:
                with self.db:
                    self.db.execute("BEGIN IMMEDIATE")
                    for statement in TABLES.values():
                        self.db.execute(statement)
                    self.db.execute("INSERT INTO meta VALUES ('format',?)", (FORMAT,))
                    self.db.execute("PRAGMA user_version=1")
            actual = dict(self.db.execute("SELECT name,sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall())
            if (actual != TABLES or self.db.execute("PRAGMA user_version").fetchone()[0] != 1 or
                    self.db.execute("SELECT value FROM meta WHERE key='format'").fetchone()[0] != FORMAT or
                    self.db.execute("SELECT 1 FROM sqlite_master WHERE type IN ('trigger','view')").fetchone()):
                raise Refusal("lab_unknown_schema")
            self.db.execute("PRAGMA foreign_keys=ON")
            self.db.execute("PRAGMA trusted_schema=OFF")
            self.db.execute("PRAGMA secure_delete=ON")
            if self.db.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
                raise Refusal("lab_unsupported_journal")
            self.db.execute("PRAGMA max_page_count=65536")
        except Exception as exc:
            if self.db is not None:
                self.db.rollback()
            self.close()
            if isinstance(exc, Refusal):
                raise
            raise Refusal("lab_store_unavailable") from None

    @staticmethod
    def _private_file(info):
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or
                stat.S_IMODE(info.st_mode) != 0o600 or info.st_nlink != 1 or info.st_size > 268435456):
            raise Refusal("lab_file_must_be_private_0600")

    def _check(self):
        if self.db is None:
            raise Refusal("lab_store_closed")
        original = os.fstat(self.file)
        current = os.stat("teaching.sqlite3", dir_fd=self.directory, follow_symlinks=False)
        self._private_file(current)
        if (original.st_dev, original.st_ino) != (current.st_dev, current.st_ino):
            raise Refusal("lab_store_replaced")

    def _row(self, table, identifier):
        self._check()
        _identifier(identifier)
        row = self.db.execute("SELECT * FROM " + table + " WHERE id=?", (identifier,)).fetchone()
        if row is None:
            raise Refusal("lab_record_not_found")
        return row

    @staticmethod
    def _decoded(row):
        result = dict(row)
        for key in ("payload", "origin"):
            if key in result:
                result[key] = json.loads(result[key])
        return result

    def get_revision(self, identifier, *, include_reserved=False):
        row = self._decoded(self._row("revisions", identifier))
        if row["kind"] == "case" and row["payload"]["split"] == "reserved" and not include_reserved:
            raise Refusal("lab_reserved_case")
        return row

    def _insert_revision(self, kind, payload, origin, parent=None):
        raw = _revision(kind, payload)
        previous = self.get_revision(parent, include_reserved=True) if parent else None
        if previous:
            latest = self.db.execute("SELECT MAX(revision) FROM revisions WHERE family=?", (previous["family"],)).fetchone()[0]
            if previous["kind"] != kind or previous["revision"] != latest:
                raise Refusal("lab_stale_revision")
            if kind == "case" and previous["payload"]["split"] != payload["split"]:
                raise Refusal("lab_split_change_refused")
        identifier = secrets.token_hex(16)
        self.db.execute("INSERT INTO revisions VALUES (?,?,?,?,?,?,?,?,?)", (identifier, kind, previous["family"] if previous else identifier,
                        previous["revision"] + 1 if previous else 1, parent, raw, hashlib.sha256(raw.encode()).hexdigest(), _origin(origin), self._now()))
        return identifier

    def _write_scope(self):
        """Standalone calls commit as before. An explicit outer transaction owns its commit."""
        return nullcontext() if self.db.in_transaction else self.db

    def save_revision(self, kind, payload, *, origin, parent=None):
        self._check()
        with self._write_scope():
            return self._insert_revision(kind, payload, origin, parent)

    def record_attempt(self, attempt_key, case_id, preset_id, payload, *, origin):
        self._check()
        _identifier(attempt_key)
        with self._write_scope():
            case = self.get_revision(case_id, include_reserved=True)
            preset = self.get_revision(preset_id, include_reserved=True)
            if case["kind"] != "case" or preset["kind"] != "preset":
                raise Refusal("lab_reference_kind_mismatch")
            raw, author = _attempt(payload, case["payload"]["input"]), _origin(origin)
            existing = self.db.execute("SELECT * FROM attempts WHERE attempt_key=?", (attempt_key,)).fetchone()
            if existing:
                if (existing["case_id"], existing["preset_id"], existing["payload"], existing["origin"]) != (case_id, preset_id, raw, author):
                    raise Refusal("lab_attempt_conflict")
                return existing["id"]
            identifier = secrets.token_hex(16)
            self.db.execute("INSERT INTO attempts VALUES (?,?,?,?,?,?,?,?)", (identifier, attempt_key, case_id, preset_id, raw,
                            hashlib.sha256(raw.encode()).hexdigest(), author, self._now()))
            return identifier

    def record_observation(self, attempt_id, payload, *, origin):
        self._row("attempts", attempt_id)
        raw, author, identifier = _observation(payload), _origin(origin), secrets.token_hex(16)
        with self._write_scope():
            self.db.execute("INSERT INTO observations VALUES (?,?,?,?,?,?)", (identifier, attempt_id, raw,
                            hashlib.sha256(raw.encode()).hexdigest(), author, self._now()))
        return identifier

    def contribute(self, payload, *, origin):
        self._check()
        _keys(payload, ("target_id", "proposed_payload", "rationale", "cited_attempt_ids"))
        _text(payload["rationale"], 4000)
        cites = payload["cited_attempt_ids"]
        if not isinstance(cites, list) or len(cites) > 32 or len(set(map(str, cites))) != len(cites):
            raise Refusal("lab_invalid_record")
        raw, author, identifier = _json(payload), _origin(origin), secrets.token_hex(16)
        with self._write_scope():
            target = self.get_revision(payload["target_id"])
            _revision(target["kind"], payload["proposed_payload"])
            if target["kind"] == "case" and payload["proposed_payload"]["split"] != target["payload"]["split"]:
                raise Refusal("lab_split_change_refused")
            for cited in cites:
                attempt = self._row("attempts", cited)
                self.get_revision(attempt["case_id"])
                related = self.get_revision(attempt["case_id"] if target["kind"] == "case" else attempt["preset_id"], include_reserved=True)
                if related["family"] != target["family"]:
                    raise Refusal("lab_unrelated_citation")
            self.db.execute("INSERT INTO contributions VALUES (?,?,?,?,?,?)", (identifier, target["id"], raw,
                            hashlib.sha256(raw.encode()).hexdigest(), author, self._now()))
            self.db.executemany("INSERT INTO citations VALUES (?,?)", ((identifier, cited) for cited in cites))
        return identifier

    def review(self, contribution_id, decision, *, reviewer, reason):
        """Trusted caller action; deliberately absent from the imported proposal schema."""
        self._check()
        if decision not in ("accept", "reject"):
            raise Refusal("lab_invalid_record")
        _text(reviewer, 256)
        _text(reason, 4000)
        with self._write_scope():
            proposal = self._decoded(self._row("contributions", contribution_id))
            if self.db.execute("SELECT 1 FROM decisions WHERE contribution_id=?", (contribution_id,)).fetchone():
                raise Refusal("lab_already_reviewed")
            revision = None
            if decision == "accept":
                target = self.get_revision(proposal["target_id"])
                revision = self._insert_revision(target["kind"], proposal["payload"]["proposed_payload"], {"kind":"human", "name":reviewer}, target["id"])
            identifier = secrets.token_hex(16)
            self.db.execute("INSERT INTO decisions VALUES (?,?,?,?,?,?,?)", (identifier, contribution_id, decision, reviewer, reason, revision, self._now()))
        return {"decision_id": identifier, "revision_id": revision, "decision": decision}

    def export(self, *, include_reserved=False):
        self._check()
        if type(include_reserved) is not bool:
            raise Refusal("lab_invalid_record")
        result = {"schema": FORMAT, "reserved_included": include_reserved, "tables": {}}
        allowed_cases, used_presets, attempts, contributions = set(), set(), set(), set()
        used_bytes = 256
        for table in ("revisions", "attempts", "observations", "contributions", "citations", "decisions"):
            rows = []
            for raw in self.db.execute("SELECT * FROM " + table + " ORDER BY rowid"):
                row = self._decoded(raw)
                if table == "revisions":
                    if row["kind"] == "case":
                        if row["payload"]["split"] == "reserved" and not include_reserved:
                            continue
                        allowed_cases.add(row["id"])
                    else:
                        used_presets.add(row["id"])
                elif table == "attempts":
                    if row["case_id"] not in allowed_cases:
                        continue
                    attempts.add(row["id"])
                elif table == "observations" and row["attempt_id"] not in attempts:
                    continue
                elif table == "contributions":
                    if row["target_id"] not in allowed_cases | used_presets:
                        continue
                    cited = row["payload"]["cited_attempt_ids"]
                    if any(item not in attempts for item in cited):
                        continue
                    contributions.add(row["id"])
                elif table == "citations" and row["contribution_id"] not in contributions:
                    continue
                elif table == "decisions" and row["contribution_id"] not in contributions:
                    continue
                used_bytes += len(_json(row, MAX_RECORD_BYTES + 8192, 20).encode()) + 2
                if used_bytes > MAX_EXPORT_BYTES:
                    raise Refusal("lab_export_too_large")
                rows.append(row)
            result["tables"][table] = rows
        _json(result, MAX_EXPORT_BYTES, 24)
        return result

    def delete_case_family(self, case_id):
        case = self.get_revision(case_id, include_reserved=True)
        if case["kind"] != "case":
            raise Refusal("lab_reference_kind_mismatch")
        with self.db:
            self.db.execute("DELETE FROM contributions WHERE id IN (SELECT contribution_id FROM citations WHERE attempt_id IN (SELECT id FROM attempts WHERE case_id IN (SELECT id FROM revisions WHERE family=?)))", (case["family"],))
            self.db.execute("DELETE FROM revisions WHERE family=?", (case["family"],))
        self.db.execute("VACUUM")
        return {"deleted_case_family":case["family"], "other_copies_erased":False}

    @staticmethod
    def _now():
        return datetime.now(timezone.utc).isoformat()

    def close(self):
        if self.db is not None:
            self.db.close()
            self.db = None
        for name in ("file", "lock", "directory"):
            descriptor = getattr(self, name, None)
            if descriptor is not None:
                os.close(descriptor)
                setattr(self, name, None)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
