# Local workbench HTTP reference

**Product direction (December 21, 2026):** see the [Platform and Lab specification](platform-vision.md). This guide retains its existing implementation or acceptance scope; text and voice are development slices; microphone acceptance, phoenix effects and unified Lab remain open.

This is the internal loopback browser/bridge contract in dev40, not a public or multi-user API. `gui.py` binds `127.0.0.1`; use [official stdio/shared setup](shared-coordinator.md) for an assistant host. See [current status](current-status.md), [architecture](architecture.md) and [helper methods](helper-contract.md) for the corresponding source identity and boundaries.

## Browser session

`GET /` serves the local page and sets the HttpOnly, SameSite=Strict `sb_session_<bound-port>` cookie. Static assets are served locally. Authenticated API GETs require the exact permitted Host and session cookie, refuse cross-site fetches, and validate Origin when present. Browser POSTs additionally require a permitted local Origin and the current `X-SB-CSRF` value returned by `GET /api/state`. The permitted Host/Origin sets use localhost and 127.0.0.1 at this server's bound port. CSRF/session values are capabilities; do not put them in source, logs, examples or public documentation.

Session tokens rotate on service restart, which also loses session-only folder approvals and service jobs. This open tab fetches the root page for renewal only after explicit **Retry connection**, using a bounded same-origin request followed by authenticated state. It does not reload the page or replay a POST. Another tab opening the root can also refresh the shared cookie. Cookie renewal on the same running service does not revoke that service's projects/jobs; a changed service identity invalidates old response ownership and missing approvals must be explicitly reconnected.

## Endpoints

### Platform text tasks (dev39)

`GET /platform` sets the same service cookie and serves the text workspace.
Its API uses the same Host, Origin, session and CSRF controls as the source
workbench. `GET /api/text/state` returns its CSRF token, Local AI/trial gates,
input cap and retained text task/request IDs with native states. It does not
return input content or run a model. The text view shares the existing
`/api/settings` and `/api/inventory` operations below.

| Method/path | Contract |
| --- | --- |
| `POST /api/text/tasks` | `request_id`: 32 lowercase hexadecimal characters; `input`: exact `text` and an `attachments` array of exact `name`/`text` strings; `candidate`: installed `model`, pinned `digest`, `acknowledged: true`. Requires enabled Local AI/policy and owner-enabled candidate trials. Returns HTTP 202 and an owned task ID/state. |
| `GET /api/text/tasks/<task_id>` | Native state, exact original input and pinned model identity. A completed dev42 `DRAFT` includes `platform_text_v3`, its input hash, raw unverified `model_draft`/`uncertainties`, `handoff_schema: platform_handoff_v1`, the application-built complete `draft`, requested settings, reported local usage and elapsed time. The parent reconstructs the handoff from its original input before accepting it. Refused, cancelled or expired work never becomes a successful draft. |
| `POST /api/text/tasks/<task_id>/cancel` | `{}`; terminate/reap this app's runner if active. A completed task may already be done. Does not prove daemon work stopped. |

Input is capped at 6,000 UTF-8 bytes of canonical JSON and eight text attachments;
invalid UTF-8, binary NULs, extra fields and path-bearing file names are refused.
The conservative context check can refuse smaller input without clipping.
Original strings remain unchanged. Successful records are explicitly unqualified
and unverified, with `final_answer_ready=false` and `requires_host_reasoning=true`.

Repeating a retained request ID with the same exact input and candidate returns
the existing task instead of running another model call. A conflict is refused.
Expiry, eviction or service restart ends this deduplication guarantee. Text and
source tasks share one active child and eight retained handles. Text preparation
does not add an MCP tool, approve a project, invoke commands or contact a provider.
See [recovery and export semantics](platform-text.md).

