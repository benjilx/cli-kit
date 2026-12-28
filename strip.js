// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// A strip of the window that is drawn over and over, without the mouse. toast is drawn in it.
(function () {
  'use strict';
  const colorMode = () => process.env.NO_COLOR ? false : /truecolor|24bit/i.test(process.env.COLORTERM || '') ? true : 256;
  // the window's own background, so edges blend into it. Dark gray when the terminal does not say
  function windowColor(input = process.stdin, out = process.stdout) {
    if (!input.isTTY || !out.isTTY || !input.setRawMode) return Promise.resolve([40, 40, 40]);
    return new Promise(done => { let got = ''; const end = v => { clearTimeout(timer); input.off('data', on); input.setRawMode(false); input.pause(); done(v); };
      const on = d => { got += d; const m = /\x1b\]11;rgb:([0-9a-f]{2})[0-9a-f]*\/([0-9a-f]{2})[0-9a-f]*\/([0-9a-f]{2})[0-9a-f]*(\x07|\x1b\\)/i.exec(got); if (m) end([1, 2, 3].map(i => parseInt(m[i], 16))); }, timer = setTimeout(() => end([40, 40, 40]), 250);
      input.setRawMode(true); input.resume(); input.on('data', on); out.write('\x1b]11;?\x07'); });
  }
  function stripStage(rows, out = process.stdout) {
    let shut = false; const undo = () => { if (!shut) { shut = true; out.write('\x1b[?25h'); } };
    out.write('\x1b[?25l' + '\n'.repeat(rows - 1) + `\x1b[${rows - 1}A\r`); process.on('exit', undo);
    return { rows, draw(lines) { if (!shut) out.write('\x1b[?2026h' + Array.from({ length: rows }, (_, i) => `\r${lines[i] || ''}\x1b[0m\x1b[K`).join('\n') + `\x1b[${rows - 1}A\r\x1b[?2026l`); }, close() { if (shut) return; out.write(`\x1b[${rows - 1}B\n`); undo(); process.off('exit', undo); } };
  }
  module.exports = { colorMode, windowColor, stripStage };
})();
