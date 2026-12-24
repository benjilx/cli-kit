#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Compacting, quite literally: the lines of a session are pressed into one, and the context bar drops with the press.
// Watch it:  node compact.js
// Use it:    your-log | cli-kit compact "Login fixed, 12 tests pass"      presses what you piped into that one line
// In code:   const { compactRun } = require('./compact.js'); await compactRun({ lines, summary, from: 0.92, to: 0.08 })
// Only text: const { compact } = require('./compact.js'); const picture = compact({ lines, summary, progress: 0.5 })
//
// compact({ lines, summary, progress, from, to, width, color }) gives lines.length + 3 lines back.
// progress goes from 0 (nothing pressed yet) to 1 (only the summary is left). from and to are how full the context is, 0 to 1.
// The summary is yours to write: this only draws the press.
(function () {
  const rnd = x => Math.floor(x + .5), clamp = x => Math.max(0, Math.min(1, x)), LEFT = '▏▎▍▌▋▊▉', BAR = 22;
  const cut = (s, n) => { const a = [...String(s).replace(/\x1b\[[0-9;]*m/g, '').replace(/\t/g, '  ')]; return a.length > n ? a.slice(0, Math.max(0, n - 1)).join('') + '…' : a.join(''); };
  // one line of the session: a green dot in front of "● ...", plain for "> ...", dim for the rest
  const row = (s, dim) => (s[0] === '●' ? [['●', dim ? 1 : 'green'], [s.slice(1), dim ? 1 : 0]] : [[s, dim || s[0] !== '>' ? 1 : 0]]);

  // the picture as rows of [text, tone]: 0 is plain, 1 is dim, 'green', 'yellow' and 'red' are colors
  function pieces({ lines = [], summary = '', progress = 0, from = .92, to = .08, width = 43 } = {}) {
    const W = Math.max(40, Math.floor(width)), all = lines.map(l => cut(l, W)), N = all.length, q = clamp(progress), ease = q * q * (3 - 2 * q);
    const full = clamp(from + (to - from) * ease), e = rnd(full * BAR * 8), bar = '█'.repeat(e >> 3) + (e & 7 ? LEFT[(e & 7) - 1] : ''), pct = Math.floor(full * 100 + 1e-9) + '%';
    const label = q <= 0 ? 'Context' : q < 1 ? 'Compacting' : 'Compacted', rows = [];
    rows.push([[label + ' '.repeat(12 - label.length), 1], [bar, full > .8 ? 'red' : full > .5 ? 'yellow' : 'green'], ['░'.repeat(BAR - [...bar].length), 1], [' '.repeat(6 - pct.length) + pct, 0]]);
    if (q >= 1 || N === 0) { rows.push([]); rows.push(row(cut(summary[0] === '●' ? summary : '● ' + summary, W), false)); }
    else {
      const k = Math.max(1, rnd(N + (1 - N) * ease)), press = q > 0;
      rows.push(press ? [['▁'.repeat(W), 1]] : []);
      for (let j = 0; j < k; j++) rows.push(row(all[Math.min(N - 1, Math.floor((j + .5) * N / k))], ease > .55));
      rows.push(press ? [['▔'.repeat(W), 1]] : []);
    }
    while (rows.length < N + 3) rows.push([]);
    return rows;
  }

  const CODE = { 1: ['\x1b[2m', '\x1b[22m'], green: ['\x1b[32m', '\x1b[39m'], yellow: ['\x1b[33m', '\x1b[39m'], red: ['\x1b[31m', '\x1b[39m'] };
  const paint = (rows, color) => rows.map(r => r.map(([s, tone]) => (!color || !tone ? s : CODE[tone][0] + s + CODE[tone][1])).join(''));
  // the picture as lines of text, ready to print
  function compact(state = {}) { return paint(pieces(state), state.color !== false); }

  // plays the press in place, then leaves the bar and the summary on the screen
  const HOLD = .5, PRESS = 2.2, MOST = 16;
  async function compactRun({ lines = [], summary = '', from = .92, to = .08, out = process.stdout } = {}) {
    const said = summary[0] === '●' ? summary : '● ' + summary;
    if (!out.isTTY) { out.write(said + '\n'); return; }
    const all = lines.slice(-MOST), width = Math.max(40, Math.min(72, (out.columns || 80) - 1)), color = !process.env.NO_COLOR, start = Date.now(), H = all.length + 3;
    let drawn = false;
    const quit = () => { out.write('\x1b[?25h\n'); process.exit(130); };
    process.on('SIGINT', quit); out.write('\x1b[?25l');
    for (;;) {
      const T = (Date.now() - start) / 1000, progress = clamp((T - HOLD) / PRESS);
      out.write((drawn ? `\x1b[${H}A` : '') + compact({ lines: all, summary, progress, from, to, width, color }).map(l => '\r\x1b[2K' + l).join('\n') + '\n'); drawn = true;
      if (progress >= 1) break;
      await new Promise(r => setTimeout(r, 33));
    }
    if (H > 3) out.write(`\x1b[${H - 3}A`);   // the cursor goes back up to just under the summary
    out.write('\x1b[?25h'); process.removeListener('SIGINT', quit);
  }

  // the session in the video
  const DEMO = ['> fix the login bug', '● Read auth.js', '● Read session.js', '  The token expires an hour early.', '● Edit auth.js', '● Run npm test', '  2 failed', '● Edit session.js', '● Run npm test', '  12 passed', '> add a logout button', '● Edit nav.js'], SAID = 'Login fixed, 12 tests pass. Next: logout';

  async function main(args = process.argv.slice(2)) {
    const opt = n => { const i = args.indexOf(n); if (i < 0) return undefined; const v = Number(args[i + 1]); args.splice(i, 2); return v > 1 ? v / 100 : v; };
    const from = opt('--from'), to = opt('--to'), summary = args.join(' ');
    let lines = DEMO;
    if (!process.stdin.isTTY) { let s = ''; for await (const d of process.stdin) s += d; lines = s.split('\n').filter(l => l.trim()); }
    else if (summary) { console.error('Pipe some lines in:  your-log | cli-kit compact "what it comes down to"'); return 1; }
    await compactRun({ lines, summary: summary || SAID, from: from === undefined || Number.isNaN(from) ? .92 : from, to: to === undefined || Number.isNaN(to) ? .08 : to });
    return 0;
  }

  const api = { compact, compactPieces: pieces, compactRun, main, DEMO, SAID };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; if (require.main === module) main().then(code => process.exit(code || 0)); }
  if (typeof window !== 'undefined') { window.compactPieces = pieces; window.compactDemo = { lines: DEMO, summary: SAID, HOLD, PRESS }; }
})();
