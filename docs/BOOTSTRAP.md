# Bootstrap from a Git source

Already have a local checkout? Follow [installation](INSTALLATION.md).
Use the standalone [bootstrap script](../bin/bootstrap) when you have a
reviewed copy of that script and want to fetch a fresh checkout from a
trusted Git repository. An unpublished configuration can be installed
directly from its checkout without a remote.

## Preview the steps

The script needs a POSIX shell, Git, Python 3.9 or later and Zsh. To see
the plan from this checkout, use the current directory as a sample source.

```sh
./bin/bootstrap --help
./bin/bootstrap --source . --dry-run -- --preset minimal
```

A preview checks the tools and destination without contacting the source
or changing files. On macOS, `./bin/bootstrap --homebrew` shows optional
[Homebrew setup instructions](https://brew.sh/). Installing a package
manager is a separate choice.

## Fetch and review

1. Set `--source` to a trusted local Git repository, HTTPS URL or SSH
   address in the form `git@host:path`. A local source must have a commit.
2. Prefer a reviewed full commit ID with `--revision`. Version tags also
   work. Without a revision, the Git default branch is used.
3. Use `--dest` to choose an unused directory. The default is
   `apogee/source` in the XDG data directory. Existing files, directories
   and symlinks are protected.
4. Omit `--dry-run` to fetch the checkout and inspect the commit ID. The
   script checks the layout and asks before starting the installer.
5. Put installer options after the standalone `--` separator. The
   bootstrapper's `--yes` option approves running the selected installer
   without a prompt. The installer's choices require separate approval.

Keep the checkout in place. If you cancel before running the installer,
the downloaded directory remains available for inspection. A failed
download also leaves its directory in place. Choose another empty
destination for a fresh attempt.

See [updates and recovery](RECOVERY.md) for later changes.
