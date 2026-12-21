![Shake & Bake phoenix](../visuals/phoenix.svg)

# Engineering manual

An engineer should be able to explain **why this line was selected, what the local model saw, and who chose to share it**. Follow one small Python failure from disk to a reviewed handoff.

**Source edition** · [0.4.0.dev38 at 336cfa4](https://github.com/bartytime4life/Shake-Bake-LLM/tree/336cfa4002344cca03f475a89a60758d4f8f8e3a) · Linux · Python 3.11+

[Run the 3-line example](Getting-Started.md)　/　[Trace a job](Session-Protocol.md)　/　[Check a release](Verification.md)

![The owner chooses the source. Preparation runs locally. Sharing requires review.](../visuals/handoff.svg)

## Inside the workbench

| Chapter | Engineering question |
| --- | --- |
| [01 · First run](Getting-Started.md) | Can I reproduce a real source match without executing the project? |
| [02 · System architecture](Architecture.md) | What crosses each process boundary? |
| [03 · Evidence selection](Evidence.md) | Which lines survive the byte limit, and why? |
| [04 · Ollama routing](Model-Routing.md) | Why did an installed model get skipped? |
| [05 · Session protocol](Session-Protocol.md) | How do I recover from an uncertain start or cancellation? |
| [06 · Failure analysis](Failure-Analysis.md) | When does a traceback refer to outdated source? |
| [07 · Measurement and privacy](Measurement-and-Privacy.md) | Did a shorter message make the complete task cheaper? |
| [08 · Verification and release](Verification.md) | What does each test establish? |

## Design studio

[09 · Platform and Lab](Platform-and-Lab.md) covers the proposed voice pipeline, multi-model discussion and rendering budget. [10 · Roadmap](Roadmap.md) defines the evidence needed for acceptance. **These chapters describe design targets.** The animated masthead is documentation artwork. Start with the text workbench for the behavior in this source edition.

[Current status](../current-status.md) · [Technical catalog](../catalog.md) · [Known issues](../../KNOWN_ISSUES.md) · [All documentation](../README.md)

---

[Repository](../../README.md)　 ·　[01 · First run](Getting-Started.md) →
