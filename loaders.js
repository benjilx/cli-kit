#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Twelve loaders built from blocks, dots, lines, and color instead of letters:
// shine, comet, shimmer, liquid, sand, scanner, wave, dots, ring, aurora, helix, equalizer.
// Watch them:  node loaders.js          one of them:  node loaders.js liquid
// Use one:     const { loader } = require('./loaders.js'); process.stdout.write('\r' + loader('shine', done / total));
//
// loader(name, progress, { width, t, h, text, color }) gives one line of text, `width` characters wide.
//   t      seconds, for the parts that move by themselves (the light, the comet, the slosh). Leave it out and it is the clock.
//   h      0 to 1, how long it has been finished, for the ones that settle at the end
//   text   the words for comet, shimmer, dots, and ring
//   color  true for full color, 256 for older terminals, false for none
// Blocks move in eighths of a character, and dots sit where braille dots sit, so everything here is plain text.
(function () {
  'use strict';
  const rnd = x => Math.floor(x + .5), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), io = x => { x = clamp(x); return x * x * (3 - 2 * x); };
  const mix = (a, b, k) => a + (b - a) * k, mixc = (a, b, k) => a.map((v, i) => rnd(mix(v, b[i], k)));
  const EIGHT = ' ▏▎▍▌▋▊▉█', TRACK = [58, 58, 60], WHITE = [255, 255, 255], GREY = [110, 110, 112], RED = [255, 69, 58], GREEN = [48, 209, 88];
  const BIT = [[1, 2, 4, 64], [8, 16, 32, 128]], braille = bits => String.fromCharCode(0x2800 + bits);
  // a cell is [character, its color, the color behind it]; a color is [r, g, b], or null for the terminal's own
  const pad = (cells, w) => { while (cells.length < w) cells.push([' ', null, null]); return cells.slice(0, w); };
  const words = (s, color) => [...s].map(ch => [ch, color, null]);
  // a bar filled to v characters, in eighths: colorAt(i) is the color of character i, tip the color of the part-filled one
  const fill = (w, v, colorAt, tip) => { const full = Math.floor(v + 1e-9), rest = Math.floor((v - full) * 8 + 1e-9), cells = [];
    for (let i = 0; i < w; i++) cells.push(i < full ? ['█', colorAt(i), TRACK] : i === full && rest ? [EIGHT[rest], tip || colorAt(i), TRACK] : [' ', null, TRACK]);
    return cells; };

  const SHINE = [[10, 132, 255], [191, 90, 242], [255, 55, 95]];
  // the comet's path: the twelve dots round the edge of two braille characters, clockwise from the top left
  const RING = [[0, 0], [1, 0], [2, 0], [3, 0], [3, 1], [3, 2], [3, 3], [2, 3], [1, 3], [0, 3], [0, 2], [0, 1]];
  const LOADERS = {
    // a color bar, and a band of light that sweeps across what is filled
    shine(p, w, t) { const c = -4 + ((t * .62) % 1) * (w + 8);
      return fill(w, p * w, i => { const u = (i + .5) / w, base = u < .55 ? mixc(SHINE[0], SHINE[1], u / .55) : mixc(SHINE[1], SHINE[2], (u - .55) / .45); return mixc(base, WHITE, .6 * Math.exp(-((i + .5 - c) ** 2) / 4.5)); }); },
    // a ring of dots: a head and a short tail go round, and the ring closes when it is done
    comet(p, w, t, h, text) { const head = Math.floor(t / .9 * 12) % 12, bits = [0, 0];
      RING.forEach(([x, y], i) => { if (p >= 1 || (head - i + 12) % 12 < 4) bits[x >> 1] |= BIT[x & 1][y]; });
      return pad([[braille(bits[0]), null, null], [braille(bits[1]), null, null], [' ', null, null], ...words(text || (p >= 1 ? 'installed' : 'installing'), p >= 1 ? null : [190, 190, 192])], w); },
    // the words are the loader: a light passes through the letters
    shimmer(p, w, t, h, text) { const s = [...(text || 'Downloading update')], c = -5 + ((t / 1.6) % 1) * (s.length + 10);
      return pad(s.map((ch, i) => { let v = .36 + .64 * Math.exp(-((i - c) ** 2) / 9); if (p >= 1) v = mix(v, 1, io(h * 4)); const g = rnd(255 * v); return [ch, [g, g, g], null]; }), w); },
    // a tube that fills: the front sloshes, and settles as it gets there
    liquid(p, w, t) { const slosh = .7 * Math.sin(t * 7) * Math.min(1, p * 8) * (1 - p) ** .6, v = clamp(p * w + slosh, 0, w), full = Math.floor(v + 1e-9);
      return fill(w, v, i => (i === full - 1 && p < 1 ? [143, 219, 247] : [42, 168, 224]), [201, 238, 251]); },
    // grains fall in from the right and pile up into the bar
    sand(p, w, t) { const cols = w * 2, N = cols * 4, n = Math.floor(p * N + 1e-9), piled = new Array(w).fill(0), flying = new Array(w).fill(0);
      for (let j = 0; j < n; j++) { const c = j >> 2; piled[c >> 1] |= BIT[c & 1][3 - (j & 3)]; }
      for (let m = 0; m < 3; m++) { const j = n + m; if (j >= N) break; const u = (t * 1.8 + m / 3) % 1, c = j >> 2, x = rnd(mix(Math.min(cols - 1, c + 16), c, u)), y = rnd(mix(0, 3 - (j & 3), u * u)); flying[x >> 1] |= BIT[x & 1][y]; }
      return piled.map((b, i) => (b ? [braille(b | flying[i]), null, null] : flying[i] ? [braille(flying[i] | 192), [170, 170, 172], null] : [braille(192), GREY, null])); },
    // a light runs back and forth, its trail shrinks away behind it, and the line under it fills
    scanner(p, w, t, h) { const done = rnd(p * w), ph = (t / 1.5) % 1, u = ph < .5 ? ph * 2 : 2 - ph * 2, dir = ph < .5 ? 1 : -1, x = rnd(io(u) * (w - 2)), off = p >= 1 && h > .5;
      return Array.from({ length: w }, (_, i) => { const behind = dir > 0 ? x - i : i - (x + 1), lit = !off && (i === x || i === x + 1), trail = !off && !lit && behind > 0 && behind <= 6;
        return lit ? ['█', RED, null] : trail ? ['▁▂▃▄▅▆▇'[7 - behind], RED.map(v => rnd(v * (1 - behind / 9))), null] : ['▁', i < done ? null : GREY, null]; }); },
    // one thin wave in dots: calm ahead, bright behind, and it lies flat when it is done
    wave(p, w, t, h) { const front = p * w * 2 + (p >= 1 ? 6 : 0), flat = p >= 1 ? 1 - io(h * 2.2) : 1, bits = new Array(w).fill(0);
      for (let i = 0; i < w * 2; i++) { const k = io((front - i) / 5); bits[i >> 1] |= BIT[i & 1][clamp(rnd(1.5 + Math.sin(i * .42 - t * 4.2) * 1.5 * k * flat), 0, 3)]; }
      return bits.map((b, i) => [braille(b), i * 2 + 1 < front ? null : GREY, null]); },
    // five dots that swell and shrink, one after the other
    dots(p, w, t, h, text) { const cells = [];
      for (let i = 0; i < 5; i++) { const s = p >= 1 ? 1 : .5 + .5 * Math.sin(t * 5.2 - i * .9), g = rnd(mix(90, 255, s)); cells.push(['·•●'[Math.min(2, Math.floor(s * 3))], p >= 1 ? null : [g, g, g], null], [' ', null, null]); }
      return pad([...cells, ...words(text || (p >= 1 ? 'synced' : 'syncing'), p >= 1 ? null : [190, 190, 192])], w); },
    // a circle that draws itself clockwise, and turns green when it closes
    ring(p, w, t, h, text) { const n = p >= 1 ? 12 : Math.floor(p * 12 + 1e-9), bits = [0, 0], c = p >= 1 ? GREEN : null;
      RING.forEach(([x, y], i) => { if (i < n) bits[x >> 1] |= BIT[x & 1][y]; });
      return pad([[braille(bits[0]), c, null], [braille(bits[1]), c, null], [' ', null, null], ...words(text || (p >= 1 ? 'uploaded' : 'uploading'), p >= 1 ? null : [190, 190, 192])], w); },
    // slow bands of green and violet drift across the bar as it fills
    aurora(p, w, t) { return fill(w, p * w, i => { const u = (i + .5) / w, a = .5 + .5 * Math.sin(u * 7 - t * .9), b = .5 + .5 * Math.sin(u * 11 + t * .6 + 1.7); return mixc(mixc(GREEN, [64, 200, 224], b), [175, 82, 222], a * a); }); },
    // two strands of dots, and the twist travels along as it loads
    helix(p, w, t) { const front = p * w * 2 + (p >= 1 ? 6 : 0), bits = new Array(w).fill(0);
      for (let i = 0; i < w * 2; i++) { const s = Math.sin(i * .5 - t * 3.4) * 1.5 * io((front - i) / 5); bits[i >> 1] |= BIT[i & 1][clamp(rnd(1.5 + s), 0, 3)] | BIT[i & 1][clamp(rnd(1.5 - s), 0, 3)]; }
      return bits.map((b, i) => [braille(b), i * 2 + 1 >= front ? GREY : Math.cos(i - t * 3.4) > 0 ? null : [100, 210, 255], null]); },
    // thin bars that bounce, and each one settles as its part finishes
    equalizer(p, w, t) { const n = Math.ceil(w / 2), cells = [];
      for (let k = 0; k < n; k++) { const q = clamp(p * n - k), b = Math.abs(Math.sin(t * (3.1 + (k * 7 % 5) * .45) + k * 1.9)) * (.55 + .45 * Math.sin(t * 1.3 + k)), lvl = q >= 1 ? 3 : clamp(rnd(1 + 7 * b), 1, 8);
        cells.push(['▁▂▃▄▅▆▇█'[lvl - 1], q >= 1 ? GREEN : [200, 200, 202], null], [' ', null, null]); }
      return pad(cells, w); },
  };

  const c256 = c => 16 + 36 * Math.floor((c[0] * 5 + 127) / 255) + 6 * Math.floor((c[1] * 5 + 127) / 255) + Math.floor((c[2] * 5 + 127) / 255);
  const code = (c, ground, color) => '\x1b[' + (ground ? 48 : 38) + (color === 256 ? ';5;' + c256(c) : ';2;' + c[0] + ';' + c[1] + ';' + c[2]) + 'm';
  // cells to one line of text
  const paint = (cells, color) => {
    if (!color) return cells.map(([ch, fg, bg]) => (ch === ' ' && bg === TRACK ? '░' : ch)).join('');
    let out = '', f = '', b = '';
    for (const [ch, fg, bg] of cells) { const nf = fg ? code(fg, 0, color) : '', nb = bg ? code(bg, 1, color) : '';
      if (nf !== f) { out += nf || '\x1b[39m'; f = nf; } if (nb !== b) { out += nb || '\x1b[49m'; b = nb; } out += ch; }
    return out + (f ? '\x1b[39m' : '') + (b ? '\x1b[49m' : '');
  };
  const mode = () => (process.env.NO_COLOR ? false : /truecolor|24bit/i.test(process.env.COLORTERM || '') ? true : 256);

  // one loader as a line of text, ready to print
  function loader(name, progress = 0, { width = 26, t, h = 0, text = '', color = true } = {}) {
    if (!LOADERS[name]) throw new Error(`No loader called "${name}". Try one of these: ${Object.keys(LOADERS).join(', ')}`);
    return paint(LOADERS[name](clamp(progress), Math.max(4, Math.floor(width)), t === undefined ? Date.now() / 1000 % 3600 : t, clamp(h), text), color);
  }

  // the timing used in the video: seconds for one run, and how far along it is at the start
  const RUN = { shine: [6, .10], comet: [12, .45], shimmer: [4, .70], liquid: [6, .55], sand: [12, .20], scanner: [6, .85], wave: [6, .10], dots: [4, .70], ring: [6, .50], aurora: [12, .20], helix: [6, .85], equalizer: [12, .45] };
  const at = (name, t) => { const [secs, off] = RUN[name], u = (t / secs + off) % 1; return { p: Math.min(1, u / .86), h: Math.max(0, (u - .86) / .14), tl: u * secs }; };
  const row = (n, t, color) => { const { p, h, tl } = at(n, t); return `${n.padEnd(10)}${loader(n, p, { t: tl, h, color })}  ${(Math.floor(p * 100 + 1e-9) + '%').padStart(4)}`; };

  async function main(args) {
    args = args || [];
    const pick = args.find(a => a[0] !== '-'), out = process.stdout, names = pick ? [pick] : Object.keys(LOADERS);
    if (pick && !LOADERS[pick]) { console.log(`No loader called "${pick}". Try one of these: ${Object.keys(LOADERS).join(', ')}`); return 1; }
    if (!out.isTTY) { console.log(names.map(n => row(n, 3, false)).join('\n')); return 0; }
    const color = mode(), t0 = Date.now(); let up = 0;
    const show = () => { const t = (Date.now() - t0) / 1000, lines = [], roomy = (out.rows || 24) > names.length * 2; names.forEach((n, i) => { if (i && roomy) lines.push(''); lines.push(row(n, t, color)); });
      out.write((up ? `\x1b[${up}A\r` : '\n') + lines.map(l => l + '\x1b[K\n').join('') + '\x1b[J'); up = lines.length; };
    out.write('\x1b[?25l'); show(); const id = setInterval(show, 1000 / 30);
    return new Promise(done => { const stop = () => { clearInterval(id); show(); out.write('\x1b[?25h'); done(0); }; process.on('SIGINT', stop); process.on('SIGTERM', stop); });
  }

  module.exports = { LOADERS, loader, loaderAt: at, main };
  if (require.main === module) main(process.argv.slice(2)).then(code => process.exit(code || 0));
})();
