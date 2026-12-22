# Local SQL teaching library

Development foundation, dev43. This is an offline SQLite library and CLI for
repeatable cases, actual attempts, measurements, critiques and pending proposals.
It supports later Lab refinement; it does not train model weights, run experiments,
apply settings to Platform or implement GibberLink by itself.

## Create and inspect a store

Install the wheel using the [quickstart](quickstart.md). On supported POSIX hosts:

```sh
mkdir -p "$HOME/.local/state/shake-bake"
shake-bake-lab --store "$HOME/.local/state/shake-bake/teaching" --source-root /absolute/inspected/project init
shake-bake-lab --store "$HOME/.local/state/shake-bake/teaching" --source-root /absolute/inspected/project export
```

Choose an absolute directory outside all declared inspected roots; its parent must
already exist. The app creates a 0700 directory and 0600 database/lock files, and
refuses an unsafe existing directory rather than changing its permissions. Supply
`--source-root /absolute/inspected/root` before every command, repeated for all
inspected roots. These roots are trusted caller configuration, never imported
model fields; a future GUI must supply its connected roots. A second connection refuses while the store is in use.
An unknown schema is preserved and refused. No hosted database or new dependency
is required. Data is local plaintext, not encrypted storage.

For a synthetic, editable example from the checkout, run:

```sh
PYTHONPATH=src python3 examples/teaching_demo.py --store /tmp/shake-bake-teaching-demo --source-root "$PWD"
PYTHONPATH=src python3 -m shake_bake.lab_cli --store /tmp/shake-bake-teaching-demo --source-root "$PWD" export
```

This creates a case, recorded preset, unavailable-attempt example and pending
proposal. It makes zero model calls. Its JSON output supplies the generated record
IDs. Running it again deliberately creates another example family.

## Save data and review contributions

`shake-bake-lab --help` and each command's `--help` list arguments. JSON files are
explicitly selected by the caller, read with a byte limit and strict duplicate-key
checking. Fields inside those files never become paths, SQL or commands.

| Command | Content and effect |
| --- | --- |
| `save-revision case FILE --author NAME [--parent ID]` | Exact Platform `input`, nonempty `criteria` list and `split` of `development` or `reserved`; a parent must be current and keeps its split. |
| `save-revision preset FILE --author NAME [--parent ID]` | `design`, bounded `settings` object and `notes`; stored data only. A future apply path needs separate policy validation. |
| `record-attempt FILE --attempt-key HEX --case ID --preset ID --origin-kind KIND --origin-name NAME` | Exact input identity, outcome, reported model/build identity, actual outgoing/response, usage/unknown, timing and failure. An identical key/body is deduplicated; a changed body conflicts. |
| `observe FILE --attempt ID --origin-kind KIND --origin-name NAME` | Versioned definition, kind, value/unknown, unit, source, notes and optional artifact SHA-256. Visual observations require an artifact identity, without granting file access. |
| `contribute FILE --origin-kind KIND --origin-name NAME` | `target_id`, complete `proposed_payload`, `rationale`, `cited_attempt_ids`; validates and remains pending. No approval field is accepted. |
| `review ID --decision accept\|reject --reviewer NAME --reason TEXT` | Separate deliberate decision. Accept atomically creates a new candidate revision; a stale target is refused. It never applies a preset, executes code or promotes a model. |
| `export [--include-reserved]` | Prints private structured records; reserved cases and attempts are excluded by default. Export is capped at 2 MiB and refuses overflow rather than truncating. Review before sharing. |
| `delete-case-family ID --confirm-delete` | Deletes that family's revisions and owned attempts/observations/proposals/decisions, including proposals citing its attempts, then compacts the database. Shared presets and other copies remain. |

Origins distinguish human, model and import claims. They are provenance labels,
not identity authentication or independent grading. A model can return a proposal
JSON for validation; it receives no review capability or database connection.
Reserved case contributions and citations from reserved attempts are refused in
the development path. Deliberate reserved export is an owner option; never send
it to a development model or use exposed cases for qualification.

Usage counts remain provider-reported data and may be null. Cached input is a
subset, not extra input. Timing includes an explicit unknown correction-time
field. No API key, bill, quota or savings is inferred. Model critique and visual
judgment remain unverified until reviewed against their evidence.

Only deliberate commands persist data. Platform's existing tab-only behavior is
unchanged until a future Save to Lab control is implemented. This slice has no
HTTP/MCP endpoint or provider client. See [design](teaching-store-design.md),
[broader Lab/acoustic plan](platform-teaching-and-gibberlink-design.md) and
[validation](teaching-store-validation-2026-12-21.md). Deletion cannot erase
exports, backups, copied/derived content in other records or device history.
