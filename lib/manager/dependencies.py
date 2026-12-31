"""Detect missing executables and plan explicit, per-package installation steps."""

import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import environments

MIN_NVIM = (0, 13)
# Entries follow MANAGERS in order. An empty entry means manual setup.
MANAGERS = ("brew", "apt-get", "dnf", "pacman")
PACKAGES = {
    "rg": ("ripgrep",) * 4,
    "fd": ("fd", "fd-find", "fd-find", "fd"),
    "btm": ("bottom", "", "", "bottom"),
    "magick": ("imagemagick", "imagemagick", "ImageMagick", "imagemagick"),
    "gs": ("ghostscript",) * 4,
    "tectonic": ("tectonic", "", "", ""),
    "mmdc": ("mermaid-cli", "", "", ""),
    "nvim": ("neovim",) * 4,
    "cc": ("", "build-essential", "gcc", "base-devel"),
    "node": ("node", "nodejs", "nodejs", "nodejs"),
    "npm": ("node", "npm", "npm", "npm"),
    "cargo": ("rust", "cargo", "cargo", "rust"),
    "rustc": ("rust", "rustc", "rust", "rust"),
    "rustfmt": ("rust", "rustfmt", "rustfmt", "rust"),
    "go": ("go", "golang-go", "golang", "go"),
    "dotnet": ("--cask dotnet-sdk", "", "", "dotnet-sdk"),
    "java": (
        "--cask temurin",
        "default-jdk",
        "java-latest-openjdk-devel",
        "jdk-openjdk",
    ),
    "python-venv": ("", "python3-venv", "", ""),
    "font": ("--cask font-jetbrains-mono-nerd-font", "", "", "ttf-jetbrains-mono-nerd"),
}
# The first executable selects the package. Others are supported alternatives.
EXTRAS = {
    "fd": ("File search and Python environment picker", ("fd", "fdfind")),
    "monitor": ("System monitor with Space t t", ("btm",)),
    "images": ("Image previews", ("magick", "convert")),
    "pdf": ("PDF previews", ("gs",)),
    "latex": ("LaTeX equations", ("tectonic", "pdflatex")),
    "mermaid": ("Mermaid diagrams", ("mmdc",)),
}
CORE = (
    "nvim",
    "git",
    "cc",
    "curl",
    "tar",
    "unzip",
    "rg",
    "node",
    "npm",
    "python3",
    "zsh",
)
HINTS = {
    "nvim": "Install Neovim 0.13 or later and check PATH.",
    "cc": "Install your platform's C compiler and build tools.",
    "font": "Select a Nerd Font in your terminal after installing it.",
    "netcoredbg": "See docs/languages/DOTNET.md for the debugger.",
    "swift": "Install a Swift toolchain and SourceKit-LSP.",
    "sourcekit-lsp": "Check the Swift toolchain on PATH.",
    "dotnet": "Use the .NET SDK matching your project.",
    "python-venv": "Install virtual environment support for Python.",
}
TOOLCHAINS = {"node", "npm", "go", "dotnet", "cargo", "rustc", "rustfmt", "java"}


@dataclass(frozen=True)
class Need:
    tool: str
    command: tuple
    reason: str
    required: bool = False


def system():
    if sys.platform == "darwin":
        return "macOS"
    if not sys.platform.startswith("linux"):
        return "Other"
    return "WSL2" if "microsoft" in platform.release().lower() else "Linux"


def manager():
    choices = (
        MANAGERS[:1]
        if system() == "macOS"
        else MANAGERS[1:]
        if system() in ("Linux", "WSL2")
        else ()
    )
    return next((tool for tool in choices if shutil.which(tool)), None)


def command(tool, pm):
    if not pm or tool in ("swift", "sourcekit-lsp", "netcoredbg"):
        return ()
    if tool in TOOLCHAINS:
        managers = ["mise", "asdf"]
        if tool in ("node", "npm"):
            managers += ["fnm", "volta", "nvm"]
            if os.environ.get("NVM_DIR"):
                return ()
        if tool in ("cargo", "rustc", "rustfmt"):
            managers += ["rustup"]
        if any(shutil.which(m) for m in managers):
            return ()
    pkg = PACKAGES.get(tool, (tool,) * 4)[MANAGERS.index(pm)]
    if not pkg:
        return ()
    base = {
        "brew": ("brew", "install"),
        "apt-get": ("apt-get", "install", "--no-upgrade", "-y"),
        "pacman": ("pacman", "-S", "--needed", "--noconfirm"),
        "dnf": ("dnf", "install", "-y"),
    }[pm]
    if os.geteuid() != 0 and pm != "brew":
        base = ("sudo", *base)
    return (*base, *pkg.split())


