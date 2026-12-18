import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from test_worker import stub_server

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "benchmarks"), *sys.path]):
    import compact_trial


class PairedTrial(unittest.TestCase):
    def test_balanced_trial_and_incomplete_counters(self):
        for usage, expected in (({"prompt_eval_count": 150}, 0), ({}, 3)):
            with stub_server(override=usage) as (port, _), patch.object(
                    sys, "argv", ["trial", "--model", "fixture:local", "--port", str(port)]), patch(
                    "sys.stdout", new_callable=io.StringIO) as output:
                self.assertEqual(compact_trial.main(), expected)
            rows = [json.loads(line) for line in output.getvalue().splitlines()]
            self.assertEqual([row["arm"] for row in rows[1:5]], ["default", "compact", "compact", "default"])
            summary = rows[-1]["summary"]
            self.assertEqual(summary["default"]["calls"], summary["compact"]["calls"])
            self.assertEqual("token_saving_fraction" in summary, bool(usage))
            for left, right in zip(rows[1:-1:2], rows[2:-1:2]):
                self.assertEqual(left["snapshot"], right["snapshot"])
                self.assertEqual(left["fixture_sha256"], right["fixture_sha256"])

    def test_three_way_charges_both_calls_and_distinguishes_holds(self):
        from shake_bake import worker
        def post(path, payload, *args):
            if path == "/api/show":
                return {"model_info": {"general.architecture": "fixture"}}
            fields = payload["format"]["required"]
            content = ({"summary": "draft", "evidence_ids": ["E1"], "questions": []}
                       if "summary" in fields else {field: True for field in fields})
            return {"model": "fixture:local", "done": True, "prompt_eval_count": 20, "eval_count": 5,
                    "message": {"content": json.dumps(content)}}
        with patch.object(worker, "_post", post), stub_server() as (port, _), patch.object(
                sys, "argv", ["trial", "--model", "fixture:local", "--include-verify", "--port", str(port)]), patch(
                "sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(compact_trial.main(), 0)
        rows = [json.loads(line) for line in output.getvalue().splitlines()]
        selected = {row["case"]: row for row in rows[1:-1] if row["arm"] == "verify"}
        self.assertEqual(selected["injection"]["tokens"], 0)
        self.assertEqual(selected["concurrency"]["tokens"], 50)
        self.assertEqual(selected["concurrency"]["outcome"], "ABSTAIN")
        self.assertEqual(selected["unknown-hardware"]["tokens"], 25)
        self.assertLess(rows[-1]["summary"]["verify_saving_vs_compact"], 0)
