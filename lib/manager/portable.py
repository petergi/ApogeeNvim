"""Portable, declarative preferences. Never evaluate or export a user's Lua."""

import json
import re
from pathlib import Path

try:
    import tomllib
except ImportError:  # Python 3.9 and 3.10 can still read all profiles we write.
    tomllib = None

from common import Error

# Public file names need not be the same as the internal preferences.
FIELDS = {
    "apogee": {
        "channel": "channel",
        "version": "version",
        "theme": "colorscheme",
        "install_mode": "install_mode",
    },
    "environments": {"enabled": "enabled"},
    "features": {"ai": "ai", "auto_install": "auto_install", "orbit": "orbit"},
    "dependencies": {"mode": "dependencies"},
    "backup": {"retention": "retention"},
}


def _read_simple(text: str) -> dict:
    """Small TOML subset for older Python, limited to the generated grammar."""
    sections = {}
    section = None
    atom = r'"[a-zA-Z0-9._+-]*"'
    value = rf"(?:true|false|[0-9]+|{atom}|\[\s*(?:{atom}(?:\s*,\s*{atom})*)?\s*\])"
    for raw in text.splitlines():
        line = raw.partition("#")[0].strip()
        if not line:
            continue
        heading = re.fullmatch(r"\[([a-z_]+)\]", line)
        if heading and heading[1] not in sections:
            section = sections[heading[1]] = {}
            continue
        field = re.fullmatch(rf"([a-z_]+)\s*=\s*({value})", line)
        if not field or section is None or field[1] in section:
            raise ValueError("Invalid simple profile")
        section[field[1]] = json.loads(field[2])
    return sections


def read(path: Path) -> dict:
    """Parse only public fields and require an explicit environment selection."""
    try:
        if not path.is_file() or path.stat().st_size > 65536:
            raise ValueError("File is missing or too large")
        text = path.read_text(encoding="utf-8")
        sections = tomllib.loads(text) if tomllib else _read_simple(text)
    except (ValueError, OSError, RecursionError) as exc:
        raise Error("Expected a readable TOML profile under 64 KiB. Check the exported example.") from exc

    result = {}
    for section, table in sections.items():
        if section not in FIELDS or not isinstance(table, dict):
            raise Error("Unexpected profile section. Use an exported profile as a template.")
        for key, value in table.items():
            # Accept the initial design's flags for games and automatic backups.
            if (section, key) == ("features", "games") and type(value) is bool:
                continue
            if (section, key) == ("backup", "enabled") and value is True:
                continue
            if key not in FIELDS[section]:
                raise Error("Unsupported option in the " + section + " section.")
            result[FIELDS[section][key]] = value

    if not isinstance(result.get("enabled"), list):
        raise Error("Profile requires [environments] enabled, even if the list is empty.")
    games = sections.get("features", {}).get("games")
    if games and "games" not in result["enabled"]:
        result["enabled"].append("games")
    if games is False and "games" in result["enabled"]:
        raise Error("Conflicting settings for games.")
    return result


def write(path: Path, prefs: dict):
    """Write new files only. Values have already passed the schema validator."""
    lines = ["# ApogeeNvim portable preferences"]
    for section, fields in FIELDS.items():
        lines.extend(("", "[" + section + "]"))
        for key, field in fields.items():
            # Our string values are allowlisted identifiers, also valid TOML.
            lines.append(f"{key} = {json.dumps(prefs[field])}")
    try:
        with path.open("x", encoding="utf-8") as stream:
            stream.write("\n".join(lines) + "\n")
    except FileExistsError as exc:
        raise Error("Export destination already exists. Choose a new file.") from exc
