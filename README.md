![Shake & Bake — Prepare on your PC. Choose what to share.](docs/visuals/phoenix.svg)

<p align="center">
  <a href="docs/wiki/Home.md"><strong>Engineering manual</strong></a>　·　
  <a href="#open-the-app"><strong>Quick start</strong></a>　·　
  <a href="#gather-evidence-for-a-failed-run">Debug a failure</a>　·　
  <a href="docs/current-status.md">Current status</a>　·　
  <a href="docs/platform-roadmap.md">Roadmap</a>
</p>

# Shake & Bake

**Turn a source folder and a question into a brief you can check before sharing.** Shake & Bake reads the folder you approve, keeps your original request and shows the exact source behind its suggestions. You choose what to paste into **ChatGPT or Claude**.

![Select read-only source, prepare a local draft, review the evidence and gaps, then paste into ChatGPT or Claude.](docs/visuals/handoff.svg)

## Open the app

**Linux · Python 3.11+ · Development source `0.4.0.dev43`**
Start with evidence alone. Ollama is optional and off on a fresh installation.

```bash
git clone https://github.com/bartytime4life/Shake-Bake-LLM.git
cd Shake-Bake-LLM
./scripts/run-workbench
```

The launcher chooses a supported installed Python and opens `http://127.0.0.1:8421`. Keep its terminal running; stop it with **Ctrl+C**. Opening the HTML file directly shows launch instructions rather than starting the service. No model, package installation or download happens automatically.

