#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Multiplayer terminal: someone on your Wi-Fi joins your command line. They get their own colored caret and name tag, and can type and fix the line with you. Only you can run it.
//   cli-kit pair                              prints a join command and copies it. Send it to the other person
//   cli-kit pair 192.168.1.24:51234 k7mq      joins, from their machine
//   cli-kit pair --as Alex ...                the name on your tag        --on 192.168.1.24   the address to listen on        --no-copy   leaves the clipboard alone
// In the line: arrows, word jumps, up and down for earlier lines, Tab for commands and file names. A guest's Enter asks the host to run it.
// How it stays safe: it only listens while it runs, a joiner needs the code, a guest's keys only ever edit the line, and only the host's Enter runs it, on the host's machine.
// Nothing leaves your network and nothing is encrypted, so use it on a network you trust. The guest sees the output of what you run.
// The pieces, as plain functions that only make text:
//   pairKey(state, id, key)                   the shared line after one key from one person. state = { text, at: { id: caret }, seen: [ids who typed] }
//   pairKeys(chunk)                           what a burst of typing means: letters, 'left', 'right', 'home', 'end', 'back', 'del', 'wleft', 'wright', 'wback', 'kill', 'clear', 'up', 'down', 'tab', 'enter', 'int', 'quit'
//   pairView(state, me, { prompt, names, color, width })   { tags, line, col }: the row of name tags, the line itself, and where your own cursor goes
//   pairFill(start, names)                    what Tab adds: the rest of the one name that starts that way, or as far as they all agree
//   pairInvite(address, port, code)           the join command
//   pairClean(text)                           output from the other machine with everything but text, color, and moves within the line taken out
(function () {
  'use strict';
  const os = require('os'), path = require('path');
  // one color per seat: the host is seat 0
  const COLORS = [[10, 132, 255], [191, 90, 242], [48, 209, 88], [255, 159, 10], [255, 55, 95]];
  const MOVES = ['left', 'right', 'home', 'end', 'back', 'del', 'wleft', 'wright', 'wback', 'kill'], EXTRA = ['up', 'down', 'tab'], MOST = 2000, SEATS = 4;
  const one = k => typeof k === 'string' && Array.from(k).length === 1 && k.codePointAt(0) >= 32 && k.codePointAt(0) !== 127 && !(k.codePointAt(0) >= 128 && k.codePointAt(0) < 160);

  function pairKey(state, id, key) {
    const chars = Array.from(state.text || ''), at = Object.assign({}, state.at), seen = (state.seen || []).includes(id) ? state.seen.slice() : (state.seen || []).concat([id]), others = Object.keys(at).filter(k => k !== id);
    let p = Math.max(0, Math.min(chars.length, at[id] === undefined ? chars.length : at[id]));
    // where the word before the caret starts
    const back = () => { let q = p; while (q > 0 && chars[q - 1] === ' ') q--; while (q > 0 && chars[q - 1] !== ' ') q--; return q; };
    if (key === 'clear') { for (const k of Object.keys(at)) at[k] = 0; return { text: '', at: Object.assign(at, { [id]: 0 }), seen }; }
    if (one(key)) { if (chars.length < MOST) { chars.splice(p, 0, key); for (const k of others) if (at[k] > p) at[k]++; p++; } }
    else if (key === 'back') { if (p > 0) { chars.splice(p - 1, 1); for (const k of others) if (at[k] >= p) at[k]--; p--; } }
    else if (key === 'del') { if (p < chars.length) { chars.splice(p, 1); for (const k of others) if (at[k] > p) at[k]--; } }
    else if (key === 'wback') { const q = back(), cut = p - q; chars.splice(q, cut); for (const k of others) { if (at[k] >= p) at[k] -= cut; else if (at[k] > q) at[k] = q; } p = q; }
    else if (key === 'kill') { chars.splice(p); for (const k of others) if (at[k] > p) at[k] = p; }
    else if (key === 'left') p = Math.max(0, p - 1);
    else if (key === 'right') p = Math.min(chars.length, p + 1);
    else if (key === 'wleft') p = back();
    else if (key === 'wright') { while (p < chars.length && chars[p] === ' ') p++; while (p < chars.length && chars[p] !== ' ') p++; }
    else if (key === 'home') p = 0;
    else if (key === 'end') p = chars.length;
    else return { text: state.text || '', at, seen: state.seen || [] };
    at[id] = p;
    // someone who has not typed on this line yet waits at its end
    for (const k of Object.keys(at)) if (!seen.includes(k)) at[k] = chars.length;
    return { text: chars.join(''), at, seen };
  }

  const SEQ = { '\x1b[D': 'left', '\x1bOD': 'left', '\x1b[C': 'right', '\x1bOC': 'right', '\x1b[H': 'home', '\x1bOH': 'home', '\x1b[1~': 'home', '\x1b[F': 'end', '\x1bOF': 'end', '\x1b[4~': 'end', '\x1b[3~': 'del',
    '\x1b[A': 'up', '\x1bOA': 'up', '\x1b[B': 'down', '\x1bOB': 'down', '\x1bb': 'wleft', '\x1bf': 'wright', '\x1b[1;3D': 'wleft', '\x1b[1;3C': 'wright', '\x1b[1;5D': 'wleft', '\x1b[1;5C': 'wright', '\x1b\x7f': 'wback' };
  const CTRL = { '\x7f': 'back', '\b': 'back', '\x01': 'home', '\x05': 'end', '\x02': 'left', '\x06': 'right', '\x15': 'clear', '\x03': 'int', '\x04': 'quit', '\r': 'enter', '\n': 'enter', '\t': 'tab', '\x17': 'wback', '\x0b': 'kill', '\x10': 'up', '\x0e': 'down' };
  function pairKeys(chunk) {
    const out = [], s = String(chunk);
    for (let i = 0; i < s.length;) {
      if (s[i] === '\x1b') { const m = /^\x1b(?:\[[0-9;]*[A-Za-z~]|O[A-Za-z]|[bf\x7f])/.exec(s.slice(i, i + 12)); if (m) { if (SEQ[m[0]]) out.push(SEQ[m[0]]); i += m[0].length; } else i++; continue; }
      const ch = String.fromCodePoint(s.codePointAt(i)); i += ch.length;
      if (CTRL[ch]) out.push(CTRL[ch]); else if (one(ch)) out.push(ch);
    }
    return out;
  }

  function pairView(state, me, { prompt = '', names = {}, color = false, width = 0 } = {}) {
    const chars = Array.from(state.text || ''), at = state.at || {}, lead = Array.from(prompt).length, mine = at[me] === undefined ? chars.length : at[me];
    const room = width ? Math.max(8, width - lead - 1) : chars.length + 1, off = mine > room - 1 ? mine - (room - 1) : 0, vis = chars.slice(off, off + room);
    const peers = (state.seen || []).filter(k => k !== me && at[k] !== undefined && at[k] - off >= 0 && at[k] - off <= vis.length).map(k => ({ id: k, pos: at[k] - off })).sort((a, b) => a.pos - b.pos || Number(a.id) - Number(b.id));
    const paint = (s, id) => { const c = COLORS[Number(id) % COLORS.length]; return color ? `\x1b[48;2;${c[0]};${c[1]};${c[2]}m\x1b[97m${s}\x1b[0m` : s; };
    let tags = '', used = 0;
    for (const p of peers) {
      const label = color ? ` ${names[p.id] || 'guest'} ` : (names[p.id] || 'guest'), n = Array.from(label).length; let start = Math.max(lead + p.pos, used ? used + 1 : 0);
      if (width) start = Math.min(start, width - 1 - n);
      if (start < (used ? used + 1 : 0)) continue;
      tags += ' '.repeat(start - used) + paint(label, p.id); used = start + n;
    }
    let line = prompt;
    for (let i = 0; i <= vis.length; i++) { const p = peers.find(q => q.pos === i); if (i === vis.length) { if (p && color) line += paint(' ', p.id); } else line += p && color ? paint(vis[i], p.id) : vis[i]; }
    return { tags, line, col: lead + mine - off };
  }

  // names of folders end in a slash. One match is finished off, with a space after a file; several go as far as they agree
  function pairFill(start, names) {
    const hits = Array.from(new Set(names.filter(n => typeof n === 'string' && n.startsWith(start) && n !== start))).sort();
    if (!hits.length) return '';
    if (hits.length === 1) return hits[0].slice(start.length) + (hits[0].endsWith('/') ? '' : ' ');
    const a = Array.from(hits[0]), b = Array.from(hits[hits.length - 1]); let n = 0; while (n < a.length && n < b.length && a[n] === b[n]) n++;
    return a.slice(0, n).join('').slice(start.length);
  }

  const pairInvite = (address, port, code) => `cli-kit pair ${address}:${port} ${code}`;
  const pairClean = text => String(text).replace(/\x1b\[[0-?]*[ -\/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)?|\x1b[^\n]?|[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/g, m => (/^\x1b\[[0-9;]*[mKABCDG]$/.test(m) ? m : ''));
  const pairName = s => (String(s === undefined || s === null ? '' : s).replace(/[^A-Za-z0-9 _.-]/g, '').trim().slice(0, 12).trim()) || 'guest';
  const pairPrompt = (user, host, cwd, home) => `${user}@${String(host).split('.')[0]} ${cwd === home ? '~' : path.basename(cwd) || '/'} % `;

  const lan = () => { for (const list of Object.values(os.networkInterfaces())) for (const a of list || []) if (a.family === 'IPv4' && !a.internal) return a.address; return '127.0.0.1'; };
  const me = () => { try { return os.userInfo().username; } catch (e) { return 'host'; } };
  const dot = (id, color) => { const c = COLORS[Number(id) % COLORS.length]; return color ? `\x1b[38;2;${c[0]};${c[1]};${c[2]}m●\x1b[0m` : '●'; };
  function clip(text) {
    const cp = require('child_process'), tries = process.platform === 'darwin' ? [['pbcopy']] : process.platform === 'win32' ? [['clip']] : [['wl-copy'], ['xclip', '-selection', 'clipboard']];
    for (const t of tries) { try { const r = cp.spawnSync(t[0], t.slice(1), { input: text, stdio: ['pipe', 'ignore', 'ignore'], timeout: 2000 }); if (!r.error && r.status === 0) return true; } catch (e) {} }
    return false;
  }
  // what Tab adds for the word before a caret: a command for the first word, a file or folder for the rest. Names that would need quoting are left out
  const PLAIN = /^[A-Za-z0-9._@%+=:,-]+\/?$/; let cmds = null;
  function complete(text, caret) {
    const fs = require('fs'), chars = Array.from(text); let s = caret; while (s > 0 && chars[s - 1] !== ' ') s--;
    const word = chars.slice(s, caret).join(''), first = !chars.slice(0, s).join('').trim();
    if (first && !word.includes('/')) {
      if (!word) return '';
      if (!cmds) { cmds = []; for (const d of (process.env.PATH || '').split(path.delimiter)) { try { for (const n of fs.readdirSync(d)) if (PLAIN.test(n)) cmds.push(n); } catch (e) {} } }
      return pairFill(word, cmds.concat(['cd']));
    }
    const cut = word.lastIndexOf('/'), dir = cut >= 0 ? word.slice(0, cut + 1) : '', base = word.slice(cut + 1), real = dir.startsWith('~/') ? path.join(os.homedir(), dir.slice(2)) : dir || '.'; let names = [];
    try { names = fs.readdirSync(real, { withFileTypes: true }).filter(e => (base.startsWith('.') || !e.name.startsWith('.')) && PLAIN.test(e.name)).map(e => { let isDir = e.isDirectory(); if (e.isSymbolicLink()) { try { isDir = fs.statSync(path.join(real, e.name)).isDirectory(); } catch (err) {} } return e.name + (isDir ? '/' : ''); }); } catch (e) {}
    return pairFill(base, names);
  }
  // one message per line, as JSON
  const wire = (sock, onMsg) => { let buf = ''; sock.setEncoding('utf8'); sock.on('data', d => { buf += d; if (buf.length > 262144) return sock.destroy(); let i; while ((i = buf.indexOf('\n')) >= 0) { const raw = buf.slice(0, i); buf = buf.slice(i + 1); let m; try { m = JSON.parse(raw); } catch (e) { continue; } if (m && typeof m === 'object') onMsg(m); } }); };
  const send = (sock, m) => { try { sock.write(JSON.stringify(m) + '\n'); } catch (e) {} };
  // the two rows of a prompt: name tags above, the line below. The cursor rests on the line
  const paintRows = (ui, v) => ui.write('\r\x1b[1A' + v.tags + '\x1b[K\r\n' + v.line + '\x1b[K\r' + (v.col ? `\x1b[${v.col}C` : ''));
  // a short word after the line, gone at the next key
  const aside = (ui, state, id, text) => ui.write('\x1b7' + `\x1b[${Math.max(0, Array.from(state.text).length - (state.at[id] || 0)) + 2}C` + text + '\x1b[K\x1b8');

  function pairHost({ on, copy = true, name, ui = process.stdout, input = process.stdin } = {}) {
    return new Promise(resolve => {
      const net = require('net'), cp = require('child_process'), fs = require('fs'), color = !process.env.NO_COLOR, dim = s => (color ? `\x1b[2m${s}\x1b[22m` : s);
      const code = Array.from(require('crypto').randomBytes(4), b => 'abcdefghjkmnpqrstuvwxyz23456789'[b % 31]).join(''), who = pairName(name || me()), names = { 0: who }, peers = {}, notes = [], hist = [];
      let state = { text: '', at: { 0: 0 }, seen: [] }, next = 1, wrong = 0, busy = false, child = null, shown = false, last = '\n', over = false, hpos = -1, stash = '', own = false;
      const quiet = () => {};
      const prompt = () => pairPrompt(me(), os.hostname(), process.cwd(), os.homedir());
      const all = m => { for (const p of Object.values(peers)) send(p.sock, m); };
      const draw = () => paintRows(ui, pairView(state, '0', { prompt: prompt(), names, color, width: ui.columns || 80 }));
      const fresh = () => { ui.write('\r\n'); draw(); };
      const sync = () => { all({ t: 'state', state }); draw(); };
      const note = (text, id) => { all({ t: 'note', text, id, names }); if (busy || !shown) return void notes.push([text, id]); ui.write('\r\x1b[1A\x1b[J' + dot(id, color) + ' ' + text + '\r\n'); fresh(); };
      const stop = why => { if (over) return; over = true; all({ t: 'bye' }); for (const p of Object.values(peers)) p.sock.end(); server.close(); if (child) child.kill('SIGTERM');
        input.off('data', onKeys); if (input.setRawMode) input.setRawMode(false); input.pause(); ui.write((shown ? '\r\x1b[1A\x1b[J' : '\r\x1b[2K') + (why || 'pair ended') + '\r\n'); resolve(0); };
      const done = exit => { if (last !== '\n') emit('\n'); child = null; busy = false; state = { text: '', at: Object.fromEntries(Object.keys(state.at).map(k => [k, 0])), seen: [] };
        if (own) { own = false; process.off('SIGINT', quiet); input.setRawMode(true); input.resume(); }
        all({ t: 'done', code: exit, prompt: prompt(), state }); for (const [text, id] of notes.splice(0)) ui.write(dot(id, color) + ' ' + text + '\r\n'); fresh(); };
      const emit = text => { if (!text) return; last = text[text.length - 1]; ui.write(text.replace(/\r?\n/g, '\r\n')); for (let i = 0; i < text.length; i += 8000) all({ t: 'out', d: text.slice(i, i + 8000) }); };
      // a whole line put in place, as history does: everyone's caret goes to its end
      const setLine = (text, id) => { const n = Array.from(text).length; state = { text, at: Object.fromEntries(Object.keys(state.at).map(k => [k, n])), seen: [id] }; };
      const special = (id, k) => {
        if (k === 'up') { if (!hist.length) return; if (hpos < 0) { stash = state.text; hpos = hist.length; } if (hpos > 0) { hpos--; setLine(hist[hpos], id); } }
        else if (k === 'down') { if (hpos < 0) return; hpos++; if (hpos >= hist.length) { hpos = -1; setLine(stash, id); } else setLine(hist[hpos], id); }
        else if (k === 'tab') { for (const ch of Array.from(complete(state.text, state.at[id] === undefined ? Array.from(state.text).length : state.at[id]))) state = pairKey(state, id, ch); }
      };
      const run = () => {
        const line = state.text; state = pairKey(state, '0', 'end'); state.seen = []; draw(); ui.write('\r\n'); all({ t: 'run', state }); busy = true; last = '\n'; hpos = -1;
        if (!line.trim()) return done(0);
        if (hist[hist.length - 1] !== line) hist.push(line);
        const cd = /^\s*cd(?:\s+(.*?))?\s*$/.exec(line);
        if (cd) { const arg = (cd[1] || '~').replace(/^(['"])(.*)\1$/, '$2'), to = arg === '~' ? os.homedir() : arg.startsWith('~/') ? path.join(os.homedir(), arg.slice(2)) : arg; try { process.chdir(to); } catch (e) { emit(`cd: no such file or directory: ${arg}\n`); return done(1); } return done(0); }
        const dec = new (require('string_decoder').StringDecoder)('utf8'), sh = process.env.SHELL || '/bin/sh';
        // through `script` the command gets a real terminal: its colors stay, and it can ask you things. Your keys go straight to it until it ends
        const real = !process.env.CLI_KIT_PAIR_PLAIN && fs.existsSync('/usr/bin/script') && (process.platform === 'darwin' ? ['-q', '/dev/null', sh, '-c', line] : process.platform === 'linux' ? ['-qefc', line, '/dev/null'] : null);
        try {
          if (real) { own = true; input.setRawMode(false); input.pause(); process.on('SIGINT', quiet); child = cp.spawn('/usr/bin/script', real, { stdio: ['inherit', 'pipe', 'pipe'] }); }
          else child = cp.spawn(sh, ['-c', line], { stdio: ['ignore', 'pipe', 'pipe'] });
        } catch (e) { emit(`could not run it: ${e.message}\n`); return done(127); }
        child.stdout.on('data', d => emit(dec.write(d))); child.stderr.on('data', d => emit(dec.write(d)));
        child.on('error', e => { emit(`could not run it: ${e.message}\n`); }); child.on('close', c => done(c === null ? 130 : c));
      };
      const onKeys = d => { for (const k of pairKeys(d)) {
        if (over) return;
        if (busy) { if (k === 'int' && child) child.kill('SIGINT'); continue; }
        if (!shown) { if (k === 'int' || k === 'quit' || k === 'q') return stop('pair ended, nobody joined'); continue; }
        if (k === 'enter') run();
        else if (k === 'quit') { if (!state.text) return stop(); state = pairKey(state, '0', 'del'); sync(); }
        else if (k === 'int') { if (!state.text) return stop(); state = pairKey(state, '0', 'clear'); state.seen = []; hpos = -1; sync(); }
        else if (EXTRA.includes(k)) { special('0', k); sync(); }
        else { state = pairKey(state, '0', k); sync(); }
      } };
      const server = net.createServer(sock => {
        let id = null; const timer = setTimeout(() => { if (id === null) sock.destroy(); }, 5000);
        sock.on('error', () => {}); sock.setNoDelay(true);
        wire(sock, m => {
          if (id === null) {
            if (m.t !== 'hello') return sock.destroy();
            if (wrong >= 5) { send(sock, { t: 'no', why: 'this invite is closed' }); return sock.end(); }
            if (m.code !== code) { wrong++; send(sock, { t: 'no', why: 'that code is not right' }); if (wrong >= 5) note('five wrong codes, so the invite is closed', '0'); return sock.end(); }
            if (Object.keys(peers).length >= SEATS) { send(sock, { t: 'no', why: 'it is full' }); return sock.end(); }
            clearTimeout(timer); id = String(next++); names[id] = pairName(m.name); peers[id] = { sock }; state.at[id] = Array.from(state.text).length;
            send(sock, { t: 'welcome', id, host: who, names, prompt: prompt(), state, busy });
            if (!shown) { shown = true; all({ t: 'note', text: `${names[id]} joined`, id, names }); ui.write('\r\x1b[2K' + dot(id, color) + ` ${names[id]} joined\r\n`); fresh(); }
            else note(`${names[id]} joined`, id);
            return;
          }
          if (busy) return;
          if (m.t === 'key' && (MOVES.includes(m.k) || one(m.k))) { state = pairKey(state, id, m.k); sync(); }
          else if (m.t === 'key' && EXTRA.includes(m.k)) { special(id, m.k); sync(); }
          else if (m.t === 'ask' && state.text.trim()) { draw(); aside(ui, state, '0', dim(`${names[id]} asks to run it`)); }
        });
        sock.on('close', () => { clearTimeout(timer); if (id === null || over || !peers[id]) return; delete peers[id]; delete state.at[id]; state.seen = state.seen.filter(k => k !== id); note(`${names[id]} left`, id); if (!busy) sync(); });
      });
      server.on('error', e => { ui.write(`cli-kit pair could not listen: ${e.message}\n`); resolve(1); });
      server.listen(0, on || '0.0.0.0', () => {
        const invite = pairInvite(on || lan(), server.address().port, code), copied = copy && clip(invite);
        ui.write((copied ? (color ? '\x1b[32m✔\x1b[0m' : '✔') + ' invite copied' : 'send this to the other person:') + '\r\n  ' + dim(invite) + '\r\n  ' + dim('waiting for someone to join…'));
        input.setRawMode(true); input.resume(); input.setEncoding('utf8'); input.on('data', onKeys);
      });
    });
  }

  function pairJoin(address, port, code, { name, ui = process.stdout, input = process.stdin } = {}) {
    return new Promise(resolve => {
      const net = require('net'), color = !process.env.NO_COLOR, dim = s => (color ? `\x1b[2m${s}\x1b[22m` : s);
      let id = null, host = 'host', names = {}, prompt = '', state = { text: '', at: {}, seen: [] }, busy = false, over = false, shown = false;
      const draw = () => paintRows(ui, pairView(state, id, { prompt, names, color, width: ui.columns || 80 }));
      const fresh = () => { ui.write('\r\n'); draw(); shown = true; };
      const stop = (why, exit) => { if (over) return; over = true; sock.destroy(); input.off('data', onKeys); if (input.setRawMode) input.setRawMode(false); input.pause(); ui.write((shown && !busy ? '\r\x1b[1A\x1b[J' : id === null ? '' : '\r\n') + why + '\r\n'); resolve(exit); };
      const onKeys = d => { for (const k of pairKeys(d)) {
        if (over) return;
        if (k === 'int' || k === 'quit') return stop('you left', 0);
        if (id === null || busy) continue;
        if (k === 'enter') { draw(); if (state.text.trim()) { send(sock, { t: 'ask' }); aside(ui, state, id, dim(`asked ${host} to run it`)); } else aside(ui, state, id, dim(`only ${host} can run it`)); }
        else if (k !== 'clear') send(sock, { t: 'key', k });
      } };
      const sock = net.connect({ host: address, port: Number(port), timeout: 5000 });
      sock.setNoDelay(true);
      sock.on('timeout', () => { if (id === null) stop(`Could not reach ${address}:${port}. Are you both on the same Wi-Fi?`, 1); else sock.setTimeout(0); });
      sock.on('error', () => stop(id === null ? `Could not reach ${address}:${port}. Are you both on the same Wi-Fi?` : 'pair ended', id === null ? 1 : 0));
      sock.on('close', () => stop('pair ended', 0));
      sock.on('connect', () => { sock.setTimeout(0); send(sock, { t: 'hello', code, name: pairName(name || me()) }); });
      wire(sock, m => {
        if (over) return;
        if (m.t === 'no') return stop(`Could not join: ${pairClean(String(m.why)).slice(0, 80)}.`, 1);
        if (m.t === 'welcome') { id = String(m.id); host = pairName(m.host); names = m.names || {}; prompt = pairClean(String(m.prompt || '')); state = m.state; busy = !!m.busy;
          ui.write(dot('0', color) + ` joined ${host}'s terminal\r\n  ` + dim(`type with them. Enter asks ${host} to run the line`) + '\r\n'); if (!busy) fresh(); return; }
        if (id === null) return;
        if (m.t === 'state') { state = m.state; if (!busy) draw(); }
        else if (m.t === 'run') { state = m.state; draw(); ui.write('\r\n'); busy = true; shown = false; }
        else if (m.t === 'out') ui.write(pairClean(String(m.d)).replace(/\r?\n/g, '\r\n'));
        else if (m.t === 'done') { busy = false; prompt = pairClean(String(m.prompt || '')); state = m.state; fresh(); }
        else if (m.t === 'note') { names = m.names || names; if (String(m.id) === id) return; const text = dot(m.id, color) + ' ' + pairClean(String(m.text)).slice(0, 80); if (busy || !shown) ui.write(text + '\r\n'); else { ui.write('\r\x1b[1A\x1b[J' + text + '\r\n'); fresh(); } }
        else if (m.t === 'bye') stop('pair ended', 0);
      });
      input.setRawMode(true); input.resume(); input.setEncoding('utf8'); input.on('data', onKeys);
    });
  }

  async function main(args = process.argv.slice(2)) {
    const flag = n => { const i = args.indexOf(n); if (i < 0) return undefined; const v = args[i + 1]; args.splice(i, 2); return v === undefined ? '' : v; };
    if (args[0] === '--help' || args[0] === '-h') { console.log('Multiplayer terminal: someone on your Wi-Fi joins your command line, with their own caret and name tag. Only you can run the line.\n\n  cli-kit pair                            prints a join command and copies it\n  cli-kit pair 192.168.1.24:51234 k7mq    joins, from the other machine\n  cli-kit pair --as Alex ...              the name on your tag\n\nIn the line: arrows, up and down for earlier lines, Tab for commands and file names. A guest\'s Enter asks the host to run it.\nNothing leaves your network and nothing is encrypted, so use it on a network you trust.'); return 0; }
    const name = flag('--as'), on = flag('--on'), copy = !args.includes('--no-copy'), rest = args.filter(a => !a.startsWith('--'));
    if (!process.stdout.isTTY || !process.stdin.isTTY || !process.stdin.setRawMode) { console.error('cli-kit pair needs a terminal.'); return 1; }
    if (!rest.length) return pairHost({ on, copy, name });
    const m = /^(.+):(\d{1,5})$/.exec(rest[0]);
    if (!m || !rest[1]) { console.error('To join, paste the whole command the host sent, like:\n\n  cli-kit pair 192.168.1.24:51234 k7mq'); return 1; }
    return pairJoin(m[1], m[2], rest[1], { name });
  }

  module.exports = { pairKey, pairKeys, pairView, pairFill, pairInvite, pairClean, pairName, pairPrompt, pairHost, pairJoin, main };
  if (require.main === module) main().then(code => process.exit(code || 0));
})();
