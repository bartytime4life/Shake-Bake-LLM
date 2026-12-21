[Shake & Bake](../../README.md)　 /　[Engineering manual](Home.md)　 /　Workbench

# 08 · Verification and release

**Begin with identity.** Record the full commit, dirty state, OS, interpreter and the exact command. A local pass belongs to that checkout. A hosted pass belongs to the workflow revision. Neither establishes that a previously installed app contains the change.

## Reproduce the core checks

Run from the repository root on Linux with a supported Python selected.

```bash
git rev-parse HEAD
git status --short
python3 --version
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -B benchmarks/evaluate_selection.py
PYTHONPATH=src python3 -B benchmarks/run_task_lab.py --evidence-only
```

Run each check separately and retain failures. The evidence-only Lab command exercises the benchmark harness. It does not launch a unified Lab screen or qualify a model.

## Choose additional checks by change

| Change | Required evidence | A false pass to avoid |
| --- | --- | --- |
| Search and context | Exact bytes, boundary lines, omitted matches, global slot competition | Testing only a single file |
| Browser ownership | Delayed responses, restart, clipboard fallback and draft restoration | Rechecking only the happy path |
| Packaging | Inspect the wheel, install into a clean environment, run from outside source | Importing the checkout through `PYTHONPATH` |
| Adapter | Official SDK subprocess smoke plus shared coordinator checks | Testing Python methods without transport |
| Routing | Reject changed digest, stale pipeline and incomparable records | Treating local inventory as qualification |

### Focused browser checks

```bash
node scripts/frontend_smoke.cjs
node scripts/request_timeout_test.cjs
node scripts/clipboard_test.cjs
```

For full browser checks, follow the dependencies and installed runs in [CI](../../.github/workflows/ci.yml). Check the actual PR head against the run. Record skipped, queued and failing jobs separately. Rerun after changing the head.

### Isolated install check

After building a single wheel with the [contributor instructions](../../CONTRIBUTING.md), use an empty environment. The following assumes exactly one matching wheel under `dist`.

```bash
python3 scripts/verify_wheel.py
repo=$(pwd)
sandbox=$(mktemp -d) &&
python3 -m venv "$sandbox/env" &&
"$sandbox/env/bin/python" -m pip install --no-index --no-deps "$repo"/dist/*.whl &&
(cd "$sandbox" && env -u PYTHONPATH "$sandbox/env/bin/python" "$repo/scripts/installed_smoke.py")
```

For MCP changes install the pinned optional SDK dependencies as specified in CI and run `integration/mcp_subprocess_smoke.py` using that isolated interpreter. Never substitute the core-only environment for an SDK result.

<details>
<summary>Review record to copy into a pull request</summary>

```text
Source revision and working-tree changes
Checks run and exact environment
Fixture IDs and expected observations
Observed failures, exclusions and unresolved risks
Installed artifact identity and import location
Hosted workflow links and checked revision
User-visible fallback and rollback procedure
Reviewer and scope of acceptance
```

</details>

**Rollback** · Stop the candidate, keep private records separate, and relaunch the last verified version in its own environment. Reconnect the synthetic folder and repeat the first-run drill. Never infer a new source version from a familiar-looking page.

[Known issues](../../KNOWN_ISSUES.md) · [Current status](../current-status.md)

---

← [07 · Measurement and privacy](Measurement-and-Privacy.md)　 ·　[Contents](Home.md)　 ·　[09 · Platform and Lab](Platform-and-Lab.md) →
