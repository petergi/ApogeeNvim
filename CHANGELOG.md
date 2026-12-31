# Changelog

## 1.0.0

ApogeeNvim’s first stable release includes the editor, installer and
profile manager from v0.4.1. Existing keys and profile locations stay
the same. The stable update channel now resolves to a signed release.

- Explore plugins, Mason tools, keybindings and debugging guides in Neovim.
- Use Orbit v0.1.0 to switch profiles, keep project defaults and recover
  removed clones or starters. Lyra v0.2.0 powers the terminal menus.
- Review the [upgrade and rollback steps](docs/RECOVERY.md) and
  [tested platforms](tasks/todo.md) before installing.

## 0.4.1 preview

- Show the running ApogeeNvim version in the upper-right corner of the
  full-screen and inline workspace menus.

## 0.4.0 preview

- Bundle [Orbit v0.1.0](https://github.com/petergi/orbit-nvim/releases/tag/v0.1.0)
  and retain Apogee’s existing profile registry, snapshots and launcher.
- Add **Shift-d** and **Shift-r** to archive and recover verified clones
  and starter installations. Keep plugins, caches and state intact.
- Protect recovery records during installation rollback. Reject snapshots
  whose entry point no longer works.
- Check the bundled runtime during bootstrap and upgrades.

## 0.3.0 preview

- Offer optional search, monitoring and preview tools during setup.
- Pin the Python environment picker and document **Space l v**.
- Let Mermaid use installed Chrome on macOS for diagram previews.
- Detect existing LuaRocks support and update the file operation integration
  for Neovim 0.13.

## 0.2.2 preview

- Keep dashboard shortcuts visible when the terminal narrows or changes size.
- Use the nvim-nio fix for Rust test discovery on Neovim 0.13.
- Request Tombi for TOML files and leave existing Taplo installations on disk.
- Skip APT's Neovim package when the local candidate is older than 0.13.
- Document Java, Kotlin and SQLite project checks and separate server JDKs.

## 0.2.1 preview

- Show the running ApogeeNvim version beside the new start screen logo.
- Show the Neovim and AstroNvim versions below it without adding a row.
- Check all three versions in the editor smoke test.

## 0.2.0 preview

- Added an inline workspace menu while retaining the full-screen default.
- Show profile counts and starter details alongside Orbit in wide terminals.
- Keep search and selection when a resize switches the layout.
- Bundled Lyra 0.2.0 with inline rendering and cancellable reports.

## 0.1.2 preview

- Pin the initial plugin manager and support signed release verification.
- Record starter revisions and isolate Git and editor environments.
- Show effective package consent, validate saved records and check permissions.
- Check workflow policy, repository history and bundled Lyra 0.1.2 files.
- Add private reporting guidance and credit the origins of Lyra.

## 0.1.1 preview

- Bundled Lyra 0.1.1 and switched menu actions to named Zsh functions.
- Restored earlier selections when leaving the custom checklist without saving.
- Stopped setup and Orbit when terminal setup fails.

## 0.1.0 preview

- Added an independent AstroNvim v7 profile for Neovim 0.13.
- Added guided Lyra setup, manual and automated dependency modes,
  portable preferences, backups, rollback and release channels.
- Added Orbit for switching, discovering and cloning profiles, selecting
  a default editor and installing starter configurations.
- Added modular environment choices and headless provisioning checks.
- Documented all locked plugins, Mason programs, editing shortcuts,
  and workflows for Python, Rust, Go and C#.
- Added a dashboard, searchable guides, health checks and automated tests.

Check [installation requirements](docs/INSTALLATION.md) and
[known limitations](docs/TROUBLESHOOTING.md#known-limitations).
