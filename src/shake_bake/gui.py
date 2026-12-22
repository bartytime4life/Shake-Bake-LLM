"""Local browser workbench; no external assets, cloud client or automatic downloads."""

import argparse
from concurrent.futures import Future
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import queue
import re
import secrets
import socket
import sys
import threading
import time
from urllib.parse import urlsplit
import webbrowser

from . import __version__
from .engine_evidence import archive
from .performance import compare, route_signals
from .engine_lab import EngineLab, ENGINES, inventory
from .collector import _read_owner_policy
from .contracts import Refusal
from .capabilities import computer_snapshot
from .doctor import inspect_model
from .helper import HelperSession
from .preferences import LocalPreferences, default_state_directory
from .routing import eligible_profiles, pipeline_id, validate_policy
from .shared import ConnectionPublication
from .failure_runner import MAX_FAILURE_INPUT_BYTES
from .failure_service import run_failure_location
from .screening import screen_failure
from .task_protocol import MAX_TASK_INPUT_BYTES
from .worker import local_inventory, parse_json

ASSETS = Path(__file__).resolve().parent / "web"
DEFAULT_POLICY = Path(__file__).resolve().parent / "default-policy.json"
DEMO = Path(__file__).resolve().parent / "demo"
CONTROLLER_TIMEOUT_SECONDS = 8


