#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Make your own spinner: draw it frame by frame in the terminal, watch it move while you do, and get the code back.
// Use it:    cli-kit make                     draw one; Enter prints it as { interval, frames }
//            cli-kit make "Brewing" 6         your own word beside it, and six characters wide
//            cli-kit make > mine.json         the card stays on the screen, the spinner goes to the file
// In code:   const { makeRun } = require('./make.js'); const mine = await makeRun({ verb: 'Brewing' })
// Only text: const { make } = require('./make.js'); const lines = make({ frames: ['●  ', ' ● ', '  ●'], at: 1, cell: 1 })
//
// Left and right move, a typed character lands in the cell, and up and down browse a set of them.
// Tab is the next frame, Ctrl-N adds one, Ctrl-X removes it, Ctrl-F is faster, Ctrl-S is slower. Enter is done, Esc leaves.
// What you get works with spin() here, and with ora and cli-spinners, which use the same shape.
(function () {
  const SET = [...' ·•●○◉◌◐◓◑◒■□▪▫◆◇▲△▶▷▼▽◀◁★☆←↑→↓█▌▐▀▄▁▃▅▇░▒▓─│╱╲+×✔✖'], START = ['●   ', ' ●  ', '  ● ', '   ●'], SHOWN = 6, SPEEDS = [50, 80, 100, 125, 200, 250, 400, 500, 1000];
  const fit = (s, w) => [...String(s)].slice(0, w).join('').padEnd(w);
  // the frame a spinner shows after ms milliseconds
  const frameAt = (frames, interval, ms) => frames[Math.floor(ms / interval) % frames.length];

  // the picture as rows of [text, tone]: 0 is plain, 1 is dim, 'green' is green, 'cursor' is the cell you are on
  function pieces({ frames = START, at = 0, cell = 0, interval = 100, verb = 'Loading', ms = 0, width = 41 } = {}) {
    const W = Math.max(41, Math.floor(width)), inner = W - 2, n = frames.length, w = [...frames[0]].length, rows = [];
    const line = parts => { const used = parts.reduce((a, p) => a + [...p[0]].length, 0); return [['│ ', 1], ...parts, [' '.repeat(Math.max(0, inner - 1 - used)) + '│', 1]]; };
    rows.push([['╭─ ', 1], ['Make a spinner', 0], [' ' + '─'.repeat(inner - 17) + '╮', 1]]);
    rows.push(line([]));
    const speed = interval + ' ms', word = fit(verb, Math.min([...verb].length, inner - w - speed.length - 6));
    rows.push(line([[frameAt(frames, interval, ms), 0], ['  ' + word, 0], [' '.repeat(inner - 1 - w - 2 - [...word].length - speed.length - 1) + speed, 1]]));
    rows.push(line([]));
    const first = Math.max(0, Math.min(n - SHOWN, at - SHOWN + 2));
    for (let i = first; i < first + SHOWN; i++) {
      if (i >= n) { rows.push(line([])); continue; }
      const cs = [...frames[i]], num = String(i + 1).padStart(2);
      rows.push(line(i === at ? [['❯ ', 'green'], [num + ' ', 0], ['[', 1], [cs.slice(0, cell).join(''), 0], [cs[cell], 'cursor'], [cs.slice(cell + 1).join(''), 0], [']', 1]] : [['  ' + num + ' [', 1], [cs.join(''), 1], [']', 1]]));
    }
    rows.push(line([]));
    for (const help of ['← → move · ↑ ↓ browse · or type', 'tab next frame · ^N add · ^X remove', '^F faster · ^S slower · enter done']) rows.push(line([[help, 1]]));
    rows.push([['╰' + '─'.repeat(inner) + '╯', 1]]);
    return rows.map(row => row.filter(p => p[0] !== ''));
  }

  const CODE = { 1: ['\x1b[2m', '\x1b[22m'], green: ['\x1b[32m', '\x1b[39m'], cursor: ['\x1b[7m', '\x1b[27m'] };
  const paint = (rows, color) => rows.map(row => row.map(([s, tone]) => (!color || !tone ? s : CODE[tone][0] + s + CODE[tone][1])).join(''));
  // the picture as lines of text, ready to print
  function make(state = {}) { return paint(pieces(state), state.color !== false); }

  // one key press changes the drawing: gives back the new { frames, at, cell, interval }
  function press(state, key) {
    let { frames, at, cell, interval } = state; frames = [...frames];
    const w = [...frames[0]].length, set = ch => { const cs = [...frames[at]]; cs[cell] = ch; frames[at] = cs.join(''); };
    if (key === '\x1b[D' || key === '\x1bOD') cell = Math.max(0, cell - 1);
    else if (key === '\x1b[C' || key === '\x1bOC') cell = Math.min(w - 1, cell + 1);
    else if (key === '\x1b[A' || key === '\x1bOA' || key === '\x1b[B' || key === '\x1bOB') { const i = SET.indexOf([...frames[at]][cell]), step = key.endsWith('A') ? 1 : -1; set(SET[(Math.max(0, i) + step + SET.length) % SET.length]); }
    else if (key === '\t') at = (at + 1) % frames.length;
    else if (key === '\x1b[Z') at = (at - 1 + frames.length) % frames.length;
    else if (key === '\x0e') { frames.splice(at + 1, 0, frames[at]); at++; }
    else if (key === '\x18') { if (frames.length > 1) { frames.splice(at, 1); at = Math.min(at, frames.length - 1); } }
    else if (key === '\x06' || key === '\x13') { const i = SPEEDS.indexOf(interval), j = Math.max(0, Math.min(SPEEDS.length - 1, (i < 0 ? 2 : i) + (key === '\x06' ? -1 : 1))); interval = SPEEDS[j]; }
    else if (key === '\x7f' || key === '\b') { cell = Math.max(0, cell - 1); set(' '); }
    else if (key && key[0] !== '\x1b' && key >= ' ' && [...key].length === 1) { set(key); cell = Math.min(w - 1, cell + 1); }
    return { ...state, frames, at, cell, interval };
  }

  // the keyboard and the screen of the terminal itself, even when stdin and stdout are pipes
  function terminal() {
    const fs = require('fs'), tty = require('tty');
    try { const fd = fs.openSync('/dev/tty', 'r+'); return { input: new tty.ReadStream(fd), out: new tty.WriteStream(fd) }; }
    catch (e) { return process.stdin.isTTY && process.stderr.isTTY ? { input: process.stdin, out: process.stderr } : null; }
  }

  // shows the card and waits: gives back { verb, interval, frames }, or null if you left or there is nobody to ask
  function makeRun({ verb = 'Loading', width = 4, frames } = {}) {
    const w = Math.max(1, Math.min(12, Math.floor(width) || 4)), t = terminal();
    if (!t) return Promise.resolve(null);
    const { input, out } = t, color = !process.env.NO_COLOR, t0 = Date.now();
    let state = { frames: (frames && frames.length ? [...frames] : w === 4 ? START : ['●' + ' '.repeat(w - 1)]).map(f => fit(f, w)), at: 0, cell: 0, interval: 100, verb }, drawn = 0;
    const draw = () => { const lines = make({ ...state, ms: Date.now() - t0, color }); out.write((drawn ? `\x1b[${drawn}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n'); drawn = lines.length; };
    return new Promise(done => {
      const timer = setInterval(draw, 50);
      const end = value => { clearInterval(timer); input.removeListener('data', on); input.setRawMode(false); input.pause(); out.write(`\x1b[${drawn}A\x1b[J\x1b[?25h`); if (input !== process.stdin) input.destroy(); done(value); };
      // keys typed fast, or pasted, can arrive together: take them one at a time
      const on = data => { for (const key of String(data).match(/\x1b\[[0-9;]*[A-Za-z]|\x1bO[A-Z]|[\s\S]/gu) || []) { if (key === '\r' || key === '\n') return end({ verb, interval: state.interval, frames: state.frames }); if (key === '\x1b' || key === '\x03') return end(null); state = press(state, key); } draw(); };
      input.setRawMode(true); input.resume(); input.on('data', on); out.write('\x1b[?25l'); draw();
    });
  }

  // the spinner as JSON, short enough to read: one line for the speed and one for the frames
  const code = made => `{\n  "interval": ${made.interval},\n  "frames": ${JSON.stringify(made.frames)}\n}`;

  async function main(args = process.argv.slice(2)) {
    const made = await makeRun({ verb: args[0] && !/^\d+$/.test(args[0]) ? args[0] : 'Loading', width: parseInt(args.find(a => /^\d+$/.test(a)), 10) || 4 });
    if (!made) return 130;
    console.log(code(made));
    return 0;
  }

  const root = typeof window !== 'undefined' ? window : {};
  root.makePieces = pieces; root.makePress = press; root.makeCode = code;
  if (typeof module !== 'undefined') {
    module.exports = { make, makePieces: pieces, makePress: press, makeCode: code, makeRun, main };
    if (require.main === module) main().then(code => process.exit(code || 0));
  }
})();
