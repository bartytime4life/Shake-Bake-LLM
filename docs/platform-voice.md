# Local voice input: development preview

Linux, Python 3.11+, dev40. See [design](platform-voice-design.md),
[validation](platform-voice-validation-2026-12-21.md) and [remaining gates](platform-roadmap.md).
Typing, text attachments, original-only review and the source workbench still
work without a microphone or speech software. No speech model is qualified.

## Configure a local backend

The first adapter supports a trusted local **whisper.cpp whisper-cli** and a
local GGML Whisper model. Obtain/build these deliberately from the
[official project](https://github.com/ggml-org/whisper.cpp); follow its license,
model-source and hardware instructions. Backend code and weights are external
tools, not bundled dependencies. The app performs no installation or download,
uses no browser speech recognizer and has no remote speech fallback.

Provide both absolute paths at launch:

```bash
./scripts/run-workbench --platform \
  --speech-executable /absolute/path/to/whisper-cli \
  --speech-model /absolute/path/to/ggml-tiny.en.bin
```

The installed equivalent is `shake-bake-ui` with the same flags. Only configure
files you trust; this adapter does not sandbox an arbitrary executable. Files
must be outside approved source roots. Their hashes are pinned at launch and
checked before and after each run. Changed files require an intentional restart
with the desired configuration. The browser and model output cannot select
paths, commands, flags or policy. Paths are not returned in browser state.

Enable **Local AI** in Local draft settings, then **Refresh speech readiness**.
Speech does not require the chat-candidate trial flag or an Ollama installation.
Chat drafting still requires its existing owner flag, model and acknowledgement.
An owner policy that disables Local AI also blocks transcription. The first
speech adapter uses English, mono 16 kHz PCM, four CPU threads and `--no-gpu`.
This avoids selecting the Ollama GPU; it is not a measured resource-isolation or
hardware-fit guarantee. No ffmpeg or Python speech dependency is required.

## Record, correct and use

1. Choose **Record microphone** and allow this loopback page microphone access.
   Recording starts only after permission and local audio setup succeed. Speak
   after the visible Recording message. Use a current browser on the printed
   local address; `file:` pages and unsupported audio contexts cannot record.
2. Choose **Stop recording**. The microphone is released and the bounded PCM
   recording remains in this tab. The two-minute cap stops automatically.
   Hiding/leaving the page discards an active capture. A cancelled/expired
   permission attempt releases a stream even if permission arrives later.
3. Choose **Transcribe locally**. PCM goes only to this app's authenticated
   loopback service. It runs the configured local backend for at most three
   minutes, including identity checks. Nothing automatically prepares or sends
   the transcript. Source, text, shared-assistant and speech work share the
   service's one-active-job gate.
4. Correct the unverified transcript, especially names, numbers and constraints.
   The original recognizer output remains available. **Add corrected transcript
   to request** appends to the current typed words exactly once. Oversize input
   is refused, never clipped. You can edit the combined request before preparing
   or reviewing the original, then manually copy/open your chosen chat.
5. Use **Discard voice data** to clear tab voice metadata and request server
   cleanup. Words already added to the request remain yours to edit. Save any
   needed reviewed request deliberately; closing/reloading the tab discards its
   voice correction/history. Discard is not a physical-erasure guarantee.

## Retention and failures

| Data | Default retention |
| --- | --- |
| Live capture and stopped PCM | Tab memory until transcription start, discard, relevant pause, or reload/close. Capture never starts at page load. |
| Server audio and stdout/stderr | Anonymous temporary files outside inspected roots; descriptors close after owned worker completion/failure/cancellation. No named audio file, recording history or audio log is added. Cancellation is confirmed only after process cleanup. |
| Server transcript and task metadata | At most eight session handles; five minutes after worker completion, or explicit discard/service exit. A background sweeper expires them without browser polling. |
| Tab raw/corrected transcripts | Until Discard, reload/close, or replacement of the pending correction. Up to eight explicitly applied voice-history entries. No browser persistence is used. |
| Deliberately saved JSON | `platform_review_v2` includes raw/corrected applied transcripts and backend receipts. You control that file's retention and sharing. Text-only export contains only the outgoing editor. |

The server releases its idle request payload rather than retaining the previous
PCM request. Anonymous/unlinked storage does not establish encrypted disk/swap,
memory zeroization or physical erasure. Configure only a trusted local backend;
metadata checks cannot attest arbitrary third-party code's network behavior.

**Discard** cancels active work and removes transcript content. If its response is
lost, the page says cleanup is unconfirmed; use **Check transcription** or retry
Discard. The owned process still has an independent deadline. If the operating
system has not confirmed process exit, cleanup stays pending and new service
jobs wait; the app does not report audio discarded early. A lost start
acknowledgement reconciles using the retained request ID without replaying audio.
After expiry, eviction or restart there is no durable recovery: record again
deliberately. Invalid, empty, oversized or changed-identity results never replace
an earlier correction. A successful recognizer response is still unverified.

Local AI pause cancels server transcription. Same-tab pause immediately releases
capture; a capture in another tab rechecks the service every two seconds and
discards on pause or failed permission confirmation. These small state requests
contain no audio. Permission denial or a missing/busy device leaves typing usable.
Missing backend setup has no automatic fallback. Owner microphone, device/browser
coverage, representative correction quality and assistive-technology acceptance
remain pending; the owner chose to continue development and test hardware later.
