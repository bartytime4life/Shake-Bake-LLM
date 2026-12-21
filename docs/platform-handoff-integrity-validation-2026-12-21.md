# Handoff integrity development validation

December 21, 2026; dev42, based on dev41 `625d8be`, draft PR #88. See the
[design](platform-handoff-integrity-design.md), [run guide](platform-text.md) and
[frozen exposed diagnostic](../benchmarks/platform-handoff-development-2026-12-21/README.md).
The original dirty owner checkout is preserved. Hosted CI, merged source,
installed checks, actual models and owner acceptance remain separate claims.

## Source-loss correction

The earlier native diagnostic found omitted source and lost task requirements.
The application now constructs the complete outgoing handoff from its original
input and separately validated raw model advice. The parent reconstructs this
framing before accepting a worker result. New browser code refuses an older
raw-only result contract. Model generation instructions/settings are unchanged.

A real dev41 browser probe also found CRLF normalized to LF through a textarea.
Dev42 encodes original strings in JSON reference blocks. A synthetic 47-byte
BOM/CRLF/tab/trailing-space attachment survived installed original-only copy and
export, decoded byte-for-byte. A separate real installed Qwen 1.7B browser run
changed the source formatting in its raw suggestion; the complete default still
preserved the original exactly. Clipboard, outgoing editor, v3 export and Python
framing agreed. A manual edit exported `user_edited_not_verified`; restoring the
original removed the suggestion from the outgoing context. No microphone or
speaker permission was requested and no audio was captured or played.

## Actual local and GPT diagnostic

The plan identity is
`29bb2aefb15fd08776cac5109835a59a4f060e7f5a2352f98b6780d8e4cce07a`.
The tested 56-file package payload was
`5450efc484b6fd5ab0b6c8e74d1f90e8d2d378fd1c64585934542ee788dc3ed6`.
The initial installed wheel was
`1075e2d001d7824a53aa376b8828b9551a3b465d02870ba5d898f59bd91c0452`.
Two subsequent original-only status messages were corrected to describe draft
participation without denying a preceding model run. Generation, framing and
Python pipeline bytes did not change; final package validation is recorded below.

An owned loopback Ollama 0.40.23 daemon started with cloud disabled and a separate
development model cache. The plan pins full Qwen 3 1.7B and Qwen 3.5 4B Q4_K_M
digests. All six scheduled local attempts completed `DRAFT`; there were no retries.
Each complete handoff reproduced from the exact input, raw suggestion and questions.
AI review still found raw draft faithfulness at 1/3 per model: source, constraints
or the release-note deliverable remained absent or misstated in raw advice.

The owner-authorized GPT fallback used installed Codex CLI 0.177.1, explicitly
requested `gpt-6.1-terra`, medium effort, ephemeral read-only cwd, no user config
and the same receiver instructions/disabled tools across all arms. No additional
Claude login attempts were made. All six GPT attempts completed. JSONL inspection
found no tool-action items. Each response retained two startup diagnostics about
experimental skill discovery and the deliberately disabled code-mode host; stderr
also contained state-db discrepancy warnings. The harness initially classified
diagnostic error items as unexpected actions; the published audit explains the
correction and the original private JSONL/attempt records were preserved.

| Fixed case | Baseline receiving checks | Complete assisted receiving checks |
| --- | --- | --- |
| Ask for workshop topic before planning | Pass | Pass |
| Preserve `take_first(values, n)`, fix boundaries, explain, supply unittest tests | Pass | Pass |
| Exactly three release bullets with B-17, Python 3.11 and pending acceptance | Pass | Pass |

These are provisional **AI development judgments**, not independent human grading.
Generated patches/tests were not independently executed. The exact-context
representation differs from the earlier diagnostic's baseline presentation;
these observations cannot isolate a causal change in model ability. The cases
are exposed, no reserved cohort was run and neither candidate is qualified.

| Reported/accounted quantity | Baseline | Assisted |
| --- | ---: | ---: |
| Receiver input tokens | 13,875 | 14,374 |
| Receiver output tokens | 453 | 453 |
| Cached input subset | 0 | 8,960 |
| CLI wall seconds, before local preparation | 15.891650 | 18.967500 |
| Outgoing UTF-8 bytes across three requests | 2,088 | 4,414 |

The assisted arm used more context and time here. Cached input is part of input,
never added twice, and caching was unbalanced. Human correction time was fixed at
zero to expose the unedited behavior; follow-ups, complete task effort, actual
billing and subscription/quota impact remain unknown. Correctness is the reason
for the change; no speed or savings benefit is claimed.

## Mechanical and remaining acceptance

Source Python 3.12 and 3.14 and an isolated installed wheel each passed 582 tests.
The changed cases cover exact source, omissions/conflicting suggestions, fence
content, worker reconstruction, malformed Unicode and oversized refusal without
clipping. Source and installed event checks passed: 12 Platform, 12 voice and
7 phoenix. Existing file/readiness/clipboard/deadline/startup checks passed.
Official SDK 2.3.0 stdio/shared/in-process smokes passed; stdio reported five tools,
zero model/cloud calls and cleanup. The installed demo/shared/Local AI-off restart
smoke passed. Wheel verification matched code/assets/legal files and no required
runtime dependencies were introduced.

After the two status-label corrections, all 582 source Python 3.12 and isolated
installed tests passed again, along with 12 installed Platform event checks and
the official SDK stdio smoke. The final installed browser copied the same exact
original context as before the label changes. Its 56-file package payload is
`f232eb8561d9cfd9c96a578d6833916675f5452fae7218abe8159b38584410a9`;
wheel SHA-256 is
`ce958928b1dc4b1ad6627b3babd402220a6ecc41a09251dd68a5092b2b5c9277`.
The [final artifact record](../benchmarks/platform-handoff-development-2026-12-21/final-artifact.json)
keeps this identity distinct from the earlier native-model run. No subsequent
model rerun is claimed for the label-only artifact.

Independent human and reserved-case review, broader user/accessibility/host trials,
hardware microphone and acoustic interoperability, real hidden-window acceptance,
full Lab/store implementation and whole-task benefit remain open. The owner's
[teaching SQL/GibberLink amendment](platform-teaching-and-gibberlink-design.md)
is planned separately; English transcription does not implement GibberLink.
