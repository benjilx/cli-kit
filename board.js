#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// A departure board: tasks on a split-flap board like the ones in train stations. Letters flip through the alphabet until they land.
// Use it:    cli-kit board "npm test" "npm run lint" "npm run build"     runs them all at once, one row each
//            cli-kit board --show "npm test" "npm run lint"              prints what each one printed, too
//            ./deploy.sh | cli-kit board -     each line it prints, like "api: building", sets that row's status
//            cli-kit board                     a sample
// In code:   const b = require('./board.js').boardLive(); b.set('api', 'building'); b.set('api', 'done'); b.stop();
//
// A row is { name, status, time, tone }. tone colors the status: 'yellow', 'green', 'red', 1 for dim, or 0 for white.
// Left out, it follows the word: DONE, OK, PASSED, and READY are green, FAILED and ERROR are red, WAITING and QUEUED are dim, and anything else is yellow.
(function () {
  const ALPHA = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.:-/', N = ALPHA.length, RATE = 28, STAGGER = .035, STATW = 8, TIMEW = 5;
  const CODE = { 0: ['\x1b[1;97m', ''], 1: ['\x1b[38;5;245m', ''], yellow: ['\x1b[1;38;5;221m', ''], green: ['\x1b[1;38;5;114m', ''], red: ['\x1b[1;38;5;203m', ''], head: ['\x1b[38;5;179m', ''] }, TILE = ['\x1b[48;5;238m', '\x1b[48;5;240m'];
  // capitals, the way a board has them. Only a to z change, so every language's letters stay as they are
  const caps = s => String(s).replace(/[a-z]/g, ch => String.fromCharCode(ch.charCodeAt(0) - 32));
  const fit = (s, w) => { const a = [...caps(s).replace(/[\x00-\x1f\x7f]/g, ' ')]; return a.slice(0, w).concat(Array(Math.max(0, w - a.length)).fill(' ')); };
  // one flap, a number of steps after it started turning from a to b
  const turn = (a, b, steps) => { if (a === b) return b; const ia = ALPHA.indexOf(a), ib = ALPHA.indexOf(b); if (ia < 0 || ib < 0) return steps > 0 ? b : a; return steps >= (ib - ia + N) % N ? b : ALPHA[(ia + steps) % N]; };
  // what a field shows t seconds after it started changing: each flap steps through the alphabet until it lands, and they start left to right
  function boardFlap(from, to, t, width) { const a = fit(from, width), b = fit(to, width); return a.map((ch, i) => turn(ch, b[i], Math.floor(Math.max(0, t - i * STAGGER) * RATE + 1e-9))).join(''); }
  // how long the longest change can take, in seconds
  const boardSettle = width => (width - 1) * STAGGER + (N - 1) / RATE;
  const WORDS = { DONE: 'green', OK: 'green', PASSED: 'green', READY: 'green', FAILED: 'red', ERROR: 'red', WAITING: 1, QUEUED: 1, '': 1 };
  const toneOf = status => { const w = caps(status).trim(); return w in WORDS ? WORDS[w] : 'yellow'; };
  // 64 is 1:04
  const clock = s => { s = Math.max(0, Math.floor(s)); return Math.min(99, Math.floor(s / 60)) + ':' + String(s % 60).padStart(2, '0'); };

  // the board as rows of [text, tone, tile]: tile is 0 or 1 for the two shades of flap, and left out where there is no flap
  function pieces({ rows = [], width = 41 } = {}) {
    const W = Math.max(24, Math.floor(width)), NAMEW = W - 2 - STATW - 2 - TIMEW, out = [];
    out.push([['TASK'.padEnd(NAMEW) + '  ' + 'STATUS'.padEnd(STATW) + '  ' + 'TIME', 'head']]);
    rows.forEach((row, r) => {
      const line = [], tone = row.tone === undefined || row.tone === null ? toneOf(row.status) : row.tone; let c = 0;
      const field = (text, w, t) => { fit(text === undefined || text === null ? '' : text, w).forEach(ch => { line.push([ch, t, (r + c) % 2]); c++; }); };
      field(row.name, NAMEW, 0); line.push(['  ', 0]); c += 2; field(row.status, STATW, tone); line.push(['  ', 0]); c += 2; field(row.time, TIMEW, 0);
      out.push(line);
    });
    return out;
  }
  const paint = (rows, color) => rows.map(row => (color ? row.map(([s, tone, tile]) => (tile === undefined ? (CODE[tone][0] ? CODE[tone][0] + s + '\x1b[0m' : s) : TILE[tile] + CODE[tone][0] + s + '\x1b[0m')).join('') : row.map(p => p[0]).join('').replace(/ +$/, '')));
  // the board as lines of text
  function board({ rows = [], width = 41, color = true } = {}) { return paint(pieces({ rows, width }), color); }

  // the sample: four tasks, each waiting, then running, then done, with its own clock
  const DEMO = [['fix checkout bug', 0, 3.4], ['write tests', 1.2, 5.6], ['update docs', 2.4, 4.6], ['review pull request', 3.6, 6.4]], DEMO_END = 6.4;
  function boardDemo(t, width = 41) {
    const NAMEW = Math.max(24, Math.floor(width)) - 2 - STATW - 2 - TIMEW;
    return {
      width, rows: DEMO.map(([name, from, to], r) => {
        const start = r * .12, state = t >= to ? 'DONE' : t >= from ? 'RUNNING' : 'WAITING', was = t >= to ? 'RUNNING' : t >= from && from > 0 ? 'WAITING' : '', since = t >= to ? to : t >= from && from > 0 ? from : start;
        const time = t >= from ? clock(Math.min(t, to) - from) : '';
        return { name: boardFlap('', name, t - start, NAMEW), status: boardFlap(was, state, t - since, STATW), time: t >= from ? boardFlap('', time, t - Math.max(from, start), TIMEW) : '', tone: toneOf(state) };
      }),
    };
  }

  // a live board: set(name, status) adds a row or flips it to its new status, stop() ends it
  function boardLive({ out = process.stderr, width } = {}) {
    const tty = !!out.isTTY, color = tty && !process.env.NO_COLOR, w = width || Math.min(41, (out.columns || 80) - 1), NAMEW = Math.max(24, w) - 2 - STATW - 2 - TIMEW, t0 = Date.now(), rows = []; let drawn = 0, timer = null;
    const now = () => (Date.now() - t0) / 1000;
    // landed is for the last picture, when nothing is still turning
    const shown = (row, t, landed) => { const f = landed ? 1e6 : 0; return { name: boardFlap('', row.name, f + t - row.born, NAMEW), status: boardFlap(row.was, row.status, f + t - row.at, STATW), time: row.time !== null ? boardFlap('', row.time, f + t - row.at, TIMEW) : row.start === null ? '' : boardFlap('', clock((row.end === null ? t : row.end) - row.start), f + t - row.start, TIMEW), tone: row.tone }; };
    const draw = () => { const t = now(), lines = board({ rows: rows.map(r => shown(r, t)), width: w, color }); out.write((drawn ? `\x1b[${drawn}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n\x1b[J'); drawn = lines.length; };
    if (tty) { out.write('\x1b[?25l'); timer = setInterval(draw, 33); }
    return {
      // time is the words for the last column: left out, it is a clock that runs while the row is under way
      set(name, status, { time = null, tone } = {}) {
        const t = now(); let row = rows.find(r => r.name === name);
        if (!row) { row = { name, status: '', was: '', at: t, born: t, start: null, end: null, time: null, tone: 1 }; rows.push(row); }
        row.was = shown(row, t).status; row.status = String(status); row.at = t; row.time = time; row.tone = tone === undefined ? toneOf(status) : tone; const going = row.tone === 'yellow' || row.tone === 0;
        // the clock starts when the row is first under way, and stops when it turns green or red
        if (going) { if (row.start === null || row.end !== null) row.start = t; row.end = null; } else if (row.tone !== 1) { if (row.start === null) row.start = t; if (row.end === null) row.end = t; }
      },
      // waits for the last flaps to land, then leaves the board on screen
      stop() {
        return new Promise(done => {
          const end = () => { if (timer) clearInterval(timer); if (tty) { draw(); out.write('\x1b[?25h'); } else { const t = now(); out.write(board({ rows: rows.map(r => shown(r, t, true)), width: w, color: false }).join('\n') + '\n'); } done(); };
          if (!tty) return end();
          const last = Math.max(0, ...rows.map(r => Math.max(r.at + boardSettle(STATW), r.born + boardSettle(NAMEW)))) - now(); setTimeout(end, Math.max(0, last) * 1000 + 60);
        });
      },
    };
  }

  // runs every command at once, one row each: gives back { code, results }, where a result is { cmd, code, seconds, output }
  function boardRun(cmds, { out = process.stderr, show = process.stdout, always = false, width } = {}) {
    const live = boardLive({ out, width }), t0 = Date.now(), results = cmds.map(cmd => ({ cmd, code: null, seconds: 0, output: '' })); let left = cmds.length;
    return new Promise(done => {
      const finish = async () => {
        await live.stop();
        for (const r of results) if (r.output && (r.code || always)) show.write((!!show.isTTY && !process.env.NO_COLOR ? '\x1b[2m── ' + r.cmd + ' \x1b[22m' : '── ' + r.cmd + ' ') + '\n' + (r.output.endsWith('\n') ? r.output : r.output + '\n'));
        const bad = results.find(r => r.code); done({ code: bad ? bad.code : 0, results });
      };
      if (!cmds.length) return finish();
      cmds.forEach((cmd, i) => {
        live.set(cmd, 'running');
        const child = require('child_process').spawn(cmd, { shell: true, stdio: ['ignore', 'pipe', 'pipe'] }), r = results[i];
        const end = code => { if (r.code !== null) return; r.code = code; r.seconds = (Date.now() - t0) / 1000; live.set(cmd, code ? 'failed' : 'done'); if (!--left) finish(); };
        child.stdout.on('data', d => { r.output += d; }); child.stderr.on('data', d => { r.output += d; });
        child.on('error', e => { r.output += `could not run it: ${e.message}\n`; end(127); }); child.on('close', code => end(code == null ? 1 : code));
      });
    });
  }

  // a line like "api: building" or "api<tab>building" is a row and its status
  const boardLine = line => { const m = /^\s*(.*?)\s*(?:\t|: )\s*(.*?)\s*$/.exec(line); return m && m[1] ? [m[1], m[2]] : null; };

  async function main(args = process.argv.slice(2)) {
    const always = args[0] === '--show'; if (always) args = args.slice(1);
    if (args[0] === '-') {
      const live = boardLive(); let rest = '';
      const take = text => { rest += text; const lines = rest.split('\n'); rest = lines.pop(); for (const l of lines) { const row = boardLine(l); if (row) live.set(row[0], row[1]); } };
      await new Promise(done => { process.stdin.setEncoding('utf8'); process.stdin.on('data', take); process.stdin.on('end', done); process.stdin.on('error', done); });
      take('\n'); await live.stop(); return 0;
    }
    if (args.length) return (await boardRun(args, { always })).code;
    const out = process.stdout, width = Math.min(41, (out.columns || 80) - 1), end = DEMO_END + boardSettle(STATW);
    if (!out.isTTY) { console.log(board({ ...boardDemo(end, width), color: false }).join('\n')); return 0; }
    const color = !process.env.NO_COLOR, t0 = Date.now(); let drawn = 0;
    const draw = () => { const t = Math.min(end, (Date.now() - t0) / 1000), lines = board({ ...boardDemo(t, width), color }); out.write((drawn ? `\x1b[${drawn}A` : '') + lines.map(l => '\r\x1b[2K' + l).join('\n') + '\n'); drawn = lines.length; return t >= end; };
    out.write('\x1b[?25l');
    await new Promise(done => { const stop = () => { clearInterval(timer); process.removeListener('SIGINT', stop); done(); }, timer = setInterval(() => { if (draw()) stop(); }, 33); process.on('SIGINT', stop); draw(); });
    out.write('\x1b[?25h'); return 0;
  }

  if (typeof window !== 'undefined') { window.boardPieces = pieces; window.boardFlap = boardFlap; window.boardSettle = boardSettle; window.boardDemo = boardDemo; window.BOARD_END = DEMO_END; }
  if (typeof module !== 'undefined' && module && module.exports) { module.exports = { board, boardPieces: pieces, boardFlap, boardSettle, boardDemo, boardLive, boardRun, boardLine, main }; if (require.main === module) main().then(code => process.exit(code || 0)); }
})();
