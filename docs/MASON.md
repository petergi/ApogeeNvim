# Mason tools

Your [environment selection](ENVIRONMENTS.md) determines which tools
ApogeeNvim requests. This reference also covers optional packages.
Check **Space p t** for your actual inventory.
Project settings and file type affect which installed programs run.

Press **Space p t** in Normal mode, or **m** on the start screen. Type
`cron`, `Python`, `debug` or an executable name like `dlv`. Use the arrow
keys to move. The preview explains what to do with the selected tool.

- **Enter** opens this guide at that tool. Use `Ctrl-o` to return to
  your previous file. Opening a row never runs the example.
- **Esc** closes the list. **Space p g** opens the guide from the top.
- **Space p m** opens Mason itself. Use this to inspect installations.

Press Esc before using a Normal mode shortcut. Press each key in sequence.
For a command starting with `:`, type the whole line in Neovim and press Enter.
For builds, tests and debugging, see [Working on projects](PROJECTS.md).

<!-- markdownlint-configure-file {"MD013": {"tables": false}} -->

![Searching the Mason tool list for cron](images/tools.png)

## Try a tool in 30 seconds

This example uses `cronstrue` from the **devops** environment. If it is
absent, enable that environment and let Mason finish setting it up.

In Mason, highlight `cronstrue` and press Enter. **Executables** gives you
the command name. Press `q` to close Mason. Now type this in Neovim.

```vim
:!cronstrue '*/15 * * * *'
```

You should see **Every 15 minutes**. Press Enter to return to your file.
The `:!` prefix runs a shell command. The quotes keep the asterisks and spaces
together. This explains a schedule without scheduling a job.

| Try this in Neovim | What happens |
| --- | --- |
| `:!cronstrue '0 9 * * 1-5'` | Prints **At 09:00 AM, Monday through Friday**. |
| `:read !cronstrue '*/15 * * * *'` | Inserts **Every 15 minutes** below the cursor. Press `u` to undo. |
| `:echo exepath('cronstrue')` | Shows which copy Neovim finds. An empty result means it cannot find the executable. |

Mason adds its programs to Neovim's search path when it loads. A separate
terminal can find a different copy. If a command is missing on the start
screen, open Mason once, close it and check the path again.

## Which tools are working on this file?

A check mark in Mason means **installed**. A language server runs in the
background to provide features like code completion. A linter reports
problems. A formatter changes the text. A debug adapter connects Neovim's
debug controls to a program. Each has a different place to check.

| I want to… | Use | Look for |
| --- | --- | --- |
| See connected language servers | `Space l i` | **Active Clients**. Check the attached buffers. Enabled configurations can include other languages. Close with `:q`. |
| See formatters, checks and fixes | `Space l I` or `:NullLsInfo` | Capital i. The none-ls plugin appears as `null-ls`. It connects command-line tools to Neovim. Close with `q`. |
| Understand a warning | `Space l d` then `Space l a` | Read the problem, then see any fixes at the cursor. |
| Follow a function call | `gd` then `Ctrl-o` | Jump to its definition and back. Use `K` for documentation. |
| Format the current file | `Space l f` | Review the result. `u` undoes an edit. `Space u f` toggles formatting on save for this file. |
| Inspect a failed debug launch | `:DapShowLog` | Read the newest entries for the executable or path that failed. |
| Check a command's working folder | `:pwd` | The directory used for relative paths such as `project.yml`. |

**Try this in a Python project.** Activate its environment before starting
Neovim. Open a disposable Python file. Look for `basedpyright` and `ruff`
with `Space l i`, then `black` and `isort` with `Space l I`. Type
`answer=  42` and press Esc, then `Space l f`. You should see `answer = 42`.
Save the file. Put the cursor on that assignment, press `Space d b` to set a
breakpoint and `Space d c` to choose **file**. Press `Space d o` to step
one line or `Space d c` to continue.

## How to read the tool list

The menu reads installed names from Mason each time it opens. The tables
below supply the shortcuts, groups and explanations. A new package shows
as **Unlisted** until it has a row here. A removed package disappears from
the menu. The guide also covers some tools outside Mason in the text.

| When | Meaning |
| --- | --- |
| Auto | Open a matching file and allow the server or checker time to start. The listed key uses or inspects its work. |
| Save | Formatting runs on save when enabled. Use the listed key to try it now. |
| Project | Needs a matching project, file location or configuration. |
| Debug | Starts when you launch a program or test with the debugger. |
| Command | A Neovim plugin provides this command. It may edit or create files. |
| Manual | You run this shell command yourself. |
| Off | The automatic integration is disabled. You can still use the executable manually. |
| Setup | Requires another tool, client or configuration to be useful here. |

