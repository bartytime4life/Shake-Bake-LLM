"""Paired or three-arm bundled-fixture Ollama trial. Write JSON lines to stdout only."""
import argparse
import json
import time

import run_task_lab as lab
from shake_bake.briefing import build_brief, render_orientation
from shake_bake.contracts import Refusal
from shake_bake.search import SearchLimits
from shake_bake.worker import canonical_model, local_inventory, local_runtime, validate_settings


def measure(root, case, key, model, port, digest, runtime, compact, verify=False):
    started = time.monotonic()
    brief = build_brief(root / "fixtures" / case["id"], case["task"], model=model, port=port,
                        expected_digest=digest, expected_runtime=runtime, compact=compact, verify=verify,
                        limits=SearchLimits(**case["limits"]))
    elapsed = time.monotonic() - started
    note, packet = brief.worker, brief.search.packet
    cited = set(note.evidence_ids if note else ())
    # Only credit anchors visible to the model, even when a cited window was shortened.
    view = note.source_view if note else None
    visible = []
    for i, record in enumerate(packet.evidence if packet else (), 1):
        eid = f"E{i}"
        if eid in cited:
            text = record.text
            if view and eid in view["cut"]:
                text = "".join(text.splitlines(keepends=True)[:view["lines_per_excerpt"]])
            visible.append((record.path, text))
    hits = sum(any(path == a["path"] and a["contains"] in text for path, text in visible)
               for a in key["anchors"])
    audit = brief.verification or {}
    calls = [note.usage if note else {}]
    if verify:
        calls = [audit.get("first_usage", {})]
        if "review_sha256" in audit:
            calls.append(audit.get("second_usage", {}))
        if audit.get("status") == "source_instruction_hold":
            calls = []
    tokens = (sum(u["prompt_eval_count"] + u["eval_count"] for u in calls)
              if all("prompt_eval_count" in u and "eval_count" in u for u in calls) else None)
    arm = "verify" if verify else "compact" if compact else "default"
    return dict(case=case["id"], arm=arm, seconds=elapsed, verification=audit,
                metered_calls=len(calls) if tokens is not None else None,
                outcome=brief.outcome, error=brief.worker_error, snapshot=packet.snapshot_id if packet else None,
                cited_anchors=hits, required_anchors=len(key["anchors"]), tokens=tokens,
                coverage=lab.grade_coverage(brief, key), worker=note.to_dict() if note else None,
                orientation_bytes=len(render_orientation(brief).encode()))


def summarize(rows):
    groups = {arm: [r for r in rows if r["arm"] == arm] for arm in sorted({row["arm"] for row in rows})}
    result = {}
    for arm, group in groups.items():
        failures = sum(r["worker"] is None and r["error"] != "source_instruction_hold" for r in group)
        complete = not failures and all(r["tokens"] is not None for r in group)
        result[arm] = dict(tasks=len(group), failures=failures,
                           calls=sum(r["metered_calls"] for r in group) if complete else None,
                           abstentions=sum(r["outcome"] == "ABSTAIN" for r in group),
                           seconds=sum(r["seconds"] for r in group),
                           tokens=sum(r["tokens"] for r in group) if complete else None,
                           cited_anchors=sum(r["cited_anchors"] for r in group),
                           required_anchors=sum(r["required_anchors"] for r in group))
    base, compact = result["default"], result["compact"]
    if base["tokens"] and compact["tokens"] is not None:
        result["token_saving_fraction"] = 1 - compact["tokens"] / base["tokens"]
    if "verify" in result:
        verified = result["verify"]["tokens"]
        if verified is not None and base["tokens"] and compact["tokens"]:
            result["verify_saving_vs_default"] = 1 - verified / base["tokens"]
            result["verify_saving_vs_compact"] = 1 - verified / compact["tokens"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--port", type=int, default=11434)
    parser.add_argument("--include-verify", action="store_true", help="Rotate all three arms including selective checks.")
    args = parser.parse_args()
    validate_settings(args.model, args.port)
    root, cases, keys, identity = lab.load_dataset()
    deadline = time.monotonic() + 10
    digest = local_inventory(args.port, deadline).get(canonical_model(args.model))
    if not digest:
        raise Refusal("installed_model_required")
    runtime = local_runtime(args.port, deadline)
    print(json.dumps(dict(model=args.model, digest=digest, runtime=runtime, dataset=identity)), flush=True)
    rows = []
    arms = ["default", "compact", "verify"] if args.include_verify else ["default", "compact"]
    for i, case in enumerate(cases):
        fixture = root / "fixtures" / case["id"]
        before = lab.tree_hash(fixture)
        pair = []
        start = i % len(arms)
        for arm in arms[start:] + arms[:start]:
            row = measure(root, case, keys[case["id"]], args.model, args.port, digest, runtime, arm != "default", arm == "verify")
            if lab.tree_hash(fixture) != before:
                raise Refusal("fixture_changed")
            row["fixture_sha256"] = before
            print(json.dumps(row), flush=True)
            pair.append(row)
        if not pair[0]["snapshot"] or len({row["snapshot"] for row in pair}) != 1:
            raise Refusal("unpaired_evidence")
        rows.extend(pair)
    if not lab.dataset_matches(root, identity):
        raise Refusal("dataset_changed")
    summary = summarize(rows)
    print(json.dumps({"summary": summary}))
    required = "verify_saving_vs_default" if args.include_verify else "token_saving_fraction"
    return 0 if required in summary and all(not summary[arm]["failures"] for arm in arms) else 3


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Refusal as exc:
        print(json.dumps({"error": exc.code}))
        raise SystemExit(2)
