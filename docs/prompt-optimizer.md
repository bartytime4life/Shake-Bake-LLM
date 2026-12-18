# Shorter prompt preview

Enable **Preview a shorter prompt** under the source task. As you type, the
browser shows a likely goal based on the request and the selected task type.
Switching from Code to Documents changes the context of an ambiguous follow-up
like “Proceed logically.” The hint asks for a target instead of guessing from
other projects. This is a keyword heuristic. It does not read past conversations,
change task routing or insert its prediction into a brief.

The browser shortens familiar English openings, such as “Provide me with a
summary of” to “Summarize”. To supply reusable facts, put the task on the
first line and prefix each following fact with `Context: `. For example,

```text
Please provide a summary of the gate. Do not publish.
Context: Release remains on HOLD.
Context: Release remains on HOLD.
```

The preview reads

```text
Summarize the gate. Do not publish.
Context: Release remains on HOLD.
```

The rule keeps the first copy of each identical labeled line. It preserves
different values, capitalization and polarity. It avoids free-form multiline
text, common code delimiters and several cues about repetition and order.
These checks cannot recognize all logs, quoted text or implied constraints.
Check the preview carefully, especially when ordering, repetition or exact
answer formatting matters. The live counter measures characters.

Prepare as usual. Review the suggestion on the finished brief and choose
**Use this shorter opening in the text brief** to apply it to either layout.
Uncheck to undo. This affects the copy, text download and manual preview for
that job. Editing a new draft does not change an older job's request.
The full JSON-encoded request still governs. The source scan, Ollama input,
evidence and JSON download always use the original. Neither choice is stored.
Existing browser draft-saving preferences still apply. No microphone, model
call, network request or new storage is needed for a suggestion.

## Qwen3 comparison, December 18, 2026

Run the same optional benchmark environment described below with the
[4B](https://huggingface.co/Qwen/Qwen3-4B-GGUF) and
[8B](https://huggingface.co/Qwen/Qwen3-8B-GGUF) Q4_K_M files.

```sh
python benchmarks/optimizer_trial.py --qwen3 /path/to/Qwen3-4B-Q4_K_M.gguf
python benchmarks/optimizer_trial.py --qwen3 /path/to/Qwen3-8B-Q4_K_M.gguf
```

The 20 original tasks and eight additional cases include 19 edited prompts
and nine unchanged controls. The test requires exact target rewrites before
inference. Both models used six CPU threads and non-thinking ChatML with
an empty reasoning block. Each pair alternated its starting arm across cases.
One warm-up preceded each run. Times include tokenization and completion.
The workspace was shared with other checks, so treat latency as indicative.
Model file hashes match the upstream LFS records and are in each result file.

| Qwen3 | Input tokens | Total tokens | Exact answers | Median call |
| --- | ---: | ---: | ---: | ---: |
| [4B](../benchmarks/optimizer-qwen3-4b.jsonl) | 842 → 757 | 923 → 853 | 23 → 22 of 28 | 993 → 935 ms |
| [8B](../benchmarks/optimizer-qwen3-8b.jsonl) | 842 → 757 | 908 → 824 | 24 → 24 of 28 | 1,728 → 1,517 ms |

Input fell 10.1% on both models. Total tokens fell 7.6% and 9.3%.
On just the eight additional cases, input fell from 286 to 246 tokens.
The 4B answer for case 26 added a period to `7`, failing exact match.
The 8B answer for case 9 correctly identified job B after compression,
but case 11 changed from the correct `62` to `639`. Equal totals conceal
that regression. Keep manual approval, especially for exact answers and math.
Single runs do not establish a latency advantage. The first 8B baseline
call took 9.6 seconds even after warm-up.

Run `node benchmarks/intent_trial.cjs` to test the hint separately.
The initial heuristic matched 13/16 expected labels. After tuning on those
examples it matched 16/16. This is a regression check on exposed examples,
not an estimate of real-world intent accuracy. Combined intent and compression
took under 0.01 ms at p95 on these short inputs in Node 24, excluding rendering.

The synthetic Chromium export in the browser test retained the full request
and evidence. With the Qwen3 4B tokenizer it dropped from 951 to 938 tokens
for Starting points and 1,210 to 1,197 for Full evidence. Those are raw text
counts without a chat template. This fixture differs from the earlier trial.
The exact answer scores below and above measure standalone prompt behavior.
They do not measure the accuracy of the hint or downstream handoff answers.

## Earlier 0.5B development benchmark, December 18, 2026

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

**Actual text exports.** For the original synthetic task in the first Chromium optimizer test,
tokenizing the complete before/after strings with the same GGUF vocabulary
(no chat template or BOS) gave 920 → 913 tokens for Starting points and
1,179 → 1,172 for Full evidence. Generated job IDs can change absolute counts.
The seven-token difference includes the changed opening label. The browser
test checks every other byte of the text including the exact request. All 23
expected source anchors were present in a separate baseline scan of the ten
bundled task-lab cases. Retrieval runs before the optional export edit.

These are separate measurements. Neither tests receiving-host answers on
complete briefs, the owner's larger Ollama models, billing or follow-up cost.
