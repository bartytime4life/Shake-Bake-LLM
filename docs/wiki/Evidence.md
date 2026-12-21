[Shake & Bake](../../README.md)　 /　[Engineering manual](Home.md)　 /　Workbench

# 03 · Evidence selection

**Question** · If a relevant line is only 20 bytes long, can a large neighbor make it disappear?

## From a question to an excerpt

The request is preserved while a separate representation supplies lexical terms. The walk considers paths and source matches within explicit limits. Per-file selection anchors the strongest matching line before seeking further coverage. A line index can identify an omitted location without supplying the missing source.

| Default | Bound | Interpretation |
| --- | ---: | --- |
| Files / directory entries | 1,000 / 20,000 | Separate counters for files and traversal work |
| Depth | 8 | A deeper subtree can be absent |
| Walk time | 5 s | Later scoring and optional reranking have separate bounds |
| Excerpts | 16,384 bytes | UTF-8 bytes including retained line endings |
| Context | 2,048 bytes | Separate allowance for controlling context |

Inspect [search.py · 39–78](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/search.py#L39-L78), [search.py · 144–225](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/search.py#L144-L225) and [search.py · 265–318](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/search.py#L265-L318). Check the recorded limits before applying these defaults to a specific capture.

## Worked example · fit around the anchor

Assume these illustrative values for one candidate with 36 bytes left. Weights represent relative matching strength after scoring.

| Line | Bytes | Weight | Content role |
| --- | ---: | ---: | --- |
| 40 | 100 | 0 | Long comment |
| 41 | 12 | 2 | Caller context |
| 42 | 20 | 8 | Strongest lookup |
| 43 | 16 | 1 | Return context |

![Three spans compete for 36 bytes. Lines 41 and 42 win with a score of 10.](../visuals/fit.svg)

The full window takes 148 bytes. Feasible contiguous spans containing line 42 are **42 alone** (20 bytes, weight 8), **41–42** (32, weight 10) and **42–43** (36, weight 9). The winner is **41–42**. Filling every byte would have lowered relevance.

For a window of at most seven lines, prefix sums give each interval’s byte cost. Enumerate intervals containing the mandatory anchor. Prefer larger total match weight, then more lines, better balance around the anchor, then earlier start. If only 19 bytes remain, even line 42 cannot fit. Report the gap. Never splice the neighbors or cut the line.

## Prove what was captured

- Compare `original_request` before and after preparation. Preview shortening affects a separate representation.
- Check `path` and the inclusive `start_line` and `end_line` against the intended file.
- Compute the SHA-256 of the UTF-8 excerpt without normalizing line endings. Compare it to `excerpt_sha256`. The distinct `file_sha256` identifies the complete file read.
- Treat `snapshot_id` together with `snapshot_scope` and `limitations`. Re-reading a changed file produces a new observation. Preserve the earlier one for comparison.

See [contracts.py · 22–45](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/contracts.py#L22-L45) and [collector.py · 91–150](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/collector.py#L91-L150). Hash agreement establishes byte identity for the compared data. It cannot prove relevance or completeness.

<details>
<summary>Regression study · why keep an anchor?</summary>

A pair-first scoring experiment favored two dense comment clusters. When other files occupied the remaining primary slots, an earlier cancellation guard disappeared from the selected source. A passing per-file optimization test had missed the cross-file failure. Test the final global packet as well as each file’s ranking.

[Anchored selection experiment](../algorithm-upgrades-2026-11-11.md) · [Whole-line fitting](../excerpt-budget-fitting-2026-11-11.md)

</details>

---

← [02 · System architecture](Architecture.md)　 ·　[Contents](Home.md)　 ·　[04 · Ollama routing](Model-Routing.md) →
