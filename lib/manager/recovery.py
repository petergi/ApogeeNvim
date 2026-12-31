"""Private snapshots of the managed installation and individual Orbit profiles."""

import argparse
import json
import os
import re
import secrets
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from common import (
    CONFIG,
    DATA,
    LAUNCHER,
    PROFILE,
    ROOT,
    STATE,
    Error,
    atomic_write,
    check_directory,
    read_record,
    shell_text,
)

_RECORDS = ("preferences.json", "installation.json", "orbit.json", "shell.sh")
_VALID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")


def _safe(name):
    if not isinstance(name, str) or not _VALID.fullmatch(name):
        raise Error("Invalid profile name or snapshot ID.")
    return name


def _directory():
    path = STATE / "backups"
    check_directory(STATE)
    check_directory(path)
    return path


def _start(label):
    if label and (len(label) > 48 or not _VALID.fullmatch(label)):
        raise Error("Use a short backup label with letters, numbers, dots, underscores or hyphens.")
    now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    ident = now + "-" + secrets.token_hex(3) + ("-" + label if label else "")
    parent = _directory()
    parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    directory = parent / ident
    directory.mkdir(mode=0o700, parents=True)
    return directory


def _finish(directory, name, **data):
    # The manifest is written last. An interrupted copy never becomes a restore point.
    atomic_write(directory / "snapshot.json", json.dumps({"schema": 1, "profile": name, **data}))
    return directory.name


def _open(ident, name):
    directory = _directory() / _safe(ident)
    check_directory(directory)
    data = read_record(directory / "snapshot.json")
    if data.get("schema") != 1 or data.get("profile") != name:
        raise Error("Missing snapshot or profile mismatch. Check the backup list.")
    return directory, data


def list_backups(name=None):
    """Complete snapshot IDs, most recent first."""
    home = _directory()
    if not home.exists():
        return []
    ids = []
    for path in sorted(home.iterdir(), reverse=True):
        if path.is_symlink() or not path.is_dir() or not _VALID.fullmatch(path.name):
            continue
        try:
            data = read_record(path / "snapshot.json")
        except (Error, OSError):
            continue
        if data.get("schema") == 1 and (name is None or data.get("profile") == name):
            ids.append(path.name)
    return ids


def _read(path, allow_link=False):
    if path.is_symlink():
        if allow_link:
            return {"link": os.readlink(path)}
        raise Error(f"Refusing to follow {path}.")
    if not path.exists():
        return None
    if not path.is_file():
        raise Error(f"Expected a regular file at {path}.")
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeError as exc:
        raise Error(f"Expected UTF-8 text at {path}.") from exc


def _put(path, item):
    """Publish a private file or symlink. Never open a symlink for writing."""
    if item is None:
        if path.is_symlink() or path.is_file():
            path.unlink()
    elif isinstance(item, dict):
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        scratch = path.with_name(".apogee-" + secrets.token_hex(12))
        scratch.symlink_to(item["link"])
        os.replace(scratch, path)
    elif path.is_symlink():
        scratch = path.with_name(".apogee-" + secrets.token_hex(12))
        atomic_write(scratch, item)
        os.replace(scratch, path)
    else:
        atomic_write(path, item)


def _managed_link(path, target):
    if not path.is_symlink():
        if path.exists():
            raise Error(f"Unmanaged path at {path}. Nothing was replaced.")
        return None
    try:
        matches = path.resolve() == target.resolve()
    except (OSError, RuntimeError) as exc:
        raise Error(f"Cannot resolve {path}. Check for a symlink loop.") from exc
    if not matches:
        raise Error(f"Another checkout owns {path}. Run its own management command.")
    return {"link": os.readlink(path)}


def _capture(rollback=None):
    def link(key, path, target):
        try:
            return _managed_link(path, target)
        except Error:
            if rollback is None:
                raise
            # A foreign path appeared after installer preflight. Mark it
            # unchanged in the plan so other managed writes can be reverted.
            print(f"Leaving conflicting path untouched: {path}", file=sys.stderr)
            return rollback[key]

    return {
        "root": str(ROOT),
        "config": link("config", PROFILE, ROOT),
        "launcher": link("launcher", LAUNCHER, ROOT / "bin/apogee"),
        "local": _read(ROOT / "local.lua", allow_link=True),
        "state": {key: _read(STATE / key) for key in _RECORDS},
    }


def snapshot(label=""):
    """Record a pre-change checkpoint. Both installation links can be absent."""
    data = _capture()
    return _finish(_start(label), "apogee", **data)


def _is_link(value):
    return isinstance(value, dict) and isinstance(value.get("link"), str) and bool(value["link"])