Dev42 embeds the exact original strings in JSON reference blocks so browser
newline normalization cannot alter file line endings after decoding. It refuses
an outgoing handoff above 96,000 UTF-8 bytes rather than clipping. The receiving
model's context limit remains a separate concern. Review export `platform_review_v3`
retains raw model result, original, outgoing text and applied voice history; its
`context_status` distinguishes complete default, original-only and user-edited
unverified context. Historical v1/v2 exports retain their original semantics.

### Platform voice tasks (dev40)

Voice uses the same browser authentication/CSRF boundary. Both speech launch
paths are selected by the owner, never by an HTTP request or model output.

| Method/path | Contract |
| --- | --- |
| `GET /api/voice/state` | Configured backend's names/hashes/fixed settings or `null`, Local AI gate, duration/retention bounds and recent task/request IDs. No audio/transcript or absolute backend paths. |
| `POST /api/voice/tasks` | Exact `request_id` (32 lowercase hex) and `audio` object with `format: "pcm_s16le"`, integer `sample_rate: 16000`, integer `channels: 1`, and strict `pcm_base64`. Between 0.25 and 120 seconds. Local AI/policy must be enabled and no other service job active. HTTP 202 returns task ID/state. |
| `GET /api/voice/tasks/<task_id>` | `RUNNING`/`CANCELLING`, or terminal `DONE`/`ERROR`/`TIMED_OUT`/`DISCARDED`, code and `audio_discarded`. Only a successful unverified result includes `transcript` and pinned backend receipt. |
| `POST /api/voice/tasks/<task_id>/discard` | `{}`; remove transcript content, request owned-process cancellation and return its current cleanup state. `CANCELLING` is not yet confirmed cleanup. |

Only the exact voice start route accepts the larger, bounded base64-PCM body.
Other routes keep their previous request budgets. No audio path, command or
backend argument is accepted in a body. A retained request ID with identical PCM
is deduplicated; conflicting PCM is refused. There are at most eight speech
handles, expired by a sweeper five minutes after completion. Expiry/eviction or
restart ends deduplication. Speech shares the controller's active-work gate and
Local AI pause with source/text/troubleshooting/shared starts, while retaining
separate bounded result handles. No speech MCP tool is added.

The three-minute worker deadline covers identity checks and transcription.
Anonymous audio/output descriptors close when the owned worker ends, independently
of browser polling. The dev40 browser JSON review export used `platform_review_v2` and
include explicitly applied raw/corrected voice history. Prior v1 exports remain
historical files; no review format authorizes a command or claims provider usage.
Dev42 advances this to v3 as described in the text contract above.
See [retention and recovery](platform-voice.md) and [validation limits](platform-voice-validation-2026-12-21.md).

### Existing source and service operations

POST bodies are JSON objects with `Content-Type: application/json` and a positive Content-Length. The fields below are native HTTP fields; `/api/start`, `/api/result`, `/api/cancel`, `/api/pause`, `/api/models` and `/api/preferences` are browser JavaScript conveniences, not server endpoints. `/api/preferences` writes browser preferences locally.

| Method/path | Request | Response/purpose |
| --- | --- | --- |
| `GET /api/state` | No body | Version, approved projects, recent task metadata, Local AI/policy state, catalog/inventory metadata, CSRF token and shared-mode flag |
| `POST /api/projects` | `label`, `path` | Approve an existing absolute folder for read-only use in this service session; returns validated project identity. No assistant scope expansion. |
| `POST /api/tasks` | `project_id`, exact `task`, `task_kind`; optional `candidate` | HTTP 202 with `task_id` and state; acceptance does not mean completion. Task kinds: code, troubleshoot, documents, search. |
| `GET /api/tasks/<task_id>` | A 32-character lowercase hexadecimal task ID | Actual native state/outcome and retained result. Browser results include exact captured evidence when available. |
| `POST /api/tasks/<task_id>/cancel` | `{}` | Cancel that owned task if applicable; cancellation is not proof that a separate model daemon stopped work. |
| `POST /api/troubleshoot` | `project_id`, exact `error_output`, `command`; optional `working_directory` | Synchronous bounded `failure_source_report`, including project, original inputs, frames/errors, source hashes and limits. Never executes the command. |
| `POST /api/settings` | `enabled`: boolean | Confirm shared Local AI on/off; normal launch persists this boolean privately. Failed saving pauses AI in the current process. |
| `POST /api/inventory` | `{}` | Explicit installed-model metadata refresh; no generation/download. Paused AI returns paused state. |
| `POST /api/computer` | `{}` | Local capability metadata; no Ollama request or measured model fit. |
| `POST /api/model-check` | Exact `model`, 64-character lowercase hexadecimal `digest` | Check selected identity/runtime metadata while Local AI/policy permits it; no source/generation is sent. |

