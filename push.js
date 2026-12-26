#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// git push, but it's a rocket launch: the engines light when git starts talking, and it lifts off when the push lands.
// Watch it:  node push.js                    (runs the real git push in this project)
//            node push.js origin main        (anything after it goes to git push)
//            node push.js --demo             (no git, no network: the launch from the video)
// Only text: const { push } = require('./push.js'); const lines = push(1.5, 0.7)
//
// push(t, liftoff, { color }) gives 16 lines of text, 43 characters wide.
// t = seconds since the engines lit (below 0: engines off, the rocket waits on the pad).
// liftoff = the second it leaves the pad, on the same clock, or null while it is still waiting.
(function () {
  const ROCKET = ['   /\\   ', '  /  \\  ', '  |  |  ', '  |()|  ', '  |  |  ', ' /|  |\\ ', '/_|__|_\\'];
  const WIDE = 43, TALL = 16, COL = 17, TOP = 6, GONE = 2.5;
  const STARS = [[0, 5, '.'], [0, 31, '*'], [1, 12, '.'], [1, 38, '.'], [2, 2, '*'], [2, 27, '.'], [3, 9, '.'], [3, 34, '.'], [3, 41, '*'], [4, 4, '.'], [4, 29, '.'], [5, 13, '*'], [5, 37, '.'], [6, 1, '.'], [6, 30, '.'], [8, 7, '.'], [8, 40, '.'], [10, 33, '*'], [11, 3, '.']];
  const CODE = { 1: '33', 2: '38;5;208', 3: '2', 4: '31' }, rnd = x => Math.floor(x + .5);
  const DEMO = { enumerate: .3, write: .8, written: 3.0, ignite: 2.5, liftoff: .7, to: ['To github.com:ben/app.git', '   8c1f3a2..e4f5a6b  main -> main'] };

  // the picture as rows of [text, tone]: 0 plain, 1 yellow, 2 orange, 3 dim, 4 red
  function pieces(t, liftoff = null) {
    const grid = Array.from({ length: TALL }, () => Array.from({ length: WIDE }, () => [' ', 0]));
    const put = (r, c, s, tone) => { if (r < 0 || r >= TALL) return; [...s].forEach((ch, i) => { if (ch !== ' ' && c + i >= 0 && c + i < WIDE) grid[r][c + i] = [ch, tone]; }); };
    const up = liftoff !== null && liftoff !== undefined && t >= liftoff, since = up ? t - liftoff : 0, dy = up ? -rnd(3.6 * since * since) : 0;
    STARS.forEach(([r, c, ch]) => put(r, c, ch, 3));
    put(TALL - 1, 0, '─'.repeat(WIDE), 3);
    if (t >= 0) {
      // smoke along the pad: it builds for a second, and clears once the rocket is away
      const n = rnd(9 * Math.min(1, t / 1.2) * (up ? Math.max(0, 1 - Math.max(0, since - .8)) : 1));
      for (let j = 1; j <= n; j++) { put(TALL - 2, COL - j, 'oO°o'[j % 4], 3); put(TALL - 2, COL + 7 + j, 'oO°o'[j % 4], 3); }
    }
    ROCKET.forEach((s, i) => put(TOP + i + dy, COL, s, 0));
    if (t >= 0 && since < GONE) {
      const r = TOP + 7 + dy, a = Math.floor(t * 12) % 2;
      if (up) for (let j = 3; j < 9; j++) if (r + j <= TALL - 2) put(r + j, COL + 3 + (j + Math.floor(t * 6)) % 2, '.', 3);
      put(r, COL + 2, a ? '\\||/' : '/||\\', 1);
      if (up) { put(r + 1, COL + 2, a ? ' \\/ ' : ' || ', 2); put(r + 2, COL + 2, a ? ' :  ' : '  : ', 4); }
    }
    return grid.map(row => { const out = []; row.forEach(([ch, tone]) => { const p = out[out.length - 1]; if (p && p[1] === tone) p[0] += ch; else out.push([ch, tone]); }); return out; });
  }

  // the picture as lines of text, ready to print
  function push(t, liftoff = null, { color = true } = {}) {
    return pieces(t, liftoff).map(row => row.map(([s, tone]) => (color && tone ? `\x1b[${CODE[tone]}m${s}\x1b[0m` : s)).join('').replace(/\s+$/, ''));
  }

  // what git has said so far, as the lines a terminal would be showing
  function said(text) {
    return text.split('\n').map(l => l.split('\r').filter(x => x.trim()).pop() || '').map(l => l.replace(/\s+$/, '')).filter(Boolean);
  }

  // the demo: what git says at second T of the video
  function demoSaid(T, landed) {
    const lines = [], p = Math.min(1, Math.max(0, (T - DEMO.write) / (DEMO.written - DEMO.write)));
    if (T >= DEMO.enumerate) lines.push('Enumerating objects: 12, done.');
    if (T >= DEMO.write) lines.push('Writing objects: ' + Math.floor(p * 100 + 1e-6) + '% (' + Math.floor(p * 7 + 1e-6) + '/7)' + (p >= 1 ? ', done.' : ''));
    if (landed) lines.push(...DEMO.to);
    return lines;
  }

  async function main(args = process.argv.slice(2)) {
    const out = process.stdout, demo = args[0] === '--demo', cp = require('child_process'), cols = out.columns || 80;
    if (!out.isTTY || cols < WIDE + 1) {
      if (demo) { console.log([...demoSaid(9, true), '', ...push(-1, null, { color: false })].join('\n')); return 0; }
      return await new Promise(done => cp.spawn('git', ['push', ...args], { stdio: 'inherit' }).on('error', e => { console.error('Could not run git: ' + e.message); done(127); }).on('close', code => done(code === null ? 1 : code)));
    }
    const color = !process.env.NO_COLOR, wait = ms => new Promise(r => setTimeout(r, ms)), start = Date.now(), now = () => (Date.now() - start) / 1000;
    let text = '', child = null, lit = null, liftoff = null, over = demo ? false : false, code = 0, failed = false, drawn = 0;
    if (!demo) {
      child = cp.spawn('git', ['push', '--progress', ...args], { stdio: ['inherit', 'pipe', 'pipe'] });
      const hear = d => { text += d; if (lit === null) lit = now(); };
      child.stdout.on('data', hear); child.stderr.on('data', hear);
      child.on('error', e => { text += 'Could not run git: ' + e.message + '\n'; code = 127; failed = true; over = true; });
      child.on('close', c => { if (over) return; code = c === null ? 1 : c; over = true; if (code !== 0 || /up[- ]to[- ]date/i.test(text)) { failed = code !== 0; if (code === 0) lit = null; } else { if (lit === null) lit = now(); liftoff = Math.max(.7, now() - lit); } });
    }
    const show = (lines, last) => {
      const fit = lines.map(l => [...l].slice(0, cols - 1).join(''));
      out.write(fit.map(l => '\r\x1b[2K' + l).join('\n') + '\x1b[J' + (last ? '\n' : (fit.length > 1 ? `\x1b[${fit.length - 1}A` : '') + '\r'));
      drawn = fit.length;
    };
    process.on('SIGINT', () => { if (child) child.kill('SIGINT'); out.write('\r\x1b[J\x1b[?25h'); process.exit(130); });
    out.write('\x1b[?25l');
    for (;;) {
      let lines, t, away;
      if (demo) {
        const T = now(); t = T - DEMO.ignite; away = t >= DEMO.liftoff + GONE; liftoff = t >= DEMO.liftoff ? DEMO.liftoff : null;
        lines = demoSaid(T, T >= DEMO.ignite + DEMO.liftoff + GONE + .3);
        if (T >= DEMO.ignite + DEMO.liftoff + GONE + 1.6) { show(demoSaid(T, true), true); break; }
      } else {
        t = lit === null || failed ? -1 : now() - lit; away = liftoff !== null && t >= liftoff + GONE;
        const all = said(text), to = all.findIndex(l => /^To /.test(l));
        lines = liftoff !== null && !away && to >= 0 ? all.slice(0, to) : all;   // the last lines land when the rocket is gone
        if (over && (liftoff === null || away)) { show(all.length ? all : ['git push said nothing.'], true); break; }
      }
      show([...lines, '', ...push(t, liftoff, { color })], false);
      await wait(50);
    }
    out.write('\x1b[?25h');
    return code;
  }

  module.exports = { push, pushPieces: pieces, main };
  if (require.main === module) main().then(code => process.exit(code || 0));
})();