**For commands containing `%:S`**, open the source file and save it first.
Neovim substitutes the current filename and quotes it for the shell, even
when the name contains spaces. These checks read the saved file. A nonzero
exit code can mean the tool found a problem. Read the output above it.

## Project tools

### Python

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `basedpyright` | Auto | `gd` | Jump from a Python call to its definition. Hover with `K` for types. |
| `ruff` | Auto | `Space l a` | On an unused import, look for a quick fix. Ruff formatting is disabled here. |
| `black` | Save | `Space l f` | Format Python spacing and layout. |
| `isort` | Save | `Space l f` | Group and sort imports. Try putting `import sys` above `import os`. |
| `debugpy` | Debug | `Space d c` | Open your entry script and choose **file**. Use `Space T d` inside a test. |
| `pyrefly` | Off | `:!pyrefly check %:S` | Run an extra type check on the saved file. BasedPyright handles live checks. |
| `ty` | Off | `:!ty check %:S` | Get a second opinion about types without enabling another server. |
| `vulture` | Manual | `:!vulture %:S` | Find possibly unused code. Check callers in other files before removing anything. |

Mason supplies the debugger's own Python environment. Your project environment
supplies the packages the program imports. See [Python](languages/PYTHON.md)
for interpreter selection and tests.

### Rust

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `rust-analyzer` | Auto | `gd` | Open a Cargo project and follow a Rust function. Formatting goes through rustfmt. |
| `codelldb` | Debug | `:RustLsp debuggables` | In a Rust file, pick the build entry with your binary name. CodeLLDB launches it. |
| `bacon-ls` | Setup | `Space l i` | The client can attach as `bacon_ls`. Additional diagnostics require Bacon and its export file. |

Bacon is optional. You can use the
[normal Rust workflow](languages/RUST.md) without it. Cargo, rustc, rustfmt
and Clippy come from the Rust toolchain. ApogeeNvim requests rust-analyzer
through Mason.
The [Rust override](../lua/plugins/rust.lua) lets the plugin locate CodeLLDB's
bundled library.

### Go

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `gopls` | Auto | `Space l r` | Rename a Go symbol across the module. Review the edits before saving. |
| `goimports` | Save | `Space l f` | Add a missing import for `fmt.Println` or remove unused imports. |
| `delve` | Debug | `Space d c` | Choose **Debug Package** for a main package. The executable is `dlv`. |
| `gomodifytags` | Command | `:GoTagAdd json` | Put the cursor on a struct field to add a JSON tag. |
| `gotests` | Command | `:GoTestAdd` | On a saved function, generate test cases in a sibling `*_test.go` file. Fill in the expected results. |
| `iferr` | Command | `:GoIfErr` | On a saved line assigning `err`, insert an error check below it. |
| `impl` | Command | `:GoImpl io.Reader` | On a struct declaration, generate a `Read` method stub. Replace its placeholder body. |

Try the generators one at a time in a disposable file. Save the source before
each command. The Go toolchain builds and runs your code. To debug a single
test, use `Space T d` inside it. See [Go](languages/GO.md) for larger apps.

### C# and .NET

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `csharp-language-server` | Auto | `gd` | Open a C# file from the solution folder. Look for `csharp_ls` and follow a method call. |
| `csharpier` | Save | `Space l f` | Format C# code. This setup excludes C# from clang-format and disables formatting by `csharp_ls`. |

