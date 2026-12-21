# Platform and Lab direction

Owner-requested direction, December 21, 2026. This specification defines the next product, not shipped behavior. See [current status](current-status.md) for the existing app and [delivery plan](platform-roadmap.md) for acceptance gates.

The [dev39 text workspace](platform-text.md) and [dev40 voice preview](platform-voice.md)
are development slices. Their implementation and validation do not establish
acceptance of the complete Platform/Lab vision below.

December 21 implementation update: the owner supplied and authorized the original
phoenix, now byte-preserved in the [dev41 art/effects slice](platform-phoenix.md).
The original requirements below retain their intended acceptance scope; bounded
development observations and open gates are in its [validation record](platform-phoenix-validation-2026-12-21.md).

December 21 owner amendment: the microphone's primary purpose is **GibberLink**;
English transcription is auxiliary. Unified Lab needs a local SQL teaching store
for versioned cases, actual runs, critiques and reviewable model contributions.
The [teaching/acoustic design](platform-teaching-and-gibberlink-design.md) extends
the original voice-only wording below. Neither feature is implemented by the
existing speech slice; both need separate acceptance evidence. Refinement means
measured, reviewed candidate changes, not automatic model training or execution.

## Purpose

Use the user's own hardware and an already installed, locally running Ollama chat model to prepare better requests for Claude and ChatGPT. Reduce total frontier-model tokens, repeated work and completion time while preserving user intent and final-answer quality. These are goals to measure, not guaranteed savings. Local inference has no per-request provider fee, but hardware, electricity, model licenses and frontier services have their own costs and terms.

## Everyday Platform experience

One clear workspace offers a microphone button, text input and explicit file selection. The target flow is speak or type → prepare locally → review/edit → copy and open Claude or ChatGPT. Preserve the original words alongside every draft. Explain readiness, progress, cancel and recovery in plain language. Keep advanced settings behind a separate Lab entry.

Detect installed Ollama chat models and supported hardware, explain a suggested choice, and allow an easy override. Model discovery is not accuracy qualification. Unsupported models or insufficient memory must produce a clear explanation and preserve the input; never silently substitute a remote model or download weights. General compatibility is a target across supported Ollama chat models, not a present universal guarantee.

The target voice path records only after explicit user action, shows recording state, supports stop/cancel and transcribes on the computer. No audio is uploaded. Allow transcript correction before preparation and sending. Define audio retention and deletion explicitly; default to discarding temporary audio after transcription. Missing local speech software must have an actionable setup path. Browser speech recognition must not be assumed local.

Manual copy and opening the selected chat works without an API key. Copy/open does not send or provide access to a conversation. Optional direct API delivery is a later, explicit opt-in with the user's key, payload review, cost visibility, cancellation and safe credential storage. A consumer subscription must not be presented as API credit. Existing read-only project boundaries remain in force.

## Lab experience

Use the same preparation pipeline as Platform mode. Expose local chat/speech models, templates, context budgets, compression, generation settings and resource limits through understandable controls. Version every preset; applying a Lab preset to everyday use is an explicit, reversible action. A good development run alone cannot qualify a model.

Save repeatable test cases with deliberate retention controls. Compare baseline and assisted end-to-end tasks with the same frontier model, tools, source access and answer-quality criteria. Separate local tokens from provider-reported usage and estimates. Include preparation, transcription, cloud time, retries, follow-up turns, failures and corrections. Unknown usage stays unknown. Report quality, unsupported claims, omitted requirements, stage latency, total time, resource observations and settings identities. Export readable reports plus structured CSV/JSON, with privacy review before sharing. Do not fabricate GPU memory measurements when unavailable.

## Phoenix and accessibility

Preserve the original phoenix artwork as an unchanged base layer. Add flames, embers and glow that match its detail and palette, with restrained idle, listening, preparing and sent states. Keep state labels available without motion or color. Respect reduced motion, pause hidden-window effects, and measure animation overhead while local inference is running. The artwork is not present in the reviewed source tree; implementation requires the original asset and its permitted use. Do not replace it with an approximation and claim fidelity.

## Proposed implementation choices

| Choice | Reason and status |
| --- | --- |
| Existing Python service and loopback web workspace | Reuse scoped collection, jobs, cancellation and review/export; validate additions before changing the dependency baseline. |
| Local Ollama adapter | Reuse installed-model discovery and bounded transport; expand compatibility only with explicit failure behavior and tests. |
| Pluggable local transcription backend | Keep audio on-device and permit hardware-specific choices; backend and packaging remain to be selected and measured. |
| Layered browser effects | Preserve artwork and avoid a heavy animation engine; choose CSS/canvas after measuring rendering and inference contention. |
| Shared run records and versioned presets | Give Platform and Lab the same reproducible pipeline; storage schema, retention and recovery remain implementation decisions. |
| Local SQLite teaching store | Version cases, runs, measurements, judgments and contributions with deliberate retention; no required hosted database. Planned in the owner amendment above. |
| Local ggwave acoustic adapter | GibberLink packet encode/decode and deliberate microphone/speaker controls; separate from English speech recognition. Codec and hardware qualification remain open. |

## Acceptance

An everyday user can complete a first text request without advanced controls, and a voice request after local speech setup. Review, cancel, retry, original-input recovery and manual handoff work under model/service failures. Keyboard, narrow-screen and reduced-motion journeys receive actual walkthroughs. A Lab run is reproducible from its recorded identities, settings and case, preserves failures and exports honest accounting. Claims of faster or cheaper operation require paired full-task evidence with no unacceptable quality regression.
