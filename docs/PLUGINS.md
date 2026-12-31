# Plugin explorer

Press **Space p e** and type a task like “debug” or a plugin name. Press Enter
to open its entry here. Use **Ctrl-o** to return to the previous file. Links in
the headings lead to upstream repositories.

- **Loaded** means lazy.nvim already loaded the plugin in this session.
- **Available** means the plugin is installed and waiting for its trigger.
- **Inactive** includes disabled plugins, optional clients and skipped packs.
- **Missing** means an active specification has no plugin installation yet.

The inventory covers all 89 pins from the distribution lockfile plus the optional
goctl integration. A pin alone does not activate a plugin. The Codex terminal
is [local code](../lua/codex_term.lua), so it has no separate plugin pin.
For external executables such as Delve or Black see [Mason tools](MASON.md).

**Reading the entries.** The action is a starting point. Press shortcut keys
in order. To use a named command, type a colon and its name in Normal mode.
A library is called by another plugin. Dependencies below are examples from
the default profile. Conditional plugins can be absent on a fresh system.

For a missing action, open the appropriate file type and check **Space p k**.
For installation problems, see [Troubleshooting](TROUBLESHOOTING.md). Use
[customization](CUSTOMIZATION.md) to skip a pack. Keep libraries installed
while their callers need them.

<!-- markdownlint-configure-file {"MD013": {"line_length": 390}} -->

## Foundation

### [AstroNvim](https://github.com/AstroNvim/AstroNvim)

Combines the editor, language services, debugger and interface into a coherent setup. Start here when tracing a default mapping.

**Try** `Press Space and pause`

**Setup** Core · [lua/lazy_setup.lua](../lua/lazy_setup.lua) · startup

### [lazy.nvim](https://github.com/folke/lazy.nvim)

Installs plugins and waits for the right file, key or command to load them. Inspect a plugin in its window to see why it loaded.

**Try** `Space p s`

**Setup** Core · [init.lua](../init.lua) · bootstrap

### [astrocommunity](https://github.com/AstroNvim/astrocommunity)

Supplies the language packs and feature recipes. One pack can enable several editor plugins and request several Mason programs.

**Try** `Open a Go source file`

**Setup** Core · [lua/community.lua](../lua/community.lua) · startup

### [astrocore](https://github.com/AstroNvim/astrocore)

Applies options, mappings, events and commands. Apogee adds its discovery menus through the same mapping table.

**Try** `Space f f`

**Setup** Core · [lua/plugins/dashboard.lua](../lua/plugins/dashboard.lua) · startup · Uses astroui

### [astrolsp](https://github.com/AstroNvim/astrolsp)

Connects language servers to buffers. It coordinates attachment, diagnostics and formatting choices such as letting CSharpier handle C#.

**Try** `Space l i`

**Setup** Core · [lua/plugins/lsp.lua](../lua/plugins/lsp.lua) · opening a file · Uses nvim-lspconfig

### [astroui](https://github.com/AstroNvim/astroui)

Supplies icons, themes and highlights to AstroNvim. Check your terminal font if symbols appear as empty squares.

**Try** `Inspect a file icon`

**Setup** Core · [lua/plugins/preferences.lua](../lua/plugins/preferences.lua) · on demand

### [snacks.nvim](https://github.com/folke/snacks.nvim)

Provides the start screen, searches, previews, notifications and input boxes. The plugin explorer itself uses a Snacks picker.

**Try** `Space p e`

**Setup** Core · [lua/plugins/dashboard.lua](../lua/plugins/dashboard.lua) · startup

### [which-key.nvim](https://github.com/folke/which-key.nvim)

Shows the next available keys while you type a shortcut. Check here when you remember the category but forget the last key.

**Try** `Space p and pause`

**Setup** Core · VeryLazy

### [plenary.nvim](https://github.com/nvim-lua/plenary.nvim)

Provides reusable file, job and asynchronous utilities for other plugins. Investigate the calling plugin first if a job fails.

**Try** `Run a nearby test`

**Setup** Library · on demand

