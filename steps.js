#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Steps: runs your commands in order as a checklist. Each gets a tick and its time, and you only see the output of the one that failed.
// Use it:    cli-kit steps "npm install" "npm test" "npm run build"
// In code:   const { stepsRun } = require('./steps.js'); await stepsRun(['npm install', ['Check types', async () => { ... }]])
// Only text: const { steps } = require('./steps.js'); const lines = steps({ items: [{ name: 'npm install', state: 'done', seconds: 2.1 }, ...] })
//
// A step is a command to run in the shell, or [name, function]. It stops at the first one that fails and passes on its exit code.
(function () {
  const SPIN = '⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏';
  const cut = (s, n) => { const a = [...String(s)]; return a.length > n ? a.slice(0, Math.max(0, n - 1)).join('') + '…' : a.join(''); };
  const took = s => (Math.floor(Math.max(0, s) * 10 + 1e-6) / 10).toFixed(1) + 's';

  // the picture as rows of [text, tone]: 0 is plain, 1 is dim, 'green' and 'red' are colors
  // items is a list of { name, state, seconds }, and state is 'todo', 'run', 'done', or 'fail'
  function pieces({ items = [], tick = 0, width = 43 } = {}) {
    const W = Math.max(24, Math.floor(width)), room = W - 9, wide = Math.min(room, Math.max(0, ...items.map(s => [...String(s.name)].length))), rows = [];
    let total = 0, done = 0, failed = false;
    for (const s of items) {
      const name = cut(s.name, room), pad = ' '.repeat(wide - [...name].length), time = s.state === 'todo' ? '' : took(s.seconds || 0);
      if (s.state === 'done') { done++; total += s.seconds || 0; rows.push([['✔ ', 'green'], [name + pad, 0], [' '.repeat(7 - time.length) + time, 1]]); }
      else if (s.state === 'fail') { failed = true; total += s.seconds || 0; rows.push([['✖ ', 'red'], [name + pad, 0], [' '.repeat(7 - time.length) + time, 1]]); }
      else if (s.state === 'run') rows.push([[SPIN[tick % 10] + ' ', 0], [name + pad, 0], [' '.repeat(7 - time.length) + time, 1]]);
      else rows.push([['· ' + name, 1]]);
    }
    const n = items.length, word = n === 1 ? ' step' : ' steps';
    rows.push(failed ? [['Stopped at step ' + (done + 1) + ' of ' + n, 'red']] : done === n && n ? [[n + word + ' in ' + took(total), 1]] : [[done + ' of ' + n + word, 1]]);
    return rows;
  }

  const CODE = { 1: ['\x1b[2m', '\x1b[22m'], green: ['\x1b[32m', '\x1b[39m'], red: ['\x1b[31m', '\x1b[39m'] };
  const paint = (rows, color) => rows.map(row => row.map(([s, tone]) => (!color || !tone ? s : CODE[tone][0] + s + CODE[tone][1])).join(''));
  // the picture as lines of text, ready to print
  function steps(state = {}) { return paint(pieces(state), state.color !== false); }

  // runs one command in the shell and keeps what it printed
  const shell = cmd => new Promise(done => { let said = ''; const p = require('child_process').spawn(cmd, { shell: true, stdio: ['ignore', 'pipe', 'pipe'] }); p.stdout.on('data', d => { said += d; }); p.stderr.on('data', d => { said += d; }); p.on('error', e => done({ code: 127, said: said + e.message + '\n' })); p.on('close', code => done({ code: code === null ? 1 : code, said })); });

  // runs the steps in order: gives back { ok, code, failed, seconds }
  async function stepsRun(list, { out = process.stderr } = {}) {
    const items = [...list].map(s => (typeof s === 'string' ? { name: s, run: s, state: 'todo', seconds: 0 } : { name: String(s[0]), run: s[1], state: 'todo', seconds: 0 }));
    const live = !!out.isTTY, color = !process.env.NO_COLOR, began = Date.now();
    let drawn = 0, tick = 0, now = null, at = 0;
    const draw = () => { if (now) now.seconds = (Date.now() - at) / 1000; const lines = steps({ items, tick: tick++, width: Math.max(24, Math.min(72, (out.columns || 80) - 1)), color }); out.write((drawn ? `\x1b[${drawn}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n'); drawn = lines.length; };
    const timer = live ? setInterval(draw, 80) : null;
    if (live) { out.write('\x1b[?25l'); draw(); }
    let result = { ok: true, code: 0, failed: null, said: '' };
    for (const s of items) {
      s.state = 'run'; now = s; at = Date.now();
      let got;
      if (typeof s.run === 'string') got = await shell(s.run);
      else { try { await s.run(); got = { code: 0, said: '' }; } catch (e) { got = { code: 1, said: String((e && e.stack) || e) + '\n' }; } }
      s.seconds = (Date.now() - at) / 1000; now = null; s.state = got.code ? 'fail' : 'done';
      if (!live) out.write((got.code ? 'failed ' : 'ok ') + s.name + ' ' + took(s.seconds) + '\n');
      if (got.code) { result = { ok: false, code: got.code, failed: s.name, said: got.said }; break; }
    }
    if (live) { clearInterval(timer); draw(); out.write('\x1b[?25h'); }
    if (!result.ok && result.said) out.write('\n' + result.said + (result.said.endsWith('\n') ? '' : '\n'));
    return { ok: result.ok, code: result.code, failed: result.failed, seconds: (Date.now() - began) / 1000 };
  }

  async function main(args = process.argv.slice(2)) {
    if (!args.length) { console.error('Give it the commands to run:  cli-kit steps "npm install" "npm test" "npm run build"'); return 1; }
    return (await stepsRun(args)).code;
  }

  const api = { steps, stepsPieces: pieces, stepsRun, main };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; if (require.main === module) main().then(code => process.exit(code || 0)); }
  if (typeof window !== 'undefined') window.stepsPieces = pieces;
})();
