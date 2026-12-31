# Orbit profile manager

Orbit opens another Neovim configuration in its own process. Each name
selects separate Neovim configuration, plugins, state and cache directories.
The editor still has your normal access to files, the network and the shell.
Only launch profiles you trust.

## Pick a profile

Run `apogee orbit` in a terminal. Inside ApogeeNvim, use **Space p o** or
press **Shift-o** on the start screen. This opens Orbit in a floating
terminal. Quit the second editor to return to your first session. The
original files and unsaved buffers stay open.

| Key | Action |
| --- | --- |
| **j** / **k** or arrows | Move through the list |
| **/** | Filter names. Enter selects a match. Esc clears the filter. |
| **Enter** | Launch the selection or review a catalogue item |
| **Space** | Choose the global default for the optional shell integration |
| **p** | Remember this profile for the current folder and its children |
| **c** | Give a copy a new name and review the plan |
| **b** / **r** | Back up or pick a snapshot to restore |
| **D** | Review removal of a clone or starter |
| **R** | Choose a removed profile to recover |
| **i** | Browse the catalogue |
| **q** | Return from the catalogue or leave Orbit |

At 100 columns by 14 rows or larger, the picker shows details beside the
list. Move the selection to compare profiles or preview each starter's
source. Smaller windows show the details below the list. Resizing keeps
the current selection and search.

The first row is the current folder's choice. A star marks the global
default. Details show directory counts for lazy.nvim and Mason, and the
last time Orbit opened that profile. A dash means no data was found.
Choosing **Clean session** starts Neovim with its clean startup option.

## Open a file directly

```sh
apogee orbit list
apogee orbit pick .
apogee orbit launch apogee .
apogee orbit launch nvim .
apogee orbit clean
```

`pick` passes the remaining arguments to the editor after a selection.
`launch` skips the picker. The name `nvim` means your original profile.
The `apogee` launcher itself always uses ApogeeNvim for editing.

Orbit scans the immediate children of the Neovim configuration root,
normally `~/.config`, for `init.lua` or `init.vim`. A match is a candidate.
Orbit never executes those files while scanning. Names use up to 64 ASCII
letters, digits, dots, underscores and hyphens, starting with a letter or
digit. Existing profiles are left in place. Use `apogee orbit list --json`
for a machine-readable inventory.

## Defaults and projects

The [optional shell integration](INSTALLATION.md) lets the shell's
`nvim` command follow your preferences. This example selects ApogeeNvim
globally and the original Neovim profile just for the current project.

```sh
apogee orbit default apogee
apogee orbit project nvim
```

The closest enclosing folder wins. An explicit NVIM_APPNAME takes
precedence over both settings. Preferences live in your local manager
state. No file is written to your project. To undo the example, run these
commands in the same folder.

```sh
apogee orbit forget
apogee orbit default nvim
```

If a profile needs a custom executable, use
`apogee orbit register lunar lvim` with the program already on PATH.
Use an executable name or an absolute path. Shell fragments and arguments
are unsupported. `apogee orbit unregister lunar` forgets the association
without deleting the program or its files. Custom launchers can use their
own paths and ignore Neovim's profile setting.

## Try another distribution

![Orbit catalogue with AstroNvim selected](images/orbit.png)

```sh
apogee orbit catalogue
apogee orbit install lazyvim --dry-run
```

The catalogue links to [AstroNvim](https://github.com/AstroNvim/template),
[Kickstart](https://github.com/nvim-lua/kickstart.nvim),
[LazyVim](https://github.com/LazyVim/starter) and
[NvChad](https://github.com/NvChad/starter). To install, open the picker,
press **i** and select a starter. Review the source and destination before
confirming. Orbit fetches the current template through Git, excludes its
Git history and leaves it unopened. Inspect it locally before opening it.
Follow the upstream project for runtime requirements and maintenance.

Orbit refuses occupied configuration, data, cache and state paths, even
if an existing configuration is a broken link. A new name can be supplied
after the catalogue ID to avoid conflicts.

## Experiment with a copy

```sh
apogee orbit clone apogee lab
apogee orbit launch lab .
```

Cloning copies standard Neovim resources, including Lua modules, help and
the plugin lockfile. It excludes Git history, hidden files, symbolic links,
private local.lua settings and nonstandard top-level files. Review the
result, especially if the source used custom resources or hard-coded paths.
A cloned Apogee profile keeps managed environment choices, with AI off.
Plugins and tools are provisioned independently on first use. Launch an
Apogee copy through Orbit so it can verify the new profile name.

## Back up and restore

Close the profile before restoring it. For the experimental copy above,
use these commands from a terminal.

```sh
apogee orbit backup lab
apogee orbit backups lab
apogee orbit restore lab
```

Pick a numbered snapshot, then confirm the replacement. Orbit keeps
the previous directory under a hidden sibling name. Ordinary profile
snapshots contain configuration files without Git history. A configuration
symlink is saved as a link, so back up its destination separately. For
`apogee`, restoration covers the managed installation and preferences.
Installed plugins, caches and external programs have their own lifecycles.

Keep backups private. Like your configuration, they may contain sensitive
information. See [security and privacy](../SECURITY.md).

## Remove and recover a profile

Close every editor using the trial profile first. Select it in the picker
and press **Shift-d** to see the paths and affected defaults. Press Enter
to cancel or type **y** to confirm. Use **Shift-r** to recover a removed
profile. Lowercase **r** restores a snapshot.

For the `lab` example above, run these commands from a terminal.

```sh
apogee orbit remove lab --dry-run
apogee orbit remove lab
apogee orbit removed
apogee orbit recover
```

Removal moves the configuration into a hidden sibling directory named
`.orbit-removed-<ID>`. The name stays reserved. Plugins, state, caches
and backups remain in place. The original `nvim` becomes the fallback
if you remove the global default. Recovery restores former preferences
unless you have since selected a different profile.

Only verified clones and starters created through this manager qualify.
Older copies without ownership records, discovered profiles, custom
launchers, `nvim` and the main `apogee` installation stay in place.
Orbit checks locks, standard swap files and common links. It cannot
detect every external editor or custom path. Review those before removal.

Apogee bundles [Orbit](https://github.com/petergi/orbit-nvim) and uses
its own registry under `apogee/manager` in the XDG state directory.
Standalone Orbit keeps a separate registry under `orbit-nvim`. Use the
same manager to create, remove and recover a profile.

## Starter provenance

Orbit prints the exact commit downloaded from a catalogue repository
and records it in the profile's `commit` field in `orbit.json`. The
copy has no Git history. Inspect the starter before running it. A saved
commit identifies the original download, not later edits.