### [nui.nvim](https://github.com/MunifTanjim/nui.nvim)

Provides windows, menus and input widgets for plugins such as Neo-tree. The explorer controls the visible interface.

**Try** `Space e`

**Setup** Library · on demand

### [nvim-nio](https://github.com/nvim-neotest/nvim-nio)

Schedules asynchronous work for debugger panels and test adapters. A missing module can prevent the panels from opening.

**Try** `Space d u`

**Setup** Library · [Rust compatibility pin](../lua/plugins/rust.lua) · on demand

### [FixCursorHold.nvim](https://github.com/antoinemadec/FixCursorHold.nvim)

Supplies cursor-idle events to plugins that refresh while the pointer rests. It has no separate screen.

**Try** `Pause in a test file`

**Setup** Library · on demand

## Appearance and layout

### [astrotheme](https://github.com/AstroNvim/astrotheme)

Provides the default AstroNvim colour scheme and integrates highlights with the rest of the interface.

**Try** `Open the start screen`

**Setup** Default · [lua/plugins/preferences.lua](../lua/plugins/preferences.lua) · on demand

### [catppuccin](https://github.com/catppuccin/nvim)

Adds a pastel alternative. Set colorscheme in local.lua and restart to compare it with the default.

**Try** `Choose catppuccin locally`

**Setup** Optional · [lua/plugins/preferences.lua](../lua/plugins/preferences.lua) · on demand

### [rose-pine](https://github.com/rose-pine/neovim)

Adds muted editor colours. Select the rose-pine scheme in local.lua and reopen a project.

**Try** `Choose rose-pine locally`

**Setup** Optional · [lua/plugins/preferences.lua](../lua/plugins/preferences.lua) · on demand

### [heirline.nvim](https://github.com/rebelot/heirline.nvim)

Builds the status line and tab line. Watch the file, mode and Git information change when you move between files.

**Try** `Switch buffers`

**Setup** Interface · BufEnter

### [mini.icons](https://github.com/nvim-mini/mini.icons)

Looks up file and directory icons for the picker and other interfaces. Missing glyphs usually point to the terminal font.

**Try** `Space f f`

**Setup** Library · on demand

### [smart-splits.nvim](https://github.com/smart-splits-nvim/smart-splits.nvim)

Moves between neighbouring splits and coordinates supported terminal multiplexers. Open two files side by side to try it.

**Try** `Ctrl-h or Ctrl-l`

**Setup** Interface · on demand via SmartResizeLeft

### [nvim-window-picker](https://github.com/s1n7ax/nvim-window-picker)

Lets a caller label windows and ask which should receive a file. It only prompts when the caller requests a choice.

**Try** `Open a file from the tree`

**Setup** Library · on demand

### [true-zen.nvim](https://github.com/Pocco81/true-zen.nvim)

Focuses the current window for reading. Open the Space z menu to explore other distraction-free layouts.

**Try** `Space z f`

**Setup** Optional · on demand · Uses astrocore

### [precognition.nvim](https://github.com/tris203/precognition.nvim)

Shows hints for Vim motions so you can predict where a movement will land before pressing the key.

**Try** `Pause on a line of text`

**Setup** Optional · opening a file

### [nvim-highlight-colors](https://github.com/brenoprata10/nvim-highlight-colors)

Shows a colour sample next to a value such as #75BFFF. The local setting draws a virtual marker.

**Try** `Type a hex colour in CSS`

**Setup** Interface · [lua/plugins/nvim-highlight-colors.lua](../lua/plugins/nvim-highlight-colors.lua) · opening a file, InsertEnter

### [rainbow-delimiters.nvim](https://github.com/HiPhish/rainbow-delimiters.nvim)

Colours matching pairs of delimiters by nesting level. This makes the closing parenthesis of a long expression easier to identify.

**Try** `Nest two function calls`

**Setup** Interface · opening a file · Uses nvim-treesitter, astrocore

## Files and editing

### [neo-tree.nvim](https://github.com/nvim-neo-tree/neo-tree.nvim)

