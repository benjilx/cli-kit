#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// rm -rf with a fuse, and without the danger. A fuse burns back along every line of the folder, then it goes:
// to the Trash, never deleted, so you can put it back.
// Use it:    cli-kit burn node_modules      shows the size, asks first, burns, then moves it to the Trash
//            cli-kit burn --yes dist        does not ask
//            cli-kit burn --undo            puts the last one back where it was
//            cli-kit burn --demo            only the fuse, on a made-up folder; nothing is touched
// In code:   const { check, trash } = require('./burn.js'); check('dist')   → { ok, why, path }
// Only text: const { burn } = require('./burn.js'); const lines = burn({ rows, t: 1.4 })
//
// What keeps it safe:
//   1. Nothing is deleted. The folder is moved to the Trash in one step, and only after the fuse has burned all the way.
//   2. Control-C at any moment before that puts the fuse out, and nothing has been touched.
//   3. It only takes things inside the folder you are in. Never that folder itself, never your home folder, never a link,
//      never .git, never a folder that is a project of its own, and it will not run from your home folder or the top of the disk.
//   4. It asks first and shows the size. If nobody can answer (a script), it stops unless --yes is given.
(function () {
  const fs = require('fs'), path = require('path'), os = require('os');
  const W = 40, PER = .3, START = .5, BOOM = 1.3, SPARK = ['*', '+', 'x'];
  const hash = (a, b = 0) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
  const size = n => n >= 1e9 ? (n / 1e9).toFixed(1) + ' GB' : n >= 1e6 ? Math.round(n / 1e6) + ' MB' : n >= 1e3 ? Math.round(n / 1e3) + ' KB' : n + ' B';
  const count = n => String(n).replace(/\B(?=(\d{3})+$)/g, ',');

  // is it safe to take this? gives { ok, why, path }
  function check(target, cwd = process.cwd()) {
    const no = why => ({ ok: false, why, path: null });
    let here, st, real;
    try { here = fs.realpathSync(cwd); } catch (e) { return no('cannot read the folder you are in'); }
    const home = (() => { try { return fs.realpathSync(os.homedir()); } catch (e) { return os.homedir(); } })();
    if (here === home || here === path.parse(here).root) return no('go into a project folder first: this will not run from your home folder or the top of the disk');
    try { st = fs.lstatSync(target); } catch (e) { return no(`there is nothing called ${target} here`); }
    if (st.isSymbolicLink()) return no(`${target} is a link to somewhere else, so it is left alone`);
    try { real = fs.realpathSync(target); } catch (e) { return no(`cannot read ${target}`); }
    if (real === here) return no('that is the folder you are in');
    if (!real.startsWith(here + path.sep)) return no(`${target} is outside the folder you are in`);
    if (real === home || home.startsWith(real + path.sep)) return no('that holds your home folder');
    if (real.split(path.sep).includes('.git')) return no('.git is the history of the project, so it is left alone');
    if (st.isDirectory() && fs.existsSync(path.join(real, '.git'))) return no(`${target} is a project of its own (it has its own history), so it is left alone`);
    return { ok: true, why: '', path: real };
  }

  // how big it is, without following links: { bytes, items }
  function weigh(p) {
    let bytes = 0, items = 0; const todo = [p];
    while (todo.length) { const q = todo.pop(); let st; try { st = fs.lstatSync(q); } catch (e) { continue; } items++; bytes += st.size; if (st.isDirectory()) { try { for (const n of fs.readdirSync(q)) todo.push(path.join(q, n)); } catch (e) {} } }
    return { bytes, items: items - 1 };
  }
  // the rows of the picture: what is inside, biggest first, at most `most` rows
  function rowsOf(p, most = 12) {
    let names = []; try { if (fs.lstatSync(p).isDirectory()) names = fs.readdirSync(p); } catch (e) {}
    const all = names.map(n => ({ name: n, bytes: weigh(path.join(p, n)).bytes })).sort((a, b) => b.bytes - a.bytes);
    if (all.length <= most) return all;
    const rest = all.slice(most - 1);
    return [...all.slice(0, most - 1), { name: `and ${count(rest.length)} more`, bytes: rest.reduce((a, r) => a + r.bytes, 0) }];
  }
  const line = (r, last) => { const sz = size(r.bytes), name = r.name.length > W - 8 - sz.length ? r.name.slice(0, W - 9 - sz.length) + '…' : r.name; return (last ? '╰─ ' : '├─ ') + name + ' ' + '─'.repeat(Math.max(1, W - 5 - name.length - sz.length)) + ' ' + sz; };

  // the picture as lines of text. rows = [{ name, bytes }], t = seconds since the fuse was lit (below zero: not lit yet).
  function burn({ rows = [], name = 'node_modules', t = -1, color = true } = {}) {
    const n = rows.length, end = START + n * PER, total = rows.reduce((a, r) => a + r.bytes, 0), k = (t - START) / PER, cur = Math.floor(k), f = Math.floor(Math.max(0, t) * 30);
    const c = (s, code) => (color && s.trim() ? `\x1b[${code}m${s}\x1b[0m` : s), dim = s => c(s, 2), out = [];
    if (t >= end) {
      const b = t - end, H = n + 2, grid = Array.from({ length: H }, () => Array(W + 1).fill(' '));
      if (b < BOOM - .2) for (let i = 0; i < 70; i++) { const a = hash(i, 1) * Math.PI * 2, v = .3 + hash(i, 2) * .7, d = v * (1 - Math.exp(-b * 4.2)), x = Math.round(W / 2 + Math.cos(a) * d * 22), y = Math.round(H / 2 + Math.sin(a) * d * H * .55); if (x >= 0 && x <= W && y >= 0 && y < H && hash(i, 3) >= b * .9 - .1) grid[y][x] = b < .16 ? '█' : b < .36 ? '●' : b < .66 ? '*' : '·'; }
      if (b > .35 && b < BOOM) [...'* boom *'].forEach((ch, i) => { grid[Math.floor(H / 2)][W / 2 - 4 + i] = ch; });
      return grid.map((row, y) => { const s = row.join('').replace(/\s+$/, ''); return y === Math.floor(H / 2) && b > .35 ? s : c(s, b < .36 ? 33 : 31); });
    }
    out.push(name + '/');
    let freed = 0;
    for (let i = 0; i < n; i++) {
      const o = n - 1 - i;                                    // the order it burns in: the bottom row first
      if (t >= START && o < cur) { freed += rows[i].bytes; const age = k - o - 1; let ash = ''; for (let x = 0; x < W; x++) ash += age < 2.4 && hash(x, i * 3 + (f >> 2)) > .86 + age * .05 ? (age < 1 ? '·' : '.') : ' '; out.push(dim(ash.replace(/\s+$/, ''))); continue; }
      const s = line(rows[i], i === n - 1), back = o % 2 === 0, u = o === cur && t >= START ? k - o : 0, head = Math.floor(u * W), nameEnd = 3 + [...s.slice(3)].findIndex((ch, j, a) => ch === ' ' && a[j + 1] === '─');
      if (u > 0) freed += Math.round(rows[i].bytes * u);
      let text = '';
      [...s].forEach((ch, x) => { const q = back ? W - 1 - x : x; if (u > 0 && q < head) { const far = head - q; text += far === 0 ? '' : far < 3 && hash(far, f) > .35 ? c('•', 33) : far < 5 && hash(far, f) > .35 ? c('·', 31) : ' '; return; } if (u > 0 && q === head) { text += c(SPARK[(f >> 1) % 3], '1;33'); return; } text += ch === '─' || ch === '├' || ch === '╰' ? dim(ch) : x >= 3 && x < nameEnd ? ch : dim(ch); });
      out.push(text);
    }
    out.push(''); out.push((t >= START ? size(freed) : size(total)) + dim(t >= START ? ' burned' : ` in ${name}`));
    return out;
  }

  // moves it to the Trash and gives back where it went. It is one rename, so it either moved whole or not at all.
  function trash(real) {
    const uid = typeof process.getuid === 'function' ? process.getuid() : 0, base = path.basename(real), d = new Date(), stamp = [d.getHours(), d.getMinutes(), d.getSeconds()].map(v => String(v).padStart(2, '0')).join('.');
    const into = dir => { fs.mkdirSync(dir, { recursive: true }); let to = path.join(dir, base); if (fs.existsSync(to)) to = path.join(dir, `${base} ${stamp}`); fs.renameSync(real, to); return to; };
    if (process.platform === 'darwin') {
      const vol = real.startsWith('/Volumes/') ? real.split(path.sep).slice(0, 3).join(path.sep) : null;
      for (const dir of [vol && path.join(vol, '.Trashes', String(uid)), path.join(os.homedir(), '.Trash')].filter(Boolean)) { try { return into(dir); } catch (e) {} }
      throw new Error('could not reach the Trash');
    }
    if (process.platform === 'win32') throw new Error('not on Windows yet');
    const root = path.join(process.env.XDG_DATA_HOME || path.join(os.homedir(), '.local', 'share'), 'Trash'), to = into(path.join(root, 'files'));
    try { fs.mkdirSync(path.join(root, 'info'), { recursive: true }); fs.writeFileSync(path.join(root, 'info', path.basename(to) + '.trashinfo'), `[Trash Info]\nPath=${encodeURI(real)}\nDeletionDate=${new Date(d - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 19)}\n`); } catch (e) {}
    return to;
  }
  const noteFile = () => path.join(process.env.XDG_STATE_HOME || path.join(os.homedir(), '.local', 'state'), 'cli-kit-burn');
  function undo() {
    let last; try { last = JSON.parse(fs.readFileSync(noteFile(), 'utf8')); } catch (e) { return { ok: false, why: 'nothing to put back' }; }
    if (!fs.existsSync(last.to)) return { ok: false, why: `${path.basename(last.from)} is no longer in the Trash` };
    if (fs.existsSync(last.from)) return { ok: false, why: `there is a new ${path.basename(last.from)} in its place` };
    try { fs.renameSync(last.to, last.from); } catch (e) { return { ok: false, why: e.message }; }
    try { fs.unlinkSync(path.join(path.dirname(path.dirname(last.to)), 'info', path.basename(last.to) + '.trashinfo')); } catch (e) {}
    try { fs.unlinkSync(noteFile()); } catch (e) {}
    return { ok: true, from: last.from };
  }

  // plays the fuse. Gives back true if it burned all the way, false if Control-C put it out.
  function fuse(rows, name, out, { explode = true } = {}) {
    const color = !!out.isTTY && !process.env.NO_COLOR, end = START + rows.length * PER, t0 = Date.now(); let drawn = 0;
    const draw = t => { const lines = burn({ rows, name, t, color }); out.write((drawn ? `\x1b[${drawn}A` : '') + '\r\x1b[J' + lines.join('\n') + '\n'); drawn = lines.length; };
    const wipe = () => out.write((drawn ? `\x1b[${drawn}A` : '') + '\r\x1b[J\x1b[?25h');
    return {
      show: () => draw(-1), wipe,
      light: () => new Promise(done => { out.write('\x1b[?25l');
        const stop = () => { clearInterval(timer); process.off('SIGINT', stop); wipe(); done(false); };
        const timer = setInterval(() => { const t = (Date.now() - t0) / 1000; if (t >= end) { clearInterval(timer); process.off('SIGINT', stop); return done(true); } draw(t); }, 33);
        process.on('SIGINT', stop); }),
      boom: () => new Promise(done => { if (!explode) { wipe(); return done(); } const from = Date.now(), timer = setInterval(() => { const b = (Date.now() - from) / 1000; if (b >= BOOM) { clearInterval(timer); wipe(); return done(); } draw(end + b); }, 33); }),
    };
  }
  const ask = question => new Promise(done => { const rl = require('readline').createInterface({ input: process.stdin, output: process.stdout }); rl.on('SIGINT', () => { rl.close(); done(false); }); rl.question(question, a => { rl.close(); done(/^y(es)?$/i.test(a.trim())); }); });

  const DEMO = [['next', 142], ['swc', 96], ['typescript', 68], ['sharp', 52], ['date-fns', 38], ['tailwindcss', 31], ['esbuild', 29], ['zod', 14], ['eslint', 11], ['webpack', 9], ['react-dom', 7], ['and 5 more', 12]].map(([name, mb]) => ({ name, bytes: mb * 1e6 }));
  async function main(args = process.argv.slice(2)) {
    const out = process.stdout, yes = args.includes('--yes') || args.includes('-y'), targets = args.filter(a => a[0] !== '-');
    if (args.includes('--undo')) { const r = undo(); console.log(r.ok ? `✔ ${path.basename(r.from)} is back` : `Nothing was moved: ${r.why}.`); return r.ok ? 0 : 1; }
    if (args.includes('--demo')) { if (!out.isTTY) { console.log(burn({ rows: DEMO, t: 1.4, color: false }).join('\n')); return 0; } const f = fuse(DEMO, 'node_modules', out); if (await f.light()) { await f.boom(); console.log(`✔ ${size(DEMO.reduce((a, r) => a + r.bytes, 0))} back (a sample: nothing was touched)`); } else console.log('Put out.'); return 0; }
    if (targets.length !== 1) { console.error('Usage: cli-kit burn node_modules     moves it to the Trash, after a fuse\n       cli-kit burn --yes dist        does not ask first\n       cli-kit burn --undo            puts the last one back\n       cli-kit burn --demo            only the fuse, nothing is touched'); return 1; }
    const target = targets[0], ok = check(target), name = path.basename(path.resolve(target));
    if (!ok.ok) { console.error(`Nothing was touched: ${ok.why}.`); return 1; }
    const all = weigh(ok.path), rows = rowsOf(ok.path), list = rows.length ? rows : [{ name, bytes: all.bytes }];
    if (!out.isTTY) { if (!yes) { console.error('Nothing was touched: there is nobody to ask, so add --yes.'); return 1; } }
    const f = fuse(list, name, out);
    if (out.isTTY) f.show();
    if (!yes) {
      if (!process.stdin.isTTY) { console.error('Nothing was touched: there is nobody to ask, so add --yes.'); return 1; }
      if (!await ask(`Burn ${name}? ${size(all.bytes)}, ${count(all.items)} ${all.items === 1 ? 'item' : 'items'}. It goes to the Trash. [y/N] `)) { console.log('Nothing was touched.'); return 0; }
      out.write('\x1b[1A\r\x1b[2K');
    }
    if (out.isTTY && !await f.light()) { console.log('\r\x1b[2KPut out. Nothing was touched.'); return 130; }
    // only now, with the fuse burned all the way, is anything moved. The check is run again in case something changed meanwhile.
    const again = check(target); let to;
    if (!again.ok || again.path !== ok.path) { if (out.isTTY) f.wipe(); console.error(`Nothing was touched: ${again.why || 'it changed while the fuse burned'}.`); return 1; }
    try { to = trash(ok.path); } catch (e) { if (out.isTTY) f.wipe(); console.error(`Nothing was touched: ${e.message}.`); return 1; }
    try { fs.mkdirSync(path.dirname(noteFile()), { recursive: true }); fs.writeFileSync(noteFile(), JSON.stringify({ from: ok.path, to, when: new Date().toISOString() })); } catch (e) {}
    if (out.isTTY) await f.boom();
    console.log(`✔ ${name} is in the Trash  ·  ${size(all.bytes)}  ·  put it back: cli-kit burn --undo`);
    return 0;
  }

  const api = { burn, check, weigh, trash, undo, main };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; if (require.main === module) main().then(code => process.exit(code || 0)); }
})();
