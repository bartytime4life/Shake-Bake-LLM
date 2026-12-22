"""Execute only our trusted preparation code in a bounded Linux child."""

import ctypes
import os
import resource
import signal
import sys

from .task_protocol import MAX_TASK_INPUT_BYTES, MAX_TASK_RESULT_BYTES, encode_result


def main() -> int:
    try:
        if sys.platform != "linux" or len(sys.argv) != 2:
            raise RuntimeError("unsupported")
        expected_parent = int(sys.argv[1])
        # Arm before reading any task or source. Catch parent exit before arming.
        if ctypes.CDLL(None, use_errno=True).prctl(1, signal.SIGKILL, 0, 0, 0) != 0:
            raise RuntimeError("parent supervision unavailable")
        if os.getppid() != expected_parent:
            return 1
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_TASK_RESULT_BYTES, MAX_TASK_RESULT_BYTES))
        resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))
        resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
        signal.signal(signal.SIGALRM, signal.SIG_DFL)
        signal.alarm(45)
        raw = sys.stdin.buffer.read(MAX_TASK_INPUT_BYTES + 1)
        if len(raw) > MAX_TASK_INPUT_BYTES:
            raise RuntimeError("oversized request")
        from .briefing import build_brief
        from .contracts import Refusal
        from .worker import parse_json
        from pathlib import Path
        request = parse_json(raw.decode("utf-8"))
        if isinstance(request, dict) and set(request) == {"text_input", "candidate", "port"}:
            from .text_prepare import prepare, RUNNER_SECONDS
            signal.alarm(RUNNER_SECONDS)
            try:
                result = prepare(request["text_input"], request["candidate"], port=request["port"])
            except Refusal as refusal:
                result = {"outcome": "DENY", "code": refusal.code}
            sys.stdout.buffer.write(encode_result(result))
            sys.stdout.buffer.flush()
            return 0
        base = {"root", "task", "model", "port"}
        routed = base | {"policy_path", "task_kind", "disabled"}
        if not isinstance(request, dict) or set(request) not in (base, routed, routed | {"candidate"}, routed | {"signals"}):
            raise RuntimeError("invalid request")
        try:
            if "candidate" in request:
                from .routing import candidate_trial
                decision, brief = candidate_trial(Path(request["root"]), request["task"], request["task_kind"],
                    request["candidate"], port=request["port"])
                result = brief.to_dict()
                result["routing"] = decision.to_dict()
            elif "policy_path" in request:
                from .routing import assist
                decision, brief = assist(Path(request["root"]), request["task"], request["task_kind"],
                                         policy_path=Path(request["policy_path"]), port=request["port"], disabled=request["disabled"],
                                         signals=request.get("signals"))
                result = brief.to_dict()
                result["routing"] = decision.to_dict()
            else:
                result = build_brief(Path(request["root"]), request["task"], model=request["model"], port=request["port"]).to_dict()
        except Refusal as refusal:
            result = {"outcome": "DENY", "code": refusal.code}
        sys.stdout.buffer.write(encode_result(result))
        sys.stdout.buffer.flush()
        return 0
    except Exception:
        print('{"outcome":"ERROR","code":"runner_failed"}')
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
