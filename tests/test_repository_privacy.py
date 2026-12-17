"""Exercise the publication check against an isolated synthetic Git index."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "scripts" / "check_repository_privacy.py"


@unittest.skipUnless(shutil.which("git"), "requires Git")
class PublicationPrivacy(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        # Do not inherit any caller's repository, index, hooks or identity.
        self.env = {"PATH": os.environ["PATH"], "HOME": tmp.name, "GIT_CONFIG_NOSYSTEM": "1"}
        self.git("init", "-q")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, env=self.env)

    def check(self, *args):
        return subprocess.run([sys.executable, "-B", str(CHECK), *args], cwd=self.root,
                              capture_output=True, text=True, env=self.env)

    def test_staged_content_is_checked_without_disclosing_values_or_names(self):
        token = "gh" + "p_" + "a1B2" * 9
        link = "https://docs." + "google.com/document/d/" + "Q7" * 16
        folder = "/home" + "/sample-person/projects"
        path = self.root / "private-work-name.md"
        path.write_text("\n".join((token, link, folder)), encoding="utf-8")
        self.git("add", path.name)
        path.write_text("safe replacement\n", encoding="utf-8")
        result = self.check()
        self.assertEqual(result.returncode, 1)
        for rule in ("provider credential", "private document link", "local home path"):
            self.assertIn(rule, result.stdout)
        for private in (token, link, folder, path.name):
            self.assertNotIn(private, result.stdout + result.stderr)
        self.git("add", path.name)
        self.assertEqual(self.check().returncode, 0)

    def test_private_filenames_are_ignored_and_forced_additions_fail(self):
        shutil.copyfile(ROOT / ".gitignore", self.root / ".gitignore")
        for name in (".Env.local", "signing.pem", "user.sqlite3-wal", "credentials.json",
                     "shake-bake-demo.txt", "shake-bake-failure-report.json", ".local/session.json"):
            with self.subTest(name=name):
                self.assertTrue(self.git("check-ignore", name))
        (self.root / "signing.pem").write_bytes(b"synthetic")
        self.git("add", "-f", "signing.pem")
        self.assertEqual(self.check().returncode, 1)

    def test_identity_check_is_opt_in_and_masks_personal_email(self):
        self.git("config", "user.name", "Example")
        address = "somebody" + "@example.invalid"
        self.git("config", "user.email", address)
        self.assertEqual(self.check().returncode, 0)
        result = self.check("--check-identity")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(address, result.stdout + result.stderr)
        self.git("config", "user.email", "sample@users.noreply.github.com")
        self.assertEqual(self.check("--check-identity").returncode, 0)
