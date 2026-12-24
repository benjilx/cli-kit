#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Pick one: pipe in any list, choose with the arrow keys, and your choice comes out the other end.
// Use it:    git branch | cli-kit pick            branch=$(git branch --format='%(refname:short)' | cli-kit pick "Which branch")
// In code:   const { pickRun } = require('./pick.js'); const choice = await pickRun(['main', 'dev'], { title: 'Which branch' })
// Only text: const { pick } = require('./pick.js'); const lines = pick({ items, at: 2, query: 'fix' })
//
// Up and down move, typing filters, Enter chooses, Esc leaves with nothing. The list is drawn on the terminal itself,
// so only your choice goes down the pipe.
(function () {
  const cut = (s, n) => { const a = [...String(s)]; return a.length > n ? a.slice(0, Math.max(0, n - 1)).join('') + '…' : a.join(''); };
  // the items that have the typed words in them, in their own order
  const match = (items, query) => { const q = String(query || '').toLowerCase(); return items.map(String).filter(s => s.toLowerCase().includes(q)); };

  // the picture as rows of [text, tone]: 0 is plain, 1 is dim, 'green' is green
  function pieces({ items = [], at = 0, query = '', title = '', height = 7, width = 43 } = {}) {
    const W = Math.max(20, Math.floor(width)), tall = Math.max(1, Math.floor(height)), found = match(items, query), n = found.length, sel = n ? Math.max(0, Math.min(n - 1, Math.floor(at))) : 0, rows = [];
    if (title) rows.push([['? ', 'green'], [cut(title, W - 2), 0]]);
    rows.push(query ? [['/ ', 1], [cut(query, W - 2), 0]] : [['/ type to filter', 1]]);
    const top = Math.max(0, Math.min(sel - Math.floor(tall / 2), n - tall));
    for (let i = top; i < top + tall; i++) rows.push(i >= n ? [] : i === sel ? [['❯ ', 'green'], [cut(found[i], W - 2), 0]] : [['  ' + cut(found[i], W - 2), 1]]);
    rows.push([[n ? (sel + 1) + ' of ' + n : 'nothing matches', 1]]);
    return rows;
  }

  const CODE = { 1: ['\x1b[2m', '\x1b[22m'], green: ['\x1b[32m', '\x1b[39m'] };
  const paint = (rows, color) => rows.map(row => row.map(([s, tone]) => (!color || !tone ? s : CODE[tone][0] + s + CODE[tone][1])).join(''));
  // the picture as lines of text, ready to print
  function pick(state = {}) { return paint(pieces(state), state.color !== false); }

  // the keyboard and the screen of the terminal itself, even when stdin and stdout are pipes
  function terminal() {
    const fs = require('fs'), tty = require('tty');
    try { const fd = fs.openSync('/dev/tty', 'r+'); return { input: new tty.ReadStream(fd), out: new tty.WriteStream(fd) }; }
    catch (e) { return process.stdin.isTTY && process.stderr.isTTY ? { input: process.stdin, out: process.stderr } : null; }
  }
  // what a key press means: up, down, enter, esc, back, or the text that was typed
  const key = s => (s === '\x1b[A' || s === '\x1bOA' ? 'up' : s === '\x1b[B' || s === '\x1bOB' ? 'down' : s === '\r' || s === '\n' ? 'enter' : s === '\x03' || s === '\x1b' ? 'esc' : s === '\x7f' || s === '\b' ? 'back' : s[0] === '\x1b' || s < ' ' ? '' : s);

  // shows the list and waits: gives back the chosen item, or null if you left
  function pickRun(items, { title = '', height = 7 } = {}) {
    items = [...items].map(String);
    const t = terminal();
    if (!t) return Promise.reject(new Error('pick needs a terminal to ask in.'));
    const { input, out } = t, color = !process.env.NO_COLOR;
    let at = 0, query = '', drawn = 0;
    const draw = () => { const lines = pick({ items, at, query, title, height, width: Math.max(20, Math.min(72, (out.columns || 80) - 1)), color }); out.write((drawn ? `\x1b[${drawn}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n'); drawn = lines.length; };
    return new Promise(done => {
      const end = value => { input.removeListener('data', on); input.setRawMode(false); input.pause(); out.write(`\x1b[${drawn}A\x1b[J\x1b[?25h`); if (input !== process.stdin) { input.destroy(); } done(value); };
      const on = data => {
        const k = key(String(data)), found = match(items, query);
        if (k === 'up') at = Math.max(0, at - 1); else if (k === 'down') at = Math.min(Math.max(0, found.length - 1), at + 1);
        else if (k === 'enter') return end(found.length ? found[Math.min(at, found.length - 1)] : null); else if (k === 'esc') return end(null);
        else if (k === 'back') { query = [...query].slice(0, -1).join(''); at = 0; } else if (k) { query += k; at = 0; }
        draw();
      };
      input.setRawMode(true); input.resume(); input.on('data', on); out.write('\x1b[?25l'); draw();
    });
  }

  const DEMO = ['main', 'dark-mode', 'fix/login-redirect', 'fix/typo-in-readme', 'feature/billing', 'feature/search', 'release/2.0', 'experiment/new-nav'];

  async function main(args = process.argv.slice(2)) {
    let items = DEMO;
    if (!process.stdin.isTTY) { let s = ''; for await (const d of process.stdin) s += d; items = s.split('\n').map(l => l.trim()).filter(Boolean); }
    if (!items.length) return 1;
    let choice;
    try { choice = await pickRun(items, { title: args.join(' ') || (items === DEMO ? 'Which branch' : '') }); } catch (e) { console.error(e.message); return 1; }
    if (choice === null) return 130;
    console.log(choice);
    return 0;
  }

  const api = { pick, pickPieces: pieces, pickRun, main, DEMO };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; if (require.main === module) main().then(code => process.exit(code || 0)); }
  if (typeof window !== 'undefined') { window.pickPieces = pieces; window.pickDemo = DEMO; }
})();
