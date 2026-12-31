"""Exercise the shipped entry point with fake editors, Git and disposable XDG roots."""

import contextlib
import fcntl
import json
import os
import pty
import select
import shutil
import struct
import subprocess
import tempfile
import termios
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "bin" / "apogee"


class OrbitTests(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory(prefix="Orbit tests ")
        self.addCleanup(home.cleanup)
        self.home = Path(home.name)
        self.config = self.home / "cfg"
        self.state = self.home / "state"
        self.tools = self.home / "bin"
        self.tools.mkdir()
        self.env = {
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.config),
            "XDG_STATE_HOME": str(self.state),
            "XDG_DATA_HOME": str(self.home / "data"),
            "XDG_CACHE_HOME": str(self.home / "cache"),
            "TERM": "xterm-256color",
            "LANG": "en_US.UTF-8",
            "PATH": str(self.tools) + ":" + os.environ["PATH"],
        }
        self.editor = self.tools / "nvim"
        self.editor.write_text("""#!/bin/sh
printf '%s\\n' "${NVIM_APPNAME-unset}" "${APOGEE_ORBIT_PROFILE-unset}" "$@"
""")
        self.editor.chmod(0o755)
        self.profile("apogee")
        self.profile("minimal")
        self.profile("nvim")

    def profile(self, name):
        folder = self.config / name
        folder.mkdir(parents=True)
        (folder / "init.lua").write_text("error('do not source for discovery')")
        return folder

    def cli(self, *args, ok=True, cwd=None):
        result = subprocess.run(
            [str(CLI), "orbit", *args],
            cwd=cwd or self.home,
            env=self.env,
            check=False,
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            timeout=8,
        )
        self.assertNotIn("Traceback", result.stderr)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, args)
        return result.stdout.strip()

    def test_discovery_and_dry_run_are_read_only(self):
        self.profile("two words")
        self.profile("$(echo)")
        self.profile(".hidden")
        self.assertEqual(self.cli(), self.cli("list"))
        records = json.loads(self.cli("list", "--json"))
        self.assertEqual([x["name"] for x in records], ["nvim", "apogee", "minimal"])
        self.assertTrue(records[0]["default"])
        self.assertFalse(records[2]["managed"])
        self.assertIn("LazyVim/starter", self.cli("catalogue"))
        self.assertIn("LazyVim/starter", self.cli("install", "lazyvim", "--dry-run"))
        self.assertIn("Dry run", self.cli("clone", "minimal", "trial", "--dry-run"))
        self.assertFalse(self.state.exists())
        self.assertFalse((self.config / "trial").exists())

    def test_environment_and_argument_boundaries(self):
        self.env.update(NVIM_APPNAME="parent", APOGEE_ORBIT_PROFILE="parent")
        self.assertEqual(self.cli("launch", "nvim", "."), "unset\nunset\n.")
        self.assertEqual(
            self.cli("launch", "minimal", "--headless", "a b", "$(touch nope)"),
            "minimal\nunset\n--headless\na b\n$(touch nope)",
        )
        self.assertFalse((self.home / "nope").exists())
        self.assertEqual(self.cli("clean", "one two"), "unset\nunset\n--clean\none two")
        self.assertEqual(self.cli("launch", "@default", "+8"), "parent\nparent\n+8")
        recent = json.loads(self.cli("list", "--json"))
        self.assertTrue(next(item for item in recent if item["name"] == "minimal")["last_used"])

    def test_default_and_project(self):
        subdir = self.home / "folder" / "project"
        subdir.mkdir(parents=True)
        self.assertEqual(self.cli("default", "apogee"), "apogee")
        self.assertEqual(self.cli("default"), "apogee")
        self.cli("project", "minimal", cwd=subdir.parent)
        self.assertEqual(self.cli("launch", "@default", cwd=subdir), "minimal\nunset")
        self.assertEqual(self.cli("launch", "@default"), "apogee\nunset")
        self.cli("forget", cwd=subdir.parent)
        self.assertEqual(self.cli("launch", "@default", cwd=subdir), "apogee\nunset")
        self.cli("default", "nvim")
        self.cli("default", "unknown", ok=False)
        self.assertEqual(self.cli("default"), "nvim")
        self.assertEqual(list(subdir.parent.iterdir()), [subdir])

    def test_custom_executable(self):
        (self.tools / "lvim").symlink_to(self.editor)
        self.cli("register", "lunar", "lvim")
        self.assertEqual(self.cli("launch", "lunar", "src/file"), "lunar\nunset\nsrc/file")
        self.cli("unregister", "lunar")
        self.cli("launch", "lunar", ok=False)
        self.cli("register", "bad", "nvim +qa", ok=False)
        self.cli("register", "bad", str(CLI), ok=False)
        self.cli("register", "nvim", "lvim", ok=False)

    def test_clone_omits_private_files_and_links(self):
        src = self.config / "apogee"
        (src / ".git").mkdir()
        (src / "local.lua").write_text("return {}")
        (src / "lua").mkdir()
        (src / "lua" / "file.lua").write_text("return {}")
        (src / "lua" / "link.lua").symlink_to(src / "local.lua")
        self.cli("clone", "apogee", "lab", ok=False)
        self.cli("clone", "apogee", "lab", "--yes")
        self.assertEqual(self.cli("launch", "lab"), "lab\nlab")
        copied = self.config / "lab"
        self.assertEqual(sorted(p.name for p in copied.iterdir()), ["init.lua", "lua"])
        self.assertEqual([p.name for p in (copied / "lua").iterdir()], ["file.lua"])
        self.cli("clone", "apogee", "lab", "--yes", ok=False)
        self.assertTrue((src / ".git").exists())

    def test_clone_preserves_environment_selection_and_resets_opt_ins(self):
        settings = self.state / "apogee" / "manager" / "preferences.json"
        settings.parent.mkdir(parents=True)
        settings.write_text(json.dumps({"enabled": ["python"], "ai": True, "install_mode": "default"}))
        self.cli("clone", "apogee", "trial", "--yes")
        copy = json.loads((self.state / "trial" / "manager" / "preferences.json").read_text())
        self.assertEqual(copy["enabled"], ["python"])
        self.assertFalse(copy["ai"])
        self.assertEqual(copy["install_mode"], "side-by-side")
        self.assertTrue(json.loads(settings.read_text())["ai"])

    def test_no_existing_profile_resources_are_overwritten(self):
        (self.config / "dangling").symlink_to(self.home / "absent")
        (self.home / "data" / "used").mkdir(parents=True)
        for target in ["../outside", "Nvim", "minimal", "dangling", "used", ".hidden"]:
            self.cli("clone", "apogee", target, "--yes", ok=False)
        self.assertTrue((self.config / "dangling").is_symlink())
        self.assertFalse((self.config / "used").exists())

    def test_install_template_uses_only_catalogue_and_disallows_symlinks(self):
        git = self.tools / "git"
        git.write_text("""#!/bin/sh
[ "$GIT_ALLOW_PROTOCOL" = https ] || exit 2
if [ "$3" = rev-parse ]; then echo aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa; exit; fi
for destination do :; done
mkdir -p "$destination/.git" || exit 1
printf '%s\\n' '-- fake starter' > "$destination/init.lua"
if [ -n "$LINK" ]; then ln -s / "$destination/bad"; fi
""")
        git.chmod(0o755)
        self.cli("install", "unknown", "--yes", ok=False)
        self.cli("install", "kickstart", "--yes")
        db = json.loads((self.state / "apogee/manager/orbit.json").read_text())
        self.assertEqual(db["profiles"]["kickstart"]["commit"], "a" * 40)
        self.assertFalse((self.config / "kickstart" / ".git").exists())
        self.assertEqual(self.cli("launch", "kickstart"), "kickstart\nunset")
        self.env["LINK"] = "1"
        self.cli("install", "lazyvim", "--yes", ok=False)
        self.assertFalse((self.config / "lazyvim").exists())

    def test_reversible_removal_uses_apogee_state_and_restores_clone_identity(self):
        self.assertEqual(self.cli("--version"), "Orbit " + (ROOT / "vendor/orbit/VERSION").read_text().strip())
        for name in ("nvim", "apogee", "minimal"):
            self.cli("remove", name, "--yes", ok=False)
        self.cli("clone", "apogee", "lab", "--yes")
        init = self.config / "lab" / "init.lua"
        backup = self.cli("backup", "lab", "--yes").splitlines()[-1]
        self.cli("restore", "lab", backup, "--yes")
        self.cli("default", "lab")
        self.cli("project", "lab")
        keep = self.state / "lab" / "session"
        keep.parent.mkdir()
        keep.write_text("my session")
        self.assertIn("Dry run", self.cli("remove", "lab", "--dry-run"))
        self.assertTrue(init.is_file())
        self.assertIn("apogee orbit recover", self.cli("remove", "lab", "--yes"))
        ident, name = self.cli("removed").split()
        self.assertEqual(name, "lab")
        self.assertFalse(init.exists())
        self.assertEqual(self.cli("default"), "nvim")
        self.cli("restore", "lab", backup, "--yes", ok=False)
        self.cli("recover", ident, "--yes")
        self.assertEqual(self.cli("launch", "@default").splitlines(), ["lab", "lab"])
        self.assertTrue(init.is_file())
        self.assertEqual(keep.read_text(), "my session")
        self.assertFalse((self.state / "orbit-nvim").exists())
        self.assertEqual(self.cli("removed"), "")

    def test_rollback_keeps_recovery_records_in_sync_with_profile_directories(self):
        # Simulate the two links created by a side-by-side installation.
        (self.config / "apogee").rename(self.home / "before")
        (self.config / "apogee").symlink_to(ROOT)
        self.cli("clone", "minimal", "lab", "--yes")
        snapshot = self.cli("backup", "apogee", "--yes").splitlines()[-1]
        self.cli("remove", "lab", "--yes")
        ident, name = self.cli("removed").split()
        self.cli("restore", "apogee", snapshot, "--yes")
        self.assertEqual(self.cli("removed").split(), [ident, name])
        self.cli("recover", ident, "--yes")
        self.assertTrue((self.config / "lab/init.lua").is_file())

    def test_protect_non_profile_config_folders(self):
        folder = self.config / "not-nvim"
        folder.mkdir()
        self.cli("register", "not-nvim", "nvim")
        self.cli("backup", "not-nvim", "--yes", ok=False)
        self.assertFalse((self.state / "apogee" / "manager" / "backups").exists())

    def test_backup_restore_with_confirmation(self):
        init = self.config / "minimal" / "init.lua"
        original = init.read_text()
        snapshot = self.cli("backup", "minimal", "--yes").splitlines()[-1]
        self.assertEqual(snapshot, self.cli("backups", "minimal"))
        init.write_text("changed")
        self.cli("restore", "minimal", snapshot, "--dry-run")
        self.cli("restore", "minimal", snapshot, ok=False)
        self.assertEqual(init.read_text(), "changed")
        self.cli("restore", "minimal", snapshot, "--yes")
        self.assertEqual(init.read_text(), original)
        self.cli("restore", "nvim", snapshot, "--yes", ok=False)