def missing_extras():
    return [
        name
        for name, (_, programs) in EXTRAS.items()
        if not any(shutil.which(program) for program in programs)
    ]


def extra_needs(selected):
    # Snacks converts PDF and LaTeX output through ImageMagick.
    selected = set(selected)
    if "latex" in selected:
        selected.add("pdf")
    if selected.intersection(("pdf", "mermaid")):
        selected.add("images")
    pm = manager()
    items = []
    for name in missing_extras():
        if name in selected:
            label, programs = EXTRAS[name]
            items.append(Need(programs[0], command(programs[0], pm), label))
    return items


def nvim_supported():
    if not shutil.which("nvim"):
        return False
    try:
        result = subprocess.run(
            ["nvim", "--version"],
            check=False,
            text=True,
            capture_output=True,
            timeout=5,
        )
        match = re.match(r"NVIM v(\d+)\.(\d+)", result.stdout)
        return bool(match and tuple(map(int, match.groups())) >= MIN_NVIM)
    except (OSError, subprocess.TimeoutExpired):
        return False


def apt_neovim_too_old():
    """Keep the normal plan when APT has no local version information."""
    try:
        policy = subprocess.run(
            ["apt-cache", "policy", "neovim"],
            env=dict(os.environ, LC_ALL="C"),
            text=True,
            capture_output=True,
            timeout=5,
            check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    match = re.search(r"(?m)^\s*Candidate:\s+(?:\d+:)?(\d+)\.(\d+)", policy.stdout)
    return bool(match and tuple(map(int, match.groups())) < MIN_NVIM)


def needs(prefs, font=False):
    pm = manager()
    names = list(CORE)
    for group in prefs["enabled"]:
        names.extend(environments.RUNTIMES.get(group, ()))
    if "dotnet" in prefs["enabled"]:
        names.append("netcoredbg")
    if font:
        names.append("font")
    if (
        pm == "apt-get"
        and Path(sys.executable).resolve().parent == Path("/usr/bin")
        and not any(Path("/usr/lib").glob("python3.*/ensurepip/__init__.py"))
    ):
        names.append("python-venv")
    result = []
    for tool in dict.fromkeys(names):
        path = shutil.which(tool)
        if (
            tool == "java"
            and system() == "macOS"
            and path == "/usr/bin/java"
            and not os.getenv("JAVA_HOME")
        ):
            path = None
        if path and tool not in ("font", "python-venv"):
            if tool == "nvim" and not nvim_supported():
                result.append(Need(tool, (), HINTS[tool], True))
            continue
        if tool == "nvim" and pm == "apt-get" and apt_neovim_too_old():
            result.append(Need(tool, (), "APT offers an older Neovim. " + HINTS[tool], True))
            continue
        hint = HINTS.get(tool, f"Make {tool} available on PATH.")
        if tool == "font" and system() == "WSL2":
            hint = "Install a Nerd Font in the Windows terminal host."
        result.append(Need(tool, command(tool, pm), hint, tool in CORE))
    return result


def review(items):
    commands = {}
    for item in items:
        if item.command:
            commands.setdefault(item.command, []).append(item.tool)
        else:
            print(f"  Manual  {item.tool} · {item.reason}")
    if commands:
        print(
            "  Package managers may change shared dependencies. Review the plan first."
        )
    for args, tools in commands.items():
        print(f"  {' + '.join(tools):<18}  {shlex.join(args)}")
    if any(args[0] == "sudo" for args in commands):
        print(
            "  sudo requests administrator access for these package manager commands."
        )
    return commands


def install(commands, automatic, record):
    env = dict(os.environ, HOMEBREW_NO_AUTO_UPDATE="1", HOMEBREW_NO_INSTALL_UPGRADE="1")
    done = []
    for args, names in commands.items():
        if not automatic and input(
            "Run " + shlex.join(args) + "? [y/N] "
        ).lower().strip() not in ("y", "yes"):
            continue
        try:
            ok = subprocess.run(args, env=env, check=False).returncode == 0
        except OSError:
            ok = False
        record("package", tools=names, ok=ok, command=list(args))
        if ok:
            done.extend(names)
        else:
            print(
                f"Could not install {', '.join(names)}. Continuing with remaining components.",
                file=sys.stderr,
            )
    return done
