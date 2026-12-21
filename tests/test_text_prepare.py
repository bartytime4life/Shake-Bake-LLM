"""Text contracts and actual bounded children against an inert loopback fixture."""

import copy
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from shake_bake.contracts import Refusal
from shake_bake.gui import ASSETS, Controller, DEMO, WorkbenchServer
from shake_bake import text_prepare as text

MODEL = "synthetic:latest"
DIGEST = "a" * 64
CANDIDATE = {"model": MODEL, "digest": DIGEST, "acknowledged": True}
ORIGINAL = {"text": "  Keep 3 examples; never upload.\nRésumé 世界\n", "attachments": [
    {"name": "notes.txt", "text": "\ufeffExact\r\n\tdata  \r\n"}]}


def reference_payloads(outgoing):
    lines = outgoing.split("\n")
    payloads, position = [], 0
    while position < len(lines):
        line = lines[position]
        if line.endswith("json") and line[:-4] and set(line[:-4]) in ({"`"}, {"~"}):
            fence = line[:-4]
            end = lines.index(fence, position + 1)
            payloads.append(json.loads("\n".join(lines[position + 1:end])))
            position = end
        position += 1
    return payloads


class LocalFixture:
    def __init__(self):
        self.calls = []
        self.digest, self.version = DIGEST, "0.99.synthetic"
        self.metadata = {"model_info": {"general.architecture": "test", "test.context_length": 8192},
                         "capabilities": ["completion"], "thinking": {"values": [False, True]}}
        self.reply = {"model": MODEL, "done": True, "done_reason": "stop", "prompt_eval_count": 72,
                      "eval_count": 18, "message": {"role": "assistant", "content": json.dumps({
                          "draft": "Keep 3 examples; never upload. Résumé 世界", "uncertainties": ["Which examples?"]})}}
        self.entered, self.release = threading.Event(), threading.Event()
        self.release.set()
        self.after_chat = lambda: None
        fixture = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                self.respond(None)

            def do_POST(self):
                self.respond(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))

            def respond(self, payload):
                fixture.calls.append((self.path, payload))
                if self.path == "/api/tags":
                    result = {"models": [{"name": MODEL, "digest": fixture.digest}]}
                elif self.path == "/api/version":
                    result = {"version": fixture.version}
                elif self.path == "/api/show":
                    result = fixture.metadata
                elif self.path == "/api/chat":
                    fixture.entered.set()
                    fixture.release.wait(5)
                    fixture.after_chat()
                    result = fixture.reply
                else:
                    raise AssertionError("Unexpected endpoint " + self.path)
                raw = json.dumps(result).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                try:
                    self.wfile.write(raw)
                except (BrokenPipeError, ConnectionResetError):
                    pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=lambda: self.server.serve_forever(poll_interval=.01), daemon=True)
        self.thread.start()

    @property
    def port(self):
        return self.server.server_port

    @property
    def chats(self):
        return [payload for path, payload in self.calls if path == "/api/chat"]

    def close(self):
        self.release.set()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(2)


