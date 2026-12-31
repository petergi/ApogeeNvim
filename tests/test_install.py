"""End-to-end installer checks. All writes stay under disposable homes."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InstallTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="apogee install ")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.bin = self.home / ".local/bin"
        self.bin.mkdir(parents=True)
        self.profile = self.home / "configs/apogee"
        self.state = self.home / "state/apogee/manager"
        self.prefs = self.state / "preferences.json"
        self.launcher = self.bin / "apogee"
        self.env = dict(  # noqa: C408
            HOME=str(self.home),
            PATH=str(self.bin) + ":" + os.environ["PATH"],
            XDG_CONFIG_HOME=str(self.home / "configs"),
            XDG_STATE_HOME=str(self.home / "state"),
            XDG_DATA_HOME=str(self.home / "data"),
            XDG_CACHE_HOME=str(self.home / "cache"),
            TERM="xterm-256color",
            LANG="C.UTF-8",
        )
        self.fake(
            "nvim",
            """if [ "$1" = --version ]; then echo 'NVIM v0.13.0'; exit 0; fi
printf '%s\\n' "${NVIM_APPNAME-unset}" "$@"
exit "${EDITOR_STATUS:-0}" """,
        )
        self.cli = ROOT / "bin/apogee"

    def fake(self, name, script):
        path = self.bin / name
        path.write_text("#!/bin/sh\n" + script + "\n")
        path.chmod(0o755)

    def invoke(self, *args, ok=True, exe=None):
        r = subprocess.run(
            [str(exe or self.cli), *args],
            env=self.env,
            cwd=self.home,
            input="",
            check=False,
            capture_output=True,
            text=True,
            timeout=20,
        )
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def install(self, *args):
        return self.invoke("install", "--dependencies", "manual", "--yes", *args)

    def test_dry_run_and_non_interactive_are_safe(self):
        self.assertIn(
            "Dry run", self.invoke("install", "--dry-run", "--preset", "full")
        )
        self.invoke("install", "--preset", "minimal", ok=False)
        self.assertFalse(self.state.exists())
        self.assertFalse(self.profile.exists())
        self.assertFalse(self.launcher.exists())

    def test_protect_other_profile_and_foreign_destinations(self):
        original = self.profile.parent / "nvim"
        original.mkdir(parents=True)
        original.joinpath("init.lua").write_text("untouched")
        self.profile.symlink_to(original)
        self.invoke("install", "--yes", ok=False)
        self.assertEqual(self.profile.resolve(), original.resolve())
        self.assertFalse(self.launcher.exists())
        self.profile.unlink()
        self.launcher.symlink_to(self.home / "broken")
        self.invoke("install", "--yes", ok=False)
        self.assertFalse(self.profile.exists())
        self.assertEqual(original.joinpath("init.lua").read_text(), "untouched")

    def test_link_retry_repair_uninstall_and_rollback(self):
        self.install("--preset", "minimal")
        self.assertEqual(self.profile.resolve(), ROOT)
        self.assertEqual(self.launcher.resolve(), self.cli)
        self.install()
        self.assertEqual(json.loads(self.prefs.read_text())["enabled"], [])
        self.assertEqual(
            self.invoke("a file", exe=self.launcher).strip(), "apogee\na file"
        )
        self.assertEqual(self.invoke("--", "doctor").strip(), "apogee\n--\ndoctor")
        self.launcher.unlink()
        self.invoke("repair", "--yes")
        self.assertTrue(self.launcher.is_symlink())
        self.invoke("uninstall", "--dry-run")
        self.assertTrue(self.launcher.is_symlink())
        self.invoke("uninstall", "--yes")
        self.assertFalse(self.launcher.exists())
        self.assertFalse(self.profile.exists())
        before = next((self.state / "backups").glob("*-before-uninstall"))
        self.invoke("rollback", before.name, "--yes")
        self.assertEqual(self.launcher.resolve(), self.cli)
        self.assertEqual(self.profile.resolve(), ROOT)

    def test_provision_failure_restores_previous_profile(self):
        self.install("--env", "lua,go")
        previous = self.prefs.read_bytes()
        self.env["EDITOR_STATUS"] = "1"
        failure = self.invoke(
            "install", "--preset", "full", "--provision", "--yes", "--default", ok=False
        )
        self.assertIn("Restored", failure)
        self.assertEqual(self.prefs.read_bytes(), previous)
        self.assertEqual(self.invoke("orbit", "default").strip(), "nvim")

    def test_first_install_failure_disconnects_links(self):
        self.env["EDITOR_STATUS"] = "1"
        self.invoke("install", "--yes", "--provision", ok=False)
        self.assertFalse(self.prefs.exists())
        self.assertFalse(self.launcher.exists())
        self.assertFalse(self.profile.exists())

    def test_malformed_profile_does_not_write(self):
        source = self.home / "sample.toml"
        source.write_text('[environments]\nenabled = ["lua", "typo"]\n')
        self.invoke("install", "--profile", str(source), "--yes", ok=False)
        self.assertFalse(self.profile.exists())
        self.assertFalse(self.state.exists())

    def test_hook_in_bash_and_zsh(self):
        self.install("--default", "--env", "lua")
        self.assertEqual(self.invoke("orbit", "default").strip(), "apogee")
        self.assertIn("source", self.invoke("shell"))
        for shell, flags in (("bash", ["--noprofile", "--norc"]), ("zsh", ["-f"])):
            if not shutil.which(shell):
                continue
            cmd = 'source "$1"; nvim "space name"; NVIM_APPNAME=custom nvim --clean'
            out = self.invoke(
                *flags, "-c", cmd, "_", str(self.state / "shell.sh"), exe=shell
            )
            self.assertEqual(
                out.splitlines(), ["apogee", "space name", "custom", "--clean"]
            )
        self.assertFalse((self.home / ".zshrc").exists())

    def test_export_and_replay_preserve_preferences(self):
        self.install(
            "--env", "rust,python", "--theme", "rose-pine", "--no-auto-install"
        )
        before = self.prefs.read_bytes()
        self.invoke("export", "config.toml")
        self.invoke("env", "remove", "python")
        self.install("--profile", "config.toml")
        self.assertEqual(self.prefs.read_bytes(), before)

    def test_only_explicit_automatic_runs_packages(self):
        # Restrict PATH so a test can never invoke a real package manager.
        for tool in ("dirname", "readlink"):
            (self.bin / tool).symlink_to(shutil.which(tool))
        (self.bin / "python3").symlink_to(sys.executable)
        self.env["PATH"] = str(self.bin)
        for tool in ("sudo", "brew", "apt-get", "pacman", "dnf"):
            self.fake(tool, 'echo "$@" >> "$HOME/packages"')
        packages = self.home / "packages"
        self.invoke("install", "--preset", "minimal", "--yes")
        self.assertFalse(packages.exists())
        self.invoke("install", "--dependencies", "automatic", "--dry-run")
        self.assertFalse(packages.exists())
        self.invoke("install", "--dependencies", "automatic", "--yes")
        self.assertIn("ripgrep", packages.read_text())
        self.assertNotIn("ghostscript", packages.read_text())
        before = packages.read_text()
        plan = self.invoke("install", "--extras", "latex", "fd", "--dry-run")
        self.assertIn("ghostscript", plan)
        self.assertEqual(before, packages.read_text())
        self.invoke("install", "--extras", "pdf", "--dependencies", "automatic", "--yes")
        self.assertIn("ghostscript", packages.read_text())
        self.assertNotIn("extras", json.loads(self.prefs.read_text()))
        self.assertIn("ripgrep", (self.state / "install.log").read_text())
        self.invoke("export", "auto.toml")
        prior = packages.read_bytes()
        self.invoke("install", "--profile", "auto.toml", "--yes")
        self.assertEqual(packages.read_bytes(), prior)

    def test_reject_unknown_extras_before_changes(self):
        out = self.invoke("install", "--extras", "not-a-package", "--yes", ok=False)
        self.assertIn("invalid choice", out)
        self.assertFalse(self.prefs.exists())

    def test_shell_refuses_unknown_helper(self):
        self.install("--preset", "minimal")
        hook = self.state / "shell.sh"
        hook.write_text("example user edits")
        self.invoke("shell", ok=False)
        self.invoke("uninstall", "--yes", ok=False)
        self.assertEqual(hook.read_text(), "example user edits")

    def test_direct_launch_uses_only_selected_environment(self):
        self.env.update(
            VIMINIT="old", EXINIT="old", NVIM_APPNAME="parent", MASON="~/other"
        )
        old = self.home / "data/parent/mason/bin"
        self.env["PATH"] = str(old) + ":" + self.env["PATH"]
        self.fake(
            "nvim", 'printf "%s" "${VIMINIT-unset}:${EXINIT-unset}:$NVIM_APPNAME:$PATH"'
        )
        output = self.invoke("project")
        self.assertTrue(output.startswith("unset:unset:apogee:"))
        self.assertNotIn(str(old), output)

    def test_imported_dependency_policy_does_not_grant_consent(self):
        profile = self.home / "team.toml"
        profile.write_text(
            '[environments]\nenabled=[]\n[dependencies]\nmode="automatic"\n[apogee]\nchannel="preview"\n'
        )
        plan = self.invoke("install", "--profile", str(profile), "--dry-run", "--yes")
        self.assertIn("manual (this run)", plan)
        self.assertIn("preview", plan)
        self.assertFalse(self.launcher.exists())

    def test_inline_menu_needs_a_terminal(self):
        self.assertIn("--inline", self.invoke("menu", "--help"))
        self.assertIn("terminal", self.invoke("menu", "--inline", ok=False))
        self.assertIn("Usage", self.invoke("menu", "--unknown", ok=False))
