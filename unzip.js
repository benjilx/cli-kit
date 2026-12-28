#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Unzip, quite literally: the window is zipped shut, and the files are behind it. Pull the zip down to take them out.
//   cli-kit unzip photos.zip       pull with the mouse, or press space. They go in a new folder named after the zip, so nothing is written over
//   cli-kit unzip                  a sample
//   zipLines(pull, { open, cols, rows, text, bg, color })      the zipper. pull and open are 0 to 1: how far down it is, and how far the sides have fallen away
//   zipList(files, cols, rows)                                 the files behind it, as lines of text
(function () {
  'use strict';
  const { pixels, pixelLines, pixelBox: box, pixelMix: mix } = require('./pixels.js');
  const clamp = v => Math.max(0, Math.min(1, v)), TOP = 3.5, pullY = (pull, rows) => TOP + pull * (rows * 2 - TOP - 2);
  function zipLines(pull, { open = 0, cols = 43, rows = 18, text = [], bg = [40, 40, 40], color = true } = {}) {
    const g = pixels(cols, rows), c = cols / 2, H = rows * 2, Y = pullY(pull, rows) + open * open * 16, slide = open * open * (c + 6);
    // how far each side is from the middle at a height
    const gap = y => { const d = Math.max(0, Y - 1 - y); return d * d / (d + 9) * .8 * Math.min(1.25, 36 / H) + slide; };
    for (let py = 0; py < H; py++) { const w = gap(py + .5);
      g.paint(0, py, cols, py + 1, (x, y) => { const left = x < c, u = Math.abs(x - c) - w, tooth = (py >> 1) % 2 === (left ? 0 : 1), a = clamp(u + .5); let k = null;
        if (u > -2.1 && u < 1.6 && tooth) return [...(left ? [246, 205, 108] : [214, 164, 66]), clamp(u + 2.1) * 1];
        if (a <= 0) return null;
        const n = Math.floor(u), twill = (n + py) % 3 === 0 ? -9 : (n + py) % 3 === 1 ? 4 : 0, far = clamp(u / 20) * 16;
        k = u < 2.6 ? [30, 48, 88] : [62 + twill - far * .5, 98 + twill - far * .7, 162 + twill - far];
        if (((n === 5) || (n === 7)) && py % 4 < 3) k = [236, 150, 62];
        return [...k, a]; }); }
    // the slider and its tab
    const tab = Y + 7.5; g.paint(c - 6, Y - 5, c + 6, Y + 15, (x, y) => { const a = box(x, y, c, tab, 2.6, 5.4, 2), hole = box(x, y, c, tab + 2.6, 1, 1.5, .9); return a <= 0 ? null : [...mix(mix([255, 224, 140], [206, 152, 52], clamp((x - c + 2.6) / 5.2)), [96, 66, 20], hole), a]; });
    g.paint(c - 6, Y - 5, c + 6, Y + 5, (x, y) => { const a = box(x, y, c, Y, 4.4, 3, 1.6); return a <= 0 ? null : [...mix([120, 82, 22], mix([255, 236, 170], [212, 158, 58], clamp((y - Y + 2.4) / 4.8)), box(x, y, c, Y, 3.6, 2.3, 1.1)), a]; });
    return pixelLines(g, { color, bg, text });
  }
  const size = n => n < 1000 ? `${n} B` : n < 1e6 ? `${near1(n / 1e3)} KB` : n < 1e9 ? `${near1(n / 1e6)} MB` : `${near1(n / 1e9)} GB`, near1 = v => v >= 10 ? String(Math.floor(v + .5)) : (Math.floor(v * 10 + .5) / 10).toFixed(1);
  function zipList(files, cols = 43, rows = 18) {
    const room = rows - 4, wide = Math.min(cols - 6, 29), pad = ' '.repeat(Math.floor((cols - wide) / 2)), all = files.length <= room, few = all ? files : files.slice(0, room - 1), cut = (s, n) => s.length > n ? s.slice(0, n - 1) + '…' : s;
    const out = few.map(([name, n]) => { const s = size(n), m = cut(name, wide - s.length - 2); return pad + m + ' '.repeat(wide - m.length - s.length) + s; }); if (!all) out.push(`${pad}and ${files.length - few.length} more`);
    const top = Math.max(1, Math.floor((rows - out.length) / 2)); return [...new Array(top).fill(''), ...out];
  }
  const zipSample = () => [['beach.jpg', 4210000], ['cabin.jpg', 3870000], ['dinner.jpg', 2640000], ['ferry.jpg', 5120000], ['first-snow.mov', 84300000], ['garden.jpg', 3310000], ['harbor.jpg', 4760000], ['market.jpg', 2980000], ['pier.jpg', 3540000], ['porch.jpg', 2210000], ['sunset.jpg', 6030000], ['trip-notes.txt', 1840]];
  const zipNear = (pull, x, y, { cols = 43, rows = 18 } = {}) => Math.abs(x + .5 - cols / 2) <= 5 && y * 2 + 1 >= pullY(pull, rows) - 4 && y * 2 + 1 <= pullY(pull, rows) + 15;

  async function main(args = process.argv.slice(2)) {
    const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process'), out = process.stdout, many = n => `${n} file${n === 1 ? '' : 's'}`;
    if (args[0] === '--help' || args[0] === '-h') { console.log('Unzip, quite literally.\n\n  cli-kit unzip photos.zip      pull the zip down, or press space. The files go in a new folder named after it\n  cli-kit unzip                 a sample'); return 0; }
    let files = zipSample(), name = '', file = args[0];
    if (file) {
      if (!fs.existsSync(file)) { console.error(`There is no ${file} here.`); return 1; }
      const r = spawnSync('unzip', ['-l', file], { encoding: 'utf8', maxBuffer: 1 << 28 }); if (r.error) { console.error('cli-kit unzip needs the unzip command, and it is not installed.'); return 127; }
      if (r.status > 1 || r.status === null) { console.error(`${file} does not open as a zip file.`); return 1; }
      files = r.stdout.split('\n').map(l => /^\s*(\d+)\s+\S+\s+\d\d:\d\d\s+(.+)$/.exec(l)).filter(m => m && !m[2].endsWith('/') && !m[2].startsWith('__MACOSX/')).map(m => [m[2].replace(/[\x00-\x1f\x7f]/g, '?'), +m[1]]);
      name = path.basename(file).replace(/\.zip$/i, '') || 'files';
    }
    // a new folder every time, made on the spot, so nothing is ever written over
    const folder = () => { for (let n = 1; ; n++) { const d = n > 1 ? `${name} ${n}` : name; try { fs.mkdirSync(d); return d; } catch (e) { if (e.code !== 'EEXIST') throw e; } } };
    const no = (code, why) => [code, ` \x1b[31m✘\x1b[39m ${why}`];
    const take = () => {
      if (!file) return [0, ` \x1b[32m✔\x1b[39m ${many(files.length)}`];
      let dir; try { dir = folder(); } catch (e) { return no(1, `could not make a folder here (${e.code})`); }
      const r = spawnSync('unzip', ['-q', '-n', '-P', '', path.resolve(file), '-d', dir], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
      if (r.status === 0 || r.status === 1) return [0, ` \x1b[32m✔\x1b[39m ${many(files.length)} in ${dir}/`]; // 1 is done, with a warning
      try { fs.rmdirSync(dir); } catch {} // only goes if it is empty
      const why = (r.stderr || '').trim().split('\n')[0]; return no(1, r.status === 82 || /password/.test(why) ? 'it needs a password' : why.slice(0, 60) || 'unzip stopped');
    };
    if (!out.isTTY || !process.stdin.isTTY || (out.rows || 24) < 20 || (out.columns || 80) < 38) { const [code, line] = take(); console.log(line.replace(/\x1b\[\d+m/g, '').trim()); return code; }
    const { touchStage } = require('./touch.js'), { windowColor, colorMode } = require('./strip.js'), bg = await windowColor(), color = colorMode(), st = await touchStage({ rows: 20 }), cols = Math.min(43, st.cols), rows = 18, text = zipList(files, cols, rows), o = { cols, rows, text, bg, color };
    let pull = 0, want = 0, open = 0, off = null, auto = false, foot = ' \x1b[2mpull the zip down\x1b[22m', code = 0;
    return new Promise(done => {
      const end = lines => { clearInterval(timer); st.close(lines); done(code); };
      st.on(e => { if (open) return; const at = y => (y * 2 + 1 - TOP) / (rows * 2 - TOP - 2);
        if (e.t === 'down' && zipNear(pull, e.x, e.y, o)) off = pull - at(e.y); else if (e.t === 'drag' && off !== null) want = clamp(at(e.y) + off); else if (e.t === 'up') off = null;
        else if (e.t === 'key' && (e.k === 'space' || e.k === 'enter')) auto = true;
        else if (e.t === 'key' && ['q', 'esc', 'int'].includes(e.k)) { code = e.k === 'int' ? 130 : 0; end([...zipLines(pull, o), '', ' \x1b[2mleft zipped, nothing was taken out\x1b[22m']); } });
      const timer = setInterval(() => { if (auto) want = Math.min(1, want + 1 / 42); pull += (want - pull) * .42; if (!open && pull > .955) { open = .001; const r = take(); code = r[0]; foot = r[1]; }
        if (open) { open = Math.min(1, open + 1 / 20); pull = Math.min(1, pull + .01); } st.draw([...zipLines(pull, { ...o, open }), '', foot]); if (open >= 1) end([...text, ...new Array(rows - text.length).fill(''), '', foot]); }, 1000 / 30);
    });
  }
  module.exports = { zipLines, zipList, zipNear, zipSample, main };
  if (require.main === module) main().then(code => process.exit(code || 0));
})();
