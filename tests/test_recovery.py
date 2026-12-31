"""No network, live profiles, Git writes or installed editor required."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib/manager"))
import environments as env
import recovery
import updates
from common import Error


def make_checkout(root):
    for key in (
        "bin/apogee",
        "bin/install",
        "init.lua",
        "lib/manager/common.py",
        "lib/manager/cli.py",
        "lib/manager/recovery.py",
        "lua/lazy_setup.lua",
        "lazy-lock.json",
        "vendor/lyra/lyra.zsh",
        "vendor/lyra/ui.zsh",
        "vendor/lyra/checklist.zsh",
        "vendor/lyra/report.zsh",
    ):
        file = root / key
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps({"lazy.nvim": {"commit": "a" * 40}}) if key.endswith(".json") else "")
    (root / "bin/apogee").chmod(0o755)
    (root / "bin/install").chmod(0o755)


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.home = home = Path(scratch.name).resolve()
        self.root = home / "My Apogee"
        self.config = home / "config"
        self.state = home / "state"
        self.data = home / "data"
        self.profile = self.config / "apogee"
        self.launcher = home / "bin/apogee"
        self.config.mkdir()
        self.launcher.parent.mkdir()
        make_checkout(self.root)
        scopes = contextlib.ExitStack()
        self.addCleanup(scopes.close)
        scopes.enter_context(
            patch.multiple(
                recovery,
                ROOT=self.root,
                STATE=self.state,
                CONFIG=self.config,
                LAUNCHER=self.launcher,
                PROFILE=self.profile,
                DATA=self.data,
            )
        )
        scopes.enter_context(patch.multiple(updates, ROOT=self.root, DATA=self.data))
        scopes.enter_context(patch.object(env, "STATE", self.state))
        self.stdout = scopes.enter_context(contextlib.redirect_stdout(io.StringIO()))

    def install(self):
        self.profile.symlink_to(self.root)
        self.launcher.symlink_to(self.root / "bin/apogee")
        env.save(env.preset("minimal"))

    def test_before_install_reverses_partial_installation(self):
        ident = recovery.snapshot()
        self.install()
        (self.state / "shell.sh").write_text("# mock")
        (self.state / "log").write_text("preserve")
        recovery.restore(ident)
        self.assertFalse(os.path.lexists(self.profile))
        self.assertFalse(os.path.lexists(self.launcher))
        self.assertFalse((self.state / "shell.sh").exists())
        self.assertEqual((self.state / "log").read_text(), "preserve")

    def test_named_manual_rollback_and_rescue(self):
        self.install()
        local = self.root / "local.lua"
        local.write_text("return {}")
        orbit = self.state / "orbit.json"
        orbit.write_text('{"default": "nvim"}')
        recovery.main(["backup", "before-demo"])
        (ident,) = recovery.list_backups("apogee")
        self.assertTrue(ident.endswith("before-demo"))
        manifest = self.state / "backups" / ident / "snapshot.json"
        self.assertEqual(manifest.stat().st_mode & 0o077, 0)
        local.write_text("return { ai = true }")
        orbit.write_text("{}")
        env.save(env.preset("full"))
        recovery.main(["rollback", ident, "--dry-run"])
        self.assertEqual(orbit.read_text(), "{}")
        self.assertEqual(len(recovery.list_backups()), 1)
        with patch("sys.stdin.isatty", return_value=False), self.assertRaises(Error):
            recovery.main(["rollback", ident])
        recovery.main(["rollback", ident, "--yes"])
        self.assertEqual(json.loads(orbit.read_text())["default"], "nvim")
        self.assertEqual(local.read_text(), "return {}")
        self.assertEqual(env.load()["enabled"], [])
        self.assertEqual(len(recovery.list_backups()), 2)
        recovery.restore(recovery.list_backups()[0])
        self.assertEqual(orbit.read_text(), "{}")
        self.assertIn("ai", local.read_text())

    def test_conflicting_launcher_and_corrupt_snapshots(self):
        ident = recovery.snapshot()
        self.launcher.write_text("external")
        with self.assertRaises(Error):
            recovery.restore(ident)
        self.assertEqual(self.launcher.read_text(), "external")
        for bad in ["../escape", "/tmp", "."]:
            with self.assertRaises(Error):
                recovery.restore(bad)
        with self.assertRaises(Error):
            recovery.backup_profile("..")

    def test_failed_install_keeps_late_conflict_and_reverts_other_changes(self):
        ident = recovery.snapshot()
        self.profile.symlink_to(self.root)
        env.save(env.preset("minimal"))
        self.launcher.write_text("other tool")
        local = self.root / "local.lua"
        local.write_text("return {}")
        with contextlib.redirect_stderr(io.StringIO()):
            recovery.restore(ident, partial=True)
        self.assertFalse(os.path.lexists(self.profile))
        self.assertFalse((self.state / "preferences.json").exists())
        self.assertEqual(self.launcher.read_text(), "other tool")
        self.assertEqual(local.read_text(), "return {}")

    def test_no_foreign_link_replacement(self):
        ident = recovery.snapshot()
        self.profile.symlink_to(self.home / "elsewhere")
        with self.assertRaises(Error):
            recovery.restore(ident)
        self.assertEqual(self.profile.resolve(), self.home / "elsewhere")

    def test_symlink_profile_keeps_target(self):
        alt = self.config / "alt"
        original = self.home / "upstream"
        original.mkdir()
        (original / "init.lua").write_text("old")
        alt.symlink_to("../upstream")
        ident = recovery.backup_profile("alt")
        (original / "init.lua").write_text("new")
        recovery.restore_profile("alt", ident)
        self.assertEqual(os.readlink(alt), "../upstream")
        self.assertEqual((original / "init.lua").read_text(), "new")

    def test_unusable_snapshot_entry_point_preserves_current_profile(self):
        alt = self.config / "alt"
        target = self.home / "outside"
        target.mkdir()
        (target / "init.lua").write_text("original")
        alt.symlink_to(target)
        linked = recovery.backup_profile("alt")
        alt.rename(self.home / "link")
        alt.mkdir()
        init = alt / "init.lua"
        init.symlink_to(target / "init.lua")
        tree = recovery.backup_profile("alt")
        target.rename(self.home / "moved")
        init.rename(self.home / "moved-link")
        init.write_text("working")
        for ident in (linked, tree):
            with self.assertRaises(Error):
                recovery.restore_profile("alt", ident)
            self.assertEqual(init.read_text(), "working")

    def test_profile_directory_recovered_with_local_symlink(self):
        alt = self.config / "alt"
        alt.mkdir()
        (alt / "init.lua").write_text("a")
        (alt / "local.lua").symlink_to("init.lua")
        ident = recovery.backup_profile("alt")
        (alt / "init.lua").write_text("b")
        with self.assertRaises(Error):
            recovery.restore_profile("nvim", ident)
        recovery.restore_profile("alt", ident)
        self.assertEqual((alt / "init.lua").read_text(), "a")
        self.assertTrue((alt / "local.lua").is_symlink())
        self.assertEqual(next(self.config.glob(".alt-previous-*/init.lua")).read_text(), "b")

    def test_dry_run_and_no_source(self):
        recovery.main(["backup", "--dry-run"])
        self.assertFalse(self.state.exists())
        with self.assertRaises(Error):
            updates.main(["update", "--check"])
        self.assertFalse(self.data.exists())
        for url in ["--help", "file:///tmp", "ext::foo", "https://user@example.invalid/repo"]:
            with self.assertRaises(Error):
                updates._source(url)

    def test_preview_only_source_does_not_upgrade_stable(self):
        source = "git@github.com:example/ApogeeNvim.git"
        self.assertEqual(updates._source(source), source)
        tag_id, commit = "1" * 40, "2" * 40
        refs = f"{tag_id}\trefs/tags/v0.1.0\n{commit}\trefs/tags/v0.1.0^{{}}"
        with patch.object(updates, "_git", return_value=refs):
            args = ["update", "--source", source]
            self.assertEqual(updates.main([*args, "--check"]), 0)
            self.assertIn("No stable releases yet. Latest preview is v0.1.0", self.stdout.getvalue())
            self.assertIn("--channel preview --check", self.stdout.getvalue())
            with self.assertRaisesRegex(Error, "No stable releases"):
                updates.main([*args, "--yes"])
            self.assertEqual(updates._target(source, "preview", ""), ("v0.1.0", commit))
            self.assertEqual(updates._target(source, "pinned", "v0.1.0"), ("v0.1.0", commit))
        self.assertFalse(self.state.exists())
        self.assertFalse(self.data.exists())

    def test_channels_and_annotated_tags(self):
        def sha(i):
            return str(i) * 40

        refs = [
            "HEAD",
            "refs/tags/v1.2.0",
            "refs/tags/v1.10.0",
            "refs/tags/v1.10.0^{}",
            "refs/tags/v2.0.0-rc.2",
            "refs/tags/v2.0.0-rc.10",
            "refs/tags/bad",
        ]
        output = "\n".join(sha(i) + "\t" + ref for i, ref in enumerate(refs))
        with patch.object(updates, "_git", return_value=output):
            for channel, tag, expected in [
                ("stable", "", 3),
                ("preview", "", 5),
                ("development", "", 0),
                ("pinned", "v1.2.0", 1),
                ("pinned", sha(9), 9),
            ]:
                self.assertEqual(updates._target("source", channel, tag)[1], sha(expected))
            with self.assertRaises(Error):
                updates._target("source", "pinned", "v3.0.0")

    def test_upgrade_then_rollback(self):
        self.install()
        (self.root / "local.lua").write_text("return {}")
        sha = "a" * 40

        def fake_git(cwd, action, *args, **kwargs):
            if action == "ls-remote":
                return sha + "\trefs/tags/v1.2.3"
            if action == "rev-parse" and "FETCH_HEAD^{commit}" in args:
                return sha
            if action == "checkout":
                make_checkout(cwd)
            return ""

        args = ["upgrade", "--version", "v1.2.3", "--source", str(self.root)]
        with patch.object(updates, "_git", side_effect=fake_git):
            updates.main([*args, "--check"])
            self.assertFalse(self.data.exists())
            updates.main([*args, "--yes"])
        new = self.profile.resolve()
        self.assertNotEqual(new, self.root)
        self.assertEqual(self.launcher.resolve(), new / "bin/apogee")
        self.assertEqual(env.load()["channel"], "pinned")
        self.assertEqual((new / "local.lua").read_text(), "return {}")
        self.assertEqual(json.loads((self.state / "installation.json").read_text())["root"], str(new))
        with patch.object(recovery, "ROOT", new):
            recovery.restore(recovery.list_backups("apogee")[0])
        self.assertEqual(self.profile.resolve(), self.root.resolve())
        self.assertEqual(self.launcher.resolve(), (self.root / "bin/apogee").resolve())
        self.assertEqual(env.load()["channel"], "stable")
        self.assertTrue(new.exists())

    def test_upgrade_rejects_an_incomplete_orbit_bundle(self):
        sha = "b" * 40

        def fake_git(cwd, action, *args):
            if action == "rev-parse":
                return sha
            if action == "checkout":
                make_checkout(cwd)
                (cwd / "lib/manager/orbit_host.py").touch()
            return ""

        with patch.object(updates, "_git", side_effect=fake_git), self.assertRaisesRegex(Error, "Orbit"):
            updates._stage("source", sha)
        self.assertFalse(self.profile.exists())

    def test_failed_second_link_reverts_first_link_and_state(self):
        self.install()
        release = self.data / "apogee/releases/demo"
        make_checkout(release)
        original = recovery._put

        def fail_on_launcher(path, value):
            if path == self.launcher:
                raise OSError("simulated failure")
            original(path, value)

        with patch.object(recovery, "_put", side_effect=fail_on_launcher), self.assertRaises(OSError):
            recovery.activate_release(release, env.preset("full"))
        self.assertEqual(self.profile.resolve(), self.root.resolve())
        self.assertEqual(env.load()["enabled"], [])
        self.assertFalse((self.state / "installation.json").exists())

    def test_reject_unverified_release_before_checkout(self):
        sha = "a" * 40

        def git(cwd, cmd, *args):
            if cmd == "rev-parse":
                return sha
            if cmd == "cat-file":
                return "tag"
            if cmd == "verify-tag":
                raise Error("Not trusted")
            self.assertNotEqual(cmd, "checkout")
            return ""

        with patch.object(updates, "_git", side_effect=git), self.assertRaisesRegex(Error, "Not trusted"):
            updates._stage("source", sha, "v1.0.0", True)
        self.assertFalse(self.profile.exists())

    def test_snapshot_records_checked_before_writes(self):
        self.install()
        saved = recovery._capture()
        invalid = {
            "shell.sh": "# unrecognized shell helper",
            "preferences.json": json.dumps({"enabled": ["unknown"]}),
            "installation.json": json.dumps({"mode": "other"}),
            "orbit.json": json.dumps(
                {"profiles": {"trial": {"kind": "clone", "executable": "/unavailable"}}}
            ),
        }
        for name, item in invalid.items():
            with self.subTest(name=name), patch.object(recovery, "_put") as put:
                record = dict(saved, state={**saved["state"], name: item})
                with self.assertRaises(Error):
                    recovery._apply(record, saved)
                put.assert_not_called()

    def test_snapshot_directory_excludes_other_writers(self):
        self.state.mkdir(exist_ok=True)
        self.state.chmod(0o777)
        with self.assertRaises(Error):
            recovery.snapshot("test")
        self.assertFalse((self.state / "backups").exists())
