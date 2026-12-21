[Shake & Bake](../../README.md)　 /　[Engineering manual](Home.md)　 /　Design studio

# 09 · Platform and Lab

> **Design target**  
> The sequence below describes the proposed Platform. The pinned source delivers a text workbench with manual handoff. The documentation artwork is a visual reference.

```mermaid
flowchart TD
  A["Microphone"] --> B["On-device transcription"]
  B --> C["Original input"]
  D["Text or chosen files"] --> C
  C --> E["Local preparation"]
  E --> F["Editable draft"]
  C --> F
  F --> G{"User decision"}
  G -->|Revise| F
  G -->|Manual| H["Copy and open chat"]
  G -->|Opt in| I["Review exact API payload"]
  I -->|Confirm| J["Send selected content"]
```

## One pipeline, two views

**Platform** should expose one mic, typing, explicit attachments, destination and a review step. Keep the untouched request one action away. If local transcription fails, return control with a typing option. Do not route audio to a remote service. An incomplete preparation must leave the original available.

**Lab** should execute the same preparation function with a versioned configuration. Persist a case only after explaining the contents. Bind the run to model identity, destination, speech backend, template revision, context limit and compression setting. Preserve actual stage timings, errors and human review. Reopen a reviewed draft without silently generating a replacement. Apply the [paired protocol](Measurement-and-Privacy.md) before recommending a preset.

## Proposed Roundtable experiment

Start with two installed local models. Compare one solo rewrite against sequential discussion and independent first turns. Keep the same lead, task, synthesis prompt and stopping rule across comparable arms. Count each context replay and synthesis call. Label configurations that share underlying weights. Measure loading separately when memory forces eviction.

- **Sequential** gives the next speaker earlier replies and can reinforce the first mistake.
- **Independent opening** withholds peer replies for the first turn. Preserve each initial output for review.
- **Synthesis** keeps user words separate from suggestions. Provide literal excerpts and a way to reject the rewrite. Pause at a turn boundary and avoid background continuation.

This is local text exchange. No special listening mode is assumed in either chat site.

## Phoenix rendering contract

| State | Visual response | Source of truth |
| --- | --- | --- |
| Idle | Slow glow and sparse embers | No active work |
| Listening | Crown flicker follows local amplitude | Capture has actually started |
| Thinking | Feather highlights sweep outward | A local stage is running |
| Sent | One short flare | Confirmed delivery only. Copy remains a separate event. |

Keep the original bitmap immutable. Composite a bounded transparent layer, stop scheduling frames when hidden, and honor reduced motion. Compare still and animated runs with identical model, context and warm-up. Record frame intervals, GPU memory, time to first token and generation throughput. A visually smooth frame cannot establish low inference overhead.

[Platform specification](../platform-vision.md) · [Acceptance order](Roadmap.md)

---

← [08 · Verification and release](Verification.md)　 ·　[Contents](Home.md)　 ·　[10 · Roadmap](Roadmap.md) →
