"""Profile locations and primitives shared by the command-line tools."""

import fcntl
import json
import os
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

import orbit_host as ORBIT_HOST  # noqa: F401 - used by the shared Orbit runtime

ROOT = Path(__file__).resolve().parents[2]
HOME = Path.home()
ORBIT_ROOT = ROOT / "vendor" / "orbit"
# Keep Apogee's common and recovery modules ahead of the bundled runtime.
sys.path.insert(1, str(ORBIT_ROOT / "lib" / "manager"))


class Error(Exception):
    """A problem the user can correct without a stack trace."""


def xdg(name: str, fallback: str) -> Path:
    path = Path(os.environ.get("XDG_" + name + "_HOME") or HOME / fallback)
    return path if path.is_absolute() else HOME / fallback


CONFIG = xdg("CONFIG", ".config")
DATA = xdg("DATA", ".local/share")
STATE_HOME = xdg("STATE", ".local/state")
STATE = STATE_HOME / "apogee" / "manager"
CACHE = xdg("CACHE", ".cache")
PROFILE = CONFIG / "apogee"
LAUNCHER = HOME / ".local" / "bin" / "apogee"


def atomic_write(path: Path, text: str) -> None:
    """Publish a complete private file, without following a final symlink."""
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.is_symlink():
        raise Error(f"Refusing to replace a symbolic link at {path}")
    with tempfile.NamedTemporaryFile(
        mode="w", dir=path.parent, encoding="utf-8", delete=False
    ) as f:
        try:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
            os.replace(f.name, path)
        except BaseException:
            Path(f.name).unlink(missing_ok=True)
            raise


def read_record(path: Path) -> dict:
    if path.is_symlink():
        raise Error(f"Unexpected symbolic link at {path}")
    if not path.exists():
        return {}
    try:
        item = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise Error(f"Invalid JSON in {path}") from exc
    if not isinstance(item, dict):
        raise Error(f"Expected an object in {path}")
    return item


@contextmanager
def locked():
    """Hold an advisory lock for management operations, never for editing."""
    check_directory(STATE)
    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(STATE / "write.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Error("Another ApogeeNvim management command is running.") from exc
        yield


def orbit_git(cwd, *args):
    return git(cwd, *args, protocols="https")


def git(cwd, *args, optional=False, protocols="https:ssh:file"):
    # Avoid writing to an unrelated repository when called from a Git hook.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL=protocols)
    if protocols == "https":
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    try:
        result = subprocess.run(
            ["git", "-c", "core.hooksPath=/dev/null", *args],
            cwd=cwd,
            stdin=subprocess.DEVNULL,
            env=env,
            check=False,
            text=True,
            capture_output=True,
            timeout=120,
        )
    except subprocess.TimeoutExpired as exc:
        raise Error("Git timed out. Check the release source and retry.") from exc
    if result.returncode:
        if optional:
            return ""
        # Git stderr can include remote credentials.
        raise Error(
            f"Git {args[0]} failed. Check the source, permissions and requested revision."
        )
    return result.stdout.strip()


def check_directory(path: Path) -> None:
    """A manager directory must belong to this user and exclude other writers."""
    if path.is_symlink():
        raise Error(f"Unexpected symbolic link at {path}")
    if path.exists():
        info = path.stat()
        if not path.is_dir() or info.st_uid != os.geteuid() or info.st_mode & 0o022:
            raise Error(
                f"Use a directory you own without group or public write access at {path}"
            )


def shell_text():
    # Re-evaluate the active launcher on every invocation so updates and
    # uninstalls work even in long-lived shells. Never shadow the real binary.
    return """# Optional ApogeeNvim integration for Bash and Zsh.
function nvim {
  if [ "${NVIM_APPNAME+x}" = x ] || [ ! -x "$HOME/.local/bin/apogee" ]; then
    command nvim "$@"
  else
    "$HOME/.local/bin/apogee" orbit launch @default "$@"
  fi
}
function nvims { "$HOME/.local/bin/apogee" orbit pick "$@"; }
if [ "${APOGEE_CTRL_N:-0}" = 1 ] && [ -n "${ZSH_VERSION:-}" ] && [[ -o interactive ]]; then
  bindkey -s '^n' 'nvims\\n'
fi
"""
