[Shake & Bake](../../README.md)　 /　[Engineering manual](Home.md)　 /　Workbench

# 04 · Ollama routing

**Diagnostic rule** · Seeing a model in the installed list answers a discovery question. Selecting it automatically requires a separate quality record.

```mermaid
flowchart TD
  A["Prepare source"] --> B{"Local AI enabled?"}
  B -->|No| E["Evidence only"]
  B -->|Yes| C{"Reviewed profile eligible?"}
  C -->|No| E
  C -->|Yes| D{"Installed digest matches?"}
  D -->|No| E
  D -->|Yes| F["Rank by accuracy, latency, ID"]
  F --> G["Check worker result"]
  G -->|Usable| H["Evidence plus unverified notes"]
  G -->|Worker unavailable| E
```

This diagram covers normal policy selection with usable source. Explicit candidate trials are separate. A collection refusal or empty search must remain visible.

## Read the decision in order

| Reason | Meaning | Engineering action |
| --- | --- | --- |
| `local_ai_disabled` | Owner paused local inference | Continue with evidence or explicitly enable Local AI |
| `not_qualified` | Missing qualified status, baseline or evaluation | Obtain a reviewed record for this task kind |
| `stale_identity` | Pipeline changed or digest missing | Re-establish identity before evaluation |
| `unreviewed_or_development_only` | Screening cannot qualify the candidate | Reserve separate held-out cases |
| `incomparable_trial` | Dataset, host baseline or case count differs | Repeat with a matched baseline |
| `critical_accuracy_failure` | Critical miss or unsupported critical claim | Inspect the failed case even if averages improved |
| `unavailable_or_digest_changed` | Named installation no longer matches | Refresh inventory and check the actual model |

The outer decision may report `no_qualified_profile` or `qualified_model_unavailable`. Inspect the individual rejections before changing settings. Rejection below native baseline also takes precedence over latency. Profiles that survive sort by descending accuracy, ascending median latency and finally ID. Inspect [routing.py · 117–169](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/routing.py#L117-L169).

## Model input and output

The worker tries a complete serialized copy first. At the **6,000-byte** source-message limit it can restrict each excerpt to **12 lines**, then omit trailing records until the copy fits. The worker view records shown, cut and omitted identifiers. Failure to fit even one shortened excerpt alongside the unchanged request raises `worker_context_budget`. The original packet remains the reference. Compare [worker.py · 331–363](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/worker.py#L331-L363) with [collector limits](Evidence.md).

The default request asks for temperature 0, context 8,192, output limit 1,024, no streaming and thinking disabled. These are requested parameters. The daemon’s actual memory allocation and runtime behavior require separate observation. Check [worker.py · 85–97](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/worker.py#L85-L97) and [worker.py · 275–321](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/worker.py#L275-L321).

## Run a deliberate candidate trial

1. Use a trusted local Ollama daemon with cloud features disabled. Launch `./scripts/run-workbench --allow-candidate-trials` on synthetic source.
2. Enable Local AI, refresh installed models, choose **Try a candidate — unqualified** and acknowledge that choice.
3. Record model name, reported digest, task kind, policy decision, elapsed time, evidence restrictions and any worker error. Compare against the evidence-only capture.
4. Inspect references in the notes. A real line number can still support an incorrect inference. Return Local AI to its prior state.

[Routing policy](../routing-implementation.md) · [Trial procedure](../pc-readiness-and-trials.md) · [Evaluation](Measurement-and-Privacy.md)

---

← [03 · Evidence selection](Evidence.md)　 ·　[Contents](Home.md)　 ·　[05 · Session protocol](Session-Protocol.md) →
