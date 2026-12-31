"""Review and apply changes to a single isolated Neovim installation."""

import argparse
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import dependencies
import environments
import orbit
import recovery
from common import (
    DATA,
    LAUNCHER,
    PROFILE,
    ROOT,
    STATE,
    Error,
    atomic_write,
    locked,
    read_record,
    shell_text,
)

LINKS = {PROFILE: ROOT, LAUNCHER: ROOT / "bin/apogee"}
RECORD = STATE / "installation.json"
PREFS = STATE / "preferences.json"
HOOK = STATE / "shell.sh"


def journal(action, **details):
    # Never log environmental values, shell output, private config or argv.
    record = dict(time=datetime.now(timezone.utc).isoformat(), action=action, **details)
    flags = os.O_APPEND | os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW
    fd = os.open(STATE / "install.log", flags, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as log:
        log.write(json.dumps(record) + "\n")


def link_status(link, expected):
    if link.is_symlink():
        return "linked" if link.resolve() == expected.resolve() else "conflict"
    return "conflict" if link.exists() else "missing"


def check_links():
    for link, target in LINKS.items():
        if link_status(link, target) == "conflict":
            raise Error(
                f"ApogeeNvim will not replace {link}. Inspect the existing path first."
            )


def interactive():
    return sys.stdin.isatty() and sys.stdout.isatty() and sys.stderr.isatty()


def choose():
    if not shutil.which("zsh"):
        raise Error(
            "Install Zsh for the menu, or use --preset recommended to run without it."
        )
    current = PREFS.is_file() or link_status(PROFILE, ROOT) == "linked"
    enabled = (environments.load() if current else environments.preset("recommended"))[
        "enabled"
    ]
    menu = [
        "zsh",
        "-f",
        str(ROOT / "lib/terminal/setup.zsh"),
        "current" if current else "new",
    ]
    for name, label in environments.ENVIRONMENTS.items():
        menu.extend([name, label, str(int(name in enabled))])
    result = subprocess.run(menu, check=False, stdout=subprocess.PIPE, text=True)
    if result.returncode:
        raise Error("Could not finish the installation menu.")
    lines = result.stdout.splitlines()
    if not lines:
        return None
    kind = lines[0]
    if kind == "import":
        return environments.import_profile(Path(lines[1]).expanduser())
    if kind == "current":
        return environments.load()
    if kind == "custom":
        prefs = environments.load() if current else environments.preset("minimal")
        prefs["enabled"] = list(filter(None, lines[2:]))
    else:
        prefs = environments.preset(kind)
    prefs["install_mode"] = lines[1]
    return environments.validate(prefs)


def choose_extras(prefs):
    missing = dependencies.missing_extras()
    if not missing:
        return []
    menu = ["zsh", "-f", str(ROOT / "lib/terminal/setup.zsh"), "extras"]
    for name, (label, _) in dependencies.EXTRAS.items():
        recommended = name == "fd" and "python" in prefs["enabled"]
        state = "missing" if recommended else "optional"
        menu.extend([name, label, state if name in missing else "ok"])
    result = subprocess.run(menu, check=False, stdout=subprocess.PIPE, text=True)
    lines = result.stdout.splitlines()
    if result.returncode or any(name not in missing for name in lines[1:]):
        raise Error("Could not read the optional tool selection.")
    if not lines:
        return None
    if lines[0] != "extras":
        raise Error("Unexpected response from the tool menu.")
    return lines[1:]


def selection(args):
    if args.profile:
        prefs = environments.import_profile(args.profile.expanduser())
    elif args.preset:
        prefs = environments.preset(args.preset)
    elif args.env is not None:
        prefs = environments.preset("minimal")
        prefs["enabled"] = [
            item.strip() for item in args.env.split(",") if item.strip()
        ]
    elif interactive() and not (args.yes or args.dry_run):
        prefs = choose()
        if prefs is None:
            return None
        if args.extras is None:
            args.extras = choose_extras(prefs)
            if args.extras is None:
                return None
    elif PREFS.is_file() or link_status(PROFILE, ROOT) == "linked":
        prefs = environments.load()
    else:
        prefs = environments.preset("recommended")
    for field in (
        "install_mode",
        "dependencies",
        "ai",
        "colorscheme",
        "auto_install",
        "orbit",
    ):
        value = getattr(args, field)
        if value is not None:
            prefs[field] = value
    prefs = environments.validate(prefs)
    if prefs["install_mode"] == "default" and not prefs["orbit"]:
        raise Error(
            "Default routing needs Orbit. Enable Orbit or choose --side-by-side."
        )
    return prefs


def confirmed(yes):
    if yes:
        return True
    if not interactive():
        raise Error("No changes made. Review --dry-run, then pass --yes to apply.")
    return input("Apply this plan? [y/N] ").strip().lower() in ("y", "yes")


def install_links():
    for link, target in LINKS.items():
        status = link_status(link, target)
        if status == "conflict":
            raise Error(f"Conflicting path {link}")
        if status == "missing":
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(target)


def provision():
    timeout = int(os.environ.get("APOGEE_TIMEOUT", "600"))
    if not 1 <= timeout <= 7200:
        raise Error("APOGEE_TIMEOUT must be between 1 and 7200 seconds.")
    if not dependencies.nvim_supported():
        raise Error("Provisioning requires Neovim 0.13 or later.")
    print("Starting the isolated editor for plugin and tool setup.", flush=True)
    verbose = os.getenv("APOGEE_VERBOSE") == "1"
    try:
        result = subprocess.run(
            [
                str(LAUNCHER),
                "--headless",
                "-i",
                "NONE",
                "-n",
                "-S",
                str(ROOT / "lib/provision.lua"),
            ],
            timeout=timeout + 120,
            check=False,
            capture_output=not verbose,
        )
    except subprocess.TimeoutExpired as exc:
        raise Error("Editor initialization timed out.") from exc
    if not verbose:
        output = (result.stdout + result.stderr).decode("utf-8", errors="replace")
        for summary in re.findall(
            r"(?:Active plugins verified\.|Verified [0-9]+ Tree-sitter|ApogeeNvim provisioning failed\.)[^\n\r\x1b]*",
            output,
        ):
            print(summary[:320])
    if result.returncode:
        raise Error(
            "Editor initialization failed. Set APOGEE_VERBOSE=1 to see detailed tool output."
        )


def hook_matches():
    return (
        not HOOK.is_symlink()
        and HOOK.is_file()
        and HOOK.read_text(encoding="utf-8") == shell_text()
    )


def display_hook():
    print("To enable default switching in Bash or Zsh, source this file in your shell:")
    print(f"  [ ! -f {shlex.quote(str(HOOK))} ] || source {shlex.quote(str(HOOK))}")
    print("This supplies nvim and nvims. No shell startup files were changed.")


def _commit(cmd, prefs, packages, do_provision):
    if cmd == "uninstall":
        for link, target in LINKS.items():
            if link_status(link, target) == "linked":
                link.unlink()
        if orbit.default_profile() == "apogee":
            orbit.set_default("nvim")
        for file in (RECORD, HOOK):
            if file.is_file() and not file.is_symlink():
                file.unlink()
        return

    install_links()
    if cmd == "repair":
        if not HOOK.exists():
            atomic_write(HOOK, shell_text())
        return
    environments.save(prefs)
    default = prefs["install_mode"] == "default"
    if default:
        orbit.set_default("apogee")
    elif orbit.default_profile() == "apogee":
        orbit.set_default("nvim")
    atomic_write(HOOK, shell_text())
    record = read_record(RECORD)
    installed = sorted(set(record.get("packages", [])) | set(packages))
    record = {
        "root": str(ROOT),
        "config": str(PROFILE),
        "launcher": str(LAUNCHER),
        "mode": prefs["install_mode"],
        "packages": installed,
    }
    atomic_write(RECORD, json.dumps(record, indent=2) + "\n")
    if do_provision:
        provision()


def package_mode(prefs, args):
    # A saved profile cannot authorize unattended package changes.
    if args.dependencies == "automatic":
        return "automatic"
    if prefs["dependencies"] == "assisted" and interactive() and not args.yes:
        return "assisted"
    return "manual"


def apply(cmd, prefs, commands, args):
    with locked():
        check_links()
        installed = []
        if commands:
            mode = package_mode(prefs, args)
            if mode != "manual":
                installed = dependencies.install(commands, mode == "automatic", journal)
            else:
                print(
                    "Skipping system changes. To automate packages, explicitly select --dependencies automatic."
                )
        check_links()
        if os.path.lexists(HOOK) and not hook_matches():
            raise Error(
                f"Shell integration changed at {HOOK}. Inspect it before continuing."
            )
        before = recovery.snapshot("before-" + cmd)
        print("Recovery point:", before, flush=True)
        journal("start", operation=cmd, snapshot=before)
        try:
            _commit(cmd, prefs, installed, getattr(args, "provision", False))
            journal("complete", operation=cmd, snapshot=before)
        except BaseException:
            recovery.restore(before, partial=True)
            print(
                "Restored the previous configuration. System packages and downloaded tools are preserved.",
                file=sys.stderr,
            )
            raise


def doctor():
    print("ApogeeNvim   ·   " + dependencies.system() + " " + platform.machine())
    bad = False
    for link, target in LINKS.items():
        status = link_status(link, target)
        print(f"  {status:<10} {link}")
        bad |= status != "linked"
    if bad:
        print(
            "  Run repair from this checkout for missing links. Resolve conflicts manually."
        )
    if (
        not shutil.which("apogee")
        or Path(shutil.which("apogee")).resolve() != (ROOT / "bin/apogee").resolve()
    ):
        print(
            f"  PATH       Add {LAUNCHER.parent} to PATH and check for other launchers."
        )
        bad = True
    prefs = environments.load()
    print("  Environments   " + (", ".join(prefs["enabled"]) or "core only"))
    missing = dependencies.needs(prefs)
    if missing:
        print("Missing tools and suggested fixes")
        dependencies.review(missing)
        bad |= any(item.required for item in missing)
    else:
        print("  Ready      Editor prerequisites and selected runtimes found")
    extras = dependencies.missing_extras()
    if extras:
        print("  Optional tools missing   " + ", ".join(extras))
        print("  Review options with apogee install --help.")
    else:
        print("  Optional tools   All commands found")
    for kind, folder in (("Plugins", "lazy"), ("Mason", "mason/packages")):
        path = DATA / "apogee" / folder
        total = sum(child.is_dir() for child in path.iterdir()) if path.is_dir() else 0
        print(
            f"  {kind:<10} {total} installed"
            if total
            else f"  {kind:<10} Not provisioned yet"
        )
    print("Open Space p h inside ApogeeNvim for live tool checks.")
    return int(bad)


def options(cmd):
    p = argparse.ArgumentParser(prog="apogee " + cmd)
    if cmd in ("doctor", "shell"):
        return p
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="show changes without writing files or installing packages",
    )
    p.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="apply profile changes without an interactive prompt",
    )
    if cmd == "install":
        preset = p.add_mutually_exclusive_group()
        preset.add_argument("--preset", choices=("minimal", "recommended", "full"))
        preset.add_argument(
            "--profile", type=Path, help="import portable TOML preferences"
        )
        preset.add_argument(
            "--env", metavar="NAMES", help="comma-separated environment IDs"
        )
        p.add_argument("--dependencies", choices=("manual", "assisted", "automatic"))
        p.add_argument("--theme", dest="colorscheme", choices=environments.THEMES)
        p.add_argument(
            "--extras",
            nargs="+",
            choices=tuple(dependencies.EXTRAS),
            help="include optional tools and their preview dependencies for this run",
        )
        p.add_argument(
            "--font",
            action="store_true",
            help="include a JetBrains Mono Nerd Font suggestion",
        )
        p.add_argument(
            "--provision",
            action="store_true",
            help="launch headless editor setup after linking",
        )
        for flag in ("ai", "orbit", "auto-install"):
            p.add_argument(
                "--" + flag, action=argparse.BooleanOptionalAction, default=None
            )
        mode = p.add_mutually_exclusive_group()
        mode.add_argument(
            "--default", dest="install_mode", action="store_const", const="default"
        )
        mode.add_argument(
            "--side-by-side",
            dest="install_mode",
            action="store_const",
            const="side-by-side",
        )
    return p


