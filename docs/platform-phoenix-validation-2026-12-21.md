# Original phoenix development validation

December 21, 2026. Development work based on voice `20b8713` (merged PR #86),
including its test-only follow-ups through `ba6944e` (draft PR #87).
The original dirty checkout is preserved. Source, installed, browser, actual-model
and receiving-host observations remain separate; no model is promoted and actual
microphone acceptance remains deferred by the owner.

## Mechanical checks

The source passes 576 Python tests on Python 3.12 and 3.14, including exact image
identity and real loopback serving/MIME/CSP/Host-refusal checks. The isolated
installed wheel passes the same 576 tests. Seven synthetic phoenix scheduling
checks, eleven Platform checks and twelve voice checks pass on source and
installed assets. Existing frontend checks retain their scope. The packaged
demo/shared/Local AI-off smoke and official MCP SDK 2.3.0 subprocess, shared and
in-process smokes pass. The SDK smokes use five scoped tools and no model/cloud
request; they do not qualify a receiving chat client.

The source-matching dev41 wheel SHA-256 is
`bd20e6378e9f36b982a2c5be58684ecd414f4b200a55891ff36081d4a2d77173`.
Its package files, static assets and legal notices match source bytes, with no
core runtime dependencies. Earlier `9abe425f...` was replaced after README-only
metadata updates, before actual model/performance trials. Test fixes and dated
records do not alter this packaged runtime. Git head/tree and hosted CI are
separate publication identities, never inferred from a local pass.

The first installed phoenix-script invocation supplied a file where the harness
expects an asset directory. It refused with ENOTDIR; the caller/CI argument was
corrected to the directory. This was not an application test failure.

## Browser and review boundary

Source and installed browser observations cover the unchanged full artwork,
keyboard/manual off/on, reduced motion, confirmed exact original copy, original
recovery, review-v2 download and overflow-free 390-pixel layout (375-pixel
client/scroll width, full 341 by 131.2-pixel artwork). Fresh review captures cover
1440, 768 and 375 pixels. No microphone was invoked. These are bounded development
checks, not assistive-technology or representative-user qualification.

Installed Claude Code 2.1.294 returned not-logged-in before a model call. The owner
confirmed sign-in and authorized one retry, which returned the same setup failure
in this execution context. Both attempts are retained. There is no Claude model
identity or verdict. The owner authorized GPT fallback. That same-provider OpenAI
GPT visual review returned PASS against the supplied rubric using fresh
desktop/narrow/setup/copy captures. It is not a Claude or cross-provider verdict,
full accessibility review, hover/microphone acceptance or model qualification.

## Actual installed trials

The [public measurement record](../benchmarks/platform-development-2026-12-21/phoenix-measurements.json)
retains the plans, all valid windows and protocol failures. Six primary off/on
runs use the same exposed synthetic request, Qwen3 1.7B digest `8f68893c...`,
Ollama 0.40.23 and default Platform text v2 settings. The visible installed
viewport is 1280 by 2000, device scale 1, with bounded canvas backing. The window
runs from before Prepare through the first rendered terminal control. CDP
renderer metrics include browser instrumentation; they are not OS-wide CPU/GPU
measurements.

An initial disabled-button setup refused before starting a model. One pilot
sampled the terminal state late across tool turns. A second helper reused a stale
pilot binding; its incorrect timing and correct start record were retained
separately. The corrected harness keeps one local record from start to terminal
within the same call. Those protocol failures do not enter paired calculations.

The primary renderer median increase was 0.572 percentage points of one core,
below the predeclared five-point budget. Mean canvas draw was 0.090 ms, below the
1 ms target; off arms drew zero frames. Primary app preparation medians were
1,995 ms off versus 2,329 ms on, so a second plan fixed three reversed-order on/off
pairs before their outputs. The latency direction reversed in two of those three
pairs. Across all twelve valid windows, medians were 2,119.5 ms off and 2,238 ms on;
median additional renderer time was 0.511 percentage points, and mean canvas draw
was 0.087 ms. All twelve produced drafts with matching originals. Daemon metadata
showed no loaded model after each observed cohort.

These short, exposed one-PC observations meet the narrow renderer targets but do
not identify causal inference slowdown or establish negligible contention on
other workloads/hardware. Effects remain controllable. Real hidden-window
acceptance remains open: opening another IAB tab and hiding its panel both left
`document.hidden=false`; no real hidden-state success follows. Synthetic
hidden/exit checks pass; actual reduced motion stopped the frame counter.
Temporary viewport/media overrides were cleared, and the preview was left empty,
idle and Local AI off. No microphone permission was requested.

The [native local/GPT diagnostic](platform-native-model-trial-2026-12-21.md)
records both local candidates, six receiving responses, quality failures and
accounting limits. No model promotion or savings claim follows from either record.