Browses files and folders in a side panel. Select a folder with Enter, then open a file the same way.

**Try** `Space e`

**Setup** Navigation · on demand via Neotree

### [aerial.nvim](https://github.com/stevearc/aerial.nvim)

Shows a symbol outline. Jump between methods in a long file without searching for their names.

**Try** `Space l S`

**Setup** Navigation · opening a file

### [resession.nvim](https://github.com/stevearc/resession.nvim)

Restores an editor session, including the files and layout. Save a named session with Space S s before trying to load one.

**Try** `Space S l`

**Setup** Navigation · on demand

### [toggleterm.nvim](https://github.com/akinsho/toggleterm.nvim)

Opens a persistent terminal inside the editor. Start a development server and toggle back to the source while it runs.

**Try** `F7`

**Setup** Interface · on demand via ToggleTerm

### [better-escape.nvim](https://github.com/max397574/better-escape.nvim)

Recognizes short escape sequences for returning to Normal mode. The regular Esc key remains available.

**Try** `Leave Insert mode`

**Setup** Editing · VeryLazy

### [guess-indent.nvim](https://github.com/NMAC427/guess-indent.nvim)

Looks at existing lines to infer indentation settings. Check project conventions before reformatting a mixed file.

**Try** `Open an indented file`

**Setup** Editing · on demand via GuessIndent

### [ultimate-autopair.nvim](https://github.com/altermo/ultimate-autopair.nvim)

Inserts matching delimiters while you type. Try deleting an empty pair to see how the matching character is handled.

**Try** `Type an opening bracket`

**Setup** Editing · [lua/community.lua](../lua/community.lua) · InsertEnter · Uses astrocore

### [nvim-autopairs](https://github.com/windwp/nvim-autopairs)

An older pairing engine retained by the inherited lockfile. The Ultimate Autopair recipe disables it to avoid duplicate closing brackets.

**Try** `No active shortcut`

**Setup** Superseded · [lua/community.lua](../lua/community.lua) · inactive

### [vim-visual-multi](https://github.com/mg979/vim-visual-multi)

Selects the next occurrence of a word. Press again for more matches, then edit them together. Use Esc to leave the selection.

**Try** `Ctrl-n`

**Setup** Editing · [lua/plugins/visual-multi.lua](../lua/plugins/visual-multi.lua) · opening a file, InsertEnter · Uses astrocore

### [todo-comments.nvim](https://github.com/folke/todo-comments.nvim)

Highlights markers such as TODO and FIXME so unfinished work stands out from surrounding comments.

**Try** `Open a TODO comment`

**Setup** Editing · opening a file · Uses snacks.nvim

### [nvim-regexplainer](https://github.com/bennypowers/nvim-regexplainer)

Explains pattern components in supported web files. It uses a regex syntax tree to distinguish groups and repetitions.

**Try** `gR on a JavaScript regex`

**Setup** Editing · file types html, javascript, javascriptreact, typescript, typescriptreact

### [suda.vim](https://github.com/lambdalisue/suda.vim)

Provides explicit privileged read and write commands through sudo. Reserve these for trusted files that you administer.

**Try** `Manual privileged I/O`

**Setup** Optional · on demand via SudaRead · Uses astrocore

## Parsing and completion

### [nvim-treesitter](https://github.com/nvim-treesitter/nvim-treesitter)

Builds a syntax tree used for highlighting and structural editing. A parser must exist for the active file type.

**Try** `Open a source file`

**Setup** Core · VeryLazy

### [nvim-treesitter-textobjects](https://github.com/nvim-treesitter/nvim-treesitter-textobjects)

Provides structural selections and movements to mappings that use the current syntax tree. Language queries determine which objects exist.

**Try** `Select a code block`

**Setup** Library · on demand

### [nvim-ts-autotag](https://github.com/windwp/nvim-ts-autotag)

Closes a matching tag and keeps paired names aligned when you rename one. It depends on a working markup parser.

**Try** `Type an opening HTML tag`

**Setup** Editing · opening a file

