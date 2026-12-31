"""ApogeeNvim management entry point. Opening files bypasses Python."""

import os
import sys
from pathlib import Path

if sys.version_info < (3, 9):  # noqa: UP036 - diagnose unsupported system interpreters
    sys.exit("ApogeeNvim management requires Python 3.9 or later.")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, Error, locked

HELP = """ApogeeNvim · isolated Neovim profiles

  apogee [files...]           Open the editor. Use -- before a reserved filename.
  apogee menu [--inline]      Browse actions here or on a full screen
  apogee install              Set up or customize this checkout
  apogee doctor               Inspect links, prerequisites and tools
  apogee repair               Recreate missing links without replacing files
  apogee env list             Show development environments
  apogee export FILE          Export portable preferences to a new TOML file
  apogee orbit                Choose a Neovim profile
  apogee shell                Show opt-in shell integration for default switching
  apogee backup               Save a configuration snapshot
  apogee rollback             List or restore saved snapshots
  apogee update --check       Look for releases on demand
  apogee upgrade              Select and apply an update channel
  apogee uninstall            Disconnect managed links and keep your data
  apogee version              Show the manager version

Append --help to a management command for details.
"""


def terminal(name, *args):
    import shutil

    exe = shutil.which("zsh")
    if not exe or not sys.stdin.isatty() or not sys.stdout.isatty():
        raise Error(
            "This menu needs Zsh and a terminal. Try apogee help for scripted commands."
        )
    os.execv(exe, [exe, "-f", str(ROOT / "lib" / "terminal" / (name + ".zsh")), *args])


def dispatch(cmd, args):
    if cmd in ("help", "--help", "-h"):
        print(HELP)
    elif cmd == "menu":
        if args and args != ["--inline"]:
            print("Usage: apogee menu [--inline]")
            return int(args not in (["--help"], ["-h"]))
        terminal("menu", "inline" if args else "full")
    elif cmd == "orbit":
        import orbit

        writes = {
            "default",
            "register",
            "unregister",
            "project",
            "forget",
            "backup",
            "restore",
            "install",
            "clone",
        }
        if args and args[0] in writes and args != ["default"] and not preview(args):
            with locked():
                return orbit.main(args)
        return orbit.main(args)
    elif cmd in ("env", "export"):
        import environments

        if cmd == "export":
            if len(args) != 1 or args[0].startswith("-"):
                print("Usage: apogee export NEW_FILE.toml")
                return int(args != ["--help"])
            environments.export_profile(Path(args[0]).expanduser())
            print("Wrote portable preferences to", args[0])
        elif args and args[0] in ("add", "remove") and not preview(args):
            import recovery

            def checkpoint():
                print("Recovery point:", recovery.snapshot("before-env"))

            with locked():
                return environments.main(args, before_save=checkpoint)
        else:
            return environments.main(args)
    elif cmd in ("backup", "rollback", "update", "upgrade"):
        from contextlib import nullcontext

        if cmd in ("backup", "rollback"):
            import recovery as module
        else:
            import updates as module
        readonly = preview(args) or "--check" in args or "--list" in args
        with nullcontext() if readonly else locked():
            return module.main([cmd, *args])
    elif cmd in ("install", "doctor", "repair", "uninstall", "shell"):
        import installer

        return installer.main(cmd, args)
    else:
        raise Error("Unknown action. Run apogee help.")


def preview(args):
    return any(arg in args for arg in ("--dry-run", "--help", "-h"))


if __name__ == "__main__":
    try:
        sys.exit(dispatch(sys.argv[1], sys.argv[2:]) or 0)
    except (Error, OSError, ValueError) as exc:
        sys.exit(f"ApogeeNvim: {exc}")
    except (KeyboardInterrupt, EOFError):
        sys.exit("ApogeeNvim: cancelled.")
