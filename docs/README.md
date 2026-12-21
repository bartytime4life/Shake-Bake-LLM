# Documentation guide

The dev40 [local voice preview](platform-voice.md), [one-page design](platform-voice-design.md)
and [validation record](platform-voice-validation-2026-12-21.md) extend text input
without claiming actual microphone or recognition-quality acceptance.

## December 21 Platform and Lab direction

Start with [product specification](platform-vision.md), [staged delivery plan](platform-roadmap.md) and [current implementation status](current-status.md). The [engineering manual](wiki/Home.md) follows a synthetic failure through [source selection](wiki/Evidence.md), [session recovery](wiki/Session-Protocol.md) and [verification](wiki/Verification.md). Existing operating instructions remain valid for the text/source workbench; dated records are preserved as evidence, not rewritten as current results.

Start with [the quickstart](quickstart.md), [the dev39 text workspace](platform-text.md), [failed-run source checks](failed-run-workflow.md) and the root [README](../README.md). [Current source/delivery status](current-status.md) separates the dev39 development candidate from the merged dev38 source, its model screening and earlier baseline observations, the recorded main state and the boundaries of code, CI, installed and real-machine evidence. [TODO](../TODO.md), [Known Issues](../KNOWN_ISSUES.md) and [evaluation status](evaluation-status.md) distinguish implemented behavior, measured results and remaining work. The [complete catalog](catalog.md) covers current Markdown files, including plans, research and fixed inputs. Dated reports
below retain the exact scope of earlier checks; an older test count or pending
state is not a statement about the latest build.

## Use and verify the current app

| Topic | Documents |
| --- | --- |
| Product purpose | [Ollama junior developer, ChatGPT/Claude main developer, structure and acceptance](product-purpose.md), [dev38 implementation and validation](junior-main-workflow-2026-11-11.md) |
| Prepare your own text | [Text workspace guide](platform-text.md), [design and acceptance](platform-text-design.md), [development validation](platform-text-validation-2026-12-21.md) |
| Check a failed run | [Getting started](quickstart.md), [supported formats and limits](failed-run-workflow.md), including privacy, copying and recovery |
| Source, integration and checks | [Current status](current-status.md), [documentation reconciliation](documentation-refresh-2026-11-11.md); the [November 9 publication record](publication-2026-11-09.md) remains historical |
| November 9 improvements | [Changes, validation and next product priorities](project-improvements-2026-11-09.md), [draft privacy](draft-privacy.md), [source/transport reliability](source-boundary-reliability.md), [offline host review](host-review-scoring.md) |
| Local setup and trials | [PC checklist](PC-CHECKLIST.md), [readiness and trial commands](pc-readiness-and-trials.md), [Task Lab](../benchmarks/task-lab/README.md) |
| Interface and recovery | [Visual workbench](visual-workbench.md), [saved Local AI choice](local-ai-preferences.md), [shared coordinator](shared-coordinator.md) |
| Continue in Claude or ChatGPT | [Manual handoff, text-file export and verification scope](assistant-handoff.md), [credential warnings before sharing](credential-screening-2026-11-09.md) |
| Boundaries and integration | [Architecture](architecture.md), [helper contract](helper-contract.md), [HTTP reference](api-reference.md), [routing](routing-implementation.md), [connection limits](connection-limits.md), [dated Codex host evidence](codex-host-handoff.md) |
| Evaluation and practical benefit | [Current results](evaluation-status.md), [external datasets](held-out-evaluation.md), [next host trial](next-trial.md), [open gaps](open-gaps.md), [development yardsticks](../benchmarks/development-yardsticks.md) |
| Development and reporting | [Contributing](../CONTRIBUTING.md), [security reporting](../SECURITY.md), [third-party notices](../THIRD_PARTY_NOTICES.md), [licensing plan](LICENSING.md) |

## November 11 implementation records

- [Algorithm upgrades](algorithm-upgrades-2026-11-11.md): strongest-anchor preservation, additional weighted line coverage, overlap removal and stable cosine scoring; includes the rejected unconstrained objective and synthetic scope.
- [Whole-line excerpt byte fitting](excerpt-budget-fitting-2026-11-11.md): retain a fitting anchor without silently altering exact evidence; oversized anchors still remain gaps.
- [Source-span development comparison](source-span-development-2026-11-11.md): exposed synthetic required spans, exact-source audits and omitted anchors; not unseen or semantic qualification.
- [Recall-receipt compatibility](recall-comparison-limits-2026-11-11.md): current supported producer/comparer limits with provenance requirements retained.
- [Compact dev36 workbench](workbench-usability-2026-11-11.md): optional controls on demand, shared activity, exact copy/error associations and screenshot scope.
- [Dev37 captured-report recovery](captured-report-recovery-2026-11-11.md): earlier evidence survives refused/obsolete rechecks; exact captured JSON and truthful source history remain distinct from newer inputs.

## Recorded development experiments

Read these as successive experiments with separate identities and preserved failures:

