[Shake & Bake](../../README.md)　 /　[Engineering manual](Home.md)　 /　Workbench

# 02 · System architecture

**Invariant** · The person controlling the session selects the project. A task, source comment or generated note cannot grant access to a new folder or authorize execution.

![Browser and optional host preparation requests pass session checks. A supervised child reads approved source. The owner reviews the result.](../visuals/engine.svg)

## Trace the two execution paths

| Boundary | Source preparation | Failure location |
| --- | --- | --- |
| Browser input | Original task, approved project ID, task kind | Exact error, recorded command, optional working directory |
| Controller | Admit an asynchronous task and return a handle | Reject a competing preparation job and run a bounded check |
| Child process | Collect source and optionally request an Ollama note | Parse locations, resolve paths and read current lines |
| Return | Poll for job state, then inspect the outcome and evidence | Validate the submitted inputs and project before displaying the report |
| Human decision | Inspect notes, excerpts and missing context | Inspect frame associations, statement agreement and missing files |

The optional stdio adapter exposes preparation tools only. The browser owns the failure-location path. Separate sessions do not share handles simply because they run on the same PC. See the [shared coordinator](../shared-coordinator.md) for explicit session sharing.

### Why the split matters

A **troubleshoot** task category on the regular task endpoint still follows the preparation pipeline. The separate failed-run action is synchronous and model-free. Debugging the wrong path can make a failed source lookup look like a bad model response.

### Follow a request through implementation

1. **Dispatch.** The controller serializes operations. Inspect [gui.py · 41–106](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/gui.py#L41-L106) and the two distinct start paths in [gui.py · 164–236](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/gui.py#L164-L236).
2. **Admission.** A session checks the approved project, task options and active work before creating a job. Inspect [helper.py · 208–263](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/helper.py#L208-L263).
3. **Isolation.** The child receives trusted application code and bounded inputs. Project files remain data. Compare [job_runner.py · 12–37](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/job_runner.py#L12-L37) and [failure_service.py · 17–51](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/failure_service.py#L17-L51).
4. **Result binding.** The parent checks the returned original request, packet shape, paths and excerpt digests. A malformed child result cannot become a valid packet. See [helper.py · 142–182](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/helper.py#L142-L182).
5. **Presentation.** The brief separates evidence, local suggestions and follow-up questions. Inspect [briefing.py · 62–135](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/briefing.py#L62-L135).

> **Scope limit**  
> A supervised child constrains work. It does not establish a hostile-filesystem sandbox, an atomic snapshot across files or a guarantee that a separately running model daemon stopped.

## Design review exercise

Suppose a model suggests reading a sibling project. Record that suggestion as a gap. The owner must decide whether to connect another folder and initiate separate work. Carry the new project identity into the next capture. Never attach another project's lines to the old receipt.

[Component reference](../architecture.md) · [Helper contract](../helper-contract.md) · [Shared coordinator](../shared-coordinator.md)

---

← [01 · First run](Getting-Started.md)　 ·　[Contents](Home.md)　 ·　[03 · Evidence selection](Evidence.md) →
