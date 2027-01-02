#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// A question card for agents: the agent asks, you pick one of its choices, or type something else.
// Use it:    cli-kit ask "Which sign-in should I add?" "Email and password" "Google"      prints your answer
// In code:   const { askRun } = require('./ask.js'); const answer = await askRun({ question: 'Which sign-in should I add?', options: ['Email and password', 'Google'] })
// Only text: const { ask } = require('./ask.js'); const lines = ask({ question, options, at: 2, text: 'magic link' })
//
// Up and down move and Enter chooses. On the last row, "Something else", you type your own answer. Esc leaves with nothing.
(function () {
  const OTHER = 'Something else';
  // the question on as many lines as it needs. Its own line breaks stay, and a word wider than the card goes on to the next line
  function wrap(s, n) {
    const out = [];
    for (const para of String(s).split(/\r\n|\r|\n/)) {
      let line = [];
      for (const w of para.split(/[ \t]+/).filter(Boolean)) {
        let word = [...w];
        if (line.length && line.length + 1 + word.length > n) { out.push(line.join('')); line = []; }
        while (word.length > n) { out.push(word.slice(0, n).join('')); word = word.slice(n); }
        line = line.length ? [...line, ' ', ...word] : word;
      }
      out.push(line.join(''));
    }
    while (out.length > 1 && !out[out.length - 1]) out.pop();
    return out;
  }
  const flat = s => String(s).replace(/[\r\n\t]+/g, ' '); // a choice stays on one line
  const cut = (s, n) => { const a = [...String(s)]; return a.length > n ? a.slice(0, Math.max(0, n - 1)).join('') + '…' : a.join(''); };

  // the picture as rows of [text, tone]: 0 is plain, 1 is dim, 'green' is green
  function pieces({ question = '', options = [], at = 0, text = '', width = 41 } = {}) {
    const W = Math.max(30, Math.floor(width)), inner = W - 2, n = options.length, sel = Math.max(0, Math.min(n, Math.floor(at))), rows = [];
    const line = parts => { const used = parts.reduce((a, p) => a + [...p[0]].length, 0); return [['│ ', 1], ...parts, [' '.repeat(Math.max(0, inner - 1 - used)) + '│', 1]]; };
    rows.push([['╭─ ', 1], ['Question', 0], [' ' + '─'.repeat(inner - 11) + '╮', 1]]);
    for (const l of wrap(question, inner - 2)) rows.push(line([[l, 0]]));
    rows.push(line([]));
    options.forEach((o, i) => rows.push(line(i === sel ? [['❯ ', 'green'], [cut(flat(o), inner - 4), 0]] : [['  ' + cut(flat(o), inner - 4), 1]])));
    const typed = [...String(text)].slice(-(inner - 5)).join('');
    rows.push(line(sel !== n ? [['  ' + OTHER, 1]] : typed ? [['❯ ', 'green'], [typed + '█', 0]] : [['❯ ', 'green'], ['█', 0], ['Type your answer', 1]]));
    rows.push([['╰' + '─'.repeat(inner) + '╯', 1]]);
    return rows;
  }

  const CODE = { 1: ['\x1b[2m', '\x1b[22m'], green: ['\x1b[32m', '\x1b[39m'] };
  const paint = (rows, color) => rows.map(row => row.map(([s, tone]) => (!color || !tone ? s : CODE[tone][0] + s + CODE[tone][1])).join(''));
  // the picture as lines of text, ready to print
  function ask(state = {}) { return paint(pieces(state), state.color !== false); }

  // the keyboard and the screen of the terminal itself, even when stdin and stdout are pipes
  function terminal() {
    const fs = require('fs'), tty = require('tty');
    try { const fd = fs.openSync('/dev/tty', 'r+'); return { input: new tty.ReadStream(fd), out: new tty.WriteStream(fd) }; }
    catch (e) { return process.stdin.isTTY && process.stderr.isTTY ? { input: process.stdin, out: process.stderr } : null; }
  }

  // shows the card and waits: gives back the answer, or null if you left or there is nobody to ask
  function askRun({ question = '', options = [] } = {}) {
    options = [...options].map(String);
    const t = terminal();
    if (!t) return Promise.resolve(null);
    const { input, out } = t, color = !process.env.NO_COLOR, n = options.length;
    let at = 0, text = '', drawn = 0;
    const draw = () => { const lines = ask({ question, options, at, text, width: Math.max(30, Math.min(60, (out.columns || 80) - 1)), color }); out.write((drawn ? `\x1b[${drawn}A\x1b[J` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n'); drawn = lines.length; };
    return new Promise(done => {
      const end = value => {
        input.removeListener('data', on); input.setRawMode(false); input.pause();
        out.write(`\x1b[${drawn}A\x1b[J` + (value === null ? '' : (color ? `\x1b[2m✔ ${value}\x1b[22m` : '✔ ' + value) + '\n') + '\x1b[?25h');
        if (input !== process.stdin) input.destroy();
        done(value);
      };
      const on = data => {
        const s = String(data);
        if (s === '\x1b[A' || s === '\x1bOA') at = Math.max(0, at - 1); else if (s === '\x1b[B' || s === '\x1bOB') at = Math.min(n, at + 1);
        else if (s === '\r' || s === '\n') { if (at < n) return end(options[at]); if (text.trim()) return end(text.trim()); }
        else if (s === '\x1b' || s === '\x03') return end(null);
        else if (at === n && (s === '\x7f' || s === '\b')) text = [...text].slice(0, -1).join('');
        else if (at === n && s[0] !== '\x1b' && s >= ' ') text += s;
        draw();
      };
      input.setRawMode(true); input.resume(); input.on('data', on); out.write('\x1b[?25l'); draw();
    });
  }

  async function main(args = process.argv.slice(2)) {
    const question = args[0] || 'Which sign-in should I add?', options = args.length > 1 ? args.slice(1) : args.length ? [] : ['Email and password', 'Google'];
    const answer = await askRun({ question, options });
    if (answer === null) return 130;
    console.log(answer);
    return 0;
  }

  const api = { ask, askPieces: pieces, askRun, main };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; if (require.main === module) main().then(code => process.exit(code || 0)); }
  if (typeof window !== 'undefined') window.askPieces = pieces;
})();