- [Dev38 junior developer screening](junior-model-screening-2026-11-11.md) and [frozen protocol](junior-model-screening-2026-11-11-protocol.md): forty main attempts, both candidates fail the prospective quality gate; exact synthetic drafts and same-session AI review retained.
- [Handoff-prompt design and two-model runs](handoff-prompt-2026-11-06.md), where the local model drafts the assistant's prompt.
- [Where host context tokens go at the start of a task](host-context-cost-2026-11-06.md): turn count and broad reads dominate; the brief is cheap but incomplete.
- [Controlling-context collection](controlling-context-2026-11-06.md): bounded definition, usage, test and map additions after the primary windows; measured on the four exposed comparison fixtures, no host run.
- [Web research: what can add value to the brief](research-2026-11-06.md): ten external findings read against the project's thesis, with nine bounded candidates ranked by what can be measured without a cloud run.
- [Retrieval scoring and external recall](retrieval-scoring-2026-11-07.md): BM25-style file scoring, the disclosed distractor exclusion, and the external file-recall adapter, with Task Lab, fixture and self-commit smoke measurements.
- [Independent retrieval audit](independent-retrieval-2026-11-07.md): nine external cases, paired mean/total recall, two primary regressions, truncation, a relevant low-signal exclusion and an exposed-case filter ablation; no model or cost result.
- [A brief Claude and ChatGPT can read directly](handoff-format-2026-11-07.md): the copied brief as Markdown with fenced excerpts, an answer format and verbatim values last; demo size before and after.
- [Datamarking the worker's source](datamark-2026-11-07.md): an off-by-default marker for the local model's copy of excerpts; four Task Lab runs show it did not change the 8B injection draft.
- [Embedding rerank of candidate windows](embedding-rerank-2026-11-07.md): an optional loopback embedding model reorders the top lexical candidates before selection, adding no window; the historical `qwen3-embedding:0.6b` trial had 10/10 Task Lab, one fixture gain, mixed self-commit recall and about seven seconds per case. Follow-up synthetic checks cover per-call failure receipts, batch mapping and scoring-copy truncation; a final-source real-model acceptance receipt remains pending. Off by default.
- [Orientation brief on six fresh cases](orientation-comparison-2026-11-08.md): a reframed brief removes the anchoring harm (no losses in twelve paired comparisons against four for the evidence brief) but shows no clear gain or token saving.

- [The local model's draft on six fresh cases](draft-comparison-2026-11-08.md): pre-registered. Adding the qwen3.5:4b draft to the orientation brief neither helped nor hurt a Claude host, 8 against 8 with tools and 9 against 9 pasted. No claim is made for the draft.
- [The local model gets a fitted copy instead of refusing real tasks](worker-fit-2026-11-08.md): fixes BUG-023. Local AI now drafts on real repositories instead of refusing most of them (8 of 8 against 1 of 8 on exposed issues), and every brief says which records the model saw.
- [The orientation brief is the default copy and CLI layout](workbench-orientation-2026-11-08.md): **Copy brief** and `brief` use the measured orientation layout, with the evidence layout one choice away. It also fixes BUG-022, where model text in the workbench copy was unfenced. The additions to the layout are unmeasured.
- [Orientation brief on eight multi-file fixes](orientation-multifile-2026-11-08.md): a pre-registered gain on both paths, 11 against 9 of 19 files with tools (test files only) and 13 against 9 pasted. There was still no token saving.
- [Paste-path comparison](paste-comparison-2026-11-08.md): no-tools hosts with and without the brief; 9 against 10 of 25 files named, no case won. Across four arms the brief anchors the host on its excerpts.
- [Host comparison on six real issues](host-comparison-2026-11-08.md): Claude Code subagents with and without the brief; the brief added tokens every time, saved no tool calls on average, and halved the changed files named (7 against 14 of 25). Pre-registered rule not met.
- [Frozen `dev20` collector on reserved cases](frozen-recall-2026-11-08.md): pre-registered paired run on twelve then-unread Long Code Arena `test` cases; 26 against 23 of 41 files reached, 3 wins and 2 losses, decision rule met; the record left 13 rows reserved. Evaluated cases are now exposed; this is not a fresh unseen result.
- [Primary selection on large trees](primary-selection-2026-11-08.md): a rejected test-and-prose prior, a per-case diagnosis of the external misses, and two path fixes (spaces, `_vendor/`) that take the external cases to 11/13 reached.
- [Review pass: errors, logic, UI and UX](review-2026-11-07.md): ten code findings fixed, among them the GUI/MCP rejection of jobs with controlling-context windows (BUG-021), plus a headless-Chrome pass over the workbench and the scan-stop versus selection-cap wording.
- [Request terms chosen by signal, and a wider walk](term-selection-2026-11-07.md): identifiers and first-line words first, URL and template words never, 1,000-file default and 5,000-file ceiling; external cases reached rose from 7/13 to 10/13 at the ceiling.
- [External file recall on Long Code Arena cases](external-recall-2026-11-07.md): thirteen real bug-localization cases from the `dev` split; 5/13 reached at shipped limits, 7/13 at the ceiling; the walk ceiling and the 16-term request cap are the next collector candidates.
- [Matched-line index](line-index-2026-11-07.md): request-term matches no excerpt covers, listed as line numbers and short texts under byte and count bounds; the log fixture's second failure and the publish contract sentence now reach the brief.
- [Smaller-model screening](screening-2026-11-05.md) and [rejected 1.7B prompt](validation-0.4.0.dev8.md).
- [Installed readiness](pc-readiness-2026-11-05.md), [readiness invalidation](readiness-invalidation-2026-11-05.md), and [copy recovery plus 8B baseline](copy-and-screening-2026-11-05.md).
- [Workbench state and navigation fixes](workbench-fixes-2026-11-05.md) and [browser request recovery](request-recovery-2026-11-05.md), with scoped synthetic regression evidence.
- [Draft context and saving feedback](draft-context-2026-11-05.md), including missing choices, edits during connection and storage failure recovery.
- [Startup brief recovery](startup-brief-recovery-2026-11-05.md), including delayed restoration, newer result ownership and available controls/polling.
- [Page-file launch recovery](file-launch-recovery-2026-11-05.md), including relative assets, a launch guide and separate HTTP-browser versus file-path/VM evidence.
- [Frozen 8B prompt and separately authored cohort](reasoning-screening-2026-11-05.md).
- [Thinking at 512 tokens](thinking-probe-2026-11-05.md) and [the four-arm budget comparison](thinking-budget-2026-11-05.md).
- [Host correction of imperfect local notes](host-note-diagnostic-2026-11-05.md), a separate development diagnostic.
- [Native retrieval versus deterministic preparation](native-preparation-2026-11-05.md): equal supported-answer counts, lower reported input, slower median workflow and a failed efficiency signal; [reproducible synthetic projects](../benchmarks/native-preparation/README.md).

Public receipts contain synthetic evidence and reviewed final notes or answers.
The native comparison discloses removal of machine-specific link prefixes from
one public answer while retaining the exact original privately. Private raw
responses, local settings, captured owner source, stores, keys, environments and
build output do not belong in Git. AI assessments are labeled as such and do not
replace independent human qualification.

## Plans and dated research

The [agent harness playbook](agent-harness-playbook.md) prioritizes a more
useful evidence packet and a verifiable junior-to-main-developer transfer.
Use the [paired evaluation plan](agent-harness-evaluation.md) to compare
quality, time, usage and reviewer effort with the main model held fixed.

The [supervised collaboration-room Slice 0](../examples/collaboration-room-slice0/README.md)
is an isolated fictional demonstration, not an implemented workbench feature.
It tests manual moderation, exact turn review and deterministic fixture checks.
No model or cross-app voice connection is provided.

[UX workflow](UX-WORKFLOW.md), [per-PC calibration](per-pc-calibration.md),
[calibration GUI](per-pc-calibration-ui.md), [model routing and usability](model-routing-and-usability.md)
and [design gaps](design-gaps.md) include planned work alongside explicitly marked
implemented pieces. A proposed control is not an available feature.

[Model selection](model-selection.md), [native-capability study](native-capability-study.md),
[research](research.md) and [engineering references](engineering-references.md)
retain their dated external observations. Recheck upstream product features,
licenses, model tags and resource requirements before acting on a new candidate.
Published rankings and example tags are not local inventory or owner-PC results.

The [November 8 concept and evidence review](concept-evidence-review-2026-11-08.md)
combines a fresh synthetic validation pass with primary-source research and a
task-specific next experiment. It does not change release or model qualification.
The [exposed change-review candidate check](change-review-candidate-2026-11-08.md)
records the first deterministic implementation and its packet-level limits.
The [frozen paired host diagnostic](change-review-host-trial-2026-11-08.md)
records the corrected two-case comparison, retained setup failure and failed
answer-quality gate. Its synthetic [receipt](../examples/receipts/change-review-host-trial-2026-11-08.json)
contains the reviewed answers and command/usage summaries.
The [public change-review probe](change-review-public-result-2026-11-08.md)
records two pinned ReviewBench PRs, two retained preflight failures, eight
completed paired host answers and the unchanged candidate's lack of demonstrated
benefit. Its [aggregate receipt](../examples/receipts/change-review-public-probe-2026-11-08.json)
contains hashes and metrics without raw public source or answer text; independent
human scoring remains open.

## Historical records and fixed inputs

The [owner's original source record](planning/source-record.md),
[archive import](import/2026-11-05.md), [first acceptance](first-acceptance.md),
[v0.2 acceptance](v0.2-acceptance.md), [v0.3 acceptance](v0.3-acceptance.md),
[v0.3 development 2](v0.3-dev2-acceptance.md), [v0.3 development 3](v0.3-dev3-acceptance.md),
[dev5 validation](validation-0.4.0.dev5.md), [dev6 validation](validation-0.4.0.dev6.md),
[dev7 validation](validation-0.4.0.dev7.md) and [design QA](../design-qa.md)
preserve their original dates, counts and limitations. New outcomes do not
retroactively qualify them or recover missing original model outputs.

Benchmark fixture Markdown, the inert demo and source examples are evaluation
inputs, not living status pages. Their exact bytes and the original owner request
remain intact during documentation updates.
