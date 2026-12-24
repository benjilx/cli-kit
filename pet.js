#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// A small pet that lives on your prompt. It jumps when a command works, winces when one fails,
// blinks, yawns, falls asleep after five idle seconds, and gets bigger the more days in a row you show up.
// Turn it on:  eval "$(cli-kit pet --shell)"     (zsh puts it at the right end of the prompt, bash at the start)
// See it:      node pet.js
// Only text:   const { pet } = require('./pet.js'); pet({ mood: 'good', since: 0 }).face
//
// pet({ mood, since, idle, clock, days }) gives { face, tone }.
// mood = how the last command went: 'ok', 'good', or 'bad'. since = seconds since it finished. idle = seconds since you last typed.
// clock = the time in whole seconds, for the blink. days = days in a row. tone = '', 'good', 'bad', or 'asleep'.
(function () {
  function pet({ mood = 'ok', since = 99, idle = 0, clock = 0, days = 1 } = {}) {
    let eyes = 'o.o', left = '(', right = ')', tail = '', tone = '';
    if (since < 2 && mood === 'good') { eyes = '^o^'; left = '\\('; right = ')/'; tone = 'good'; }
    else if (since < 2 && mood === 'bad') { eyes = '>.<'; tone = 'bad'; }
    else if (idle >= 5) { eyes = '-.-'; tone = 'asleep'; tail = clock % 2 ? ' zZ' : ' zz'; }
    else if (idle === 4) eyes = '-o-';
    else if (clock % 4 === 3) eyes = '-.-';
    const pad = days >= 7 ? '  ' : days >= 3 ? ' ' : '';
    return { face: left + pad + eyes + pad + right + tail, tone };
  }

  // the lines for your shell. They are plain shell, so nothing else runs while you type.
  const SHELL = "# cli-kit pet: a small pet on your prompt. It lasts until you close this window.\n_pet_dir=\"${XDG_STATE_HOME:-$HOME/.local/state}\"; _pet_file=\"$_pet_dir/cli-kit-pet\"; _pet_days=1\n_pet_count() {  # how many days in a row you have opened a terminal with the pet\n  local today last n; today=$(date +%F); last=; n=0\n  mkdir -p \"$_pet_dir\" 2>/dev/null; [ -r \"$_pet_file\" ] && read -r last n < \"$_pet_file\"\n  case \"$n\" in ''|*[!0-9]*) n=0;; esac\n  if [ \"$last\" != \"$today\" ]; then\n    if [ \"$last\" = \"$(date -v-1d +%F 2>/dev/null || date -d yesterday +%F 2>/dev/null)\" ]; then n=$((n + 1)); else n=1; fi\n  fi\n  [ \"$n\" -lt 1 ] && n=1\n  printf '%s %s\\n' \"$today\" \"$n\" > \"$_pet_file\" 2>/dev/null; _pet_days=$n\n}\n_pet_count\nif [ -n \"$ZSH_VERSION\" ]; then zmodload zsh/datetime 2>/dev/null; _pet_now() { _pet_t=$EPOCHSECONDS; }; else _pet_now() { _pet_t=$(date +%s); }; fi\n_pet_now; _pet_last=$_pet_t; _pet_at=0; _pet_mood=ok; _pet_ran=0; _pet_face=; _pet_tone=\n_pet_draw() {  # the face, from how the last command went, the clock, and how long you have been idle\n  local idle since eyes left right tail pad\n  _pet_now; idle=$((_pet_t - _pet_last)); since=$((_pet_t - _pet_at)); left='('; right=')'; tail=; _pet_tone=\n  if [ \"$since\" -lt 2 ] && [ \"$_pet_mood\" = good ]; then eyes='^o^'; left='\\('; right=')/'; _pet_tone=good\n  elif [ \"$since\" -lt 2 ] && [ \"$_pet_mood\" = bad ]; then eyes='>.<'; _pet_tone=bad\n  elif [ \"$idle\" -ge 5 ]; then eyes='-.-'; _pet_tone=asleep; if [ $((_pet_t % 2)) -eq 0 ]; then tail=' zz'; else tail=' zZ'; fi\n  elif [ \"$idle\" -eq 4 ]; then eyes='-o-'\n  elif [ $((_pet_t % 4)) -eq 3 ]; then eyes='-.-'\n  else eyes='o.o'; fi\n  if [ \"$_pet_days\" -ge 7 ]; then pad='  '; elif [ \"$_pet_days\" -ge 3 ]; then pad=' '; else pad=; fi\n  _pet_face=\"$left$pad$eyes$pad$right$tail\"\n}\nif [ -n \"$ZSH_VERSION\" ]; then\n  _pet_show() { _pet_draw; case $_pet_tone in good) RPROMPT=\"%F{green}${_pet_face}%f\";; bad) RPROMPT=\"%F{red}${_pet_face}%f\";; asleep) RPROMPT=\"%F{8}${_pet_face}%f\";; *) RPROMPT=$_pet_face;; esac; }\n  _pet_precmd() { local s=$?; if [ \"$_pet_ran\" = 1 ]; then if [ $s -eq 0 ]; then _pet_mood=good; else _pet_mood=bad; fi; _pet_now; _pet_at=$_pet_t; fi; _pet_ran=0; _pet_now; _pet_last=$_pet_t; _pet_show; }\n  _pet_preexec() { _pet_ran=1; }\n  autoload -Uz add-zsh-hook; add-zsh-hook precmd _pet_precmd; add-zsh-hook preexec _pet_preexec\n  _pet_key() { _pet_now; _pet_last=$_pet_t; zle .self-insert; }; zle -N self-insert _pet_key\n  setopt transient_rprompt\n  TMOUT=1; TRAPALRM() { _pet_show; zle && zle reset-prompt; }\nelse\n  _pet_ps1=$PS1; _pet_seen=$(history 1 2>/dev/null | awk '{print $1}')\n  _pet_prompt() { local s=$? n; n=$(history 1 2>/dev/null | awk '{print $1}'); if [ \"$n\" != \"$_pet_seen\" ]; then if [ $s -eq 0 ]; then _pet_mood=good; else _pet_mood=bad; fi; _pet_now; _pet_at=$_pet_t; _pet_seen=$n; fi; _pet_now; _pet_last=$_pet_t; _pet_draw; PS1=\"${_pet_face//\\\\/\\\\\\\\} $_pet_ps1\"; }\n  PROMPT_COMMAND=\"_pet_prompt${PROMPT_COMMAND:+; $PROMPT_COMMAND}\"\nfi";

  // days in a row, from the same file the shell lines keep
  function streak() {
    const fs = require('fs'), path = require('path'), file = path.join(process.env.XDG_STATE_HOME || path.join(require('os').homedir(), '.local', 'state'), 'cli-kit-pet');
    try { const [day, n] = fs.readFileSync(file, 'utf8').trim().split(' '), d = new Date(), today = [d.getFullYear(), String(d.getMonth() + 1).padStart(2, '0'), String(d.getDate()).padStart(2, '0')].join('-'); d.setDate(d.getDate() - 1); const before = [d.getFullYear(), String(d.getMonth() + 1).padStart(2, '0'), String(d.getDate()).padStart(2, '0')].join('-'); return day === today || day === before ? Math.max(1, parseInt(n, 10) || 1) : 0; } catch (e) { return 0; }
  }

  function main(args = process.argv.slice(2)) {
    if (args[0] === '--shell') { console.log(SHELL); return 0; }
    if (args.length) { console.error('Usage: cli-kit pet\n       eval "$(cli-kit pet --shell)"'); return 1; }
    const days = streak();
    console.log(pet({ days: days || 1 }).face + '  ' + (days ? days + (days === 1 ? ' day' : ' days') + ' in a row' : 'not on your prompt yet'));
    console.log('\nPut it on your prompt:  eval "$(cli-kit pet --shell)"');
    return 0;
  }

  const api = { pet, PET_SHELL: SHELL, main };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; if (require.main === module) process.exit(main() || 0); }
  if (typeof window !== 'undefined') window.pet = pet;
})();
