"""Select language packs for this Neovim profile. Never edit the checkout."""

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

import portable
from common import DATA, STATE, Error, atomic_write, read_record

ENVIRONMENTS = {
    "lua": "Lua and Neovim development",
    "python": "Python",
    "rust": "Rust",
    "go": "Go",
    "dotnet": "C# and .NET",
    "cpp": "C and C++",
    "swift": "Swift",
    "web": "Web and GraphQL",
    "devops": "Shell, Docker, Helm and data files",
    "docs": "Markdown and documentation",
    "java": "Java language server",
    "kotlin": "Kotlin language server",
    "sql": "SQL language server",
    "games": "Games and coding puzzles",
}

# Runtimes needed on PATH and representative tools provisioned by Mason.
RUNTIMES = {
    "python": ("python3",),
    "rust": ("cargo", "rustc", "rustfmt"),
    "go": ("go",),
    "dotnet": ("dotnet",),
    "cpp": ("cc",),
    "swift": ("swift", "sourcekit-lsp"),
    "web": ("node", "npm"),
    "docs": ("node", "npm"),
    "devops": ("bash",),
    "java": ("java",),
    "kotlin": ("java",),
}
TOOLS = {
    "lua": ("lua-language-server", "stylua"),
    "python": ("basedpyright", "ruff", "debugpy-adapter", "isort", "black"),
    "rust": ("rust-analyzer", "codelldb", "tombi"),
    "go": ("gopls", "dlv", "goimports"),
    "dotnet": ("csharp-ls", "csharpier"),
    "cpp": ("clangd",),
    "web": ("vtsls", "prettierd"),
    "devops": ("bash-language-server", "shellcheck", "cronstrue", "tombi"),
    "docs": ("marksman", "markdownlint", "prettierd"),
    "java": ("jdtls",),
    "kotlin": ("kotlin-language-server",),
    "sql": ("sqls",),
}

THEMES = ("astrotheme", "rose-pine", "catppuccin")
CHANNELS = ("stable", "preview", "development", "pinned")
DEFAULTS = {
    "ai": False,
    "orbit": True,
    "colorscheme": "astrotheme",
    "auto_install": True,
    "channel": "stable",
    "version": "",
    "install_mode": "side-by-side",
    "dependencies": "assisted",
    "retention": 5,
}


def _available(tool: str) -> bool:
    path = shutil.which(tool)
    # A stock macOS Java stub prompts to install a JDK when invoked.
    if tool == "java" and sys.platform == "darwin" and path == "/usr/bin/java":
        return bool(os.environ.get("JAVA_HOME"))
    return bool(path)


def preset(name: str) -> dict:
    if name == "legacy":
        selected = [key for key in ENVIRONMENTS if key not in ("java", "kotlin", "sql")]
    elif name == "minimal":
        selected = []
    elif name == "full":
        selected = list(ENVIRONMENTS)
    elif name == "recommended":
        selected = ["lua"]
        for key, programs in RUNTIMES.items():
            if not all(_available(cmd) for cmd in programs):
                continue
            if key == "kotlin" and not shutil.which("kotlinc"):
                continue
            selected.append(key)
    else:
        raise Error("Unknown environment preset.")
    return {**DEFAULTS, "enabled": selected}


def validate(prefs: dict) -> dict:
    """Normalize a partial public profile and reject all unrecognized fields."""
    if not isinstance(prefs, dict) or set(prefs) - set(DEFAULTS) - {"enabled"}:
        raise Error("Unsupported preference. Compare with an exported profile.")
    spec = {**DEFAULTS, **prefs}
    enabled = spec.get("enabled")
    if not isinstance(enabled, list) or not all(isinstance(k, str) and k in ENVIRONMENTS for k in enabled):
        raise Error("Invalid environment selection. Check apogee env list.")
    if len(enabled) != len(set(enabled)):
        raise Error("Duplicate environment in profile.")
    spec["enabled"] = [key for key in ENVIRONMENTS if key in enabled]
    for key in ("auto_install", "ai", "orbit"):
        if not isinstance(spec[key], bool):
            raise Error(f"Expected true or false for {key}.")
    for key, allowed in (
        ("colorscheme", THEMES),
        ("channel", CHANNELS),
        ("install_mode", ("side-by-side", "default")),
        ("dependencies", ("manual", "assisted", "automatic")),
    ):
        if spec[key] not in allowed:
            raise Error(f"Choose {key} from " + ", ".join(allowed))
    if type(spec["retention"]) is not int or not 1 <= spec["retention"] <= 100:
        raise Error("Retention must be an integer from 1 to 100.")
    version = spec["version"]
    if spec["channel"] == "pinned":
        if not isinstance(version, str) or not re.fullmatch(
            r"(?:v[0-9]+\.[0-9]+\.[0-9]+(?:-[a-zA-Z0-9][a-zA-Z0-9.-]*)?|[0-9a-fA-F]{40})", version
        ):
            raise Error("Pin a release tag or a full 40-character commit ID.")
    elif version != "":
        raise Error("Only a pinned channel accepts a version.")
    return spec


