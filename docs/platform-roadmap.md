# Platform rebuild delivery plan

December 21, 2026. [Product specification](platform-vision.md); [existing source status](current-status.md). Every stage below remains pending acceptance. This documentation update implements no product feature.

| Order | Deliverable | Completion evidence |
| --- | --- | --- |
| 1 | Text flow end to end: simple workspace, local preparation, editable review, original input, copy/open, understandable failures | Real local-model walkthrough plus input preservation, no silent uploads, failure/cancel/retry and manual handoff checks. Retain source-evidence workflows. |
| 2 | Local microphone capture and transcription | Actual microphone/hardware test, confirmed local backend, corrected transcript, stop/cancel, retention/deletion and missing-backend recovery. |
| 3 | Original phoenix with animated fire | Original asset retained; visual comparison, state transitions, keyboard/reduced-motion/hidden-window checks and measured inference contention. |
| 4 | Unified Lab | Same pipeline, versioned presets, reproducible paired tests, latency/usage/quality records, failure retention and CSV/JSON/readable exports. |
| Later | Optional direct provider API delivery | Explicit opt-in, secure keys, reviewed payload, provider accounting, recovery and current official integration documentation. |

Before implementation, review the existing architecture and dependencies and record a one-page design of screens, data flow, choices and reused components. After each stage, record how to run it, checks actually performed, observed limitations and remaining acceptance work. Do not discard prior diagnostics, source integrity or evaluation evidence to simplify the UI.

Installed-model discovery and a recommended default must not bypass existing qualification gates. Evolve those gates deliberately with compatibility tests, visible unqualified status, owner control and safe fallback. Preserve separate development, model-quality, owner-PC, provider and release evidence.
