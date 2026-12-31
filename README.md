# ApogeeNvim

An [AstroNvim](https://github.com/AstroNvim/AstroNvim) v7 distribution for
Neovim 0.13. Search for a task, see which plugin or program handles it, and
open the matching instructions without leaving your file.

The start screen shows the running ApogeeNvim version beside the logo
and the Neovim and AstroNvim versions below it. Narrow windows use a
compact heading so the shortcut letters stay visible.

![ApogeeNvim start screen with versions, Orbit and guide shortcuts](docs/images/home.png)

## Start alongside your current editor

Read the [requirements](docs/INSTALLATION.md#before-you-start) first.
From a local checkout, run these commands in your terminal.

```sh
./bin/install
apogee
```

Choose **Recommended** to detect local tools, **Minimal** for a core
editor, or **Full** to enable every development environment. You can also
select individual languages or import an existing profile. Review the
proposed changes before accepting them. AI integrations start off.

The [optional tools](docs/INSTALLATION.md#optional-tools) checklist offers
file search, a system monitor and document previews. With Python and
`fd` installed, press **Space l v** to select a virtual environment.

Keep the checkout in place and put `~/.local/bin` on PATH. The installer
links the checkout to `~/.config/apogee` and adds `~/.local/bin/apogee`
by default. It refuses to overwrite existing files. Use `apogee .` in a
project. Side-by-side setup leaves your usual `nvim` command alone.

First launch downloads plugins, builds parsers and asks Mason for tools.
The [installation guide](docs/INSTALLATION.md) explains package prompts,
unattended setup and the optional default-editor integration. You can
also [bootstrap from a Git source](docs/BOOTSTRAP.md). For release tags,
use the optional [signature check](docs/BOOTSTRAP.md#verify-a-signed-tag)
with your own trusted Git signing configuration.

## Manage your setup

Run `apogee menu` for the full-screen menu. Use `apogee menu --inline`
to choose an action below your terminal prompt. Both menus show the running
ApogeeNvim version in the top-right corner. Selecting an action clears the
inline menu and starts that action in its usual display mode. The bundled
[Lyra toolkit](vendor/lyra/README.md) provides the menus. Opening a file
goes straight to Neovim without starting the manager.

| Command | Purpose |
| --- | --- |
| `apogee orbit` | [Switch profiles and explore starters](docs/ORBIT.md) |
| `apogee env list` | [Choose environments](docs/ENVIRONMENTS.md) |
| `apogee doctor` | [Find missing prerequisites](docs/INSTALLATION.md) |
| `apogee backup` | [Take a recovery snapshot](docs/RECOVERY.md) |
| `apogee update --check` | [Check for releases](docs/RECOVERY.md) |
| `apogee help` | See available commands |

Press **Shift-o** from the dashboard to open
[Orbit](https://github.com/petergi/orbit-nvim). Apogee includes the
standalone manager and keeps your existing profile choices. Press
**Shift-d** to [review removal](docs/ORBIT.md#remove-and-recover-a-profile)
of a verified clone or starter and **Shift-r** to recover it.

Search local profiles with **/** or press **i** to browse the starter
catalogue. In terminals
with at least 100 columns and 14 rows, Orbit shows the selected profile
or starter beside the list. Narrower windows show the preview below it.

![Orbit starter catalogue with a preview of the selected project](docs/images/orbit-wide.png)

[See the compact layout](docs/images/orbit.png).

## Find a tool

Press **p** on the start screen and search for `debug`. The preview shows
what the plugin does, how to use it and when it loads. Enter opens the guide.
Press **Ctrl-o** to return to your file.

![Plugin explorer filtered to debugging tools](docs/images/plugin.png)

In a file, press Esc and then each key in order. Pause after Space for help.

| Home | In a file | What you can look up |
| --- | --- | --- |
| **O** | **Space p o** | [Orbit profiles](docs/ORBIT.md) |
| **p** | **Space p e** | [Plugins and their purpose](docs/PLUGINS.md) |
| **m** | **Space p t** | [Installed Mason tools](docs/MASON.md) |
| **b** | **Space p k** | [Shortcuts for this buffer](docs/KEYMAPS.md) |
| **d** | **Space p d** | [Documentation browser](docs/GETTING_STARTED.md) |
| **l** | **Space p l** | [Language workflows](docs/PROJECTS.md) |
| **h** | **Space p h** | [Health and missing tools](docs/TROUBLESHOOTING.md) |

The plugin catalogue covers 89 locked plugins and one conditional
integration. Mason manages external programs. Its search shows the programs
installed in your profile. With DevOps enabled, try the `cronstrue`
[30-second example](docs/MASON.md#try-a-tool-in-30-seconds).

## Work on a project

Each guide covers opening a project, editing, running tests and stopping at
a breakpoint. Install the matching runtime or SDK first.

| Project | Language service | Debugger |
| --- | --- | --- |
| [Python](docs/languages/PYTHON.md) | BasedPyright and Ruff | debugpy |
| [Rust](docs/languages/RUST.md) | rust-analyzer | CodeLLDB |
| [Go](docs/languages/GO.md) | gopls | Delve |
| [C# and .NET](docs/languages/DOTNET.md) | csharp-ls | NetCoreDbg |

The [environment guide](docs/ENVIRONMENTS.md#java-kotlin-and-sql) covers Java,
Kotlin and SQL, including separate JDKs for the two language servers.

Start with [your first ten minutes](docs/GETTING_STARTED.md). Keep the
[debug controls](docs/DEBUGGING.md) and [test controls](docs/TESTING.md)
handy. For .NET, [install NetCoreDbg](docs/languages/DOTNET.md#install-the-debugger)
separately.

## Project status

[ApogeeNvim v1.0.0](https://github.com/petergi/ApogeeNvim/releases/tag/v1.0.0)
is the first stable release. It bundles
[Orbit v0.1.0](https://github.com/petergi/orbit-nvim/releases/tag/v0.1.0)
and [Lyra v0.2.0](https://github.com/petergi/lyra-zsh/releases/tag/v0.2.0).

Already using a preview? Run `apogee upgrade --channel stable --check`
to inspect the target. The [upgrade guide](docs/RECOVERY.md#select-an-update-channel)
covers verification, switching channels and rollback.

See the [platform test results](tasks/todo.md) for coverage of Homebrew,
WSL2 and Linux package managers. Contributors can
[repeat the installation checks](CONTRIBUTING.md#platform-checks) on fresh
virtual machines. Read the [known limitations](docs/TROUBLESHOOTING.md#known-limitations),
[changes](CHANGELOG.md), [contributing](CONTRIBUTING.md) and
[security](SECURITY.md).

## Licence and credits

ApogeeNvim is licensed under the [GNU GPL version 3](LICENSE)
(`GPL-3.0-only`). It is an independent configuration built on
[AstroNvim](https://github.com/AstroNvim/AstroNvim) and
[AstroCommunity](https://github.com/AstroNvim/astrocommunity), following
the [AstroNvim template](https://github.com/AstroNvim/template).
Plugins and tools are installed from their upstream projects and retain
their own licences. See the [catalogue](docs/PLUGINS.md) for project links.
