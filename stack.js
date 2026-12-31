// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Six small pictures made of dots, one under the other, with a name and a word beside each. space and win are drawn on it.
//   stackLines(rows, { bg, color })     each row is { fn, name, note, ink }. fn(x, y) gives the color of a dot, or null: x is -30 to 30, y is -8 to 8.
//                                       A fourth number in the color says which one wins inside a character. 47 wide, and five lines for each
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
  module.exports = { stackLines, stackRun };
})();
