#!/bin/sh
# Keep the Intel first-launch check independent of Homebrew source builds.
set -eu
test "${RUNNER_ENVIRONMENT:-}" = github-hosted
test "$(uname -sm)" = "Darwin x86_64"
export HOME
HOME=$(mktemp -d)
unset XDG_CONFIG_HOME XDG_CACHE_HOME XDG_STATE_HOME XDG_DATA_HOME
fetch() {
  curl --proto '=https' --proto-redir '=https' -fsSL --retry 3 -o "$HOME/$1" "$2"
  echo "$3  $HOME/$1" | shasum -a 256 -c -
  tar -xzf "$HOME/$1" -C "$HOME"
}
fetch nvim.tar.gz \
  https://github.com/neovim/neovim/releases/download/v0.13.0/nvim-macos-x86_64.tar.gz \
  3762e9267659514fd361f3bed754be47ac28b416c4fa83098c88ff2a286eee79
fetch rg.tar.gz \
  https://github.com/BurntSushi/ripgrep/releases/download/16.0.0/ripgrep-16.0.0-x86_64-apple-darwin.tar.gz \
  aa9183b0e0bfac03c5818895ad18b75001c402d230063898abfe5a58cd413caa
export PATH="$HOME/.local/bin:$HOME/nvim-macos-x86_64/bin:$HOME/ripgrep-16.0.0-x86_64-apple-darwin:$PATH"
test "$(command -v nvim)" = "$HOME/nvim-macos-x86_64/bin/nvim"
test "$(command -v rg)" = "$HOME/ripgrep-16.0.0-x86_64-apple-darwin/rg"
nvim --version
rg --version
./bin/install --preset minimal --dependencies manual --no-auto-install --provision --yes
apogee doctor
apogee --headless -n -i NONE --cmd 'set lines=40 columns=120' \
  '+lua local ok=pcall(function() local d=require("snacks").dashboard(); assert(d.win and vim.fn.maparg(" pe","n")~="") end); if not ok then vim.cmd("cquit") end' +qa
