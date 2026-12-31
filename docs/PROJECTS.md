# Working on projects

<!-- markdownlint-configure-file {"MD013": {"tables": false}} -->

Open one project per Neovim session. Start in the folder that contains the
project file below. For Python, activate the project's environment first.

| Project | Open the folder with | Start the debugger |
| --- | --- | --- |
| [Python](languages/PYTHON.md) | `pyproject.toml` or main script | `Space d c` → **file** |
| [Rust](languages/RUST.md) | `Cargo.toml` | `:RustLsp debuggables` |
| [Go](languages/GO.md) | `go.mod` or `go.work` | `Space d c` → **Debug Package** |
| [C# and .NET](languages/DOTNET.md) | `.sln`, `.slnx` or `.csproj` | Build → `Space d c` |

## Your first session

1. In the terminal, from the project folder, run `apogee .`. The dot means the
   current folder. The file explorer opens. Press Enter to expand a folder or
   open a file. `Space e` toggles the explorer.
2. Press Esc for Normal mode. Press the keys in order, releasing each one.
   For `Space f f`, press Space, then f, then f. Type part of the filename
   and press Enter. Pause after Space to see the menu.
3. Give the language server a few seconds. This background program reads the
   project so Neovim can complete names, show problems and find definitions.
   Press `Space l i` and look under **Active Clients**. Use `:q` to return.
4. Press `i` to type. Press Esc and enter `:w` to save. Commands starting with
   a colon go in Neovim and end with Enter. Saving normally formats the file.
5. Use `F7` for a shell inside Neovim. Run the commands from your language
   guide there or in a separate terminal. Press `F7` again to hide it. Check
   `:pwd` in Neovim if a command is looking in the wrong folder.

## Next steps

- [Find files, navigate code and format](KEYMAPS.md)
- [Run a test](TESTING.md)
- [Set a breakpoint](DEBUGGING.md)
- [Check active programs](MASON.md)
- [Troubleshoot a project](TROUBLESHOOTING.md)
