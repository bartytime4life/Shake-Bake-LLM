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
4. Export JSON before leaving. Only the most recent run remains in server memory until shutdown. Prior results are tab-local. Receipts include model name, Ollama discovery digest when available, elapsed milliseconds and token counts. The SHA-256 covers sorted compact Python JSON excluding the hash field. It identifies the record and does not attest to the model binary. Treat exports as local information.
5. For a speed comparison, match weights, tokenizer, template, context and reasoning settings externally. Record both server versions and model checksums separately. Review first-pass loading effects, incomplete responses and accuracy before comparing latency. These short tasks cannot establish long-context accuracy or sustained generation speed.

## Verification scope

On the CPU workspace, 65 tests across engine_lab, gui, worker and routing passed. HTTP checks against two loopback test doubles completed all 24 synthetic responses. JavaScript syntax checked. The workstation probe stopped at missing nvidia-smi. CUDA compilation, live GPU inference, real model quality, full repository CI and rendered UI acceptance remain open. Check the engine page at 390 and 1280 pixels, keyboard navigation, discovery failures and exported JSON before release. As with other GUI edits the existing pipeline fingerprint changes. Review affected qualifications separately.
