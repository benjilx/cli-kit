#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Toss it in the bin: delete a file by crumpling it into a paper ball and shooting it at a bin. Make the shot and it goes to the Trash. Miss and it stays.
//   cli-kit toss notes-old.txt     the sheet crumples, a power bar sweeps, and space shoots. q keeps the file
//   cli-kit toss a.txt b.txt       one shot each
//   cli-kit toss --undo            puts the last one back where it was
// Nothing is ever deleted for good: a make moves the file to the Trash, in one step.
// The pieces, as plain functions that only make text. The picture is drawn in braille dots, two across and four down per character.
//   tossScene({ cols, rows, bin, crumple, ball, spin, color })   the bin, the floor, and the sheet or the ball, as lines of text
//   tossShot(power, bin, cols, rows)                             { path, result }: where the ball goes for a power from 0 to 1, and 'in', 'rim', 'short', or 'long'
//   tossZone(bin, cols, rows)                                    [from, to]: the powers that go in
//   tossBar(power, zone, { width, color })                       the power bar, with the part that goes in marked
//   tossFrame({ name, size, bin, phase, tick, power, path, result, streak, color })   the whole screen for one moment
//   tossCheck(target)                                            { ok, why, path }: is it safe to take this? It only reads
(function () {
  'use strict';
  const fs = require('fs'), os = require('os'), path = require('path');
  const BIT = [[1, 2, 4, 64], [8, 16, 32, 128]], COLS = 50, ROWS = 10, SHEET = 15, CRUMPLE = 18;
  const JIT = [0.2, -0.3, 0.35, -0.1, 0.3, -0.35, 0.15, -0.2, 0.35, -0.3];
  const EDGE = [[-6, -8], [0, -8], [6, -8], [6, -3], [6, 3], [6, 8], [0, 8], [-6, 8], [-6, 3], [-6, -3]];
  const GAP = [[[1, 0], [-1, -1]], [[-1, 1], [0, 0]], [[0, -1], [1, 1]], [[1, -1], [-1, 1]]];
  const MISS = { rim: 'off the rim', short: 'short', long: 'too long' };
  // the hand the ball leaves from, the bin's rim, and the floor, in dots
  const geo = (cols, rows) => { const W = cols * 2, H = rows * 4, F = H - 1; return { W, H, F, hx: 10, hy: F - 16, rim: F - 13 }; };
  const near = v => Math.floor(v + 0.5);

  function tossScene({ cols = COLS, rows = ROWS, bin = 70, crumple = null, ball = null, spin = 0, color = false } = {}) {
    const { W, H, F, hx, hy, rim } = geo(cols, rows), back = new Array(cols * rows).fill(0), front = new Array(cols * rows).fill(0);
    let cells = back;
    const dot = (x, y) => { x = near(x); y = near(y); if (x >= 0 && y >= 0 && x < W && y < H) cells[(y >> 2) * cols + (x >> 1)] |= BIT[x & 1][y & 3]; };
    const line = (x0, y0, x1, y1) => { const n = Math.max(1, Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)))); for (let i = 0; i <= n; i++) dot(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n); };
    // the paper ball: a small round of dots with two missing, so it reads as crumpled and turns as it flies
    const blob = (cx, cy, s) => { const g = GAP[s % 4]; for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) if (dx * dx + dy * dy <= 7 && !(dx === g[0][0] && dy === g[0][1]) && !(dx === g[1][0] && dy === g[1][1])) dot(cx + dx, cy + dy); };
    line(0, F, W - 1, F);
    line(bin - 9, rim, bin - 7, F - 1); line(bin + 9, rim, bin + 7, F - 1); line(bin - 10, rim, bin - 9, rim); line(bin + 9, rim, bin + 10, rim);
    cells = front;
    if (crumple !== null) {
      const t = Math.max(0, Math.min(1, crumple));
      if (t >= 1) blob(hx, hy, spin);
      else {
        // ten points around the sheet's edge, each pulled in toward a small, uneven ball
        const pts = EDGE.map(([ex, ey], i) => { const a = Math.atan2(ey, ex), r = 3 * (1 + JIT[i]); return [hx + ex + (Math.cos(a) * r - ex) * t, hy + ey + (Math.sin(a) * r - ey) * t]; });
        pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length]; line(p[0], p[1], q[0], q[1]); });
        if (t < 0.3) for (const dy of [-4, -1, 2]) line(hx - 3, hy + dy, hx + (dy === 2 ? 1 : 3), hy + dy);
      }
    }
    if (ball) blob(ball[0], ball[1], spin);
    return Array.from({ length: rows }, (_, r) => {
      let s = '', faint = false;
      for (let c = 0; c < cols; c++) { const f = front[r * cols + c], b = back[r * cols + c], want = color && !f && b > 0;
        if (want !== faint) { s += want ? '\x1b[2m' : '\x1b[22m'; faint = want; }
        s += f | b ? String.fromCharCode(0x2800 + (f | b)) : ' '; }
      return s + (faint ? '\x1b[22m' : '');
    });
  }

  // one shot, thirty steps a second: up from the hand, down under gravity, off the rim, the walls, and the floor
  function tossShot(power, bin = 70, cols = COLS, rows = ROWS) {
    const { W, F, hx, hy, rim } = geo(cols, rows), speed = 2.3 + Math.max(0, Math.min(1, power)) * 1.5, out = [];
    let x = hx, y = hy, vx = speed * 0.7071, vy = -speed * 0.7071, inside = false, rimHit = false, result = '';
    for (let i = 0; i < 400 && !result; i++) {
      const px = x, py = y; vy += 0.16; x += vx; y += vy;
      if (!inside && vy > 0 && py < rim && y >= rim) { const xc = px + (x - px) * (rim - py) / (y - py), d = Math.abs(xc - bin);
        if (d < 7.4) inside = true; else if (d <= 10) { rimHit = true; x = xc; y = rim - 0.5; vy = -vy * 0.45; vx = (xc < bin ? -1 : 1) * Math.max(0.8, Math.abs(vx) * 0.5); } }
      if (inside) { if (Math.abs(x - bin) > 4.5) { x = bin + (x < bin ? -4.5 : 4.5); vx = -vx * 0.3; } if (y >= F - 4) { y = F - 4; if (Math.abs(vy) < 0.9) result = 'in'; vy = -vy * 0.3; vx *= 0.5; } }
      else {
        if (y > rim && Math.abs(x - bin) < 10 && Math.abs(px - bin) >= 10) { x = bin + (px < bin ? -10 : 10); vx = -vx * 0.4; }
        if (y >= F - 3) { y = F - 3; if (Math.abs(vy) < 0.9) result = rimHit ? 'rim' : x < bin ? 'short' : 'long'; vy = -vy * 0.4; vx *= 0.6; }
        if (x > W + 6 || x < -6) result = rimHit ? 'rim' : 'long';
      }
      out.push([near(x * 100) / 100, near(y * 100) / 100]);
    }
    return { path: out, result: result || 'long' };
  }
  function tossZone(bin = 70, cols = COLS, rows = ROWS) {
    let from = -1, to = -1;
    for (let i = 0; i <= 200; i++) { const ok = tossShot(i / 200, bin, cols, rows).result === 'in'; if (ok && from < 0) from = i; if (ok) to = i; if (!ok && from >= 0) break; }
    return from < 0 ? [0, 0] : [from / 200, to / 200];
  }
  // a cell is marked only when stopping the bar on it is a sure make
  function tossBar(power, zone = [0, 0], { width = COLS, color = false } = {}) {
    const fill = near(Math.max(0, Math.min(1, power)) * width); let s = '';
    for (let i = 0; i < width; i++) { const hot = (i + 0.5) / width >= zone[0] && (i + 1.5) / width <= zone[1], ch = i < fill ? '█' : hot ? '▒' : '░'; s += !color ? ch : hot ? `\x1b[32m${ch}\x1b[39m` : i < fill ? ch : `\x1b[2m${ch}\x1b[22m`; }
    return s;
  }
  const sweep = seconds => { const p = (seconds / 2.4) % 1; return p < 0.5 ? p * 2 : 2 - p * 2; };

  function tossFrame({ name = 'notes.txt', size = '', cols = COLS, rows = ROWS, bin = 70, zone = null, phase = 'aim', tick = 0, power = 0, path: flown = [], result = '', streak = 0, color = false } = {}) {
    const z = zone || tossZone(bin, cols, rows), c = (s, code, off) => (color ? `\x1b[${code}m${s}\x1b[${off}m` : s), dim = s => c(s, 2, 22), last = flown.length ? flown[flown.length - 1] : null;
    const scene = tossScene({ cols, rows, bin, color, spin: phase === 'fly' ? Math.floor(tick / 3) : 0,
      crumple: phase === 'sheet' ? 0 : phase === 'crumple' ? Math.min(1, tick / CRUMPLE) : phase === 'aim' || phase === 'kept' ? 1 : null,
      ball: phase === 'fly' ? flown[Math.min(tick, flown.length - 1)] || null : phase === 'missed' || phase === 'made' ? last : null });
    const foot = phase === 'made' ? ` ${c('✔', 32, 39)} ${name} is in the Trash${streak > 1 ? `, ${streak} in a row` : ''}` : phase === 'kept' ? ` ${name} stays` : phase === 'missed' ? ` ${c('✘', 31, 39)} ${MISS[result] || 'missed'}   ${dim('space again   q keeps it')}` : phase === 'aim' ? ' ' + dim('space shoots   q keeps it') : '';
    return [' ' + c(name, 1, 22) + (size ? '  ' + dim(size) : ''), ...scene.map(l => ' ' + l), '', ' ' + tossBar(phase === 'sheet' || phase === 'crumple' ? 0 : power, z, { width: cols, color }), foot];
  }

  function tossCheck(target, cwd = process.cwd()) {
    const no = why => ({ ok: false, why, path: null }), full = path.resolve(cwd, target); let st, real, here, home;
    try { st = fs.lstatSync(full); } catch (e) { return no(`there is nothing called ${target} here`); }
    if (st.isSymbolicLink()) return no(`${target} is a link to somewhere else, so it is left alone`);
    try { real = fs.realpathSync(full); here = fs.realpathSync(cwd); home = fs.realpathSync(os.homedir()); } catch (e) { return no('cannot read the folder you are in'); }
    if (real === home || home.startsWith(real + path.sep) || path.dirname(real) === real) return no('that holds your home folder');
    if (real === here || here.startsWith(real + path.sep)) return no('you are inside it');
    if (real.split(path.sep).includes('.git')) return no('.git is the history of the project, so it is left alone');
    return { ok: true, why: '', path: real };
  }
  const amount = b => { const u = ['KB', 'MB', 'GB', 'TB']; if (b < 1000) return b + ' B'; let v = b / 1000, i = 0; while (v >= 1000 && i < 3) { v /= 1000; i++; } return (v < 10 ? v.toFixed(1) : String(Math.round(v))) + ' ' + u[i]; };
  const stateFile = () => path.join(process.env.XDG_STATE_HOME || path.join(os.homedir(), '.local', 'state'), 'cli-kit-toss');
  const streakNow = () => { try { return JSON.parse(fs.readFileSync(stateFile(), 'utf8')).streak || 0; } catch (e) { return 0; } };
  const keep = n => { try { fs.mkdirSync(path.dirname(stateFile()), { recursive: true }); fs.writeFileSync(stateFile(), JSON.stringify({ streak: n })); } catch (e) {} };

  // one file: the sheet crumples, you shoot until it goes in or you press q. Gives back true when it went to the Trash
  function tossRun(target, { ui = process.stdout, input = process.stdin } = {}) {
    return new Promise(done => {
      const burn = require('./burn.js'), ok = tossCheck(target), name = path.basename(target.replace(/[\\/]+$/, '')) || target;
      if (!ok.ok) { ui.write(`Nothing was touched: ${ok.why}.\n`); return done(false); }
      const cols = Math.min(COLS, (ui.columns || 80) - 2), rows = ROWS, W = cols * 2, lo = Math.max(58, Math.floor(W * 0.6)), bin = lo + Math.floor(Math.random() * (Math.max(lo, W - 12) - lo + 1));
      let size = ''; try { size = amount(fs.statSync(ok.path).isDirectory() ? burn.weigh(ok.path).bytes : fs.statSync(ok.path).size); } catch (e) {}
      const st = { name, size, cols, rows, bin, zone: tossZone(bin, cols, rows), phase: 'sheet', tick: 0, power: 0, path: [], result: '', streak: 0, color: !process.env.NO_COLOR };
      let up = 0, t0 = 0, why = '';
      const draw = () => { const lines = tossFrame(st); if (why) lines[lines.length - 1] = ` Nothing was touched: ${why}.`; ui.write((up ? `\x1b[${up}A\r` : '') + lines.map(l => l + '\x1b[K\n').join('')); up = lines.length; };
      const end = went => { clearInterval(timer); input.off('data', onKey); input.setRawMode(false); input.pause(); draw(); ui.write('\x1b[?25h'); done(went); };
      const land = () => {
        if (st.result !== 'in') { keep(0); st.phase = 'missed'; return draw(); }
        const again = tossCheck(target);
        if (!again.ok || again.path !== ok.path) { why = again.why || 'it changed while the ball was in the air'; return end(false); }
        try { const to = burn.trash(ok.path); try { fs.mkdirSync(path.dirname(stateFile()), { recursive: true }); fs.writeFileSync(path.join(path.dirname(stateFile()), 'cli-kit-burn'), JSON.stringify({ from: ok.path, to, when: new Date().toISOString() })); } catch (e) {} }
        catch (e) { why = e.message; return end(false); }
        st.streak = streakNow() + 1; keep(st.streak); st.phase = 'made'; end(true);
      };
      const onKey = d => { const k = String(d);
        if (k === '\x03' || k === 'q' || k === 'Q' || k === '\x1b') { if (st.phase === 'fly') return; st.phase = 'kept'; return end(false); }
        if (k !== ' ' && k !== '\r') return;
        if (st.phase === 'aim') { st.power = sweep((Date.now() - t0) / 1000); Object.assign(st, tossShot(st.power, bin, cols, rows)); st.phase = 'fly'; st.tick = 0; }
        else if (st.phase === 'missed') { st.phase = 'aim'; st.path = []; st.result = ''; t0 = Date.now(); } };
      ui.write('\x1b[?25l'); input.setRawMode(true); input.resume(); input.on('data', onKey);
      const timer = setInterval(() => { st.tick++;
        if (st.phase === 'sheet' && st.tick >= SHEET) { st.phase = 'crumple'; st.tick = 0; }
        else if (st.phase === 'crumple' && st.tick >= CRUMPLE) { st.phase = 'aim'; t0 = Date.now(); }
        else if (st.phase === 'fly' && st.tick >= st.path.length - 1) return land();
        if (st.phase === 'aim') st.power = sweep((Date.now() - t0) / 1000);
        if (st.phase !== 'missed') draw(); }, 1000 / 30);
      draw();
    });
  }

  async function main(args = process.argv.slice(2)) {
    if (args[0] === '--help' || args[0] === '-h') { console.log('Toss it in the bin: delete a file by crumpling it into a paper ball and shooting it at a bin.\n\n  cli-kit toss notes-old.txt     a power bar sweeps, and space shoots. Make it and the file goes to the Trash. q keeps it\n  cli-kit toss --undo            puts the last one back where it was\n\nNothing is deleted for good, and a miss leaves the file where it is.'); return 0; }
    if (args.includes('--undo')) { const r = require('./burn.js').undo(); console.log(r.ok ? `✔ ${path.basename(r.from)} is back` : `Nothing was moved: ${r.why}.`); return r.ok ? 0 : 1; }
    const files = args.filter(a => !a.startsWith('-'));
    if (!files.length) { console.log('Say what to toss:\n\n  cli-kit toss notes-old.txt'); return 0; }
    for (const f of files) { const ok = tossCheck(f); if (!ok.ok) { console.error(`Nothing was touched: ${ok.why}.`); return 1; } }
    if (!process.stdout.isTTY || !process.stdin.isTTY || !process.stdin.setRawMode) { console.error('cli-kit toss is a game, so it needs a terminal. Nothing was touched.'); return 1; }
    if ((process.stdout.columns || 80) < 38) { console.error('cli-kit toss needs a window at least 38 columns wide. Nothing was touched.'); return 1; }
    let all = true; for (const f of files) { if (!await tossRun(f)) all = false; }
    return all ? 0 : 1;
  }

  module.exports = { tossScene, tossShot, tossZone, tossBar, tossFrame, tossCheck, tossRun, main };
  if (require.main === module) main().then(code => process.exit(code || 0));
})();
