"""Paired local trials with synthetic Ollama responses."""
import time
import unittest
from unittest.mock import patch

from shake_bake import engine_lab as lab
from shake_bake.contracts import Refusal
from shake_bake.performance import compare


class TuningTests(unittest.TestCase):
    def setUp(self):
        self.runner = lab.EngineLab(11434, lambda: True)
        self.options = dict(num_ctx=8192, num_batch=256, think="off")
        self.payload = dict(engine="Ollama", model="local", tuning=self.options)
        self.requests = []

    def reply(self, method, path, body, *args, **kwargs):
        if path == "/api/show":
            return {"model_info": {"format": "gguf"}}
        self.requests.append(body)
        answer = dict(lab.CASES.values())[body["messages"][0]["content"]]
        return dict(done=True, done_reason="stop", message=dict(content=answer),
                    eval_count=4, eval_duration=100000000, prompt_eval_count=10,
                    prompt_eval_duration=50000000, load_duration=2500000)

    def finish(self, identities="aaa"):
        with patch.object(lab, "_request", side_effect=self.reply), patch.object(
                lab, "inventory", side_effect=[{"local": key*64} for key in identities]):
            self.runner.start(self.payload)
            for _ in range(200):
                result = self.runner.snapshot()
                if not result["running"]:
                    return result
                time.sleep(.01)
            self.fail("timeout")

    def test_paired(self):
        run = self.finish()
        self.assertEqual(len(self.requests), 24)
        for a, b in zip(self.requests[:12], self.requests[12:]):
            self.assertEqual(a["messages"], b["messages"])
            self.assertNotIn("think", a)
            self.assertNotIn("num_ctx", a["options"])
            self.assertIs(b["think"], False)
            self.assertEqual(b["options"], dict(a["options"], num_ctx=8192, num_batch=256))
        self.assertEqual([r["arm"] for r in run["rows"]], ["default"]*12 + ["candidate"]*12)
        for row in run["rows"]:
            self.assertEqual((row["status"], row["prefill"], row["decode"], row["load_ms"]),
                             ("pass", 200, 40, 2.5))
        self.assertEqual(compare([run]*3), [])
        self.assertEqual(run.pop("sha256"), lab.digest(run))

    def test_changed_model(self):
        self.assertEqual(self.finish("ab")["error"], "model_changed")
        self.assertEqual(len(self.requests), 12)

    def test_reject(self):
        for change in (dict(engine="Betelgeuse"), dict(workloads=True), dict(max_k=4),
                       dict(tuning=None), dict(tuning={}), dict(tuning=dict(self.options, url="x")),
                       dict(tuning=dict(self.options, num_ctx=8192.0)),
                       dict(tuning=dict(self.options, num_batch=1024)),
                       dict(tuning=dict(self.options, think=True))):
            with self.assertRaises(Refusal):
                self.runner.start({**self.payload, **change})

    def test_missing_timings(self):
        reply = dict(done=True, done_reason="stop", message=dict(content="x"),
                     eval_count=1, eval_duration=0, load_duration=False)
        with patch.object(lab, "_request", return_value=reply):
            row = lab.trial("Ollama", "local", 11434, "p", "x")
        for key in ("load_ms", "prefill", "decode"):
            self.assertIsNone(row[key])
