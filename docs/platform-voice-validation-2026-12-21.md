# Local voice development validation — December 21, 2026

This dev40 slice starts from merged main `90815af` / PR #85 in an isolated
`codex/platform-voice-20261221` worktree. The owner's original dirty checkout,
original request, frozen fixtures and historical receipts are preserved.
See [design](platform-voice-design.md), [operation](platform-voice.md) and
[full roadmap](platform-roadmap.md). This is not a completed product acceptance.

## Development observations

Seventeen synthetic Python speech tests exercise actual bounded children, fixed
arguments and sanitized environment, PCM/HTTP validation, identity changes,
output rejection, deduplication, process cancellation, parent exit, deadline
cleanup without polling, transcript expiry, idle request release, shared pause
and mutual exclusion with text/source/shared-assistant/failure checks. They do
not record a microphone. All 574 source tests passed on Python 3.12 and 3.14.

Twelve dependency-free Node VM checks exercise explicit actions, raw/corrected
append, late permission cleanup, hidden/closing tabs, permission denial,
unsupported sample rate, lost acknowledgement without replay, expiry, late-result
ownership, shared pause, missing backend/failure recovery, oversize refusal,
discard and exact two-minute/little-endian PCM bounds. Eleven text state checks
include the nine prior checks plus voice busy/append and v2 export/discard checks.
These synthetic device/transport checks are not real browser
microphone or recognition-quality acceptance.

## Real backend development run

No speech backend was initially installed. Built only the upstream `whisper-cli`
target from the official whisper.cpp `v1.9.6` tag, commit
`96ec4d9823e9d0211944172da35f9f29134af990`, in a separate development cache.
The binary reports `1.9.6-dev`; this is a local build, not a packaged release.
Build configuration disabled CURL, CUDA, Vulkan and OpenMP and used static
libraries. No system package installation, backend server or audio upload was
used. The app itself neither builds nor downloads it.

Selected upstream `ggml-tiny.en.bin` from repository revision
`5359861c739e955e79d9a303bcbc70fb988958b1`, 77,704,715 bytes, SHA-256
`921e4cf8686fdd993dcd081a5da5b6c365bfde1162e72b08d75ac75289920b1f`.
The local executable SHA-256 was
`a6d7c5770ccdd23b3cd723cfecb7c8704536de09fd4496f8f8ff3694a048ce0f`.
External software/weights stay outside Git and the wheel. Sources:
[upstream release](https://github.com/ggml-org/whisper.cpp/releases/tag/v1.9.6),
[model repository](https://huggingface.co/ggerganov/whisper.cpp/tree/5359861c739e955e79d9a303bcbc70fb988958b1).

The official checkout's 11-second, mono, 16-bit, 16 kHz JFK sample completed
through the actual supervised adapter in 426 ms on this computer, with a pinned
receipt and `audio_discarded=true`. It recognized the expected public speech
sentence. This exposed single sample and warm local timing establish neither
microphone behavior, general accuracy, dialect/noise coverage, reproducibility
of that timing nor CPU/GPU contention. The model remains unqualified. The saved
development receipt is local and excluded from Git. The installed wheel also
completed this sample through the actual authenticated HTTP/controller/worker
path in 427 ms. Explicit server discard then returned `DISCARDED`, confirmed
audio cleanup and omitted transcript content. That is still the same exposed
sample, not an independent accuracy case.

The in-app browser rendered configured readiness, preserved typed original-only
review and left recording disabled until Local AI was explicitly enabled. No
microphone permission was accepted and no owner audio was captured by the agent.
An installed missing-backend walkthrough exposed setup instructions and retained
typed review. A keyboard walkthrough reached/expanded setup without recording.
At an explicit 390-pixel viewport, the document's client/scroll widths were both
375 pixels, with no horizontal overflow. Temporary viewport overrides were
removed. Actual clipboard readback and downloaded `platform_review_v2` JSON
matched the displayed synthetic original, with empty voice history and unknown
provider usage. Local screenshots/downloads are excluded from Git.
The owner explicitly deferred the hardware walkthrough: continue development,
test later. Actual microphone/correction/Stop/Discard acceptance remains open.

## Final verification and remaining gates

| Check | Observed result and scope |
| --- | --- |
| Source core | 574 tests on Python 3.12 and 3.14, including 17 new synthetic speech/process/HTTP tests |
| Isolated installed wheel | 574 tests from outside the checkout with `PYTHONPATH` unset; packaged demo/shared/persistent Local AI-off smoke passed |
| JavaScript | 12 voice and 11 text event checks on source and installed assets; existing 83 dependency-free checks plus frontend smoke passed |
| Wheel | All package source/assets/legal bytes match; no core runtime dependencies. SHA-256 `f9c190254c2b4b8813d8ce989983a68bcf84faa12c350247ff036e02ebf5e553` |
| Official SDK | Hash-locked 2.3.0 installed only in the isolated test environment; stdio/shared/in-process checks passed, five tools, zero model/cloud calls |

Indexed-file privacy and hosted CI are separate delivery checks. Their identities
are recorded with the draft PR rather than inferred from configured CI steps.
Actual microphone and representative-user acceptance, recognition quality,
independent boundary review, resource measurements, original-art animation,
unified Lab and paired full-task quality/savings evidence remain open.

## Hosted CI follow-up

Initial head `20b8713` exposed a client-side race in the oversized-body HTTP test:
three jobs returned BrokenPipeError while writing the deliberately oversized text
request. The handler had already refused its Content-Length before reading a
body. The corrected test sends only those headers, reads the actual 400 response
and asserts `request_size`; the same large PCM payload still travels in full to
the permitted voice route and must complete. No application limit or runtime
boundary was weakened. Source/installed checks and the new hosted head are
recorded separately from those retained failed runs.

The isolated installed rerun confirmed the HTTP correction and exposed a second
test-only exit race: procfs can disappear between `exists()` and `read_text()`
when the owned child is reaped. The parent-exit assertion now treats only
FileNotFoundError/ProcessLookupError as observed exit, still waits for a live
child to terminate, and still fails if it remains live past the deadline. Other
read failures remain errors. This does not change speech process supervision.
