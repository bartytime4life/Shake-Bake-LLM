# Prepare and review a text request

Stage 1 development preview, `0.4.0.dev39`, Linux and Python 3.11+. This is the
first implementation of the [Platform roadmap](platform-roadmap.md), with its
own [design](platform-text-design.md) and
[validation limits](platform-text-validation-2026-12-21.md).

Dev42 [handoff integrity](platform-handoff-integrity-design.md) changes the outgoing
default: it includes the exact original request/files as lossless JSON strings
and labels local advice as an unverified suggestion. Escaped line endings preserve
CRLF, BOM and whitespace after decoding, including through browser copy. Inspect
the raw suggestion separately. Editing the outgoing text may remove context;
review v3 exports record that edited state as unverified. Original-only review
uses the same exact-context format without model advice. No token-saving or
model-qualification claim follows from this correction.

## Start

```sh
./scripts/run-workbench --platform
```

The existing loopback service opens `/platform` on port 8421. The installed
equivalent is `shake-bake-ui --platform`. Add `--port 8422` to use a different
local port. Leave the terminal running; Ctrl+C stops it. The **Source & evidence**
link returns to the original workbench in the same service. Both views share the
Local AI setting and one-active-preparation limit.

Type or paste a request. **Text files (optional)** selects up to eight plain
UTF-8 files, replacing the previous selection only after all the new files pass
the input checks. Invalid UTF-8, binary NULs and oversize input are refused. No
file is silently clipped. The 6,000-byte input ceiling includes names and JSON
framing; the conservative model-context check can refuse smaller inputs too.
File text retains its BOM, line endings and whitespace in the captured record.
This is text selection, not PDF/Office extraction or repository access.

## Review without a model

Select **Review original**. The outgoing editor contains your request and clearly
labelled file text, with the exact original beside it. This path says **Original
only** and uses no Ollama draft. Edit the outgoing text without changing its
captured original. **Use exact original and files** restores the original-only
review.

Input and drafts remain in the open tab; they are not saved to browser history.
Reloading or closing the tab discards them. Save needed text/JSON first. Service
jobs last for at most eight retained source/text handles and approximately five
minutes; they are not durable storage. An exported JSON record contains private
originals, attachment contents, edits and any local model receipt.

## Deliberately try local preparation

No model is currently qualified for the new versioned text pipeline. To run an
explicit development trial:

```sh
./scripts/run-workbench --platform --allow-candidate-trials
```

1. Open **Local draft settings** and enable **Local AI for this service**. This
   shares the existing service preference and does not start or reconfigure Ollama.
2. Use a trusted local Ollama daemon with cloud features disabled. Select
   **Refresh models**, choose an installed candidate and accept the unqualified
   trial. Refreshing reads metadata; it does not download or run a model.
3. Select **Prepare locally**. Compatibility, local metadata, digest and runtime
   checks precede text submission. The client uses fixed loopback transport,
   schema-constrained output, requested thinking off, a 60-second shared deadline (75-second child limit),
   up to 8,192 requested context tokens and 1,024 requested output tokens. Smaller
   reported context limits are respected. These are bounds and reported identities,
   not measured hardware fit, attested runtime execution or model accuracy.
4. Compare the **Unverified draft** and uncertainties against your original.
   Correct invented details, omitted requirements and misleading paraphrases.
   Invalid, incomplete, tool-bearing or identity-changed output produces no draft.
   Your original remains available. Nothing promotes a model or changes a preset.

The protocol uses the official [Ollama chat endpoint](https://docs.ollama.com/api/chat)
and [installed-model inventory](https://docs.ollama.com/api/tags), checked December
21, 2026. The app does not contact those documentation sites during operation.
The daemon is a trusted component; local metadata cannot attest its network policy.

## Cancel and recover

**Cancel preparation** terminates and reaps this app's bounded Linux runner. It
does not prove the daemon stopped GPU work. Pausing Local AI in either view also
cancels active source/text preparations. Source checks and text preparation
cannot run concurrently through this coordinator.

Changed input invalidates its earlier review. A late reply cannot replace newer
words. If the start acknowledgement is lost, **Check local task** reconciles its
request ID without repeating the preparation. If no retained acknowledgement is
found, **Retry same task** is an explicit retry with that same ID; retained work
is deduplicated and conflicting inputs are refused. Deduplication ends when a
handle expires or the service restarts. Nothing retries a generation automatically.

**Retry connection** renews a same-address session without reloading the tab or
replaying inputs/settings. Your current text stays in place. A known refusal
allows a fresh attempt; an uncertain response keeps new preparation blocked until
you check or explicitly retry that request. Old results remain unverified even
when a retry succeeds.

## Handoff and accounting

**Copy reviewed request** copies exactly the outgoing editor. If automatic copy
fails, **Select for manual copy** provides keyboard copying. Choose a destination
and open its fixed chat link separately, then paste and send it yourself. No text
is included in the destination URL. Clipboard success does not establish delivery.

**Save reviewed text** exports that editor. **Save original & review as JSON**
also preserves the exact captured input, model receipt, edited flag and unknown
provider usage. In dev40 its `platform_review_v2` schema additionally preserves
raw/corrected voice entries explicitly added to the request. Review exports
before sharing. [Voice retention and discard](platform-voice.md) are separate
from the typed-text path.

Preparation details distinguish elapsed local time and daemon-reported local
token counts. Missing counts stay unknown. No provider call is made, so there is
no provider usage receipt or evidence of total-conversation savings. The
[voice development preview](platform-voice.md) extends this path in dev40. Original
phoenix effects, hardware-aware suggestions, integrated Lab, cross-tab coordination,
durable recovery and direct API delivery remain outside this slice.
