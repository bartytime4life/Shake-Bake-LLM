# Platform handoff integrity follow-up

December 21, 2026. Design before implementation against dev41 `625d8be` (draft
PR #88). The exposed native diagnostic found that both local candidates could
omit complete attached source, and unedited drafts lost two of three baseline
response successes. Preserve that failed record and the frozen earlier studies.
This change addresses deterministic handoff integrity, not model qualification.

## Behavior and screen

Keep the current text/voice/phoenix workspace, consent gates and deliberate copy.
The default outgoing request will contain the exact original request and every
selected text file, followed by a clearly labelled, unverified local suggestion
and its uncertainty strings. The receiver must use original intent/source to
check local advice. The application, not the model, builds this framing; model
prose cannot remove, replace or authorize the original context.

Keep a separate raw local suggestion view so the user can inspect what the model
actually returned. The outgoing text remains editable. A user edit is deliberate
and may remove context, so export must distinguish the untouched deterministic
default from user-edited text without claiming automatic preservation after
editing. Use exact original and files still restores an original-only handoff.
Copy/open remains manual and does not report delivery or provider usage.

## Data and reused boundaries

Reuse the existing bounded text input, model transport, JSON schema, generation
instructions/settings, job coordinator, subprocess deadlines and candidate pins.
Introduce `platform_text_v3` for the changed result semantics: `model_draft` is the
untouched model output; `draft` is the application-built complete outgoing handoff;
`handoff_schema` identifies its framing. The parent reconstructs and compares that
handoff against its own original input and the validated raw model fields before
accepting a child result. A new browser refuses older raw-only result contracts.
An older browser receiving a new result still receives the complete safe default
in its existing `draft` field.

An actual dev41 browser probe found that copying a BOM/CRLF file from the editable
textarea normalized CRLF to LF, although the original JSON packet stayed exact.
The new outgoing context therefore uses lossless JSON strings inside bounded
Markdown reference blocks, with fences selected from content. Escaped line endings
survive textarea and clipboard normalization and decode to the exact original
Unicode, BOM, CRLF, whitespace, code and filenames. Keep the familiar raw original
view beside the outgoing text; explain that context is included rather than
claiming literal source-file bytes are the whole clipboard payload. Original-only
fallback uses the same lossless context representation without model notes.
Keep model uncertainties inside the untrusted suggestion block. Do not silently clip any
input or output; a framed result exceeding a declared 96,000-byte safety limit is
refused with the original still available. This bound is not a receiving-model
context-fit promise. No automatic compression or qualification promotion follows.

Advance review export to v3, preserving original input, raw model result, exact
outgoing text, voice history and unknown provider usage. Record whether the
outgoing text is the unedited complete default, original-only, or user-edited and
not verified. Neither a model nor an imported record chooses roots, policy,
commands, provider access or a runtime endpoint.

## Evidence and next gate

Meaningful synthetic checks must cover omitted source, conflicting local notes,
exact Unicode/line endings, forged result fields, fence-like content, oversize
refusal, clipboard/revision guards, raw suggestion display and export provenance.
Run all required source/installed/wheel/SDK checks. Use synthetic data only.

Then freeze a new exposed diagnostic plan before outputs, repeat real local
preparation and receiving GPT tests using the same source/tool access and fixed
criteria, and retain failures, all usage and latency. The owner authorized GPT
after two unavailable-Claude setup attempts; do not retry authentication without
new direction. Fresh reserved cases and independent human review remain required
before any promotion. Original-preserving framing can increase context; do not
claim token, quota, billing or completion-time benefit from correctness alone.

Unified Lab will reuse this same preparation result and framing. Do not add an
alternate Lab pipeline that can silently omit the original to improve its scores.
