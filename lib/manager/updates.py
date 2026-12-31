"""Opt-in updates from a trusted Git source. Never modify an existing checkout."""

import argparse
import json
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

import environments
import recovery
from common import DATA, ROOT, Error, check_directory
from common import git as _git

_TAG = re.compile(r"v(\d+)\.(\d+)\.(\d+)(?:-([A-Za-z0-9][A-Za-z0-9.-]*))?")
_COMMIT = re.compile("[0-9a-fA-F]{40}")


def _source(value):
    if not value:
        top = _git(ROOT, "rev-parse", "--show-toplevel", optional=True)
        if top and Path(top).resolve() == ROOT.resolve():
            value = _git(ROOT, "remote", "get-url", "origin", optional=True)
    if not value:
        raise Error("No release source yet. Supply --source with a trusted Git repository.")
    if any(ord(char) < 32 for char in value) or value.startswith("-"):
        raise Error("Invalid release source.")
    if re.fullmatch(r"git@[\w.-]+:[\w./-]+", value):
        return value
    url = urlsplit(value)
    valid_user = not url.username or (url.scheme == "ssh" and url.username == "git")
    if (
        url.scheme in ("https", "ssh")
        and url.hostname
        and valid_user
        and not (url.query or url.fragment or url.password)
    ):
        return value
    if not url.scheme and Path(value).expanduser().is_dir():
        return str(Path(value).expanduser().resolve())
    raise Error("Choose a local repository path, HTTPS or SSH URL without embedded credentials.")


def _version_key(name):
    # A release sorts after its prereleases. Compare rc.10 numerically with rc.2.
    major, minor, patch, suffix = _TAG.fullmatch(name).groups()
    parts = tuple((0, int(p)) if p.isdigit() else (1, p) for p in (suffix or "").split("."))
    return int(major), int(minor), int(patch), suffix is None, parts


class _PreviewOnly(Error):
    """The source has preview tags, but no stable release yet."""


def _target(source, channel, version):
    if channel == "pinned" and _COMMIT.fullmatch(version):
        return version, version.lower()
    refs = {}
    for line in _git(ROOT, "ls-remote", source, "HEAD", "refs/tags/v*").splitlines():
        sha, _, ref = line.partition("\t")
        if _COMMIT.fullmatch(sha):
            refs[ref] = sha
    if channel == "development":
        if "HEAD" not in refs:
            raise Error("The release source has no default branch.")
        return "HEAD", refs["HEAD"]
    tags = []
    for ref in refs:
        tag = ref.removeprefix("refs/tags/")
        if _TAG.fullmatch(tag):
            tags.append(tag)
    if channel == "stable" and tags:
        # Git refs carry no GitHub release metadata. Apogee reserves v0.x
        # and prerelease suffixes for preview builds on every Git host.
        stable = [tag for tag in tags if _version_key(tag)[0] >= 1 and "-" not in tag]
        if not stable:
            latest = max(tags, key=_version_key)
            raise _PreviewOnly(
                f"No stable releases yet. Latest preview is {latest}. "
                "Inspect it with apogee upgrade --channel preview --check."
            )
        tags = stable
    if channel == "pinned":
        if version not in tags:
            raise Error("Pinned tag not found.")
        tag = version
    elif tags:
        tag = max(tags, key=_version_key)
    else:
        raise Error("No matching release tags. Choose development only if you trust the default branch.")
    ref = "refs/tags/" + tag
    return tag, refs.get(ref + "^{}", refs[ref])


