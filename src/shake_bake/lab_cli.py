"""Explicit offline CLI for an owner-selected teaching store; no model or SQL execution."""

import argparse
import json
from pathlib import Path
import sys

from .contracts import Refusal
from .teaching import MAX_RECORD_BYTES, TeachingStore


def _read(path):
    def unique(pairs):
        value = {}
        for key, item in pairs:
            if key in value:
                raise Refusal("lab_duplicate_json_key")
            value[key] = item
        return value
    try:
        with Path(path).open("rb") as source:
            raw = source.read(MAX_RECORD_BYTES + 1)
        if len(raw) > MAX_RECORD_BYTES:
            raise Refusal("lab_record_too_large")
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                          parse_constant=lambda value: (_ for _ in ()).throw(Refusal("lab_invalid_record")))
    except Refusal:
        raise
    except (ValueError, UnicodeDecodeError, RecursionError):
        raise Refusal("lab_invalid_record") from None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Local teaching evidence and review. Never executes stored data or calls a model.")
    parser.add_argument("--store", required=True, type=Path, help="Explicit absolute private directory outside declared inspected roots.")
    parser.add_argument("--source-root", action="append", required=True, type=Path, help="Owner-declared inspected root to protect; repeat for every inspected root. Model data cannot set these roots.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="Create a new private SQL store, or verify an existing one.")
    revision = sub.add_parser("save-revision", help="Owner-reviewed case/preset JSON; never applies a preset to Platform.")
    revision.add_argument("kind", choices=("case", "preset"))
    revision.add_argument("file", type=Path)
    revision.add_argument("--parent")
    revision.add_argument("--author", required=True)
    run = sub.add_parser("record-attempt", help="Record a completed or failed attempt and reported identity; no execution.")
    run.add_argument("file", type=Path)
    run.add_argument("--attempt-key", required=True)
    run.add_argument("--case", required=True)
    run.add_argument("--preset", required=True)
    observation = sub.add_parser("observe", help="Add a versioned measurement or judgment to an attempt.")
    observation.add_argument("file", type=Path)
    observation.add_argument("--attempt", required=True)
    contribution = sub.add_parser("contribute", help="Validate an imported proposal; it remains pending until separate review.")
    contribution.add_argument("file", type=Path)
    for command in (run, observation, contribution):
        command.add_argument("--origin-kind", choices=("human", "model", "import"), required=True)
        command.add_argument("--origin-name", required=True)
    review = sub.add_parser("review", help="Explicit owner decision, separate from proposal JSON.")
    review.add_argument("contribution")
    review.add_argument("--decision", choices=("accept", "reject"), required=True)
    review.add_argument("--reviewer", required=True)
    review.add_argument("--reason", required=True)
    export = sub.add_parser("export", help="Print private JSON; review before sharing. Reserved cases excluded by default.")
    export.add_argument("--include-reserved", action="store_true")
    delete = sub.add_parser("delete-case-family", help="Delete this case family and related records; other copies/presets remain.")
    delete.add_argument("case")
    delete.add_argument("--confirm-delete", action="store_true", required=True)
    args = parser.parse_args(argv)
    try:
        payload = _read(args.file) if hasattr(args, "file") else None
        with TeachingStore(args.store, create=args.command == "init", source_roots=args.source_root) as store:
            origin = {"kind":args.origin_kind, "name":args.origin_name} if hasattr(args, "origin_kind") else None
            if args.command == "init":
                result = {"status":"initialized", "schema":"shake_bake_teaching_v1", "model_calls":0}
            elif args.command == "save-revision":
                result = {"revision_id":store.save_revision(args.kind, payload, origin={"kind":"human", "name":args.author}, parent=args.parent)}
            elif args.command == "record-attempt":
                result = {"attempt_id":store.record_attempt(args.attempt_key, args.case, args.preset, payload, origin=origin)}
            elif args.command == "observe":
                result = {"observation_id":store.record_observation(args.attempt, payload, origin=origin)}
            elif args.command == "contribute":
                result = {"contribution_id":store.contribute(payload, origin=origin), "status":"pending_review"}
            elif args.command == "review":
                result = store.review(args.contribution, args.decision, reviewer=args.reviewer, reason=args.reason)
            elif args.command == "export":
                result = store.export(include_reserved=args.include_reserved)
            else:
                result = store.delete_case_family(args.case)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Refusal as exc:
        print(json.dumps({"outcome":"DENY", "code":exc.code}))
        return 2
    except Exception:
        print(json.dumps({"outcome":"ERROR", "code":"lab_operation_failed"}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
