#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// The cursor is the loader: while a command runs, the cursor itself rounds into a ring and turns, then lands as a check.
//   cli-kit cursor npm run build     run a command with it. Its output prints as usual, and its exit code is passed on
//   cli-kit cursor                   a three second sample
// The pieces, as plain functions that only make text:
//   cursor(seconds)                              the one character to show, this long after Enter
//   cursorDone(code, seconds, { color })         the line it lands on: ✔ done in 3s, or ✘ failed after 3s, exit 1
(function () {
  'use strict';
  const MORPH = ['█', '▆', '■', '●'], RING = ['◐', '◓', '◑', '◒'], TICK = 0.1;

  // a block, shrinking to a dot, then a ring that turns
  function cursor(seconds) { const i = Math.max(0, Math.floor(seconds / TICK + 1e-9)); return i < MORPH.length ? MORPH[i] : RING[(i - MORPH.length) % RING.length]; }

  const took = s => (s < 0.95 ? Math.max(1, Math.floor(s * 10 + 0.5)) / 10 + 's' : s < 59.5 ? Math.floor(s + 0.5) + 's' : Math.floor((s + 0.5) / 60) + 'm ' + (Math.floor(s + 0.5) % 60) + 's');
  function cursorDone(code, seconds, { color = true } = {}) {
    const ok = code === 0, mark = ok ? '✔' : '✘', text = ok ? 'done in ' + took(seconds) : 'failed after ' + took(seconds) + ', exit ' + code;
    return color ? `\x1b[${ok ? 32 : 31}m${mark}\x1b[0m ${text}` : mark + ' ' + text;
  }

  // runs the command with the cursor as its loader. Gives back { code, seconds }
  function cursorRun(cmd, { ui = process.stderr, out = process.stdout, err = process.stderr, sample = 0 } = {}) {
    return new Promise(done => {
      const tty = !!ui.isTTY, color = tty && !process.env.NO_COLOR, t0 = Date.now();
      let fresh = true, shown = false, timer = null, child = null;
      const clear = () => { if (shown) { ui.write('\r\x1b[K'); shown = false; } };
      const draw = () => { if (tty && fresh) { ui.write('\r' + cursor((Date.now() - t0) / 1000) + '\r'); shown = true; } };
      const pass = stream => chunk => { clear(); stream.write(chunk); const s = String(chunk); if (s.length) fresh = s.endsWith('\n'); };
      const quiet = () => { fresh = false; };
      const finish = code => { clearInterval(timer); process.off('SIGINT', quiet); clear(); const seconds = (Date.now() - t0) / 1000;
        if (tty) ui.write((fresh ? '' : '\n') + cursorDone(code, seconds, { color }) + '\n\x1b[?25h'); done({ code, seconds }); };
      if (tty) { ui.write('\x1b[?25l'); draw(); timer = setInterval(draw, TICK * 1000); }
      if (sample) return void setTimeout(() => finish(0), sample * 1000);
      process.on('SIGINT', quiet);   // Ctrl-C goes to the command; this waits for it to stop and then says so, on a line of its own
      const list = Array.isArray(cmd) ? cmd : null;
      child = require('child_process').spawn(list ? list[0] : cmd, list ? list.slice(1) : [], { shell: !list, stdio: ['inherit', 'pipe', 'pipe'] });
      child.stdout.on('data', pass(out)); child.stderr.on('data', pass(err));
      child.on('error', e => { clear(); err.write('cli-kit cursor: ' + (e.code === 'ENOENT' ? 'command not found: ' + (list ? list[0] : cmd) : e.message) + '\n'); finish(e.code === 'ENOENT' ? 127 : 1); });
      child.on('close', (code, signal) => { if (code === null && signal === null) return; finish(code !== null ? code : 128 + (require('os').constants.signals[signal] || 0)); });
    });
  }

  async function main(args = process.argv.slice(2)) {
    if (args[0] === '--') args = args.slice(1);
    if (args[0] === '--help' || args[0] === '-h') { console.log('The cursor is the loader: it rounds into a ring while a command runs, then lands as a check.\n\n  cli-kit cursor npm run build     run a command with it\n  cli-kit cursor                   a three second sample'); return 0; }
    if (args.length) return (await cursorRun(args)).code;
    if (!process.stderr.isTTY) { console.log(MORPH.concat(RING).join(' ') + '\n' + cursorDone(0, 3, { color: false })); return 0; }
    return (await cursorRun(null, { sample: 3 })).code;
  }

  module.exports = { cursor, cursorDone, cursorRun, main };
  if (require.main === module) main().then(code => process.exit(code || 0));
})();