### [blink.cmp](https://github.com/saghen/blink.cmp)

Presents completions from language servers, snippets and other sources. Wait for the server to attach before expecting project symbols.

**Try** `Start typing a name`

**Setup** Completion · InsertEnter, CmdlineEnter

### [blink.compat](https://github.com/saghen/blink.compat)

Lets Blink consume completion sources originally written for nvim-cmp. It supplies compatibility behind the completion menu.

**Try** `Inspect debugger completion`

**Setup** Library · on demand

### [LuaSnip](https://github.com/L3MON4D3/LuaSnip)

Expands templates into editable fields. Try a function template and move between its placeholders.

**Try** `Choose a snippet`

**Setup** Completion · on demand · Uses friendly-snippets

### [friendly-snippets](https://github.com/rafamadriz/friendly-snippets)

Provides language-specific templates for LuaSnip. The completion engine decides which templates appear in each file.

**Try** `Type a function prefix`

**Setup** Library · on demand

### [lazydev.nvim](https://github.com/folke/lazydev.nvim)

Supplies the Lua language server with types for Neovim and loaded plugins. Useful when editing the distribution itself.

**Try** `K on a Neovim API call`

**Setup** Development · file types lua

## Language services and external tools

### [nvim-lspconfig](https://github.com/neovim/nvim-lspconfig)

Supplies launch instructions and project detection rules for language servers. Check the active clients in a source file.

**Try** `Space l i`

**Setup** Core · [lua/plugins/lsp.lua](../lua/plugins/lsp.lua) · opening a file

### [nvim-lsp-file-operations](https://github.com/antosha417/nvim-lsp-file-operations)

Notifies supporting servers about file operations so they can adjust imports. Review proposed workspace edits before saving.

**Try** `Rename a file in Neo-tree`

**Setup** Integration · on demand · Uses astrolsp

### [none-ls.nvim](https://github.com/nvimtools/none-ls.nvim)

Connects formatters, linters and code actions to the language interface. The information window still uses the name null-ls.

**Try** `Space l I`

**Setup** Core · [lua/plugins/cs.lua](../lua/plugins/cs.lua) · opening a file · Uses mason-null-ls.nvim

### [mason.nvim](https://github.com/mason-org/mason.nvim)

Manages external executables in the apogee profile. Expand a tool to see its executable names or use Space p t to find examples.

**Try** `Space p m`

**Setup** Core · [lua/plugins/mason.lua](../lua/plugins/mason.lua) · on demand via Mason

### [mason-tool-installer.nvim](https://github.com/WhoIsSethDaniel/mason-tool-installer.nvim)

Checks the requested packages and provisions missing tools at startup. Set auto_install to false to manage packages yourself.

**Try** `Space p h`

**Setup** Integration · [lua/plugins/preferences.lua](../lua/plugins/preferences.lua) · on demand via MasonToolsInstall · Uses mason.nvim, astrocore

### [mason-lspconfig.nvim](https://github.com/mason-org/mason-lspconfig.nvim)

Maps Mason package names to Neovim's language server configurations. For example, the C# server appears as csharp_ls.

**Try** `Space l i`

**Setup** Integration · opening a file · Uses mason.nvim, nvim-lspconfig

### [mason-null-ls.nvim](https://github.com/jay-babu/mason-null-ls.nvim)

Registers compatible installed tools with none-ls. Check a Python file for Black and isort.

**Try** `Space l I`

**Setup** Integration · on demand via NullLsInstall · Uses mason.nvim

### [mason-nvim-dap.nvim](https://github.com/jay-babu/mason-nvim-dap.nvim)

Connects supported debugger executables to their Neovim adapters. A package also needs a launch configuration for the language.

**Try** `Space d c`

**Setup** Integration · on demand via DapInstall · Uses nvim-dap, mason.nvim

### [schemastore.nvim](https://github.com/b0o/schemastore.nvim)

Supplies schema information for configuration files so language servers can suggest valid fields and flag invalid values.

**Try** `Edit a package.json file`

**Setup** Integration · on demand · Uses astrolsp

