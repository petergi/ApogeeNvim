"""Offline integrity checks for the distribution and its Markdown catalogues."""

import hashlib
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


def headings(path):
    names = re.findall(r"^#+ (.*)$", path.read_text(), re.MULTILINE)
    return {re.sub(r"[^\w -]", "", name.lower()).replace(" ", "-") for name in names}


links = 0
for folder in [ROOT, DOCS, DOCS / "languages", ROOT / "tasks"]:
    for path in folder.glob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text()):
            if target.startswith("https://"):
                continue
            file, _, slug = target.partition("#")
            dest = (path.parent / file).resolve() if file else path
            ok = dest.exists() and ROOT in dest.parents
            check(ok, f"{path.name} has a broken link to {target}")
            if ok and slug:
                check(
                    slug in headings(dest),
                    f"{path.name} has a broken heading link to {target}",
                )
            links += 1

lock = json.loads((ROOT / "lazy-lock.json").read_text())
pins = set(lock)
check("lazy.nvim" in lock, "Missing lazy.nvim bootstrap pin")
for name, spec in lock.items():
    check(
        re.fullmatch(r"[a-f0-9]{40}", spec.get("commit", "")),
        f"Missing full commit pin for {name}",
    )
bundle = ROOT / "vendor" / "lyra"
digests = dict(
    line.split() for line in (bundle / "SHA256SUMS").read_text().splitlines()
)
files = {p.name for p in bundle.iterdir() if p.name not in {"README.md", "SHA256SUMS"}}
check(
    set(digests.values()) == files, "Unexpected bundled files or missing Lyra checksum"
)
for name in files:
    item = bundle / name
    check(
        not item.is_symlink()
        and item.is_file()
        and digests.get(hashlib.sha256(item.read_bytes()).hexdigest()) == name,
        f"Lyra checksum mismatch for {name}",
    )
orbit = ROOT / "vendor/orbit"
runtime = {"VERSION", "LICENSE", "lib/manager/orbit.py", "lib/manager/removal.py", "lib/terminal/orbit.zsh"}
manifest = [line.split() for line in (orbit / "SHA256SUMS").read_text().splitlines()]
check(len(manifest) == len(runtime) and {name for _, name in manifest} == runtime, "Invalid Orbit manifest")
for digest, name in manifest:
    item = orbit / name
    check(
        name in runtime and item.is_file() and item.resolve() == item
        and hashlib.sha256(item.read_bytes()).hexdigest() == digest,
        f"Orbit checksum mismatch for {name}",
    )
check((orbit / "vendor/lyra").resolve() == bundle, "Orbit must share the pinned Lyra runtime")
check(os.access(orbit / "bin/orbit", os.X_OK), "Missing Orbit launcher")
for duplicate in ("lib/manager/orbit.py", "lib/manager/removal.py", "lib/terminal/orbit.zsh"):
    check(not os.path.lexists(ROOT / duplicate), f"Duplicate Orbit implementation at {duplicate}")
catalogue = (DOCS / "PLUGINS.md").read_text()
plugins = re.findall(
    r"^### \[([^\]]+)\]\(https://github.com/[^)]+\)", catalogue, re.MULTILINE
)
check(len(plugins) == len(set(plugins)), "Duplicate plugin entry")
check(
    not pins.difference(plugins),
    f"Missing documentation for {sorted(pins.difference(plugins))}",
)
for entry in re.split(r"^### ", catalogue, flags=re.MULTILINE)[1:]:
    check(
        "**Try** " in entry and "**Setup** " in entry,
        f"Incomplete plugin entry {entry[:36]}",
    )
tools = re.findall(
    r"^\|\s*\x60([\w.-]+)\x60\s*\|[^|]+\|[^|]+\|.+\|",
    (DOCS / "MASON.md").read_text(),
    re.MULTILINE,
)
check(len(tools) == len(set(tools)) and "cronstrue" in tools, "Check Mason guide rows")
check(
    (ROOT / "CLAUDE.md").read_text().strip() == "@AGENTS.md",
    "Unexpected agent instructions",
)
check(
    (ROOT / "LICENSE")
    .read_text()
    .startswith("                    GNU GENERAL PUBLIC LICENSE"),
    "Missing GPL",
)
if errors:
    raise SystemExit("\n".join(errors))
print(
    f"{len(pins)} pins, {len(plugins)} plugin guides, {len(tools)} Mason entries, {links} local links checked."
)
