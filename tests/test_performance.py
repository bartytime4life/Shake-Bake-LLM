"""Development-only workload signals never qualify a model."""
import copy
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from shake_bake.engine_lab import EngineLab
from shake_bake.engine_evidence import archive, digest
from shake_bake.performance import WORKLOADS, compare, route_signals
from shake_bake.routing import choose
from shake_bake.contracts import Refusal
from test_routing import policy_fixture


def run(i, model="fixture:local", identity="a", ms=200, failures=0):
    data = dict(started=f"2026-12-{i:02d}", engine="Ollama", model=model,
                digest=identity*64, suite="workloads-v1", running=False,
                temperature=0, limit=128, samples=None,
                rows=[dict(case=kind, repeat=j+1, ms=ms,
                           status="mismatch" if kind == "code" and j < failures else "pass")
                      for kind in WORKLOADS for j in range(3)])
    data["sha256"] = digest(data)
    return data


def code(records):
    return next(r for r in compare(records) if r["workload"] == "code")


class Recommendations(unittest.TestCase):
    def setUp(self):
        self.history = [run(1), run(2)]
        self.policy = policy_fixture()
        self.inventory = {"fixture:local": "a"*64}

    def test_small_samples_and_duplicates(self):
        self.assertFalse(code(self.history + [run(2)])["recommended"])
        self.assertTrue(code([run(3)] + self.history)["recommended"])

    def test_workload_scoped(self):
        records = self.history + [run(3, failures=1)]
        hints = route_signals(records, "code")
        self.assertEqual(code(records)["flags"], ["accuracy"])
        result = choose(self.policy, "code", self.inventory, signals=hints)
        self.assertEqual(result.reason, "workload_regression")
        self.assertEqual(route_signals(records, "search")["fixture:local@"+"a"*64], 200)

    def test_latency_requires_absolute_and_relative_increase(self):
        self.assertEqual(code(self.history+[run(3, ms=299)])["flags"], [])
        self.assertEqual(code(self.history+[run(3, ms=300)])["flags"], ["latency"])
        self.assertFalse(code([run(1, ms=500),run(2, ms=500),run(3, ms=600)])["flags"])

    def test_identity_and_monitoring_are_separate(self):
        self.assertFalse(code(self.history+[run(3, identity="b")])["stable"])
        other = run(3)
        other["samples"] = []
        self.assertFalse(code(self.history+[other])["stable"])
        other["engine"] = "Betelgeuse"
        self.assertFalse(route_signals([other], "code"))

    def test_qualified_tie_break_and_never_promote(self):
        alt = copy.deepcopy(self.policy["profiles"][0])
        alt.update(id="faster", model="fixture:two", digest="b"*64)
        self.inventory["fixture:two"] = "b"*64
        self.policy["profiles"].append(alt)
        runs = self.history+[run(3)]+[run(i, "fixture:two", "b", 50) for i in (1,2,3)]
        hints = route_signals(runs, "code")
        def pick():
            return choose(self.policy, "code", self.inventory, signals=hints).profile_id
        self.assertEqual(pick(), "faster")
        alt["evaluation"]["accuracy"] = .9
        self.assertEqual(pick(), "test-profile")
        alt["evaluation"]["accuracy"] = 1
        alt["status"] = "candidate"
        self.assertEqual(pick(), "test-profile")

    def test_stale_history_cannot_override_identity_or_pause(self):
        hints = route_signals(self.history+[run(3)], "code")
        self.assertIsNone(choose(self.policy,"code",{},signals=hints).model)
        self.assertEqual(choose(self.policy,"code",self.inventory,
                                signals={"history_error":True}).reason, "history_unavailable")
        self.policy["enabled"]=False
        self.assertIsNone(choose(self.policy,"code",self.inventory,signals=hints).model)

    def test_history_order_and_committed_failure(self):
        with tempfile.TemporaryDirectory() as t:
            for item in (run(3,failures=2),run(1),run(2)):
                archive(Path(t),item)
            self.assertEqual(code(archive(Path(t)))["exact"],1)

    def test_fixed_suite(self):
        lookup = dict(pair for cases in WORKLOADS.values() for pair in cases)
        def reply(method,path,body,*args,**kwargs):
            if path=="/api/show":
                return {"model_info":{"local":True}}
            text=body["messages"][0]["content"]
            return {"message":{"content":lookup[text]},"done":True,"done_reason":"stop"}
        lab = EngineLab(11434,lambda: True)
        args = dict(engine="Ollama",model="fixture:local",workloads=True)
        with self.assertRaises(Refusal):
            lab.start(dict(args,max_k=4))
        with patch("shake_bake.engine_lab.inventory",return_value=self.inventory), \
                patch("shake_bake.engine_lab._request",side_effect=reply):
            lab.start(args)
            for _ in range(200):
                result=lab.snapshot()
                if not result["running"]:
                    break
                time.sleep(.01)
        self.assertEqual(result["suite"], "workloads-v1")
        self.assertEqual([r["status"] for r in result["rows"]], ["pass"]*12)

    def test_real_child_uses_only_selected_workload_signals(self):
        import json
        from shake_bake.gui import Controller
        from test_worker import stub_server
        with tempfile.TemporaryDirectory() as tmp, stub_server() as (port, requests):
            base = Path(tmp)
            source = base / "sample"
            source.mkdir()
            (source / "demo.py").write_text("# executable slice coverage\ndef check(): return True\n")
            policy = base / "policy.json"
            policy.write_text(json.dumps(self.policy))
            state = base / "private"
            controller = Controller({"fixture":source}, policy, port, state_directory=state)
            controller.engine_lab = True
            try:
                for item in self.history + [run(3, failures=1)]:
                    archive(state, item)
                controller.call("settings", {"enabled":True})
                task = controller.call("start", {"project_id":"fixture", "task_kind":"code",
                                                 "task":"Inspect executable slice coverage."})
                for _ in range(300):
                    result = controller.call("result", task["task_id"])
                    if result["state"] != "RUNNING":
                        break
                    time.sleep(.02)
                self.assertEqual(result["state"], "DONE")
                self.assertEqual(result["routing"]["reason"], "workload_regression")
                self.assertTrue(result["evidence"])
                self.assertNotIn("/api/chat", [path for path, _ in requests])
            finally:
                controller.close()