## Debugging and testing

### [nvim-dap](https://github.com/mfussenegger/nvim-dap)

Controls breakpoints, launching, stepping and variable inspection. Select a target that uses the adapter for your language.

**Try** `Space d b then Space d c`

**Setup** Core · on demand · Uses mason-nvim-dap.nvim, nvim-dap-ui, cmp-dap

### [nvim-dap-ui](https://github.com/rcarriga/nvim-dap-ui)

Displays scopes, stacks, watches and the debugger console. Look here after the debugger pauses on your breakpoint.

**Try** `Space d u`

**Setup** Debugging · on demand · Uses nvim-nio

### [cmp-dap](https://github.com/rcarriga/cmp-dap)

Supplies completion candidates for debugger expressions. Available values depend on the active adapter and stack frame.

**Try** `Inspect a paused session`

**Setup** Library · on demand

### [venv-selector.nvim](https://github.com/linux-cultist/venv-selector.nvim)

Finds Python environments with fd and activates the selected interpreter for the project. Open a Python file, choose an environment and start a new terminal for its shell settings.

**Try** `Space l v`

**Setup** Language · [Python](languages/PYTHON.md) · requires fd or fdfind · Python files or VenvSelect

### [nvim-dap-python](https://github.com/mfussenegger/nvim-dap-python)

Launches Python through debugpy. Activate the project environment before starting ApogeeNvim so imports resolve correctly.

**Try** `Space d c → file`

**Setup** Language · Python · file types python · Uses nvim-dap

### [nvim-dap-go](https://github.com/leoluz/nvim-dap-go)

Connects Delve to a Go package. Use this target when main depends on other files in the same directory.

**Try** `Space d c → Debug Package`

**Setup** Language · Go · file types go · Uses nvim-dap, mason-nvim-dap.nvim

### [neotest](https://github.com/nvim-neotest/neotest)

Discovers and runs tests using language adapters. Place the cursor in a test and open its output with Space T o.

**Try** `Space T t`

**Setup** Core · [lua/plugins/neotest.lua](../lua/plugins/neotest.lua) · on demand · Uses neotest-python, neotest-golang, neotest-jest, nvim-nio, FixCursorHold.nvim, astroui, astrocore, neotest-vstest

### [neotest-python](https://github.com/nvim-neotest/neotest-python)

Identifies Python tests and launches the nearest one under the debugger. Use a project environment with the test runner installed.

**Try** `Space T d`

**Setup** Language · Python · on demand

### [neotest-golang](https://github.com/fredrikaverpil/neotest-golang)

Runs Go tests and maps results back to source. Start inside a Test function in a file ending in _test.go.

**Try** `Space T t`

**Setup** Language · Go · on demand

### [neotest-vstest](https://github.com/nsidorenco/neotest-vstest)

Finds .NET tests with VSTest. Debugging attaches through the coreclr adapter and needs netcoredbg on PATH.

**Try** `Space T d`

**Setup** Language · [lua/plugins/cs.lua](../lua/plugins/cs.lua) · on demand

### [neotest-jest](https://github.com/nvim-neotest/neotest-jest)

Runs the nearest JavaScript or TypeScript Jest test. It needs a working Jest installation in the project.

**Try** `Space T t`

**Setup** Language · Jest · on demand

## Language extensions

### [rustaceanvim](https://github.com/mrcjkb/rustaceanvim)

Coordinates rust-analyzer, Cargo targets, CodeLLDB and the Rust test adapter. Pick the binary to build and debug.

**Try** `:RustLsp debuggables`

**Setup** Language · [lua/plugins/rust.lua](../lua/plugins/rust.lua) · file types rust

### [crates.nvim](https://github.com/Saecki/crates.nvim)

Shows crate information when available and helps inspect dependency versions without leaving Cargo.toml.

**Try** `K on a Cargo dependency`

**Setup** Language · [lua/plugins/toml.lua](../lua/plugins/toml.lua) · BufRead Cargo.toml

### [gopher.nvim](https://github.com/olexsmir/gopher.nvim)

