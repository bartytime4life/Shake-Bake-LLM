# Teaching contribution development walkthrough

[Plan](plan.json), [pre-output local format amendment](local-format-amendment.json),
[actual responses and first SQL reopen](results.json), and
[separate observation persistence check](observations-followup.json).

One exposed synthetic case went to two pinned local Qwen models and the requested
GPT fallback. All three responses were retained as attempts. Qwen 1.7B omitted
the required rationale and its import was refused; Qwen 4B and GPT proposals were
accepted as pending data. Neither was approved or applied. Six later observations
recorded native stage wall time and schema-validation status. Those are not
whole-task timings or quality scores. The database itself stays private and
excluded from Git; only reviewed synthetic receipts are included here.

This verifies typed contribution and SQL persistence mechanics, not self-training,
accuracy improvement, code execution, model qualification, visual improvement or
savings. Qwen 4B's proposed criterion is largely redundant and its rationale
overgeneralizes nonpositive slicing behavior. GPT suggests the oversized-count
boundary; this is a provisional AI reading, not independent human approval.
See [scope, checks and artifact identities](../../docs/teaching-store-validation-2026-12-21.md).
