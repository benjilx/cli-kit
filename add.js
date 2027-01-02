#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Takes one piece of the kit, with only the files it needs, and copies them into your project
//   npx github:benjilx/cli-kit add limits            into a folder named cli-kit
//   npx github:benjilx/cli-kit add limits src/ui     into a folder you pick
//   addFiles('limits')     the files a piece needs, its own first
(function () {
  'use strict';
  const fs = require('fs'), path = require('path');
  const INSIDE = ['add', 'cli', 'index', 'plop', 'sheet', 'strip', 'pixels', 'touch', 'ui']; // the kit's own parts. They come along when a piece needs them
  const pieces = () => fs.readdirSync(__dirname).filter(f => f.endsWith('.js')).map(f => f.slice(0, -3)).filter(n => !INSIDE.includes(n)).sort();
  function addFind(name) { // the file a name is in. One bar, spinner, or toy is in the file with the others
    if (pieces().includes(name)) return name; if (name === 'chart') return 'charts'; const { BARS, TQDM, ZOO, BLOOD } = require('./bars.js'), has = o => !!o && Object.hasOwn(o, name);
    return [BARS, TQDM, ZOO, BLOOD].some(has) || ['tqdm', 'zoo', 'blood'].includes(name) ? 'bars' : has(require('./toys.js').TOYS) ? 'toys' : has(require('./spinners.json')) ? 'spinners' : null;
  }
  function addFiles(name) {
    const start = addFind(name), out = []; if (!start) return null;
    const go = f => { if (out.includes(f) || !fs.existsSync(path.join(__dirname, f))) return; out.push(f); if (!f.endsWith('.js')) return; const code = fs.readFileSync(path.join(__dirname, f), 'utf8'); for (const m of code.matchAll(/require\(['"]\.\/([\w-]+(?:\.\w+)?)['"]\)/g)) go(/\.\w+$/.test(m[1]) ? m[1] : m[1] + '.js'); for (const m of code.matchAll(/__dirname, '([\w-]+\.\w+)'/g)) go(m[1]); };
    go(start + '.js'); return out;
  }
  async function main(args = process.argv.slice(2)) {
    const [name, to = 'cli-kit'] = args; if (!name || name === '--help' || name === '-h') { console.log(`Takes one piece of the kit, with only the files it needs.\n\n  npx github:benjilx/cli-kit add limits            into a folder named cli-kit\n  npx github:benjilx/cli-kit add limits src/ui     into a folder you pick\n\nPieces: ${pieces().join(', ')}\n\nThe name of one bar, toy, or spinner works too, such as hearts or thinking.`); return 0; }
    const files = addFiles(name); if (!files) { console.error(`There is no "${name}". Pieces: ${pieces().join(', ')}`); return 1; }
    const dir = path.resolve(to), all = [...files, 'LICENSE'], read = f => { try { return fs.readFileSync(f); } catch (e) { if (e.code === 'ENOENT') return null; throw e; } };
    try {
      const mine = all.filter(f => { const old = read(path.join(dir, f)); return old && !old.equals(fs.readFileSync(path.join(__dirname, f))); }); if (mine.length) { console.error(`Nothing was copied. These are already in ${to} and are different: ${mine.join(', ')}`); return 1; }
      const fresh = !fs.existsSync(dir); fs.mkdirSync(dir, { recursive: true }); for (const f of all) fs.copyFileSync(path.join(__dirname, f), path.join(dir, f)); if (fresh) fs.writeFileSync(path.join(dir, 'package.json'), '{ "type": "commonjs" }\n'); // so it also works in a project that uses import
    } catch (e) { console.error(`Could not copy into ${to}: ${e.message}`); return 1; }
    const own = files[0], short = path.relative(process.cwd(), path.join(dir, own)) || own; console.log(`Added ${name} to ${to}: ${files.join(', ')}\n\nTry it:   node ${/\s/.test(short) ? JSON.stringify(short) : short}${own.slice(0, -3) === name || name === 'chart' ? '' : ' ' + name}\nIn code:  require('./${short.split(path.sep).join('/')}')`); return 0;
  }
  module.exports = { addFind, addFiles, main };
  if (require.main === module) main().then(code => process.exit(code || 0));
})();
