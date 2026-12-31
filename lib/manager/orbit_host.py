"""Apogee-specific profile settings for the bundled Orbit runtime."""

import json
import tempfile
from pathlib import Path


def prepare_launch(profile, name, env):
    if profile.get("apogee_clone") is True:
        env["APOGEE_ORBIT_PROFILE"] = name


def prepare_clone(original, record):
    if record["source"] == "apogee" or original.get("apogee_clone") is True:
        record["apogee_clone"] = True


def save_clone(record, target, save):
    """Stage validated settings on the state filesystem, never copy local.lua."""
    from common import STATE_HOME, atomic_write, read_record
    from environments import validate

    path = STATE_HOME / record["source"] / "manager" / "preferences.json"
    if not record.get("apogee_clone") or not path.exists():
        return save()
    prefs = validate(read_record(path))
    prefs.update(ai=False, install_mode="side-by-side")
    state = STATE_HOME / target
    with tempfile.TemporaryDirectory(prefix=".orbit-", dir=STATE_HOME) as staging:
        manager = Path(staging) / "profile" / "manager"
        atomic_write(manager / "preferences.json", json.dumps(prefs) + "\n")
        manager.parent.rename(state)
        try:
            save()
        except BaseException:
            state.rename(manager.parent)
            raise
