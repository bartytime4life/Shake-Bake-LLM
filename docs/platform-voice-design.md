# Platform stage 2: local voice input

December 21, 2026. Design before implementation, based on merged main
`90815af`. Implements a development slice of [stage 2](platform-roadmap.md);
actual microphone and representative-user acceptance remain separate gates.

## Screen and data flow

Add a compact voice panel above the existing request, without replacing typing,
text attachments, source evidence or manual handoff. Its sequence is **Record →
Stop → Transcribe locally → Correct → Add to request**. Each transition is an
explicit action. Show a recording timer, Stop and Discard; stop on the two-minute
limit, hidden tab or leaving the page. A pending browser permission request can
be cancelled; a later permission grant must immediately release its tracks.
Never automatically prepare, copy or submit the transcript. Adding it appends
to the existing request; it cannot replace newer typed words. Preserve the raw
recognizer transcript beside the correction and in deliberate review exports.

Capture mono PCM through a local AudioWorklet, with a verified 16 kHz audio
context, rather than browser speech recognition. Only explicit Transcribe sends
bounded PCM to this app's authenticated loopback endpoint. There is no remote
speech endpoint, upload, browser recognizer, download or provider fallback.
Browser permission, secure-context or resampling failures retain typed input and
explain recovery. English is the initial supported transcription language.

## Components and choices

Reuse the existing loopback server, cookie/Origin/CSRF checks and owner-thread
coordinator. Configure a trusted `whisper.cpp` **whisper-cli** executable and one
local GGML model using paired absolute launch options. Browser/model input
cannot choose either path or arguments. Without configuration, show setup
instructions and leave typing fully usable. No core Python dependency is added.
CPU-only inference with four threads avoids silently taking the Ollama GPU;
latency and accuracy still require measurement on the owner's hardware.

A dedicated bounded speech worker shares the service's one-active-job gate with
text, source, troubleshooting and shared-assistant starts. Transcription needs
Local AI enabled and the owner policy enabled; it does not qualify a speech or
chat model. Pin executable/model hashes and fixed settings in its receipt,
validate identity before/after the run, reject empty/oversize/invalid output, and
treat every returned word as unverified data. Launch trusted code without a
shell, inherited application secrets, browser listener or model-selected flags.

Use anonymous temporary audio/output files outside inspected roots, private
descriptors, Linux parent-death supervision, an output limit and a 180-second
deadline. Cancellation terminates and reaps the owned process before reporting
audio discarded. A supervisor enforces cleanup even when the browser stops
polling. Anonymous files are unlinked storage, not a claim of physical erasure,
encrypted swap or sandboxing an arbitrary executable. Only configure a trusted,
locally built backend with local weights.

## Retention, recovery and acceptance

PCM stays in tab memory until transcription/discard/reload; it is released after
the start attempt, including uncertain acknowledgements. The server retains no
audio after its worker exits. Keep at most eight session task handles and their
transcripts for five minutes; explicit Discard removes transcript data and
cancels active work. No audio download, history, SQLite store or log is added.
Lost acknowledgements reconcile by request ID without automatically replaying
audio. Show whether cleanup is confirmed; failure cannot silently become a new
recording or overwrite a previous transcript. Local AI pause cancels speech as
well as other jobs. Deliberate JSON export may contain raw/corrected transcripts;
tell the user and preserve unknown provider usage as unknown.

Acceptance needs synthetic process/HTTP/state tests (bounds, cancellation,
retention, identity drift, malformed output, mutual exclusion, late permission,
hidden tab and lost responses), a source-matching installed wheel, unchanged
source/MCP regressions, a real local backend development run and an actual owner
microphone walkthrough with correction, Stop/Discard and deletion checks.
Synthetic audio, fake devices and passing CI do not establish real microphone
quality, universal browser support or full voice-stage acceptance.
