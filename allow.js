#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// A permission card for agents: the agent wants to do something, and you choose Allow once, Always allow, or No.
// Use it:    cli-kit allow git push origin main          prints once, always, or no; the exit code is 0 for a yes and 1 for a no
// In code:   const { allowRun } = require('./allow.js'); const answer = await allowRun({ who: 'agent', what: 'run a command', detail: 'git push origin main' })
// Only text: const { allow } = require('./allow.js'); const lines = allow({ who: 'agent', what: 'run a command', detail: 'git push origin main', at: 0 })
//
// Up and down move, Enter chooses, and y, a, and n choose straight away. Esc is a no.
// Remembering an "always" is yours to do: this only asks.
(function () {
  const CHOICES = [['once', 'Allow once'], ['always', 'Always allow'], ['no', 'No']];
  const cut = (s, n) => { const a = [...String(s)]; return a.length > n ? a.slice(0, Math.max(0, n - 1)).join('') + '…' : a.join(''); };

  // the picture as rows of [text, tone]: 0 is plain, 1 is dim, 'green' is green
  function pieces({ who = 'agent', what = 'run a command', detail = '', at = 0, width = 41 } = {}) {
    const W = Math.max(30, Math.floor(width)), inner = W - 2, sel = Math.max(0, Math.min(2, Math.floor(at))), rows = [];
    const line = parts => { const used = parts.reduce((a, p) => a + [...p[0]].length, 0); return [['│ ', 1], ...parts, [' '.repeat(Math.max(0, inner - 1 - used)) + '│', 1]]; };
    rows.push([['╭─ ', 1], ['Permission', 0], [' ' + '─'.repeat(inner - 13) + '╮', 1]]);
    rows.push(line([[cut(who + ' wants to ' + what, inner - 2), 0]]));
    rows.push(line([]));
    rows.push(line([['  ' + cut(detail, inner - 4), 0]]));
    rows.push(line([]));
    CHOICES.forEach(([, label], i) => rows.push(line(i === sel ? [['❯ ', 'green'], [label, 0]] : [['  ' + label, 1]])));
    rows.push([['╰' + '─'.repeat(inner) + '╯', 1]]);
    return rows;
  }

  const CODE = { 1: ['\x1b[2m', '\x1b[22m'], green: ['\x1b[32m', '\x1b[39m'] };
  const paint = (rows, color) => rows.map(row => row.map(([s, tone]) => (!color || !tone ? s : CODE[tone][0] + s + CODE[tone][1])).join(''));
  // the picture as lines of text, ready to print
  function allow(state = {}) { return paint(pieces(state), state.color !== false); }

  // the keyboard and the screen of the terminal itself, even when stdin and stdout are pipes
  function terminal() {
    const fs = require('fs'), tty = require('tty');
    try { const fd = fs.openSync('/dev/tty', 'r+'); return { input: new tty.ReadStream(fd), out: new tty.WriteStream(fd) }; }
    catch (e) { return process.stdin.isTTY && process.stderr.isTTY ? { input: process.stdin, out: process.stderr } : null; }
  }

  // shows the card and waits: gives back 'once', 'always', or 'no'
  function allowRun({ who = 'agent', what = 'run a command', detail = '' } = {}) {
    const t = terminal();
    if (!t) return Promise.resolve('no');   // nobody to ask is a no
    const { input, out } = t, color = !process.env.NO_COLOR;
    let at = 0, drawn = 0;
    const draw = () => { const lines = allow({ who, what, detail, at, width: Math.max(30, Math.min(60, (out.columns || 80) - 1)), color }); out.write((drawn ? `\x1b[${drawn}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n'); drawn = lines.length; };
    return new Promise(done => {
      const end = value => {
        input.removeListener('data', on); input.setRawMode(false); input.pause();
        const mark = value === 'no' ? '✖ Not allowed: ' : value === 'always' ? '✔ Always allowed: ' : '✔ Allowed once: ';
        out.write(`\x1b[${drawn}A\x1b[J` + (color ? `\x1b[2m${mark}${detail}\x1b[22m` : mark + detail) + '\n\x1b[?25h');
        if (input !== process.stdin) input.destroy();
        done(value);
      };
      const on = data => {
        const s = String(data);
        if (s === '\x1b[A' || s === '\x1bOA' || s === 'k') at = Math.max(0, at - 1); else if (s === '\x1b[B' || s === '\x1bOB' || s === 'j') at = Math.min(2, at + 1);
        else if (s === '\r' || s === '\n') return end(CHOICES[at][0]); else if (s === 'y') return end('once'); else if (s === 'a') return end('always');
        else if (s === 'n' || s === '\x1b' || s === '\x03') return end('no');
        draw();
      };
      input.setRawMode(true); input.resume(); input.on('data', on); out.write('\x1b[?25l'); draw();
    });
  }

  async function main(args = process.argv.slice(2)) {
    const opt = n => { const i = args.indexOf(n); if (i < 0) return undefined; const v = args[i + 1]; args.splice(i, 2); return v; };
    const who = opt('--who') || 'agent', what = opt('--what') || 'run a command', detail = args.join(' ') || 'git push origin main';
    const answer = await allowRun({ who, what, detail });
    console.log(answer);
    return answer === 'no' ? 1 : 0;
  }

  const api = { allow, allowPieces: pieces, allowRun, main, CHOICES };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; if (require.main === module) main().then(code => process.exit(code || 0)); }
  if (typeof window !== 'undefined') window.allowPieces = pieces;
})();
