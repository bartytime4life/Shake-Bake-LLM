"""Local synthetic context stress and paired history contracts."""
import json
import re
import time
import unittest
from unittest.mock import patch

from shake_bake import engine_lab as lab
from shake_bake.contracts import Refusal


class ContextTests(unittest.TestCase):
    def setUp(self):
        self.lab = lab.EngineLab(11434, lambda: True)
        self.payload = dict(engine="Betelgeuse", model="fixture", max_k=128)

    def test_bounded_sizes(self):
        for value in (1, -1, 129, True, "16", None):
            with self.assertRaises(Refusal):
                self.lab.start(dict(self.payload, max_k=value))
        for k in lab.STEPS:
            prompt, answer = lab.context_case(k)
            self.assertTrue(k * 1024 < len(prompt.split()) < k * 1024 + 50)
            self.assertEqual(" ".join(re.findall(r"KEY-[ABC]=([0-9a-f]{8})", prompt)), answer)
            self.assertLess(len(json.dumps(prompt)), 2*1024*1024)
            self.assertEqual((prompt, answer), lab.context_case(k))

    def reply(self, method, path, body, port, deadline, **kwargs):
        if path == "/v1/models":
            return {"data": [{"id": "fixture"}]}
        self.assertEqual(kwargs["request_limit"], 2097152)
        prompt = body["messages"][0]["content"]
        values = re.findall(r"KEY-[ABC]=([0-9a-f]{8})", prompt)
        return {"choices": [{"message": {"content": " ".join(values)}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 3087, "completion_tokens": 12}}

    def finish(self):
        for _ in range(400):
            result = self.lab.snapshot()
            if not result["running"]:
                return result
            time.sleep(.01)
        self.fail("stalled")

    def test_real_counts_are_distinct_from_sizes(self):
        with patch.object(lab, "_request", side_effect=self.reply):
            self.lab.start(self.payload)
            r = self.finish()
        self.assertEqual(r["suite"], "retrieval-v1")
        self.assertEqual([v["size_k"] for v in r["rows"]], list(lab.STEPS))
        self.assertEqual([v["input_tokens"] for v in r["rows"]], [3087]*5)
        self.assertEqual([v["status"] for v in r["rows"]], ["pass"]*5)
        self.assertNotIn("KEY-A", str(r))

    def test_cancel_between_steps(self):
        def stop(*args, **kwargs):
            if args[1] != "/v1/models":
                self.lab.cancel({"started": self.lab.snapshot()["started"]})
            return self.reply(*args, **kwargs)
        with patch.object(lab, "_request", side_effect=stop):
            self.lab.start(self.payload)
            result = self.finish()
        self.assertEqual(len(result["rows"]), 1)
        self.assertEqual(result["error"], "cancelled")
        with self.assertRaises(Refusal):
            self.lab.cancel({"started": result["started"]})
