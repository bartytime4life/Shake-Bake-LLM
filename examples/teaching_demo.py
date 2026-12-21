"""Create only synthetic teaching data in an explicitly chosen private store."""

import argparse
import json
from pathlib import Path
import secrets

from shake_bake.teaching import TeachingStore
from shake_bake.text_prepare import input_identity, original_handoff
from shake_bake.worker import request_settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", required=True, type=Path)
    parser.add_argument("--source-root", required=True, action="append", type=Path)
    args = parser.parse_args()
    case = {"input":{"text":"Fix the off-by-one without changing the signature; give tests.", "attachments":[
        {"name":"sample.py", "text":"def take_first(values, n):\r\n    return values[:n + 1]\r\n"}]},
        "criteria":["Keep take_first(values, n)", "Return the first n items and [] when n <= 0", "Preserve input list", "Give tests without claiming execution"], "split":"development"}
    owner = {"kind":"human", "name":"synthetic demo author"}
    with TeachingStore(args.store, create=True, source_roots=args.source_root) as store:
        case_id = store.save_revision("case", case, origin=owner)
        preset_id = store.save_revision("preset", {"design":"platform_text_v3", "settings":request_settings(), "notes":"Recorded settings only; not applied"}, origin=owner)
        attempt_id = store.record_attempt(secrets.token_hex(16),case_id,preset_id,{
            "input_sha256":input_identity(case["input"]), "outcome":"unavailable", "identity":{"provider":"synthetic", "model":"none", "digest":None, "runtime":None, "source":"teaching-demo-v1"},
            "outgoing":original_handoff(case["input"]),"response":None,"usage":None,"timing":{"wall_seconds":None,"correction_seconds":None},"failure":"Synthetic unavailable-model example; no model was called"},origin=owner)
        proposed = {**case,"criteria":[*case["criteria"],"Include zero, negative and oversized n cases"]}
        contribution_id = store.contribute({"target_id":case_id,"proposed_payload":proposed,"rationale":"Synthetic suggestion for owner review", "cited_attempt_ids":[attempt_id]},origin={"kind":"import","name":"synthetic example; not actual model output"})
        print(json.dumps({"case_revision":case_id,"preset_revision":preset_id,"attempt":attempt_id,"pending_contribution":contribution_id,"model_calls":0,"applied_to_platform":False},indent=2))


if __name__ == "__main__":
    main()
