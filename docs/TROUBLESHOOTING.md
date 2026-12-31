# Troubleshooting

Press **Space p h** to check profile paths, installed plugins, pending Mason
tools and external programs. A missing SDK matters only for its projects.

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

## Known limitations

- Some Rust tests on Neovim 0.13 print a deprecated client.request warning.
  Check the result separately. Launching and debugging the sample succeeded.
- The TOML configuration warns about Taplo deprecation. Migration to Tombi
  needs separate testing.
- JavaScript debugging requires a launch configuration. Installing an
  adapter alone does not define the entry point or source maps.
- F# and Visual Basic have adapter registration only. C# has full language
  integration.
- If a key is missing, open the intended project root and wait for the
  language server. **Space p k** lists mappings available now.
