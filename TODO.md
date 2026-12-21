# Shake and Bake: prioritized to-do list

## December 21 product priorities

Follow the [Platform rebuild plan](docs/platform-roadmap.md): text flow, local voice, phoenix animation, then unified Lab. These priorities extend the existing junior/main-developer workflow. All four stages need their own acceptance evidence; the detailed gates below remain applicable.

Owner clarification, December 21: prioritize **GibberLink** for the microphone;
English transcription remains auxiliary. Add a local SQLite teaching store to Lab
for versioned cases, actual runs, critiques and reviewed local/frontier model
contributions. [Architecture and acceptance](docs/platform-teaching-and-gibberlink-design.md)
are planned; no acoustic implementation or automatic learning is claimed.

- [x] Implement and validate the dev42 [handoff integrity correction](docs/platform-handoff-integrity-design.md), including installed browser line-ending round trip and a separately frozen local/GPT development diagnostic. [Evidence and remaining gates](docs/platform-handoff-integrity-validation-2026-12-21.md) do not qualify the models or whole-task benefit.
- [x] Implement the [SQL store/CLI foundation](docs/teaching-store.md), deliberate save/export/delete and revision/transaction validation. [Development checks](docs/teaching-store-validation-2026-12-21.md) include real local/GPT proposals retained pending review.
- [ ] Connect deliberate Platform Save to Lab, the same preparation pipeline, model contribution review and comparative runs to the unified Lab screen. The offline SQL CLI does not complete this gate.
- [ ] Pin and verify a local ggwave codec, then implement deliberate GibberLink packet encode/decode and media controls. Keep the owner's deferred hardware gate open.

Stage 1 now has a [dev39 text workspace](docs/platform-text.md) with exact
originals, editable local trial drafts, deliberate copy/export and shared job
ownership. [Its design and acceptance criteria](docs/platform-text-design.md)
separate implemented mechanics from model quality and actual-user acceptance.
[Validation](docs/platform-text-validation-2026-12-21.md) covers synthetic
transport, process and browser checks. After owner-delegated model choice, an isolated cloud-disabled runtime completed
source and installed drafting walkthroughs, retaining earlier timeouts and an
owned-runner cancellation. Model quality remains unqualified. Next:

- [ ] Broaden real-model cold/warm, unavailable-model, cancellation and changed-requirement trials. The observed local development walkthrough is partial acceptance evidence; daemon GPU cancellation remains unproved.
- [ ] Independently review faithfulness and the text boundary before normal-use promotion; no candidate has been qualified by this implementation.
- [ ] Complete keyboard/assistive-technology and representative-device acceptance; the recorded narrow-screen smoke is a bounded development check.
- [x] Implement the bounded stage 2 [local voice development slice](docs/platform-voice.md), with its [design](docs/platform-voice-design.md), explicit backend, correction and discard controls.
- [ ] Complete actual microphone/browser/owner hardware acceptance, English recognition quality, representative-user correction and retention walkthroughs. The owner deferred the hardware test; synthetic and public-sample runs do not close it.
- [x] Implement the bounded stage 3 [original-art effects](docs/platform-phoenix.md), with preserved bytes, controllable motion, semantic states and a recorded installed development trial.
- [ ] Complete real hidden-window/assistive-technology and broader counterbalanced inference-contention acceptance. The IAB visibility probes left `document.hidden=false`; synthetic hidden-state checks do not close that gate.
- [ ] Deliver unified Lab with its own design and acceptance evidence.

The [December 21 native diagnostic](docs/platform-native-model-trial-2026-12-21.md)
completed six local drafts across two pinned Qwen models and six receiving GPT
responses after two retained Claude authentication setup failures. AI review found
faithful drafts in only two of six local cases; receiving responses met the fixed
checks on 3/3 originals versus 1/3 unedited assisted requests. These exposed
development cases do not promote a model or establish savings. Preserve exact
source and intent in future handoff work; do not optimize away missing context.

