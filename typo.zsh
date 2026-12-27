# Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license.
# cli-kit typo: autocorrect for the command line, the way a phone does it. zsh only.
# A small bubble shows the fix above the word you mistyped, and space takes it.
# Backspace right after puts back what you typed, and that word is left alone for the rest of the line.
# Enter never changes anything: what runs is what you see.
# It fixes three things: the command (gti), the word after git, npm, brew and a few more (isntall),
# and a file or folder for commands that open things (cd Dekstop).
# It lasts until you close this window. Turn it off sooner with: typo-off
zmodload zsh/zle
autoload -Uz add-zle-hook-widget add-zsh-hook is-at-least

typeset -gA _typo_subs _typo_set
_typo_subs=(
  git 'add bisect blame branch checkout cherry-pick clone commit config diff fetch grep init log merge mv pull push rebase reflog remote reset restore revert rm show stash status switch tag worktree'
  npm 'audit ci config create exec init install link login outdated pack publish rebuild run start stop test uninstall update version'
  pnpm 'add audit build create dev dlx exec init install link list outdated publish remove run start test update'
  yarn 'add audit build create dev dlx exec init install link list outdated publish remove run start test upgrade'
  brew 'cleanup doctor info install list outdated reinstall search services tap uninstall update upgrade'
  cargo 'add bench build check clean clippy doc fmt init install new publish run test update'
  docker 'build compose exec images inspect login logs network ps pull push restart rm rmi run start stop volume'
)
# commands that open something that is already there, so a near miss is a typo and not a new name
typeset -ga _typo_opens _typo_no _typo_common
# for a command, two swapped letters may become any command you have. Any other slip only becomes one of these,
# so a name it does not know is never turned into some other command that happens to be one letter away.
_typo_common=(git npm npx node python python3 pip pip3 docker brew cargo make code curl grep echo touch mkdir clear sudo ssh yarn pnpm vim nano open kill which chmod)
_typo_opens=(cd ls cat less more open code vim nvim nano bat head tail)
typeset -g _typo_fix= _typo_word= _typo_last= _typo_after= _typo_undo= _typo_was= _typo_mode=cmd
typeset -gi _typo_start=0 _typo_drawn=0 _typo_pw=0 _typo_above=1 _typo_strict=0

_typo_has() {
  if [[ $_typo_mode == cmd ]]; then (( _typo_strict == 0 || ${_typo_common[(Ie)$1]} )) && (( $+commands[$1] || $+aliases[$1] || $+functions[$1] || $+builtins[$1] || ${reswords[(Ie)$1]} ))
  else (( $+_typo_set[$1] )); fi
}

