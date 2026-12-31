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

## Verify a signed tag

Use `--verify-tag` with an explicit version tag to require Git signature
verification before checkout. This requires a trusted local Git setup.
For SSH signatures, configure [Git’s allowed signers file](https://git-scm.com/docs/git-config#Documentation/git-config.txt-gpgsshallowedSignersFile)
with the publisher you trust. Verify the signing identity independently.
A signature from any signer your Git configuration trusts can pass.
Do not obtain a trust list from the checkout you are about to verify.

Verification checks the signature, the signed tag name and the target
commit. A missing, unsigned, untrusted or mismatched tag stops setup.
Omitting this flag preserves the original workflow. A branch or a raw
commit ID cannot be used with this flag.

Run the installer as your regular user. A downloaded checkout can execute
code during installation. Signature checks establish the signer, not the
safety of the code or of subsequent dependencies.
