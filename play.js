#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// A small game to play while a slow command runs. A runner crosses the window, and every warning the command
// prints comes at it as a word to jump over. Errors come in red. When the command ends, the runner reaches the flag.
// Use it:    cli-kit play npm run build     space (or the up arrow) jumps; the command's own output is printed after
//            cli-kit play --auto make       the runner jumps by itself
//            cli-kit play                   a sample build of twelve seconds, nothing is run
// In code:   const { playRun } = require('./play.js'); const { code, jumped, warnings } = await playRun(['npm', 'run', 'build'])
// Only text: const { play } = require('./play.js'); const lines = play({ t: 3.2, obstacles: [{ x: 90, word: 'warn' }] })
//
// The command's exit code is passed on. Its output is held until the game ends, so use it for commands that don't ask you questions.
(function () {
  const SPEED = 24, AT = 6, JUMP = .62, HIGH = 3.4, ROWS = 10, GROUND = 8, GAP = 18;
  const hash = (a, b = 0) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
  const took = s => { s = Math.max(0, Math.floor(s)); return s < 60 ? s + 's' : Math.floor(s / 60) + 'm ' + String(s % 60).padStart(2, '0') + 's'; };
  // how high the runner is, in rows, t seconds after the jumps in `jumps` (a list of times)
  const height = (t, jumps) => { for (let i = jumps.length - 1; i >= 0; i--) { const u = (t - jumps[i]) / JUMP; if (u >= 0 && u < 1) return 4 * HIGH * u * (1 - u); } return 0; };
  // the word a line of output turns into, or nothing if the line is not a warning or an error
  const WORDS = ['eslint', 'TODO', 'unused', 'any', 'null', 'peer'];
  function wordOf(line) {
    const bad = /\b(error|err!|failed|exception)\b/i.test(line), warn = /\bwarn(ing|ings)?\b/i.test(line);
    if (!bad && !warn) return null;
    const found = WORDS.find(w => new RegExp('\\b' + w + '\\b', 'i').test(line));
    return { word: bad ? 'error' : found || 'warn', tone: bad ? 'red' : 'yellow' };
  }

  // the picture as rows of [text, tone]. tone: 0 plain, 1 dim, 'yellow', 'red', 'green'.
  // t = seconds, obstacles = [{ x, word, tone }] with x in track columns, jumps = times the runner jumped,
  // flag = track column of the flag once the command has ended, hit = seconds since the runner last tripped.
  function pieces({ t = 0, obstacles = [], jumps = [], flag = null, width = 42, step = '', name = '', jumped = 0, warnings = 0, hit = 9, ended = false } = {}) {
    const W = Math.max(24, Math.floor(width)), s = t * SPEED, grid = Array.from({ length: ROWS }, () => Array.from({ length: W }, () => [' ', 0]));
    const set = (r, c, text, tone = 0) => [...text].forEach((ch, i) => { if (r >= 0 && r < ROWS && c + i >= 0 && c + i < W && ch !== ' ') grid[r][c + i] = [ch, tone]; });
    set(0, 0, step.replace(/\s+/g, ' ').trim().slice(0, W), 1);
    const right = took(t), left = `jumped ${jumped} of ${warnings}`;
    set(1, 0, name.slice(0, W - right.length - left.length - 4)); set(1, W - right.length, right, 1); set(1, W - right.length - left.length - 2, left, 1);
    [[4, 3, '.--.'], [26, 2, '.-~-.'], [47, 4, '.--.']].forEach(([x, row, cloud]) => set(row, Math.floor((((x - s * .18) % 56) + 56) % 56) - 6, cloud, 1));
    for (let x = 0; x < W; x++) { const g = Math.floor(x + s); set(GROUND, x, '─', 1); if (hash(g, 1) > .78) set(GROUND + 1, x, hash(g, 2) > .5 ? '.' : ',', 1); }
    for (const o of obstacles) set(GROUND - 1, Math.round(o.x - s), o.word, o.tone || 'yellow');
    if (flag != null) { const a = Math.round(flag - s); set(GROUND - 3, a, '│▀▀▀', 'green'); set(GROUND - 2, a, '│', 'green'); set(GROUND - 1, a, '│', 'green'); }
    const y = Math.round(height(t, jumps)), leg = Math.floor(t * 10) % 4, r = GROUND - 1 - y, tone = hit < .5 ? 'red' : 0;
    set(r - 2, AT, hit < .5 ? ' x ' : ' o ', tone);
    set(r - 1, AT, ended ? '\\|/' : y ? '/|/' : ['/|\\', '-|\\', '/|\\', '/|-'][leg], tone);
    set(r, AT, ended ? '/ \\' : y ? '/ >' : ['/ \\', ' |\\', ' | ', '/| '][leg], tone);
    return grid.map(row => { let end = row.length; while (end && row[end - 1][0] === ' ') end--; const out = []; for (const [ch, tone] of row.slice(0, end)) { const last = out[out.length - 1]; if (last && (last[1] === tone || ch === ' ')) last[0] += ch; else out.push([ch, ch === ' ' ? 0 : tone]); } return out; });
  }
  const CODE = { 1: ['\x1b[2m', '\x1b[22m'], yellow: ['\x1b[33m', '\x1b[39m'], red: ['\x1b[31m', '\x1b[39m'], green: ['\x1b[32m', '\x1b[39m'] };
  const paint = (rows, color) => rows.map(row => row.map(([s, tone]) => (!color || !tone ? s : CODE[tone][0] + s + CODE[tone][1])).join(''));
  function play(state = {}) { return paint(pieces(state), state.color !== false); }

  // the game itself. feed(line) hands it a line of output, end() tells it the command is over. Gives back a promise of { jumped, warnings }.
  function game({ out, input, name, auto, width, color }) {
    const t0 = Date.now(), now = () => (Date.now() - t0) / 1000, obstacles = [], jumps = [];
    let drawn = 0, step = '', flag = null, hitAt = -9, jumped = 0, lastX = 0, endT = null, finish;
    const jump = () => { const t = now(); if (endT == null && height(t, jumps) === 0) jumps.push(t); };
    const feed = line => { if (!line.trim()) return; step = line; const w = wordOf(line); if (!w || flag != null) return; const x = Math.max(now() * SPEED + width + 2, lastX + GAP); lastX = x + w.word.length; obstacles.push({ x, ...w, seen: false }); };
    const draw = () => {
      const t = now(), s = t * SPEED, y = height(t, jumps);
      for (const o of obstacles) {
        const a = o.x - s;
        if (auto && !o.seen && a + o.word.length / 2 - (AT + 1.5) <= SPEED * JUMP / 2) jump();
        if (!o.seen && a < AT + 2 && a + o.word.length > AT + 1 && y < .9) { o.seen = true; o.hit = true; hitAt = t; }
        if (!o.seen && a + o.word.length <= AT) { o.seen = true; jumped++; }
      }
      const done = flag != null && flag - s <= AT + 4;
      if (done && endT == null) endT = t;
      const lines = play({ t: endT == null ? t : endT, obstacles, jumps, flag, width, step, name, jumped, warnings: obstacles.length, hit: t - hitAt, ended: endT != null, color });
      out.write((drawn ? `\x1b[${drawn}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n'); drawn = lines.length;
      if (endT != null && t - endT > .7) { clearInterval(timer); out.write(`\x1b[${drawn}A\r\x1b[J\x1b[?25h`); finish({ jumped, warnings: obstacles.length }); }
    };
    out.write('\x1b[?25l');
    const timer = setInterval(draw, 33);
    const key = d => { const k = String(d); if (k === ' ' || k === '\x1b[A' || k === 'w' || k === 'k') jump(); };
    if (input && input.isTTY) { input.setRawMode(true); input.resume(); input.on('data', key); }
    const stop = () => { clearInterval(timer); if (input && input.isTTY) { input.setRawMode(false); input.pause(); input.off('data', key); } };
    return { feed, input, stop, erase: () => out.write((drawn ? `\x1b[${drawn}A` : '') + '\r\x1b[J\x1b[?25h'),
      end: () => { flag = Math.max(now() * SPEED + width - 6, lastX + 10); return new Promise(done => { finish = r => { stop(); done(r); }; }); } };
  }
  const summary = (name, seconds, code, r, color) => paint([code
    ? [['✖ ', 'red'], [name, 0], [`  failed after ${took(seconds)}, exit ${code}`, 1]]
    : [['✔ ', 'green'], [name, 0], [`  done in ${took(seconds)}`, 1], ...(r && r.warnings ? [[`  ·  jumped ${r.jumped} of ${r.warnings} warnings`, 1]] : [])]], color)[0];

  // runs the command with the game on the screen until it ends: gives back { code, seconds, output, jumped, warnings }
  function playRun(cmd, { out = process.stderr, show = process.stdout, input = process.stdin, auto = false } = {}) {
    const argv = Array.isArray(cmd) ? cmd : [cmd], name = argv.join(' '), tty = !!out.isTTY, color = tty && !process.env.NO_COLOR, t0 = Date.now();
    return new Promise(done => {
      const child = require('child_process').spawn(argv[0], argv.slice(1), { stdio: ['ignore', 'pipe', 'pipe'], shell: argv.length === 1 });
      const g = tty ? game({ out, input, name, auto: auto || !(input && input.isTTY), width: Math.min(42, (out.columns || 80) - 1), color }) : null;
      let output = '', rest = '', over = false;
      const take = d => { output += d; if (!g) return; const lines = (rest + d).split(/\r?\n|\r/); rest = lines.pop(); lines.forEach(g.feed); };
      const finish = async code => {
        if (over) return; over = true;
        const seconds = (Date.now() - t0) / 1000, r = g ? await g.end() : null;
        out.write(summary(name, seconds, code, r, color) + '\n'); if (output) show.write(output.endsWith('\n') ? output : output + '\n');
        done({ code, seconds, output, jumped: r ? r.jumped : 0, warnings: r ? r.warnings : 0 });
      };
      // Control-C stops the command and puts the window back
      const quit = d => { if (String(d) !== '\x03' || over) return; over = true; child.kill('SIGINT'); g.stop(); g.erase(); out.write(summary(name, (Date.now() - t0) / 1000, 130, null, color) + '\n'); if (output) show.write(output.endsWith('\n') ? output : output + '\n'); done({ code: 130, seconds: (Date.now() - t0) / 1000, output, jumped: 0, warnings: 0 }); };
      if (g && input && input.isTTY) input.on('data', quit);
      child.stdout.on('data', take); child.stderr.on('data', take);
      child.on('error', e => { output += `cli-kit play: could not run ${argv[0]}: ${e.message}\n`; finish(127); });
      child.on('close', code => { if (g && input && input.isTTY) input.off('data', quit); finish(code == null ? 1 : code); });
    });
  }

  // a sample build: the same twelve seconds as the video, and nothing is run
  const SAMPLE = [[0, 'compiling'], [.7, 'warn  Button.tsx: unexpected any'], [1.9, 'warn  api.ts: TODO remove this'], [3, 'checking types'], [3.3, 'warn  user.ts: possibly null'], [4.4, 'warn  page.tsx: eslint react-hooks/exhaustive-deps'], [5.6, 'linting'], [6, 'warn  left-pad is deprecated'], [7.4, 'collecting pages'], [7.9, 'warn  unused variable: tmp'], [9.2, 'warn  peer dependency missing'], [9.8, 'optimizing'], [12, 'built in 12s']];
  function sample({ out = process.stdout, input = process.stdin, auto = false } = {}) {
    const color = !process.env.NO_COLOR, name = 'npm run build', g = game({ out, input, name, auto: auto || !input.isTTY, width: Math.min(42, (out.columns || 80) - 1), color });
    return new Promise(done => {
      const timers = SAMPLE.map(([at, line], i) => setTimeout(async () => { g.feed(line); if (i === SAMPLE.length - 1) { const r = await g.end(); if (input.isTTY) input.off('data', quit); out.write(summary(name, 12, 0, r, color) + '\n'); done(0); } }, at * 1000));
      const quit = d => { if (String(d) !== '\x03') return; timers.forEach(clearTimeout); g.stop(); g.erase(); done(130); };
      if (input.isTTY) input.on('data', quit);
    });
  }

  async function main(args = process.argv.slice(2)) {
    const auto = args[0] === '--auto'; if (auto) args = args.slice(1);
    if (args[0] === '--') args = args.slice(1);
    if (args.length) return (await playRun(args, { auto })).code;
    if (!process.stdout.isTTY) { console.log(play({ t: 2, obstacles: [{ x: 70, word: 'warn' }], name: 'npm run build', step: 'compiling', color: false }).join('\n')); return 0; }
    return sample({ auto });
  }

  const api = { play, playRun, wordOf, main };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; if (require.main === module) main().then(code => process.exit(code || 0)); }
  if (typeof window !== 'undefined') window.play = play;
})();
