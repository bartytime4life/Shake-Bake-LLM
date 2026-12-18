# Shorter prompt preview

Enable **Preview a shorter prompt** under the source task. As you type, the
browser looks for a greeting or polite lead-in followed by a recognized task
verb. For example, “Hello, could you please Find the retry guard. Do not edit.”
becomes “Find the retry guard. Do not edit.” The count is characters removed,
not a token estimate. The rule skips multiline text, several code delimiters,
literal-wording requests, trailing questions and unfamiliar openings. It cannot
infer intent. Keep the original if tone, capability or exact phrasing matters.

Prepare as usual. Review the suggestion on the finished brief and choose
**Use this shorter opening in the text brief** to apply it to either layout.
Uncheck to undo. This affects the copy, text download and manual preview for
that job. Editing a new draft does not change an older job's request.
The full JSON-encoded request still governs. The source scan, Ollama input,
evidence and JSON download always use the original. Neither choice is stored.
Existing browser draft-saving preferences still apply. No microphone, model
call, network request or new storage is needed for a suggestion.

## Development benchmark, December 18, 2026

Run from the repository root with Node, Python 3.11+ and the optional
benchmark package llama-cpp-python 0.3.38. Supply a local copy of
[Qwen2.5 0.5B Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF).
The script does not download a model.

```sh
python benchmarks/optimizer_trial.py /path/to/qwen2.5-0.5b-instruct-q4_k_m.gguf
```

The [paired run](../benchmarks/optimizer-results.jsonl) used CPU inference,
three threads, a 512-token context, greedy decoding, a 16-token response cap,
one warm-up and alternating order. Each of 20 synthetic tasks ran once per
arm with a fresh context. Twelve had removable prefixes and eight were
unchanged controls. The script checks expected rewrites before inference.
It measures standalone chat messages including template overhead.

| Metric | Original | Suggested |
| --- | ---: | ---: |
| Input tokens | 896 | 851 |
| Input plus output tokens | 1,034 | 984 |
| Exact answers after trimming | 8/20 | 9/20 |
| Median model call | 393.5 ms | 390.3 ms |

Only the parity question changed from wrong to right. The tiny model missed
most strict answers. A single pass with short, exposed cases does not establish
a quality or speed improvement. The warmed Node rule alone took under 0.01 ms
at p95 across 10,000 calls, excluding browser rendering.

**Actual text exports.** For the synthetic task in the Chromium optimizer test,
tokenizing the complete before/after strings with the same GGUF vocabulary
(no chat template or BOS) gave 920 → 913 tokens for Starting points and
1,179 → 1,172 for Full evidence. Generated job IDs can change absolute counts.
The seven-token difference includes the changed opening label. The browser
test checks every other byte of the text including the exact request. All 23
expected source anchors were present in a separate baseline scan of the ten
bundled task-lab cases. Retrieval runs before the optional export edit.

These are separate measurements. Neither tests receiving-host answers on
complete briefs, the owner's larger Ollama models, billing or follow-up cost.
