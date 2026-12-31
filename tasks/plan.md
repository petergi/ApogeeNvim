# Architecture and release plan

## Runtime boundaries

- The POSIX launcher sends ordinary file arguments straight to Neovim.
  Explicit management verbs run a Python standard-library command.
- The Zsh interface uses the bundled Lyra modules for menus and keyboard
  navigation. Only selections cross into the manager. Non-interactive
  commands use the same validation and file operations.
- The manager owns installation, discovery, snapshots and portable profiles.
  It never reads private Lua as executable configuration. Neovim loads the
  managed JSON preferences, then applies private overrides.
- AstroNvim supplies defaults. AstroCommunity imports matching language
  packs. Local plugins extend these settings. The working lockfile lives
  in profile state so partial installs leave the distributed pins intact.

## Stages

1. Establish the independent profile, guides and baseline checks.
2. Build the Lyra installer around previews and recoverable configuration.
3. Add Orbit and modular environments. Exercise project selection and
   profile portability with disposable homes.
4. Validate release selection, bootstrap, rollback and failure handling.
5. Check the hosted workflow and verify release tags before distribution.

See [verification and remaining work](todo.md).