def _validate_records(records, root):
    # Reuse the live parsers before publishing any snapshot file.
    import environments
    import orbit

    for key, text in records.items():
        if text is None:
            continue
        if not isinstance(text, str):
            raise Error("Invalid file entry in snapshot.")
        if key == "shell.sh":
            if text != shell_text():
                raise Error("Unrecognized shell helper in snapshot.")
            continue
        try:
            item = json.loads(text)
        except ValueError as exc:
            raise Error(f"Invalid snapshot record for {key}.") from exc
        if not isinstance(item, dict):
            raise Error(f"Expected a snapshot object for {key}.")
        if key == "preferences.json":
            environments.validate(item)
        elif key == "orbit.json":
            orbit.validate_registry(item)
        elif key == "installation.json" and (
            item.get("root") != str(root)
            or item.get("config") != str(PROFILE)
            or item.get("launcher") != str(LAUNCHER)
            or item.get("mode") not in ("default", "side-by-side")
            or not isinstance(item.get("packages"), list)
            or not all(isinstance(name, str) for name in item["packages"])
        ):
            raise Error("Installation record does not match the saved checkout and profile.")


def _validate(data):
    if not {"root", "config", "launcher", "local", "state"} <= data.keys():
        raise Error("Incomplete installation snapshot.")
    root = Path(data["root"]) if isinstance(data["root"], str) else Path()
    if not root.is_absolute() or not (root / "init.lua").is_file() or not (root / "bin/apogee").is_file():
        raise Error("The saved checkout is missing. Restore it to its original path first.")
    local = data["local"]
    if local is not None and not isinstance(local, str) and not _is_link(local):
        raise Error("Invalid private preference file in snapshot.")
    if not isinstance(data["state"], dict) or set(data["state"]) != set(_RECORDS):
        raise Error("Invalid state record in snapshot.")
    _validate_records(data["state"], root)
    for path, item, target in (
        (PROFILE, data["config"], root),
        (LAUNCHER, data["launcher"], root / "bin/apogee"),
    ):
        if item is not None and (
            not _is_link(item) or (path.parent / item["link"]).resolve() != target.resolve()
        ):
            raise Error("Saved links do not match this installation.")
    return root


def _profile_inventory(text):
    import orbit

    db = orbit.validate_registry(json.loads(text) if text is not None else {})
    managed = {name: item for name, item in db["profiles"].items() if item["kind"] != "custom"}
    return managed, db.get("removed", {})


def _apply(data, current):
    """Revert partial writes in reverse order, including an interrupted two-link switch."""
    root = _validate(data)
    local = root / "local.lua"
    old_local = _read(local, allow_link=True)
    if root.resolve() != ROOT.resolve() and old_local != data["local"]:
        raise Error("The inactive checkout's local.lua changed. Review it before switching.")
    plan = [(local, old_local, data["local"])]
    for key in _RECORDS:
        old, new = current["state"][key], data["state"][key]
        # Installation snapshots do not include sibling profile directories.
        # Never resurrect an archive or forget ownership of a live clone.
        if key == "orbit.json" and old != new and _profile_inventory(old) != _profile_inventory(new):
            print("Keeping current Orbit records because managed profiles changed.")
            continue
        plan.append((STATE / key, old, new))
    plan += [(PROFILE, current["config"], data["config"]), (LAUNCHER, current["launcher"], data["launcher"])]
    changed = []
    try:
        for path, old, new in plan:
            if old == new:
                continue
            if _read(path, allow_link=True) != old:
                raise Error(f"{path} changed during the operation.")
            _put(path, new)
            changed.append((path, old))
    except BaseException:
        for path, old in reversed(changed):
            _put(path, old)
        raise


def restore(snapshot_id, *, partial=False):
    _, data = _open(snapshot_id, "apogee")
    if partial:
        if _validate(data).resolve() != ROOT.resolve():
            raise Error("Installer recovery requires the original checkout.")
        # Installation never changes local.lua. Keep edits made concurrently.
        current = _capture(rollback=data)
        data["local"] = current["local"]
    else:
        current = _capture()
    _apply(data, current)


def activate_release(root, prefs):
    """Switch settings and both links as one recoverable operation."""
    current = _capture()
    if current["config"] is None or current["launcher"] is None:
        raise Error("Install both Apogee links before updating.")
    if root.parent != DATA / "apogee/releases" or root.is_symlink():
        raise Error("The new checkout is outside the release directory.")
    install = read_record(STATE / "installation.json")
    install.update(root=str(root), config=str(PROFILE), launcher=str(LAUNCHER))
    install.setdefault("mode", prefs["install_mode"])
    install.setdefault("packages", [])
    new = dict(
        current,
        root=str(root),
        config={"link": str(root)},
        launcher={"link": str(root / "bin/apogee")},
        state=dict(current["state"]),
    )
    new["state"]["installation.json"] = json.dumps(install, indent=2) + "\n"
    new["state"]["preferences.json"] = json.dumps(prefs, indent=2) + "\n"
    local = current["local"]
    if _is_link(local):
        local = {"link": str(ROOT / local["link"])}
    new["local"] = local
    if local is not None:
        if os.path.lexists(root / "local.lua"):
            raise Error("A release may not contain local.lua.")
        _put(root / "local.lua", local)
    _apply(new, current)


