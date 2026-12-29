// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// The mouse, for things you can grab in the terminal. lamp, unzip, and chrome are built on it.
//   touchParse(text)            { events, rest }: what the terminal sent, as events. rest is a piece still waiting for its other half
//                               an event is { t: 'down' | 'drag' | 'move' | 'up' | 'wheel', x, y } in characters from the top left, or { t: 'key', k }
//   touchStage({ rows })        a strip of the window to draw in: { cols, rows, draw(lines), on(fn), close(lines) }
(function () {
  'use strict';
  const ARROWS = { A: 'up', B: 'down', C: 'right', D: 'left', H: 'home', F: 'end' };
  function touchParse(text) {
    const events = []; let i = 0;
    while (i < text.length) {
      const s = text.slice(i);
      if (s[0] !== '\x1b') { const k = String.fromCodePoint(s.codePointAt(0)); events.push({ t: 'key', k: k === '\x03' ? 'int' : k === '\r' || k === '\n' ? 'enter' : k === ' ' ? 'space' : k }); i += k.length; continue; }
      let m = /^\x1b\[<(\d+);(\d+);(\d+)([Mm])/.exec(s);
      if (m) { const b = +m[1], x = +m[2] - 1, y = +m[3] - 1; i += m[0].length;
        if (b & 64) events.push({ t: 'wheel', x, y, by: b & 1 ? 1 : -1 });
        else if (b & 32) events.push({ t: (b & 3) === 3 ? 'move' : 'drag', x, y });
        else events.push({ t: m[4] === 'M' ? 'down' : 'up', x, y });
        continue; }
      m = /^\x1b[[O]([A-Z])/.exec(s); if (m) { if (ARROWS[m[1]]) events.push({ t: 'key', k: ARROWS[m[1]] }); i += m[0].length; continue; }
      if (/^\x1b\[[<0-9;?]*$/.test(s) && s.length > 1) return { events, rest: s };
      m = /^\x1b\[[0-9;?]*[ -/]*[@-~]/.exec(s); if (m) { i += m[0].length; continue; }
      events.push({ t: 'key', k: 'esc' }); i += 1;
    }
    return { events, rest: '' };
  }

  const ON = '\x1b[?1000h\x1b[?1002h\x1b[?1003h\x1b[?1006h', OFF = '\x1b[?1006l\x1b[?1003l\x1b[?1002l\x1b[?1000l';
  // asks the terminal something and waits a moment for the answer that matches
  const ask = (out, input, q, re, ms = 250) => new Promise(done => { let got = ''; const end = v => { clearTimeout(timer); input.off('data', on); done(v); }, on = d => { got += d; const m = re.exec(got); if (m) end(m); }, timer = setTimeout(() => end(null), ms); input.on('data', on); out.write(q); });

  async function touchStage({ rows = 12, alt = false, out = process.stdout, input = process.stdin, colors = false } = {}) {
    const high = out.rows || 24; rows = Math.min(rows, high - 1);
    input.setRawMode(true); input.resume();
    let top = 1, base = null, rest = '', fns = [], shut = false;
    if (colors) { const re = c => new RegExp('\\x1b\\]' + c + ';rgb:([0-9a-f]{2})[0-9a-f]*/([0-9a-f]{2})[0-9a-f]*/([0-9a-f]{2})', 'i'), rgb = m => m && [1, 2, 3].map(i => parseInt(m[i], 16));
      const bg = rgb(await ask(out, input, '\x1b]11;?\x07', re(11))), fg = bg && rgb(await ask(out, input, '\x1b]10;?\x07', re(10))); base = bg && fg ? { bg, fg } : null; }
    if (alt) out.write('\x1b[?1049h\x1b[2J');
    else { out.write('\n'.repeat(rows - 1) + `\x1b[${rows - 1}A\r`); const m = await ask(out, input, '\x1b[6n', /\x1b\[(\d+);\d+R/); top = m ? +m[1] : high - rows + 1; }
    out.write('\x1b[?25l' + ON);
    const undo = () => { if (shut) return; shut = true; out.write(OFF + (alt ? '\x1b[?1049l' : `\x1b[${top + rows - 1};1H`) + '\x1b[?25h'); };
    const onData = d => { const p = touchParse(rest + d); rest = p.rest; for (const e of p.events) { if (e.y !== undefined) e.y -= top - 1; for (const f of fns) if (!shut) f(e); } };
    input.setEncoding('utf8'); input.on('data', onData); process.on('exit', undo);
    const term = () => process.exit(143); process.on('SIGTERM', term);
    const stage = { rows, base, get cols() { return out.columns || 80; }, on(f) { fns.push(f); },
      draw(lines) { if (!shut) out.write('\x1b[?2026h' + Array.from({ length: rows }, (_, i) => `\x1b[${top + i};1H${lines[i] || ''}\x1b[0m\x1b[K`).join('') + '\x1b[?2026l'); },
      // lets go of the mouse and the keys, and leaves the cursor on the line after the last one drawn
      close(lines) { if (shut) return; if (lines) stage.draw(lines); input.off('data', onData); input.setRawMode(false); input.pause(); undo(); process.off('exit', undo); process.off('SIGTERM', term); if (!alt) out.write('\n'); } };
    return stage;
  }
  const touchOk = (what, cols = 38) => { if (!process.stdout.isTTY || !process.stdin.isTTY || !process.stdin.setRawMode) { console.error(`cli-kit ${what} needs a terminal to run in.`); return false; } if ((process.stdout.columns || 80) < cols) { console.error(`cli-kit ${what} needs a window at least ${cols} columns wide.`); return false; } return true; };
  module.exports = { touchParse, touchStage, touchOk };
})();
