"""Paired bundled-fixture Ollama trial. Write JSON lines to stdout only."""
import argparse
import json
import time

import run_task_lab as lab
from shake_bake.briefing import build_brief, render_orientation
from shake_bake.contracts import Refusal
from shake_bake.search import SearchLimits
from shake_bake.worker import canonical_model, local_inventory, local_runtime, validate_settings


def measure(root, case, key, model, port, digest, runtime, compact):
    started = time.monotonic()
    brief = build_brief(root / "fixtures" / case["id"], case["task"], model=model, port=port,
                        expected_digest=digest, expected_runtime=runtime, compact=compact,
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
    usage = note.usage if note else {}
    tokens = (usage["prompt_eval_count"] + usage["eval_count"]
              if "prompt_eval_count" in usage and "eval_count" in usage else None)
    return dict(case=case["id"], arm="compact" if compact else "default", seconds=elapsed,
                outcome=brief.outcome, error=brief.worker_error, snapshot=packet.snapshot_id if packet else None,
                cited_anchors=hits, required_anchors=len(key["anchors"]), tokens=tokens,
                coverage=lab.grade_coverage(brief, key), worker=note.to_dict() if note else None,
                orientation_bytes=len(render_orientation(brief).encode()))


def summarize(rows):
    groups = {arm: [r for r in rows if r["arm"] == arm] for arm in ("default", "compact")}
    result = {}
    for arm, group in groups.items():
        complete = all(r["tokens"] is not None for r in group)
        result[arm] = dict(calls=len(group), failures=sum(r["worker"] is None for r in group),
                           seconds=sum(r["seconds"] for r in group),
                           tokens=sum(r["tokens"] for r in group) if complete else None,
                           cited_anchors=sum(r["cited_anchors"] for r in group),
                           required_anchors=sum(r["required_anchors"] for r in group))
    base, compact = result["default"], result["compact"]
    if base["tokens"] and compact["tokens"] is not None:
        result["token_saving_fraction"] = 1 - compact["tokens"] / base["tokens"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--port", type=int, default=11434)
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
    for i, case in enumerate(cases):
        fixture = root / "fixtures" / case["id"]
        before = lab.tree_hash(fixture)
        pair = []
        for compact in (bool(i % 2), not bool(i % 2)):
            row = measure(root, case, keys[case["id"]], args.model, args.port, digest, runtime, compact)
            if lab.tree_hash(fixture) != before:
                raise Refusal("fixture_changed")
            row["fixture_sha256"] = before
            print(json.dumps(row), flush=True)
            pair.append(row)
        if not pair[0]["snapshot"] or pair[0]["snapshot"] != pair[1]["snapshot"]:
            raise Refusal("unpaired_evidence")
        rows.extend(pair)
    if not lab.dataset_matches(root, identity):
        raise Refusal("dataset_changed")
    summary = summarize(rows)
    print(json.dumps({"summary": summary}))
    return 0 if "token_saving_fraction" in summary else 3


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Refusal as exc:
        print(json.dumps({"error": exc.code}))
        raise SystemExit(2)
