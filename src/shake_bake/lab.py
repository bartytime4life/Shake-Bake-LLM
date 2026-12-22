"""Owner-only operations, serialized by the existing GUI controller."""
from pathlib import Path
import secrets

from .contracts import Refusal
from .teaching import TeachingStore, FORMAT, TABLES, _attempt
from .text_prepare import build_handoff, original_handoff, input_identity

OWNER = dict(kind="human", name="Local owner")
DEMO = dict(kind="import", name="Synthetic fixture v1")


def record(original, model, source, response, outgoing, *, failure=None, outcome="completed",
           digest=None, runtime=None, usage=None, seconds=None, correction=None):
    return dict(input_sha256=input_identity(original), outcome=outcome,
                identity=dict(provider=source, model=model, digest=digest, runtime=runtime, source=source),
                outgoing=outgoing, response=response, usage=usage,
                timing=dict(wall_seconds=seconds, correction_seconds=correction), failure=failure)


def demo(store):
    original = dict(text="Explain the stock shortage and keep the Friday deadline.",
                    attachments=[dict(name="stock.csv", text="item,needed,available\nPump,48,31\n")])
    case = dict(input=original, criteria=["Keep Friday and the exact shortfall of 17 pumps."], split="development")
    cid = store.save_revision("case", case, origin=DEMO)
    preset = dict(design="Synthetic · Stock desk", settings={"fixture": 1}, notes="Illustrative values only")
    pid = store.save_revision("preset", preset, origin=DEMO)
    ids = []
    for model, draft, tokens, correction in [
            ("Ember", "Order 17 pumps before Friday.", (164, 12), 0),
            ("Cinder", "Reorder the missing pumps.", (164, 9), 18),
            ("Ash", None, (None, None), None)]:
        attempt = record(original, model, "synthetic", draft,
                         build_handoff(original, draft, []) if draft else "",
                         failure=None if draft else "Fixture deadline exceeded before a draft arrived.",
                         outcome="completed" if draft else "timed_out",
                         usage=dict(prompt_eval_count=tokens[0], eval_count=tokens[1]), correction=correction)
        ids.append(store.record_attempt(secrets.token_hex(16), cid, pid, attempt, origin=DEMO))
    store.contribute(dict(target_id=pid, proposed_payload={**preset, "notes":"Check quantity and deadline before handoff."},
                          rationale="Cinder omitted both the quantity and deadline.", cited_attempt_ids=ids[:2]),
                     origin=dict(kind="model", name="Synthetic · Ember"))
    return cid


def capture(store, data):
    original, result = data["input"], data["result"] or {}
    default = original_handoff(original)
    failed = data.get("failure")
    if result:
        default = build_handoff(original, result["model_draft"], result["uncertainties"])
        if (result["original_input"] != original or result["draft"] != default or failed
                or result["input_sha256"] != input_identity(original)):
            raise Refusal("lab_attempt_input_mismatch")
    info = failed or result
    ms = result.get("elapsed_ms")
    attempt = record(original, info.get("model", "Original only"),
                     "Platform · local trial" if info else "Platform · no inference",
                     None if failed else result.get("model_draft", default), data["outgoing"],
                     failure=info.get("failure"), outcome=info.get("outcome","failed") if failed else "completed",
                     digest=info.get("digest"), runtime=result.get("runtime"), usage=result.get("usage"),
                     seconds=None if ms is None else ms / 1000, correction=data.get("correction"))
    _attempt(attempt, original)
    case = dict(input=original, criteria=[data["criterion"]], split="development")
    preset = dict(design=result.get("design", "platform_text_v3" if failed else "Original only"),
                  settings=result.get("requested_settings", {}), notes="Platform capture")
    revisions = store.export()["tables"]["revisions"]
    def match(kind, payload):
        return next((r["id"] for r in reversed(revisions) if r["kind"] == kind and r["payload"] == payload), None)
    cid = match("case", case) or store.save_revision("case", case, origin=OWNER)
    pid = match("preset", preset) or store.save_revision("preset", preset, origin=OWNER)
    aid = store.record_attempt(data["key"], cid, pid, attempt, origin=OWNER)
    return dict(case=cid, attempt=aid)


def dispatch(path, roots, data):
    if not isinstance(data, dict):
        raise Refusal("lab_invalid_record")
    action = data.get("action")
    if action not in ("read", "capture", "demo", "revision", "review", "attempt", "measure", "propose"):
        raise Refusal("lab_invalid_action")
    if action == "read" and not Path(path).exists():
        return dict(schema=FORMAT, reserved_included=False, tables={k:[] for k in TABLES if k != "meta"})
    with TeachingStore(path, source_roots=roots, create=action in ("demo", "capture", "revision")) as s:
        try:
            if action == "read":
                return s.export()
            # Check the same bounded snapshot used by the UI before committing any change.
            with s.db:
                s.db.execute("BEGIN IMMEDIATE")
                result = _mutate(s, action, data)
                s.export()
                return result
        except Refusal:
            raise
        except (KeyError, ValueError, TypeError, AttributeError, OverflowError):
            raise Refusal("lab_invalid_record") from None


def _mutate(s, action, data):
    if action == "demo":
        return dict(case=demo(s))
    if action == "capture":
        return capture(s, data)
    if action == "revision":
        parent = data.get("parent") or None
        if parent:
            s.get_revision(parent)
        if data["kind"] == "case" and data["payload"]["split"] != "development":
            raise Refusal("lab_reserved_case")
        return dict(id=s.save_revision(data["kind"], data["payload"], parent=parent, origin=OWNER))
    if action == "review":
        if data.get("confirmed") is not True:
            raise Refusal("owner_confirmation_required")
        if not any(r["id"] == data["id"] for r in s.export()["tables"]["contributions"]):
            raise Refusal("lab_unknown_contribution")
        return s.review(data["id"], data["decision"], reviewer=OWNER["name"], reason=data["reason"])
    if action == "attempt":
        original = s.get_revision(data["case"])["payload"]["input"]
        s.get_revision(data["preset"])
        attempt = record(original, data["model"], "Owner transcript", data["response"] or None,
                         data["outgoing"], failure=data["failure"] or None, outcome=data["outcome"],
                         usage=dict(prompt_eval_count=data["prompt"], eval_count=data["completion"]),
                         correction=data["correction"], seconds=data["seconds"])
        return dict(id=s.record_attempt(data["key"], data["case"], data["preset"], attempt, origin=OWNER))
    row = next((r for r in s.export()["tables"]["attempts"] if r["id"] == data["id"]), None)
    if not row:
        raise Refusal("lab_unknown_attempt")
    if action == "measure":
        observation = dict(definition="correction_seconds.v1", kind="measurement", value=data["seconds"],
                           unit="s", source="Owner stopwatch", notes=data["notes"], artifact_sha256=None)
        return dict(id=s.record_observation(row["id"], observation, origin=OWNER))
    return dict(id=s.contribute(dict(target_id=row["preset_id"], proposed_payload=data["payload"],
                rationale=data["reason"], cited_attempt_ids=[row["id"]]),
                origin=dict(kind="model", name=row["payload"]["identity"]["model"])))
