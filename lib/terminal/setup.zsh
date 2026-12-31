#!/usr/bin/env -S zsh -f
# Send selections to the parent as plain lines. Never source profile data.
set -u
exec 3>&1 1>&2
source "${0:A:h}/choice.zsh" || exit 1
if [[ $1 == extras ]]; then
  shift
  add head "Optional tools" '' '' 0
  while (( $# >= 3 )); do
    add_task "$1" "$2" "$3" || exit 2
    shift 3
  done
  open_screen || exit 1
  pick || exit 0
  print -ru3 -- extras
  for ((i=2; i<=count; ++i)); do
    if [[ $sel[i] == 1 ]]; then print -ru3 -- "$name[i]"; fi
  done
  exit 0
fi
presets=(recommended minimal full custom import)
labels=("Recommended" "Minimal" "Full" "Choose environments" "Import a profile")
details=("Match installed development tools" "Core editor without language packs" "All environments, including games" "Select languages and tools individually" "Load a saved .toml file")
if [[ $1 == current ]]; then
  presets=(current "${presets[@]}")
  labels=("Keep current setup" "${labels[@]}")
  details=("Keep saved environments and preferences" "${details[@]}")
fi
shift
add head "Development environments" '' '' 0
while (( $# >= 3 )); do
  add task "$1" "$2" optional "$3" || exit 2
  shift 3
done
title="Install ApogeeNvim"
open_screen || exit 1
index=1
while true; do
  choose $index || exit 0
  index=$answer
  preset=$presets[answer]
  [[ $preset == custom ]] || break
  pick && break
done
selection=()
if [[ $preset == import ]]; then
  close_screen || exit 1
  print -n 'Profile path (no shell quotes): '
  IFS= read -r profile || exit 0
  [[ -n $profile ]] || exit 0
  print -rlu3 -- import "$profile"
  exit 0
fi
if [[ $preset == custom ]]; then
  for ((i=2; i<=count; ++i)); do
    if [[ $sel[i] == 1 ]]; then selection+=("$name[i]"); fi
  done
fi
if [[ $preset == current ]]; then
  print -ru3 -- current
  exit 0
fi
title="Launch preference"
labels=("Side by side" "Make ApogeeNvim the default")
details=("Keep nvim unchanged. Open with apogee." "Use the optional shell hook to route nvim through Orbit")
choose || exit 0
modes=(side-by-side default)
selected_mode=$modes[answer]
print -rlu3 -- "$preset" "$selected_mode" "${selection[@]}"