# the nearest real word, one slip away: two letters swapped, one missing, one extra, or one wrong. Sets REPLY.
_typo_near() {
  emulate -L zsh
  local w=$1 c ch abc=abcdefghijklmnopqrstuvwxyz0123456789-_.
  integer i n=${#1}
  REPLY=; _typo_strict=0
  for (( i = 1; i < n; i++ )); do c=${w[1,i-1]}${w[i+1]}${w[i]}${w[i+2,-1]}; [[ $c != $w ]] && _typo_has $c && { REPLY=$c; return 0 }; done
  _typo_strict=1
  for (( i = 0; i <= n; i++ )); do for ch in ${(s::)abc}; do c=${w[1,i]}$ch${w[i+1,-1]}; _typo_has $c && { REPLY=$c; return 0 }; done; done
  for (( i = 1; i <= n; i++ )); do c=${w[1,i-1]}${w[i+1,-1]}; (( ${#c} > 1 )) && _typo_has $c && { REPLY=$c; return 0 }; done
  for (( i = 1; i <= n; i++ )); do for ch in ${(s::)abc}; do c=${w[1,i-1]}$ch${w[i+1,-1]}; [[ $c != $w ]] && _typo_has $c && { REPLY=$c; return 0 }; done; done
  return 1
}

# looks at the word the cursor is at the end of, and sets _typo_fix (empty when there is nothing to fix)
_typo_look() {
  emulate -L zsh; setopt extendedglob
  if [[ -n $RBUFFER && $RBUFFER != ' '* ]] || [[ $BUFFER == *$'\n'* ]]; then _typo_fix=; _typo_last=; return; fi
  local word=${LBUFFER##* } before
  before=${LBUFFER[1,$(( ${#LBUFFER} - ${#word} ))]}
  if [[ "$before|$word" == $_typo_last ]]; then return; fi
  _typo_last="$before|$word"; _typo_fix=; _typo_word=$word; _typo_start=${#before}
  (( ${#word} < 3 )) && return
  [[ $word == -* || $word == *[^A-Za-z0-9._/~-]* ]] && return
  (( ${_typo_no[(Ie)$word]} )) && return
  local -a words; words=(${=before})
  local first=${words[1]} prev=${words[-1]}
  if (( ${#words} == 0 )) || [[ $prev == (sudo|'|'|'&&'|'||'|';') ]]; then
    [[ $word == */* ]] && return
    _typo_mode=cmd; _typo_strict=0
    _typo_has $word && return
    (( $+_typo_subs[$word] || ${_typo_common[(Ie)$word]} )) && return   # a real tool, even if it is not installed here
    [[ -n ${commands[(i)${(b)word}*]} || -n ${aliases[(i)${(b)word}*]} || -n ${functions[(i)${(b)word}*]} || -n ${builtins[(i)${(b)word}*]} ]] && return   # still typing a longer one
    _typo_near $word && _typo_fix=$REPLY
    return
  fi
  local x
  if (( ${#words} == 1 )) && (( $+_typo_subs[$first] )); then
    _typo_set=(); for x in ${=_typo_subs[$first]}; do _typo_set[$x]=1; done
    _typo_mode=set
    _typo_has $word && return
    [[ -n ${_typo_set[(i)${(b)word}*]} ]] && return
    _typo_near $word && _typo_fix=$REPLY
    return
  fi
  if (( ${_typo_opens[(Ie)$first]} )); then
    local full=${word/#\~/$HOME} dir base
    [[ -e $full ]] && return
    if [[ $full == */* ]]; then dir=${full%/*}; base=${full##*/}; [[ -z $dir ]] && dir=/; else dir=.; base=$full; fi
    [[ -d $dir && ${#base} -ge 3 ]] || return
    local -a names; names=($dir/*(N:t) $dir/.[^.]*(N:t))
    (( ${#names} == 0 || ${#names} > 400 )) && return
    local low=${(L)base} name hit=
    _typo_set=()
    for name in $names; do
      [[ ${(L)name} == $low ]] && hit=$name                       # only the capitals were wrong
      [[ ${(L)name} == ${low}* && ${(L)name} != $low ]] && return  # still typing a longer one
      _typo_set[${(L)name}]=$name
    done
    if [[ -z $hit ]]; then _typo_mode=set; _typo_near $low && hit=${_typo_set[$REPLY]}; fi
    [[ -n $hit ]] && _typo_fix=${word%$base}$hit
  fi
}

# draws the bubble on the empty line above the prompt, or under the line when the prompt has no room above it
_typo_show() {
  emulate -L zsh
  if is-at-least 5.9; then region_highlight=("${(@)region_highlight:#*memo=cli-kit-typo}"); fi
  if [[ -z $_typo_fix ]]; then
    if (( _typo_drawn == 1 )); then print -n -- $'\e7\e[A\e[2K\e8' > /dev/tty; elif (( _typo_drawn == 2 )); then zle -M ''; fi
    _typo_drawn=0; return
  fi
  if is-at-least 5.9; then region_highlight+=("$_typo_start $(( _typo_start + ${#_typo_word} )) bg=24,memo=cli-kit-typo"); fi
  integer col=$(( _typo_pw + _typo_start ))
  if (( _typo_above && _typo_pw + ${#BUFFER} + 1 < COLUMNS && col + ${#_typo_fix} + 2 <= COLUMNS )); then
    (( col < 1 )) && col=1
    print -n -- $'\e7\e[A\e[2K\e['$col$'G\e[48;5;255m\e[38;5;26m '"$_typo_fix"$' \e[0m\e8' > /dev/tty
    _typo_drawn=1
  else
    zle -M "$_typo_fix  (space takes it)"
    _typo_drawn=2
  fi
}
_typo_redraw() { _typo_look; _typo_show }

# a new line: forget the last one, and measure the prompt so the bubble lands above the right letters
_typo_init() {
  emulate -L zsh; setopt extendedglob
  _typo_fix=; _typo_last=; _typo_after=; _typo_drawn=0; _typo_no=()
  local p=${(%%)PROMPT}
  if [[ $p == *$'\n'* ]]; then _typo_above=0; else _typo_above=1; fi
  p=${p##*$'\n'}; p=${p//$'\e'\[[0-9;]#[a-zA-Z]/}
  _typo_pw=${#p}
}
_typo_finish() { (( _typo_drawn == 1 )) && print -n -- $'\e7\e[A\e[2K\e8' > /dev/tty; _typo_drawn=0; _typo_fix= }
# keeps one empty line above the prompt for the bubble
_typo_precmd() { [[ ${(%%)PROMPT} == *$'\n'* ]] || print }

_typo_space() {
  if [[ -n $_typo_fix && ( -z $RBUFFER || $RBUFFER == ' '* ) && ${LBUFFER[_typo_start+1,-1]} == $_typo_word ]]; then
    _typo_undo=$LBUFFER; _typo_was=$_typo_word
    LBUFFER=${LBUFFER[1,_typo_start]}$_typo_fix
    _typo_after="$LBUFFER "; _typo_fix=
  else
    _typo_after=
  fi
  zle ${_typo_space_was:-self-insert}
}
_typo_back() {
  if [[ -n $_typo_after && $LBUFFER == $_typo_after ]]; then
    LBUFFER=$_typo_undo; _typo_no+=($_typo_was); _typo_after=; _typo_last=
  else
    _typo_after=
    zle ${_typo_back_was:-backward-delete-char}
  fi
}

typo-off() {
  add-zle-hook-widget -d line-pre-redraw _typo_redraw; add-zle-hook-widget -d line-init _typo_init; add-zle-hook-widget -d line-finish _typo_finish
  add-zsh-hook -d precmd _typo_precmd
  bindkey ' ' ${_typo_space_was:-self-insert}; bindkey '^?' ${_typo_back_was:-backward-delete-char}; bindkey '^H' ${_typo_back_was:-backward-delete-char}
  print 'Autocorrect is off.'
}

() {
  local was
  was=${${(z)"$(bindkey ' ')"}[-1]}; [[ -n $was && $was != _typo_space ]] && typeset -g _typo_space_was=$was
  was=${${(z)"$(bindkey '^?')"}[-1]}; [[ -n $was && $was != _typo_back ]] && typeset -g _typo_back_was=$was
}
zle -N _typo_space; zle -N _typo_back
bindkey ' ' _typo_space; bindkey '^?' _typo_back; bindkey '^H' _typo_back
add-zle-hook-widget line-pre-redraw _typo_redraw
add-zle-hook-widget line-init _typo_init
add-zle-hook-widget line-finish _typo_finish
add-zsh-hook precmd _typo_precmd
