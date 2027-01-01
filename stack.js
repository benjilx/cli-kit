// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Six small pictures made of dots, one under the other, with a name and a word beside each. space, planets, and win are drawn on it.
//   stackLines(rows, { bg, color })     each row is { fn, name, note, ink }. fn(x, y) gives the color of a dot, or null: x is -30 to 30, y is -8 to 8.
//                                       A fourth number in the color says which one wins inside a character. 47 wide, and five lines for each
//   stackKit(name, about, DRAW, NAMES)  a whole set at once: { kinds, lines, all, main }. DRAW has a function for each piece: (t, p, u) gives fn. u is the time since it was done, or -1
//   stackPen                            mix two colors, and spots(), a sheet of loose dots: at(x, y, color, over) puts one down, get(x, y) reads it
//   stackRun(name, args, kinds, make)   plays all of them, or puts one around a command. make(kind, t, { p, end }) gives a row
(function () {
  'use strict';
  const { sheet, sheetRun } = require('./sheet.js'), WHITE = [255, 255, 255], DIM = [150, 150, 150], AT = 32;
  function stackLines(rows, o = {}) {
    const g = sheet(47, rows.length * 5 - 1);
    rows.forEach((r, i) => { for (let y = 0; y < 16; y++) for (let x = 0; x < 60; x++) { const k = r.fn(x - 29.5, y - 7.5); if (k) g.dot(x, i * 20 + y, k, k[3] || 0); } g.say(AT, i * 5 + 1, r.name, WHITE); if (r.note) g.say(AT, i * 5 + 2, r.note, r.ink || DIM); });
    return g.lines(o);
  }
  async function stackRun(name, args, kinds, make, help) {
    if (args[0] === '--help' || args[0] === '-h') { console.log(help); return 0; }
    const one = kinds.includes(args[0]) ? args[0] : null, cmd = one ? args.slice(1) : args, list = one || cmd.length ? [one || kinds[0]] : kinds, tall = (process.stdout.rows || 24) > list.length * 5; const show = tall ? list : list.slice(0, 4);
    return sheetRun(name, cmd, { rows: show.length * 5 - 1, cols: 47, hold: 1.8, draw: (t, o) => { const LOOP = 7.6, q = cmd.length ? t : t % LOOP, p = cmd.length ? o.p : Math.min(1, .06 + q / 5.4), end = cmd.length ? o.end : q >= 5.4 * .94 ? 5.4 * .94 : null; return stackLines(show.map(k => make(k, q, { p: end !== null && o.ok ? 1 : p, end, ok: o.ok, known: !cmd.length || o.known })), o); } });
  }
  const mix = (a, b, p) => { p = p < 0 ? 0 : p > 1 ? 1 : p; return [0, 1, 2].map(i => a[i] + (b[i] - a[i]) * p); };
  const spots = () => { const M = new Map(), key = (x, y) => Math.floor(x + 30) + 100 * Math.floor(y + 8); return { at(x, y, c, over = 0) { if (x < -30 || x >= 30 || y < -8 || y >= 8) return; const k = key(x, y), q = M.get(k); if (!q || over >= q[3]) M.set(k, [c[0], c[1], c[2], over]); }, get: (x, y) => M.get(key(x, y)) || null }; };
  function stackKit(name, about, DRAW, NAMES) {
    const kinds = Object.keys(DRAW), DONE = [48, 209, 88], BAD = [255, 86, 86], clamp = v => Math.max(0, Math.min(1, v));
    const row = (kind, t, { p = 0, end = null, ok = true, known = true } = {}) => { if (!DRAW[kind]) throw new Error(`No ${name} loader called "${kind}". Try: ${kinds.join(', ')}`); const over = end !== null && t >= end, u = over && ok ? t - end : -1; return { fn: DRAW[kind](over && !ok ? end : t, u >= 0 ? 1 : p, u), name: NAMES[kind], note: over ? (ok ? '✔ done' : '✖ failed') : known ? `${Math.floor(p * 100 + 1e-6)}%` : 'working', ink: over ? (ok ? DONE : BAD) : undefined }; };
    return { kinds, lines: (kind, t, o = {}) => stackLines([row(kind, t, o)], o), all: (t, o = {}) => stackLines(kinds.map(k => row(k, t, { p: clamp(.05 + t / 5.6), end: 5.32 })), o),
      main: (args = process.argv.slice(2)) => stackRun(name, args, kinds, row, `${about}\n\n  cli-kit ${name}${' '.repeat(Math.max(1, 27 - name.length))}all six\n  cli-kit ${name} ${kinds[0]} npm test${' '.repeat(Math.max(1, 17 - name.length - kinds[0].length))}one, around a command\n\nPieces: ${kinds.join(', ')}`) };
  }
  module.exports = { stackLines, stackRun, stackKit, stackPen: { mix, spots } };
})();
