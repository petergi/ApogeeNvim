# Testing

<!-- markdownlint-configure-file {"MD013": {"tables": false}} -->

**Try this first.** Pick a small, passing test. Put the cursor on an executable
line inside it. Press `Space T t` to run it. Uppercase `T` means Shift-t.

1. Press `Space d b` on an executable line to place a breakpoint. This tells
   the debugger where to pause. A blank line or function header may move the
   breakpoint to a nearby instruction.
2. With the cursor still inside the test, press `Space T d`. This starts the
   nearest test under the debugger. The debugger panels open automatically.
3. When it pauses, look at **Scopes** for local variables and **Stacks** for
   the calls that got here. Put the cursor on a variable and press `Space d h`
   to see its value.
4. Press `Space d o` to run one line, then `Space d c` to continue.
   To avoid stopping at the same line again, toggle its breakpoint off with
   `Space d b` before continuing.

| Test keys | Action |
| --- | --- |
| `Space T t` / `Space T d` | Run / debug the nearest test |
| `Space T f` / `Space T p` | Run tests in this file / working directory |
| `Space T Enter` | Toggle the test summary. Press the Enter key after T. |
| `Space T o` / `Space T O` | See nearest test output / toggle output panel |

## If the runner finds no tests

Open a saved test file in the project root. Check the language guide for its
runner and environment. Run the project test command in a terminal before
debugging a failure inside the editor. See [debug controls](DEBUGGING.md).