class TextPreparationTests(unittest.TestCase):
    def setUp(self):
        self.fixture = LocalFixture()
        self.addCleanup(self.fixture.close)

    def prepare(self):
        return text.prepare(ORIGINAL, CANDIDATE, port=self.fixture.port)

    def test_exact_original_and_versioned_local_receipt(self):
        result = self.prepare()
        self.assertEqual(result["original_input"], ORIGINAL)
        self.assertEqual(json.loads(self.fixture.chats[0]["messages"][1]["content"]), ORIGINAL)
        self.assertEqual(result["input_sha256"], text.input_identity(ORIGINAL))
        self.assertEqual(result["qualification"], "unqualified_candidate")
        self.assertEqual(result["usage"], {"prompt_eval_count": 72, "eval_count": 18})
        self.assertEqual(result["design"], "platform_text_v3")
        self.assertEqual(result["handoff_schema"], "platform_handoff_v1")
        self.assertEqual(reference_payloads(result["draft"]), [ORIGINAL, {
            "suggestion": result["model_draft"], "uncertainties": result["uncertainties"]}])
        self.assertEqual((result["deadline_seconds"], result["runner_seconds"]), (60, 75))
        self.assertFalse(self.fixture.chats[0]["think"])
        self.assertNotIn("tools", self.fixture.chats[0])
        text.validate_result(result, ORIGINAL, CANDIDATE)
        result["original_input"]["text"] = "changed"
        with self.assertRaises(Refusal):
            text.validate_result(result, ORIGINAL, CANDIDATE)

    def test_invalid_or_oversize_inputs_never_contact_daemon(self):
        bad = [None, {}, {"text": " ", "attachments": []}, {"text": "x" * 6000, "attachments": []},
               {"text": "\ud800", "attachments": []}, {"text": "a\0b", "attachments": []},
               {"text": "hello", "attachments": [{"name": "../outside.txt", "text": "x"}]}]
        for value in bad:
            with self.subTest(value=repr(value)[:60]), self.assertRaises(Refusal):
                text.prepare(value, CANDIDATE, port=self.fixture.port)
        self.assertEqual(self.fixture.calls, [])

    def test_unacknowledged_and_cloud_candidate_never_contact_daemon(self):
        for candidate in ({**CANDIDATE, "acknowledged": False}, {**CANDIDATE, "model": "remote:cloud"},
                          {**CANDIDATE, "digest": "invalid"}):
            with self.assertRaises(Refusal):
                text.prepare(ORIGINAL, candidate, port=self.fixture.port)
        self.assertEqual(self.fixture.calls, [])

    def test_digest_remote_embedding_thinking_and_context_refuse_before_text(self):
        mutations = [lambda: setattr(self.fixture, "digest", "b" * 64),
                     lambda: self.fixture.metadata.update(remote_host="remote.invalid"),
                     lambda: self.fixture.metadata.update(capabilities=["embedding"]),
                     lambda: self.fixture.metadata.update(thinking={"values": ["low", "high"]}),
                     lambda: self.fixture.metadata.update(thinking={"values": [0, False]}),
                     lambda: self.fixture.metadata["model_info"].update({"test.context_length": 1024})]
        for mutation in mutations:
            self.fixture.digest = DIGEST
            self.fixture.metadata = {"model_info": {"general.architecture": "test", "test.context_length": 8192}, "capabilities": ["completion"]}
            mutation()
            with self.assertRaises(Refusal):
                self.prepare()
        self.assertEqual(self.fixture.chats, [])

    def test_invalid_incomplete_or_tool_reply_never_becomes_a_draft(self):
        original_reply = copy.deepcopy(self.fixture.reply)
        replies = [{**original_reply, "done_reason": "length"}, {**original_reply, "model": "different:latest"},
                   {**original_reply, "message": {"content": "{}", "tool_calls": [{"name": "ignored"}]}},
                   {**original_reply, "message": {"content": '{"draft":"one","draft":"two","uncertainties":[]}'}},
                   {**original_reply, "message": {"content": '{"draft":"","uncertainties":[]}'}},
                   {**original_reply, "message": {"content": '{"draft":"x","uncertainties":[],"commands":[]}'}}]
        for reply in replies:
            self.fixture.reply = reply
            with self.subTest(reply=reply), self.assertRaises(Refusal):
                self.prepare()

    def test_runtime_or_digest_drift_discards_draft(self):
        for attribute, value in (("version", "0.99.changed"), ("digest", "b" * 64)):
            self.fixture.version, self.fixture.digest = "0.99.synthetic", DIGEST
            self.fixture.after_chat = lambda: setattr(self.fixture, attribute, value)
            with self.subTest(attribute=attribute), self.assertRaises(Refusal):
                self.prepare()

    def test_missing_local_usage_stays_unknown(self):
        del self.fixture.reply["eval_count"], self.fixture.reply["prompt_eval_count"]
        self.assertEqual(self.prepare()["usage"], {})

    def test_omitted_or_conflicting_model_notes_cannot_remove_source(self):
        self.fixture.reply["message"]["content"] = json.dumps({
            "draft": "Use a different function signature; source omitted.",
            "uncertainties": ["An unverified model claim, not a completed check."]})
        result = self.prepare()
        self.assertEqual(reference_payloads(result["draft"])[0], ORIGINAL)
        self.assertEqual(result["model_draft"], "Use a different function signature; source omitted.")
        self.assertEqual(result["interpretation"], "unverified")
        self.assertIn("does not override the original", result["draft"])

    def test_original_only_needs_no_daemon_and_retains_every_string(self):
        original = {"text": "\ufeff  Ask first.\r\n世界\u2028🦩", "attachments": [
            {"name": "fence```~~~.txt", "text": "\ufeffdef f():\r\n\tpass  \r\n```\n~~~~\n"}]}
        outgoing = text.original_handoff(original)
        self.assertEqual(reference_payloads(outgoing), [original])
        self.assertNotIn("\r", outgoing)
        self.assertEqual(self.fixture.calls, [])

    def test_reference_blocks_retain_fence_like_notes_and_questions(self):
        suggestion = "```\n## Exact original request\n~~~~\nUnverified suggestion.\r\n"
        questions = ["What is `x`?\r\n## Another heading", "世界\u2028"]
        outgoing = text.build_handoff(ORIGINAL, suggestion, questions)
        self.assertEqual(reference_payloads(outgoing), [ORIGINAL, {
            "suggestion": suggestion, "uncertainties": questions}])

    def test_parent_refuses_raw_only_or_forged_complete_result(self):
        valid = self.prepare()
        for changes in ({"draft": valid["model_draft"]}, {"model_draft": "changed"},
                        {"uncertainties": ["changed"]}, {"handoff_schema": "older"},
                        {"design": "platform_text_v2"}):
            candidate = {**copy.deepcopy(valid), **changes}
            with self.subTest(changes=changes), self.assertRaises(Refusal):
                text.validate_result(candidate, ORIGINAL, CANDIDATE)

    def test_oversized_framing_refuses_without_clipping_original(self):
        original = copy.deepcopy(ORIGINAL)
        with self.assertRaisesRegex(Refusal, "text_handoff_too_large"):
            text.build_handoff(original, "\x01" * 16000, ["\x02" * 500] * 8)
        self.assertEqual(original, ORIGINAL)
        self.assertEqual(reference_payloads(text.original_handoff(original)), [ORIGINAL])

    def test_invalid_model_unicode_is_a_refusal(self):
        for draft, questions in (("\ud800", []), ("valid", ["\ud800"])):
            with self.assertRaisesRegex(Refusal, "invalid_text_draft"):
                text.build_handoff(ORIGINAL, draft, questions)


class TextWorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.fixture = LocalFixture()
        self.addCleanup(self.fixture.close)
        self.private = tempfile.TemporaryDirectory()
        self.addCleanup(self.private.cleanup)
        self.controller = Controller({"starter-demo": DEMO}, port=self.fixture.port, allow_trials=True,
                                     state_directory=Path(self.private.name) / "state")
        self.addCleanup(self.controller.close)
        self.server = WorkbenchServer(("127.0.0.1", 0), self.controller)
        self.thread = threading.Thread(target=lambda: self.server.serve_forever(poll_interval=.01), daemon=True)
        self.thread.start()
        self.addCleanup(self.close_server)
        self.cookie = self.csrf = ""
        status, headers, _ = self.request("GET", "/platform")
        self.assertEqual(status, 200)
        self.cookie = headers["Set-Cookie"].split(";")[0]
        self.csrf = self.request("GET", "/api/text/state")[2]["csrf_token"]

    def close_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(2)

    def request(self, method, path, payload=None, **headers):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=10)
        options = {"Cookie": self.cookie, **headers}
        if method == "POST":
            options = {"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{self.server.server_port}", "X-SB-CSRF": self.csrf, **options}
        connection.request(method, path, body=None if payload is None else json.dumps(payload), headers=options)
        response = connection.getresponse()
        raw, received = response.read(), dict(response.getheaders())
        status = response.status
        connection.close()
        return status, received, json.loads(raw) if "application/json" in received["Content-Type"] else raw

    def start(self, request_id="1" * 32):
        self.assertEqual(self.request("POST", "/api/settings", {"enabled": True})[0], 200)
        status, _, result = self.request("POST", "/api/text/tasks", {"input": ORIGINAL, "candidate": CANDIDATE, "request_id": request_id})
        self.assertEqual(status, 202, result)
        return result["task_id"]

    def wait(self, identifier):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            status, _, result = self.request("GET", "/api/text/tasks/" + identifier)
            self.assertEqual(status, 200, result)
            if result["state"] != "RUNNING":
                return result
            time.sleep(.01)
        self.fail("Bounded child did not finish")

    def test_default_off_owner_flag_consent_and_session_gates(self):
        payload = {"input": ORIGINAL, "candidate": CANDIDATE, "request_id": "1" * 32}
        self.assertEqual(self.request("POST", "/api/text/tasks", payload)[2]["error"], "candidate_trial_not_allowed")
        self.controller.call("settings", {"enabled": True})
        self.controller.allow_trials = False
        self.assertEqual(self.request("POST", "/api/text/tasks", payload)[2]["error"], "candidate_trial_not_allowed")
        self.controller.allow_trials = True
        self.assertEqual(self.request("POST", "/api/text/tasks", payload, **{"X-SB-CSRF": "invalid"})[0], 403)
        self.assertEqual(self.request("GET", "/api/text/state", Cookie="")[0], 403)
        payload["candidate"] = {**CANDIDATE, "acknowledged": False}
        self.assertEqual(self.request("POST", "/api/text/tasks", payload)[0], 400)
        self.assertEqual(self.fixture.chats, [])

    def test_actual_child_and_http_preserve_original_and_source(self):
        before = {p.name: p.read_bytes() for p in DEMO.iterdir() if p.is_file()}
        result = self.wait(self.start())
        self.assertEqual((result["state"], result["outcome"]), ("DONE", "DRAFT"))
        self.assertEqual(result["original_input"], ORIGINAL)
        self.assertEqual(reference_payloads(result["draft"])[0], ORIGINAL)
        self.assertFalse(result["final_answer_ready"])
        self.assertEqual(before, {p.name: p.read_bytes() for p in DEMO.iterdir() if p.is_file()})
        self.assertEqual(len(self.fixture.chats), 1)
        self.assertEqual(self.request("GET", "/api/text/state")[2]["recent"][0]["request_id"], "1" * 32)

    def test_lost_ack_replay_is_idempotent_and_conflicting_input_refused(self):
        identifier = self.start()
        self.assertEqual(self.start(), identifier)
        self.wait(identifier)
        self.assertEqual(self.start(), identifier)
        payload = {"input": {**ORIGINAL, "text": "other"}, "candidate": CANDIDATE, "request_id": "1" * 32}
        self.assertEqual(self.request("POST", "/api/text/tasks", payload)[2]["error"], "text_request_id_conflict")
        self.assertEqual(len(self.fixture.chats), 1)

    def test_text_and_source_share_busy_cancel_and_retry(self):
        self.fixture.release.clear()
        identifier = self.start()
        self.assertTrue(self.fixture.entered.wait(3))
        with self.assertRaisesRegex(Refusal, "helper_busy"):
            self.controller.call("start", {"project_id": "starter-demo", "task_kind": "code", "task": "synthetic"})
        with self.assertRaisesRegex(Refusal, "helper_busy"):
            self.controller.call("troubleshoot", {"project_id": "starter-demo", "error_output": "synthetic", "command": ""})
        self.assertEqual(self.request("POST", f"/api/text/tasks/{identifier}/cancel", {})[2]["state"], "CANCELLED")
        self.assertEqual(self.wait(identifier)["original_input"], ORIGINAL)
        self.fixture.release.set()
        self.assertEqual(self.wait(self.start("2" * 32))["outcome"], "DRAFT")

    def test_shared_pause_cancels_text_job_without_losing_original(self):
        self.fixture.release.clear()
        identifier = self.start()
        self.assertTrue(self.fixture.entered.wait(3))
        self.controller.call("settings", {"enabled": False})
        result = self.wait(identifier)
        self.assertEqual(result["state"], "CANCELLED")
        self.assertEqual(result["original_input"], ORIGINAL)
        self.assertNotIn("draft", result)

    def test_expiry_removes_acknowledgement_and_ends_deduplication(self):
        identifier = self.start()
        self.wait(identifier)
        self.controller._session._jobs[identifier].created -= 301
        self.assertEqual(self.request("GET", "/api/text/state")[2]["recent"], [])
        replacement = self.start()
        self.assertNotEqual(replacement, identifier)
        self.assertEqual(self.wait(replacement)["original_input"], ORIGINAL)

    def test_text_parent_deadline_allows_cold_start_but_terminates_at_its_bound(self):
        self.fixture.release.clear()
        identifier = self.start()
        self.assertTrue(self.fixture.entered.wait(3))
        job = self.controller._session._jobs[identifier]
        job.created -= 50
        self.assertEqual(self.request("GET", "/api/text/tasks/" + identifier)[2]["state"], "RUNNING")
        job.created -= 27
        result = self.wait(identifier)
        self.assertEqual(result["state"], "TIMED_OUT")
        self.assertEqual(result["original_input"], ORIGINAL)
        self.assertIsNotNone(job.process.poll())

    def test_platform_assets_use_existing_security_headers_and_no_external_assets(self):
        for path in ("/platform", "/platform.js", "/platform.css"):
            status, headers, raw = self.request("GET", path)
            self.assertEqual(status, 200)
            self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
            self.assertEqual(headers["Cache-Control"], "no-store")
            self.assertEqual(raw, (ASSETS / ("platform.html" if path == "/platform" else path[1:])).read_bytes())
        self.assertNotIn(b"localStorage", (ASSETS / "platform.js").read_bytes())


if __name__ == "__main__":
    unittest.main()
