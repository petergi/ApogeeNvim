# Keybindings

<!-- markdownlint-configure-file {"MD013": {"tables": false}} -->

Press Esc first. Press each key in order. A capital letter means Shift
with that letter. Pause after Space to see the available actions.

## Discovery

| Start screen | In a file | Opens |
| --- | --- | --- |
| p | Space p e | Plugin explorer |
| m | Space p t | Installed Mason tools |
| b | Space p k | Live keybindings for this buffer |
| d | Space p d | Documentation browser |
| l | Space p l | Language guides |
| h | Space p h | ApogeeNvim health |
| O | Space p o | [Orbit profile picker](ORBIT.md) when enabled |
| | Space p g | Full Mason reference |
| | Space p m | Mason package manager |
| | Space p s | Plugin manager |

Use Shift-o on the start screen for Orbit. Lowercase o still opens Recents.
Orbit opens a terminal inside the editor. Quit the selected editor to return
to your original buffers.

In the keybindings browser, Enter opens this page. It never executes the
selected mapping. Buffer-specific keys appear when their plugins attach.

## Everyday keys

| Keys | Action |
| --- | --- |
| Space f f / Space e | Find a file / toggle the file explorer |
| Space g g / F7 | Open LazyGit / toggle the terminal |
| Space l v | Choose a [Python environment](languages/PYTHON.md) with fd installed |
| Space t t | Toggle the system monitor with bottom installed |
| Ctrl-n | Add the next occurrence to a multi-cursor selection |
| `Space f w` / `Space f b` | Search project text / switch open files |
| `gd` / `Ctrl-o` | Go to a definition / jump back |
| `K` / `Space l R` | Read documentation for a symbol / find references |
| `Space l r` | Rename a symbol across files. Check the edits before saving. |
| `Space l d` / `Space l D` | Read this problem / search all problems |
| `Space l a` | Ask for fixes or refactorings at the cursor |
| `Space l f` / `Space u f` | Format now / toggle autoformat for this file |

Some language keys appear only after the server attaches and advertises that
feature. [Using Mason](MASON.md) explains how to check the tools for a file.
See [debugging](DEBUGGING.md), [testing](TESTING.md) and the
[optional AI controls](CUSTOMIZATION.md#ai-tools).
