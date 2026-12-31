# Preview checklist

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

## Platform results

- **Apple Silicon macOS** passed the editor and manager checks, project
  tests and Homebrew dry runs.
- **Debian 13 ARM64** in a container installed ripgrep, Zsh and
  Neovim with APT.
  The updated planner skips the unsupported Neovim 0.10.4 candidate.
- **Fedora 44 ARM64** passed DNF installation, minimal setup, backup, first
  launch and dashboard resizing in a container.
- **Arch Linux x86-64** passed Pacman installation and the same minimal
  editor checks in an emulated container.

The Arch test needed a container-only workaround for pacman's nested
system call filter under x86 emulation. Package signatures remained
enabled. A native Arch installation still needs a separate test.

## Follow-up

- [ ] Run native WSL2, Fedora, Arch and Intel macOS tests.
- [ ] Test Homebrew installation on a clean Mac and wider package selections
  on fresh Linux machines.
- [ ] With separate consent, test authenticated AI requests using disposable
  project data and each client's own account.

## Orbit backlog

- [ ] Add **Remove install** to the Orbit menu and CLI. Preview the exact
  paths and affected defaults before confirmation. Offer a recoverable
  backup, protect the active profile and leave shared files untouched.
