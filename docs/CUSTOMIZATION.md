# Customization

Use [environments](ENVIRONMENTS.md) for portable settings. A local Lua
file can override editor options on this machine. To hide the Orbit entry
and shortcut inside the editor, set `orbit = false` in the returned table.

## Private preferences

Copy [local.example.lua](../local.example.lua) to `local.lua` next to
`init.lua`. Edit the copy and restart ApogeeNvim. Git ignores the local file.
It runs Lua code at startup, so only use preferences you trust.

```lua
return {
  colorscheme = "rose-pine",
  ai = false,
  auto_install = false,
  skip_packs = { "swift", "helm" },
}
```

This chooses Rose Pine and pauses automatic Mason provisioning. It also
skips the Swift and Helm imports. Existing tools remain installed. To keep
automatic provisioning, omit the auto_install line. The normal theme is
astrotheme. Catppuccin is also available.

If the file contains a syntax error, an unknown option or a value of the
wrong type, ApogeeNvim warns at startup and pauses Mason provisioning.
Compare your file with the example and restart after correcting it.

## Language packs

The [community imports](../lua/community.lua) use these pack names.

- lua, rust, python, go, cpp, swift and bash
- typescript, vue, biome, json, yaml, toml and xml
- markdown, docker and helm

The distribution also provides cs, graphql and html-css. The Rust pack
imports TOML and Vue imports TypeScript. Skip both members of a pair to
avoid an indirect import. A skipped pack can still have an installed
language server. Inspect actual connections with **Space l i**.

## AI tools

The default is off. Set `ai = true` in local.lua to allow optional clients.
Each integration needs its own installed and authenticated CLI. Start an
interactive session after changing the setting.

- **Space a c c** toggles Claude Code. **Space a c b** adds the current file.
- **Space a x c** toggles the Codex terminal. **Space a x b** adds a file.
- In Visual mode the final **s** sends a selection. Review the text, project
  and provider before sending anything. The optional Mason ACP adapters are
  independent of these shortcuts.

## Extending the distribution

AstroNvim supplies the baseline. AstroCommunity modules load next. The files
under [lua/plugins](../lua/plugins) extend those settings by topic. Check
[the plugin guide](PLUGINS.md) before adding a second tool for the same job.