Product priority: **local Ollama as junior developer → reviewed compact copy/paste handoff → ChatGPT or Claude as main developer**. The merged dev38 source centers this journey, versions the role prompt and labels evidence-only fallback. See [purpose and acceptance](docs/product-purpose.md) and [implementation checks](docs/junior-main-workflow-2026-11-11.md). The [frozen local screening](docs/junior-model-screening-2026-11-11.md) completed forty main attempts, but both candidates failed its quality gate. Next, independently review the judgments and investigate the comparison/injection failures in a separately frozen development experiment. A passing candidate still needs new reserved cases before comparing final quality, all cloud usage and total time against direct chat and evidence-only preparation; no model promotion or subscription-savings claim follows from mechanics.

Updated November 11, 2026 for `0.4.0.dev38`. The practical workbench now supports explicitly connected folders, Python/pytest/Node.js/TypeScript error locations, owner-selected working folders, captured project identity, stale-result protection and a copyable debugging handoff. Explicit connection retry can renew an expired browser session without reloading or resubmitting work, preserving failed-run inputs in the open tab. Node AggregateError checks keep supported members with their own messages; unsupported nested members stay unread and visibly incomplete. These locate current evidence; an actual cause and repair still require investigation and validation. See [the failed-run guide](docs/failed-run-workflow.md).

The dev37 [capture recovery follow-up](docs/captured-report-recovery-2026-11-11.md) preserves earlier failed-run evidence through unsuccessful rechecks, keeps captured JSON saveable, and restores the latest usable source brief instead of a failed task. Preparation mode waits for initial connection before it can be changed. These are session recovery fixes; durable jobs and broader user/model qualification remain open. [Current source and delivery status](docs/current-status.md) distinguishes this documented source from the recorded main branch, installed builds and qualified behavior; [the documentation catalog](docs/catalog.md) separates active guides from dated records and plans.

The dev36 [workbench usability pass](docs/workbench-usability-2026-11-11.md) brings the required inputs and action forward, keeps optional run details on demand, puts folder connection beside project choice and retains active preparation across workflows. Copy feedback follows exact text, and multi-error handoffs retain explicit associations. All 515 Python tests and 123 source/installed browser scenarios pass within their stated scope. Representative user studies, accessibility, model accuracy and whole-task savings remain separate gates.

The isolated starting snapshot passed 191 program tests; [the initial improvement record](docs/project-improvements-2026-11-09.md) retains that pass and the [integration record](docs/publication-2026-11-09.md) covers reconciliation with the then-current main. [Current evaluation status](docs/evaluation-status.md) records the retained model, browser, installed and host evidence. The latest [forty-attempt budget comparison](docs/thinking-budget-2026-11-05.md) produced 6/10 supported handoffs with thinking off and 6/10 at each larger thinking budget. Both larger budgets completed only nine answers, lost the concurrency case and retained two critical unsupported claims; both are rejected. No model is promoted, no new reserved cohort was started, and production settings are unchanged. Missing original `.dev6` outputs, human qualification, broader host behavior and whole-task savings remain open.

The subsequent [host-note diagnostic](docs/host-note-diagnostic-2026-11-05.md) completed all twenty answers. Evidence alone met the rubric on 9/10 cases; adding retained local notes met it on 8/10. Neither arm made a counted false claim, but the assisted arm omitted one uncertainty present in baseline, so its no-regression gate failed. This does not qualify local notes or complete a native-host benefit study.

Cross-cutting product priority: connect setup, local preparation, evidence review, host handoff and recovery into one understandable experience. `docs/UX-WORKFLOW.md` specifies the target journey, shared-state gap and implementation slices. This work proceeds alongside accuracy qualification.

The [native-retrieval comparison](docs/native-preparation-2026-11-05.md) is also complete: 8/8 supported answers in each condition, 24.35% fewer reported input tokens with deterministic preparation, but an 8.03% slower median timed workflow. The quality gate passed and the efficiency signal failed. Its four synthetic projects are now exposed; the initial setup failure and all sixteen corrected attempts remain recorded.

