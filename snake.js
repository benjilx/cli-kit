#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Play snake while the install runs: everything the command installs is the snake's food, and the arrow keys steer.
// Try it:     node snake.js                      a sample install
// Use it:     node snake.js npm install          (or: cli-kit snake npm install)
// In code:    const { snakeRun } = require('./snake.js'); const { code, eaten } = await snakeRun(['npm', 'install'])
//
// With npm it asks npm to say which packages it fetches, so each food has a package's name. Those extra lines are not shown afterward.
// With any other command, each line it prints is a food. What the command printed is held back and shown when it ends, with its exit code passed on.
// The pieces, as plain functions that only make text:
//   snakeStart(width, height)            a new board
//   snakeStep(state, name, steer)        one move; name is the food waiting to come in, if any; steer is 0 right, 1 down, 2 left, 3 up.
//                                        Leave steer out and the snake finds its own way. Gives back true when it ate
//   snake(state, { label, right, hint, color }) the board as lines of text
// Steering, the edges wrap around. Running into yourself costs your length, never the install.
// With no keyboard (a script, a pipe) or with --auto, the snake plays itself.
(function () {
  'use strict';
  const DIRS = [[1, 0], [0, 1], [-1, 0], [0, -1]], FOODS = [81, 255, 39, 44, 177, 105, 220, 214, 203, 204];
  const key = (x, y) => x + ',' + y;

  function snakeStart(width = 20, height = 10, seed = 7) {
    const w = Math.max(6, Math.floor(width)), h = Math.max(4, Math.floor(height)), y = h >> 1;
    return { w, h, body: [[4, y], [3, y], [2, y]], dir: 0, grow: 0, food: null, foods: 0, eaten: 0, crashes: 0, hurt: 0, seed };
  }

  // one move. If there is no food on the board and a name is waiting, the food comes in first
  function snakeStep(s, name, steer) {
    if (!s.food && name) {
      const taken = new Set(s.body.map(([x, y]) => key(x, y))), free = [];
      for (let y = 0; y < s.h; y++) for (let x = 0; x < s.w; x++) if (!taken.has(key(x, y))) free.push([x, y]);
      if (free.length) { s.seed = (s.seed * 48271) % 2147483647; const [x, y] = free[s.seed % free.length]; s.food = { x, y, name: String(name), n: s.foods++ }; }
    }
    const blocked = new Set((s.grow ? s.body : s.body.slice(0, -1)).map(([x, y]) => key(x, y))), [hx, hy] = s.body[0];
    const open = (x, y) => x >= 0 && y >= 0 && x < s.w && y < s.h && !blocked.has(key(x, y));
    if (s.hurt) s.hurt--;
    if (steer === 0 || steer === 1 || steer === 2 || steer === 3) { // steered: the edges wrap, and running into yourself costs your length
      const d = (steer + 2) % 4 === s.dir ? s.dir : steer, nx = (hx + DIRS[d][0] + s.w) % s.w, ny = (hy + DIRS[d][1] + s.h) % s.h;
      s.dir = d;
      if (blocked.has(key(nx, ny))) { s.body.length = Math.min(3, s.body.length); s.grow = 0; s.crashes++; s.hurt = 5; return false; }
      s.body.unshift([nx, ny]);
      let ate = false;
      if (s.food && nx === s.food.x && ny === s.food.y) { ate = true; s.food = null; s.eaten++; if (s.body.length < s.w * s.h / 3) s.grow++; }
      if (s.grow) s.grow--; else s.body.pop();
      return ate;
    }
    let go = -1;
    if (s.food) { // the shortest way there, around its own body
      const from = new Map([[key(hx, hy), -1]]), q = [[hx, hy, -1]];
      for (let i = 0; i < q.length && go < 0; i++) { const [x, y, first] = q[i];
        for (let d = 0; d < 4; d++) { const nx = x + DIRS[d][0], ny = y + DIRS[d][1], k = key(nx, ny); if (!open(nx, ny) || from.has(k)) continue; const f = first < 0 ? d : first; from.set(k, f); if (nx === s.food.x && ny === s.food.y) { go = f; break; } q.push([nx, ny, f]); } }
    }
    if (go < 0) for (const d of [s.dir, (s.dir + 1) % 4, (s.dir + 3) % 4]) if (open(hx + DIRS[d][0], hy + DIRS[d][1])) { go = d; break; }
    if (go < 0) return false; // boxed in: wait for the tail to move
    s.dir = go; s.body.unshift([hx + DIRS[go][0], hy + DIRS[go][1]]);
    let ate = false;
    if (s.food && s.body[0][0] === s.food.x && s.body[0][1] === s.food.y) { ate = true; s.food = null; s.eaten++; if (s.body.length < s.w * s.h / 3) s.grow++; }
    if (s.grow) s.grow--; else s.body.pop();
    return ate;
  }

  // the board as lines: a line of words on top, then the box
  function snake(s, { label = '', right = '', hint = '', color = true } = {}) {
    const W = s.w * 2, body = new Set(s.body.map(([x, y]) => key(x, y))), head = key(s.body[0][0], s.body[0][1]);
    const tone = (t, c) => (color ? `\x1b[${c}m${t}\x1b[0m` : t), f = s.food, fc = f ? `38;5;${FOODS[f.n % FOODS.length]}` : '';
    const name = f ? f.name : '', room = W + 2 - right.length - label.length - (f ? 4 : 1), shown = name.length > room ? name.slice(0, Math.max(0, room - 1)) + '…' : name;
    const left = label + (f ? ' ' + tone('■', fc) + ' ' + shown : ''), used = label.length + (f ? 3 + shown.length : 0);
    const lines = [(color && label ? `\x1b[2m${label}\x1b[0m` + left.slice(label.length) : left) + ' '.repeat(Math.max(1, W + 2 - used - right.length)) + tone(right, 2), tone('╭' + '─'.repeat(W) + '╮', 2)];
    for (let y = 0; y < s.h; y++) { let row = '';
      for (let x = 0; x < s.w; x++) { const k = key(x, y); row += k === head ? tone(color ? '██' : '▓▓', s.hurt ? 91 : 92) : body.has(k) ? tone('██', 32) : f && f.x === x && f.y === y ? tone(color ? '▐▌' : '<>', fc) : tone('· ', 2); }
      lines.push(tone('│', 2) + row + tone('│', 2)); }
    lines.push(tone('╰' + '─'.repeat(W) + '╯', 2));
    if (hint) lines.push(tone(hint, 2));
    return lines;
  }

  // the name of what a line is about: a package from the npm registry, the thing after "Collecting" or "Downloading", else its first real word
  const STOP = new Set(['npm', 'http', 'fetch', 'get', 'post', 'warn', 'info', 'error', 'the', 'and', 'for', 'with', 'from', 'added', 'done', 'using']);
  function nameOf(line) {
    const text = String(line).replace(/\x1b\[[0-9;?]*[A-Za-z]/g, '');
    let m = /registry\.[\w.-]+\/((?:@|%40)[\w.-]+(?:\/|%2[fF])[\w.-]+|[\w.-]+)/.exec(text);
    if (m) return m[1][0] === '-' ? null : { name: decodeURIComponent(m[1]).slice(0, 24), pkg: true };
    m = /^\s*(?:Collecting|Downloading|Installing|Compiling|Fetching|Unpacking|Building|Resolving)\s+([^\s(]+)/.exec(text);
    if (m) return { name: m[1].replace(/[=<>~!].*$/, '').slice(0, 24), pkg: true };
    for (const w of text.split(/\s+/)) { const c = w.replace(/^[^A-Za-z@]+|[^A-Za-z0-9]+$/g, ''); if (c.length >= 2 && !STOP.has(c.toLowerCase())) return { name: c.slice(0, 24), pkg: false }; }
    return null;
  }

  const took = s => (s < 60 ? Math.round(s) + 's' : Math.floor(s / 60) + 'm ' + Math.round(s % 60) + 's');
  const summary = (name, seconds, code, r, color) => { const t = (s, c) => (color ? `\x1b[${c}m${s}\x1b[0m` : s);
    return code ? t('✖ ', 31) + name + t(`  failed after ${took(seconds)}, exit ${code}`, 2) : t('✔ ', 32) + name + t(`  done in ${took(seconds)}` + (r && r.seen ? `  ·  ate ${r.eaten} of ${r.seen} ${r.pkg ? (r.seen === 1 ? 'package' : 'packages') : (r.seen === 1 ? 'line' : 'lines')}` : ''), 2); };

  // the game on the screen: feed(line) hands it what the command printed, end() gives a moment for the last bite and clears the board
  const KEYS = { '\x1b[C': 0, '\x1bOC': 0, d: 0, l: 0, '\x1b[B': 1, '\x1bOB': 1, s: 1, j: 1, '\x1b[D': 2, '\x1bOD': 2, a: 2, h: 2, '\x1b[A': 3, '\x1bOA': 3, w: 3, k: 3 };
  function game({ out, input, label, color, auto, onQuit }) {
    const s = snakeStart(Math.min(20, Math.floor(((out.columns || 80) - 3) / 2)), 10), names = [], had = new Set(), turns = [];
    const keys = !auto && !!(input && input.isTTY && input.setRawMode);
    let given = 0, pkg = false, up = 0, id = null, live = true;
    const draw = () => { const lines = snake(s, { label: s.food ? label : 'waiting', right: s.eaten + ' eaten', hint: keys ? 'arrow keys steer' : '', color }); out.write((up ? `\x1b[${up}A\r` : '') + lines.map(l => l + '\x1b[K\n').join('')); up = lines.length; };
    const tick = () => { const next = !s.food && given < names.length ? names[given] : ''; if (next) given++; if (keys) { if (turns.length) snakeStep(s, next, turns.shift()); else snakeStep(s, next, s.dir); } else snakeStep(s, next); draw(); };
    // a key is a turn; two quick ones are both kept, so a fast corner works
    const onKey = d => { const t = String(d); if (t === '\x03') { if (onQuit) onQuit(); return; } for (const k of t.match(/\x1b[\[O][A-D]|[a-zA-Z]/g) || []) { const dir = KEYS[k.length === 1 ? k.toLowerCase() : k], last = turns.length ? turns[turns.length - 1] : s.dir; if (dir !== undefined && dir !== last && (dir + 2) % 4 !== last && turns.length < 2) turns.push(dir); } };
    const stop = () => { if (!live) return; live = false; clearInterval(id); if (keys) { input.off('data', onKey); input.setRawMode(false); input.pause(); } };
    const erase = () => { if (up) out.write(`\x1b[${up}A\r\x1b[J`); up = 0; out.write('\x1b[?25h'); };
    if (keys) { input.setRawMode(true); input.resume(); input.on('data', onKey); }
    out.write('\x1b[?25l'); draw(); id = setInterval(tick, 1000 / (keys ? 8 : 12));
    return {
      feed(line) { const n = nameOf(line); if (!n || (pkg && !n.pkg) || (n.pkg && had.has(n.name))) return; had.add(n.name); names.push(n.name); pkg = pkg || n.pkg; }, // a package counts once
      stop, erase,
      end() { return new Promise(done => { const t0 = Date.now(), wait = setInterval(() => { if (s.food && Date.now() - t0 < 2500) return; clearInterval(wait); stop(); erase(); done({ eaten: s.eaten, seen: names.length, pkg, crashes: s.crashes }); }, 40); }); },
    };
  }

  // runs the command with the snake on the screen until it ends: gives back { code, seconds, output, eaten, seen }
  function snakeRun(cmd, { out = process.stderr, show = process.stdout, input = process.stdin, auto = false } = {}) {
    const argv = Array.isArray(cmd) ? cmd : [cmd], name = argv.join(' '), tty = !!out.isTTY, color = tty && !process.env.NO_COLOR, t0 = Date.now();
    // npm says which packages it fetches only when asked
    const asked = tty && /(^|[\/\s])npm(\s|$)/.test(argv[0]) && !process.env.npm_config_loglevel, env = asked ? { ...process.env, npm_config_loglevel: 'http' } : process.env;
    const clean = text => (asked ? text.split('\n').filter(l => !/^npm (http|sill|verb|info) /.test(l)).join('\n').replace(/^\n+/, '') : text);
    return new Promise(done => {
      const child = require('child_process').spawn(argv[0], argv.slice(1), { stdio: ['ignore', 'pipe', 'pipe'], shell: argv.length === 1, env });
      let output = '', rest = '', over = false;
      const close = (code, r) => { const seconds = (Date.now() - t0) / 1000, text = clean(output); out.write(summary(name, seconds, code, r, color) + '\n'); if (text.trim()) show.write(text.endsWith('\n') ? text : text + '\n'); done({ code, seconds, output: text, eaten: r ? r.eaten : 0, seen: r ? r.seen : 0 }); };
      // Control-C stops the command and puts the window back
      const quit = () => { if (over) return; over = true; child.kill('SIGINT'); g.stop(); g.erase(); close(130, null); };
      const g = tty ? game({ out, input, label: 'installing', color, auto, onQuit: quit }) : null;
      const take = d => { output += d; if (!g) return; const lines = (rest + d).split(/\r?\n|\r/); rest = lines.pop(); lines.forEach(g.feed); };
      const finish = async code => { if (over) return; over = true; close(code, g ? await g.end() : null); };
      child.stdout.on('data', take); child.stderr.on('data', take);
      child.on('error', e => { output += `cli-kit snake: could not run ${argv[0]}: ${e.message}\n`; finish(127); });
      child.on('close', code => finish(code == null ? 1 : code));
    });
  }

  const SAMPLE = ['react', 'next', 'typescript', 'tailwindcss', 'zod', 'eslint', 'lodash', 'date-fns', 'sharp', 'swc'];
  async function main(args = process.argv.slice(2)) {
    const auto = args[0] === '--auto'; if (auto) args = args.slice(1);
    if (args[0] === '--') args = args.slice(1);
    if (args.length) return (await snakeRun(args, { auto })).code;
    const out = process.stdout;
    if (!out.isTTY) { const s = snakeStart(); snakeStep(s, 'react'); for (let i = 0; i < 6; i++) snakeStep(s, ''); console.log(snake(s, { label: 'installing', right: '0 eaten', color: false }).join('\n')); return 0; }
    const color = !process.env.NO_COLOR, t0 = Date.now();
    return new Promise(done => {
      let stopped = false;
      const quit = () => { if (stopped) return; stopped = true; timers.forEach(clearTimeout); g.stop(); g.erase(); process.removeListener('SIGINT', quit); done(130); };
      const g = game({ out, input: process.stdin, label: 'installing', color, auto, onQuit: quit });
      const timers = SAMPLE.map((p, i) => setTimeout(async () => { g.feed('npm http fetch GET 200 https://registry.npmjs.org/' + p); if (i === SAMPLE.length - 1) { const r = await g.end(); if (stopped) return; process.removeListener('SIGINT', quit); out.write(summary('npm install', (Date.now() - t0) / 1000, 0, r, color) + '\n'); done(0); } }, 300 + i * 850));
      process.on('SIGINT', quit);
    });
  }

  module.exports = { snake, snakeStart, snakeStep, snakeRun, nameOf, main };
  if (require.main === module) main().then(code => process.exit(code || 0));
})();
