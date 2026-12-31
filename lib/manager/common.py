"""Profile locations and primitives shared by the command-line tools."""

import fcntl
import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOME = Path.home()


class Error(Exception):
    """A problem the user can correct without a stack trace."""


def xdg(name: str, fallback: str) -> Path:
    path = Path(os.environ.get("XDG_" + name + "_HOME") or HOME / fallback)
    return path if path.is_absolute() else HOME / fallback


CONFIG = xdg("CONFIG", ".config")
DATA = xdg("DATA", ".local/share")
STATE = xdg("STATE", ".local/state") / "apogee" / "manager"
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
    if STATE.is_symlink():
        raise Error(f"Unexpected symbolic link at {STATE}")
    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(STATE / "write.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Error("Another ApogeeNvim management command is running.") from exc
        yield
