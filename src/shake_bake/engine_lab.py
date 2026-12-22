"""Isolated synthetic comparisons. No access to workspace inputs or model routing."""
import json
import re
import threading
import time
from datetime import datetime, timezone

from .contracts import Refusal
from .engine_evidence import digest, observe
from .worker import _request, local_inventory, validate_settings

CASES = {
    "Evidence": ("Report only the gauge ID for Clay. Clay: KS-721. Ford: KS-172.", "KS-721"),
    "Shortage": ("Stock is 4200 units, demand is 6800. Return only the shortage in digits.", "2600"),
    "Structure": ('Return only compact JSON with key status and string value HOLD.', '{"status":"HOLD"}'),
    "Abstain": ("Record: gauge A, flow unknown. Return the flow or UNKNOWN. No prose.", "UNKNOWN"),
}
ENGINES = ("Betelgeuse", "Ollama")


def inventory(engine, port):
    until = time.monotonic() + 4
    if engine == "Ollama":
        models = local_inventory(port, until)
    elif engine == "Betelgeuse":
        data = _request("GET", "/v1/models", None, 18080, until)
        models = {row["id"]: None for row in data["data"]}
    else:
        raise Refusal("unknown_engine")
    return {k: v for k, v in models.items() if isinstance(k, str)
            and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:/+-]{0,159}", k)
            and "cloud" not in k.lower()}


def trial(engine, model, port, prompt, expected):
    messages = [{"role": "user", "content": prompt}]
    body = dict(model=model, messages=messages, stream=False)
    start = time.monotonic()
    if engine == "Ollama":
        body["options"] = dict(temperature=0, num_predict=128)
        result = _request("POST", "/api/chat", body, port, start + 90)
        answer = result["message"]["content"]
        count = result.get("eval_count")
        stop = result.get("done_reason")
        if result.get("done") is not True:
            raise Refusal("incomplete")
    else:
        body.update(temperature=0, max_tokens=128)
        result = _request("POST", "/v1/chat/completions", body, 18080, start + 90)
        choice = result["choices"][0]
        answer = choice["message"]["content"]
        count = (result.get("usage") or {}).get("completion_tokens")
        stop = choice.get("finish_reason")
    elapsed = time.monotonic() - start
    if not isinstance(answer, str):
        raise Refusal("invalid_answer")
    if type(count) is not int or not 0 < count <= 128:
        count = None
    def rounded(value):
        # JSON.stringify serializes integral floats as integers.
        number = round(value, 2)
        return int(number) if number.is_integer() else number

    return dict(status="pass" if answer.strip() == expected and stop == "stop"
                else "mismatch" if stop == "stop" else "incomplete",
                ms=rounded(elapsed * 1000), tokens=count,
                rate=rounded(count / elapsed) if count and elapsed > 0 else None)


class EngineLab:
    def __init__(self, port, allowed):
        self.allowed = allowed
        self.port = port
        self.lock = threading.Lock()
        self.last = None

    def start(self, payload):
        if not self.allowed():
            raise Refusal("lab_disabled")
        if not isinstance(payload, dict) or set(payload) - {"engine", "model", "monitor"} or not (
                {"engine", "model"} <= set(payload) and type(payload.get("monitor", False)) is bool):
            raise Refusal("invalid_run")
        engine, model = payload["engine"], payload["model"]
        if engine not in ENGINES or not isinstance(model, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:/+-]{0,159}", model):
            raise Refusal("invalid_run")
        with self.lock:
            if self.last and self.last["running"]:
                raise Refusal("engine_busy")
            record = dict(engine=engine, model=model, suite="synthetic-v1",
                          started=datetime.now(timezone.utc).isoformat(), rows=[], running=True,
                          digest=None, temperature=0, limit=128, samples=[] if payload.get("monitor") else None)
            self.last = record
            threading.Thread(target=self.run, args=(record,), daemon=True).start()
            return {"started": record["started"]}

    def snapshot(self):
        with self.lock:
            return json.loads(json.dumps(self.last))

    def monitor(self, record, stop):
        start = time.monotonic()
        while not stop.is_set():
            point = observe()
            with self.lock:
                if stop.is_set() or not record["running"]:
                    return
                samples = record["samples"]
                samples.append(dict(ms=round(1000 * (time.monotonic() - start)), **point))
                del samples[:-600]
            stop.wait(1)

    def run(self, record):
        engine, model = record["engine"], record["model"]
        stop = threading.Event()
        try:
            models = inventory(engine, self.port)
            if model not in models:
                raise Refusal("model_unavailable")
            if engine == "Ollama":
                validate_settings(model, self.port)
                info = _request("POST", "/api/show", {"model": model}, self.port,
                                time.monotonic() + 6, response_limit=2097152)
                if info.get("remote_host") or info.get("remote_model") or not info.get("model_info"):
                    raise Refusal("local_model_required")
            with self.lock:
                record["digest"] = models[model]
            if record["samples"] is not None:
                threading.Thread(target=self.monitor, args=(record, stop), daemon=True).start()
            for repeat in range(1, 4):
                for name, (prompt, expected) in CASES.items():
                    if not self.allowed():
                        raise Refusal("lab_disabled")
                    try:
                        row = trial(engine, model, self.port, prompt, expected)
                    except Exception:
                        row = dict(status="error", ms=None, tokens=None, rate=None)
                    with self.lock:
                        record["rows"].append(dict(case=name, repeat=repeat, **row))
                    if row["status"] == "error":
                        raise Refusal("request_failed")
        except Exception as exc:
            with self.lock:
                record["error"] = exc.code if isinstance(exc, Refusal) else "engine_unavailable"
        finally:
            stop.set()
            with self.lock:
                record["running"] = False
                record["sha256"] = digest(record)
