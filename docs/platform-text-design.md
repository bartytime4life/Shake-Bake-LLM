# Platform stage 1: local text preparation

December 21, 2026. Implementation design for the first stage of the
[owner roadmap](platform-roadmap.md), based on main `caeb57c`. This defines the
development slice; passing synthetic checks does not accept the product release.

## Problem and outcome

A person with an installed Ollama model should be able to prepare a request
without choosing a source repository or understanding evidence-collection
settings. They must retain their words, check an editable draft, and deliberately
copy it to their existing Claude or ChatGPT conversation. The receiving assistant
still makes the decisions. Shorter text alone establishes no savings.

## Screens and flow

1. **Write:** one request, explicitly selected UTF-8 text attachments, destination
   and an optional installed local model. Input stays in the open tab. A visible
   link opens the existing source/evidence workbench.
2. **Prepare:** explicit candidate-trial consent and the owner's existing launch
   flag are required. Show progress and Cancel. Model availability, digest,
   runtime and compatibility are checked by application code. An unavailable or
   refused model leaves the original available; no alternative model is run.
3. **Review:** an editable outgoing request and its exact original remain
   available together. Show model participation, unverified uncertainties,
   requested settings, local reported usage and elapsed preparation time.
   Changing input invalidates the draft. A late result cannot replace newer work.
4. **Handoff:** Copy, selectable manual copy, and text/JSON download operate on
   the displayed review. Opening a fixed chat site is a separate user action.
   Clipboard success does not establish sending. Original-only handoffs are
   explicitly labelled as having used no local model.

```mermaid
flowchart LR
    I[Typed request and selected text] --> R[Exact original in open tab]
    R -->|Explicit unqualified trial| C[Existing coordinator]
    C --> W[Bounded preparation child]
    W --> O[Fixed loopback Ollama adapter]
    O --> D[Unverified editable draft]
    R --> V[Review]
    D --> V
    V -->|User copies| H[Existing Claude or ChatGPT chat]
```

## Architecture decision

Reuse the Python loopback server, cookie/Origin/CSRF checks, single job owner,
supervised Linux child, fixed local transport and response validation. Add a
versioned text-preparation contract rather than fabricating repository evidence
for plain text. Source and text jobs share the same one-active-job limit and
Local AI pause/cancel semantics. The optional MCP adapter keeps its existing
five-tool contract and approved source scope.

The first implementation is available at `/platform` and through an explicit
launcher option. The existing default workbench and source workflows remain
available while the new flow awaits acceptance. Both are served by the same
process; a second server or cloud database is unnecessary.

Treat text, attachments and model output as untrusted data. Preserve original
strings exactly, bind results to their input and pinned model, reject malformed,
truncated, tool-bearing or identity-changed responses, and never execute them.
Use conservative input/context bounds and refuse oversize text instead of
clipping. No private content, browser history or runtime settings enters a build.

## Scope and acceptance

| Priority | Requirement | Acceptance evidence |
| --- | --- | --- |
| P0 | Text, attachments, exact original and editable review | Synthetic server/browser checks including Unicode, whitespace, invalid UTF-8 and oversize refusal |
| P0 | Explicit local trial, no qualification bypass | Default-off and owner-flag/consent checks; metadata-only inventory; pinned identities before/after generation |
| P0 | Bounded work, cancel, retry and shared pause | Real supervised child with a simulated loopback model; late-result and lost-response checks |
| P0 | Deliberate handoff and recovery | Exact copy/manual-copy/export; original survives refusal, disconnect and cancellation |
| P0 | Existing work continues | Full core suite and existing browser checks; isolated installed wheel |
| P1 | Everyday-use acceptance | Real local-model and human keyboard/narrow-screen walkthrough, separately recorded |
| Later | Voice, original phoenix effects, integrated Lab, provider APIs | Their own roadmap designs and acceptance; not part of this text slice |

Use synthetic fixtures for committed tests. No cloud service, API key, model
download, microphone capture or browser persistence is needed by stage 1. The
larger uncommitted Phoenix prototype in the owner's original checkout is reference
material; this slice does not import its provider routes, recordings, generated
assets or unrelated work.

## Measurements and open gates

Report original/draft UTF-8 sizes as text length, local daemon counts as local
usage, and elapsed preparation as preparation time. Missing usage stays unknown.
The promotion target remains paired final-task quality with no additional
critical misses, at least 50% median total cloud-token reduction, and no increase
in median completion time; none is a result of this implementation.

Real model quality, hardware fit, daemon isolation, original-art permission,
microphone behavior, independent security review and whole-task benefit stay
open. No new external integration or dependency is justified by the tagged tools
alone. Engineering can validate this slice offline; owner/model acceptance and
any eventual distribution are separate decisions.
