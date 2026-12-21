[Shake & Bake](../../README.md)　 /　[Engineering manual](Home.md)　 /　Workbench

# 06 · Failure analysis

**Start with the location.** A traceback identifies an observation. A fix requires the surrounding contract, the actual caller and a reproduction.

![Separate synthetic example at line 42. A location match still leaves the origin of the item open.](../visuals/trace.svg)

## Repeatable stale-source drill

Use the [three-line fixture](Getting-Started.md). Its lookup is **line 2**. The illustration uses a different file layout.

1. Capture the original report. Verify both frames, the exact input, the displayed excerpt and its file hash. Save the report locally if needed.
2. In the disposable fixture only, change line 2 in your editor to `    return item["unit_price"] * qty`. Leave the original error pasted in the workbench.
3. Explicitly check again. The reported path and line number still exist. The old displayed statement no longer agrees with the source. Verify the changed line and the new hash. Do not infer which version ran.
4. Enter a nonexistent relative working folder and recheck. Expect a refusal. If a previous report remains visible, verify that exporting it preserves its earlier input. Edited controls do not rewrite captured history.
5. Restore the fixture and working folder before a new comparison. A successful fresh check does not retroactively validate the earlier run.

## Format determines the strength of evidence

| Input | Strongest supported observation | Still open |
| --- | --- | --- |
| Python traceback | Frame location and displayed statement comparison | Runtime values and expected behavior |
| pytest | Per-failure association and available statement comparison | Omitted or condensed context |
| Node.js V8 | Readable project frame and reported column | Transpilation and source-map correspondence |
| TypeScript | Diagnostic file, line and column | Whether that build used this checkout |

## Failure boundaries

The Linux supervisor limits error text to **64 KiB** and command and working-directory fields to **4 KiB each**, measured in UTF-8 bytes. The report can retain up to 20 inner frames, 10 windows and 16 KiB of excerpts. Record cutoffs before drawing conclusions. The command is metadata. The locator never runs it or calls a model.

Relative paths start at the supplied working folder or approved root. An inaccessible path is a gap. Never guess a similarly named file elsewhere. Inspect [failure_service.py · 17–49](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/failure_service.py#L17-L49), [troubleshoot.py · 163–228](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/troubleshoot.py#L163-L228) and [troubleshoot.py · 311–352](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/troubleshoot.py#L311-L352).

**Review question** · Should a missing price be rejected, supplied upstream or assigned a default? The stack alone cannot decide. Ask the receiving developer for the schema and a failing test before proposing a behavior change.

[Supported formats](../failed-run-workflow.md) · [Captured report recovery](../captured-report-recovery-2026-11-11.md)

---

← [05 · Session protocol](Session-Protocol.md)　 ·　[Contents](Home.md)　 ·　[07 · Measurement and privacy](Measurement-and-Privacy.md) →