class Controller:
    """One persistent owner thread supervises children across short HTTP requests."""

    def __init__(self, projects, policy_path=DEFAULT_POLICY, port=11434, *, allow_trials=False, state_directory=None,
                 speech_executable=None, speech_model=None):
        if (speech_executable is None) != (speech_model is None):
            raise Refusal("speech_configuration_pair_required")
        self.projects = dict(projects)
        self.lab_path = (Path(state_directory) if state_directory else default_state_directory()) / "teaching"
        self.lab_path = self.lab_path.absolute()
        self.project_labels = {name: name.replace("-", " ").title() for name in projects}
        self._protected_paths = [Path(policy_path).resolve(), self.lab_path.resolve()]
        if state_directory is not None:
            self._protected_paths.append(Path(state_directory).resolve())
        self.policy_path = Path(policy_path)
        self.ollama_port = port
        self.engine_state = Path(state_directory).expanduser().absolute() if state_directory is not None else None
        self._preferences = LocalPreferences(state_directory, projects.values()) if state_directory is not None else None
        self.disabled = not self._preferences.enabled if self._preferences is not None else False
        self.allow_trials = allow_trials
        self.records = {}
        self.text_records = {}
        self.inventory_status = {"state": "not_checked", "models": []}
        self._queue = queue.Queue(maxsize=32)
        try:
            self._session = HelperSession(projects, policy_path=policy_path, port=port)
        except Exception:
            if self._preferences is not None:
                self._preferences.close()
            raise
        # The helper validates and resolves owner-selected roots once. Reuse
        # those exact roots for browser state and failure checks too; retaining
        # a launch-time symlink here would disagree with the source-brief scope.
        self.projects = self._session.approved_project_roots()
        try:
            from .speech import SpeechBackend, SpeechSession
            backend = SpeechBackend(speech_executable, speech_model, roots=self.projects.values()) if speech_executable else None
            self._speech = SpeechSession(backend, self._session._scratch)
            if backend:
                self._protected_paths.extend(backend.paths)
        except Exception:
            self._session.close()
            if self._preferences is not None:
                self._preferences.close()
            raise
        self._thread = threading.Thread(target=self._run, daemon=True, name="shake-bake-owner")
        self._thread.start()

    def _run(self):
        try:
            while True:
                item = self._queue.get()
                if item is None:
                    break
                future, operation, payload = item
                if not future.set_running_or_notify_cancel():
                    item = future = payload = None
                    continue
                try:
                    future.set_result(self._handle(operation, payload))
                except Exception as error:
                    future.set_exception(error)
                finally:
                    # Do not retain the previous request (including voice PCM)
                    # in an idle owner-thread frame while waiting for new work.
                    item = future = payload = None
        finally:
            try:
                self._speech.close()
            finally:
                try:
                    self._session.close()
                finally:
                    if self._preferences is not None:
                        self._preferences.close()

    def call(self, operation, payload=None):
        if not self._thread.is_alive():
            raise Refusal("workbench_closed")
        future = Future()
        try:
            self._queue.put_nowait((future, operation, payload))
        except queue.Full:
            raise Refusal("workbench_busy") from None
        try:
            return future.result(timeout=CONTROLLER_TIMEOUT_SECONDS)
        except TimeoutError:
            # A queued start/settings request must not execute after its caller
            # already received a timeout. Running operations retain their bounds.
            future.cancel()
            raise Refusal("workbench_request_timeout") from None

    def _policy(self):
        try:
            resolved = self.policy_path.resolve()
            if any(root.resolve() == resolved or root.resolve() in resolved.parents for root in self.projects.values()):
                raise Refusal("routing_policy_inside_source")
            policy = validate_policy(parse_json(_read_owner_policy(self.policy_path).decode()))
            profiles = []
            fingerprint = pipeline_id()
            for kind in ("code", "troubleshoot", "documents", "search"):
                eligible, rejected = eligible_profiles(policy, kind, fingerprint)
                eligible_ids = {p["id"] for p in eligible}
                reasons = dict(rejected)
                for profile in policy["profiles"]:
                    if profile["task_kind"] == kind:
                        profiles.append({"id": profile["id"], "model": profile["model"], "task_kind": kind,
                                         "status": "review_record_valid" if profile["id"] in eligible_ids else profile["status"],
                                         "reason": reasons.get(profile["id"]), "evaluation": profile["evaluation"]})
            return {"enabled": policy["enabled"], "profiles": profiles, "error": None}
        except (Refusal, OSError, UnicodeError):
            return {"enabled": False, "profiles": [], "error": "policy_unavailable"}

    def _result(self, identifier):
        result = self._session.get_result(identifier)
        result["project_id"] = self.records.get(identifier, {}).get("project_id")
        result["created_at"] = self.records.get(identifier, {}).get("created")
        result["task_kind"] = self.records.get(identifier, {}).get("task_kind", "code")
        result["entry_point"] = self.records.get(identifier, {}).get("entry_point", "workspace")
        if result["state"] == "DONE":
            result["evidence"] = [self._session.fetch_evidence(identifier, item["evidence_id"]) for item in result.get("evidence", [])]
        return result

    def _adapter(self, payload):
        method, arguments, projects = payload["method"], payload["arguments"], payload["projects"]
        if not isinstance(arguments, dict):
            raise Refusal("invalid_shared_request")
        if method == "list_projects" and not arguments:
            return {"mode": "shared_accuracy_routed", "projects": sorted(projects),
                    "local_ai_paused": self.disabled or not self._policy()["enabled"], "max_active_tasks": 1}
        if method == "start_task":
            if set(arguments) != {"project_id", "task", "task_kind"} or arguments["project_id"] not in projects:
                raise Refusal("project_not_permitted")
            return self._start(arguments, entry_point="assistant")
        expected = {"task_id", "evidence_id"} if method == "fetch_evidence" else {"task_id"}
        if method not in ("get_result", "fetch_evidence", "cancel_task") or set(arguments) != expected:
            raise Refusal("invalid_shared_request")
        identifier = arguments["task_id"]
        if not isinstance(identifier, str) or self.records.get(identifier, {}).get("project_id") not in projects:
            raise Refusal("task_not_permitted")
        if method == "fetch_evidence":
            return self._session.fetch_evidence(identifier, arguments["evidence_id"])
        if method == "cancel_task":
            return self._session.cancel_task(identifier)
        result = self._session.get_result(identifier)
        result["task_kind"] = self.records[identifier]["task_kind"]
        result["entry_point"] = self.records[identifier].get("entry_point", "workspace")
        return result

    def _start(self, payload, *, entry_point="workspace"):
        required = {"project_id", "task", "task_kind"}
        if not isinstance(payload, dict) or set(payload) not in (required, required | {"candidate"}):
            raise Refusal("invalid_task_request")
        candidate = payload.get("candidate")
        if candidate is not None and (not self.allow_trials or self.disabled or not self._policy()["enabled"]):
            raise Refusal("candidate_trial_not_allowed")
        if self._speech.busy():
            raise Refusal("helper_busy")
        signals = None
        if (getattr(self, "engine_lab", False) and self.engine_state and not self.disabled
                and candidate is None and self._policy()["enabled"]):
            try:
                signals = route_signals(archive(self.engine_state), payload["task_kind"])
            except Refusal:
                signals = {"history_error": True}
        started = self._session.start_task(payload["project_id"], payload["task"], task_kind=payload["task_kind"], disabled=self.disabled, candidate=candidate, signals=signals)
        self.records[started["task_id"]] = {"project_id": payload["project_id"], "task_kind": payload["task_kind"],
                                           "task": payload["task"], "created": time.time(), "entry_point": entry_point}
        while len(self.records) > 8:
            del self.records[next(iter(self.records))]
        return started

    def _handle(self, operation, payload):
        if operation == "lab":
            from .lab import dispatch
            return dispatch(self.lab_path, [*self.projects.values(), ASSETS.parents[2]], payload)
        if operation == "voice_state":
            return {**self._speech.state(), "local_ai_enabled": not self.disabled and self._policy()["enabled"]}
        if operation == "voice_start":
            if self.disabled or not self._policy()["enabled"]:
                raise Refusal("local_ai_disabled")
            for identifier in (*self.records, *self.text_records):
                try:
                    if self._session.get_result(identifier)["state"] == "RUNNING":
                        raise Refusal("helper_busy")
                except Refusal as error:
                    if error.code == "helper_busy":
                        raise
            return self._speech.start(payload)
        if operation == "voice_result":
            return self._speech.get(payload)
        if operation == "voice_discard":
            return self._speech.discard(payload)
        if operation == "text_state":
            recent = []
            for identifier in list(self.text_records):
                try:
                    result = self._session.get_result(identifier)
                except Refusal:
                    del self.text_records[identifier]
                    continue
                recent.append({"task_id": identifier, "state": result["state"],
                               "request_id": self.text_records[identifier]["request_id"]})
            return {"version": __version__, "local_ai_enabled": not self.disabled and self._policy()["enabled"],
                    "allow_candidate_trials": self.allow_trials, "recent": recent,
                    "input_bytes_cap": 6000, "qualification": "unqualified_candidate"}
        if operation == "text_start":
            if self.disabled or not self.allow_trials or not self._policy()["enabled"]:
                raise Refusal("candidate_trial_not_allowed")
            if (not isinstance(payload, dict) or set(payload) != {"input", "candidate", "request_id"}
                    or not isinstance(payload["request_id"], str) or not re.fullmatch(r"[a-f0-9]{32}", payload["request_id"])):
                raise Refusal("invalid_text_request")
            from .text_prepare import input_identity, validate_candidate
            identity = input_identity(payload["input"])
            validate_candidate(payload["candidate"], self.ollama_port)
            for identifier, record in self.text_records.items():
                if record["request_id"] == payload["request_id"]:
                    if record["input_sha256"] != identity or record["candidate"] != payload["candidate"]:
                        raise Refusal("text_request_id_conflict")
                    result = self._session.get_result(identifier)
                    return {"task_id": identifier, "state": result["state"], "mode": "platform_text_trial"}
            if self._speech.busy():
                raise Refusal("helper_busy")
            result = self._session.start_text_task(payload["input"], payload["candidate"])
            self.text_records[result["task_id"]] = {"request_id": payload["request_id"], "input_sha256": identity,
                                                    "candidate": dict(payload["candidate"])}
            while len(self.text_records) > 8:
                del self.text_records[next(iter(self.text_records))]
            return result
        if operation in ("text_result", "text_cancel"):
            if not isinstance(payload, str) or payload not in self.text_records:
                raise Refusal("unknown_or_expired_task")
            return self._session.get_result(payload) if operation == "text_result" else self._session.cancel_task(payload)
        if operation == "adapter":
            return self._adapter(payload)
        if operation == "connect_project":
            if (not isinstance(payload, dict) or set(payload) != {"label", "path"}
                    or not isinstance(payload["label"], str) or not isinstance(payload["path"], str)):
                raise Refusal("invalid_project_connection")
            label = payload["label"].strip() or Path(payload["path"]).name
            if not 1 <= len(label) <= 80 or any(ord(c) < 32 for c in label):
                raise Refusal("invalid_project_label")
            try:
                path = Path(payload["path"]).expanduser()
                if not path.is_absolute():
                    raise Refusal("absolute_project_path_required")
                resolved = path.resolve(strict=True)
                if any(resolved == protected or resolved in protected.parents for protected in self._protected_paths):
                    raise Refusal("project_contains_private_settings")
            except Refusal:
                raise
            except (OSError, RuntimeError, ValueError):
                raise Refusal("invalid_project_root") from None
            name = re.sub(r"[^a-z0-9]+", "-", label.casefold()).strip("-")[:35] or "project"
            if not name[0].isalpha():
                name = "project-" + name
            if name in self.projects:
                name = name[:38] + "-" + secrets.token_hex(4)
            descriptor = self._session.add_project(name, resolved, protected_paths=self._protected_paths)
            self.projects[name] = Path(descriptor["path"])
            self.project_labels[name] = label
            return {**descriptor, "project_id": name, "label": label, "read_only": True,
                    "persistent": False}
        if operation == "troubleshoot":
            if self._speech.busy():
                raise Refusal("helper_busy")
            if (not isinstance(payload, dict) or set(payload) not in (
                    {"project_id", "error_output", "command"},
                    {"project_id", "error_output", "command", "working_directory"})
                    or not isinstance(payload["project_id"], str) or payload["project_id"] not in self.projects):
                raise Refusal("project_not_allowed")
            for identifier in (*self.records, *self.text_records):
                try:
                    if self._session.get_result(identifier)["state"] == "RUNNING":
                        raise Refusal("helper_busy")
                except Refusal as error:
                    if error.code == "helper_busy":
                        raise
            project_id = payload["project_id"]
            result = run_failure_location(self.projects[project_id], payload["error_output"],
                                          payload["command"], scratch=self._session._scratch,
                                          working_directory=payload.get("working_directory", ""))
            result["project"] = {"id": project_id, "label": self.project_labels[project_id],
                                 "path": str(self.projects[project_id])}
            result["screening"] = screen_failure(result)
            return result
        if operation == "state":
            recent = []
            for identifier, metadata in list(self.records.items()):
                try:
                    result = self._session.get_result(identifier)
                except Refusal as error:
                    if error.code != "unknown_or_expired_task":
                        raise
                    # Drop the duplicate request when the helper expires its job.
                    del self.records[identifier]
                    continue
                outcome = result.get("outcome")
                recent.append({**metadata, "task_id": identifier, "state": result["state"],
                               "outcome": outcome,
                               "evidence_available": result["state"] == "DONE" and outcome in ("ANSWER", "ABSTAIN") and bool(result.get("evidence"))})
            policy = self._policy()
            return {"version": __version__, "projects": [{"id": name, "label": self.project_labels.get(name, name), "path": str(root), "demo": root == DEMO} for name, root in self.projects.items()],
                    "local_ai_enabled": not self.disabled and policy["enabled"], "policy": policy,
                    "local_ai_preference_persistent": self._preferences is not None,
                    "recent": list(reversed(recent)), "inventory": self.inventory_status,
                    "allow_candidate_trials": self.allow_trials, "pipeline_id": pipeline_id(),
                    "catalog": json.loads((ASSETS / "models.json").read_text())}
        if operation == "start":
            return self._start(payload)
        if operation == "result":
            return self._result(payload)
        if operation == "cancel":
            return self._session.cancel_task(payload)
        if operation == "settings":
            if not isinstance(payload, dict) or set(payload) != {"enabled"} or type(payload["enabled"]) is not bool:
                raise Refusal("invalid_settings")
            failure = None
            if self._preferences is not None:
                try:
                    self._preferences.save(payload["enabled"])
                except Refusal as error:
                    failure = error
            self.disabled = failure is not None or not payload["enabled"]
            if self.disabled:
                self._speech.pause()
                for identifier in (*self.records, *self.text_records):
                    try:
                        self._session.cancel_task(identifier)
                    except Refusal:
                        pass
            if failure is not None:
                raise failure
            return {"enabled": not self.disabled and self._policy()["enabled"], "persisted": self._preferences is not None}
        if operation == "inventory":
            if self.disabled:
                return {"state": "paused", "models": []}
            try:
                inventory = local_inventory(self.ollama_port, time.monotonic()+5)
                self.inventory_status = {"state": "connected", "models": [{"name": name, "digest": digest} for name, digest in inventory.items()]}
            except Refusal:
                self.inventory_status = {"state": "unavailable", "models": []}
            return self.inventory_status
        if operation == "computer":
            if payload != {}:
                raise Refusal("invalid_readiness_request")
            return computer_snapshot()
        if operation == "inspect_model":
            if self.disabled or not self._policy()["enabled"]:
                raise Refusal("local_ai_disabled")
            if not isinstance(payload, dict) or set(payload) != {"model", "digest"}:
                raise Refusal("invalid_readiness_request")
            if not isinstance(payload["digest"], str) or not re.fullmatch(r"[a-f0-9]{64}", payload["digest"]):
                raise Refusal("invalid_expected_digest")
            return inspect_model(payload["model"], self.ollama_port, expected_digest=payload["digest"])
        raise Refusal("unknown_operation")

    def close(self):
        self._queue.put(None, timeout=2)
        self._thread.join(timeout=4)
        if self._thread.is_alive():
            raise RuntimeError("workbench owner did not stop")


