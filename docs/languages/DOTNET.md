# C# and .NET

Start from the solution folder so the language server can see project
references. The example below uses an executable project in `Demo/` and tests
in `Demo.Tests/`. Substitute the name of your app project.

```sh
dotnet build
dotnet run --project Demo
dotnet test
```

## In the editor

- **Edit** with `csharp_ls` for navigation and diagnostics. CSharpier handles
  formatting on save. Allow time for the solution to finish loading.
- **Debug** after building. Set a breakpoint in the app and press `Space d c`.
  Choose **NetCoreDbg: Launch** if prompted. At **Path to dll**, replace the
  suggested path if necessary. A solution's output is often under the app
  folder, for example `Demo/bin/Debug/net11.0/Demo.dll`. Use the full DLL
  path printed for the executable by the build. The adjacent `.pdb` file
  connects the compiled program to source lines. Rebuild after edits.
- **Test** by opening the test source and pressing `Space T t` or
  `Space T d` inside a test. The VSTest adapter finds the solution and builds
  the test project. You do not need to select the test DLL for this path.

This setup was checked with a C# console app and an xUnit project. The
language tooling here is for C#. F# and Visual Basic have a debugger
registration but no equivalent language pack in this configuration.

## Install the debugger

Use the [NetCoreDbg release](https://github.com/Samsung/netcoredbg/releases)
that matches your operating system and processor. On Apple Silicon, choose the
macOS ARM64 build. Keep the executable and its companion libraries together.
Add its directory to your shell's PATH, or use an executable wrapper named
netcoredbg on PATH. Restart ApogeeNvim from that shell. Press **Space p h**
to verify discovery.

The C# integration registers coreclr when you open a .NET file. If the debug
menu is missing, check PATH before rebuilding.

See [debug controls](../DEBUGGING.md) and [test controls](../TESTING.md).
