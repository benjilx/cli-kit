#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Parallel bars: several progress bars at once, one for each thing that is running, finishing in any order.
// Use it:    cli-kit parallel "npm test" "npm run lint" "npm run build"      runs them all at once, with a row for each
//            cli-kit parallel --show "npm test" "npm run lint"            prints what each one printed, too
//            cli-kit parallel                 a sample: six checks run side by side, and finish in their own order
// In code:   const { parallelLive } = require('./parallel.js')
//            const bars = parallelLive(); const a = bars.add('lint'), b = bars.add('build')
//            a.set(0.4); b.done(); a.fail('no network'); bars.stop()
// Only text: const { parallel } = require('./parallel.js'); const lines = parallel({ tasks, seconds: 4 })
//
// A task is { name, state, done, note }. state is 'run', 'busy', 'done', 'fail', or 'wait'. done is how far along it is, from 0 to 1.
// 'busy' is for work that can't say how far along it is, like a shell command: a block slides back and forth until it ends.
// note is the words at the end of its row. Left out, it is the percent while it runs, and "waiting" before it starts.
(function () {
  const FRAMES = ['◌', '○', '◎', '◉', '●', '◉', '◎', '○'], PART = ' ▏▎▍▌▋▊▉';
  const len = s => [...s].length, cut = (s, w) => (len(s) <= w ? s : [...s].slice(0, Math.max(0, w - 1)).join('') + '…');
  const took = s => { s = Math.max(0, Math.floor(s)); return s < 60 ? s + 's' : Math.floor(s / 60) + 'm ' + String(s % 60).padStart(2, '0') + 's'; };
  const clamp = v => Math.min(1, Math.max(0, Number(v) || 0)), SEG = 4;
  // where the sliding block of a busy row is, in cells from the left of its bar: it goes there and back every 2.8 seconds, and each row is a little out of step
  const slide = (ms, i, bar) => { const phase = ((ms / 1400 + i * .23) % 2 + 2) % 2; return (phase < 1 ? phase : 2 - phase) * Math.max(0, bar - SEG); };

  // the bars as rows of [text, tone]: 0 is plain, 1 is dim, 'green' and 'red' are colors
  function pieces({ tasks = [], seconds = null, ms = 0, width = 41 } = {}) {
    const W = Math.max(24, Math.floor(width)), NOTE = 7, names = Math.min(14, W - 5 - NOTE, Math.max(4, ...tasks.map(t => len(String(t.name))))), BAR = W - 2 - names - 2 - 1 - NOTE;
    const rows = tasks.map((t, i) => {
      const state = t.state || 'run', f = state === 'done' ? 1 : clamp(t.done), eighths = Math.floor(f * BAR * 8 + 1e-9), full = Math.floor(eighths / 8), part = eighths % 8;
      const busy = state === 'busy', at = busy ? Math.floor(slide(ms, i, BAR) + .5) : 0;
      const bar = busy ? ' '.repeat(at) + '█'.repeat(Math.min(SEG, BAR)) : '█'.repeat(full) + (part ? PART[part] : ''), mark = state === 'done' ? ['✔ ', 'green'] : state === 'fail' ? ['✖ ', 'red'] : state === 'wait' ? ['· ', 1] : [FRAMES[(Math.floor(ms / 120) + i * 3) % FRAMES.length] + ' ', 0];
      const note = cut(t.note != null ? String(t.note) : state === 'wait' ? 'waiting' : state === 'fail' ? 'failed' : state === 'done' ? 'done' : busy ? '' : Math.floor(f * 100 + 1e-9) + '%', NOTE);
      return [mark, [cut(String(t.name), names).padEnd(names) + '  ', state === 'wait' ? 1 : 0], [bar, state === 'done' ? 'green' : state === 'fail' ? 'red' : busy ? 1 : 0], [' '.repeat(BAR - len(bar) + 1 + NOTE - len(note)), 0], [note, 1]];
    });
    if (seconds != null) { const n = tasks.filter(t => t.state === 'done').length, bad = tasks.filter(t => t.state === 'fail').length; rows.push([]); rows.push([[`${n} of ${tasks.length} done` + (bad ? `, ${bad} failed` : '') + '  ' + took(seconds), 1]]); }
    return rows;
  }

  const CODE = { 1: ['\x1b[2m', '\x1b[22m'], green: ['\x1b[32m', '\x1b[39m'], red: ['\x1b[31m', '\x1b[39m'] };
  const paint = (rows, color) => rows.map(row => row.map(([s, tone]) => (!color || !tone ? s : CODE[tone][0] + s + CODE[tone][1])).join(''));
  // the bars as lines of text, ready to print
  function parallel(state = {}) { return paint(pieces(state), state.color !== false); }

  // six checks on a project: when each starts, and how long it takes. They overlap, and the short ones finish first.
  const DEMO = [['lint', 0, 2.4], ['unit tests', .2, 5.6], ['types', .4, 3.4], ['format', 1.0, 1.6], ['build', 2.6, 3.6], ['docs', 3.0, 2.2]], DEMO_END = 6.2;
  // the sample t seconds in: what to hand to parallel()
  function parallelDemo(t) {
    return { seconds: Math.min(t, DEMO_END), ms: Math.round(t * 1000), tasks: DEMO.map(([name, start, dur]) => (t < start ? { name, state: 'wait' } : t >= start + dur ? { name, state: 'done', note: dur.toFixed(1) + 's' } : { name, state: 'run', done: (t - start) / dur })) };
  }

  // bars that stay on the screen and redraw as you change them: add(name) gives a task with set(done), done(note), and fail(note)
  function parallelLive({ out = process.stderr, width } = {}) {
    const tty = !!out.isTTY, color = tty && !process.env.NO_COLOR, t0 = Date.now(), tasks = []; let drawn = 0;
    const w = () => width || Math.min(60, (out.columns || 80) - 1);
    const draw = () => { const lines = parallel({ tasks, seconds: (Date.now() - t0) / 1000, ms: Date.now() - t0, width: w(), color }); out.write((drawn ? `\x1b[${drawn}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n\x1b[J'); drawn = lines.length; };
    const timer = tty ? setInterval(draw, 70) : null; if (timer && timer.unref) timer.unref();
    if (tty) out.write('\x1b[?25l');
    return {
      add(name) { const t = { name, state: 'run', done: 0, at: Date.now() }; tasks.push(t); const end = (state, note) => { t.state = state; t.note = note != null ? note : state === 'done' ? ((Date.now() - t.at) / 1000).toFixed(1) + 's' : undefined; }; return { set(done) { t.done = done; }, done(note) { end('done', note); }, fail(note) { end('fail', note); } }; },
      stop() { if (timer) clearInterval(timer); if (tty) { draw(); out.write('\x1b[?25h'); } else out.write(parallel({ tasks, seconds: (Date.now() - t0) / 1000, width: width || 41, color: false }).join('\n') + '\n'); },
    };
  }

  // runs every command at once, with a row for each: gives back { code, results }, where a result is { cmd, code, seconds, output }
  function parallelRun(cmds, { out = process.stderr, show = process.stdout, always = false, width } = {}) {
    const tty = !!out.isTTY, color = tty && !process.env.NO_COLOR, t0 = Date.now(), w = width || Math.min(41, (out.columns || 80) - 1); let drawn = 0, left = cmds.length;
    const tasks = cmds.map(cmd => ({ name: cmd, state: 'busy', note: '0s' })), results = cmds.map(cmd => ({ cmd, code: null, seconds: 0, output: '' }));
    const draw = () => { const now = Date.now() - t0; tasks.forEach(t => { if (t.state === 'busy') t.note = took(now / 1000); }); const lines = parallel({ tasks, seconds: now / 1000, ms: now, width: w, color }); out.write((drawn ? `\x1b[${drawn}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n\x1b[J'); drawn = lines.length; };
    return new Promise(done => {
      const timer = tty ? setInterval(draw, 70) : null; if (tty) out.write('\x1b[?25l');
      const finish = () => {
        if (timer) clearInterval(timer);
        if (tty) { draw(); out.write('\x1b[?25h'); } else out.write(parallel({ tasks, seconds: (Date.now() - t0) / 1000, width: w, color: false }).join('\n') + '\n');
        for (const r of results) if (r.output && (r.code || always)) show.write(paint([[['── ' + r.cmd + ' ', 1]]], !!show.isTTY && !process.env.NO_COLOR)[0] + '\n' + (r.output.endsWith('\n') ? r.output : r.output + '\n'));
        const bad = results.find(r => r.code); done({ code: bad ? bad.code : 0, results });
      };
      if (!cmds.length) return finish();
      cmds.forEach((cmd, i) => {
        const child = require('child_process').spawn(cmd, { shell: true, stdio: ['ignore', 'pipe', 'pipe'] }), r = results[i];
        const end = code => { if (r.code !== null) return; r.code = code; r.seconds = (Date.now() - t0) / 1000; tasks[i].state = code ? 'fail' : 'done'; tasks[i].note = code ? 'exit ' + code : r.seconds.toFixed(1) + 's'; if (!--left) finish(); };
        child.stdout.on('data', d => { r.output += d; }); child.stderr.on('data', d => { r.output += d; });
        child.on('error', e => { r.output += `could not run it: ${e.message}\n`; end(127); }); child.on('close', code => end(code == null ? 1 : code));
      });
    });
  }

  async function main(args = process.argv.slice(2)) {
    const always = args[0] === '--show'; if (always) args = args.slice(1);
    if (args.length) return (await parallelRun(args, { always })).code;
    const out = process.stdout, width = Math.min(41, (out.columns || 80) - 1);
    if (!out.isTTY) { console.log(parallel({ ...parallelDemo(DEMO_END), width, color: false }).join('\n')); return 0; }
    const color = !process.env.NO_COLOR, t0 = Date.now(); let drawn = 0;
    out.write('\x1b[?25l'); process.on('SIGINT', () => { out.write('\x1b[?25h'); process.exit(130); });
    await new Promise(done => { const timer = setInterval(() => { const t = (Date.now() - t0) / 1000, lines = parallel({ ...parallelDemo(t), width, color }); out.write((drawn ? `\x1b[${drawn}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n'); drawn = lines.length; if (t >= DEMO_END) { clearInterval(timer); done(); } }, 50); });
    out.write('\x1b[?25h');
    return 0;
  }

  const root = typeof window !== 'undefined' ? window : {};
  root.parallelPieces = pieces; root.parallelDemo = parallelDemo; root.PARALLEL_END = DEMO_END; root.parallelSlide = slide; root.PARALLEL_SEG = SEG;
  if (typeof module !== 'undefined') {
    module.exports = { parallel, parallelPieces: pieces, parallelDemo, parallelLive, parallelRun, main };
    if (require.main === module) main().then(code => process.exit(code || 0));
  }
})();
