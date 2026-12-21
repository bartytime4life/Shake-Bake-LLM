# Platform rebuild delivery plan

December 21, 2026. [Product specification](platform-vision.md); [source status](current-status.md).
The dev39 text workspace implements a development slice of stage 1; real-model
quality and representative-user acceptance remain pending. The dev40
[voice preview](platform-voice.md) adds a development slice of stage 2, with
[design](platform-voice-design.md) and [validation](platform-voice-validation-2026-12-21.md).
Actual microphone acceptance remains pending. Stage 3 now has a dev41
[original-art development slice](platform-phoenix.md), [design](platform-phoenix-design.md)
and [validation](platform-phoenix-validation-2026-12-21.md); actual hidden-window,
broader contention and representative-user acceptance remain open. Stage 4 is
still planned. The [native model diagnostic](platform-native-model-trial-2026-12-21.md)
retains current local/GPT responses and quality failures without model promotion.
See its [design](platform-text-design.md), [run guide](platform-text.md) and
[validation record](platform-text-validation-2026-12-21.md).

| Order | Deliverable | Completion evidence |
| --- | --- | --- |
| 1 | Text flow end to end: simple workspace, local preparation, editable review, original input, copy/open, understandable failures | Real local-model walkthrough plus input preservation, no silent uploads, failure/cancel/retry and manual handoff checks. Retain source-evidence workflows. |
| 2 | Local microphone capture and transcription | Actual microphone/hardware test, confirmed local backend, corrected transcript, stop/cancel, retention/deletion and missing-backend recovery. |
| 3 | Original phoenix with animated fire | Original asset retained; visual comparison, state transitions, keyboard/reduced-motion/hidden-window checks and measured inference contention. |
| 4 | Unified Lab | Same pipeline, versioned presets, reproducible paired tests, latency/usage/quality records, failure retention and CSV/JSON/readable exports. |
| Later | Optional direct provider API delivery | Explicit opt-in, secure keys, reviewed payload, provider accounting, recovery and current official integration documentation. |

Before each implementation stage, review the existing architecture and dependencies and record a one-page design of screens, data flow, choices and reused components. After each stage, record how to run it, checks actually performed, observed limitations and remaining acceptance work. Do not discard prior diagnostics, source integrity or evaluation evidence to simplify the UI.

Installed-model discovery and a recommended default must not bypass existing qualification gates. Evolve those gates deliberately with compatibility tests, visible unqualified status, owner control and safe fallback. Preserve separate development, model-quality, owner-PC, provider and release evidence.