Wraps Go code generators. Put the cursor on a saved struct field to add a JSON tag, then review the change.

**Try** `:GoTagAdd json`

**Setup** Language · [lua/plugins/go.lua](../lua/plugins/go.lua) · file types go · Uses plenary.nvim, nvim-treesitter, mason.nvim

### [goctl.nvim](https://github.com/chaozwn/goctl.nvim)

Formats go-zero API definitions when goctl is installed. This conditional extension can be absent from a normal installation.

**Try** `Space l f in a goctl file`

**Setup** Conditional · [lua/plugins/go.lua](../lua/plugins/go.lua) · goctl files with the CLI

### [csharpls-extended-lsp.nvim](https://github.com/Decodetalkers/csharpls-extended-lsp.nvim)

Opens definitions from referenced .NET assemblies through csharp_ls. Give the solution time to finish loading first.

**Try** `gd on a framework type`

**Setup** Language · [lua/plugins/cs.lua](../lua/plugins/cs.lua) · startup · Uses astrolsp

### [clangd_extensions.nvim](https://github.com/dchinmay2/clangd_extensions.nvim)

Extends clangd with C and C++ tools such as source and header switching. Load the compilation database for accurate symbols.

**Try** `Open a C++ project`

**Setup** Language · C and C++ · on demand · Uses astrocore

### [cmake-tools.nvim](https://github.com/Civitasv/cmake-tools.nvim)

Integrates CMake configuration, target selection, builds and debug launches. A working compiler and CMake are prerequisites.

**Try** `Open a CMake project`

**Setup** Language · CMake · file types c, cpp, objc, objcpp, cuda, proto · Uses mason-nvim-dap.nvim

### [nvim-vtsls](https://github.com/yioneko/nvim-vtsls)

Asks vtsls for a symbol's source implementation, useful when a standard definition jump leads to a declaration file.

**Try** `gs in a TypeScript file`

**Setup** Language · TypeScript · on demand · Uses astrocore

### [tsc.nvim](https://github.com/dmmulroy/tsc.nvim)

Runs the project's TypeScript compiler and reports type errors. Use a project with TypeScript and a tsconfig file.

**Try** `Use the TSC command`

**Setup** Language · TypeScript · on demand via TSC

### [package-info.nvim](https://github.com/vuki656/package-info.nvim)

Shows dependency version information for JavaScript projects. Access to the package registry may be required.

**Try** `Open package.json`

**Setup** Language · JavaScript · BufRead package.json · Uses nui.nvim

## Git and containers

### [gitsigns.nvim](https://github.com/lewis6991/gitsigns.nvim)

Shows additions, changes and deletions beside the source. Use the Git menu to inspect individual hunks.

**Try** `Edit a tracked line`

**Setup** Git · opening a Git file

### [git-blame.nvim](https://github.com/f-person/git-blame.nvim)

Annotates a line with its last author and commit. This shortcut copies the commit ID for follow-up.

**Try** `Space g B s`

**Setup** Git · [lua/plugins/git-blame.lua](../lua/plugins/git-blame.lua) · opening a Git file

### [gitgraph.nvim](https://github.com/isakbm/gitgraph.nvim)

Draws branch and commit history. Selecting a commit opens its changes through Diffview.

**Try** `Space g then vertical bar`

**Setup** Git · on demand

### [diffview.nvim](https://github.com/sindrets/diffview.nvim)

Shows side-by-side file changes and history. Inspect an older change from GitGraph without checking out the commit.

**Try** `Select a graph commit`

**Setup** Git · opening a Git file

### [lazydocker.nvim](https://github.com/mgierada/lazydocker.nvim)

Runs the LazyDocker terminal interface when its CLI is available. It also needs a running container engine.

**Try** `Space t d`

**Setup** Conditional · [lua/plugins/terminal.lua](../lua/plugins/terminal.lua) · with the LazyDocker CLI

## Writing and documentation

### [render-markdown.nvim](https://github.com/MeanderingProgrammer/render-markdown.nvim)

