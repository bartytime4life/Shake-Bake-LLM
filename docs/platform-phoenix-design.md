# Platform stage 3: original phoenix and bounded effects

December 21, 2026. Design written before implementation against dev40 `20b8713`
(PR #86 was then a draft; it is now merged, with test follow-ups in PR #87).
CI and merge state remain separate claims. The owner confirmed
that the original prototype's `src/shake_bake/web/phoenix.webp` is the intended
original and may ship in the public repository and app. Copy only that asset;
preserve all 236,966 bytes and SHA-256
`2f87c4bc23b2a139a36e1dc0a524e49df386eb3e1dc5e8820d85a79bdc315e3f`.
Its native size is 2022 × 778. No other uncommitted prototype work is imported.
This permission record does not invent an artist, attribution or broader license.

## Screen and state flow

Keep the existing graphite workspace, serif heading and system-font controls.
Use the unchanged original as the full, uncropped base of a compact voice hero.
Place the existing Record/Stop controls over a quiet lower portion, with adequate
contrast and real keyboard buttons. Keep text, file selection, review, exact
original, recovery and source-workbench navigation. Speech setup/privacy can be
progressively disclosed without hiding recording, Stop, Discard or the retention
facts needed to decide whether to record. No microphone is started for a visual
demonstration; actual hardware acceptance remains deferred by the owner.

One visible text label identifies idle, listening, preparing and copied states.
Listening means actual capture, not a pending permission dialog. Preparing covers
local chat preparation/transcription; errors/cancellation preserve their existing
explicit messages and original-input protection. The roadmap's future sent
visual uses a brief **Copied · paste it yourself** state today, only after the
existing exact clipboard success check. No delivery or provider usage is claimed.
Changing input revokes stale copied feedback. Manual selection alone is not copy.

## Components and motion boundary

Layer a transparent, bounded canvas over the static `<img>`; never redraw,
filter, replace, recrop or animate the base image. Add small flames/glow/embers
matching the gold/scarlet palette. Reuse the existing plain HTML/CSS/JavaScript
pipeline and CSP with locally packaged assets; no animation engine, CDN, font
service, image regeneration or dependency. Expose semantic state through narrow
callbacks in the existing text/voice controls, with no new model/backend command.

Target at most 12 drawn frames/second, 18 embers and a bounded backing buffer
(maximum DPR 1.5, approximately 960 × 370 CSS pixels). Idle can use a lower rate.
Use requestAnimationFrame with a throttled scheduler; cancel all draw scheduling and
clear the overlay when hidden, paused, reduced-motion or manually disabled.
Reduced-motion keeps the original and every text state usable. Provide a
keyboard-operable **Animate phoenix** control; preference remains tab-only.
The one-shot 3.5-second semantic Copied feedback timeout can remain with motion
off/reduced, but is cancelled on hidden/page exit; stale feedback must not revive.
Keep frame/draw-time diagnostics in DOM data attributes for development checks,
outside the product decision flow. Stop the loop on page exit.

Browser scheduling and reduced-motion behavior follow the platform APIs:
[requestAnimationFrame](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame),
[visibility](https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API),
[reduced motion](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion).

## Acceptance and measurement plan

Verify original asset/package hashes, actual served bytes, semantic transitions,
late clipboard ownership, keyboard/narrow layouts, missing speech and model
failures. Synthetic state checks must prove hidden/reduced/off/exit scheduling
stops without disabling preparation. Real browser checks remain distinct from
fake devices and model quality. Record desktop/narrow screenshots with effects
on/off and reduced motion. Original art fidelity is byte preservation plus
visual comparison, not a claim of pixel-identical browser resampling.

Before measuring, freeze the exposed synthetic request, pinned local model,
runtime/settings, viewport/visibility and alternating effects-off/on order.
Record completed and failed attempts, full preparation latency and renderer
task/script/layout/draw counters. Use multiple paired runs; distinguish cold
startup from warm behavior and never discard failures to improve a summary.
Target under 1 ms mean canvas draw time and no obvious sustained >5% renderer
core-time overhead in the measured window. Here overhead means the paired median
increase in renderer TaskDuration divided by observation-window seconds is at
most 0.05 (five percentage points of one core), rather than a relative percentage
of a near-idle baseline. Inference timing is a limited local
observation, not universal hardware fit or a savings/accuracy qualification.
If contention is material, reduce effects or default them off. No measured
acceptance claim is made until the actual source-matching installed run exists.
