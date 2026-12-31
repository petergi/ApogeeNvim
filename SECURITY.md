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

Review Orbit starter code before launching it. Only use bootstrap and
update sources you trust. Pin a reviewed commit when reproducibility
matters. The updater checks the fetched commit ID. It does not verify
the publisher's signature. See [recovery](docs/RECOVERY.md) for backup
contents. Snapshots can contain settings and local paths. Keep them private.

## Reporting a problem

Report suspected vulnerabilities privately to the maintainer through the
channel where you received this checkout. Include the revision, platform,
steps using a minimal example, and expected and actual results. Remove
credentials, private repository names, local paths and project contents
from examples, screenshots and logs. Avoid public reports with sensitive
details. Revoke any credential that has already been exposed.
