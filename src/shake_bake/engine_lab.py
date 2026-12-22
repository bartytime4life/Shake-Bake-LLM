"""Isolated synthetic comparisons. No access to workspace inputs or model routing."""
import hashlib
import json
import re
import threading
import time
from datetime import datetime, timezone

from .contracts import Refusal
from .performance import WORKLOADS
from .engine_evidence import digest, observe
from .worker import _request, local_inventory, validate_settings

CASES = {
    "Evidence": ("Report only the gauge ID for Clay. Clay: KS-721. Ford: KS-172.", "KS-721"),
    "Shortage": ("Stock is 4200 units, demand is 6800. Return only the shortage in digits.", "2600"),
    "Structure": ('Return only compact JSON with key status and string value HOLD.', '{"status":"HOLD"}'),
    "Abstain": ("Record: gauge A, flow unknown. Return the flow or UNKNOWN. No prose.", "UNKNOWN"),
}
ENGINES = ("Betelgeuse", "Ollama")


STEPS = (4, 16, 32, 64, 128)


def context_case(size):
    if size not in STEPS:
        raise Refusal("invalid_size")
    words = size * 1024
    codes = [hashlib.sha256(f"retrieval-v1/{size}/{i}".encode()).hexdigest()[:8]
             for i in range(3)]
    filler = (" amber stone oak river pine field cloud lake" * (words // 8)).split()
    for pct, key, code in zip((2, 50, 98), "ABC", codes):
        filler[words * pct // 100] = f"\nKEY-{key}={code}\n"
    prompt = ("Read the three labeled keys in this synthetic document.\n" + " ".join(filler)
              + "\nReturn only the values of KEY-A KEY-B KEY-C in order, separated by single spaces.")
    return prompt, " ".join(codes)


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


def trial(engine, model, port, prompt, expected, *, size=None):
    messages = [{"role": "user", "content": prompt}]
    body = dict(model=model, messages=messages, stream=False)
    start = time.monotonic()
    deadline = start + (300 if size else 90)
    limits = {"request_limit": 2 * 1024 * 1024} if size else {}
    if engine == "Ollama":
        body["options"] = dict(temperature=0, num_predict=128)
        result = _request("POST", "/api/chat", body, port, deadline, **limits)
        inputs = result.get("prompt_eval_count")
        answer = result["message"]["content"]
        count = result.get("eval_count")
        stop = result.get("done_reason")
        if result.get("done") is not True:
            raise Refusal("incomplete")
    else:
        body.update(temperature=0, max_tokens=128)
        result = _request("POST", "/v1/chat/completions", body, 18080, deadline, **limits)
        inputs = (result.get("usage") or {}).get("prompt_tokens")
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

    if type(inputs) is not int or inputs <= 0:
        inputs = None
    return dict(input_tokens=inputs, prompt_bytes=len(prompt.encode()), status="pass" if answer.strip() == expected and stop == "stop"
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
        if not isinstance(payload, dict) or set(payload) - {"engine", "model", "monitor", "max_k", "workloads"} or not (
                {"engine", "model"} <= set(payload) and type(payload.get("monitor", False)) is bool):
            raise Refusal("invalid_run")
        maximum = payload.get("max_k", 0)
        if type(maximum) is not int or maximum not in (0, *STEPS):
            raise Refusal("invalid_size")
        workloads = payload.get("workloads", False)
        if type(workloads) is not bool or (workloads and maximum):
            raise Refusal("invalid_run")
        engine, model = payload["engine"], payload["model"]
        if engine not in ENGINES or not isinstance(model, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:/+-]{0,159}", model):
            raise Refusal("invalid_run")
        with self.lock:
            if self.last and self.last["running"]:
                raise Refusal("engine_busy")
            self.cancelled = False
            levels = [k for k in STEPS if k <= maximum]
            record = dict(engine=engine, model=model, suite="workloads-v1" if workloads else "retrieval-v1" if levels else "synthetic-v1",
                          levels=levels, planned=len(levels) or 12,
                          started=datetime.now(timezone.utc).isoformat(), rows=[], running=True,
                          digest=None, temperature=0, limit=128, samples=[] if payload.get("monitor") else None)
            self.last = record
            threading.Thread(target=self.run, args=(record,), daemon=True).start()
            return {"started": record["started"]}

    def cancel(self, payload):
        with self.lock:
            if not self.last or not self.last["running"] or payload != {"started": self.last["started"]}:
                raise Refusal("stale_run")
            self.cancelled = True
            return {"stopping": True}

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
            plan = ([(1, f"{k}K", k) for k in record["levels"]] or
                    [(i, case, None) for i in range(1, 4) for case in CASES])
            if record["suite"] == "workloads-v1":
                plan = [(i, kind, None) for i in range(1, 4) for kind in WORKLOADS]
            for repeat, name, size in plan:
                with self.lock:
                    if self.cancelled:
                        raise Refusal("cancelled")
                if not self.allowed():
                    raise Refusal("lab_disabled")
                if name in WORKLOADS:
                    prompt, expected = WORKLOADS[name][repeat - 1]
                else:
                    prompt, expected = context_case(size) if size else CASES[name]
                start = time.monotonic()
                try:
                    row = trial(engine, model, self.port, prompt, expected, size=size)
                except Exception as error:
                    row = dict(status="error", ms=None, wait_ms=int(1000 * (time.monotonic() - start)),
                               input_tokens=None, tokens=None, rate=None, prompt_bytes=len(prompt.encode()),
                               reason=error.code if isinstance(error, Refusal) else "transport_or_format")
                with self.lock:
                    record["rows"].append(dict(case=name, repeat=repeat, size_k=size, **row))
                if row["status"] == "error":
                    raise Refusal("request_failed")
            if engine == "Ollama" and record["suite"] == "workloads-v1":
                if inventory(engine, self.port).get(model) != record["digest"]:
                    raise Refusal("model_changed")
        except Exception as exc:
            with self.lock:
                record["error"] = exc.code if isinstance(exc, Refusal) else "engine_unavailable"
        finally:
            stop.set()
            with self.lock:
                record["running"] = False
                record["sha256"] = digest(record)
