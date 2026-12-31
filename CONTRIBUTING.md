# Contributing to ApogeeNvim

Start with the [installation guide](docs/INSTALLATION.md). Use the apogee
profile and disposable projects when testing. Keep changes focused and
describe the result you expect a user to see.

## Where to make a change

- Check the pinned AstroNvim defaults and AstroCommunity packs first.
- Select packs in [community.lua](lua/community.lua). Put overrides under
  [lua/plugins](lua/plugins), grouped by topic. Extend existing option lists.
- Add a guide for each plugin in [PLUGINS.md](docs/PLUGINS.md). Match the
  plugin name exactly. Keep the linked heading, purpose, **Try** action
  and **Setup** line. The explorer reads those fields at runtime.
- Keep the four columns of the [Mason tables](docs/MASON.md) intact.
  The picker uses the package name, mode, shortcut and explanation.
- Check the live key list before adding shortcuts. Update the
  [key reference](docs/KEYMAPS.md) and [README](README.md).
- Leave the generated lockfile alone except for intentional plugin changes.

## Management code

Use the Zsh files in [lib/terminal](lib/terminal) for menu interactions and
[lib/manager](lib/manager) for validation, previews and file operations.
Test changes with a disposable home directory and fake package managers.
Keep the bundled [Lyra](vendor/lyra/README.md) files in sync with upstream.
Use the [bundled Orbit update guide](vendor/orbit/README.md) to refresh
the shared profile manager. Keep host-specific settings in
[orbit_host.py](lib/manager/orbit_host.py).
The [architecture](tasks/plan.md) explains the loading and state boundaries.

## Run checks

From the checkout, use Zsh, Python 3.9+, ShellCheck, StyLua, Selene and
markdownlint.
The last three are available in the apogee Mason bin directory after
provisioning. Add that directory to the test shell's PATH if needed.

```sh
python3 tests/check.py
python3 -B -m unittest discover -s tests -v
shellcheck bin/install bin/apogee bin/bootstrap tests/platform/*.sh
stylua --check .
selene init.lua lua tests lib/provision.lua
markdownlint *.md docs tasks --ignore CLAUDE.md
```

After first launch with default preferences and Mason installations complete,
run the editor check from the same directory.

```sh
apogee --headless -n -i NONE --cmd 'set lines=40 columns=120' -S tests/smoke.lua
```

Open the dashboard in an interactive terminal as well. Search each changed
menu, press Enter, and confirm the guide and **Ctrl-o** return path. Report
the system you tested and any limitations. Keep local preferences, project
data and identifying details out of changes. Read [security](SECURITY.md)
before sharing diagnostics.

## Platform checks

Use **Actions** on GitHub and choose **Run workflow** on a reviewed branch.
These tests install system packages. Keep them on disposable runners.

- [Platform installs](.github/workflows/platforms.yml) runs three checks
  by default. **mac** uses Homebrew on Apple Silicon. **wsl** installs
  packages on Ubuntu under WSL2 and exercises the Orbit manager and menus.
  **intel-editor** uses verified upstream
  binaries to launch a minimal profile with Mason provisioning paused.
  Select **intel-brew** separately to try the slower Intel source builds.
  That optional job has a two-hour limit.
- [Linux guest installs](.github/workflows/linux-guests.yml) boots Fedora and
  Arch on KVM. The runner checks each image against a pinned SHA-256 digest.
  When an image rotates off its mirror, check the distribution's published
  checksum before updating both the URL and digest in
  [the VM script](tests/platform/vm.sh).

Each package job previews the plan, installs packages and checks the
journal for failures. It runs the selected programs, checks the launcher
with a clean Neovim session and verifies that the next preview requests
no more packages.
Use the editor check above to exercise plugins and the dashboard.

Authenticated AI checks stay outside CI. With the account owner's permission,
use a disposable project and an isolated AI-enabled profile. Start each client
from its editor command and check a short, fixed reply with tools disabled.
Record the result without saving account information or transcripts.
