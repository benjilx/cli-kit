#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// A waterfall: steps that run one after another, drawn as water. Each step is a river as long as the time it took, and when it ends the water falls to the next one.
// Use it:    cli-kit waterfall "npm ci" "npm run build" "npm test"      runs them in order, and stops at the first one that fails
//            cli-kit waterfall --show "npm ci" "npm test"               prints what each one printed, too
//            cli-kit waterfall                 a sample (cli-kit falls is the same, and shorter to type)
// In code:   const { waterfall } = require('./waterfall.js'); console.log(waterfall({ steps, now }).join('\n'))
//
// A step is { name, start, end, state, note }. start and end are seconds since the first step began, and end is left out while it runs.
// state is 'run', 'done', 'fail', or 'wait'. note is the words at the end of its row: left out, it is the time the step took.
(function () {
  const FRAMES = ['◌', '○', '◎', '◉', '●', '◉', '◎', '○'], RIVER = '▁▂▃▄▃▂', FALL = ['█', '▓', '█', '▒'], SPLASH = ['▆', '▅'], POND = '▁▂▃▂';
  // the blue of each piece of water: the crest of a wave and the thin part of a fall are the palest
  const BLUE = { '▁': 'a', '▂': 'a', '▃': 'b', '▄': 'c', '█': 'a', '▓': 'b', '▒': 'c' };
  const NAMEW = 13, NOTE = 6, FALLS = 2, DROP = .07, MINSPAN = 6, HEAD = .92, POOL = 40;
  const len = s => [...s].length, cut = (s, w) => (len(s) <= w ? s : [...s].slice(0, Math.max(0, w - 1)).join('') + '…');
  const took = s => { s = Math.max(0, Math.floor(s)); return s < 60 ? s + 's' : Math.floor(s / 60) + 'm ' + String(s % 60).padStart(2, '0') + 's'; };
  const mod = (a, n) => ((a % n) + n) % n;
  // where the picture stands for a list of steps: how wide the chart is, how many seconds it spans, and the last moment anything ran
  function layout(steps, now, width) {
    const W = Math.max(28, Math.floor(width)), CH = W - 2 - NAMEW - 1 - NOTE, ends = steps.filter(s => s.state === 'done' || s.state === 'fail').map(s => Number(s.end) || 0);
    const over = steps.length > 0 && steps.every(s => s.state === 'done' || s.state === 'fail' || s.state === 'wait') && ends.length > 0, last = ends.length ? Math.max(...ends) : 0, T = over ? last : Math.max(0, now);
    return { W, CH, over, last, T, span: Math.max(MINSPAN, T / HEAD) };
  }
  // a river's first and last cell in the chart
  const reach = (step, L) => { const a = Math.min(L.CH - 1, Math.floor((Number(step.start) || 0) / L.span * L.CH)), end = (step.state || 'run') === 'run' ? L.T : Number(step.end) || 0; return [a, Math.max(a, Math.min(L.CH - 1, Math.ceil(end / L.span * L.CH) - 1))]; };

  // the picture as rows of [text, tone]: 0 is plain, 1 is dim, 'green' and 'red' are colors, and 'a', 'b', and 'c' are three blues of water
  function pieces({ steps = [], now = 0, width = 41 } = {}) {
    now = Math.max(0, Number(now) || 0);
    const L = layout(steps, now, width), { W, CH } = L, LEFT = 2 + NAMEW + 1, rows = [], tick = n => Math.floor(now * n + 1e-9);
    const pack = cells => { const out = []; for (const [ch, tone] of cells) { if (out.length && out[out.length - 1][1] === tone) out[out.length - 1][0] += ch; else out.push([ch, tone]); } return out; };
    const blank = () => Array.from({ length: W }, () => [' ', 0]);
    const allDone = steps.length > 0 && steps.every(s => s.state === 'done'); let land = null, landAt = 0;
    steps.forEach((step, i) => {
      const state = step.state || 'run', line = blank(), flowing = state === 'run' || state === 'done' || state === 'fail';
      const mark = state === 'done' ? ['✔', 'green'] : state === 'fail' ? ['✖', 'red'] : state === 'wait' ? ['·', 1] : [FRAMES[tick(1000 / 120) % FRAMES.length], 0];
      line[0] = mark; [...cut(String(step.name), NAMEW)].forEach((ch, k) => { line[2 + k] = [ch, state === 'wait' ? 1 : 0]; });
      const start = Number(step.start) || 0, end = state === 'run' ? L.T : Number(step.end) || 0;
      const note = cut(step.note !== undefined && step.note !== null ? String(step.note) : state === 'wait' ? '' : state === 'run' ? took(end - start) : (Math.floor((end - start) * 10 + .5) / 10).toFixed(1) + 's', NOTE);
      [...note].forEach((ch, k) => { line[W - len(note) + k] = [ch, 1]; });
      let a = 0, b = -1;
      if (flowing) {
        [a, b] = reach(step, L);
        for (let c = a; c <= b; c++) { const p = mod(c - tick(9), RIVER.length); line[LEFT + c] = [RIVER[p], state === 'fail' ? 'red' : BLUE[RIVER[p]]]; }
        // the water stands taller where it lands from the step above, and the front of a river that is still running is pale
        if (state !== 'fail' && i > 0 && b > a) line[LEFT + a] = [SPLASH[tick(4) % SPLASH.length], 'c'];
        if (state === 'run') line[LEFT + b] = ['▄', 'c'];
      }
      rows.push(pack(line));
      // the fall under a finished step: it drops a row at a time, and it is always the same height, so nothing below it moves
      for (let k = 0; k < FALLS; k++) {
        const fall = blank();
        // two cells wide where the river is, so it reads as water and not as a line
        if (state === 'done' && now >= end + k * DROP) for (let c = Math.max(a, b - 1); c <= b; c++) { const f = mod(tick(12) - k + (b - c) * 2, FALL.length); fall[LEFT + c] = [FALL[f], BLUE[FALL[f]]]; }
        rows.push(pack(fall));
      }
      if (state === 'done' && i === steps.length - 1) { land = LEFT + b; landAt = end + FALLS * DROP; }
    });
    // the pool at the bottom: it spreads from where the last fall lands, once every step is done
    const pool = blank();
    if (allDone && land !== null && now >= landAt) { const r = Math.floor((now - landAt) * POOL); for (let c = Math.max(0, land - r); c <= Math.min(W - 1, land + r); c++) { const p = mod(c + tick(5), POND.length); pool[c] = [POND[p], BLUE[POND[p]]]; } }
    rows.push(pack(pool));
    const done = steps.filter(s => s.state === 'done').length, failed = steps.filter(s => s.state === 'fail').length;
    rows.push([['', 0]], [[cut(`${done} of ${steps.length} done${failed ? ', ' + failed + ' failed' : ''}  ${took(L.T)}`, W), 1]]);
    return rows;
  }
  const CODE = { 1: ['\x1b[2m', '\x1b[22m'], green: ['\x1b[32m', '\x1b[39m'], red: ['\x1b[31m', '\x1b[39m'], a: ['\x1b[38;5;39m', '\x1b[39m'], b: ['\x1b[38;5;45m', '\x1b[39m'], c: ['\x1b[38;5;123m', '\x1b[39m'] };
  const paint = (rows, color) => rows.map(row => row.map(([s, tone]) => (!color || !tone ? s : CODE[tone][0] + s + CODE[tone][1])).join('').replace(/ +$/, ''));
  // the picture as lines of text, ready to print
  function waterfall(state = {}) { return paint(pieces(state), state.color !== false); }
  // how long the pool takes to reach both sides once the last step is done, in seconds
  const waterfallSettle = (width = 41) => FALLS * DROP + Math.max(28, Math.floor(width)) / POOL;

  // three steps of a build, one after another: how long each takes
  const DEMO = [['install', 1.8], ['build', 2.6], ['test', 2.0]], DEMO_END = 6.4;
  // the sample t seconds in: what to hand to waterfall()
  function waterfallDemo(t) { let at = 0; return { now: t, steps: DEMO.map(([name, dur]) => { const start = at; at += dur; return t >= at ? { name, start, end: at, state: 'done' } : t >= start ? { name, start, state: 'run' } : { name, state: 'wait' }; }) }; }

  // runs the commands one after another, and stops at the first one that fails: gives back { code, results }, where a result is { cmd, code, seconds, output }
  function waterfallRun(cmds, { out = process.stderr, show = process.stdout, always = false, width } = {}) {
    const tty = !!out.isTTY, color = tty && !process.env.NO_COLOR, t0 = Date.now(), w = width || Math.min(41, (out.columns || 80) - 1); let drawn = 0;
    const steps = cmds.map(cmd => ({ name: cmd, state: 'wait' })), results = cmds.map(cmd => ({ cmd, code: null, seconds: 0, output: '' })), now = () => (Date.now() - t0) / 1000;
    const draw = () => { const lines = waterfall({ steps, now: now(), width: w, color }); out.write((drawn ? `\x1b[${drawn}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n\x1b[J'); drawn = lines.length; };
    return new Promise(done => {
      const timer = tty ? setInterval(draw, 50) : null; if (tty) out.write('\x1b[?25l');
      const finish = () => {
        const end = () => {
          if (timer) clearInterval(timer);
          if (tty) { draw(); out.write('\x1b[?25h'); } else out.write(waterfall({ steps, now: now() + 99, width: w, color: false }).join('\n') + '\n');
          for (const r of results) if (r.output && (r.code || always)) show.write((!!show.isTTY && !process.env.NO_COLOR ? '\x1b[2m── ' + r.cmd + ' \x1b[22m' : '── ' + r.cmd + ' ') + '\n' + (r.output.endsWith('\n') ? r.output : r.output + '\n'));
          const bad = results.find(r => r.code); done({ code: bad ? bad.code : 0, results });
        };
        // the pool gets its moment when everything passed
        if (tty && steps.length && steps.every(s => s.state === 'done')) setTimeout(end, waterfallSettle(w) * 1000); else end();
      };
      const next = i => {
        if (i >= cmds.length) return finish();
        const r = results[i], step = steps[i]; step.state = 'run'; step.start = now();
        const child = require('child_process').spawn(cmds[i], { shell: true, stdio: ['ignore', 'pipe', 'pipe'] });
        const end = code => { if (r.code !== null) return; r.code = code; step.end = now(); r.seconds = step.end - step.start; step.state = code ? 'fail' : 'done'; if (code) { step.note = 'exit ' + code; finish(); } else next(i + 1); };
        child.stdout.on('data', d => { r.output += d; }); child.stderr.on('data', d => { r.output += d; });
        child.on('error', e => { r.output += `could not run it: ${e.message}\n`; end(127); }); child.on('close', code => end(code == null ? 1 : code));
      };
      next(0);
    });
  }

  async function main(args = process.argv.slice(2)) {
    const always = args[0] === '--show'; if (always) args = args.slice(1);
    if (args.length) return (await waterfallRun(args, { always })).code;
    const out = process.stdout, width = Math.min(41, (out.columns || 80) - 1), end = DEMO_END + waterfallSettle(width);
    if (!out.isTTY) { console.log(waterfall({ ...waterfallDemo(end + 99), width, color: false }).join('\n')); return 0; }
    const color = !process.env.NO_COLOR, t0 = Date.now(); let drawn = 0;
    const draw = () => { const t = Math.min(end, (Date.now() - t0) / 1000), lines = waterfall({ ...waterfallDemo(t), width, color }); out.write((drawn ? `\x1b[${drawn}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n'); drawn = lines.length; return t >= end; };
    out.write('\x1b[?25l');
    await new Promise(done => { const stop = () => { clearInterval(timer); process.removeListener('SIGINT', stop); done(); }, timer = setInterval(() => { if (draw()) stop(); }, 50); process.on('SIGINT', stop); draw(); });
    out.write('\x1b[?25h'); return 0;
  }

  if (typeof window !== 'undefined') { window.waterfallPieces = pieces; window.waterfallDemo = waterfallDemo; window.waterfallSettle = waterfallSettle; window.WATERFALL_END = DEMO_END; window.WATERFALL = { RIVER, FALL, SPLASH, POND, FALLS, DROP, POOL, BLUE, NAMEW, NOTE, MINSPAN, HEAD }; }
  if (typeof module !== 'undefined' && module && module.exports) { module.exports = { waterfall, waterfallPieces: pieces, waterfallDemo, waterfallSettle, waterfallRun, main }; if (require.main === module) main().then(code => process.exit(code || 0)); }
})();
