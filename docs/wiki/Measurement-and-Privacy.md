[Shake & Bake](../../README.md)　 /　[Engineering manual](Home.md)　 /　Workbench

# 07 · Measurement and privacy

**Measure the completed task.** A compact opening can increase total usage when it leaves out a constraint or prompts another tool pass.

## Worked counterexample

These numbers are invented for arithmetic practice. They are not benchmark results.

| Arm and turn | Provider input | Provider output | Turn total |
| --- | ---: | ---: | ---: |
| Original · 1 | 1,200 | 300 | 1,500 |
| Prepared · 1 | 500 | 250 | 750 |
| Prepared · correction | 850 | 150 | 1,000 |

The opening uses 700 fewer input tokens. The prepared conversation consumes **1,750** tokens against **1,500**, an increase of **250**. Count the input the provider reports each turn, including repeated history. Do not add historical tokens again. Compare prices separately when cached, uncached, reasoning or tool usage is billed differently.

## Paired evaluation protocol

1. Freeze case ID, input bytes, expected constraints, critical errors and scoring rubric before either answer. Reserve unexposed cases for qualification.
2. Hold provider model, tool access, project revision, stopping rule and answer requirements constant. Use fresh conversations and alternate arm order.
3. Record local preparation time, model identity, calls and local tokens separately. Retain retries, failed calls, corrections, tool use and time to acceptable completion for both arms.
4. Blind the reviewer to arm labels. Check correctness, unsupported claims, missing requirements and usefulness. A serious regression blocks adoption even when usage falls.
5. Sum provider-reported input and output across completed and billable failed turns. Missing receipts make the affected total **unknown**. A clipboard action provides no usage receipt.
6. Publish paired differences, coverage, failure counts and review disagreements. Show the number excluded and why. Compare median paired latency differences and individual outliers. Keep subscription savings unknown without billing evidence.

## Data lifetime

| Data | Lifetime and action |
| --- | --- |
| Source question | Browser draft saving defaults on. Disable or clear it under Options → Task draft. |
| Approved folders and jobs | Service session only. Reconnect after restart. |
| Pasted errors and reports | Open tab. Save a private export before closing if needed. |
| Local AI switch | Persists in private service settings. Confirm actual state after restart. |
| Copied brief or export | Can outlive the app. Review names, paths, exact excerpts and clipboard sync before sharing. |

**Release review** · Keep private captures, model stores, tokens and configuration out of Git. A filename filter cannot discover every secret. Use synthetic fixtures for committed demonstrations.

[Evaluation status](../evaluation-status.md) · [Held-out methodology](../held-out-evaluation.md) · [Security policy](../../SECURITY.md)

---

← [06 · Failure analysis](Failure-Analysis.md)　 ·　[Contents](Home.md)　 ·　[08 · Verification and release](Verification.md) →
