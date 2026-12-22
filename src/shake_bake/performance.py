"""Reproducible comparisons for explicitly archived synthetic runs."""
from collections import defaultdict
import math
import re
from statistics import median

from .contracts import Refusal

WORKLOADS = {
    "code": (
        ("Return only the Python value of len(set([1, 1, 3])).", "2"),
        ("Return only the output of Python print('alpha'[1:4]).", "lph"),
        ("Return only the Python integer from sum(range(2, 7, 2)).", "12")),
    "troubleshoot": (
        ("Log: WARN retry, ERROR E42 timeout, INFO end. Return only the error ID.", "E42"),
        ("Trace: File draft.py line 37: ValueError. Return only the line number.", "37"),
        ("Exit status 1. Cause absent. Return the cause, or UNKNOWN if absent. No prose.", "UNKNOWN")),
    "documents": (
        ("Note v1: budget 80. Signed v2 replaces v1: budget 72. Return only current digits.", "72"),
        ("Memo: Review pending. Publication on HOLD. Return only the publication state.", "HOLD"),
        ("Report: March 6, April 9, May missing. Return May or UNKNOWN. No prose.", "UNKNOWN")),
    "search": (
        ("Index: A=red clay; B=blue clay; C=blue sand. Return only the ID of blue clay.", "B"),
        ("Records: north KS-81, south KS-18. Return only the northern record ID.", "KS-81"),
        ("Index: rain R3, wind W4. Return snow ID or UNKNOWN. No prose.", "UNKNOWN")),
}


def observed(rows, planned):
    completed = [r for r in rows if r["status"] in ("pass", "mismatch")]
    times = [r["ms"] for r in completed if type(r.get("ms")) in (int, float)
             and math.isfinite(r["ms"]) and r["ms"] >= 0]
    return (sum(r["status"] == "pass" for r in rows),
            median(times) if len(times) == planned else None)


def analyze(records):
    groups = defaultdict(list)
    seen = set()
    for run in sorted(records, key=lambda r: r["started"], reverse=True):
        if run["sha256"] in seen or run.get("running") or run.get("error") == "cancelled":
            continue
        seen.add(run["sha256"])
        suite = run["suite"]
        key = (run["engine"], run["model"], run.get("digest"), suite,
               run.get("temperature"), run.get("limit"), run.get("samples") is not None)
        rows = run["rows"]
        if suite == "workloads-v1":
            for kind in WORKLOADS:
                subset = [r for r in rows if r["case"] == kind]
                if subset or run.get("error"):
                    groups[key + (kind, 3)].append((run, *observed(subset, 3)))
        elif suite == "synthetic-v1":
            groups[key + ("short", 12)].append((run, *observed(rows, 12)))
        elif suite == "retrieval-v1":
            for row in rows:
                groups[key + (str(row["size_k"]), 1)].append((run, *observed([row], 1)))
    results = []
    for key, history in groups.items():
        engine, model, identity, suite, temp, limit, monitored, kind, planned = key
        latest, exact, ms = history[0]
        prior = history[1:4]
        base_ms = base_exact = None
        flags = []
        if len(prior) >= 2:
            base_exact = median(x[1] for x in prior)
            if exact < base_exact:
                flags.append("accuracy")
            timings = [x[2] for x in prior if x[2] is not None]
            if len(timings) >= 2:
                base_ms = median(timings)
                if ms is not None and ms >= base_ms * 1.25 and ms - base_ms >= 100:
                    flags.append("latency")
        if ms is None or latest.get("error") in ("model_changed", "engine_unavailable") or (
                latest.get("error") and suite == "synthetic-v1"):
            flags.append("incomplete")
        stable = (len(prior) >= 2 and not flags and exact == planned
                  and all(n == planned and t is not None and not r.get("error")
                          for r, n, t in prior[:2]))
        results.append(dict(engine=engine, model=model, digest=identity, suite=suite,
                            workload=kind, monitored=monitored, count=len(history), planned=planned,
                            exact=exact, ms=ms, baseline_ms=base_ms, baseline_exact=base_exact,
                            flags=flags, stable=stable, started=latest["started"],
                            receipt=latest["sha256"], recommended=False))
    # Never substitute an older good series for a newer, failed measurement.
    newest = {}
    for row in results:
        newest.setdefault((row["workload"], row["engine"], row["model"]), row)
    for kind in {r["workload"] for r in results}:
        eligible = [r for r in newest.values() if r["workload"] == kind and r["stable"]]
        if eligible:
            min(eligible, key=lambda r: (r["ms"], r["engine"], r["model"]))["recommended"] = True
    return results


def compare(records):
    try:
        return analyze(records)
    except (TypeError, KeyError, ValueError, AttributeError, OverflowError):
        raise Refusal("invalid_benchmark_history") from None


def route_signals(records, kind):
    """Only Ollama can receive approved source. Never trust alias-only advice."""
    hints = {}
    for row in compare(records):
        if (row["engine"] != "Ollama" or row["workload"] != kind
                or row["suite"] != "workloads-v1" or not row["digest"]
                or not re.fullmatch("[a-f0-9]{64}", row["digest"])):
            continue
        key = row["model"] + "@" + row["digest"]
        if key in hints:
            continue
        if ("accuracy" in row["flags"] or "incomplete" in row["flags"]
                or (row["count"] >= 3 and row["exact"] < row["planned"])):
            hints[key] = "hold"
        elif "latency" in row["flags"]:
            hints[key] = "slow"
        elif row["stable"]:
            hints[key] = row["ms"]
        else:
            hints[key] = None
    return hints
