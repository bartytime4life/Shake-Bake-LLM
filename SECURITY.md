# Security reporting

**Product direction (December 21, 2026):** see the [Platform and Lab specification](docs/platform-vision.md). This guide retains its existing implementation or acceptance scope; planned voice, phoenix effects and unified Lab capabilities are not implied to be available.

Shake & Bake is pre-alpha local software. No release has been independently security-qualified. [Current status](docs/current-status.md) identifies the documented source and its delivery/validation scope. The trust boundaries and known qualification gaps are documented in [KNOWN_ISSUES.md](KNOWN_ISSUES.md), [the helper contract](docs/helper-contract.md), [the internal HTTP reference](docs/api-reference.md) and [the shared coordinator guide](docs/shared-coordinator.md).

Please report security problems privately to the repository owner through GitHub's private vulnerability-reporting feature if available. If it is unavailable, ask the owner for a private reporting channel without posting sensitive evidence publicly. Do not put credentials, private inspected source or active exploit data into a public issue.

Include the affected revision, platform/Python version, a synthetic reproduction, expected and actual behavior, impact and any relevant refusal/status codes. A passing program test or a mitigation is not proof that a vulnerability is resolved. Findings need a stable record, a verified fix and a regression check before closure.

## Before committing

Stage only reviewed files. From the repository root, run the offline check with Python 3.11 or newer.

```sh
python3 -B scripts/check_repository_privacy.py --check-identity
```

The check reads Git’s index, including changes staged before a later edit. It reports the rule and entry number without printing paths, matching text or addresses. Find that entry locally with `git ls-files --stage | cat -n`. Unstage a private file, remove the sensitive material and check the staged version again. CI checks the indexed files without checking the runner’s identity.

The optional identity check requires GitHub no-reply addresses for both author and committer. To change only this checkout, use `git config --local user.email` followed by your no-reply address from [GitHub email settings](https://github.com/settings/emails). Existing commits retain their original metadata.

This check looks for common credential patterns, personal email addresses, home paths, direct Google document links and selected private filenames. It stops on unreadable or unmerged entries, non-regular files and blobs above 8 MiB. It does not scan earlier commits, untracked files, text in images or compressed contents. Review staged changes privately as well. If a real credential was published, revoke or rotate it before coordinating any [history cleanup](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).

## Private evidence

Keep private settings, database files, run outputs and downloads outside inspected folders. The collector refuses common sensitive names regardless of case, including local settings directories, connection files, private keys, database sidecars and Shake & Bake text and JSON downloads. Renamed files or ordinary code can still contain private information. Review requests, logs and exact source before sharing a brief or export.

Credential findings also screen evidence filenames and omit a matching path from warning locations. This does not redact the underlying evidence. The failed-run clipboard and text export omit automatic absolute folder metadata. User-supplied text can still include paths, and the local JSON report retains the full project and working-folder details.

On a history refresh, the service drops request text for jobs the helper has expired. This does not clear browser drafts, a report already open in a tab, clipboard contents or downloaded files.