An explicitly acknowledged candidate has `model`, pinned `digest` and `acknowledged: true`. It additionally requires owner-enabled candidate trials and enabled Local AI/policy. Supplying a model name does not qualify it, expand a root or override policy.

For example, the native task payload below requests only synthetic bundled evidence:

```json
{"project_id":"starter-demo","task":"Find the executable slice coverage guard.","task_kind":"code"}
```

`recent` retains native `state` separately from `outcome` and `evidence_available`. A `DONE` result with `DENY`/`ERROR` is failed, not prepared. `ANSWER`/`ABSTAIN` with excerpts is prepared evidence; without excerpts it is incomplete. The browser labels older completion metadata without those facts completed and leaves it manually reviewable. These labels do not claim a verified answer.

## Private shared bridge

`POST /api/helper` is enabled only when the owner publishes a shared connection. It uses the private `Authorization: Bearer ...` capability, requires the permitted Host, and refuses browser Origin or Sec-Fetch-Site headers. Its JSON payload is `{"method": "...", "arguments": {...}}`; the response wraps the method result as `{"result": {...}}`. A method refusal is a structured `DENY` result inside HTTP 200. This authentication is separate from the browser cookie/CSRF path.

The bridge exposes the five scoped helper methods documented in [the helper contract](helper-contract.md). Its permitted projects are fixed by the owner at publication; browser folder connection does not grant access. Connection files/tokens stay outside inspected projects and Git. This trusted-owner loopback design does not isolate hostile local users/processes.

## Bounds and errors

| Boundary | Current limit |
| --- | --- |
| Serialized task/ordinary POST input | 128 KiB |
| Task field | Nonempty valid UTF-8 text, at most 16,384 characters; the serialized request must also fit its byte cap |
| Serialized failed-run POST input | 512 KiB, including JSON encoding; individual fields still have smaller limits |
| Failed-run field limits | Error 64 KiB UTF-8; command and working folder 4 KiB UTF-8 each; no silent truncation |
| Runner result transport | 1 MiB; overflow returns an explicit error rather than altered evidence |
| Concurrent source tasks | One per helper session; retained source jobs at most eight, approximately five minutes |
| HTTP admission/time | Eight handlers, initial idle 3s, cooperative connection deadline 12s, controller wait 8s |
| Browser request deadline | 15s through headers and JSON body; timeout does not prove the operation did not run |

See [connection limits](connection-limits.md) and [source checks](failed-run-workflow.md) for resource/process and source budgets. A failed-run request refuses a busy source-preparation session rather than running a competing source check.

Browser refusal responses generally use HTTP 400 with `{"error":"<code>"}`; authentication/Host refusals use 403, unknown paths 404 and unexpected service failures 503. Admission overload may close the socket instead of delivering JSON. Codes such as `helper_busy`, `unknown_or_expired_task`, `working_directory_unavailable` and `workbench_request_timeout` need their own recovery action. Do not automatically retry task starts, settings, root approval or model work after an uncertain response. Refresh actual state and require an explicit new action.

The failed-run browser retains its prior accepted report through a failed recheck. Captured JSON serializes that report, not edited inputs. A response must match the submitted error, command, working folder and project identity and remain current for both input revision and session generation before replacing it.
