"""Offline manager and Lua bridge checks, with no dependency installations."""

import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib" / "manager"))
import dependencies
import environments as env
import portable
from common import Error


class EnvironmentTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.home = Path(work.name)
        self.state = self.home / "state" / "apogee" / "manager"
        patches = [
            patch.object(env, "STATE", self.state),
            patch.object(env, "DATA", self.home / "data"),
            contextlib.redirect_stdout(io.StringIO()),
        ]
        for context in patches:
            context.__enter__()
            self.addCleanup(context.__exit__, None, None, None)

    def test_presets(self):
        self.assertEqual(env.load(), env.preset("legacy"))
        self.assertEqual(env.preset("minimal")["enabled"], [])
        self.assertEqual(env.preset("full")["enabled"], list(env.ENVIRONMENTS))
        with patch.object(env.shutil, "which", side_effect=lambda name: name in ("go", "cargo")):
            self.assertEqual(env.preset("recommended")["enabled"], ["lua", "go"])
        self.assertNotIn("java", env.load()["enabled"])
        for name in ("full", "minimal", "legacy", "recommended"):
            self.assertFalse(env.preset(name)["ai"])

    def test_optional_packages_and_alternative_executables(self):
        with patch.object(dependencies, "manager", return_value="apt-get"), patch.object(
            dependencies.shutil, "which", side_effect=lambda tool: tool in ("fdfind", "convert", "pdflatex")
        ):
            items = dependencies.extra_needs(["fd", "latex", "pdf", "mermaid"])
            self.assertEqual([item.tool for item in items], ["gs", "mmdc"])
            self.assertEqual(items[0].command[-1], "ghostscript")
            self.assertFalse(items[1].command)
            self.assertFalse(any(item.required for item in items))
        for manager, expected in zip(dependencies.MANAGERS, ("fd", "fd-find", "fd-find", "fd")):
            self.assertEqual(dependencies.command("fd", manager)[-1], expected)

    def test_optional_preview_dependencies_are_unique(self):
        with patch.object(dependencies, "manager", return_value="brew"), patch.object(
            dependencies.shutil, "which", return_value=None
        ):
            self.assertEqual(dependencies.extra_needs([]), [])
            tools = dependencies.extra_needs(["latex", "pdf", "mermaid", "monitor", "latex"])
            self.assertEqual(
                [item.command[-1] for item in tools],
                ["bottom", "imagemagick", "ghostscript", "tectonic", "mermaid-cli"],
            )

    def test_apt_skips_known_incompatible_neovim(self):
        for version, offer in (
            ("0.10.4-8", False),
            ("1:0.12.1-1", False),
            ("0.13.0-1", True),
            ("1:0.14.0-1", True),
        ):
            output = f"neovim:\n  Installed: (none)\n  Candidate: {version}\n"
            with self.subTest(version=version), patch.object(
                dependencies, "manager", return_value="apt-get"
            ), patch.object(
                dependencies.shutil, "which", return_value=None
            ), patch.object(
                dependencies.subprocess, "run", return_value=Mock(stdout=output, returncode=0)
            ):
                items = dependencies.needs(env.preset("minimal"))
                nvim = next(i for i in items if i.tool == "nvim")
                self.assertTrue(nvim.required)
                self.assertEqual(bool(nvim.command), offer)
                if not offer:
                    self.assertIn("0.13", nvim.reason)
                self.assertTrue(next(i for i in items if i.tool == "rg").command)

    def test_changes_validate_all_names_before_writing(self):
        before = Mock()
        prefs = env.preset("minimal")
        prefs["colorscheme"] = "rose-pine"
        env.save(prefs)
        with self.assertRaises(Error):
            env.main(["add", "go", "unknown"], before_save=before)
        env.main(["add", "go", "--dry-run"], before_save=before)
        env.main(["remove", "--dry-run", "go"], before_save=before)
        self.assertEqual(env.load(), prefs)
        before.assert_not_called()
        env.main(["add", "go", "rust"], before_save=before)
        env.main(["add", "go"], before_save=before)
        before.assert_called_once_with()
        self.assertEqual(env.load()["enabled"], ["rust", "go"])
        env.main(["remove", "rust", "go"])
        self.assertEqual(env.load(), prefs)
        self.assertEqual((self.state / "preferences.json").stat().st_mode & 0o077, 0)

    def test_backup_error_blocks_change(self):
        old = env.load()
        before = Mock(side_effect=Error("Snapshot failed"))
        with self.assertRaises(Error):
            env.main(["remove", "go"], before_save=before)
        self.assertEqual(env.load(), old)

    def test_doctor_checks_tools(self):
        with patch.object(env.shutil, "which", return_value=None):
            self.assertEqual(env.main(["doctor", "go"]), 1)
        with patch.object(env.shutil, "which", return_value="/tmp/exe"):
            self.assertEqual(env.main(["doctor", "go"]), 0)
            self.assertEqual(env.main(["doctor", "java"]), 1)

    def test_doctor_ignores_other_profiles_mason_bins(self):
        with patch.object(env.shutil, "which", side_effect=lambda tool, path=None: path is None):
            self.assertEqual(env.main(["doctor", "go"]), 1)

    def test_portable_round_trip(self):
        profile = self.home / "workstation.toml"
        prefs = {
            **env.preset("full"),
            "colorscheme": "catppuccin",
            "ai": True,
            "auto_install": False,
            "orbit": False,
            "retention": 9,
            "channel": "pinned",
            "version": "v0.6.3-rc.1",
        }
        env.save(prefs)
        env.export_profile(profile)
        self.assertNotIn(str(self.home), profile.read_text())
        with self.assertRaises(Error):
            env.export_profile(profile)
        self.assertEqual(env.import_profile(profile), prefs)
        with patch.object(portable, "tomllib", None):
            self.assertEqual(env.import_profile(profile), prefs)
        profile.write_text('[environments]\nenabled = ["go"]\n[features]\ngames = true\n')
        self.assertEqual(env.import_profile(profile)["enabled"], ["go", "games"])
        self.assertEqual(env.load(), prefs)

    def test_import_rejects_unsafe_or_malformed_data(self):
        profile = self.home / "bad.toml"
        for reader in (None, portable.tomllib):
            with patch.object(portable, "tomllib", reader):
                for snippet in (
                    'enabled = ["unknown"]',
                    'enabled = ["go", "go"]',
                    'enabled = ["go"]\nenabled = []',
                    'enabled = []\n[apogee]\ntheme = "../private"',
                    'enabled = []\n[apogee]\nchannel = "pinned"\nversion = "--flag"',
                    'enabled = []\n[features]\nai = "false"',
                    'enabled = []\n[features]\npath = "local.lua"',
                    "enabled = []\n[backup]\nretention = true",
                    'enabled = []\n[arbitrary]\nrun = "example"',
                ):
                    with self.subTest(snippet=snippet), self.assertRaises(Error):
                        profile.write_text("[environments]\n" + snippet)
                        env.import_profile(profile)
        self.assertFalse(self.state.exists())

    def _run_nvim(self, *args, fixture="", **extra):
        paths = {f"XDG_{k.upper()}_HOME": str(self.home / k) for k in ("config", "state", "data", "cache")}
        result = subprocess.run(
            ["nvim", "--headless", "-u", "NONE", "-n", "-i", "NONE", *args],
            env=dict(paths, PATH=os.environ["PATH"], HOME=str(self.home), NVIM_APPNAME="apogee", **extra),
            cwd=ROOT,
            input=fixture,
            capture_output=True,
            check=False,
            text=True,
            timeout=10,
        )
        return result.returncode, result.stdout + result.stderr

    @unittest.skipUnless(shutil.which("nvim"), "Neovim is unavailable")
    def test_bootstrap_requires_the_locked_manager_before_loading(self):
        config = self.home / "config/apogee"
        config.mkdir(parents=True)
        shutil.copyfile(ROOT / "lazy-lock.json", config / "lazy-lock.json")
        rc, out = self._run_nvim(
            "-l",
            "-",
            GIT_DIR="other",
            fixture="""
            local boot = dofile("lua/apogee/bootstrap.lua")
            local target = vim.fn.stdpath("data") .. "/lazy/lazy.nvim"
            local pin = vim.json.decode(table.concat(vim.fn.readfile("lazy-lock.json")))["lazy.nvim"].commit
            local revision = string.rep("0", 40)
            local calls = 0
            vim.system = function(argv, opts)
              assert(argv[1]=="git" and argv[3]=="core.hooksPath=/dev/null")
              assert(opts.clear_env and opts.env.GIT_ALLOW_PROTOCOL=="https" and not opts.env.GIT_DIR)
              calls = calls + 1
              if vim.tbl_contains(argv, "checkout") then assert(argv[#argv] == pin) end
              return {wait=function() return {code=0,stdout=revision} end}
            end
            assert(not pcall(boot.install,target))
            assert(not vim.uv.fs_stat(target) and calls==3)
            revision=pin
            boot.install(target)
            assert(vim.uv.fs_stat(target) and calls==6)
            print("Verified first-run manager pin")
        """,
        )
        self.assertEqual(rc, 0, out)
        self.assertIn("Verified first-run manager pin", out)

    @unittest.skipUnless(shutil.which("nvim"), "Neovim is unavailable")
    def test_private_pins_per_checkout_and_selection(self):
        config = self.home / "config" / "apogee"
        config.mkdir(parents=True)
        pin = (ROOT / "lazy-lock.json").read_bytes()
        (config / "lazy-lock.json").write_bytes(pin)

        def lock():
            rc, out = self._run_nvim(
                "-l",
                "-",
                fixture="""
                vim.opt.rtp:prepend(vim.uv.cwd())
                print(require("apogee.lock").path())
            """,
            )
            self.assertEqual(rc, 0, out)
            return Path(out.strip())

        first = lock()
        self.assertEqual(first.parent.resolve(), (self.state / "locks").resolve())
        self.assertEqual(first.read_bytes(), pin)
        self.assertEqual(first, lock())
        env.save(env.preset("minimal"))
        second = lock()
        self.assertNotEqual(first, second)
        self.assertEqual(second.read_bytes(), pin)
        self.assertFalse(first.samefile(config / "lazy-lock.json"))
        # Even identical pins and environment choices must not collide across checkouts.
        other = self.home / "other"
        config.rename(other)
        config.symlink_to(other, target_is_directory=True)
        self.assertNotEqual(second, lock())
        self.assertEqual((config / "lazy-lock.json").read_bytes(), pin)

    @unittest.skipUnless(shutil.which("nvim"), "Neovim is unavailable")
    def test_offline_provisioning(self):
        config = self.home / "config" / "apogee"
        config.parent.mkdir()
        script = ROOT / "lib" / "provision.lua"
        rc, out = self._run_nvim("-S", str(script))
        self.assertEqual(rc, 2, out)
        config.symlink_to(ROOT, target_is_directory=True)
        fixture = self.home / "setup.lua"
        fixture.write_text("""
            local case = vim.env.TEST_CASE
            package.loaded["lazy.core.config"] = {plugins = {
                AstroNvim = { _ = { installed = case ~= "plugin" } },
                optional = { _ = { cond = false, installed = false } },
            }}
            package.loaded["lazy.core.plugin"] = {has_errors = function() return false end}
            package.loaded["apogee.config"] = {auto_install = case ~= "paused"}
            package.loaded.astrocore = {plugin_opts = function()
                return {ensure_installed={"example", {"skip", condition=function() return false end}}}
            end}
            package.loaded["mason-registry"] = {is_installed=function(name)
                return name == "example" and case ~= "failed" and case ~= "timeout"
            end}
            package.loaded.snacks = { notifier = {get_history = function()
                if case == "error" then return {{level="error"}} end
                return {}
            end}}
            if case == "parsers" or case == "build-failure" then
                vim.fn.executable = function() return 1 end
                package.loaded.astrocore.config={treesitter={ensure_installed={"javascript"}}}
                package.loaded["nvim-treesitter.config"] = { norm_languages = function()
                    return {"javascript", "ecma"}
                end }
                package.loaded["nvim-treesitter.parsers"] = { javascript = {install_info={}}, ecma = {} }
                local built = false
                package.loaded["nvim-treesitter"] = { get_installed = function(which)
                    if which == "queries" then return {"ecma"} end
                    return built and {"javascript"} or {}
                end }
                if case == "parsers" then
                    vim.defer_fn(function() built=true end, 540)
                else
                    vim.api.nvim_echo({{"[nvim-treesitter/install/javascript] error: test"}}, true, {})
                end
            end
            if case == "failed" then
                vim.defer_fn(function()
                    vim.api.nvim_exec_autocmds("User", {pattern="MasonToolsUpdateCompleted"})
                end, 100)
            end
        """)
        for case, code, text in [
            ("plugin", 3, "AstroNvim"),
            ("failed", 4, "could not install"),
            ("timeout", 4, "Timed out"),
            ("paused", 0, "paused"),
            ("ready", 0, "1 Mason tools"),
            ("error", 5, "startup"),
            ("parsers", 0, "Verified 2 Tree-sitter languages"),
            ("build-failure", 6, "Parser build failure"),
        ]:
            with self.subTest(case=case):
                if case == "ready":
                    package = self.home / "data" / "apogee" / "mason" / "packages" / "example"
                    package.mkdir(parents=True)
                    (package / "mason-receipt.json").write_text("{}")
                rc, out = self._run_nvim(
                    "-S", str(fixture), "-S", str(script), TEST_CASE=case, APOGEE_TIMEOUT="1"
                )
                self.assertEqual(rc, code, out)
                self.assertIn(text, out)

    @unittest.skipUnless(shutil.which("nvim"), "Neovim is unavailable")
    def test_lua_uses_managed_data_and_private_overrides(self):
        config = self.home / "config" / "apogee"
        config.mkdir(parents=True)

        def check(script):
            code, out = self._run_nvim(
                "-l",
                "-",
                fixture='vim.opt.rtp:prepend(vim.uv.cwd())\nlocal c=require "apogee.config"\n' + script,
            )
            self.assertEqual(code, 0, out)

        check('assert(not c.managed and c.pack "games" and not c.pack "java")')
        env.save(env.preset("minimal"))
        check("""
            assert(c.managed and not c.pack "games" and not c.pack "lua")
            assert(vim.tbl_isempty(dofile "lua/plugins/funstuff.lua"))
            local opts = {}
            dofile("lua/plugins/managed-tools.lua")[1].opts(nil, opts)
            assert(opts.handlers.gopls == false and opts.handlers.jdtls == false)
        """)
        (self.state / "preferences.json").write_text("malformed")
        check('assert(not c.auto_install and not c.ai and not c.pack "games")')
        env.save({**env.preset("full"), "ai": True, "colorscheme": "catppuccin"})
        check('assert(c.pack "kotlin" and c.pack "sql" and c.pack "java" and c.ai and c.pack "games")')
        (config / "local.lua").write_text(
            'return { colorscheme="rose-pine", ai=false, orbit=false, auto_install=false, skip_packs={"helm"} }'
        )
        check("""
            assert(c.colorscheme == "rose-pine" and not c.ai and not c.auto_install and not c.orbit)
            assert(not c.pack "helm" and c.pack "docker")
        """)


if __name__ == "__main__":
    unittest.main()
