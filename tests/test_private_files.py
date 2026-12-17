"""Synthetic privacy boundaries shared by explicit collection and search."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from shake_bake.collector import build_packet
from shake_bake.contracts import Refusal, Selection
from shake_bake.gui import Controller, DEMO
from shake_bake.routing import load_policy
from shake_bake.search import prepare


class PrivateFileTests(unittest.TestCase):
    def test_private_paths_never_become_evidence_or_search_metadata(self):
        names = (
            ".EnV.staging", "production.env.local", "nested/.SSH/id_ecdsa", ".AWS/settings.json",
            ".local/notes.md", ".shake-bake/history.json", ".config/profile.toml",
            ".docker/config.json", ".codex/auth.json", "nested/Credentials.JSON",
            "secrets.yml", "deploy/client_secret_stub.json", "service-account-demo.json",
            "certs/signing.PEM", "signing.key", "store.sqlite3-wal", "cache.db-shm",
            "desktop-Connection-1.json", "shake-bake-failure-report (1).txt",
            "shake-bake-synthetic.json", "trial-runs/packet.json", "demo.tfstate.backup",
        )
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in names:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("report_status private_marker\n", encoding="utf-8")
                with self.subTest(name=name), self.assertRaisesRegex(Refusal, "path_not_allowed"):
                    build_packet(root, "Inspect report_status", (Selection(name, 1, 1),))

            original = b"def report_status():\r\n    return 7\r\n"
            (root / "credentials_helper.py").write_bytes(original)
            result = prepare(root, "Find report_status")
            self.assertEqual(result.files_examined, 1)
            self.assertGreater(result.exclusions.get("path_not_allowed", 0), 0)
            serialized = json.dumps(result.to_dict())
            self.assertNotIn("private_marker", serialized)
            for name in names:
                self.assertNotIn(name, serialized)
            record, = result.packet.evidence
            self.assertEqual(record.text.encode(), original)
            self.assertEqual(record.file_sha256, hashlib.sha256(original).hexdigest())

    def test_explicit_owner_policy_is_usable_but_excluded_from_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            project = base / "project"
            project.mkdir()
            policy = {"schema_version": "1", "enabled": True, "baselines": {}, "profiles": []}
            path = base / "shake-bake-policy.json"
            path.write_text(json.dumps(policy), encoding="utf-8")
            with self.assertRaisesRegex(Refusal, "path_not_allowed"):
                build_packet(base, "Inspect policy", (Selection(path.name, 1, 1),))
            with self.assertRaisesRegex(Refusal, "routing_policy_inside_source"):
                load_policy(path, base)
            self.assertEqual(load_policy(path, project), policy)
            controller = Controller({"project": project}, policy_path=path)
            try:
                state = controller.call("state")
                self.assertIsNone(state["policy"]["error"])
                self.assertTrue(state["policy"]["enabled"])
            finally:
                controller.close()

    def test_expired_job_request_is_not_returned_in_recent_history(self):
        controller = Controller({"demo": DEMO})
        self.addCleanup(controller.close)
        request = "Find synthetic_history_marker"
        job = controller.call("start", {"project_id": "demo", "task_kind": "code", "task": request})
        identifier = job["task_id"]
        self.assertIn(request, json.dumps(controller.call("state")["recent"]))
        controller.call("cancel", identifier)
        controller._session._jobs[identifier].created -= 301
        state = controller.call("state")
        self.assertNotIn(request, json.dumps(state))
        self.assertNotIn(identifier, controller.records)
