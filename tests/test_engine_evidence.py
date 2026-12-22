import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from shake_bake.contracts import Refusal
from shake_bake.engine_evidence import archive, digest, observe
from shake_bake.engine_lab import EngineLab


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.db = self.root / "engine-runs.sqlite3"
        self.row = dict(engine="Ollama", running=False, error="failed", rows=[])
        self.row["sha256"] = digest(self.row)

    def test_explicit_idempotent_save(self):
        self.assertEqual(archive(self.root), [])
        self.assertFalse(self.db.exists())
        for _ in range(2):
            archive(self.root, self.row)
        self.assertEqual(self.db.stat().st_mode & 0o777, 0o600)
        self.assertEqual(archive(self.root), [self.row])

    def test_tampering(self):
        archive(self.root, self.row)
        db = sqlite3.connect(self.db)
        with db:
            db.execute("UPDATE runs SET body='{}'")
        db.close()
        with self.assertRaisesRegex(Refusal, "history_mismatch"):
            archive(self.root)

    def test_private_file_only(self):
        other = self.root / "source"
        other.write_text("untouched")
        self.db.symlink_to(other)
        with self.assertRaises(Refusal):
            archive(self.root, self.row)
        self.assertEqual(other.read_text(), "untouched")

    def test_unknown_is_not_zero(self):
        with patch("subprocess.check_output", return_value="1630, 0, N/A"), \
             patch.object(Path, "read_text", return_value="MemTotal: 3072 kB\nMemAvailable: 1024 kB\n"):
            self.assertEqual(observe(), dict(ram=2, vram=1630, utilization=0, temperature=None))
        with patch("subprocess.check_output", side_effect=FileNotFoundError()):
            self.assertIsNone(observe()["vram"])

    def test_reject_raw_model_and_bad_monitor(self):
        lab = EngineLab(11434, lambda: True)
        for model, monitor in [("private text", False), ("model", 1)]:
            with self.assertRaises(Refusal):
                lab.start(dict(engine="Ollama", model=model, monitor=monitor))
