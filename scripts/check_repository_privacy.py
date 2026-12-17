"""Check the Git index offline. Never print matched values, paths or identities."""

import argparse
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from shake_bake.collector import _private_part

# Specific shapes only. Benchmark hashes and public case IDs are not credentials.
RULES = {
    "private document link": rb"(?i)https?://(?:docs|drive)\.google\.com/(?:[^/\s]+/)*?(?:d/|folders/|open\?id=)[\w-]{15,}",
    "local home path": rb"(?i)(?:/(?:home|users)/|[a-z]:\\+users\\+)(?!(?:you|example|username)[/\\])[-.\w]+[/\\]",
    "personal email": rb"(?i)\b[\w.+-]+@(?!(?:users\.noreply\.github\.com|example\.(?:com|net|org|invalid))\b)[\w.-]+\.[a-z]{2,}\b",
    "private key": rb"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----",
    "credential in URL": rb"(?i)\b[a-z][a-z0-9+.-]*://[^\s/:@]+:[^\s/@]+@",
    "provider credential": rb"(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[\w-]{22,}|glpat-[\w-]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16}|AIza[\w-]{35}|\bsk-[\w-]{32,}|[sr]k_live_[A-Za-z0-9]{16,}|xox[abposr]-[\w-]{10,})",
    "authorization header": rb"(?i)\bauthorization[\x22']?\s*[:=]\s*[\x22']?(?:bearer|basic)\s+[a-z0-9._~+/=-]{12,}",
    "credential assignment": rb"(?i)(?:password|passwd|access_token|api[_-]?key|client_secret|auth_token|secret_key)[\x22']?\s*[:=]\s*[\x22']?[\w./+=-]{16,}",
}
MAX_BYTES = 8 * 1024 * 1024


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL)


def check_index():
    entries = git("ls-files", "--stage", "--full-name", "-z", "--", ":/").split(b"\0")
    failed = False
    # Read the staged objects, never a different unstaged copy or a symlink target.
    with subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as batch:
        for position, entry in enumerate(entries[:-1], 1):
            header, path = entry.split(b"\t", 1)
            mode, oid, stage = header.split()
            if stage != b"0" or mode not in (b"100644", b"100755"):
                raise ValueError("unsupported entry")
            if any(_private_part(p) or p.casefold() in {"work", "output", ".venv"}
                   for p in path.decode().split("/")):
                print(f"Index entry {position} has a private filename or directory.")
                failed = True
                continue
            batch.stdin.write(oid + b"\n")
            batch.stdin.flush()
            actual, kind, size = batch.stdout.readline().split()
            if actual != oid or kind != b"blob" or int(size) > MAX_BYTES:
                raise ValueError("unsupported blob")
            data = batch.stdout.read(int(size))
            if len(data) != int(size) or batch.stdout.read(1) != b"\n":
                raise ValueError("incomplete blob")
            for label, pattern in RULES.items():
                if re.search(pattern, path) or re.search(pattern, data):
                    print(f"Index entry {position} needs review ({label}).")
                    failed = True
        batch.stdin.close()
        if batch.wait() != 0:
            raise ValueError("could not read index")
    print(f"Checked {len(entries) - 1} indexed files.")
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-identity", action="store_true",
                        help="Also require GitHub no-reply author and committer addresses.")
    args = parser.parse_args()
    try:
        failed = check_index()
        if args.check_identity:
            for role in ("AUTHOR", "COMMITTER"):
                if not re.search(rb"<[^<>\s]+@users\.noreply\.github\.com>", git("var", f"GIT_{role}_IDENT")):
                    print(f"Git {role.lower()} is not using GitHub no-reply.")
                    failed = True
    except (OSError, ValueError, subprocess.CalledProcessError):
        print("Privacy check incomplete. Check Git access, identity, file size and index state.")
        return 2
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
