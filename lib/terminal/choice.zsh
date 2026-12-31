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

menu_version=''
choice_screen() {
  local i first last limit label heading=$title badge=''
  measure 70
  frame=()
  [[ $screen_mode == inline ]] || frame+=("")
  if [[ $screen_mode == full ]] && ((rows >= 21 && cols >= 54)); then
    frame+=("    $accent✦$off  ${bold}A P O G E E$off   ${dim}N V I M$off" "")
  fi
  if [[ -n $menu_version ]]; then
    # Lyra uses six columns for the border and spaces around the two labels.
    (( ${#heading} + ${#menu_version} + 6 > width )) && heading=Menu
    (( ${#heading} + ${#menu_version} + 6 <= width )) && badge="$dim$menu_version"
  fi
  box_top "$heading" "$badge"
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

# Zsh passes the local choice and cursor to named callbacks by dynamic scope.
_choice_key() {
  case $event in
    up|k) at=$((at == 1 ? ${#labels} : at - 1)) ;;
    down|j) at=$((at == ${#labels} ? 1 : at + 1)) ;;
    home) at=1 ;;
    end) at=${#labels} ;;
    enter|space) answer=$at; leave ;;
  esac
}

choose() {
  local at=${1:-1} key
  answer=0
  for key in up k down j home end enter space; do
    bind "$key" _choice_key || exit 2
  done
  bind q leave esc leave || exit 2
  run_screen choice_screen || exit 1
  (( answer > 0 ))
}
