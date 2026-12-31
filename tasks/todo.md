# Release checklist

## Tested

- [x] Check isolated paths, collision handling and original-profile safety.
- [x] Exercise Lyra, Orbit and editor menus at narrow terminal sizes.
- [x] Check all locked plugin names and the Mason reference.
- [x] Exercise Python, Rust, Go and C# applications, tests and breakpoints.
- [x] Verify backups, failed-setup recovery, export and import.
- [x] Exercise real macOS and Linux first launches in disposable homes.
- [x] Check script syntax, documentation, formatting and private data.
- [x] Check dashboard versions, shortcut visibility and resizing down to 32 columns.
- [x] Run a Rust test in Neotest before and after the nvim-nio fix.
- [x] Check Tombi formatting with Taplo installed. Check Rust and DevOps separately,
  together and disabled.
- [x] Build and run Java and Kotlin samples. Verify definitions with both
  language servers in one editor. Check [JDK settings](../docs/ENVIRONMENTS.md#when-the-java-and-kotlin-servers-need-different-jdks).
- [x] Run a SQLite query and verify sqls formatting and table discovery.
- [x] Check Claude Code and Codex command registration with AI off and on.
  Run the CLIs in version-only mode without accounts or prompts.
- [x] With explicit permission, start Claude Code and Codex through their
  Apogee terminal commands in a disposable project. Each signed-in client
  returned the expected text for one tool-free request. This checked the
  clients in single-response mode. Interactive editing, diff review and
  automatic tool use were outside the test.

- [x] Verify the signed v1.0.0 tag and upgrade from v0.4.1 through the
  stable channel. Roll back and repeat with signature verification.
  Recover an archived profile and check its default and snapshot.

## Platform results

The [hosted tests](../CONTRIBUTING.md#platform-checks) run real package
managers on fresh virtual machines. They use a clean Neovim launch to check
the profile and editor version. The plugin and project tests above run
separately.

### macOS

- **Apple Silicon** passed editor and project checks locally. A fresh
  [Homebrew runner](https://github.com/petergi/ApogeeNvim/actions/runs/52915525879/job/163822995478)
  installed Neovim, ripgrep, fd and bottom.
- **Intel macOS** passed a [minimal first launch](https://github.com/petergi/ApogeeNvim/actions/runs/52915525879/job/163822995473)
  using the official x86-64 builds of Neovim and ripgrep. The test verified
  plugin startup, the dashboard and the Plugin Explorer shortcut with Mason
  provisioning paused.
  The separate [Intel Homebrew run](https://github.com/petergi/ApogeeNvim/actions/runs/52898939754/job/163768712671)
  reached its 25-minute limit while building CMake. The
  [extended Homebrew test](https://github.com/petergi/ApogeeNvim/actions/runs/52903923285/job/163785054167)
  reached its two-hour limit before Neovim finished installing. Homebrew
  also reported an existing `idle3.15` link during Python setup. Automatic
  Homebrew installation on Intel remains unverified. Use the official
  binaries and select **Manual** for system dependencies.

### Linux and WSL2

- **Debian 13 ARM64** installed the selected dependencies in a fresh
  container, including Go, Node, npm, Python virtual environments, fd,
  ImageMagick and Ghostscript. APT offered Neovim 0.10.4. The installer
  correctly left the editor for manual setup.
- **Fedora 44** passed the DNF installation and launcher checks in a
  [fresh x86-64 VM](https://github.com/petergi/ApogeeNvim/actions/runs/52915529028/job/163823006518).
  ARM64 containers also covered Go, Python, document previews, backups,
  first launch and dashboard resizing.
- **Arch Linux x86-64** passed [the same checks in a fresh VM](https://github.com/petergi/ApogeeNvim/actions/runs/52915529028/job/163823006756).
  Pacman ran with its standard security settings. An earlier emulated
  container required a workaround for nested system call filtering.
- **WSL2 x86-64** passed in [Ubuntu 24.04 on a Windows runner](https://github.com/petergi/ApogeeNvim/actions/runs/52915525879/job/163822995092).
  The job verified the WSL2 kernel and launched Neovim through Apogee.
  It supplied a verified Neovim 0.13 binary before running the installer.
  APT installed the remaining prerequisites and the selected preview tools.
  All 18 Orbit tests passed, including workspace menu resizing, profile
  removal, recovery and rollback.

## Orbit

- [x] Share the standalone manager and picker with Apogee.
- [x] Preview removal of verified clones and starters, including affected
  paths and preferences. Keep the original configuration recoverable.
- [x] Check cancellation, removal, recovery and rollback in disposable
  profiles. Preserve the main installation and existing runtime data.
