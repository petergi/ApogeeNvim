# Development environments

An environment is a group of related editor features. For example, enabling
Python loads its language pack, test adapter and debugger configuration.
Your Python project still needs its own virtual environment and dependencies.

## Choose what to load

Run these commands in a terminal. Start by checking the current selection.

```sh
apogee env list
apogee env add python rust go dotnet
apogee env remove games --dry-run
```

Review the proposed removal before saving it.

```sh
apogee env remove games
```

Restart ApogeeNvim after a change. Adding an environment updates preferences.
Normal editor startup installs missing plugins and asks Mason for tools if
automatic installation is on. Removing an environment stops loading its pack.
Existing binaries, SDKs and project files stay on disk. Other enabled packs
can still use shared tools.

### Presets

- **Minimal** keeps the core editor with no development environments.
- **Recommended** selects Lua and environments whose runtimes were found.
  Review the selection, particularly when using a version manager.
- **Full** selects every environment in the table. AI stays off unless you
  enable it separately.
- **Custom** lets you choose a subset. Check the review screen before applying.

A checkout linked before the manager was introduced keeps its original
selection until you change it. The new Java, Kotlin and SQL options start off
for that profile.

### Environment names

| Name | Features |
| --- | --- |
| `lua` | Lua language server and Neovim development |
| `python` | [Python](languages/PYTHON.md), linting, tests and debugging |
| `rust` | [Rust](languages/RUST.md), Cargo, TOML and CodeLLDB |
| `go` | [Go](languages/GO.md), gopls, generators and Delve |
| `dotnet` | [C#](languages/DOTNET.md), XML, CSharpier and VSTest |
| `cpp` | C, C++, clangd and CodeLLDB |
| `swift` | Swift with SourceKit-LSP from the Swift toolchain |
| `web` | TypeScript, Vue, Biome, HTML, CSS, GraphQL and JSON |
| `devops` | Bash, Docker, Helm, cron, YAML, JSON, XML and TOML |
| `docs` | Markdown rendering, preview, formatting and diagnostics |
| `java` | Java parser and jdtls language server |
| `kotlin` | Kotlin parser and Kotlin language server |
| `sql` | SQL parser and sqls language server |
| `games` | Games and LeetCode commands |

Java, Kotlin and SQL provide basic editing support. They have no bundled
test or debugging workflow here. Java and Kotlin require a JDK. Database
connections are private and must be configured separately.

## Java, Kotlin and SQL

Open the project root, then a source file. Press **Space l i** to check
the attached server. Allow the first project import to finish.

| Project | Source file | Check |
| --- | --- | --- |
| Java | Java under Maven or Gradle | `jdtls` and `gd` on a method call |
| Kotlin | Kotlin under Gradle | `kotlin_language_server` and `gd` on a call |
| SQL | SQL query | `sqls` and **Space l f** to format a statement |

### When the Java and Kotlin servers need different JDKs

On Apple Silicon, JDT LS 1.64 required JDK 25. Kotlin Language Server
1.3.13 rejected that runtime but worked with JDK 21. Both servers resolved
definitions in one editor with the following setup.

Start ApogeeNvim with `JAVA_HOME` pointing to JDK 25. Set
`JDK21_HOME` to the JDK 21 home directory in the same environment.
Each directory should contain `bin/java`.

Add this block **before** the return statement in your
[private local.lua](CUSTOMIZATION.md#private-preferences).

```lua
if vim.env.JDK21_HOME then
  vim.lsp.config("kotlin_language_server", {
    cmd_env = { JAVA_HOME = vim.env.JDK21_HOME },
  })
end
```

Restart the editor. The override changes only the Kotlin server's
runtime. Project builds keep their own toolchain settings.

### SQL connections

Formatting works without a database. To see tables, configure sqls in
your private `$XDG_CONFIG_HOME/sqls/config.yml` or `~/.config/sqls/config.yml`
if the environment variable is unset. Use an absolute database path for
SQLite. Keep connection details outside shared projects. The test used a
disposable SQLite file and verified that sqls listed the expected table.

## Check readiness

After the editor has finished setting up, run the environment checks.

```sh
apogee env doctor python go rust dotnet
```

The command checks the saved selection, executable names on PATH and key
programs under ApogeeNvim's own Mason directory. It returns a nonzero
status if a requested environment is off or a required tool is absent.
It cannot confirm that a project builds or a server has attached. Open a
source file, press **Space l i** to inspect connections, then **Space p t**
for [Mason usage](MASON.md). For .NET debugging, follow the
[NetCoreDbg instructions](languages/DOTNET.md#install-the-debugger).

## Reproduce a setup on another computer

Export the managed settings to a new file. The exporter refuses to overwrite
an existing file.

```sh
apogee export workstation.toml
```

Copy the file to the destination computer. Use the ApogeeNvim launcher on
that computer to review the plan.

```sh
apogee install --profile workstation.toml --dry-run
```

Check the selected tools, AI preference and default-editor choice. The next
example applies the profile and leaves system packages to you. The final
flag accepts the plan without another prompt.

```sh
apogee install --profile workstation.toml --dependencies manual --yes
```

The portable file describes your managed selection, theme, features,
dependency policy, release channel and backup preference. It excludes
private Lua overrides, credentials, paths, project associations, backups
and SDK versions. Importing settings does not switch checkout revisions.

The profile format accepts a fixed set of fields. On Python 3.9 or 3.10
keep the simple layout the exporter writes, including double-quoted strings
and single-line arrays. Python 3.11 and newer use the built-in TOML parser.

## Where the settings live

The manager stores `manager/preferences.json` beneath the apogee Neovim
state folder. Private [local.lua](CUSTOMIZATION.md) overrides apply last
in the editor. Its `skip_packs` list can further restrict the selected packs.
The terminal commands never execute that file.

Each checkout and pack selection gets a working copy of the distributed
plugin pins in `manager/locks`. Changes made by the plugin manager stay in
that copy. Returning to a previous selection reuses its working copy.