@contextlib.contextmanager
def terminal(cmd, env, action="orbit", *, columns=80, rows=24):
    """The menu needs a controlling terminal for raw input, size and escape sequences."""
    pid, fd = pty.fork()
    if not pid:
        try:
            fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", rows, columns, 0, 0))
            os.execve(str(CLI), [str(CLI), action, *cmd], env)
        finally:
            os._exit(127)

    def wait_for(text):
        data = b""
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and text not in data:
            if not select.select([fd], [], [], 0.1)[0]:
                continue
            try:
                piece = os.read(fd, 8192)
            except OSError:
                break
            if not piece:
                break
            data += piece
        if text not in data:
            raise AssertionError(f"Missing {text!r} in {data[-600:]!r}")

    try:
        yield fd, wait_for
    finally:
        os.close(fd)
        os.waitpid(pid, 0)


class PickerTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("zsh"), "interactive menu requires Zsh")
    def test_workspace_inline_menu(self):
        with tempfile.TemporaryDirectory(prefix="inline terminal ") as home:
            env = {"HOME": home, "PATH": os.environ["PATH"], "LANG": "en_US.UTF-8",
                   "TERM": "xterm-256color", "NO_COLOR": "1"}
            with terminal(["--inline"], env, action="menu") as (fd, seen):
                version = (ROOT / "VERSION").read_text().strip()
                seen(f" v{version} ─╮".encode())
                os.write(fd, b"j")
                seen("❯ Orbit".encode())
                os.write(fd, b"q")
                seen(b"\x1b[?25h")
            self.assertFalse((Path(home) / ".config/apogee").exists())

    @unittest.skipUnless(shutil.which("zsh"), "interactive menu requires Zsh")
    def test_workspace_version_fits_on_resize(self):
        with tempfile.TemporaryDirectory(prefix="workspace ") as home:
            env = {"HOME": home, "PATH": os.environ["PATH"], "LANG": "en_US.UTF-8",
                   "TERM": "xterm-256color", "APOGEE_THEME": "mono"}
            version = "v" + (ROOT / "VERSION").read_text().strip()
            with terminal([], env, action="menu", columns=80) as (fd, seen):
                for columns in (80, 32, 26, 60):
                    if columns != 80:
                        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 24, columns, 0, 0))
                    width = min(columns - 6, 70)
                    title = "Workspace" if len(version) + 15 <= width else "Menu"
                    bars = "─" * (width - len(title) - len(version) - 6)
                    seen(f"╭─ {title} {bars} {version} ─╮".encode())
                os.write(fd, b"q")
                seen(b"\x1b[?25h")

    @unittest.skipUnless(shutil.which("zsh"), "interactive picker requires Zsh")
    def test_picker(self):
        with tempfile.TemporaryDirectory(prefix="orbit") as home:
            editor = Path(home) / "nvim"
            editor.write_text("""#!/bin/sh
printf 'Launched %s with %s\\n' "$NVIM_APPNAME" "$1"
""")
            editor.chmod(0o755)
            env = {
                "HOME": home,
                "PATH": home + ":" + os.environ["PATH"],
                "LANG": "en_US.UTF-8",
                "TERM": "xterm-256color",
            }
            profile = Path(home) / ".config" / "astro"
            profile.mkdir(parents=True)
            (profile / "init.lua").touch()
            with terminal(["pick", "file with spaces"], env) as (fd, seen):
                seen(b"Profiles")
                os.write(fd, b"i")
                seen(b"Catalogue")
                os.write(fd, b"q")
                seen(b"Profiles")
                os.write(fd, b"/astro")
                seen(b"1 choice")
                os.write(fd, b"\r")
                seen(b"Launched astro with file with spaces")

    @unittest.skipUnless(shutil.which("zsh"), "interactive picker requires Zsh")
    def test_wide_profile_preview_and_compact_resize(self):
        with tempfile.TemporaryDirectory(prefix="orbit split ") as home:
            env = {
                "HOME": home,
                "PATH": os.environ["PATH"],
                "LANG": "en_US.UTF-8",
                "TERM": "xterm-256color",
                "NO_COLOR": "1",
            }
            root = Path(home)
            profile = root / ".config" / "astro"
            profile.mkdir(parents=True)
            (profile / "init.lua").write_text("error('preview must never execute a profile')")
            for folder in ("lazy/first", "lazy/second", "mason/packages/gopls"):
                (root / ".local/share/astro" / folder).mkdir(parents=True)

            with terminal([], env, columns=100, rows=14) as (fd, seen):
                seen("│  Original  ·  Default".encode())
                os.write(fd, b"j")
                seen("│  Mason tools   1".encode())
                # Height alone can force the compact layout, even on a wide display.
                fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 13, 100, 0, 0))
                seen("discovered  ·  2 plugins  ·  1 tool".encode())
                os.write(fd, b"/astr")
                seen(b"1 choice")
                fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 120, 0, 0))
                seen("│  Plugins       2".encode())
                os.write(fd, b"z")
                seen(b"No matches")
                os.write(fd, b"\x7f")
                seen("│  astro".encode())
                os.write(fd, b"\x1b")
                seen("│  Original  ·  Default".encode())
                os.write(fd, b"q")
            self.assertFalse((root / ".local/state").exists())

    @unittest.skipUnless(shutil.which("zsh"), "interactive picker requires Zsh")
    def test_wide_catalogue_navigation_and_narrow_preview(self):
        with tempfile.TemporaryDirectory(prefix="orbit catalogue ") as home:
            env = {
                "HOME": home,
                "PATH": os.environ["PATH"],
                "LANG": "en_US.UTF-8",
                "TERM": "xterm-256color",
                "NO_COLOR": "1",
            }
            with terminal([], env, columns=120) as (fd, seen):
                seen(b"Profiles")
                os.write(fd, b"i")
                seen("│  github.com/AstroNvim/template".encode())
                os.write(fd, b"\x1b[B")
                seen("│  github.com/nvim-lua/kickstart.nvim".encode())
                fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
                seen("│ github.com/nvim-lua/kickstart.nvim".encode())
                os.write(fd, b"q")
                seen(b"Profiles")
                os.write(fd, b"q")
            self.assertFalse((Path(home) / ".config").exists())

    @unittest.skipUnless(shutil.which("zsh"), "setup menu requires Zsh")
    def test_custom_setup_review(self):
        with tempfile.TemporaryDirectory(prefix="setup terminal ") as home:
            env = {
                "HOME": home,
                "PATH": os.environ["PATH"],
                "LANG": "en_US.UTF-8",
                "TERM": "xterm-256color",
                "NO_COLOR": "1",
            }
            # Give every host the same optional tools screen, even if fd is installed.
            tools = Path(home) / "bin"
            tools.mkdir()
            for tool in ("zsh", "python3", "dirname", "stty"):
                (tools / tool).symlink_to(shutil.which(tool))
            env["PATH"] = str(tools)
            with terminal(["--dependencies", "manual"], env, "install") as (fd, seen):
                seen(b"Install ApogeeNvim")
                os.write(fd, b"jjj\r")
                seen(b"Choose what to install")
                os.write(fd, b"q")
                seen(b"Install ApogeeNvim")
                os.write(fd, b"\r")
                seen(b"Choose what to install")
                os.write(fd, b"njj ")
                seen(b"1 chosen")
                os.write(fd, b"\r")
                seen(b"Launch preference")
                os.write(fd, b"\r")
                seen(b"Optional tools")
                os.write(fd, b"q")
            self.assertFalse((Path(home) / ".config").exists())
            self.assertFalse((Path(home) / ".local").exists())
            with terminal(["--dependencies", "manual"], env, "install") as (fd, seen):
                seen(b"Install ApogeeNvim")
                os.write(fd, b"jjj\r")
                seen(b"Choose what to install")
                os.write(fd, b"njj ")
                seen(b"1 chosen")
                os.write(fd, b"\r")
                seen(b"Launch preference")
                os.write(fd, b"\r")
                seen(b"Optional tools")
                os.write(fd, b"jj ")
                seen(b"2 chosen")
                os.write(fd, b"\r")
                seen(b"Apply this plan?")
                os.write(fd, b"y\r")
                seen(b"Profile linked at")
            prefs = Path(home) / ".local/state/apogee/manager/preferences.json"
            self.assertEqual(json.loads(prefs.read_text())["enabled"], ["python"])