**Debugging .NET** uses `netcoredbg` from PATH, outside Mason.
Build with the .NET SDK first. Press `Space d b`, then `Space d c`, choose
**NetCoreDbg: Launch** if prompted and supply the app's debug DLL. The
[.NET guide](languages/DOTNET.md) covers DLL selection and VSTest.
See the [debugger setup](languages/DOTNET.md#install-the-debugger) for ARM64.

### Optional Java, Kotlin and SQL

These [environments](ENVIRONMENTS.md) add parsers and language servers.
Java and Kotlin need a working JDK. SQL support does not provision a database.

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `jdtls` | Project | `Space l i` | Look for jdtls in a Java project with a Maven or Gradle build. |
| `kotlin-language-server` | Project | `Space l i` | Look for kotlin_language_server in a Kotlin project. |
| `sqls` | Auto | `Space l i` | Look for sqls in an SQL file. Database-aware completion needs separate configuration. |

## More tools

### Cron schedules

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `cronstrue` | Manual | `:!cronstrue '*/15 * * * *'` | Explain a cron schedule in English. See the first example for inserting the result in your notes. |

### Neovim and Lua

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `basics-language-server` | Auto | `Space l i` | Look for `basics_ls`. Start typing a path or a word used elsewhere in the buffer for completion suggestions. |
| `tree-sitter-cli` | Manual | `:!tree-sitter --version` | Check the parser build tool. Neovim uses compiled parsers for highlighting and understanding code structure. |
| `lua-language-server` | Auto | `K` | Hover over a Lua function for its signature and documentation from `lua_ls`. |
| `stylua` | Save | `Space l f` | Reformat a Lua file according to the project's StyLua settings. |
| `selene` | Auto | `Space l d` | Read a Lua warning, such as an unused local variable. The project's `selene.toml` controls the rules. |

### Markdown and data files

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `marksman` | Auto | `gd` | Follow a Markdown link to its target. With the server attached, `Space l z` starts a separate browser preview and `Space l Z` stops it. |
| `markdownlint` | Auto | `Space l d` | Read Markdown style warnings. This tool can also fix some spacing and list issues during formatting. |
| `tombi` | Auto | `Space l f` | Format a TOML file. Use `K` for hover or a dependency popup in `Cargo.toml`. |
| `taplo` | Manual | `Space l i` | Previous TOML server. ApogeeNvim leaves the package on disk and uses Tombi for editing. |
| `json-lsp` | Auto | `Space l d` | Read JSON errors from `jsonls`. A matching schema also supplies key suggestions. |
| `yaml-language-server` | Auto | `Space l i` | Look for `yamlls` in YAML files. With a schema, hover over a key for its meaning. |
| `yamllint` | Auto | `Space l d` | Inspect indentation, spacing or repeated-key warnings in YAML. |
| `lemminx` | Auto | `Space l d` | Inspect an unclosed tag in XML or SVG. Use `Space l f` to format. |

Taplo still attached in the sample TOML file. The installed Neovim language
server configuration warns that this integration is deprecated and recommends
Tombi. That is a future migration to consider.

### Web and GraphQL

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `html-lsp` | Auto | `K` | Hover over an HTML element. The `html` server supplies editing help and leaves formatting to other tools. |
| `css-lsp` | Auto | `K` | Hover on a CSS property for documentation from `cssls`. Its own formatting is disabled here. |
| `cssmodules-language-server` | Project | `gd` | Follow an imported CSS Modules class from JavaScript or TypeScript to the stylesheet. Look for `cssmodules_ls`. |
| `emmet-language-server` | Auto | `Space l i` | Look for `emmet_language_server` in HTML, JSX or CSS. Try typing `ul>li*3` in HTML and inspect completion suggestions. |
| `vtsls` | Auto | `gs` | From a JavaScript or TypeScript call, jump to the source definition. Use `Ctrl-o` to return. |
| `vue-language-server` | Project | `Space l i` | In a Vue component, look for `vue_ls` alongside `vtsls` for template and script support. |
| `angular-language-server` | Project | `Space l i` | In an Angular or Nx workspace, look for `angularls` when editing a component or template. |
| `graphql-language-service-cli` | Project | `Space l i` | Look for `graphql` in a GraphQL project with the library and a schema configuration such as `.graphqlrc`. |
| `biome` | Project | `Space l I` | Check formatting sources for JS, TS, CSS, JSON or GraphQL. A Biome project can also start the `biome` language server. |
| `prettierd` | Save | `Space l f` | Format HTML, CSS, Markdown, YAML or other web files with Prettier. |
| `js-debug-adapter` | Setup | No launch entry | This installation has the JavaScript debugger executable. The TypeScript sample had no default debug target. |

Several formatters can appear for one file. For example, Biome and
prettierd both appear for TypeScript here. `Space l f` requests the
configured formatting for that file. It does not select a particular
program from the list. Check the result before saving.

### Shell and containers

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `bash-language-server` | Auto | `Space l i` | Look for `bashls` in a Bash or sh script. Your config deliberately excludes Zsh. |
| `shellcheck` | Auto | `Space l d` | Read shell warnings through `bashls`. For a one-off check, use `:!shellcheck %:S`. |
| `shfmt` | Save | `Space l f` | Format a shell script through `bashls`. Preview the command-line diff with `:!shfmt -d %:S`. |
| `beautysh` | Manual | `:!beautysh --check %:S` | Check Bash formatting without rewriting the file. Keep the `--check` flag. |
| `bash-debug-adapter` | Debug | `Space d c` | Open a Bash script detected as `sh` and look for **Bash: Launch file**. |
| `docker-language-server` | Auto | `Space l i` | Look for `docker_language_server` in a Dockerfile or Compose file. |
| `hadolint` | Auto | `Space l d` | Read Dockerfile warnings, such as a base image without a version tag. |
| `helm-ls` | Project | `Space l i` | Open a chart template under `templates/` in a folder with `Chart.yaml` and look for `helm_ls`. |

ShellCheck and shfmt can work through the Bash language server even when
`Space l I` shows neither. The same idea applies to rustfmt in Rust.

### C, C++ and assembly

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `clangd` | Auto | `gd` | Follow C or C++ definitions. A project's `compile_commands.json` gives clangd its include paths and flags. |
| `clang-format` | Save | `Space l f` | Format C, C++ or protocol buffer code. Check `Space l I` for `clang_format`. |
| `clang-tidy` | Manual | `:!clang-tidy --checks=modernize-use-nullptr %:S --` | Check a self-contained C++ file for old null pointer syntax. The final `--` uses no extra compiler flags. |
| `cpplint` | Manual | `:!cpplint %:S` | Print C++ style warnings for the saved file. |
| `cpptools` | Debug | `Space d c` | The `cppdbg` adapter supplies **Launch file**. On macOS, try CodeLLDB's **LLDB: Launch** for a compiled C++ executable. |
| `asm-lsp` | Auto | `Space l i` | Open an assembly file detected as `asm`. Look for `asm_lsp` and try hovering on an instruction. |
| `asmfmt` | Save | `Space l f` | Format assembly in the Go assembler dialect. Check the result closely for other dialects. |

### Build tools, Protobuf and Nix

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `autotools-language-server` | Project | `Space l i` | Look for `autotools_ls` in a Makefile, Automake or Autoconf project. |
| `api-linter` | Manual | `:!api-linter %:S` | Check a saved `.proto` file against Google's API design rules. |
| `alejandra` | Save | `Space l f` | Format a Nix expression in a `.nix` file. |

### Git and GitHub Actions

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `actionlint` | Project | `Space l d` | Read workflow syntax and expression errors in YAML under `.github/workflows/`. |
| `zizmor` | Project | `Space l i` | Look for `zizmor` on a workflow or action file. Use `Space l d` to inspect a reported risk. |
| `commitlint` | Project | `Space l I` | In a Git commit message, look for this checker. The repository needs commit rules for meaningful feedback. |

### Xcode and Swift

The Swift pack uses Apple's `sourcekit` for editing. Run these separate tools
in the relevant project folder. The examples inspect existing files.

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `xcodegen` | Manual | `:!xcodegen dump --type summary` | Read a `project.yml` spec and show the project and targets without generating a project. |
| `xcodeprojectcli` | Manual | `:!xcp list-targets` | List targets in the current folder's Xcode project. The executable is `xcp`. |
| `xcbeautify` | Manual | `:!xcbeautify < build.log` | Read an existing Xcode build log named `build.log` and show a cleaner summary. |
| `xcode-build-server` | Setup | `:!xcode-build-server --help` | Inspect the options for connecting SourceKit to an Xcode workspace through `buildServer.json`. |

### AI adapters

| Package | When | Try this | What to expect |
| --- | --- | --- | --- |
| `claude-agent-acp` | Setup | No binding | An Agent Client Protocol adapter. The optional Claude Code plugin opens with `Space a c c`. |
| `codex-acp` | Setup | No binding | An Agent Client Protocol adapter. The optional Codex terminal opens with `Space a x c`. |

See [AI tools](CUSTOMIZATION.md#ai-tools) for the regular shortcuts. Leave the Mason
adapters alone unless another editor client asks for them.

## Look up a new package

1. Press `Space p m` or run `:Mason`. Use `g?` for help, `Ctrl-f` to filter by
   language and Enter to expand the package. Check **Executables** and
   **Homepage**. Press `q` to close. Installs, updates and removals affect all
   projects.
2. For a language server, open a matching project file and check `Space l i`.
   For a formatter or linter, also check `Space l I`. These lists describe the
   current file. Some tools need a project configuration before they run.
3. For a standalone command, check its executable name. For example,
   `:echo exepath('cronstrue')` shows where Neovim found it. Read the tool's
   usage before running it on your files. Language servers and debug adapters
   normally wait for an editor to talk to them if launched directly.
4. To add a shortcut explanation to the menu, put a four-column row under a
   third-level heading in this guide. Use the exact package name in backticks
   and match the surrounding rows. Save and reopen `Space p t`.
