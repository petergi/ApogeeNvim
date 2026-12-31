# ApogeeNvim contributor guidance

Use the isolated apogee profile. Read the [setup](docs/INSTALLATION.md) and
[contributor checks](CONTRIBUTING.md) before testing. Never run installers in
someone else's Neovim profile. Keep project files and personal settings private.

- Follow AstroNvim v7 defaults, then AstroCommunity, then lua/plugins.
- Extend options and lists. Check existing mappings first. Load features on demand.
- Use conditional loading for optional integrations. Keep workaround comments.
- Keep the catalogue, key reference and README aligned with user-facing changes.
- Treat the lockfile as generated. Do not run plugin maintenance, change installed
  tools or publish anything without authorization.
- Never include credentials, personal paths or local settings in changes.
