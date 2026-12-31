# Security and privacy

## Before opening a project

Review the checkout and its dependencies before launching. Startup can
download and run third-party code. The lockfile records plugin revisions.
Mason tools, parsers, project dependencies and system runtimes have separate
installation paths and lifecycles.

ApogeeNvim uses its own Neovim profile. It still runs with your user account's
file and network access. Project-local lazy.nvim specifications are disabled.
Language servers, build systems, tests and debuggers can execute project code.
Use a separate, restricted environment for untrusted repositories.

Keep private preferences in the ignored local.lua file. It executes at
startup. Use your normal credential manager for secrets. AI integrations
are opt-in. Check the destination and selection before sending code.

## Profiles and backups

Review Orbit starter code before launching it. Orbit records the downloaded
commit in its registry. A template’s revision helps with review and does
not establish the author’s identity.

Use [signature verification](docs/BOOTSTRAP.md#verify-a-signed-tag) when
you have a trusted signing configuration. Otherwise use an independently
reviewed full commit ID. An update checks the selected commit before
activating a new checkout. The optional signature check applies to one run.

Run the installer as your normal account. Review individual package
manager commands before granting privileges. A TOML profile selects
preferences, but cannot grant unattended permission to install system
packages. An installation can run private Lua during provisioning.

Snapshots can include executable settings, custom editor paths, local
preferences and shell integration. Keep them private and restore only your
own trusted snapshots. Record validation helps catch damaged files. It
cannot authenticate who wrote a backup or freeze an existing checkout.
See [recovery](docs/RECOVERY.md) for the limits.

## Supply chain checks

A new installation checks out the pinned lazy.nvim commit before loading
it. Existing plugin managers stay in place. CI checks all plugin pins,
compares the bundled Lyra files with the reviewed checksum list, checks
GitHub Actions workflows and scans Git history for secrets.

Mason downloads, system package repositories, external starters, project
builds and parsers have their own trust requirements. The Markdown preview
build skips npm lifecycle scripts and uses a frozen npm install when an
npm lockfile exists. A checkout that only supplies a Yarn lockfile still
uses npm resolution. Review those dependencies separately.

## Report a vulnerability privately

Use [GitHub’s private reporting form](https://github.com/petergi/ApogeeNvim/security/advisories/new)
for this repository. Include the release or commit, operating system,
expected behaviour and what you observed with a minimal sample. For
terminal issues, include the Zsh and terminal versions.

Keep sensitive details out of public issues. Remove credentials, private
paths, repository names and personal data from examples and logs. Revoke
any exposed credential. The current preview is the focus for fixes.