def _stage(source, sha, tag=None, verify=False):
    folder = DATA / "apogee/releases"
    check_directory(folder)
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    root = Path(tempfile.mkdtemp(prefix=sha[:12] + "-", dir=str(folder)))
    _git(root, "init", "--quiet")
    _git(root, "remote", "add", "origin", source)
    ref = f"refs/tags/{tag}" if tag else None
    _git(root, "fetch", "--quiet", "--no-tags", "--depth=1", "origin", f"{ref}:{ref}" if ref else sha)
    if _git(root, "rev-parse", "FETCH_HEAD^{commit}") != sha:
        raise Error("The fetched revision does not match the requested release.")
    if verify:
        if not ref or _git(root, "cat-file", "-t", ref) != "tag":
            raise Error("Verification requires an annotated, signed release tag.")
        _git(root, "verify-tag", ref)
        identity = _git(root, "for-each-ref", "--format=%(tag) %(object)", ref)
        if identity != f"{tag} {sha}":
            raise Error("The signed tag does not identify this release and commit.")
        print("Git verified the signed release tag using your configured trust settings.")
    _git(root, "checkout", "--quiet", "--detach", sha)
    required = (
        "init.lua",
        "bin/apogee",
        "bin/install",
        "lazy-lock.json",
        "lib/manager/cli.py",
        "lib/manager/recovery.py",
        "lib/manager/common.py",
        "lua/lazy_setup.lua",
        "vendor/lyra/lyra.zsh",
        "vendor/lyra/ui.zsh",
        "vendor/lyra/checklist.zsh",
        "vendor/lyra/report.zsh",
    )
    if os.path.lexists(root / "lib/manager/orbit_host.py") or os.path.lexists(root / "vendor/orbit"):
        required += (
            "lib/manager/orbit_host.py",
            "vendor/orbit/bin/orbit",
            "vendor/orbit/VERSION",
            "vendor/orbit/lib/manager/orbit.py",
            "vendor/orbit/lib/manager/removal.py",
            "vendor/orbit/lib/terminal/orbit.zsh",
        )
        lyra = root / "vendor/orbit/vendor/lyra"
        if (
            not os.access(root / "vendor/orbit/bin/orbit", os.X_OK)
            or not lyra.is_symlink()
            or os.readlink(lyra) != "../../lyra"
            or lyra.resolve() != root.resolve() / "vendor/lyra"
        ):
            raise Error("Check the Orbit launcher and bundled Lyra link.")
    for key in required:
        path = root / key
        if not path.is_file() or path.resolve() != root.resolve() / key:
            raise Error(f"Not a complete ApogeeNvim release. Check {key}.")
    if os.path.lexists(root / "local.lua") or not all(
        os.access(root / "bin" / f, os.X_OK) for f in ("install", "apogee")
    ):
        raise Error("The release contains a private override or a non-executable launcher.")
    lock = json.loads((root / "lazy-lock.json").read_text(encoding="utf-8"))
    pin = lock.get("lazy.nvim") if isinstance(lock, dict) else None
    if not isinstance(pin, dict) or not _COMMIT.fullmatch(str(pin.get("commit", ""))):
        raise Error("Invalid plugin lockfile.")
    return root


def main(argv):
    p = argparse.ArgumentParser(prog="apogee " + argv[0])
    p.add_argument("--channel", choices=environments.CHANNELS, help="Select the target release stream")
    p.add_argument("--version", help="Pin a vX.Y.Z tag or full commit ID")
    p.add_argument(
        "--verify-tag", action="store_true", help="Require a release tag signed by a signer trusted by Git"
    )
    p.add_argument("--source", help="Trusted Git origin URL or local repository directory")
    p.add_argument("--check", "--dry-run", action="store_true", help="Show the candidate without switching")
    p.add_argument("--yes", "-y", action="store_true", help="Confirm installation of the displayed release")
    args = p.parse_args(argv[1:])
    old = environments.load()
    prefs = dict(old)
    if args.channel:
        prefs["channel"] = args.channel
        if args.channel != "pinned":
            prefs["version"] = ""
    if args.version:
        prefs["channel"] = args.channel or "pinned"
        prefs["version"] = args.version
    prefs = environments.validate(prefs)
    source = _source(args.source)
    try:
        ref, sha = _target(source, prefs["channel"], prefs["version"])
    except _PreviewOnly as exc:
        if not args.check:
            raise
        print(exc)
        return 0
    tag = ref if _TAG.fullmatch(ref) else None
    if args.verify_tag and not tag:
        raise Error("--verify-tag requires a version tag, not a branch or commit ID.")
    print(f"Source {source}")
    if args.verify_tag:
        print("Signed tag required before checkout. Looking up a version does not verify it.")
    current = _git(ROOT, "rev-parse", "--verify", "HEAD", optional=True)
    print(f"Channel {prefs['channel']}   Target {ref}   Commit {sha}")
    if current == sha and old == prefs and not args.source and not args.verify_tag:
        print("Already current.")
        return 0
    print("The checkout will stay in place. The two managed links will point to a new checkout.")
    if args.check or not recovery.confirm(args.yes):
        return 0
    before = recovery.snapshot("before-update")
    print(f"Rescue snapshot {before}")
    fresh = _stage(source, sha, tag, args.verify_tag)
    recovery.activate_release(fresh, prefs)
    print(f"Installed {ref} in {fresh}. Restart ApogeeNvim. Restore with apogee rollback {before}.")
    return 0