Draws Markdown headings, tables and lists in the editing window while keeping the underlying file plain text.

**Try** `Open this guide`

**Setup** Writing · on demand via RenderMarkdown · Uses nvim-treesitter

### [markdown-preview.nvim](https://github.com/iamcco/markdown-preview.nvim)

Starts a browser preview for the current Markdown document. Use Space l Z to stop it. These keys appear when Marksman attaches.

**Try** `Space l z`

**Setup** Writing · [lua/plugins/markdown.lua](../lua/plugins/markdown.lua) · file types markdown, markdown.mdx · Uses astroui, astrocore

### [img-clip.nvim](https://github.com/HakonHarnes/img-clip.nvim)

Pastes an image from the clipboard into Markdown. The file is stored below assets/imgs with a relative link.

**Try** `Space l p`

**Setup** Writing · [lua/plugins/markdown.lua](../lua/plugins/markdown.lua) · on demand via PasteImage

### [vim-maketable](https://github.com/mattn/vim-maketable)

Converts selected tab-separated rows into a Markdown table. Select the rows first and review the result before saving.

**Try** `Space l t in Visual mode`

**Setup** Writing · [lua/plugins/markdown.lua](../lua/plugins/markdown.lua) · on demand via MakeTable

## Optional clients and breaks

### [claudecode.nvim](https://github.com/coder/claudecode.nvim)

Connects the Claude Code CLI to editor selections and diffs. Requires ai enabled, the CLI and an interactive UI. Review what you share.

**Try** `Space a c c`

**Setup** Conditional · [lua/plugins/claude.lua](../lua/plugins/claude.lua) · on request with the CLI

### [leetcode.nvim](https://github.com/kawre/leetcode.nvim)

Opens a coding practice workspace. Its online features require an account. Keep authentication data outside this repository.

**Try** `Use the Leet command`

**Setup** Optional · [lua/plugins/funstuff.lua](../lua/plugins/funstuff.lua) · on demand via Leet · Uses plenary.nvim, nui.nvim, snacks.nvim

### [nvim-tetris](https://github.com/alec-gibson/nvim-tetris)

Opens a falling-block game for a break. It loads only when requested.

**Try** `Use the Tetris command`

**Setup** Optional · [lua/plugins/funstuff.lua](../lua/plugins/funstuff.lua) · on demand via Tetris

### [killersheep.nvim](https://github.com/seandewar/killersheep.nvim)

Starts a small arcade game in a separate Neovim view. It has no role in language support.

**Try** `Use the KillKillKill command`

**Setup** Optional · [lua/plugins/funstuff.lua](../lua/plugins/funstuff.lua) · on demand via KillKillKill

### [playtime.nvim](https://github.com/rktjmp/playtime.nvim)

Opens a collection of in-editor games. Choose a game from its menu.

**Try** `Use the Playtime command`

**Setup** Optional · [lua/plugins/funstuff.lua](../lua/plugins/funstuff.lua) · on demand via Playtime

### [cellular-automaton.nvim](https://github.com/eandrju/cellular-automaton.nvim)

Animates the current text with effects. Try one on a disposable buffer using command completion.

**Try** `Use the CellularAutomaton command`

**Setup** Optional · [lua/plugins/funstuff.lua](../lua/plugins/funstuff.lua) · on demand via CellularAutomaton

### [blackjack.nvim](https://github.com/alanfortlink/blackjack.nvim)

Starts a card game in Neovim. The plugin also provides commands to quit or reset the score.

**Try** `Use the BlackJackNewGame command`

**Setup** Optional · [lua/plugins/funstuff.lua](../lua/plugins/funstuff.lua) · on demand via BlackJackNewGame

### [sudoku.nvim](https://github.com/jim-fx/sudoku.nvim)

Opens a number puzzle. Press gn for a new grid or gh for help. Game history stays in the profile data directory.

**Try** `Use the Sudoku command`

**Setup** Optional · [lua/plugins/funstuff.lua](../lua/plugins/funstuff.lua) · on demand via Sudoku
