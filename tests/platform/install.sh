#!/bin/sh
# Invoked by the platform workflow on disposable systems only. A private
# HOME isolates editor settings, but the package installs are system-wide.
set -eu
case "$1" in
  macos)
    test "${RUNNER_ENVIRONMENT:-}" = github-hosted
    test "$(uname -s)" = Darwin
    test "$(uname -m)" = "$2"
    extras="fd monitor"
    ;;
  wsl2|arch|fedora)
    test -f /run/apogee-test
    test "$(uname -m)" = x86_64
    test "$(id -u)" -eq 0
    extras="fd images pdf"
    ;;
  *) exit 2 ;;
esac
uname -smr
export HOME
HOME=$(mktemp -d)
unset XDG_CONFIG_HOME XDG_CACHE_HOME XDG_STATE_HOME XDG_DATA_HOME
export PATH="$HOME/.local/bin:$PATH" HOMEBREW_NO_ANALYTICS=1
# Split the fixed list of extras into individual CLI arguments.
# shellcheck disable=SC2086
set -- --env lua,python,docs --extras $extras --no-auto-install --dependencies automatic
./bin/install "$@" --dry-run
test ! -e "$HOME/.config/apogee"
./bin/install "$@" --yes
test -L "$HOME/.config/apogee"
test -L "$HOME/.local/bin/apogee"
apogee doctor
python3 - <<'PY'
import json
from pathlib import Path
journal = Path.home() / ".local/state/apogee/manager/install.log"
events = [json.loads(line) for line in journal.read_text().splitlines()]
packages = [e for e in events if e["action"] == "package"]
assert packages, "No real package installation was exercised"
for event in packages:
    assert event["ok"], event["tools"]
    print("Installed:", ", ".join(event["tools"]))
PY
python3 -m venv "$HOME/venv"
"$HOME/venv/bin/python" -c 'import sys; assert sys.prefix != sys.base_prefix'
node --version
npm --version
rg --version
if command -v fd >/dev/null; then fd --version; else fdfind --version; fi
if [ "$(uname -s)" = Darwin ]; then
  btm --version
else
  gs --version
  if command -v magick >/dev/null; then magick -version; else convert -version; fi
fi
apogee --clean --headless -i NONE -n -c 'lua if vim.fn.has("nvim-0.13") ~= 1 or vim.env.NVIM_APPNAME ~= "apogee" then vim.cmd("cquit") end' -c qa
./bin/install "$@" --dry-run > "$HOME/recheck"
if grep -E 'Manual  |(brew|dnf|apt-get) install|pacman -S' "$HOME/recheck"; then
  echo 'The installer still recommends a selected package.' >&2
  exit 1
fi
echo 'Verified automatic installation, selected tools, clean editor launch and repeat plan.'
