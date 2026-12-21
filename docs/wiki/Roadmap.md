[Shake & Bake](../../README.md)　 /　[Engineering manual](Home.md)　 /　Design studio

# 10 · Roadmap

**Design and acceptance gates** · Preserve source integrity, recovery and owner control across every stage. A check in a prototype remains scoped to that artifact.

| Stage | Demonstration | Stop condition |
| --- | --- | --- |
| 01 · Text | Real installed model, editable draft, exact original and manual paste | Silent clipping, remote fallback or lost input |
| 02 · Voice | Physical mic, local transcript, correction, stop and cancellation | Unexplained audio retention or network transcription |
| 03 · Phoenix | Original art comparison, state transitions, hidden window and low-motion checks | Unbounded rendering or unmeasured inference contention |
| 04 · Lab | Repeatable paired trials, human review, usage and readable exports | Missing failures or incomparable arms presented as savings |
| Later · API | Explicit provider opt-in, payload review, key handling and receipt reconciliation | Hidden sharing or automatic retry after an uncertain outcome |

## From development to release

**First** reproduce the smallest failing synthetic case. Preserve the expected outcome before adjusting behavior. Tie each proposed change to a module, its input contract and the exact failure it should resolve.

**Then** run the [verification matrix](Verification.md). Capture the tested head and artifact identity. Compare failure paths as carefully as successful output. Record observed limits instead of extending a conclusion from one PC to every model.

**Finally** review three separate decisions. Does this implementation preserve evidence? Is the installed build usable on the intended machine? Has a specific model profile earned selection on held-out tasks? A yes to one does not answer the others.

## Keeping this manual current

When behavior changes, update the relevant operating page and its source links together. Preserve dated research. Change the edition on [Home](Home.md) only after checking the implementation, the test commands and the rendered navigation. Keep unaccepted work in [Platform and Lab](Platform-and-Lab.md).

[Canonical acceptance plan](../platform-roadmap.md) · [Engineering backlog](../../TODO.md) · [Documentation catalog](../catalog.md)

---

← [09 · Platform and Lab](Platform-and-Lab.md)　 ·　[Contents](Home.md)
