#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// A usage meter for agents, in big digits, the way a taxi shows the fare: how much of your plan is used, or what the run has cost.
// Watch it:  node meter.js          (how much of a plan is used)      node meter.js --cost   (dollars)
// Use it:    const { meterStart } = require('./meter.js'); const m = meterStart();
//            m.step('Read auth.js'); m.add({ tokens: 680, cost: 0.02 }); ... m.stop();
// On a plan: const m = meterStart({ percent: 47, resets: 8043 });  m.add({ percent: 1 });   percent of the plan used, and seconds until it resets
// Only text: const { meter } = require('./meter.js'); const lines = meter({ cost: 0.12, tokens: 4080, seconds: 7 })
//
// meter({ cost, tokens, seconds, steps, title, tick, color }) gives the lines back. cost is in dollars.
// meter({ percent, resets, seconds, steps, ... }) is the plan one: the big number is the percent used, green, yellow past 50, red past 80.
// steps is a list of { name, cost, done } or { name, percent, done }: a step that is not done gets a spinner, and tick moves it on.
// You pass the numbers in: it does not know any model's prices or anyone's plan.
(function () {
  const FONT = { 0: ['███', '█ █', '█ █', '█ █', '███'], 1: [' █ ', '██ ', ' █ ', ' █ ', '███'], 2: ['███', '  █', '███', '█  ', '███'], 3: ['███', '  █', '███', '  █', '███'], 4: ['█ █', '█ █', '███', '  █', '  █'], 5: ['███', '█  ', '███', '  █', '███'], 6: ['███', '█  ', '███', '█ █', '███'], 7: ['███', '  █', '  █', '  █', '  █'], 8: ['███', '█ █', '███', '█ █', '███'], 9: ['███', '█ █', '███', '  █', '███'], '%': ['██  █', '██ █ ', '  █  ', ' █ ██', '█  ██'] };
  const SPIN = '⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏';
  const money = cost => { const cents = Math.floor(Math.max(0, cost) * 100 + .5); return Math.floor(cents / 100) + '.' + String(cents % 100).padStart(2, '0'); };
  const count = n => { n = Math.max(0, Math.floor(n)); return n < 1000 ? n + ' tokens' : n < 1e6 ? (Math.floor(n / 100) / 10).toFixed(1) + 'k tokens' : (Math.floor(n / 1e5) / 10).toFixed(1) + 'M tokens'; };
  const cut = (s, n) => { const a = [...String(s)]; return a.length > n ? a.slice(0, Math.max(0, n - 1)).join('') + '…' : a.join(''); };

  const share = p => { const v = Math.floor(Math.max(0, p) * 10 + .5) / 10; return '+' + (v % 1 === 0 ? String(v) : v.toFixed(1)) + '%'; };
  const until = s => { s = Math.max(0, Math.floor(s)); return 'resets in ' + (s >= 3600 ? Math.floor(s / 3600) + ' h ' + Math.floor(s % 3600 / 60) + ' m' : s >= 60 ? Math.floor(s / 60) + ' m' : s + ' s'); };

  // the five rows of the big number, with the $ in front of dollars
  function big(text, dollars = true) {
    const rows = ['', '', '', '', ''], chars = [...text];
    chars.forEach((ch, i) => {
      const dot = ch === '.', gap = i === 0 ? '' : dot || chars[i - 1] === '.' ? ' ' : '  ';
      for (let r = 0; r < 5; r++) rows[r] += gap + (dot ? (r === 4 ? '▄' : ' ') : FONT[ch][r]);
    });
    return dollars ? rows.map((s, r) => (r === 2 ? '$ ' : '  ') + s) : rows;
  }

  // the picture as rows of [text, tone]: 0 is plain, 1 is dim, 'yellow' and 'green' are colors
  function pieces({ cost = 0, tokens = 0, seconds = 0, steps = [], title = 'USAGE METER', tick = 0, percent, resets } = {}) {
    const plan = percent !== undefined && percent !== null, used = plan ? Math.floor(Math.max(0, percent) + 1e-9) : 0, tone = !plan ? 'yellow' : used > 80 ? 'red' : used > 50 ? 'yellow' : 'green';
    const digits = plan ? big(used + '%', false) : big(money(cost)), name = cut(title, 30), inner = Math.max(25, digits[0].length + 4, name.length + 6), rows = [];
    const left = Math.floor((inner - digits[0].length) / 2), info = plan && resets !== undefined && resets !== null ? (typeof resets === 'number' ? until(resets) : cut(resets, inner - 8)) : count(tokens), secs = Math.floor(Math.max(0, seconds) + 1e-6) + ' s';
    rows.push([['╭─ ', 1], [name, 0], [' ' + '─'.repeat(inner - 3 - name.length) + '╮', 1]]);
    rows.push([['│' + ' '.repeat(inner) + '│', 1]]);
    for (const d of digits) rows.push([['│', 1], [' '.repeat(left) + d + ' '.repeat(inner - left - d.length), tone], ['│', 1]]);
    rows.push([['│' + ' '.repeat(inner) + '│', 1]]);
    rows.push([['│ ' + info + ' '.repeat(Math.max(1, inner - 2 - info.length - secs.length)) + secs + ' │', 1]]);
    rows.push([['╰' + '─'.repeat(inner) + '╯', 1]]);
    for (const s of steps) {
      const price = plan ? share(s.percent || 0) : '$' + money(s.cost || 0), label = cut(s.name || '', inner - 3 - price.length);
      rows.push([s.done ? ['●', 'green'] : [SPIN[tick % 10], 0], [' ' + label + ' '.repeat(inner - 1 - label.length - price.length), 0], [' ' + price, 1]]);
    }
    return rows;
  }

  const CODE = { 1: ['\x1b[2m', '\x1b[22m'], yellow: ['\x1b[33m', '\x1b[39m'], green: ['\x1b[32m', '\x1b[39m'], red: ['\x1b[31m', '\x1b[39m'] };
  const paint = (rows, color) => rows.map(row => row.map(([s, tone]) => (!color || !tone ? s : CODE[tone][0] + s + CODE[tone][1])).join(''));
  // the picture as lines of text, ready to print
  function meter(state = {}) { return paint(pieces(state), state.color !== false); }

  // a live meter under your agent: it redraws itself ten times a second, and the seconds are the real clock
  // meterStart({ percent: 47, resets: 8043 }) is the plan one: the percent used so far, and the seconds until it resets, which count down by the clock
  function meterStart({ title = 'USAGE METER', out = process.stderr, percent, resets } = {}) {
    const st = { cost: 0, tokens: 0, steps: [], percent }, start = Date.now(), live = !!out.isTTY, color = !process.env.NO_COLOR;
    let height = 0, tick = 0;
    const last = () => st.steps[st.steps.length - 1];
    const draw = () => { const secs = (Date.now() - start) / 1000, lines = meter({ ...st, seconds: secs, resets: typeof resets === 'number' ? resets - secs : resets, title, tick: tick++, color }); out.write((height ? `\x1b[${height}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n'); height = lines.length; };
    const timer = live ? setInterval(draw, 100) : null;
    if (live) { out.write('\x1b[?25l'); draw(); }
    return {
      // a new step begins, and the one before it is done
      step(name) { if (last()) last().done = true; st.steps.push({ name: String(name), cost: 0, percent: 0, done: false }); },
      // tokens, dollars, and percent of the plan spent just now; the dollars and the percent also go on the step that is running
      add({ tokens = 0, cost = 0, percent: more = 0 } = {}) { st.tokens += tokens; st.cost += cost; if (more) st.percent = (st.percent || 0) + more; if (last() && !last().done) { last().cost += cost; last().percent += more; } },
      stop() { if (last()) last().done = true; if (live) { clearInterval(timer); draw(); out.write('\x1b[?25h'); } return { cost: st.cost, tokens: st.tokens, percent: st.percent, seconds: (Date.now() - start) / 1000 }; },
    };
  }

  // the run in the videos: four steps in 6.8 seconds. In dollars it costs twelve cents; on a plan it takes it from 47% to 54%, with 2 h 14 m until it resets
  const PLAN = [1, 1, 3, 2], FROM = 47, RESETS = 8043;
  const DEMO = [['Read auth.js', 1.2, 2], ['Read session.js', 1.2, 2], ['Edit auth.js', 2.0, 5], ['Run npm test', 2.4, 3]], RUN = DEMO.reduce((a, s) => a + s[1], 0);
  function demoAt(T, plan = false) {
    let t0 = 0, cents = 0; const steps = [];
    if (plan) {
      DEMO.forEach(([name, secs], i) => { const u = Math.max(0, Math.min(1, (T - t0) / secs)), got = u >= 1 ? PLAN[i] : Math.floor(u * PLAN[i] + 1e-6); cents += got; if (T >= t0) steps.push({ name, percent: got, done: u >= 1 }); t0 += secs; });
      return { percent: FROM + cents, resets: RESETS - Math.min(T, RUN), seconds: Math.min(T, RUN), steps, tick: Math.floor(T * 30 + 1e-6) >> 1 };
    }
    for (const [name, secs, c] of DEMO) { const u = Math.max(0, Math.min(1, (T - t0) / secs)), got = u >= 1 ? c : Math.floor(u * c + 1e-6); cents += got; if (T >= t0) steps.push({ name, cost: got / 100, done: u >= 1 }); t0 += secs; }
    return { cost: cents / 100, tokens: cents * 340, seconds: Math.min(T, RUN), steps, tick: Math.floor(T * 30 + 1e-6) >> 1 };
  }

  async function main(args = process.argv.slice(2)) {
    const out = process.stdout, plan = !args.includes('--cost');
    if (!out.isTTY) { console.log(meter({ ...demoAt(RUN, plan), color: false }).join('\n')); return 0; }
    const color = !process.env.NO_COLOR, start = Date.now(); let height = 0;
    process.on('SIGINT', () => { out.write('\x1b[?25h'); process.exit(130); });
    out.write('\x1b[?25l');
    for (;;) {
      const T = (Date.now() - start) / 1000, lines = meter({ ...demoAt(T, plan), color });
      out.write((height ? `\x1b[${height}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n'); height = lines.length;
      if (T >= RUN) break;
      await new Promise(r => setTimeout(r, 33));
    }
    out.write('\x1b[?25h');
    return 0;
  }

  const api = { meter, meterPieces: pieces, meterStart, meterDemo: demoAt, main };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; if (require.main === module) main().then(code => process.exit(code || 0)); }
  if (typeof window !== 'undefined') { window.meterPieces = pieces; window.meterDemo = demoAt; }
})();
