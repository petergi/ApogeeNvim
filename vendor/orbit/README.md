# Bundled Orbit

These [GPLv3](LICENSE) files come from
[Orbit v0.1.0](https://github.com/petergi/orbit-nvim/releases/tag/v0.1.0).
The Python manager, removal module and Zsh picker are unchanged upstream
sources. [SHA256SUMS](SHA256SUMS) covers those three files, the version
and the licence.

Apogee supplies the [launcher](bin/orbit) and
[profile settings](../../lib/manager/orbit_host.py). The picker shares
the existing [Lyra bundle](../lyra/README.md) through a relative link.
No separately installed Orbit command is required.

To update, verify the upstream signed tag, copy the five files listed in
the manifest from that tag and refresh their SHA-256 digests. Compare
the Lyra versions, review the host integration and run the
[contributor checks](../../CONTRIBUTING.md#run-checks).