class WorkbenchServer(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 8

    def __init__(self, address, controller, *, max_connections=8, idle_seconds=3, connection_seconds=12, adapter_projects=None):
        if address[0] != "127.0.0.1":
            raise Refusal("loopback_ui_required")
        if (type(max_connections) is not int or not 1 <= max_connections <= 32 or
            any(type(value) not in (int, float) or not math.isfinite(value) or not 0 < value <= 30
                for value in (idle_seconds, connection_seconds))):
            raise Refusal("invalid_connection_limits")
        self.max_connections = max_connections
        self.idle_seconds = idle_seconds
        self.connection_seconds = connection_seconds
        self._connections = {}
        self._connections_lock = threading.Lock()
        self.controller = controller
        self.lab = EngineLab(getattr(controller, "ollama_port", 11434),
                             lambda: getattr(controller, "engine_lab", False)
                             and not controller.disabled and controller._policy()["enabled"])
        if adapter_projects is not None and (not isinstance(adapter_projects, (tuple, list)) or not adapter_projects or
            any(not isinstance(name, str) or name not in controller.projects for name in adapter_projects)):
            raise Refusal("invalid_adapter_projects")
        self.adapter_projects = tuple(adapter_projects or ())
        self.adapter_token = secrets.token_urlsafe(32) if adapter_projects is not None else None
        self.session_token = secrets.token_urlsafe(32)
        self.csrf_token = secrets.token_urlsafe(32)
        super().__init__(address, Handler)
        # Browsers scope cookies by host and path, not port. Use the bound port
        # (including an OS-selected port) so another local workbench cannot
        # replace this instance's cookie when its page is opened.
        self.session_cookie_name = f"sb_session_{self.server_port}"
        self.origins = {f"http://127.0.0.1:{self.server_port}", f"http://localhost:{self.server_port}"}
        self.hosts = {urlsplit(origin).netloc for origin in self.origins}

    def process_request(self, request, client_address):
        with self._connections_lock:
            admitted = len(self._connections) < self.max_connections
            if admitted:
                self._connections[request] = time.monotonic() + self.connection_seconds
        if not admitted:
            # Do not allocate a handler or wait on an overloaded connection.
            try:
                request.setblocking(False)
                request.send(b"HTTP/1.0 503 Service Unavailable\r\nContent-Length: 0\r\nConnection: close\r\nRetry-After: 1\r\nCache-Control: no-store\r\n\r\n")
            except OSError:
                pass
            self.shutdown_request(request)
            return
        try:
            request.settimeout(self.idle_seconds)
            super().process_request(request, client_address)
        except Exception:
            with self._connections_lock:
                self._connections.pop(request, None)
            self.shutdown_request(request)
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            with self._connections_lock:
                self._connections.pop(request, None)

    @staticmethod
    def _disconnect(request):
        try:
            request.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

    def service_actions(self):
        super().service_actions()
        now = time.monotonic()
        with self._connections_lock:
            expired = [request for request, deadline in self._connections.items() if now >= deadline]
        # An absolute deadline catches header/body drips that reset idle timers.
        # Main serve_forever polls at 0.2 s; deadlines are cooperative, not realtime.
        for request in expired:
            self._disconnect(request)

    def server_close(self):
        with self._connections_lock:
            active = tuple(self._connections)
        for request in active:
            self._disconnect(request)
        super().server_close()

    def handle_error(self, request, client_address):
        if isinstance(sys.exc_info()[1], (TimeoutError, ConnectionError, OSError)):
            return
        super().handle_error(request, client_address)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *args):
        pass

    def _send(self, status, content, mime="application/json; charset=utf-8", cookie=False):
        raw = content if isinstance(content, bytes) else json.dumps(content, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "microphone=(self), camera=(), display-capture=()")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        if cookie:
            self.send_header("Set-Cookie", f"{self.server.session_cookie_name}={self.server.session_token}; HttpOnly; SameSite=Strict; Path=/")
        self.end_headers()
        try:
            self.wfile.write(raw)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _allowed(self, post=False):
        if self.headers.get("Host") not in self.server.hosts:
            return False
        origin = self.headers.get("Origin")
        if origin is not None and origin not in self.server.origins:
            return False
        try:
            cookie = SimpleCookie(self.headers.get("Cookie", ""))
            token = cookie.get(self.server.session_cookie_name)
            authenticated = token and secrets.compare_digest(token.value, self.server.session_token)
        except Exception:
            authenticated = False
        if not authenticated or self.headers.get("Sec-Fetch-Site") == "cross-site":
            return False
        try:
            return not post or (origin in self.server.origins and secrets.compare_digest(self.headers.get("X-SB-CSRF", ""), self.server.csrf_token))
        except TypeError:
            return False

    def do_GET(self):
        if self.headers.get("Host") not in self.server.hosts:
            self._send(403, {"error": "host_not_allowed"}); return
        path = urlsplit(self.path).path
        static = {"/": ("index.html", "text/html; charset=utf-8"), "/styles.css": ("styles.css", "text/css; charset=utf-8"), "/optimizer.js": ("optimizer.js", "text/javascript; charset=utf-8"), "/app.js": ("app.js", "text/javascript; charset=utf-8"), "/troubleshoot.js": ("troubleshoot.js", "text/javascript; charset=utf-8")}
        static.update({"/lab": ("lab.html", "text/html; charset=utf-8"),
                       "/lab.js": ("lab.js", "text/javascript; charset=utf-8"),
                       "/lab.css": ("lab.css", "text/css; charset=utf-8"),
                       "/bench.js": ("bench.js", "text/javascript; charset=utf-8"),
                       "/bench.css": ("bench.css", "text/css; charset=utf-8"),
                       "/engines": ("engines.html", "text/html; charset=utf-8"),
                       "/engines.css": ("engines.css", "text/css; charset=utf-8"),
                       "/engines.js": ("engines.js", "text/javascript; charset=utf-8"),
                       "/platform": ("platform.html", "text/html; charset=utf-8"),
                       "/platform.js": ("platform.js", "text/javascript; charset=utf-8"),
                       "/voice.js": ("voice.js", "text/javascript; charset=utf-8"),
                       "/voice-worklet.js": ("voice-worklet.js", "text/javascript; charset=utf-8"),
                       "/phoenix.js": ("phoenix.js", "text/javascript; charset=utf-8"),
                       "/phoenix.css": ("phoenix.css", "text/css; charset=utf-8"),
                       "/phoenix.webp": ("phoenix.webp", "image/webp"),
                       "/platform.css": ("platform.css", "text/css; charset=utf-8")})
        for name in ("folder", "clock", "document", "copy", "download", "chevron-down", "map-pin", "x-mark"):
            static[f"/icons/{name}.svg"] = (f"icons/{name}.svg", "image/svg+xml")
        if path in static:
            name, mime = static[path]
            self._send(200, (ASSETS / name).read_bytes(), mime, cookie=path in ("/", "/platform", "/lab", "/engines")); return
        if not self._allowed():
            self._send(403, {"error": "session_required"}); return
        try:
            if path == "/api/engines":
                self._send(200, {"csrf_token": self.server.csrf_token, "last": self.server.lab.snapshot(), "enabled": self.server.lab.allowed()})
            elif path == "/api/state":
                state = self.server.controller.call("state")
                state["csrf_token"] = self.server.csrf_token
                state["shared_native"] = self.server.adapter_token is not None
                self._send(200, state)
            elif path == "/api/text/state":
                self._send(200, {**self.server.controller.call("text_state"), "csrf_token": self.server.csrf_token})
            elif re.fullmatch(r"/api/text/tasks/[a-f0-9]{32}", path):
                self._send(200, self.server.controller.call("text_result", path.rsplit("/", 1)[-1]))
            elif path == "/api/voice/state":
                self._send(200, self.server.controller.call("voice_state"))
            elif re.fullmatch(r"/api/voice/tasks/[a-f0-9]{32}", path):
                self._send(200, self.server.controller.call("voice_result", path.rsplit("/", 1)[-1]))
            elif re.fullmatch(r"/api/tasks/[a-f0-9]{32}", path):
                self._send(200, self.server.controller.call("result", path.rsplit("/", 1)[-1]))
            else:
                self._send(404, {"error": "not_found"})
        except Refusal as error:
            self._send(400, {"error": error.code})
        except Exception:
            self._send(503, {"error": "workbench_unavailable"})

    def do_POST(self):
        shared = urlsplit(self.path).path == "/api/helper"
        try:
            shared_allowed = (self.headers.get("Host") in self.server.hosts and self.server.adapter_token is not None and
                              self.headers.get("Origin") is None and self.headers.get("Sec-Fetch-Site") is None and
                              secrets.compare_digest(self.headers.get("Authorization", ""), "Bearer " + self.server.adapter_token))
        except TypeError:
            shared_allowed = False
        if (shared and not shared_allowed) or (not shared and not self._allowed(post=True)):
            self._send(403, {"error": "request_not_allowed"}); return
        try:
            if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
                raise Refusal("json_required")
            length = int(self.headers.get("Content-Length", "0"))
            path = urlsplit(self.path).path
            request_limit = MAX_FAILURE_INPUT_BYTES if path == "/api/troubleshoot" else MAX_TASK_INPUT_BYTES
            if path == "/api/lab":
                request_limit = 512 * 1024
            if path == "/api/voice/tasks":
                from .speech import MAX_REQUEST_BYTES
                request_limit = MAX_REQUEST_BYTES
            if not 0 < length <= request_limit:
                raise Refusal("request_size")
            self.connection.settimeout(3)
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise Refusal("request_incomplete")
            payload = parse_json(raw.decode("utf-8"))
            path = urlsplit(self.path).path
            if shared:
                if not isinstance(payload, dict) or set(payload) != {"method", "arguments"} or not isinstance(payload["method"], str):
                    raise Refusal("invalid_shared_request")
                try:
                    value = self.server.controller.call("adapter", {**payload, "projects": self.server.adapter_projects})
                except Refusal as error:
                    value = {"outcome": "DENY", "code": error.code}
                self._send(200, {"result": value})
            elif path == "/api/lab":
                self._send(200, self.server.controller.call("lab", payload))
            elif path in ("/api/engines/save", "/api/engines/history"):
                controller = self.server.controller
                if not getattr(controller, "engine_lab", False):
                    raise Refusal("lab_disabled")
                if path.endswith("/history") and payload == {}:
                    runs = archive(controller.engine_state)
                    self._send(200, {"runs": runs, "advice": compare(runs)})
                else:
                    last = self.server.lab.snapshot()
                    if (not path.endswith("/save") or not last or last["running"]
                            or payload != {"sha256": last["sha256"]}):
                        raise Refusal("select_latest_finished_run")
                    saved = archive(controller.engine_state, last)
                    self._send(200, {**saved, "advice": compare(archive(controller.engine_state))})
            elif path == "/api/engines/stop":
                self._send(200, self.server.lab.cancel(payload))
            elif path == "/api/engines/run":
                self._send(202, self.server.lab.start(payload))
            elif path == "/api/engines/models" and payload in [{"engine": e} for e in ENGINES]:
                if not self.server.lab.allowed():
                    raise Refusal("lab_disabled")
                self._send(200, {"models": list(inventory(payload["engine"], self.server.lab.port))})
            elif path == "/api/tasks":
                self._send(202, self.server.controller.call("start", payload))
            elif path == "/api/text/tasks":
                self._send(202, self.server.controller.call("text_start", payload))
            elif path == "/api/voice/tasks":
                self._send(202, self.server.controller.call("voice_start", payload))
            elif re.fullmatch(r"/api/voice/tasks/[a-f0-9]{32}/discard", path) and payload == {}:
                self._send(200, self.server.controller.call("voice_discard", path.split("/")[-2]))
            elif re.fullmatch(r"/api/text/tasks/[a-f0-9]{32}/cancel", path) and payload == {}:
                self._send(200, self.server.controller.call("text_cancel", path.split("/")[-2]))
            elif path == "/api/projects":
                self._send(200, self.server.controller.call("connect_project", payload))
            elif path == "/api/troubleshoot":
                self._send(200, self.server.controller.call("troubleshoot", payload))
            elif path == "/api/settings":
                self._send(200, self.server.controller.call("settings", payload))
            elif path == "/api/inventory" and payload == {}:
                self._send(200, self.server.controller.call("inventory"))
            elif path == "/api/computer":
                self._send(200, self.server.controller.call("computer", payload))
            elif path == "/api/model-check":
                self._send(200, self.server.controller.call("inspect_model", payload))
            elif re.fullmatch(r"/api/tasks/[a-f0-9]{32}/cancel", path) and payload == {}:
                self._send(200, self.server.controller.call("cancel", path.split("/")[-2]))
            else:
                self._send(404, {"error": "not_found"})
        except (Refusal, ValueError, UnicodeError) as error:
            self._send(400, {"error": error.code if isinstance(error, Refusal) else "invalid_request"})
        except Exception:
            self._send(503, {"error": "workbench_unavailable"})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", action="append", help="Approved ID=/absolute/folder; repeat up to eight")
    parser.add_argument("--policy", type=Path, default=DEFAULT_POLICY)
    parser.add_argument("--port", type=int, default=8421)
    parser.add_argument("--ollama-port", type=int, default=11434)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--lab", action="store_true", help="Open the local teaching library")
    parser.add_argument("--platform", action="store_true", help="Open the Platform workspace; local drafts require acknowledged candidate trials")
    parser.add_argument("--speech-executable", type=Path, help="Absolute path to trusted local whisper.cpp whisper-cli; requires --speech-model")
    parser.add_argument("--speech-model", type=Path, help="Absolute path to local GGML speech weights; no automatic download")
    parser.add_argument("--state-dir", type=Path, help="Private settings directory outside approved source; defaults to XDG state storage")
    parser.add_argument("--engine-lab", action="store_true", help="Enable synthetic loopback engine tests when local AI is enabled")
    parser.add_argument("--allow-candidate-trials", action="store_true", help="Allow acknowledged pinned model trials; never qualifies a candidate")
    parser.add_argument("--connection-file", type=Path, help="Publish a private local adapter connection file outside inspected projects")
    parser.add_argument("--adapter-project", action="append", help="Project ID permitted to the adapter; default starter-demo only")
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535 or not 1 <= args.ollama_port <= 65535:
        parser.error("--port and --ollama-port must be between 1 and 65535")
    if args.adapter_project and args.connection_file is None:
        parser.error("--adapter-project requires --connection-file")
    if (args.speech_executable is None) != (args.speech_model is None):
        parser.error("--speech-executable and --speech-model must be provided together")
    projects = {"starter-demo": DEMO}
    for entry in args.project or []:
        name, separator, path = entry.partition("=")
        if not separator or not Path(path).is_absolute() or name in projects:
            parser.error("use distinct ID=/absolute/folder entries")
        projects[name] = Path(path)
    try:
        controller = Controller(projects, args.policy, args.ollama_port, allow_trials=args.allow_candidate_trials,
                                state_directory=args.state_dir if args.state_dir is not None else default_state_directory(),
                                speech_executable=args.speech_executable, speech_model=args.speech_model)
        if args.connection_file is not None:
            controller._protected_paths.append(args.connection_file.resolve())
    except Refusal as error:
        print("The workbench could not start: "+error.code, file=sys.stderr)
        return 2
    server, publication = None, None
    try:
        try:
            controller.engine_lab = args.engine_lab
            server = WorkbenchServer(("127.0.0.1", args.port), controller,
                                     adapter_projects=tuple(args.adapter_project or ["starter-demo"]) if args.connection_file else None)
        except OSError:
            print("That local port is unavailable. Try another with --port.", file=sys.stderr)
            return 2
        if args.connection_file is not None:
            publication = ConnectionPublication(args.connection_file, server.server_port, server.adapter_token, projects.values())
        url = f"http://127.0.0.1:{server.server_port}" + ("/lab" if args.lab else "/platform" if args.platform else "")
        print(f"Local: {url}", flush=True)
        if publication is not None:
            print("Private assistant connection file ready. Actual host integration remains unqualified.", flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever(poll_interval=0.2)
        except KeyboardInterrupt:
            pass
    except (Refusal, OSError) as error:
        print("The shared workbench could not start: " + (error.code if isinstance(error, Refusal) else "local_startup_failed"), file=sys.stderr)
        return 2
    finally:
        try:
            if server is not None:
                server.server_close()
        finally:
            try:
                if publication is not None:
                    publication.close()
            finally:
                controller.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
