# Python

From the project root, use its existing environment. For a new project with
no environment yet, create one once with `python3 -m venv .venv`. Install
the project's dependencies according to its own instructions.

```sh
source .venv/bin/activate
python -c "import sys; print(sys.executable)"
apogee .
```

The printed path should end in the project's `.venv/bin/python`. Starting
Neovim from that shell gives BasedPyright, the test runner and the debugger
the same interpreter. If you change environments, reopen Neovim from the
new shell. Activating an environment in an already open F7 terminal only
affects that shell.

## Pick an environment inside ApogeeNvim

With the Python environment and [fd](../INSTALLATION.md#optional-tools)
installed, open a Python file and press **Space l v** or run `:VenvSelect`.
Choose the project's interpreter and press **Enter**. The picker remembers
the environment for the project. New terminal sessions inherit the choice.
An existing terminal keeps its previous shell environment.

If the picker is missing after installing fd, restart ApogeeNvim so
the Python pack can load it. Shell activation still works without fd.

## In the editor

- **Run** a script from the activated shell, for example `python main.py`.
- **Edit** with BasedPyright for types and Ruff for lint warnings. isort
  orders imports and Black formats code on save.
- **Test** from a `test_*.py` file. Neotest can use pytest when installed in
  the project. For standard-library unittest projects, the terminal check is
  `python -m unittest discover`.
- **Debug** by opening the entry script, pressing `Space d c` and choosing
  **file**. Choose **file:args** if the script needs arguments. Mason supplies
  debugpy. Your project environment supplies the libraries the script imports.

See [debug controls](../DEBUGGING.md) and [test controls](../TESTING.md).
