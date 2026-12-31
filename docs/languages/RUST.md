# Rust

Open the Cargo project and give rust-analyzer time to load. Open
`src/main.rs` or a source file in the workspace member you want to run.

```sh
cargo build
cargo run
cargo test
```

## In the editor

- **Edit** with rust-analyzer. It provides navigation and formatting through
  rustfmt. The Rust plugin uses Cargo to identify runnable targets.
- **Debug** by setting a breakpoint inside a function, then running
  `:RustLsp debuggables` from a Rust file. Pick the **build** entry with
  `--bin` and your executable's name. It builds the target and starts CodeLLDB.
  The entries beginning with **test --no-run** build test executables.
- **Test** a library or function by placing the cursor inside a `#[test]`
  function and using `Space T t` or `Space T d`. A library by itself has no
  main program to launch. Macro breakpoints can resolve to another line.

## Prerequisites

Use a Rust toolchain with Cargo, rustc and rustfmt. ApogeeNvim requests
rust-analyzer and CodeLLDB through Mason. Give rust-analyzer time to index
the workspace before opening the debug target list.

See [debug controls](../DEBUGGING.md) and [test controls](../TESTING.md).
