"""Synthetic engine contracts. No live model or GPU required."""
import hashlib
import json
import runpy
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from shake_bake import engine_lab as lab
from shake_bake.contracts import Refusal


def reply(method, path, body, port, deadline, **kwargs):
    if path == "/v1/models":
        return {"data": [{"id": "model"}]}
    if path == "/api/show":
        return {"model_info": {"format": "gguf"}}
    prompt = body["messages"][0]["content"]
    answer = dict(lab.CASES.values())[prompt]
    message = {"content": answer}
    if path == "/api/chat":
        return {"done": True, "done_reason": "stop", "message": message, "eval_count": 4}
    return {"choices": [{"message": message, "finish_reason": "stop"}]}


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.lab = lab.EngineLab(11434, lambda: True)

    def finish(self, engine="Betelgeuse", model="model"):
        self.lab.start(dict(engine=engine, model=model))
        for _ in range(200):
            value = self.lab.snapshot()
            if not value["running"]:
                return value
            time.sleep(.01)
        self.fail("stalled")

    @patch.object(lab, "_request", side_effect=reply)
    def test_betelgeuse(self, request):
        result = self.finish()
        self.assertEqual([r["status"] for r in result["rows"]], ["pass"] * 12)
        self.assertIsNone(result["rows"][0]["rate"])
        self.assertTrue(all(c.args[3] == 18080 for c in request.call_args_list))
        digest = result.pop("sha256")
        raw = json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
        self.assertEqual(digest, hashlib.sha256(raw).hexdigest())
        self.assertNotIn("KS-721", str(result))

    @patch.object(lab, "local_inventory", return_value={"local": "a"*64, "abc:cloud": "b"*64})
    @patch.object(lab, "_request", side_effect=reply)
    def test_ollama(self, request, inventory):
        result = self.finish("Ollama", "local")
        self.assertEqual(result["digest"], "a"*64)
        self.assertEqual(result["rows"][0]["tokens"], 4)
        self.assertEqual(self.finish("Ollama", "abc:cloud")["error"], "model_unavailable")

    @patch.object(lab, "local_inventory", return_value={"alias": "a"*64})
    @patch.object(lab, "_request", return_value={"remote_host": "remote", "details": {"x": 1}})
    def test_remote(self, request, inventory):
        self.assertEqual(self.finish("Ollama", "alias")["error"], "local_model_required")
        self.assertEqual(request.call_count, 1)

    def test_denied(self):
        args = dict(engine="Betelgeuse", model="m")
        for extra in ("prompt", "url", "project"):
            with self.assertRaises(Refusal):
                self.lab.start({**args, extra: "test"})
        self.lab.allowed = lambda: False
        with self.assertRaises(Refusal):
            self.lab.start(args)

    @patch.object(lab, "_request", side_effect=[{"data": [{"id": "model"}]}, TimeoutError()])
    def test_failure_retained(self, request):
        result = self.finish()
        self.assertEqual(result["rows"][0]["status"], "error")
        self.assertIsNone(result["rows"][0]["ms"])
        self.assertEqual(result["error"], "request_failed")

    def test_build_probe(self):
        probe = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/check-5080.py"))
        with patch("platform.system", return_value="Linux"), patch("platform.machine", return_value="x86_64"), \
             patch("subprocess.check_output", side_effect=["RTX 5080, 12.0, 580, 14000", "nvcc", "cmake", "sm_120"]):
            result = {}
            probe["check"](result, None)
            self.assertEqual(result["stage"], "preflight_pass")
