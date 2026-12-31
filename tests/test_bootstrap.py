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
  rev-parse) echo cccccccccccccccccccccccccccccccccccccccc ;;
  checkout)
    mkdir -p bin lib/manager
    touch init.lua lib/manager/cli.py bin/apogee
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
