# Backups, rollback and updates

## Make a checkpoint

Run these from a terminal with the Apogee launcher on your PATH.

```sh
apogee backup --dry-run
apogee backup before-tools
apogee backup --list
```

A label like `before-tools` is optional. Each snapshot gets its own ID with
a UTC timestamp and a random suffix. The list shows the newest first.

## Restore a checkpoint

Close the editor first. Run `apogee rollback` in a terminal to choose a
snapshot by number. Read the proposed change, then confirm or cancel it.
A restore creates a rescue snapshot first. Use it to reverse that restore.

- For a preview, pass the snapshot ID to rollback and add `--dry-run`.
- In a non-interactive shell, supply an ID and `--yes` to apply it.
- A pre-install snapshot may disconnect both links. In that case, use the
  launcher's original copy under `bin/` in the checkout to restore again.
- Restart the editor and shell after switching. A missing checkout or a
  conflicting link must be resolved before retrying.

### What a snapshot covers

Installation snapshots store the configuration and launcher link targets,
private `local.lua`, managed preferences, shell helper, installation record
and Orbit registry. A local preference symlink is recorded as a link.
Keep the original checkout and any linked files available. A checkpoint
references the checkout in place, so it cannot undo edits to its source.

Installation snapshots do not include other profile directories. If
managed profiles or their archives changed after a checkpoint, rollback
keeps the current Orbit registry so recovery still finds those profiles.

[Orbit](ORBIT.md) also supports individual profile backups. For a directory,
it copies the configuration tree without Git metadata. Links are kept as
links. Restoring a directory preserves the previous version in a hidden
sibling directory and prints the path. A linked profile snapshot saves the
link itself. Back up its target separately before changing that target.

Snapshots live under `apogee/manager/backups` in the XDG state directory.
Keep that directory private. It may contain local settings and project
paths. The retention setting is a reminder to review older snapshots.
Apogee never automatically removes them. Restoring a checkpoint leaves
plugins, Mason packages, session data and system packages in place.

## Select an update channel

Updates require a trusted Git repository containing ApogeeNvim releases.
The default source is the checkout's Git origin. If no origin exists,
supply `--source` with a local Git repository path or a trusted HTTPS or SSH
address. Use Git's credential helper for private remotes.

| Channel | Revision |
| --- | --- |
| stable | Highest stable version tag, such as `v1.2.3` |
| preview | Highest version, including prerelease tags |
| development | Current commit on the default branch |
| pinned | Exact version tag or full 40-character commit ID |

Channel selection uses Git tags alone. ApogeeNvim’s first stable tag is
`v1.0.0`. The stable channel skips all `v0.x` tags and tags with prerelease
suffixes. A pinned installation stays on its selected revision until you
change it.

To move from a preview to stable, run `apogee upgrade --channel stable --check`
and review the source, version and commit. Close your editor, then run
`apogee upgrade --channel stable` and confirm the switch. If you have
configured Git to trust the release signer, add `--verify-tag` when applying
the upgrade. Keep the rescue snapshot ID in case you want to roll back.

Run `apogee update --check` to inspect the selected channel. This requests
remote references when needed. An exact commit pin is checked during fetch.
A source with no release tags cannot supply a stable or preview release.

For a version tag, include `--verify-tag` on the command that applies
the update to require [signature verification](BOOTSTRAP.md#verify-a-signed-tag).
A preview with `--check` only resolves the candidate. Repeat the verification
flag each time you install an update. The verification policy is not saved
in portable profiles. A tag is resolved again on each request. Pin a full
commit ID when you want a fixed revision instead.

Use `apogee upgrade` with `--channel` to change streams. For a pin, pass
`--version` with the revision. Add `--check` to preview the candidate
without making changes. To apply that change, repeat the
upgrade command without the preview flag and review the confirmation.
Future updates use the saved channel.

The updater takes a checkpoint, fetches the exact commit into a new
checkout under the Apogee data directory, checks required files and
switches both links. If the switch fails, it reverts changes already
applied. Source checkouts remain available for recovery. Verify the source
and revision before continuing. A matching revision alone does not
authenticate a release publisher.