def main(cmd, argv):
    args = options(cmd).parse_args(argv)
    if cmd == "doctor":
        return doctor()
    if cmd == "shell":
        if not hook_matches():
            print("Run apogee install to generate the optional shell integration.")
            return 1
        display_hook()
        return 0
    check_links()
    if os.path.lexists(HOOK) and not hook_matches():
        raise Error(
            f"Unexpected shell integration file at {HOOK}. Inspect it before continuing."
        )
    prefs, commands = {}, {}
    if cmd == "install":
        prefs = selection(args)
        if prefs is None:
            return 0
        print("ApogeeNvim   ·   " + dependencies.system() + " " + platform.machine())
        print("  Environments   " + (", ".join(prefs["enabled"]) or "core only"))
        print("  Mode          ", prefs["install_mode"], " · ", prefs["colorscheme"])
        print("  AI            ", "enabled" if prefs["ai"] else "off")
        print("  Orbit         ", "dashboard on" if prefs["orbit"] else "dashboard off")
        print(
            "  Mason         ",
            "on startup" if prefs["auto_install"] else "automatic installation paused",
        )
        print("  Dependencies  ", package_mode(prefs, args), "(this run)")
        print("  Updates       ", prefs["channel"], prefs["version"])
        print(
            "  Backup reminder", prefs["retention"], "snapshots (no automatic deletion)"
        )
        if (ROOT / "local.lua").exists():
            print(
                "  Private local.lua runs at editor startup, including during provisioning."
            )
        needs = dependencies.needs(prefs, args.font)
        if args.extras:
            print("  Optional tools ", ", ".join(dict.fromkeys(args.extras)))
            needs.extend(dependencies.extra_needs(args.extras))
        commands = dependencies.review(needs)
        if args.provision:
            print(
                "  Provisioning   Launch headless Neovim and download plugins and tools"
            )
    elif cmd == "uninstall":
        print(
            "Disconnect this checkout. Keep profiles, plugins, tools, backups and system packages."
        )
        if not any(link.is_symlink() for link in LINKS) and not RECORD.exists():
            print("No active installation.")
            return 0
    else:
        print("Repair missing links and shell integration. Keep existing preferences.")
    for link, target in LINKS.items():
        print(f"  {link_status(link, target):<10} {link} → {target}")
    if args.dry_run:
        print("Dry run. No changes made.")
        return 0
    if not confirmed(args.yes):
        return 0
    apply(cmd, prefs, commands, args)
    if cmd == "uninstall":
        print("Disconnected. To reconnect use this checkout's bin/install.")
    else:
        print("Profile linked at", PROFILE)
        remaining = dependencies.needs(
            prefs if cmd == "install" else environments.load()
        )
        if remaining:
            names = ", ".join(item.tool for item in remaining)
            print("Linked with unresolved prerequisites:", names)
            print("Use apogee doctor to review suggested fixes before launching.")
        else:
            print("Ready to launch with apogee. Keep this checkout in place.")
        if cmd == "install" and args.extras:
            pending = dependencies.extra_needs(args.extras)
            if pending:
                names = ", ".join(item.tool for item in pending)
                print("Optional tools still missing:", names)
        if Path(shutil.which("apogee") or ".").resolve() != LAUNCHER.resolve():
            print(f"Add {LAUNCHER.parent} to PATH first.")
        if prefs.get("install_mode") == "default":
            display_hook()
    return 0