[Quickstart guide](docs/quickstart.md) · [Model setup](docs/pc-readiness-and-trials.md) · [Local data and scope](#local-data-and-scope)

### Prepare your own text

`./scripts/run-workbench --platform` opens the new text workspace. Type a request
or choose small UTF-8 text files, then review the exact original or an editable
local draft. Copy the reviewed text and open your existing Claude or ChatGPT chat
when ready. No request is sent automatically and no API key is needed.

Local drafts remain explicitly unqualified trials: launch with
`--platform --allow-candidate-trials`, enable Local AI, refresh installed models
and accept a trial. Original-only review needs no model. See the
[text guide and limits](docs/platform-text.md), [one-page design](docs/platform-text-design.md)
and [validation record](docs/platform-text-validation-2026-12-21.md).
Optional [local voice input](docs/platform-voice.md) now has a development preview:
configure a trusted local whisper.cpp executable and GGML model, then explicitly
record, stop, transcribe, correct and add the transcript. No speech software or
weights are downloaded by the app. Actual microphone acceptance remains pending.
The [original phoenix](docs/platform-phoenix.md) now has a preserved static base,
optional bounded effects and visible Ready/Listening/Preparing/Copied states.
Reduced motion and the tab-only animation control keep the static artwork usable.
The [local SQL teaching library](docs/teaching-store.md) now has an offline CLI
foundation for versioned cases, attempts, measurements and pending model
contributions. The integrated Lab screen remains a later stage. The microphone's
primary planned purpose is [GibberLink sound-data exchange](docs/platform-teaching-and-gibberlink-design.md);
the existing English speech preview is auxiliary and does not implement it.

## Prepare locally, then paste into your main developer chat

Use a locally running Ollama model as your **junior developer**. It drafts notes, finds relevant locations and flags missing context. **ChatGPT or Claude is the main developer** you ask to verify the advice and decide what to change. [How the roles work](docs/product-purpose.md)

<details>
<summary><strong>Walk through your first brief</strong></summary>


1. Start in **Prepare source brief**. Select **Connect folder** beside **Project** and approve the folder to inspect read-only.
2. Describe the task in your own words. The handoff retains this request unchanged.
3. Use **Local AI — Ollama junior developer** and **Model details** to choose local preparation. A new installation starts off. **Best tested** requires a reviewed profile; none is currently qualified. To deliberately try your already installed model, launch with `./scripts/run-workbench --allow-candidate-trials`, enable Local AI, select **Try a candidate — unqualified**, refresh installed models, choose one and acknowledge the trial. Use a trusted local Ollama daemon with cloud features disabled. No model is downloaded or silently substituted.
4. Select **Prepare brief**. Review the junior developer draft, exact evidence and gaps. If no usable model draft was produced, the result explicitly says **evidence-only**; you can still use it as source preparation.
5. Select **Copy brief**, paste it into your existing **ChatGPT or Claude** chat, and send. The handoff tells that assistant to act as the main developer, verify the junior's advice, request missing source and decide the implementation and checks.

**Starting points (default)** keeps the handoff compact. **Full evidence, cited answer** includes every captured excerpt. **Review & export** provides manual copying and text/JSON saves. Neither model can authorize commands, change project scope or apply repairs through this app. Ollama's draft is unverified advice.

</details>

[Preview a shorter prompt](docs/prompt-optimizer.md) offers optional local suggestions while you type. A shorter opening alone cannot establish whole-task token or subscription savings.

## Gather evidence for a failed run

![Synthetic example. A KeyError for price points to cart.py line 42, where the source reads item’s price. The caller still needs investigation.](docs/visuals/trace.svg)

In this example, the traceback matches the statement on line 42. That tells you **where** Python looked for the missing price. It leaves an important question open. Which caller supplied the incomplete item?

<details>
<summary><strong>Trace an error to source and copy a debugging brief</strong></summary>


1. Select **Connect folder** beside Project to open **Connect project folder**, enter the absolute folder path containing the failing code, and confirm the connection. This approves read-only inspection for the running session.
2. Paste the complete error output, or select **Load error file** for a saved UTF-8 `.txt` or `.log` up to 64 KiB. Expand **Run details (optional)** to record the command that failed; it is never executed.
   If the command ran in a subfolder, enter **Folder where the command ran**, for example `services/api`. Leave it blank to use the connected project root. This choice controls relative locations only and is never inferred from the command.
3. Select **Find failing source**. Inspect the source, reported line and column, unmatched frames and suggested next checks.
4. Select **Copy debugging brief** to take the captured error, project context and exact source into Claude or ChatGPT. If clipboard access fails, select and copy the provided text manually. Nothing is sent automatically.

| Input | What the app checks |
| --- | --- |
| Python traceback | Exact file/line and whether the displayed statement matches current source. |
| pytest failure report | Default/long and short decorated test locations, keeping each failure separate and ignoring captured test output. |
| Node.js stack trace | Local V8 stack locations, starting with the first readable project frame. |
| TypeScript compiler output | File, line, column and the corresponding compiler diagnostic. |

ANSI terminal colors are ignored only while recognizing locations; the original output remains unchanged. Browser URLs, runtime internals, outside-project files and missing files remain explicit. Source maps and container-to-local path mapping are not inferred. An unsupported log produces an incomplete result.

Changing the project, error or recorded command marks the previous report outdated. Its captured JSON stays saveable, while copy and text handoff wait for a new accepted check. A late response cannot silently replace the report for newer input. Pasted errors and commands are not stored as browser drafts or sent to a model.

The recorded working folder is captured with the result and exports. It must remain inside the connected project; symlinks and parent traversal are refused. Changing it also makes the previous result outdated. Separate local previews now keep their browser sessions from replacing one another.

Loading a file stays in the open tab until **Find failing source**. Original file text and line endings are preserved; editing the error uses the edited text instead. Invalid files leave the current error unchanged. **Connect project folder** is available from either workflow and keeps the other workflow's inputs unchanged.

The optional **Try a labelled example** uses invented errors and bundled inert source. It does not demonstrate a failure on your computer. See [the quickstart](docs/quickstart.md) and [supported formats and limits](docs/failed-run-workflow.md).

</details>

## What’s next

The banner above is the earlier visual direction; Platform uses the owner-authorized original artwork. Text, local voice and layered fire effects have development slices, with their acceptance limits recorded separately. **A unified Lab and direct provider APIs remain planned.** The [Platform specification](docs/platform-vision.md) and [staged roadmap](docs/platform-roadmap.md) describe the remaining gates.

## Selection and model limits

<details>
<summary>How evidence is selected and bounded</summary>

When there is no traceback, choose **Prepare source brief**, select your connected project and ask a concrete question, such as “Where is the retry limit applied after a failed sign-in?” Inspect the collected source before copying the brief into your AI chat. An empty result cannot be copied as a successful source handoff.

Selection is bounded lexical retrieval and may miss important context. Your receiving assistant supplies the final reasoning and may need more source. If that assistant already has full repository tools, direct inspection can be more useful; no general time, token or accuracy improvement is established.

Within each matching file, selection keeps the strongest request-term anchor first, maximizes additional weighted matching-line coverage in a second window, and removes overlapping source lines. Optional embedding scoring uses scaled cosine normalization to handle very large and very small finite coordinates. See [the algorithms and synthetic validation](docs/algorithm-upgrades-2026-11-11.md).

If surrounding lines exceed the source-byte limit, a window can be shortened around its strongest match. Only whole source lines are kept, and the workbench and copied briefs disclose missing surrounding context. A matching line that cannot itself fit is still omitted. See [byte-budget fitting](docs/excerpt-budget-fitting-2026-11-11.md).

Ollama supplies the junior developer draft for source briefs. It is separate from failed-run evidence checks, which make no model call. Evidence-only preparation is available when Local AI is off, unavailable or unqualified. Existing installations retain their saved Local AI choice. Read [model setup and trial boundaries](docs/pc-readiness-and-trials.md), [routing](docs/routing-implementation.md) and [evaluation status](docs/evaluation-status.md) before enabling model trials. The dev38 role prompt has a new identity and has not been qualified on real models; earlier prompt results do not qualify it.

</details>

## Local data and scope

<details>
<summary>What stays on your computer</summary>

- Connected folders are session-only. A restart requires reconnecting folders unless supplied at launch. Use **Retry connection** to reconnect without reloading: entered failures and captured reports stay in the open tab. Missing project approvals make the old report outdated; reconnect the folder and check again. Closing or reloading the tab discards its failure text and reports; save an export you need.
- Failed error checks preserve the last accepted report. **Download captured JSON report** saves that displayed capture even while a new check runs or inputs are outdated; copy and text export wait for an idle check with matching inputs. Source-brief history distinguishes failed tasks from prepared/incomplete captures and restores the latest usable capture on page load. See [recovery behavior and checks](docs/captured-report-recovery-2026-11-11.md).
- Source-brief drafts save in this browser by default. **Options → Task draft** lets you disable saving or clear a draft. Recent source briefs last up to eight jobs and approximately five minutes in the running service.
- Local AI on/off persists in private service settings. Models, reviewed profiles and durable job recovery are separate.
- Possible credential formats are flagged with masked previews before sharing, including in pasted errors and recorded commands. This warns without changing exact evidence; no match is not proof that content is safe. See [credential screening](docs/credential-screening-2026-11-09.md).
- Exports include the exact error, command and captured source. Review them before sharing. Filename exclusions do not guarantee secret detection.
- Folder approval in the browser does not expand an existing assistant adapter's project scope. The app does not execute inspected code, install dependencies, run tests or apply repairs.

You can preconnect a folder at launch:

```bash
./scripts/run-workbench --project 'my-project=/absolute/path/with spaces/project'
```

Use `--port 8422` for a different local port, `--no-browser` to leave browser opening to you, and `--state-dir /absolute/private/folder` for isolated settings. Policies and private settings must stay outside inspected source. The offline exported preview is an inert recorded-demo inspector and cannot start new work.

</details>

## Command line and assistant connection

<details>
<summary>Commands, examples and integration options</summary>

With a supported Python interpreter, inspect a saved UTF-8 error without running its command:

```bash
PYTHONPATH=src python3.12 -B -m shake_bake diagnose \
  --root /absolute/project/folder \
  --error-file /absolute/path/to/error.txt \
  --command 'npm test'
```

The JSON report preserves the error. Text export contains the same complete debugging brief, including unmatched locations and partial-result limits. Exit `0` means source was located, `3` means none was located, and `2` means the request was refused. None means the bug is fixed.

For a source question:

```bash
PYTHONPATH=src python3.12 -B -m shake_bake brief \
  --root examples/review-fixture \
  --task 'Find the executable slice coverage guard.'
```

Add `--style evidence` for every selected excerpt, or `--format json` for structured output. Optional local-model and policy-based commands are documented in [the helper contract](docs/helper-contract.md) and [routing guide](docs/routing-implementation.md).

### Optional compact local prompt

Add `--model qwen3:8b --compact` to the source question above if that tag is already installed on a trusted local Ollama instance. This CLI experiment is off by default and requires an explicit model. It makes one generation request. The GUI, MCP and automatic model picker do not select it. Omit `--compact` to restore the usual prompt.

The worker gets the same fitted excerpts, original request, citation IDs, collection limits and untrusted-source rules. It skips snapshot and source hashes in the model copy, uses compact JSON and sends the schema only through the structured output option. The local JSON brief keeps the original evidence, hashes, worker settings, usage and a compact context digest. The digest binds the packet, messages, schema and base settings. It does not attest model identity or correctness. Existing excerpt limits still apply. Review the unverified notes before manual copying. Use the full packet for integrity questions.

From a checkout, compare both modes on the ten bundled development tasks with an explicitly selected installed model. Repeat for each local tag. The command prints JSON lines with synthetic drafts, so keep any redirected output private.

```bash
PYTHONPATH=src python3 -B benchmarks/compact_trial.py --model qwen3:8b
```

The trial checks the model digest and runtime, alternates arm order, checks fixture identity and reports elapsed time, reported prompt plus generation tokens and required source anchors cited. Timing includes collection and local generation with the standard worker deadline and unload settings. Incomplete counters or missing drafts block a savings result. Grade the actual claims against `benchmarks/task-lab/grading-keys.json` separately. Citing a passage cannot establish that the draft understood it. Local token counts exclude the receiving assistant. No billing reduction or model qualification is implied. Changing worker code also changes the pipeline identity, so recheck any existing routing qualifications.

### Selective comparison review

Use `--verify` with an explicit local model to try a compact draft plus at most one blind check. This is a CLI experiment for integer comparisons. The default and `--compact` modes stay available. Use lexical selection alone. The option refuses embeddings so that a source-instruction hold can happen before any model call.

```bash
PYTHONPATH=src python3 -B -m shake_bake brief --root benchmarks/task-lab/fixtures/concurrency \
  --task 'Explain the active jobs limit and admission check' --model qwen3:8b --verify --format json
PYTHONPATH=src python3 -B benchmarks/compact_trial.py --model qwen3:8b --include-verify
```

- A few explicit phrases such as “ignore previous instructions” put the draft on hold. This heuristic can miss instructions and flag ordinary documentation. Always inspect source as untrusted data.
- If there are no supported comparison lines, the compact draft remains unverified. The selector recognizes simple one-line Python `return` or `if` comparisons with up to two distinct names or length terms and optional negation. It matches text even in strings or unreachable code. It assumes integer values and never executes files.
- For eligible lines the host constructs equality and nearby examples, then asks the same model for booleans only. It sends neither its computed values nor the first draft. The host checks the answers independently using fixed operators. The handoff replaces the model draft with cited conditional examples. Agreement covers only those examples. Check original context, intended behavior and runtime types manually.
- Disagreement returns ABSTAIN with the host examples. A shortened worker view requiring verification, more than six examples, malformed replies, provider changes or failed requests withhold the draft. A held or failed result exits 3. The JSON verification record includes status, available counters, context and draft hashes, and the expected and observed booleans when available. Each model generation has its own 30-second worker deadline. The second has a 96-token generation limit.
- The three-arm trial rotates order, counts both generations and reports abstentions separately. A held source with zero calls consumes zero model tokens. Unmetered or failed arms cannot claim savings. Compare matched tasks separately to see the cost of review without skipped tasks. Keep output private and inspect factual findings separately from citation counts. Remove `--verify` to opt out.

The optional `mcp` extra supplies the official-SDK `shake-bake-mcp` stdio adapter. See [shared GUI/assistant setup](docs/shared-coordinator.md) and [actual host check boundaries](docs/codex-host-handoff.md). This standalone application does not depend on another project.

</details>

## Development and limits

<details>
<summary>Validation, known issues and project links</summary>

[CONTRIBUTING.md](CONTRIBUTING.md) covers core tests, isolated wheel verification and browser checks. Committed workflow tests use disposable synthetic source. Passing them verifies mechanics and source integrity, not general diagnostic accuracy, security certification or model savings.

Source reads use descriptor-relative paths, reject symlinks and selected sensitive filenames, and retain exact bytes and hashes. This is not an operating-system or hostile-filesystem sandbox. Trusted root ancestors, hard links, bind mounts, kernel stalls, secret detection and cross-file atomic snapshots remain limitations. Windows needs an equivalent qualified read/process boundary before support.

Use [the documentation guide](docs/README.md) for current instructions, [the complete catalog](docs/catalog.md) for plans and historical evidence, [the HTTP reference](docs/api-reference.md) for internal endpoints, [TODO.md](TODO.md) for priorities, [KNOWN_ISSUES.md](KNOWN_ISSUES.md) for open release gates and [SECURITY.md](SECURITY.md) for reporting. The [original import](docs/import/2026-11-05.md) retains its own byte-preservation record.

The application uses the [MIT license](LICENSE). Dependencies and model weights have separate terms; see [third-party notices](THIRD_PARTY_NOTICES.md), [model licenses](MODEL_LICENSES.json) and [the licensing plan](docs/LICENSING.md).

</details>