def load() -> dict:
    path = STATE / "preferences.json"
    if not path.exists() and not path.is_symlink():
        return preset("legacy")
    return validate(read_record(path))


def save(prefs: dict) -> None:
    spec = validate(prefs)
    atomic_write(STATE / "preferences.json", json.dumps(spec, indent=2) + "\n")


def export_profile(path: Path) -> None:
    portable.write(Path(path), load())
    print("Exported managed preferences. Private local.lua settings stay on this computer.")


def import_profile(path: Path) -> dict:
    return validate(portable.read(Path(path)))


def doctor(names: list[str], prefs: dict) -> int:
    missing = False
    tools = DATA / "apogee" / "mason" / "bin"
    for name in names:
        selected = name in prefs["enabled"]
        print(f"{name}  {'enabled' if selected else 'disabled'}")
        if not selected:
            missing = True
            continue
        for executable in RUNTIMES.get(name, ()):
            found = _available(executable)
            print(f"  {executable:<24} {'on PATH' if found else 'missing from PATH'}")
            missing |= not found
        for executable in TOOLS.get(name, ()):
            found = shutil.which(executable, path=str(tools))
            print(f"  {executable:<24} {'in Mason' if found else 'missing from Apogee Mason'}")
            missing |= not found
        if name == "dotnet" and not shutil.which("netcoredbg"):
            print("  Debugging requires netcoredbg on PATH. See the .NET guide.")
            missing = True
    if missing:
        hint = (
            "Open ApogeeNvim to let Mason finish setup."
            if prefs["auto_install"]
            else "Automatic Mason installation is paused."
        )
        print("Check the selected environments and SDKs.", hint)
    if not names:
        print("No development environments selected.")
    return int(missing)


def main(argv: list[str], *, before_save=None) -> int:
    parser = argparse.ArgumentParser(prog="apogee env", description=__doc__)
    parser.add_argument("action", choices=("list", "add", "remove", "doctor"))
    parser.add_argument("names", nargs="*", metavar="ENVIRONMENT")
    parser.add_argument("--dry-run", action="store_true", help="show the managed selection without saving")
    args = parser.parse_intermixed_args(argv or ["list"])
    if any(name not in ENVIRONMENTS for name in args.names):
        raise Error("Unknown environment. See apogee env list.")
    prefs = load()
    if args.action == "doctor":
        return doctor(args.names or prefs["enabled"], prefs)
    if args.action == "list" and args.names:
        raise Error("Use apogee env list without additional names.")
    if args.action != "list":
        if not args.names:
            raise Error("Specify at least one environment. See apogee env list.")
        selected = set(prefs["enabled"])
        if args.action == "add":
            selected.update(args.names)
        else:
            selected.difference_update(args.names)
        updated = [key for key in ENVIRONMENTS if key in selected]
        if updated == prefs["enabled"]:
            print("Selection unchanged.")
        else:
            prefs["enabled"] = updated
            if args.dry_run:
                print("Proposed selection. No changes written.")
            else:
                if before_save:
                    before_save()
                save(prefs)
                print(
                    "Selection saved. Restart ApogeeNvim to apply it. Existing tools and SDKs are preserved."
                )
    for key, label in ENVIRONMENTS.items():
        status = "enabled" if key in prefs["enabled"] else "off"
        print(f"{key:<9} {status:<9} {label}")
    return 0
