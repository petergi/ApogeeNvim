# Go

Open the module root. For an app whose main package is in the current directory,
use these terminal checks.

```sh
go build ./...
go run .
go test ./...
```

## In the editor

- **Edit** with gopls. goimports manages imports on save. For a struct field,
  `:GoTagAdd json` adds a JSON tag. On a function, `:GoTestAdd` generates a
  test skeleton. Review the generated changes and fill in expected results.
- **Debug** by opening a file in the main package and pressing `Space d c`.
  Choose **Debug Package** so Delve builds the other files in that directory
  too. For a project with several commands, open the right directory under
  `cmd/` first. In a library, debug a test instead.
- **Test** by putting the cursor inside a `Test...` function in a
  `*_test.go` file. Press `Space T t` to run or `Space T d` to debug.

## Generate code

Save before each command. Use the [Go generators](../MASON.md#go) on a
struct declaration or a line that assigns an error. Review generated code
and replace method stubs before running the program.

See [debug controls](../DEBUGGING.md) and [test controls](../TESTING.md).
