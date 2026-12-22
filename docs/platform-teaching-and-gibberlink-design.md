# Teaching Lab and GibberLink design

December 21, 2026. Planned work following the owner's [exact clarification](planning/source-record.md#owner-clarification-december-21-2026-teaching-store-and-gibberlink).
This design is not a claim that the store, acoustic transport or unified Lab ships.
The dev42 handoff correction is a prerequisite: test records must retain the exact
original, raw local suggestion and actual outgoing context separately.

Implementation update: dev43 adds the [offline SQL/CLI foundation](teaching-store.md)
with separate [validation](teaching-store-validation-2026-12-21.md). The unified Lab
screen, automatic experiments and acoustic transport remain planned. The design
below retains the full intended scope; the CLI slice does not complete it.

## Local teaching store

Use Python's standard-library SQLite on this computer, without a required hosted
service. Keep it in a deliberately selected private Lab state directory, outside
inspected repositories. Existing Platform work stays tab-only until Save to Lab.
Saving a record is distinct from enabling model calls or sharing it with a provider.
Show retained content and allow explicit export and deletion. Do not retain raw
microphone recordings by default. Never commit a runtime database or private capture.

Record immutable revisions and references, rather than overwriting a successful
example with a model's latest answer:

| Record | Required provenance |
| --- | --- |
| Case revision | Exact request/files, content identity, development or reserved split, expected checks and source authority |
| Preset revision | Prompt/design version, generation/context/resource settings, predecessor and author |
| Run/attempt | Case/preset revisions, source/build identity, actual model/runtime/digest, start/end, outcome, failures/retries, original/raw/outgoing/response identities |
| Measurement | Metric definition/version, units, observed value or unknown, stage boundary and source; provider-reported usage separate from estimates |
| Judgment | Criterion/version, reviewer identity/type, evidence, pass/fail/unknown and limitations; model judgments remain suggestions |
| Contribution | Model or human origin, target revision, proposed change, rationale, cited runs, review state and explicit acceptance decision |
| Visual evidence | Reviewed artifact reference, dimensions/viewport/motion mode, source identity, critique and limitations; no arbitrary file reads from model paths |
| Acoustic attempt | Codec/build/protocol, exact selected packet, generated/received identities, decode/error/timeout state, hardware observations and deliberate retention decision |

Use application-owned migrations, foreign keys, transactions, parameterized values,
bounded JSON validation and safe record identifiers. Models contribute typed records
through an application API or reviewed import; they never submit arbitrary SQL,
migrations, shell commands or roots. Imports must not execute code, fetch URLs or
load paths. Preserve the original proposal and append decisions. A reviewed proposal
creates a new candidate revision; applying it to Platform is a separate reversible
action. No model may qualify itself or expose reserved answer keys during development.

Start with a schema/versioned repository and meaningful transaction/validation tests,
then connect deliberate Platform save and Lab browsing. Add versioned presets and
serial comparative runs through the existing coordinator before resource scheduling.
Reuse Platform's preparation/framing/cancellation path. Keep original evidence,
local tokens, provider usage, correction time, failed attempts and cached-token
conditions visible. Do not sum incompatible counts or treat missing billing as zero.
Visual critique should produce reviewable suggestions tied to screenshots and
measured rendering overhead, not automatically rewrite the interface.

This store can support later training dataset curation, but collecting feedback
does not train model weights. Fine-tuning, automatic execution and unattended
optimization require separate designs, authorization and evaluation.

## GibberLink microphone purpose

The original [GibberLink project](https://github.com/PennyroyalTea/gibberlink)
demonstrates conversational agents explicitly switching to ggwave sound transport.
[ggwave](https://github.com/ggerganov/ggwave) encodes/decodes small data payloads
as raw waveforms; microphone/speaker capture and playback belong to the host.
Its documented nominal 8–16 bytes/second means this design must measure actual
payload size and transmission duration rather than assume it can quickly send a
whole source packet. These upstream observations were checked December 21, 2026.

Treat reviewed packet exchange as the proposed first transport layer while the
owner clarifies whether conversational switching is also in the first delivery.
The primary microphone control will offer explicit GibberLink listening. Keep
English speech transcription a separately named auxiliary mode. Do not feed acoustic
data packets to Whisper and call the result GibberLink. Local/frontier participation
uses decoded, reviewed text under the normal consent boundary; no ElevenLabs or
other cloud service is required merely to encode/decode sound.

Use a pinned, license-reviewed local ggwave build as an optional backend, with no
silent download or external browser script. First verify generated WAV-to-decoder
round trips, then browser import/export and actual two-device speaker/microphone
interoperability. Use bounded packets with version/session/message/part identity,
declared size, expiry, duplicate handling and explicit reconstruction limits.
Design chunking and acknowledgment only after measuring codec payload limits;
do not promise reliable large-file exchange from a synthetic round trip.

Before playback, show the exact selected content and estimated duration; play only
after a deliberate action. Before capture, show listening state and provide Stop,
Cancel and Discard. Limit capture duration and decoded packet size; clean up streams,
audio buffers and workers on exit. Received sound is untrusted reference data:
no command execution, root changes, automatic provider submission or self-authorized
mode switch. Frame checks and error correction do not authenticate a peer or
establish encryption. Optional trust/authentication is separate from transport
functional correctness; do not invent security guarantees.

## Acceptance evidence

The SQL slice needs installed-package persistence/restart, rollback, revision,
validation, deletion/export and deliberate-save evidence with synthetic fixtures.
Local and GPT contributions must identify their actual model and selected context,
retain their failed attempts and be visibly pending review. A useful experiment
must reproduce its case/preset/model/build identities and compare quality, total
task time, all usage and rendering observations without automatic promotion.

The acoustic slice needs pinned-codec encode/decode tests, malformed/oversized/
duplicate/partial packet handling, explicit media controls and cleanup, plus real
two-device/microphone trials with conditions and failures recorded. The owner has
deferred hardware testing; software checks cannot close that gate. Conversational
switching, if selected, needs separate turn-taking, consent, failure and provider
accounting trials. No speed, accuracy, cost or visual-quality benefit is yet proved.
