# Debugging

<!-- markdownlint-configure-file {"MD013": {"tables": false}} -->

Open an executable source file. Press **Space d b** on a line you expect
to run. Use the [language guide](PROJECTS.md) to start the appropriate
program. When execution stops, inspect a local variable with **Space d h**.

## Controls

| Debug keys | Action |
| --- | --- |
| `Space d b` / `Space d B` | Toggle one breakpoint / clear all breakpoints |
| `Space d c` | Start a program or continue a paused session |
| `Space d o` / `Space d i` / `Space d O` | Step over / into / out |
| `Space d u` | Toggle the debugger panels |
| `Space d E` | Evaluate an expression while paused, such as a variable name |
| `Space d Q` | Terminate the debugging session |

To debug a **whole program**, set the breakpoint in the code of interest,
then follow the matching section below. Save your changes first.

## Choosing the right target

Python uses the current script. Go usually needs the whole package. Rust
uses the Cargo binary selected from the Rust target menu. C# needs a fresh
debug build of the application DLL. To debug a single test use
[the test runner](TESTING.md).
