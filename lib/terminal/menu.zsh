#!/usr/bin/env -S zsh -f
set -u
source "${0:A:h}/choice.zsh" || exit 1
title="Workspace"
if [[ -f $ROOT/VERSION && -r $ROOT/VERSION ]]; then
  release=$(<"$ROOT/VERSION")
  if [[ $release == <->.<->.<->* && $release != *[^a-zA-Z0-9.+-]* ]]; then
    menu_version="v$release"
  fi
fi
labels=("Launch ApogeeNvim" "Orbit" "Environments" "Health" "Customize" "Backups" "Check for updates" "Documentation")
details=("Open the editor in this directory" "Switch, clone or inspect a profile" "Review active language packs" "Check the installation and runtime dependencies" "Choose components and review changes" "List recovery snapshots" "Query the configured release source" "Open the getting started guide")
open_screen "${1-full}" || exit 1
choose || exit 0
close_screen || exit 1
case $answer in
  1) exec "$ROOT/bin/apogee" . ;;
  2) exec "$ROOT/bin/apogee" orbit ;;
  3) exec "$ROOT/bin/apogee" env list ;;
  4) exec "$ROOT/bin/apogee" doctor ;;
  5) exec "$ROOT/bin/apogee" install ;;
  6) exec "$ROOT/bin/apogee" backup --list ;;
  7) exec "$ROOT/bin/apogee" update --check ;;
  8) exec "$ROOT/bin/apogee" "$ROOT/docs/GETTING_STARTED.md" ;;
esac
