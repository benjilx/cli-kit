#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Six controls for the terminal, drawn as text: a color slider, a range with two knobs, a button, a stepper, chips, and a dropdown.
// Watch them:  node controls.js
// Use one:     const { controls } = require('./controls.js'); console.log(controls.range(20, 80, { prefix: '$' }));
//
// Each one takes what it should show and gives back text. They draw; your code decides what the keys do.
//   controls.color(0.4)                                   a rainbow strip, a knob, a swatch, and the hex code (0 to 1)
//   controls.range(20, 80, { min, max, prefix, width })   two knobs, and the part between them lit
//   controls.button('Save', { tone, pressed })            tone is blue, green, or grey
//   controls.stepper(3, { minus, plus })                  minus or plus lights that key
//   controls.chips(['bug', 'docs'], ['bug'])              the picked ones fill with color
//   controls.dropdown(['Local', 'Staging'], { value, open, highlight })   gives lines: the box, then the list when open
// Every one takes color: true for full color, 256 for older terminals, false for none.
(function () {
  'use strict';
  const rnd = x => Math.floor(x + .5), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), io = x => { x = clamp(x); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
  const WHITE = [255, 255, 255], GREY = [110, 110, 112], TRACK = [58, 58, 60], KEY = [72, 72, 74], BLUE = [10, 132, 255], GREEN = [48, 209, 88];
  const TONE = { blue: [BLUE, [8, 88, 176]], green: [GREEN, [30, 142, 62]], grey: [[90, 90, 94], [58, 58, 61]] };
  const CHIP = [[255, 69, 58], BLUE, [191, 90, 242], [255, 159, 10], GREEN, [100, 210, 255]];
  const c256 = c => 16 + 36 * Math.floor((c[0] * 5 + 127) / 255) + 6 * Math.floor((c[1] * 5 + 127) / 255) + Math.floor((c[2] * 5 + 127) / 255);
  const code = (c, ground, color) => '\x1b[' + (ground ? 48 : 38) + (color === 256 ? ';5;' + c256(c) : ';2;' + c[0] + ';' + c[1] + ';' + c[2]) + 'm';
  // cells are [text, its color, the color behind it]; a color is [r, g, b], or null for the terminal's own
  const paint = (cells, color) => { let out = '', f = '', b = '';
    for (const [s, fg, bg] of cells) { const nf = fg ? code(fg, 0, color) : '', nb = bg ? code(bg, 1, color) : ''; if (nf !== f) { out += nf || '\x1b[39m'; f = nf; } if (nb !== b) { out += nb || '\x1b[49m'; b = nb; } out += s; }
    return out + (f ? '\x1b[39m' : '') + (b ? '\x1b[49m' : ''); };
  // a place on the rainbow, red to violet
  const hue = u => { const h = clamp(u) * 300, f = n => { const k = (n + h / 60) % 6; return rnd(255 * (1 - Math.max(0, Math.min(k, 4 - k, 1)))); }; return [f(5), f(3), f(1)]; };
  const hex = c => '#' + c.map(v => v.toString(16).padStart(2, '0')).join('').toUpperCase();

  const controls = {
    color(v = 0, { width = 16, color = true } = {}) { const w = Math.max(4, Math.floor(width)), k = rnd(clamp(v) * (w - 1)), c = hue(v);
      if (!color) return '─'.repeat(k) + '█' + '─'.repeat(w - 1 - k) + '  ' + hex(c);
      const cells = []; for (let i = 0; i < w; i++) cells.push(i === k ? ['█', WHITE, null] : ['▄', hue(i / (w - 1)), null]);
      return paint([...cells, ['  ', null, null], ['██', c, null], [' ' + hex(c), null, null]], color); },
    range(lo = 0, hi = 100, { min = 0, max = 100, width = 18, prefix = '', color = true } = {}) { const w = Math.max(4, Math.floor(width)), at = x => rnd(clamp((x - min) / (max - min || 1)) * (w - 1)), a = Math.min(at(lo), at(hi)), b = Math.max(at(lo), at(hi));
      const cells = [[prefix + lo + ' ', null, null]]; for (let i = 0; i < w; i++) cells.push(i === a || i === b ? ['●', null, null] : i > a && i < b ? ['━', BLUE, null] : ['─', GREY, null]);
      cells.push([' ' + prefix + hi, null, null]); return color ? paint(cells, color) : cells.map(c => c[0]).join(''); },
    button(text = 'OK', { tone = 'blue', pressed = false, color = true } = {}) { const t = TONE[tone] || TONE.blue;
      return color ? paint([['  ' + text + '  ', WHITE, pressed ? t[1] : t[0]]], color) : (pressed ? '[[' : '[ ') + text + (pressed ? ']]' : ' ]'); },
    stepper(n = 0, { minus = false, plus = false, color = true } = {}) { const s = String(n);
      return color ? paint([[' − ', WHITE, minus ? GREY : KEY], [' ' + s + ' ', null, null], [' + ', WHITE, plus ? GREY : KEY]], color) : '[-] ' + s + ' [+]'; },
    chips(items = [], picked = [], { color = true } = {}) { const cells = [];
      items.forEach((s, i) => { const on = picked.includes(s); if (i) cells.push([' ', null, null]); cells.push(color ? [' ' + s + ' ', on ? WHITE : [170, 170, 172], on ? CHIP[i % CHIP.length] : TRACK] : [(on ? '[' : '(') + s + (on ? ']' : ')'), null, null]); });
      return color ? paint(cells, color) : cells.map(c => c[0]).join(''); },
    dropdown(options = [], { value = 0, open = false, highlight = value, width, color = true } = {}) { const w = Math.max(...options.map(o => [...String(o)].length), 1) + 4, W = Math.max(w, Math.floor(width || 0)), fit = s => (' ' + s).padEnd(W - 2);
      const lines = [color ? paint([[fit(options[value] === undefined ? '' : String(options[value])) + (open ? '▴ ' : '▾ '), WHITE, KEY]], color) : '[' + fit(String(options[value] === undefined ? '' : options[value])) + (open ? '^' : 'v') + ']'];
      if (open) options.forEach((o, i) => lines.push(color ? paint([[fit(String(o)) + '  ', i === highlight ? WHITE : [200, 200, 202], i === highlight ? BLUE : TRACK]], color) : (i === highlight ? '>' : ' ') + fit(String(o))));
      return lines; },
  };

  // the timing used in the video: a value that eases between stops and comes back round, seq = [[time, value], ...]
  const cyc = (T, seq, d = .3) => { let i = seq.length - 1; for (let k = 0; k < seq.length; k++) if (T >= seq[k][0]) i = k; if (T < seq[0][0]) return seq[seq.length - 1][1]; const a = seq[(i - 1 + seq.length) % seq.length][1], b = seq[i][1]; return mix(a, b, io((T - seq[i][0]) / d)); };
  const within = (T, ts, d) => ts.some(t => T >= t && T < t + d);
  // all six at one moment of the 8-second loop, as lines of text
  function controlsFrame(t = 0, color = true) {
    const m = t % 8, T = m < 0 ? m + 8 : m, done = T >= 2.37 && T < 6.9, L = s => s.padEnd(10), open = cyc(T, [[1.2, 1], [3.5, 0], [5.0, 1], [6.7, 0]], .25) > .5;
    const drop = controls.dropdown(['Local', 'Staging', 'Production'], { value: T >= 3.5 && T < 6.7 ? 2 : 1, open, highlight: rnd(cyc(T, [[2.2, 2], [5.8, 1]], .28)), width: 15, color });
    return [
      L('color') + controls.color(cyc(T, [[.6, .1], [2.6, .56], [4.7, .84], [6.5, .3]], .9), { color }), '',
      L('range') + controls.range(rnd(cyc(T, [[1.2, .35], [5.6, .15]], .7) * 100), rnd(cyc(T, [[2.6, .6], [4.2, .9], [6.4, .75]], .7) * 100), { prefix: '$', color }), '',
      L('button') + controls.button(done ? 'Saved ✔' : 'Save', { tone: done ? 'green' : 'blue', pressed: T >= 2.2 && T < 2.37, color }) + '  ' + controls.button('Cancel', { tone: 'grey', color }), '',
      L('stepper') + controls.stepper(rnd(cyc(T, [[1, 3], [1.8, 4], [2.6, 5], [4.6, 4], [5.4, 3], [6.2, 2]], .3)), { minus: within(T, [4.6, 5.4, 6.2], .22), plus: within(T, [1, 1.8, 2.6], .22), color }) + ' guests', '',
      L('chips') + controls.chips(['bug', 'docs', 'design', 'urgent'], [['bug', .8, 6.6], ['design', 2.0, 6.8], ['urgent', 3.2, 7.0]].filter(([, a, b]) => T >= a && T < b).map(x => x[0]), { color }), '',
      L('dropdown') + drop[0], ...[1, 2, 3].map(i => (drop[i] ? L('') + drop[i] : '')),
    ];
  }
  const mode = () => (process.env.NO_COLOR ? false : /truecolor|24bit/i.test(process.env.COLORTERM || '') ? true : 256);

  async function main() {
    const out = process.stdout;
    if (!out.isTTY) { console.log(controlsFrame(3, false).join('\n')); return 0; }
    const color = mode(), t0 = Date.now(); let up = 0;
    const show = () => { const lines = controlsFrame((Date.now() - t0) / 1000, color); out.write((up ? `\x1b[${up}A\r` : '\n') + lines.map(l => l + '\x1b[K\n').join('') + '\x1b[J'); up = lines.length; };
    out.write('\x1b[?25l'); show(); const id = setInterval(show, 1000 / 30);
    return new Promise(done => { const stop = () => { clearInterval(id); show(); out.write('\x1b[?25h'); done(0); }; process.on('SIGINT', stop); process.on('SIGTERM', stop); });
  }

  module.exports = { controls, controlsFrame, main };
  if (require.main === module) main().then(code => process.exit(code || 0));
})();
