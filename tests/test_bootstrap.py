"""Run the POSIX bootstrapper with a stand-in for Git and no network access."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BOOTSTRAP = Path(__file__).resolve().parents[1] / "bin/bootstrap"
REV = "c" * 40
GIT = """#!/bin/sh
set -eu
[ "$1" = -c ] && [ "$3" = -C ] || exit 8
cd "$4"
shift 4
echo "$1" >> "$HOME/events"
case "$1" in
  fetch) for ref do :; done; echo "$ref" >> "$HOME/events" ;;
  verify-tag) [ -z "${UNTRUSTED:-}" ] || exit 1 ;;
  for-each-ref) echo "v1.0.0 cccccccccccccccccccccccccccccccccccccccc" ;;
  rev-parse) echo cccccccccccccccccccccccccccccccccccccccc ;;
  checkout)
    mkdir -p bin lib/manager lua vendor/lyra
    touch init.lua lib/manager/cli.py lib/manager/common.py lib/manager/recovery.py bin/apogee lua/lazy_setup.lua
    for lib in lyra ui checklist report; do touch "vendor/lyra/$lib.zsh"; done
    printf '%s' '{"lazy.nvim":{"commit":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}}' > lazy-lock.json
    chmod +x bin/apogee
    if [ -n "${MISSING_ORBIT:-}" ]; then touch lib/manager/orbit_host.py; fi
    if [ -n "${OVERRIDE:-}" ]; then touch local.lua; fi
    cat > bin/install <<'STUB'
#!/bin/sh
printf '%s\\n' "$@" > "$HOME/arguments"
STUB
    chmod +x bin/install ;;
esac
"""


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.dest = self.home / "new source"
        self.events = self.home / "events"
        self.options = self.home / "arguments"
        tools = self.home / "tools"
        tools.mkdir()
        (tools / "git").write_text(GIT)
        (tools / "git").chmod(0o755)
        (tools / "zsh").symlink_to("/bin/sh")
        (tools / "python3").symlink_to(sys.executable)
        self.env = {"HOME": str(self.home), "PATH": f"{tools}:/usr/bin:/bin"}
        if "TMPDIR" in os.environ:
            self.env["TMPDIR"] = os.environ["TMPDIR"]

    def bootstrap(self, *args, success=True):
        result = subprocess.run(
            [str(BOOTSTRAP), "--source", ".", "--dest", str(self.dest), *args],
            cwd=self.home,
            env=self.env,
            stdin=subprocess.DEVNULL,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout

    def test_preview_has_no_side_effects(self):
        self.assertIn("Preview only", self.bootstrap("--dry-run", "--", "--preset", "minimal"))
        self.assertIn("brew.sh", self.bootstrap("--homebrew"))
        self.assertFalse(self.events.exists())
        self.assertFalse(self.dest.exists())

    def test_exact_pin_and_forwarded_arguments(self):
        self.bootstrap("--yes", "--revision", REV, "--", "--profile", "my setup.toml", "--yes")
        self.assertEqual(self.options.read_text().splitlines(), ["--profile", "my setup.toml", "--yes"])

    def test_incomplete_orbit_bundle_blocks_installation(self):
        self.env["MISSING_ORBIT"] = "1"
        self.bootstrap("--yes", "--revision", REV, success=False)
        self.assertFalse(self.options.exists())

    def test_revision_mismatch_blocks_execution(self):
        self.bootstrap("--revision", "d" * 40, "--yes", success=False)
        self.assertNotIn("checkout", self.events.read_text())
        self.assertFalse(self.options.exists())

    def test_requires_consent_before_execution(self):
        self.bootstrap("--revision", "v1.0.0", success=False)
        self.assertIn("checkout", self.events.read_text())
        self.assertFalse(self.options.exists())

    def test_invalid_arguments_and_existing_destination(self):
        self.bootstrap("--source", "https://example.invalid/repo?param=x", success=False)
        self.bootstrap("--revision", "--head", success=False)
        self.dest.symlink_to("missing")
        self.bootstrap("--yes", success=False)
        self.assertTrue(self.dest.is_symlink())
        self.assertFalse(self.events.exists())

    def test_exact_tag_and_signature_before_checkout(self):
        self.bootstrap("--revision", "v1.0.0", "--verify-tag", "--yes")
        events = self.events.read_text().splitlines()
        self.assertIn("refs/tags/v1.0.0:refs/tags/v1.0.0", events)
        self.assertLess(events.index("verify-tag"), events.index("checkout"))

    def test_unverified_tag_stops_before_checkout(self):
        self.env["UNTRUSTED"] = "1"
        self.bootstrap("--revision", "v1.0.0", "--verify-tag", "--yes", success=False)
        self.assertNotIn("checkout", self.events.read_text())
        self.assertFalse(self.options.exists())

    def test_reject_private_override_before_run(self):
        self.env["OVERRIDE"] = "1"
        self.bootstrap("--yes", success=False)
        self.assertFalse(self.options.exists())

    def test_signature_check_needs_a_version(self):
        self.bootstrap("--verify-tag", "--yes", success=False)
        self.assertFalse(self.dest.exists())
