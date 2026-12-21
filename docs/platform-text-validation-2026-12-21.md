# Platform text development validation

December 21, 2026, America/Chicago. Candidate `0.4.0.dev39`, based on remote main
`caeb57c5c4297e35c149725643c61b67108e2f51`. Implementation scope and acceptance
criteria are in the [one-page design](platform-text-design.md); run instructions
are in [the text guide](platform-text.md). This is a development record, not
release, real-model accuracy or independent security acceptance.

## Identity and preservation

The owner's initial checkout was at `f9753fb`, with extensive modified and
untracked prototype work. It was preserved. Development used a separate
`codex/platform-release-20261221` worktree created from fetched current main.
No original archive, fixture, historical output, private export or prototype
asset was imported or rewritten. The original workbench remains the default;
`--platform` opens the new text view in the same loopback service.

The candidate wheel is `shake_and_bake_assistant-0.4.0.dev39-py3-none-any.whl`.
Its SHA-256 is
`b28b64afd78bb414580bd345e9ebe5483d3aea05148a78d09dcf3cea004f470e`.
It was built with Python 3.12, setuptools 78.1.1 and wheel 0.46.3, then checked
against every source module, packaged asset and legal file. There are no core
runtime dependencies. An isolated installation outside the source checkout was
checked with `PYTHONPATH` unset.

## Checks performed

| Layer | Result and boundary |
| --- | --- |
| Baseline | 542 existing Python tests passed on Python 3.12 before edits. An initial unsupported default Python 3.10 invocation failed; it is not a supported-runtime source regression. |
| Source core | 557 tests passed on Python 3.12 and 3.14, including 15 new text/HTTP/child checks. |
| Text transport | Actual bounded Linux child and simulated loopback model: exact Unicode/BOM/CRLF originals, receipts, refusal before text submission, malformed/incomplete output, identity drift, missing usage, shared busy/pause/cancel and retry. |
| Browser state | Nine dependency-free event/deferred-transport checks: reordered input-object keys, newer input, lost acknowledgement reconciliation, definite refusal, cancellation race, stale clipboard feedback, invalid UTF-8, interrupted file selection and expired acknowledged-task recovery. |
| Existing JavaScript | 83 readiness, clipboard/activity, request-deadline, file-launch and server-startup checks plus frontend smoke passed. |
| Installed package | 557 tests, packaged-demo/shared-state smoke and saved Local AI preference restart checks passed in isolation. |
| Optional SDK | Hash-locked official SDK 2.3.0 stdio subprocess, shared service and in-process smoke passed; five tools, no model/cloud calls, publication cleaned up. |

All committed fixtures and model replies are synthetic. Program checks do not
qualify model semantics or every browser, assistive technology or filesystem.

## In-app browser walkthrough

The actual page and Python service ran against a deliberately simulated local
model. The following steps were observed in the Codex in-app browser:

1. **Original-only review:** entered a request with leading whitespace, a newline
   and Unicode. The original-only editor and captured original retained it and
   explicitly said no model was used.
2. **Explicit preparation:** Local AI on, metadata-only refresh, model selection
   and trial consent preceded generation. A first walkthrough exposed a JS
   object-key-order comparison bug; the fix compares actual input fields and has
   a deferred-response regression. The corrected run showed the unverified draft,
   unchanged original, local usage and uncertainties together.
3. **Edit and copy:** edited the outgoing draft. Actual clipboard readback matched
   that exact displayed edit. The page reported copying without claiming delivery.
4. **Export:** the downloaded JSON preserved the exact original, edited outgoing
   request, `edited=true`, synthetic local-model receipt and `provider_usage=null`.
5. **Narrow/manual copy:** at 390 × 844, controls and review reflowed without
   horizontal overflow (390 px viewport, 375 px document client area). Manual
   selection covered the exact outgoing text. The viewport override was temporary.

Screenshots and the synthetic exported JSON were retained privately with local
validation artifacts. No real user source, provider account or chat submission
was used. These are observed development steps, not a representative usability
study or formal accessibility audit.

## Actual local-model development walkthrough

The owner delegated model choice during this work. Official registry entries for
[Qwen3.5 4B Q4_K_M](https://ollama.com/library/qwen3.5:4b-q4_K_M) and
[Qwen3 1.7B](https://ollama.com/library/qwen3:1.7b) were checked before download;
both report Apache-2.0 terms. These weights were downloaded into a separate
private development cache and are not bundled or committed. Runtime metadata is
not an artifact-redistribution review.

The existing Ollama 0.40.23 process listened only on loopback with
`OLLAMA_NO_CLOUD=1`; its log confirmed `Ollama cloud disabled: true`. The initial
metadata-only inventory was empty; that owned probe was stopped before starting
this isolated development runtime. No shared daemon or owner installation was
reconfigured. No provider API or consumer chat submission was used.

| Pipeline / app | Model and attempt | Recorded outcome |
| --- | --- | --- |
| `platform_text_v1`, source, 30-second client limit | Qwen3.5 4B, first and explicit retry | Both timed out; originals retained, no partial draft accepted. The first runner startup alone took about 25.8 seconds. |
| v1, source | Qwen3 1.7B, same exposed workshop case | Draft at 28,966 ms; local reported input/output 212/118. Original intact. |
| `platform_text_v2`, installed wheel, 60-second client / 75-second runner / 76-second parent limit | Qwen3 1.7B with BOM/CRLF text attachment | Draft at 1,991 ms; reported input/output 255/110. Exact file text retained. |
| v2, installed wheel | Qwen3.5 4B trial | Cancelled owned preparation; previous review and original retained. The stage of daemon inference at cancellation was not established. |
| v2, installed wheel | Explicit Qwen3.5 4B retry | Draft at 16,469 ms; reported input/output 251/308. Original retained. |

The v2 deadline change responds to the nearly exhausted v1 cold-start budget;
the source/evidence worker retains its earlier deadlines. The parent-bound test
allows an active text runner after 50 seconds of synthetic elapsed age, then
terminates/reaps it beyond 76 seconds while preserving the original. This is a
bounded cold-start allowance, not automatic timeout tuning or model promotion.

These timings are exposed development observations with different cache/runtime
conditions and pipeline versions, not a paired speed comparison. The later 4B
completion does not establish that the deadline change caused a speed improvement.
Raw attempts, the failed attempts and source/installed JSON records remain private
under local validation artifacts. Earlier 30-second records are retained separately.
GPU startup reports do not measure model fit, throughput or animation contention.

### Quality observations and remaining gates

The author observed that the source 1.7B draft retained the requested 30 minutes,
3 examples, offline/standard-library restriction, 5-question quiz and topic-first
condition. Its uncertainty list repeated known requirements. In the attachment
case, 1.7B shifted the speaker in its last sentence. The 4B retry answered as an
assistant rather than producing the requested reusable request. Both remain
unqualified; schema, citations and successful inference do not establish faithful
preparation. Review/edit or original-only handoff is required. The installed outgoing text was explicitly corrected in the editor before copying;
actual clipboard readback matched that edit. Export retained the raw model reply,
`edited=true`, the exact BOM/CRLF attachment and `provider_usage=null`. These
observations are AI author review, not independent human scoring or unseen qualification.

Broader actual-model cold/warm/failure trials, independent human faithfulness
review, representative keyboard/assistive-technology/device trials, security/privacy
review and whole-task benefit remain open. Voice, original phoenix effects,
hardware-aware model suggestions, integrated Lab, durable recovery and provider
APIs remain later work. A smaller request or local timing establishes no
subscription, quota or billing saving.
