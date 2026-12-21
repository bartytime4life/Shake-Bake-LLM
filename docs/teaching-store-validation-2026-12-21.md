# Teaching SQL foundation validation

December 21, 2026; dev43 based on dev42 `ff77505` / draft PR #89. This validates
the offline [store/CLI](teaching-store.md) against its [design](teaching-store-design.md).
The original dirty owner checkout remains preserved. No runtime SQLite file,
private configuration, audio or captured user source is committed.

## Persistence and package checks

All 605 source tests pass on Python 3.12 and 3.14, including 23 meaningful teaching
tests. The isolated installed wheel passes 605 tests and the demo/shared/Local AI
off restart smoke. The new cases cover exact Unicode/BOM/CRLF persistence and
lineage, attempt dedup/conflict, failures and unknown usage, references, pending
proposals, explicit acceptance/rejection, stale review, rollback after a simulated
interruption, reserved isolation, observations, deletion/export, private files,
competing connections, symlinks/hard links, source roots, unknown/replaced databases
and strict CLI imports. Foreign-key checks pass after family deletion and real-run
reopen. Tests use synthetic temporary data only.

The first real private-state preflight was refused before any model call: a
blanket Git-ancestor heuristic treated this PC's whole home directory as inspected
source. The corrected policy uses trusted caller-declared inspected roots. The
CLI requires `--source-root`; a future GUI must supply all connected roots.
Source roots cannot come from imported/model content. The store refuses unsafe
permissions, file links, replacement, unknown schema and a competing writer.
Unknown foreign SQLite data remained byte-identical through refusal. This is a
POSIX development foundation; Windows and malicious same-user process protection
are not established. It is not encrypted storage.

Wheel verification matches package code/assets/legal bytes and introduces no
required runtime dependency. The native-tested wheel and all 58 package-file
identities are frozen in the plan. A later CLI help-text correction and README
description change only documentation; final wheel/CLI identity and checks are
recorded separately below. SQL schema, store behavior and model transport did not
change after the native cohort. The command example creates only synthetic data,
with zero model calls and pending review.

The [final artifact](../benchmarks/teaching-development-2026-12-21/final-artifact.json)
has 58 package files with payload SHA-256
`702e00cb65b929822fb2ea6b1cc9c7c7c9f2f10734273f0cbb65a6d625ae5651`.
Wheel SHA-256 is
`01d30cae9105a77ec4788efd6ca7a1e55f62afce1e158315a871957d37b5aecd`.
All 605 source Python 3.12 and isolated installed tests passed again after the
help/documentation correction. Final installed CLI export read all three attempts,
six observations and two pending proposals with zero decisions. The editable
synthetic demo and CLI export passed in a new temporary store. Official SDK 2.3.0
stdio subprocess smoke passed with five tools, zero model/cloud calls and cleanup.

## Real local and GPT contributions

The [frozen plan and receipts](../benchmarks/teaching-development-2026-12-21/README.md)
used one previously exposed synthetic `take_first` case. Plan SHA-256:
`dc9f9dd25dc1acaeef4a99fcb849c2de5ca29e2a0ff1a6143ca9b9b969b75cce`.
A pre-output amendment explicitly froze local JSON output mode without changing
the plan, case, instructions, settings, order or limits. No response was repaired,
retried or replaced. No microphone or private source was used.

An owned cloud-disabled Ollama 0.40.23 daemon served the two full-digest-pinned Qwen
models. GPT used installed Codex CLI 0.177.1 with explicitly requested
`gpt-6.1-terra`, medium effort, existing auth, ephemeral read-only cwd, no user
config and disabled command/browser/web/app/plugin/hook/memory/multi-agent tools.
Its JSONL contains no tool-action items. Experimental skill discovery and disabled
code-mode startup diagnostics remain in the receipts; raw stderr is private.
No additional Claude login attempt was made. Requested GPT identity is distinct
from an unavailable hidden server revision; origin labels do not authenticate it.

| Contributor | Native wall seconds | Typed import | Retained outcome |
| --- | ---: | --- | --- |
| Qwen 3 1.7B | 2.084477 | Refused: missing required rationale | Completed response retained as attempt; no proposal created |
| Qwen 3.5 4B Q4_K_M | 3.924828 | Valid | Pending proposal; original input/criteria preserved |
| GPT fallback | 7.193201 | Valid | Pending proposal; original input/criteria preserved |

The first reopen retained two revisions, three attempts, two contributions and
zero decisions. A separate no-model walkthrough added six observations for native
wall time and schema validation; a second reopen retained all six with the same
attempts/proposals and zero decisions. Foreign-key integrity passed. No model was
approved, no preset applied and no model-produced code was executed.

Schema validity is not usefulness. Provisional AI inspection found Qwen 4B's
negative-count criterion largely redundant and its rationale's blanket description
of nonpositive behavior inaccurate. GPT's oversized-count criterion is plausible
but still requires owner review. Neither candidate is promoted, and no improvement
in code, speed, accuracy or appearance is established by these three calls.

Native wall time excludes SQL persistence and human correction, and local/GPT
settings differ. All reported usage and unknown billing/correction fields are
retained. This is not a paired savings trial, reserved evaluation or independent
human grading. No API/subscription/quota benefit is claimed.

## Open product gates

Platform Save to Lab, the integrated Lab screen, repeatable comparative runs,
artifact management, useful visual critique, large-library browsing/paging and
representative user acceptance remain planned. The existing Platform still keeps
tab data ephemeral until deliberate copy/export. Model suggestions cannot execute
SQL, migrate the store, choose roots, approve changes or authorize commands.

GibberLink remains the primary microphone purpose. Its local codec, packet
transport, deliberate microphone/speaker controls and physical interoperability
are separate pending work. The English transcription preview is auxiliary; the
owner has deferred hardware testing. The broader goal remains open.
