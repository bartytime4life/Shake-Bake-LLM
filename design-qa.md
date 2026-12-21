# Design QA

**Product direction (December 21, 2026):** see the [Platform and Lab specification](docs/platform-vision.md). This guide retains its existing implementation or acceptance scope; planned voice, phoenix effects and unified Lab capabilities are not implied to be available.

## Current scope: 0.4.0.dev37

The current workbench has two compact workflows, **Diagnose a failed run** and **Prepare source brief**. **Connect folder** sits beside each project selector and opens the shared connection form. Optional command/working-folder inputs are in **Run details (optional)**; general source-check limitations are in **Source-check boundaries**. Required caution, missing evidence and cutoff notices remain visible. A shared actual preparation notice and **View preparation** retain access to status and the existing Stop action across workflows.

The [dev36 workbench review](docs/workbench-usability-2026-11-11.md) contains the current design's screenshots, matched layout observations, interactive review and scoped regression evidence. The [dev37 recovery record](docs/captured-report-recovery-2026-11-11.md) adds retained failed-run captures/JSON, truthful source-task history and initial mode gating. Earlier captures are visibly distinguished during failed or pending checks; neither source location nor copy success is labelled a verified diagnosis, repair or delivered answer.

See [current status](docs/current-status.md) for the source/validation/delivery record and [the workbench guide](docs/visual-workbench.md) for active instructions. The records below describe earlier tested versions and their private historical artifacts. Their passed results do not close representative usability, formal accessibility, physical-device, independent security, private-source, model/host accuracy or whole-task-savings qualification. No new visual or runtime test is claimed by this documentation refresh.

## Historical dev5/dev6 QA: November 4–5, 2026

Scoped result for the states described below: passed.

The owner chose option 3 on November 4, 2026. The reference image is retained privately outside version control. The original main-view comparison covered `0.4.0.dev5` on the recovered application. The readiness increment below records `0.4.0.dev6`; neither uses the earlier bootstrap engine.

## Comparison and fixes

Desktop CSS viewport: 1487 × 1058, DPR 1. Reference pixels: 1487 × 1058; native capture: 1472 × 1047. The comparison contains both full artifacts, with near-identical aspect normalization/padding rather than material stretching. Completed evidence-only state, Local AI off, two real inert excerpts, details collapsed. Actual recovered demo/task/date/history replace the mock's invented startup source and activities.

Current files, all private/ignored: `.local/design/reconciled-desktop.png`, `reconciled-comparison.png`, focused `reconciled-composer.png` and `reconciled-evidence.png`, and `reconciled-phone.png`. Both the whole comparison and focused paired crops were inspected. Earlier bootstrap comparison files remain historical local design evidence only.

Initial P2 findings were undersized hierarchy, request text escaping the rail and excessive persistent status/details above source. Fixes increased readable text, constrained history, shortened noncritical notice duration and collapsed request/routing details. Reconciliation retained those fixes. The fresh phone check found a CSS precedence regression squeezing the mode summary into a narrow column; the final narrow-screen rule gives it a full row, then reload/screenshot confirmed the fix. Focus outlines remain visible for keyboard use.

## Required surfaces

- Typography: system serif wordmark/headings, sans-serif controls and readable monospace source. Hierarchy and essential labels remain legible. Generated-reference font/control metrics differ slightly (P3).
- Layout/spacing: dark project/history rail, wide composer, amber action, pinned result and paired source panels follow the selected structure. Phone has top navigation, two-column task choices and stacked evidence. Original-request and hash details intentionally add inspection space.
- Color/tokens: graphite, warm text, muted copy, amber selection and visible focus. Flat surfaces differ from the reference texture/elevation (P3).
- Assets: original bundled MIT Heroicons, with required license. Editable text wordmark; no raster content substitutes or stretched illustrations. Small icon differences remain (P3).
- Copy/content: real jobs, November 5 date and recovered synthetic source; exact bytes/hashes and separate unverified interpretations. No invented accuracy, hardware, progress or savings. Plain code has no decorative highlighting (P3).

## Interaction evidence

Actual Chrome checks on the reconciled application: prepare evidence-only/best-with-no-profile, installed inventory, explicit pinned candidate and acknowledgement, completed real local trial, visibly separate unverified note/questions, Local AI off, original request/job identity, copy, JSON download/readback and saved candidate after reload. The exported JSON matches the native task/source; the clipboard contains the original comparison. Off/candidate boundaries also have independent program checks.

Phone viewport 390 × 844: document client/scroll width both 375 (scrollbar included), with no horizontal document overflow. Native radio arrows select Troubleshoot; Tab moves from the group to the request. Phone Recent briefs/Workspace navigation works. Candidate identity/preferences survive reload; jobs/pause remain session-only. Final browser warning/error log is empty.

No actionable P0/P1/P2 visual issue remains in the tested states. Follow-up P3s are closer system-font/control metrics, optional syntax highlighting and icon/surface polish. Wider devices, formal assistive-technology review, complete workflow qualification and actual native hosts remain open. Program/browser checks are not model or security certification.

## Readiness follow-up: 0.4.0.dev6

The selected main view is retained. A nested disclosure in Model details adds two explicit checks and paired definition lists using the existing typography, graphite/amber tokens and controls. CPU/memory observations and Ollama-reported metadata have separate headings, units and observation times; unknown VRAM, measured fit and accuracy remain explicit.

Chrome verified real computer/model metadata and selection before the workspace interruption. Its expanded candidate view revealed a phone overflow: the saved 64-character digest escaped the paragraph (520-pixel scroll width versus 375-pixel client width). `overflow-wrap: anywhere` fixes that paragraph. Chrome was unavailable after restart; the final installed wheel was checked in the in-app browser. At CSS viewport 390 × 844, client and scroll widths both measure 375. The new facts stack, labels/values wrap and buttons remain reachable. The viewport override was reset afterward.

The final browser also verified that changing the selected model clears old metadata, Local AI off disables the model check, a computer check remains available, Tab from the disclosure reaches Check this computer, and evidence-only preparation still completes. The metadata check invokes no generation; real model screening is a separate recorded operation. Screenshots remain private: `.local/design/intelligence-desktop.png` (earlier Chrome), `intelligence-phone-final.png` and `intelligence-final.png` (final installed in-app view). The earlier pre-fix phone image is not evidence for the fixed layout.

No actionable P0/P1/P2 issue remains in these tested states. Formal accessibility, wider devices and the complete calibration dashboard remain open. Final browser error/warning output was empty.
