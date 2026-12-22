# Teaching store foundation design

December 21, 2026; starts from dev42 `ff77505` / draft PR #89. Implements the SQL
foundation of the owner's [teaching Lab direction](platform-teaching-and-gibberlink-design.md).
The integrated Lab screen, automatic experiment runner, training and GibberLink
transport are subsequent work, not completion claims for this slice.

Use standard-library SQLite in an explicitly selected private directory, outside
the caller's declared inspected roots. Start with an offline repository API and `shake-bake-lab`
CLI; do not add an HTTP/MCP endpoint or provider dependency. Opening/importing a
record never runs a model, opens a file named inside content or follows a URL.
The existing Platform still saves nothing to this store automatically.

| Table | Invariant |
| --- | --- |
| revisions | Immutable case/preset payload, SHA-256, origin, family/revision and predecessor; case split cannot change within a family. |
| attempts | Exact case/preset references, request/response/receipt, model/build identity and outcome; explicit attempt key deduplicates only an identical resubmission. Failed attempts remain records. |
| observations | Run reference, versioned measurement/judgment/visual/acoustic definition, source and value/unknown, with origin and notes. Artifact references are hashes/labels, never paths to load. |
| contributions | Immutable proposed case/preset revision with origin, rationale and cited attempt IDs; model/import contributions start pending. |
| decisions | Separate trusted caller review. Accept creates a new revision atomically and refuses stale targets; reject leaves evidence intact. An imported JSON field cannot approve itself. |

Case input uses Platform's exact bounded input contract. Presets are bounded,
versioned data, not executable settings; this slice does not apply them. Attempts
bind to the case's input identity and retain reported usage separately from
optional observations. Counts may be unknown; no billing is inferred. Validate
strict object keys, types, UTF-8, finite numbers, field/record/export bounds and
references before transaction. Parameterize values and keep migrations internal.

The selected directory must be private 0700 and database/lock files private 0600
on supported POSIX hosts. Refuse symlinks, hard links, wrong ownership, an existing
foreign/unknown schema, a competing store writer and configured source locations.
The trusted caller supplies all inspected roots; the CLI requires `--source-root`
and a future GUI must pass its connected roots. Never derive them from model data.
An initial blanket Git-ancestor check refused this PC's private home state because
home itself has a Git marker. That failed preflight is retained; Git membership
does not identify the owner's actual inspected-root policy. Store files remain
excluded from Git and must never be committed.
Preserve unknown databases without migration or replacement. Foreign keys and
transactions bind records; a rollback cannot leave half an accepted proposal.
The application owns one store connection. This does not protect against a
malicious program running as the same OS user or encrypt the database.

Default lists/exports exclude reserved cases; development contributions to those
cases are refused. Reserved export is an explicit trusted-caller option, never a
model field. Export bounded JSON with identities and retained failures; importing
case/run/proposal data uses individual typed methods, not arbitrary SQL or a DB
file. Family deletion removes related cases, attempts, observations, proposals and
decisions transactionally, then compacts SQLite. It does not erase backups, exports,
other copies or storage-device history. Presets shared by other cases remain.

Acceptance: meaningful synthetic persistence/restart, lineage, FK/transaction,
stale review, dedup/conflict, unknown metrics, exact Unicode/CRLF, malformed import,
reserved isolation, deletion/export and file-boundary tests; full source tests,
isolated wheel/CLI checks. Then record real local/GPT typed contributions against
selected synthetic context and leave them pending review. Actual models are still
unqualified; those calls prove integration only, not improvement or self-training.
