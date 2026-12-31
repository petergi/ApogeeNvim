# The manager passes fixed fields as separate arguments, then the original
# editor arguments. No shell commands or filenames are evaluated as input.
set -u
source "${0:A:h}/choice.zsh" || exit 1
typeset -a names labels details catalog_names repos shown
integer profiles=$1
shift
for ((i=1; i<=profiles; ++i)); do
  names+=("$1")
  mark="  "
  [[ $6 == True ]] && mark="★ "
  labels+=("$mark$1")
  details+=("$2  ·  $3 plugins  ·  $4 tools" "Last opened   ${5/T/ }")
  shift 6
done
integer catalogue=$1
shift
for ((i=1; i<=catalogue; ++i)); do
  catalog_names+=("$1")
  repos+=("$2")
  shift 2
done
labels+=("  Clean session" "+ Install a distribution")

mode=profiles query='' searching=false action=''
integer cursor=1 top=1 room=1 selected=0
refresh() {
  local -a choices
  local i
  if [[ $mode == profiles ]]; then
    choices=("${labels[@]}")
  else
    choices=("${catalog_names[@]}")
  fi
  shown=()
  for ((i=1; i<=${#choices}; ++i)); do
    [[ ${(L)choices[i]} == *"${(L)query}"* ]] && shown+=("$i")
  done
  cursor=1 top=1
}

draw() {
  local i index row left right heading count_text
  integer available
  measure 88
  available=$((rows-11))
  ((available < 2)) && available=2
  room=$((available < ${#shown} ? available : ${#shown}))
  ((room < 1)) && room=1
  ((cursor > ${#shown})) && cursor=${#shown}
  ((cursor < 1)) && cursor=1
  ((cursor >= top+room)) && top=$((cursor-room+1))
  ((cursor < top)) && top=cursor
  ((top+room-1 > ${#shown})) && top=$((${#shown}-room+1))
  ((top < 1)) && top=1
  selected=${shown[cursor]:-0}
  frame=()
  heading="Orbit  ·  Profiles"
  [[ $mode == catalogue ]] && heading="Orbit  ·  Catalogue"
  count_text="${#shown} choices"
  ((${#shown} == 1)) && count_text="1 choice"
  ((width < 38)) && count_text=''
  box_top "$heading" "$count_text"
  if $searching; then
    fit " / $query▏" "$width"
    box_row "$accent$REPLY$off"
  elif [[ $mode == profiles ]]; then
    fit ' ★ default   / search   i catalogue' "$width"
    box_row "$dim$REPLY$off"
  else
    fit ' Select a starter to review the install plan.' "$width"
    box_row "$dim$REPLY$off"
  fi
  box_line
  if ((selected == 0)); then
    box_row ' No matches'
  else
    for ((i=top; i<top+room; ++i)); do
      index=$shown[i]
      if [[ $mode == profiles ]]; then
        row=$labels[index]
      else
        row="  $catalog_names[index]"
      fi
      if ((i == cursor)); then
        fit " ❯ $row" "$width"
        box_row "$accent$reverse$bold$REPLY$off"
      else
        fit "   $row" "$width"
        box_row "$REPLY"
      fi
    done
  fi
  box_line
  if ((selected == 0)); then
    left="Change your search" right="Esc clears the filter"
  elif [[ $mode == catalogue ]]; then
    left="github.com/$repos[selected]"
    right="Review the code before launching."
  elif ((selected <= profiles)); then
    left=$details[2*selected-1] right=$details[2*selected]
  elif ((selected == profiles+1)); then
    left="Neovim --clean" right="Skip your usual startup configuration."
  else
    left="Install a separate profile" right="Existing configurations stay in place."
  fi
  fit " $left" "$width"
  box_row "$bold$REPLY$off"
  fit " $right" "$width"
  box_row "$dim$REPLY$off"
  box_bottom
  if $searching; then
    frame+=("   Type to filter   Enter choose   Esc clear")
  elif [[ $mode == profiles ]]; then
    if ((cols < 57)); then
      frame+=("  Enter launch  Space default  q quit"
        "  p folder  c clone  b save  r restore")
    else
      frame+=("   j k move   Enter launch   Space default   q quit"
        "   p use for folder   c clone   b backup   r restore")
    fi
  else
    frame+=("   j k move   Enter review   / search   q back")
  fi
  draw_frame
}

tick=1
open_screen || exit 1
refresh
while [[ -z $action ]]; do
  draw || exit 1
  next_event
  [[ $event == closed ]] && exit 1
  if $searching; then
    case $event in
      esc) query='' searching=false; refresh; continue ;;
      $'\x7f'|$'\b') query=${query%?}; refresh; continue ;;
      [a-zA-Z0-9._-]) ((${#query} < 64)) && query+=$event; refresh; continue ;;
    esac
  fi
  case $event in
    up|k) (( --cursor )) ;;
    down|j) (( ++cursor )) ;;
    home) cursor=1 ;;
    end) cursor=${#shown} ;;
    pgup) (( cursor-=room )) ;;
    pgdn) (( cursor+=room )) ;;
    /) searching=true ;;
    q|esc)
      [[ $mode == profiles ]] && exit 0
      mode=profiles; refresh ;;
    i) mode=catalogue; refresh ;;
    enter)
      ((selected)) || continue
      if [[ $mode == catalogue ]]; then
        action=install
      elif ((selected <= profiles)); then
        action=launch
      elif ((selected == profiles+1)); then
        action=clean
      else
        mode=catalogue query='' searching=false; refresh
      fi ;;
    space|p|c|b|r)
      $searching && continue
      [[ $mode == profiles ]] && ((selected && selected <= profiles)) || continue
      case $event in
        space) action=default ;;
        p) action=project ;;
        c) action=clone ;;
        b) action=backup ;;
        r) action=restore ;;
      esac ;;
  esac
done
close_screen || exit 1
case $action in
  clean) exec "$ROOT/bin/apogee" orbit clean "$@" ;;
  clone)
    print -n 'New profile name (Enter to cancel): '
    IFS= read -r target || exit 0
    [[ -n $target ]] || exit 0
    exec "$ROOT/bin/apogee" orbit clone "$names[selected]" "$target" ;;
  install) exec "$ROOT/bin/apogee" orbit install "$catalog_names[selected]" ;;
  launch) exec "$ROOT/bin/apogee" orbit launch "$names[selected]" "$@" ;;
  *) exec "$ROOT/bin/apogee" orbit "$action" "$names[selected]" ;;
esac
