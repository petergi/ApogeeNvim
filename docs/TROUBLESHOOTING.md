# Troubleshooting

Press **Space p h** to check profile paths, installed plugins, pending Mason
tools and external programs. A missing SDK matters only for its projects.

## Full Neovim health report

Run `:checkhealth` inside ApogeeNvim for all plugin and Neovim checks.
A graphics protocol error concerns inline previews in that terminal.
Run the check in Kitty to verify graphics support. See
[optional tools](INSTALLATION.md#optional-tools) for the converters.

The Python, Node, Ruby and Perl providers run plugins written for those
hosts. Python editing, tests and debugging here use language tools and
debugpy. You can leave the host providers absent unless a plugin needs
one. Mason also checks package managers for languages you may never use.

The bundled plugins require no LuaRocks builds. ApogeeNvim enables
lazy.nvim's rock support when it finds LuaRocks on PATH or in its existing
profile installation. Restart after installing LuaRocks for a custom plugin.

## Installation checks

Run `apogee doctor` in your shell for missing tools or links. If installation
failed partway, review the last error, fix the missing dependency or
connection problem, then rerun the installer. Downloaded packages can be
reused. See [recovery](RECOVERY.md) for saved checkpoints.

Markdown preview uses npm packages inside the plugin directory. If an older
install lacks them, run the installer with the provisioning option and the
Markdown environment enabled. The builder uses the plugin's Node backend.

## Project checks

1. Run the matching terminal command in the project folder. Fix any build,
   environment or dependency error there first.
2. Confirm the folder with `:pwd` and check `Space l i` in a source file.
   For a missing formatter, see [Using Mason](MASON.md).
3. For a failed test, check `Space T o`. If no tests appear, try one known
   test before running the entire folder.
4. For a missed breakpoint, check that the selected program calls that line.
   Rebuild C# and confirm the debug DLL path. For a debugger that fails to
   launch, open `:DapShowLog` and look at the latest session.

## Missing or inactive plugins

Check **Space p e** first. Inactive entries can be optional, skipped or
superseded. Available plugins load when needed. For a missing active plugin,
open **Space p s** and inspect the installation messages. Check connectivity,
available disk space and build tools before trying another launch.

## Rust tests and TOML

If test discovery reports a deprecated `client.request`, check the installed
`nvim-nio` revision in the plugin manager. The distribution pins the
[upstream fix](https://github.com/nvim-neotest/nvim-nio/pull/34).
An existing plugin checkout may still be on v1.10.1. After applying the
distribution pin, restart and try **Space T t** on a Rust test.

Rust and DevOps request Tombi. If automatic setup is paused, open Mason
with **Space p m**, search for `tombi`, install it and restart the editor.
Check **Space l i** in a TOML file. Tombi handles formatting and hover.
Existing Taplo packages can stay installed. In a Cargo manifest, the
crates plugin can also attach and provide dependency details.

## Known limitations

- JavaScript debugging requires a launch configuration. Installing an
  adapter alone does not define the entry point or source maps.
- F# and Visual Basic have adapter registration only. C# has full language
  integration.
- If a key is missing, open the intended project root and wait for the
  language server. **Space p k** lists mappings available now.
