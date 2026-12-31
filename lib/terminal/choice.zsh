# Shared Apogee menus. Loaded by dedicated zsh -f processes.
ROOT=${0:A:h:h:h}
source "$ROOT/vendor/lyra/lyra.zsh" || exit 1
trap close_screen EXIT
trap 'exit 130' INT TERM HUP
trap 'exit 141' PIPE
accent=$cyan
if [[ ${APOGEE_THEME:-terminal} == mono ]]; then
  accent='' dim='' reverse='' bold='' off='' cyan='' green='' red='' yellow=''
elif [[ -n $cyan && ${TERM:-dumb} == *256color* ]]; then
  case ${APOGEE_THEME:-terminal} in
    dark) accent=$'\e[38;5;81m' ;;
    light) accent=$'\e[38;5;25m' ;;
  esac
fi

choice_screen() {
  local i first last limit label
  measure 70
  frame=("")
  if ((rows >= 21 && cols >= 54)); then
    frame+=("    $accent✦$off  ${bold}A P O G E E$off   ${dim}N V I M$off" "")
  fi
  box_top "$title" ""
  limit=$((rows - ${#frame} - 8))
  ((limit < 1)) && limit=1
  first=$((at > limit ? at - limit + 1 : 1))
  last=$((first + limit - 1))
  ((last > ${#labels})) && last=${#labels}
  for ((i=first; i<=last; i++)); do
    label="   ${labels[i]}"
    if [[ $i == "$at" ]]; then label=" ❯ ${labels[i]}"; fi
    fit "$label" $((width - 2))
    if ((i == at)); then
      box_row " $accent$reverse$bold$REPLY$off"
    else
      box_row " $REPLY"
    fi
  done
  box_line
  fit "${details[at]}" $((width - 4))
  box_row "  $dim$REPLY$off"
  box_bottom
  if ((cols < 52)); then
    frame+=("   ↑↓  Enter  q")
  else
    frame+=("   ${dim}↑↓ / j k    Enter select    q cancel$off")
  fi
  draw_frame
}

choose() {
  local at=${1:-1}
  answer=0
  local prev='at=$((at == 1 ? ${#labels} : at - 1))'
  local next='at=$((at == ${#labels} ? 1 : at + 1))'
  bind up "$prev" k "$prev" down "$next" j "$next" home 'at=1' end 'at=${#labels}' \
    enter 'answer=$at; leave' space 'answer=$at; leave' q leave esc leave
  run_screen choice_screen
  ((answer > 0))
}