def backup_profile(name):
    if name == "apogee":
        return snapshot()
    path = CONFIG / _safe(name)
    if path.is_symlink():
        return _finish(_start("orbit"), name, link=os.readlink(path))
    if not path.is_dir():
        raise Error("The profile directory does not exist.")
    if _directory().resolve().is_relative_to(path.resolve()):
        raise Error("Cannot snapshot the backup directory into itself.")
    directory = _start("orbit")
    shutil.copytree(path, directory / "profile", symlinks=True, ignore=shutil.ignore_patterns(".git"))
    return _finish(directory, name, tree=True)


def restore_profile(name, snapshot_id, *, identify=None):
    """Caller has confirmed the operation. Never write through a profile link."""
    if name == "apogee":
        _open(snapshot_id, name)
        snapshot("before-rollback")
        restore(snapshot_id)
        return
    path = CONFIG / _safe(name)
    directory, data = _open(snapshot_id, name)
    if path.exists() and not (path.is_symlink() or path.is_dir()):
        raise Error("A non-profile file occupies this path.")
    CONFIG.mkdir(mode=0o700, parents=True, exist_ok=True)
    nonce = secrets.token_hex(8)
    pending = CONFIG / f".{name}-staged-{nonce}"
    saved = CONFIG / f".{name}-previous-{nonce}"
    if _is_link(data):
        target = CONFIG / data["link"]
        if not any((target / init).is_file() for init in ("init.lua", "init.vim")):
            raise Error("The saved link no longer points to a Neovim profile.")
        pending.symlink_to(data["link"])
    elif data.get("tree") and (directory / "profile").is_dir() and not (directory / "profile").is_symlink():
        shutil.copytree(directory / "profile", pending, symlinks=True)
    else:
        raise Error("Missing profile files in snapshot.")
    existing = os.path.lexists(path)
    if existing:
        path.rename(saved)
    try:
        restored = identify(pending, create=True) if identify else None
        pending.rename(path)
        try:
            if not any((path / init).is_file() for init in ("init.lua", "init.vim")):
                raise Error("The restored profile has no usable init.lua or init.vim.")
        except BaseException:
            path.rename(pending)
            raise
    except BaseException:
        if existing:
            saved.rename(path)
        raise
    if existing:
        print(f"Previous profile kept at {saved}")
    return restored


def confirm(yes=False):
    if yes:
        return True
    if not sys.stdin.isatty():
        raise Error("Use --yes to confirm in a non-interactive shell.")
    return input("Continue? [y/N] ").strip().lower() in ("y", "yes")


def main(argv):
    p = argparse.ArgumentParser(prog="apogee " + argv[0])
    backup = argv[0] == "backup"
    p.add_argument("label" if backup else "id", nargs="?")
    p.add_argument("--list", action="store_true", help="Show recent checkpoints first")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--yes", "-y", action="store_true", help="Confirm restoration")
    args = p.parse_args(["--list"] if argv[1:] == ["list"] else argv[1:])
    if args.list or (not backup and not args.id):
        choices = list_backups("apogee")
        if not choices:
            print("No installation snapshots.")
            return 0
        for i, ident in enumerate(choices, 1):
            print(f"{i:3}  {ident}")
        if args.list or not sys.stdin.isatty() or args.yes or args.dry_run:
            return 0
        choice = input("Snapshot number, or Enter to cancel: ").strip()
        if not choice:
            return 0
        if not choice.isdecimal() or not 1 <= int(choice) <= len(choices):
            raise Error("Choose a number from the snapshot list.")
        args.id = choices[int(choice) - 1]
    if backup:
        if args.dry_run:
            _capture()
            print("Would back up the two links, private settings, Orbit and installation records.")
            return 0
        ident = snapshot(args.label or "")
        print(f"Snapshot {ident}")
        import environments

        limit = environments.load()["retention"]
        if len(list_backups("apogee")) > limit:
            print(f"More than {limit} checkpoints saved. Review older backups. None were deleted.")
        return 0
    _, data = _open(args.id, "apogee")
    _validate(data)
    _capture()
    print(f"Restore {args.id} from {data['root']}.")
    for key in ("config", "launcher"):
        if data[key] is None:
            print(f"This checkpoint will disconnect the {key} link.")
    if not args.dry_run and confirm(args.yes):
        before = snapshot("before-rollback")
        print(f"Rescue snapshot {before}")
        restore(args.id)
        print("Restored. Restart your editor and shell to pick up changes.")
    return 0