The focused workbench review fixes setting-confirmation and stale-result races, initial connection recovery, mobile history navigation and keyboard source scrolling. Source and isolated installed-browser checks are recorded in `docs/workbench-fixes-2026-11-05.md`. The [startup-restoration follow-up](docs/startup-brief-recovery-2026-11-05.md) protects newer results/feedback and keeps controls, history and polling available while retained evidence loads; the broader qualification items below remain open.

The [request-recovery follow-up](docs/request-recovery-2026-11-05.md) adds browser request deadlines, uncertain-start reconciliation and connection recovery during active polling. Jobs still belong to the running session; this does not complete durable recovery or actual-model interruption qualification.

The [draft-context follow-up](docs/draft-context-2026-11-05.md) keeps restored text with its saved project/task type, requires explicit replacement of unavailable choices, preserves edits made during connection and exposes browser saving failures. [Draft opt-out and clear controls](docs/draft-privacy.md) now preserve current text and respect another tab's opt-out. Concurrent draft editing and durable jobs remain open.

The [page-file follow-up](docs/file-launch-recovery-2026-11-05.md) fixes missing assets and provides a launch guide when the HTML file is opened directly. HTTP browser acceptance and file-path/VM checks are recorded separately; direct-file visual acceptance remains unverified.

The [guided assistant handoff](docs/assistant-handoff.md) now explains review, copy and paste into Claude or ChatGPT, with receiving-assistant instructions and a text-file alternative. It does not send automatically or establish host delivery.

