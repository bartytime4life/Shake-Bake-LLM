# Engine Lab

## Design

Open Engine Lab from the source or platform header. The experiment is independent of draft preparation. A dedicated page uses the existing loopback session, origin, CSRF and asset controls. Only the packaged synthetic suite can reach fixed local engines. No selected folder, speech, clipboard, teaching case or model response enters history. Explicit discovery lists local models. Each click runs a single engine so a large model can be unloaded between runs. Compare paired cards and export tab-local receipts before leaving. No change to routing, model approval or training.

## RTX 5080 decision

[Upstream v0.10.1](https://github.com/Betelgeuse-AI/Betelgeuse/blob/2e978aafe3319ac1bcd1f229f055f7f6fd884932/tools/server/glimmer/glimmer.cu#L207) rejects everything except SM86 with at least 11,600 MiB free. NVIDIA lists the RTX 5080 at SM120. The specialized path also requires a separate pinned BasinKV checkout. Keep it disabled. A generic CUDA build is a separate experiment. No assumption of accelerated Glimmer, DFlash or million-token support.

## Linux workstation check

Use Python 3.11+ and a trusted local checkout of the pinned upstream revision. Keep source, build output, temporary files and receipts on your chosen data volume. The probe installs nothing. Running the optional build executes upstream CMake and the resulting binary. Use a fresh output path. Run offline with all build dependencies staged.

```bash
python3 scripts/check-5080.py
# Optional, from Shake & Bake with these two paths set to local directories
python3 scripts/check-5080.py --build "$BETELGEUSE_SOURCE" "$NEW_BUILD_DIR"
```

The first command checks GPU identity, compute capability, CMake and compiler target support. The second checks the source commit, configures generic CUDA for SM120, builds bel-server, runs its version command and checks the CUDA library with cuobjdump. Exit code 1 means incomplete or failed. Keep the JSON stdout and build stderr separate. A build pass does not certify inference. Verify the selected GPU and actual offloaded layers in server logs and observe GPU memory during generation.

## Run and compare

1. Start a trusted local engine. Use a local GGUF known to work with the generic server. For example, with GGUF pointing to an existing model, run
   `"$NEW_BUILD_DIR/bin/bel-server" -m "$GGUF" -a local-test -ngl 99 -c 4096 --parallel 1 --host 127.0.0.1 --port 18080`.
   Keep cloud features off for Ollama and use installed local weights only. Ollama defaults to 127.0.0.1 port 11434. Use the workbench's --ollama-port for another local port.
2. Run `./scripts/run-workbench --engine-lab` and enable Local AI under workbench settings. Open Engine Lab. This explicit opt-in is independent of candidate qualification and only permits fixed synthetic prompts. Avoid concurrent workbench inference.
3. Find models, select an entry and run 12 trials. Leave the tab open. Stop the first server or unload its weights before switching to the second if GPU memory is limited. Disabling Local AI stops the next trial. An in-flight request may take up to 90 seconds.
4. Export JSON before leaving. Only the most recent run remains in server memory until shutdown. Earlier results are tab-local unless explicitly saved. Receipts include model name, Ollama discovery digest when available, elapsed milliseconds and token counts. The SHA-256 covers sorted compact Python JSON excluding the hash field. It identifies the record and does not attest to the model binary. Treat exports as local information.
5. For a speed comparison, match weights, tokenizer, template, context and reasoning settings externally. Record both server versions and model checksums separately. Review first-pass loading effects, incomplete responses and accuracy before comparing latency. These short tasks cannot establish long-context accuracy or sustained generation speed.

## Verification scope

On the CPU workspace, 70 tests across engine_evidence, engine_lab, gui, worker and routing passed. HTTP checks against two loopback test doubles completed all 24 synthetic responses. JavaScript syntax checked. The workstation probe stopped at missing nvidia-smi. CUDA compilation, live GPU inference, real model quality, full repository CI and rendered UI acceptance remain open. Check the engine page at 390 and 1280 pixels, keyboard navigation, discovery failures and exported JSON before release. As with other GUI edits the existing pipeline fingerprint changes. Review affected qualifications separately.

## Design extension · December 22

Keep hardware observations optional and separate from scoring. A fixed Linux sampler observes host RAM and NVIDIA GPU 0 during inference. Draw traces under each engine and include measurements in the receipt. The server holds one run until the next start. An explicit save action archives only that completed server receipt, including failed runs. Load on demand from a dedicated SQLite file in the protected state directory. No teaching case or qualification tables change. Disabled engines remain unable to initiate new trials.

### Use and limits

Launch with `./scripts/run-workbench --engine-lab --state-dir "$PRIVATE_STATE"` using an absolute private directory on the intended data drive, outside all inspected projects. The state directory must have mode 0700. The workbench starts with local AI paused on first use.

* Before each run, optionally check **Track host RAM and NVIDIA GPU 0**. The first sample runs alongside inference and the next starts about one second after the previous read finishes. Up to 600 recent samples remain. A very short run can finish before any observation.
* Host RAM is Linux MemTotal minus MemAvailable. GPU readings come from /usr/bin/nvidia-smi for physical device index 0. Other programs affect readings. These are sampled system totals and may miss spikes. Confirm GPU selection separately on multi-GPU machines. Missing readings remain null.
* Click **Save latest run** before starting another engine. This explicitly retains the finished server receipt in engine-runs.sqlite3 in the protected state directory. Duplicate saves are idempotent. The database persists until removed. To clear it, exit the workbench, back up any needed results and remove only that file.
* **Load recent runs** checks up to 25 receipts and displays them in Trial history. **Export JSON** includes loaded and current session results. Receipts contain no generated text. Keep them private because model aliases and hardware details can be identifying.

Local HTTP verification used isolated test endpoints, real host RAM readings and an unavailable GPU. Both suites completed, repeat saves yielded two distinct records and a stale save was rejected. Live GPU graphs, rendering and genuine model speeds remain unverified.

## Integrated dev43 design

Combine the dev43 Teaching Lab v2 and Engine Lab under one loopback workbench. A Benchmarks tab requests saved synthetic receipts using the existing session and CSRF protection. The same chart component serves the engine page. Loading benchmarks does not create teaching attempts, submit a teaching case to an engine or approve any model. Keeping the two stores separate also prevents a benchmark from entering the reserved evaluation set.

Provide an opt-in, bounded retrieval staircase with distinct keys near the start, middle and end. Record actual input usage separately from requested filler size. Do not infer context support from a configuration value. Stop on errors or user cancellation between requests. Preserve partial evidence.

### Running both labs

From a Linux checkout use `sh scripts/run-workbench --lab --engine-lab --state-dir "$PRIVATE_STATE"`. Pick a private directory on the intended data drive outside source trees. The Teaching Lab offers explicit saving from the text workspace, versioned cases and presets, comparison, history and owner review. Use **Benchmarks** to display the latest 25 explicitly saved engine runs. This tab only requests saved receipts. Select **Open Engine Lab** to start synthetic trials. Enable local AI in the workbench before running a model. Save each completed run before starting the next. Returning to the Benchmarks tab reloads the archive.

Use **Workload** to pick the short suite or a retrieval ceiling. The ladder runs one request per stage up to the selected size from 4, 16, 32, 64 and 128 K units. Each K is 1,024 filler positions with three replacements at 2%, 50% and 98%. Each prompt has a different deterministic set of keys. The answer must reproduce all three, in order, with a normal stop. Server context limits are never raised. Input tokens come from prompt_eval_count or usage.prompt_tokens when supplied. Missing usage stays unknown. A short or truncated response, cache reuse and server-side truncation can distort results. The benchmark cannot certify a model's maximum context. Stop after current trial leaves the active request in flight for up to its 300 second deadline. Failures and stopped attempts retain their completed rows.

History filters by task size, metric and engine. Short-suite exact rate uses 12 planned tasks. A retrieval row is one observation. The chart keeps absent readings distinct from zero. Estimated timing uses end-to-end wall time for completed requests. Hardware peaks describe the full run and sampled GPU 0. Configurations with different models, tokenizers and server settings should be treated as system comparisons.

### Combined checks

Integrated dev43 commit 2f81575a with Teaching Lab v2 and the PR #92 engine changes. Local Python discovery ran 630 tests with 629 passes and one skipped procfs-dependent child check. The 12 platform checks and simulated Teaching Lab UI test passed. Real loopback transport with synthetic model servers completed 24 short requests and 10 retrieval requests. These checks do not measure a GPU or real reasoning, and browser rendering needs hosted validation.

## Workload routing design

Add a fixed workload suite for code, troubleshooting, document analysis and search. Compute recommendations locally from explicitly saved receipts. Show the evidence in both labs. Keep recommendations separate from approval. When launched with --engine-lab, send a compact per-workload summary from the owner process to the existing source preparation selector. Send no teaching records or model outputs. Only currently qualified Ollama profiles with matching installed digests can receive project evidence. Keep existing pause, opt-in trial and evidence-only paths. Never edit policy automatically.

### Collecting recommendations

Launch with `sh scripts/run-workbench --lab --engine-lab --state-dir "$PRIVATE_STATE"`. From Benchmarks open Engine Lab. Choose **Routing checks**. Find a local model, run the 12 fixed synthetic checks and save the result. Repeat twice with the same model and monitoring setting. Switch models only after saving. Load recent runs in Engine Lab or return to the Benchmarks tab to compare the latest 25 explicitly saved receipts. These tests never use teaching examples. The short and retrieval suites also show advisory comparisons but cannot change source routing.

The chart groups by workload, suite, engine, model name, digest when available, temperature, output limit and monitoring setting. Duplicate hashes and explicitly cancelled runs do not count. The latest three runs must be complete and exact for the workload. The lowest latest median time among stable series wins the test recommendation. Without a model digest, an engine alias is advisory only. Machine identity, concurrent load and external engine settings are not controlled. Use the same environment for comparable results.

Regression defaults compare the latest exact count with the median of two or three preceding runs. A lower count triggers an accuracy alert. A median latency increase must reach both 25% and 100 ms over at least two prior complete timings. Missing timings stay unknown. These defaults are screening heuristics, not a statistical guarantee.

### Source preparation behavior

With Engine Lab enabled, Best tested reads saved workload checks for the selected source task only. The existing owner policy, reviewed held-out scores, pipeline fingerprint, installed Ollama digest and live identity checks still apply. An incomplete check, accuracy regression or inexact latest result after three runs withholds that profile. When accuracy is tied, a slowdown loses priority, then stable workload timings take precedence over older policy timings. If no usable profile remains, the source brief keeps the exact evidence without inference. Unreadable or inconsistent history also causes evidence-only fallback. No saved checks means ordinary policy selection. A new fingerprint requires review of prior qualification records. No policies are rewritten. Explicit candidate trials, private teaching content, the standalone CLI and manual text drafts are outside this automatic workbench selection.
