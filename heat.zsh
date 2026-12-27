# Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license.
# cli-kit heat: thermal typing. zsh only.
# Each letter you type takes a color from how fast you are typing, like a thermal camera:
# blue when slow, then purple, red, orange, and yellow when fast. It cools back to normal in about three seconds.
# Only the color changes. What you type, and what runs, stay exactly the same.
# Pasted text and lines brought back from history stay cool.
# It lasts until you close this window. Turn it off sooner with: heat-off
zmodload zsh/zle zsh/datetime zsh/mathfunc
autoload -Uz add-zle-hook-widget is-at-least
if ! is-at-least 5.9; then print -u2 'cli-kit heat needs zsh 5.9 or newer. This is zsh '$ZSH_VERSION'.'; return 1; fi

typeset -ga _heat_t _heat_h
typeset -g _heat_prev='' _heat_fd=''
typeset -gF _heat_last=0
typeset -g _heat_true=0
[[ $COLORTERM == (truecolor|24bit) ]] && _heat_true=1

# a temperature from 0 to 1, as a color: REPLY is what zsh wants after fg=
_heat_color() {
  local -F t=$1 u
  if (( ! _heat_true )); then
    if (( t < .3 )); then REPLY=63; elif (( t < .5 )); then REPLY=135; elif (( t < .7 )); then REPLY=203; elif (( t < .9 )); then REPLY=214; else REPLY=221; fi
    return
  fi
  local -a a b
  if (( t <= .35 )); then a=(110 130 255) b=(176 59 255); (( u = t / .35 ))
  elif (( t <= .6 )); then a=(176 59 255) b=(255 69 58); (( u = (t - .35) / .25 ))
  elif (( t <= .8 )); then a=(255 69 58) b=(255 159 10); (( u = (t - .6) / .2 ))
  else a=(255 159 10) b=(255 229 92); (( u = (t - .8) / .2 )); (( u > 1 )) && u=1
  fi
  printf -v REPLY '#%02x%02x%02x' $(( int(a[1] + (b[1] - a[1]) * u) )) $(( int(a[2] + (b[2] - a[2]) * u) )) $(( int(a[3] + (b[3] - a[3]) * u) ))
}

# colors every letter that is still warm. Returns 0 while anything is warm
_heat_paint() {
  local -F now=$EPOCHREALTIME k
  local -i i n=$#BUFFER hot=0
  # zsh stretches a color over letters typed next to it, so ours are tagged and taken out whole each time
  region_highlight=( ${region_highlight:#*memo=cli-kit-heat} )
  for (( i = 1; i <= n; i++ )); do
    (( ${_heat_h[i]:-0} > 0 )) || continue
    (( k = _heat_h[i] * exp(-(now - _heat_t[i]) / 1.15) ))
    if (( k < .06 )); then _heat_h[i]=0; continue; fi
    _heat_color $k
    region_highlight+=( "$(( i - 1 )) $i fg=$REPLY memo=cli-kit-heat" )
    hot=1
  done
  (( hot ))
}

# while letters are warm, the line is repainted about 14 times a second so they cool smoothly
_heat_start() {
  [[ -n $_heat_fd ]] && return
  exec {_heat_fd}< <(while sleep 0.07; do print; done)
  zle -F -w $_heat_fd _heat_tick
}
_heat_stop() {
  [[ -n $_heat_fd ]] || return
  zle -F $_heat_fd 2>/dev/null
  exec {_heat_fd}<&-
  _heat_fd=''
}
_heat_tick() {
  local l
  if ! read -r -u $1 l 2>/dev/null; then _heat_stop; return; fi
  _heat_paint || _heat_stop
  zle -R
}

# before each redraw: find what changed in the line. One new letter is typing, and takes the heat of your speed
_heat_redraw() {
  if [[ $BUFFER != $_heat_prev ]]; then
    local -i n=$#BUFFER m=$#_heat_prev p=0 s=0 i mid
    while (( p < n && p < m )) && [[ ${BUFFER[p+1]} == ${_heat_prev[p+1]} ]]; do (( p++ )); done
    while (( s < n - p && s < m - p )) && [[ ${BUFFER[n-s]} == ${_heat_prev[m-s]} ]]; do (( s++ )); done
    local -F now=$EPOCHREALTIME h=0
    (( mid = n - p - s ))
    if (( mid == 1 && m - p - s == 0 )); then
      (( h = .3 + (.24 - (now - _heat_last)) / .2 * .7 ))
      (( h > 1 )) && h=1
      (( h < .3 )) && h=.3
      _heat_last=$now
    fi
    local -a nt nh
    (( p )) && nt=( ${_heat_t[1,p]} ) nh=( ${_heat_h[1,p]} )
    for (( i = 0; i < mid; i++ )); do nt+=( $now ); nh+=( $h ); done
    (( s )) && nt+=( ${_heat_t[m-s+1,m]} ) && nh+=( ${_heat_h[m-s+1,m]} )
    _heat_t=( $nt )
    _heat_h=( $nh )
    _heat_prev=$BUFFER
  fi
  _heat_paint && _heat_start
  return 0
}
_heat_init() { _heat_t=() _heat_h=() _heat_prev=''; return 0 }
# the line that runs is left in its normal color
_heat_finish() { _heat_stop; _heat_h=(); region_highlight=( ${region_highlight:#*memo=cli-kit-heat} ); zle -R; return 0 }

zle -N _heat_tick
add-zle-hook-widget line-pre-redraw _heat_redraw
add-zle-hook-widget line-init _heat_init
add-zle-hook-widget line-finish _heat_finish

heat-off() {
  _heat_stop
  add-zle-hook-widget -d line-pre-redraw _heat_redraw
  add-zle-hook-widget -d line-init _heat_init
  add-zle-hook-widget -d line-finish _heat_finish
  zle -D _heat_tick 2>/dev/null
  unfunction _heat_color _heat_paint _heat_start _heat_stop _heat_tick _heat_redraw _heat_init _heat_finish heat-off 2>/dev/null
  unset _heat_t _heat_h _heat_prev _heat_fd _heat_last _heat_true
}