The November 6 [simplification follow-up](docs/assistant-handoff.md#simplification-follow-up-november-6-2026) responds to owner feedback that the workbench required too many decisions. The normal path is now request/project → Prepare brief → Copy brief, with Options, history and exports available on demand. Existing choices, exact captured results and recovery safeguards are preserved. This reduces visible controls; it does not establish representative user-task success or close UX-01/UI-01.

The November 6 [handoff-prompt follow-up](docs/handoff-prompt-2026-11-06.md) changes the worker's job from summary to drafting the assistant's prompt (goal, evidence to read first, asks, approach), shown at the top of the brief and labeled unverified. Qwen 3 8B and Qwen 3.5 4B completed all ten exposed cases; Qwen 3 4B was refused before source by the thinking guard. An author-only read found the 4B drafts stronger than the 8B drafts on injection and repository-scope cases. This is the new development candidate design for step 2; it is not frozen, reviewed by a human or run on a reserved cohort. A later wording revision aimed at the 8B injection step was rerun on both models, found no improvement and two regressions, and was reverted with its receipts retained; the receiving-assistant text now names the drafted prompt as untrusted reference data.

The [November 11 algorithm upgrade](docs/algorithm-upgrades-2026-11-11.md) keeps the strongest original source anchor first, maximizes additional weighted line coverage in the second window, removes overlap, and stabilizes optional embedding cosine scores. A cross-file regression rejected the original dev33 pair-first objective before merge; dev34 preserves the cancellation guard when four files compete for primary slots. All 493 Python tests pass on 3.12 and 3.14. These synthetic mechanical results do not qualify semantic retrieval, actual models or workflow savings; ACC-01, ACC-02 and MET-01 remain open.

The dev35 [excerpt byte-budget follow-up](docs/excerpt-budget-fitting-2026-11-11.md) retains whole-line source around the strongest match when its surrounding window exceeds the remaining byte cap. It preserves exact source and hashes, discloses shortening in the workbench and both handoffs, and still omits an anchor line that cannot fit. This adds mechanical coverage; semantic completeness and workflow savings remain unqualified.

The [reproducible source-span diagnostic](docs/source-span-development-2026-11-11.md) compares dev32 with dev35 on six exposed synthetic cases. Required spans improve from 11/18 to 17/18 while required-file hits move only from 10/12 to 11/12; repeated source-line occurrences fall from three to zero. The oversized anchor remains a counted miss. Exact-source audits and 515 tests support these bounded mechanical results; no unseen, model, host or savings gate is closed.

## Next qualification steps

The [recall-comparison compatibility follow-up](docs/recall-comparison-limits-2026-11-11.md) repairs an older validator ceiling that rejected current default and expanded collector receipts. Producer-to-comparer regressions cover the real CLI path while preserving exact pair identity and budget requirements. This improves the evaluation tooling; it does not supply new retrieval or model-quality results.

- [ ] **1. Complete actual-PC/model qualification (partial).** Startup, installed-package identity, hardware observations and pinned Qwen 3 8B metadata are now recorded privately; the local in-app-browser demo/readiness walkthrough passed the stated cases in `docs/pc-readiness-2026-11-05.md`. The shared daemon still reports cloud features enabled, so it received metadata-only requests. A separate cloud-disabled daemon completed ten Qwen 3 8B attempts with retained receipts. Persistent copy feedback, selectable text and JSON export passed the stated installed-browser checks; a final synthetic brief also passed exact native and manual clipboard readback. Earlier empty readbacks are retained; broader browser checks and natural model-change/failure scenarios remain open. Use `docs/PC-CHECKLIST.md`.

- [ ] **2. Improve and review real Ollama screening (partial).** Preserve all trials in [evaluation status](docs/evaluation-status.md), including prompt regressions, timeouts and thinking truncations. The larger-budget retry hypothesis improved, but change review still omitted a requested example, hardware inventory and the visible remote branch remained misstated, and concurrency was lost. Freeze a new candidate or preparation task design on development material; require complete answers, better useful handoffs, no critical unsupported claims and no lost baseline successes before a new reserved cohort. The shipped compatibility guard and exact evidence do not establish semantic accuracy. Human qualification and original receipt recovery remain open; see ACC-01.

- [ ] **3. Qualify real host delegation (partial).** Installed SDK 2.3.0 stdio/shared checks and actual Codex synthetic handoff/cancellation checks passed; see docs/codex-host-handoff.md. Exact task/source, refused project access, paused AI and completed-job cancellation were verified. A follow-up explicitly stopped one owned preparation runner: Codex observed RUNNING/busy, cancelled it, was refused cancelled evidence, then completed a fresh task. Timeout/disconnect/restart, cancellation during actual model work and local-model orchestration remain pending. Claude Code was signed out; qualify it when authenticated and qualify consumer ChatGPT separately. Complete when each supported host can delegate, retrieve exact evidence, receive uncertainties and handle failure/cancellation without an unsupported final-answer claim. These synthetic checks do not close INT-01 or qualify private source.

- [ ] **4. Compare correctness on unseen tasks (partial).** External datasets, frozen identities and separate review are implemented. Ten separately authored cases were kept out of prompt tuning and then evaluated with original/experimental prompts; the cohort is now exposed. See [the retained comparison](docs/reasoning-screening-2026-11-05.md). The latest budget candidates failed development, so a new reserved cohort has not begun. Once a candidate passes, freeze it before authoring/reserving fresh cases, then compare the same native host/settings with deterministic evidence and local-model-assisted evidence. Review final outcomes, critical misses, unsupported claims and useful abstention. AI assessment, repeated known cases and instruction-masked labels are not independent human qualification or promotion authority.



  The [first change-review candidate](docs/change-review-candidate-2026-11-08.md) is development-only. Its exposed synthetic packet found 5/5 predefined source anchors versus 2/5 for the unchanged generic brief. It was frozen for a [two-case paired host diagnostic](docs/change-review-host-trial-2026-11-08.md): the corrected native and prepared arms each met 6/8 strict answer criteria, so the quality gate failed. The initial no-retrieval setup group and corrected attempts are retained. No efficiency benefit or normal UI/adapter promotion is established.

  The next [public change-review probe](docs/change-review-public-result-2026-11-08.md) pinned two ReviewBench PRs and completed eight host answers after two retained preflight failures. Both arms found the same actuator issue and both missed several source-backed findings; the prepared arm used 47.0% more reported input and 49.5% more summed host time in this small run. The AI mapping is provisional and public cases are now exposed. Redesign on new development material, obtain separate human review, and keep the candidate out of normal routes.

## Product and release work

- [ ] **6. Build per-PC calibration and profile storage.** Detect supported capabilities, bound time/memory, compare candidates/settings, persist versioned profiles and invalidate them after relevant model/runtime/hardware/settings changes. Complete when identity enforcement, held-out review and safe fallback work on real machines. Current trials support manual screening; automatic tuning remains planned. See CAL-01 and `docs/per-pc-calibration.md`.

- [ ] **7. Connect and verify the whole user journey (partial).** The source launcher selects supported Python and Local AI on/off now persists across restart. In-app session-only folder connection is implemented. Durable jobs and profile persistence remain open. Follow `docs/UX-WORKFLOW.md`: shared GUI/adapter job-policy-pause semantics, guided first run, clearly pinned results, actionable recovery and honest assistant handoff. Build the planned tuning/license views from actual records. Complete when real task walkthroughs and desktop/phone/keyboard/reduced-motion checks pass, with measured/unknown/published/local results distinct. See UX-01, UI-01 and `docs/per-pc-calibration-ui.md`.

- [ ] **8. Qualify secret/private-data handling.** Define permitted handling in ordinary files, captured evidence, logs, exports and host handoffs; test the chosen block/preview/redaction behavior without silently altering exact evidence or hiding gaps. Complete when those cases are verified before sensitive-source handoff qualification. Filename exclusions alone do not close SEC-01. In `0.4.0.dev30` a [warn-only credential screen](docs/credential-screening-2026-11-09.md) checks the request, excerpts, map first lines and line index for high-confidence credential formats, and shows masked findings before copying without altering exact text. Blocking or confirm-before-copy, non-credential private data and any qualification remain open.

- [ ] **9. Complete security, dependency and license review.** Independently review boundaries, broaden hostile-input/sustained-load checks, pin actual dependency/model artifacts and retain their required notices. Complete when applicable findings and distribution gaps have recorded dispositions and no release blocker remains for the promoted feature. The tested connection cases do not close the wider audit. See SEC-02–SEC-06, LIC-01, `KNOWN_ISSUES.md` and `docs/LICENSING.md`.

- [ ] **10. Prove recovery and package support.** Exercise unavailable models, timeouts, cancellation, source/model changes, restart, cold/warm behavior and measured memory on target PCs. Implement durable recovery/profile persistence where promised; document safe setup, update, rollback and uninstall. Complete when the actual package preserves user projects/data and supported workflows survive the stated failure cases. Linux is the current development target; Windows needs its own equivalent read/process boundary and qualification before support. See REL-01 and PLAT-01.

Steps 1–2 require the actual local model/PC. Host-dependent steps need the supported client and account. Profile/UI/security development can proceed separately, while their real-machine and qualification checks remain open. Do not treat a pending item as completed because another layer passed tests.

## Evidence already available

- Standalone source package with self-contained synthetic fixtures.
- Evidence collector, optional bounded Ollama transport, local interface and recorded demo preview.
- Startup diagnostics, checkpointed trial capture and separate review scoring.
- New owner-PC exposed screening with a retained timeout, ten reviewed smaller-model notes and a checksummed portable review packet; no model promotion.
- Tested pre-source thinking-mode refusal with exact evidence retained; rejected prompt experiment and portable comparison records.
- Shared local GUI/adapter jobs, routed policy, scoped project access and session pause/cancel verified through native clients.
- Selected local connection/queued-expiry regressions and owned-runner process checks; the [integration record](docs/publication-2026-11-09.md) records the current source and installed validation.
- Installed-package PC readiness and actual local metadata/UI checks; successful synthetic JSON export and selectable handoff text, with one exact native/manual clipboard transfer verified and remaining qualification gaps retained explicitly.
- Actual Codex evidence-only synthetic handoff and injected cancellation/recovery, with opt-in replay and sanitized receipts; full host qualification remains open.
- Paired final-host diagnostics: 9/10 versus 8/10 with local notes, and 8/8 in both native-search/deterministic-preparation conditions. Timings, usage, separate AI grades and failed setup are retained; useful whole-task savings remain unproved.
- PC checklist, Known Issues/release rules, licensing inventory and per-PC GUI/calibration specifications.

Keep `KNOWN_ISSUES.md` as the issue-status record and `docs/PC-CHECKLIST.md` as the detailed real-machine runbook. Mark items complete only with the relevant recorded evidence.
