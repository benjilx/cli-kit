// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Flat panels, clean type, and small charts for a full-window tool. tabs is drawn with it.
//   ui(cols, rows, theme)     { fill, panel, glide, text, right, mid, say, px, dots, bar, spark, lines }. Colors are [r, g, b], and every one blends into what is under it
//   uiTheme(bg)               the colors that go with a dark or a light window
//   uiRun(name, { cols, rows, draw, step, on })   plays it in the whole window with the mouse and the keys, then gives the window back
(function () {
  'use strict';
  const near = v => Math.floor(v + .5), clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), mix = (a, b, p) => [0, 1, 2].map(i => a[i] + (b[i] - a[i]) * p), ease = p => { p = clamp(p); return p * p * (3 - 2 * p); }, out = p => 1 - (1 - clamp(p)) ** 3;
  // a spring that is a little alive: 0 to 1, with a small overshoot
  const spring = (t, w = 14, z = .72) => { if (t <= 0) return 0; const d = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(d * t) + z * w / d * Math.sin(d * t)); };
  const DARK = { bg: [27, 28, 31], panel: [38, 39, 43], raise: [51, 52, 58], line: [64, 65, 72], ink: [240, 240, 242], dim: [152, 153, 160], faint: [104, 105, 113], blue: [96, 170, 255], green: [82, 214, 138], red: [255, 107, 107], gold: [255, 200, 87], violet: [184, 152, 255], orange: [255, 152, 82], teal: [84, 212, 208], pink: [255, 134, 186] };
  const LIGHT = { bg: [255, 255, 255], panel: [244, 244, 246], raise: [232, 232, 236], line: [216, 216, 221], ink: [24, 24, 27], dim: [106, 106, 114], faint: [160, 160, 168], blue: [20, 108, 214], green: [24, 138, 76], red: [212, 48, 52], gold: [184, 122, 0], violet: [116, 78, 214], orange: [208, 96, 24], teal: [10, 132, 132], pink: [204, 62, 128] };
  const uiTheme = bg => { const light = (bg[0] + bg[1] + bg[2]) / 3 > 140, t = light ? LIGHT : DARK, by = (bg[0] + bg[1] + bg[2] - t.bg[0] - t.bg[1] - t.bg[2]) / 3, o = { ...t, bg: [...bg], light }; for (const k of ['panel', 'raise', 'line']) o[k] = t[k].map(v => clamp(v + by, 0, 255)); return o; };
  const code = c => `2;${near(c[0])};${near(c[1])};${near(c[2])}`, c256 = c => `5;${16 + 36 * near(c[0] / 51) + 6 * near(c[1] / 51) + near(c[2] / 51)}`, BITS = [[1, 2, 4, 64], [8, 16, 32, 128]];
  function ui(cols, rows, T = uiTheme(DARK.bg)) {
    const B = new Array(cols * rows).fill(T.bg), C = new Array(cols * rows).fill(null); let clip = null;
    const vis = (x, y) => x >= 0 && y >= 0 && x < cols && y < rows && (!clip || (x >= clip[0] && y >= clip[1] && x < clip[0] + clip[2] && y < clip[1] + clip[3]));
    const s = { cols, rows, T,
      clip(x, y, w, h, fn) { const was = clip, a = was ? Math.max(x, was[0]) : x, b = was ? Math.max(y, was[1]) : y; clip = was ? [a, b, Math.min(x + w, was[0] + was[2]) - a, Math.min(y + h, was[1] + was[3]) - b] : [x, y, w, h]; fn(); clip = was; return s; },
      fill(x, y, w, h, c, a = 1) { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) if (vis(i, j)) { const k = j * cols + i, q = C[k]; B[k] = a >= 1 ? c : mix(B[k], c, a); if (a >= 1) C[k] = null; else if (q) C[k] = { ...q, f: mix(q.f, c, a), k: q.k && mix(q.k, c, a) }; } return s; },
      // a flat panel with soft corners. Its top and bottom edges are half a line tall
      panel(x, y, w, h, c, a = 1) { const e = (i, j, ch) => { if (vis(i, j)) { const k = j * cols + i; C[k] = { ch, f: a >= 1 ? c : mix(B[k], c, a) }; } }; s.fill(x, y + 1, w, h - 2, c, a); if (h < 2) return s; e(x, y, '▗'); e(x + w - 1, y, '▖'); e(x, y + h - 1, '▝'); e(x + w - 1, y + h - 1, '▘'); for (let i = x + 1; i < x + w - 1; i++) { e(i, y, '▄'); e(i, y + h - 1, '▀'); } return s; },
      // a panel on its way somewhere: x, y, w, and h can have fractions, and its edges move an eighth of a character at a time
      glide(x, y, w, h, c) { const x1 = x + w, y1 = y + h, X0 = Math.floor(x), X1 = Math.ceil(x1), Y0 = Math.floor(y), Y1 = Math.ceil(y1), E = ' ▁▂▃▄▅▆▇', W = ' ▏▎▍▌▋▊▉'; for (let j = Y0; j < Y1; j++) for (let i = X0; i < X1; i++) { if (!vis(i, j)) continue; const k = j * cols + i, g = B[k], l = Math.max(x - i, 0), r = Math.min(x1 - i, 1), t = Math.max(y - j, 0), b = Math.min(y1 - j, 1), fx = l > 0 || r < 1, fy = t > 0 || b < 1; if (!fx && !fy) { B[k] = c; C[k] = null; continue; } if (fx && fy) continue; const n = near((t > 0 ? 1 - t : b < 1 ? 1 - b : l > 0 ? l : r) * 8), set = t > 0 || b < 1 ? E : W, own = t > 0 || r < 1; if (n < 1 || n > 7) { const full = own ? n > 7 : n < 1; if (full) { B[k] = c; C[k] = null; } continue; } C[k] = own ? { ch: set[n], f: c } : { ch: set[n], f: g, k: c }; } return s; },
      text(x, y, str, c = T.ink, o = {}) { let l = [...String(str)]; if (o.max !== undefined && l.length > o.max) l = o.max > 1 ? [...l.slice(0, o.max - 1), '…'] : l.slice(0, Math.max(0, o.max)); const a = o.a === undefined ? 1 : clamp(o.a); if (a < .03) return x + l.length; l.forEach((ch, i) => { const X = x + i; if (!vis(X, y)) return; const k = y * cols + X; if (o.bg) { B[k] = mix(B[k], o.bg, a); C[k] = null; } if (ch !== ' ') C[k] = { ch, f: a < 1 ? mix(B[k], c, a) : c, b: o.b, u: o.u }; }); return x + l.length; },
      right(x, y, str, c, o) { const n = [...String(str)].length; s.text(x - n, y, str, c, o); return x - n; }, mid(x, y, str, c, o) { return s.text(near(x - [...String(str)].length / 2), y, str, c, o); },
      // [[text, color, options], ...] one after the other
      say(x, y, parts) { for (const [t, c, o] of parts) x = s.text(x, y, t, c, o); return x; },
      // dots, two across and four down in a character. fn(i, j) gives a color or null. A fourth number says which color wins in its character
      dots(x, y, w, h, fn, a = 1) { for (let r = 0; r < h; r++) for (let q = 0; q < w; q++) { if (!vis(x + q, y + r)) continue; let m = 0, n = 0, top = -1e9, c = [0, 0, 0]; for (let i = 0; i < 2; i++) for (let j = 0; j < 4; j++) { const d = fn(q * 2 + i, r * 4 + j); if (!d) continue; m |= BITS[i][j]; const o = d[3] || 0; if (o > top) { top = o; n = 0; c = [0, 0, 0]; } if (o === top) { n++; c = [c[0] + d[0], c[1] + d[1], c[2] + d[2]]; } } if (m) { const k = (y + r) * cols + x + q; C[k] = { ch: String.fromCharCode(0x2800 + m), f: mix(B[k], c.map(v => v / n), a) }; } } return s; },
      // square pixels, one across and two down in a character
      px(x, y, w, h, fn) { for (let r = 0; r < h; r += 2) for (let q = 0; q < w; q++) { const X = x + q, Y = y + (r >> 1); if (!vis(X, Y)) continue; const k = Y * cols + X, g = B[k], t = fn(q, r), b = r + 1 < h ? fn(q, r + 1) : null, A = t && mix(g, t, t[3] === undefined ? 1 : t[3]), D = b && mix(g, b, b[3] === undefined ? 1 : b[3]); if (A && D) C[k] = { ch: '▀', f: A, k: D }; else if (A || D) C[k] = { ch: A ? '▀' : '▄', f: A || D }; } return s; },
      // a thin bar that grows smoothly
      bar(x, y, w, p, c, under = T.line) { const n = clamp(p) * w; for (let i = 0; i < w; i++) if (vis(x + i, y)) C[y * cols + x + i] = { ch: '━', f: mix(under, c, clamp(n - i)) }; return s; },
      // a line of numbers as dots, with a soft fill under it
      spark(x, y, w, h, list, c, { lo = 0, hi = Math.max(1, ...list), fill = .22 } = {}) { const W = w * 2, H = h * 4, top = i => { const v = list[Math.min(list.length - 1, Math.floor(i / W * list.length))] || 0; return near((H - 1) * (1 - clamp((v - lo) / (hi - lo)))); }; if (fill) for (let q = 0; q < w; q++) { const t = Math.min(top(q * 2), top(q * 2 + 1)); for (let r = Math.floor(t / 4); r < h; r++) s.fill(x + q, y + r, 1, 1, c, fill * (1 - r / h * .55)); } return s.dots(x, y, w, h, (i, j) => { const t = top(i), b = i ? top(i - 1) : t; return j === t || (j > Math.min(t, b) && j < Math.max(t, b)) ? c : null; }); },
      lines({ color = true } = {}) { const L = [], co = color === 256 ? c256 : code; for (let y = 0; y < rows; y++) { let o = '', f = ''; for (let x = 0; x < cols; x++) { const k = y * cols + x, c = C[k], g = (c && c.k) || B[k], want = color ? [c && c.b ? 1 : null, c && c.u ? 4 : null, c ? `38;${co(c.f)}` : null, g === T.bg ? null : `48;${co(g)}`].filter(Boolean).join(';') : ''; if (want !== f) { o += want ? `\x1b[0;${want}m` : '\x1b[0m'; f = want; } o += c ? c.ch : ' '; } L.push(f ? o + '\x1b[0m' : o); } return L; } };
    return s;
  }
  // draw(t, { cols, rows, T }) gives a sheet. on(event, end) gets the mouse and the keys; end(code) leaves
  async function uiRun(name, { cols = 56, rows = 24, draw, step = null, on = null, fps = 60, last = null }) {
    const { touchStage, touchOk } = require('./touch.js'), { colorMode } = require('./strip.js'); if (!touchOk(name, cols)) return 1; if ((process.stdout.rows || 24) < rows) { console.error(`cli-kit ${name} needs a window at least ${rows} lines tall.`); return 1; }
    const size = () => ({ cols: process.stdout.columns || 80, rows: (process.stdout.rows || 24) - 1 }), first = size(), st = await touchStage({ rows: first.rows, colors: true, alt: true }), T = uiTheme(st.base ? st.base.bg : DARK.bg), o = { color: colorMode() }, t0 = Date.now(); let was = t0, old = '';
    return new Promise(done => { let over = false; const end = (code = 0) => { if (over) return; over = true; clearInterval(timer); st.close([]); if (last) { const l = last(T); if (l) process.stdout.write(l + '\n'); } done(code); };
      st.on(e => { if (e.t === 'key' && e.k === 'int') return end(130); if (on) on(e, end); });
      const timer = setInterval(() => { const now = Date.now(), dt = Math.min(.05, (now - was) / 1000), t = (now - t0) / 1000; was = now; if (step) step(dt, t, end); if (over) return; const l = draw(t, { ...first, T }).lines(o), key = l.join('\n'); if (key !== old) { old = key; st.draw(l); } }, 1000 / fps); });
  }
  module.exports = { ui, uiTheme, uiRun, uiPen: { mix, clamp, ease, out, near, spring } };
})();
