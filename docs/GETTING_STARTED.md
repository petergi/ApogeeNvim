# Your first ten minutes

## Find your way around

Launch `apogee` and press **p**. Search for `neotest`. The preview explains
what the test runner does and when it loads. Press Enter to read the full
entry, or Esc to cancel. In a file you can always reopen the plugin explorer
with **Space p e**.

Press **Space p t** to search. With DevOps enabled, try `cron`. The list
contains external tools from
Mason. The [first Mason example](MASON.md#try-a-tool-in-30-seconds) shows
how to run one. Press **Space p k** to see shortcuts available in the current
buffer. Enter takes you to the [key reference](KEYMAPS.md).

## Edit and test a project

1. Start `apogee .` in a project directory. Choose a file with **Space f f**.
2. Type **i** to edit, then press Esc. Save with **:w** and Enter.
3. Put the cursor on a function call and use **gd** to follow its definition.
   **Ctrl-o** jumps back. Use **K** to inspect available help.
4. Inside a test, press **Space T t**. To pause in it, set a breakpoint with
   **Space d b** and press **Space T d**.
5. For a full application, open **Space p l** and select your language.
   For problems, try **Space p h** and [Troubleshooting](TROUBLESHOOTING.md).
