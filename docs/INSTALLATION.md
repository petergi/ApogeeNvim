# Installation

## Before you start

ApogeeNvim uses Neovim 0.13. The manager uses Python 3.9 or later and
standard-library modules. The menus need Zsh and a UTF-8 terminal. Opening
a file directly uses a small POSIX launcher. No Go compiler is needed to
run the installer.

Have Git, a C compiler, curl, tar, unzip, ripgrep, Node.js with npm and
Python virtual environment support available. The installer can suggest
missing packages. Use a Nerd Font for icons. On macOS, install the Command
Line Tools for the compiler. On Linux, check that your package manager
offers a sufficiently recent Neovim. Each language needs its own runtime.

Check the [platform results](../tasks/todo.md) before choosing automatic
package installation. Native Windows is unsupported. On Windows, use WSL2.

On **Intel Macs**, use the official x86-64 builds of
[Neovim](https://github.com/neovim/neovim/releases/tag/v0.13.0) and
[ripgrep](https://github.com/BurntSushi/ripgrep/releases/tag/16.0.0)
on PATH and choose **Manual** for system dependencies. These builds
passed the first-launch test. The [Intel Homebrew test](https://github.com/petergi/ApogeeNvim/actions/runs/52903923285/job/163785054167)
reached its two-hour limit before Neovim finished installing. Apple
Silicon passed the automatic Homebrew install.

Debian 13 offered Neovim 0.10.4 in testing. If APT reports an older
candidate, the installer leaves Neovim for manual setup. Install Neovim
0.13 or later on PATH before provisioning. If package metadata is missing,
the installer cannot check the candidate in advance.

The plan shows the package mode that applies to this run, the update
channel and the backup reminder. Imported preferences alone never approve
automatic system package changes. The first launch checks out the
distribution's pinned lazy.nvim commit if the manager is missing.
Existing installations keep their current manager.

## Put the checkout in place

Start with a trusted checkout. Keep it where you want it to live, because
the installer links to it. For an alternative starting from a Git source,
read [Bootstrap](BOOTSTRAP.md).

From the checkout, run the installer in a terminal.

```sh
./bin/install
```

1. Choose **Recommended** for the detected tools, **Minimal** for the
   core editor or **Full** for every environment. **Choose environments**
   opens a checklist. **Import a profile** accepts a local TOML file.
2. Move with **j** and **k** or the arrows. Use **Space** to toggle a
   row or group and **Enter** to continue. Press **q** to go back or exit.
3. Keep **Side by side** to preserve the normal editor command. See
   [default routing](#switch-the-default-editor) for the other choice.
4. If any [optional tools](#optional-tools) are missing, select the ones
   you want. Press **Space** to toggle, **Enter** to review or **q** to cancel.
5. Review paths, features and package commands. Confirm the plan. Assisted
   mode asks again before each system command. Declining leaves the tool
   available for manual installation later.

The installer links the checkout to `~/.config/apogee` by default and
its launcher to `~/.local/bin/apogee`. It respects `XDG_CONFIG_HOME`.
Add `~/.local/bin` to PATH if needed. A different file, directory or link
at either location stops installation before any replacement.

## First launch

```sh
apogee
```

First launch downloads plugins and builds parsers. Mason installs programs
for your selected [environments](ENVIRONMENTS.md). Allow several minutes
and network access. Check progress with **Space p h**. Use
[private preferences](CUSTOMIZATION.md) to pause automatic installation.
For .NET debugging, [install NetCoreDbg](languages/DOTNET.md#install-the-debugger).

Open a project from its root directory with `apogee .`. Use `apogee menu`
for the management screen or `apogee help` for terminal commands. To open
a file with the same name as a command, use `apogee -- doctor` for example.

## Review or automate setup

Preview an installation without writing files or running package commands.

```sh
./bin/install --preset recommended --dry-run
./bin/install --env python,rust,go,dotnet --dependencies manual --dry-run
```

For installation without the menu, specify a preset, environment list or
profile. A noninteractive install requires explicit acceptance. The following
example accepts the editor setup and downloads its plugins, parsers and Mason
tools while leaving operating system packages to you.

```sh
./bin/install --preset minimal --dependencies manual --yes --provision
```

- **Manual** prints the missing prerequisites.
- **Assisted** is the default. It offers individual commands in a terminal.
  With `--yes`, system changes are skipped in assisted mode.
- **Automatic** requires an explicit `--dependencies automatic` on the
  command line for package execution, even for an imported profile.
  Review a dry run first. Package managers can affect shared dependencies
  and may prompt for administrator credentials.

The installer suggests Homebrew, apt, dnf or pacman commands where available.
It leaves package manager installation to you. Existing toolchain managers
can also make a step manual. An optional `--font` flag adds a Nerd Font to
the review. Select it in your terminal afterwards. Automatic provisioning
runs inside the apogee profile. Allow more time on slow connections with
`APOGEE_TIMEOUT` in seconds. Set `APOGEE_VERBOSE=1` for full tool output.
Store installation logs privately. The manager's own event log lives under
`apogee/manager/install.log` in the XDG state directory.

### Optional tools

The interactive checklist preselects `fd` when Python is selected and
the tool is missing. You can deselect it. All other extras start unchecked.
Each choice applies only to the current install. Imported profiles and
unattended installs never select extras by themselves.

| Choice | Purpose | Programs |
| --- | --- | --- |
| `fd` | File search and the Python environment picker | fd or fdfind |
| `monitor` | **Space t t** opens a system monitor | bottom (btm) |
| `images` | Convert images for terminal previews | ImageMagick |
| `pdf` | Render PDF pages | Ghostscript and images |
| `latex` | Render math | Tectonic or pdflatex and PDF support |
| `mermaid` | Render diagrams | Mermaid CLI, a browser and images |

Preview the commands for selected extras from the checkout.

```sh
./bin/install --extras fd monitor images pdf latex mermaid --dry-run
```

The plan includes missing dependencies once. The usual manual, assisted
and automatic package rules still apply. If a package has no entry for
your system, follow the manual hint. Run `apogee doctor` to check which
commands are available. Missing extras do not fail this check.

Use a graphics-capable terminal such as Kitty for previews. The first
LaTeX conversion may download packages. Mermaid needs a compatible
browser. On macOS, ApogeeNvim can use Google Chrome in Applications for
Mermaid when `PUPPETEER_EXECUTABLE_PATH` is unset. Other tools keep their
own browser choices.

### Switch the default editor

Choose the default option in the installer. Then run the following command
and review the line it prints.

```sh
apogee shell
```

Add that line to your Bash or Zsh startup file to opt in. Apogee never
edits it for you. The helper defines a shell function named `nvim` and
an `nvims` profile picker. Check existing aliases first. Setting
`APOGEE_CTRL_N=1` before sourcing enables the optional Zsh **Ctrl-n**
shortcut. An explicit NVIM_APPNAME takes priority.

[Orbit](ORBIT.md) changes the default and remembers project choices for
shells using this integration. Remove the line and open a new shell to
stop using the helper. Your original Neovim files stay where they are.

### Appearance

The installer and Orbit use the terminal palette by default. Set
`APOGEE_THEME` to `dark`, `light` or `mono` in the environment to select
the menu accent. NO_COLOR disables colours. The editor theme is controlled
separately by [customization](CUSTOMIZATION.md).

## Check, repair or disconnect

```sh
apogee doctor
apogee repair --dry-run
apogee uninstall --dry-run
```

Doctor is read-only. Repair recreates missing managed links and the shell
helper. If the launcher itself is missing, use the checkout's `bin/apogee`
to run repair. To proceed after a preview, omit the dry-run flag and
confirm the change. Uninstall disconnects the managed links while keeping
the checkout, packages, data and recovery points. A failed configuration
change restores the previous setup. System packages and downloaded tools
remain available. See [backups and updates](RECOVERY.md).
