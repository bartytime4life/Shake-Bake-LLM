# Recovered planning record

## December 21, 2026 owner direction

The owner requested a usable, simple platform that uses local hardware and installed Ollama models to improve speed and reduce frontier-model tokens; microphone interaction; animated fire preserving the current phoenix artwork; and an easy-to-tune, test and report Lab. The subsequent request was to update documentation and wiki. The [product specification](../platform-vision.md) operationalizes that direction. The [delivery plan](../platform-roadmap.md) uses the staged sequence proposed in the conversation; its details are design choices, not completed implementation or measured benefit. The older recovered record below remains historical authority for its original scope.

The implementation brief is *Shake and Bake LLM Assistant — Local Work Engine and Cloud Escalation Plan* (private owner document), modified November 4, 2026 (America/Chicago), retrieved November 4, 2026.

The source describes a standalone Python application that prepares exact local evidence for Claude and ChatGPT. Its priorities are correctness, source coverage, explicit uncertainty, local execution for mechanical operations, and measured cloud assistance. Ollama is optional. No external business application is a required dependency.

The plan reported a separate `0.4.0.dev4` prototype with 121 program tests, a local GUI and shared coordinator. That archive has now been recovered and byte-verified at commit `67ee5c2`; see [the import record](../import/2026-11-05.md). Current `0.4.0.dev6` work builds on that application and carries separate [validation](../validation-0.4.0.dev6.md). The earlier bootstrap remains in Git history rather than supplying a competing runtime.

The full planning export is retained locally in `.local/recovered/` and excluded from Git. This repository contains only the implementation decisions needed to develop and review the software.

## Accepted direction

- Preserve the original request and exact source excerpts, line ranges and source hashes.
- Enforce explicit project roots and read-only, bounded collection in application code.
- Treat inspected source, logs and model output as untrusted data.
- Use deterministic software before adding a model call.
- Keep one coordinator responsible for jobs, evidence and cancellation.
- Return a compact handoff with gaps and retrieval handles; make no diagnosis or token-savings claim from collection alone.
- Keep cloud calls, model downloads, repository execution and writes outside the first local-core slice.

## Qualification still required

Actual Ollama/model performance, native host interoperability, the owner's hardware, Windows filesystem boundaries, independent security review, unseen correctness trials and whole-task savings require their own evidence. Program tests do not qualify these properties.

## Owner clarification, November 11, 2026

The original recovered record above remains intact. The owner clarified the primary product direction in this request:

> Make sure the entire structure and purpose of this project is to take the output from an ollama locally ran LLM and paste it into claude or ChatGPT reducing the costs of tokens for the paid subscriptions. The ollama model should think and act like a jr. developer and chatgpt/claude the main developer.

The accepted interpretation is local Ollama junior developer preparation → user reviews and copies a compact handoff → ChatGPT or Claude acts as the main developer. Evidence-only collection and error-source checks are supporting preparation paths. They must not imply a model ran. Cost reduction is the objective, subject to correctness and measured whole-task usage; subscription charges and quotas are separate unknowns. [Product purpose](../product-purpose.md) maps this direction to the implementation and acceptance criteria. This clarification does not authorize cloud calls, repository execution, automatic source transmission or model promotion.

## Owner clarification, December 21, 2026: teaching store and GibberLink

The owner added the following direction; the records above remain intact:

> we may need some sort of teaching SQL database that the local llm and the frontier models can test and contribute to the process for continued refinement, better code, better speed, better accuracy, and better visually.  Don't forget the main use of the microphone and its aspects are for GibberLink

Accepted interpretation: give the unified Lab a local SQL teaching and experiment
store, with versioned cases, runs, critiques and reviewable improvement proposals
from local and frontier models. This is retained evidence and feedback, not an
automatic weight-training or self-modification claim. Improvements must be measured
against pinned baselines, including failures and regressions.

GibberLink is the microphone's primary intended purpose. The existing dev40 English
transcription slice is an auxiliary input path and does not implement GibberLink.
The acoustic exchange needs its own encode/decode, explicit listening/playback,
review, cancellation and hardware/interoperability evidence. The initial topology
is awaiting owner clarification; packet exchange first is a proposed sequence.
The [Lab/store and acoustic design](../platform-teaching-and-gibberlink-design.md)
records boundaries and staged acceptance. No additional application, hosted
database, automatic model action or unattended microphone is implied.
