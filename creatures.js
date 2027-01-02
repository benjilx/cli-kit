#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Six glitch creatures, three rows each: zombie, yeti, mummy, cyclops, monster, devil
// Watch them:  node creatures.js          around a command:  node creatures.js zombie npm test
//   creatureLines(kind, t, { text, said, end, bg, color })     three lines, 51 wide, t seconds in. end is when the job was done
(function () {
  'use strict';
  const { sheet, sheetRun, sheetWords } = require('./sheet.js');
  const { paint, rnd, near, clamp, ease, mod, hyp, sin, WHITE, RED, CYAN, GOLD, GREEN, GRAY } = require('./glitch.js').glitchPen;
  const { picture, ground, part, mix, dim, HOLE, BROWN, TAN } = require('./safari.js').safariPen;
  const { cos, abs, floor, max, min, PI } = Math, ORANGE = [255, 146, 48], bump = (v, a, b) => sin(PI * clamp((v - a) / (b - a)));
  const puff = (B, x, y, l, n, wide, high, ink, seed = 0) => { if (l > 0 && l < 1) for (let i = 0; i < n; i++) { const s = (i + .5) / n * 2 - 1, k = .6 + .4 * rnd(i, seed); B.oval(x + s * wide * (.3 + .7 * l), y - (1 - .5 * abs(s)) * high * k * 4 * l * (1 - l), .8, .8, ink); } };
  // dot by dot, from a list of rows. a dot in the text is a gap
  const dots = (M, x0, y0, rows, ink) => M.fill((x, y) => { const r = rows[near(y - y0)], c = r && r[near(x - x0)]; return !!c && c !== '.'; }, ink);
  const BONES = ['..wwwwwww..', '..w..w..w..', '..wwwwwww..', '...w.w.w...', '.wwwwwwwww.', '.w...w...w.', '.w.wwwww.w.', '.w...w...w.', '...wwwww...', '...w...w...', '...w...w...', '..ww...ww..'];
  const SHY = ['..wwwwwww..', '..w..w..w..', '..wwwwwww..', '...w.w.w...', '.wwwwwwwww.', 'w....w....w', 'w..wwwww..w', '.w...w...w.', '..wwwwwww..', '...w...w...', '....w.w....', '..ww...ww..'];
  const DRAW = {
    zombie(t, u) { // up out of the ground, one after another, and off to work
      const LIFE = 3.9, X0 = -21, SKIN = [104, 222, 92], SHIRT = [112, 136, 190], LEGS = [150, 104, 70], M = picture(), B = M.at(0, 0), s = u < 0 ? t : t - u;
      for (const i of [0, 1, 2]) { const k = s / LIFE + i / 3 + .12, q = k - floor(k), out = part(q, .09, .2), w = clamp((q - .19) / .81), f = w * 30, x = X0 + w * 60 + .8 * sin(f * 2), deep = 12 - 4.2 * part(q, 0, .035) - 7.8 * out;
        const fall = u < 0 ? 0 : clamp((u - .03 - .06 * i) / .24) ** 2, sink = u < 0 ? 0 : part(u, .4, .56), A = M.at(x, 5 + deep - 1.5 * fall + 12 * sink, (.1 + .11 * sin(f)) * out * (1 - fall) - PI / 2 * fall), nod = .35 * sin(f + 1), wob = .6 * sin(f * 1.5);
        A.eye(2.2, -8.8 + nod, .7).oval(1.2, -8.4 + nod, 2.5, 2.1, SKIN);
        for (const o of [0, 1]) { const g = o ? .9 : 0, hx = mix(1.4 + o * 1.6, 6.6 - g, out), hy = mix(-12.6 + o * 1.8 + .5 * sin(t * 24 + o * 2) * (1 - out), -6.6 + o * 2.6 + wob * (o ? -1 : 1), out); A.path([[.4, -5.6 + g], [hx, hy], [hx + .9 * out, hy + 1.1 * out]], .72, o ? dim(SKIN, .7) : SKIN); }
        A.line(0, -5.4, -.4, -3.4, 1.65, SHIRT); A.path([[-.2, -2.6], [.3 + 1.4 * cos(f), -1.5], [2.5 * cos(f), -.3 - 1.3 * max(0, sin(f))]], .8, LEGS).path([[-.5, -2.6], [-.4 - 1.5 * cos(f), -1.4], [-.8 - 2.5 * cos(f), -.2]], .8, dim(LEGS, .7));
        if (u < 0 && q > .01 && q < .24) { B.oval(X0, 5, 5.5, 1.9 * part(q, .01, .05) * (1 - part(q, .2, .24)), BROWN); for (let j = 0; j < 7; j++) { const c = t * 3 + j / 7, l = c - floor(c); B.oval(X0 + (rnd(floor(c), j) - .5) * 20 * l, 4 - 22 * l * (1 - l) * rnd(j, floor(c)), .75, .75, j % 3 ? BROWN : TAN); } } }
      if (u > .53) { const v = u - .54, h = part(v, 0, .12), sway = 1.7 * sin(v * 5.2), y = 11 * (1 - h), H = M.at(0, y); 
        for (let i = 0; i < 4; i++) { const c = .9 * sin(v * 13 - i * .9); H.line(sway - 2.4 + i * 1.6, -.6, sway * 1.3 - 4 + i * 2.7, -4.5 + (i % 3 ? -.5 : .5) + c * .7, .62, SKIN); } H.line(sway + 1.6, .6, sway + 5.2, -1 + .5 * sin(v * 9), .7, SKIN).oval(sway, .3, 3, 1.8, SKIN).line(sway, 1, 0, 6, 1.5, SKIN); B.oval(0, 5, 6.4, 1.7 * h, BROWN); puff(B, 0, 4.6, v / .4, 8, 15, 6, BROWN, 3); }
      const pic = M.show(); return (x, y) => (y < 5 && pic(x, y)) || ground(x, y); },
    yeti(t, u) { // it scoops, it throws, and it does not miss
      const S = 2.4, ICE = [110, 196, 255], FIST = [40, 120, 214], HIT = 27, L = -17, R = -6, M = picture(), B = M.at(0, 0), at = s => { const k = s / S + .2, q = k - floor(k); return { q, x: q < .3 ? mix(L, R, q / .3) : q < .62 ? R : mix(R, L, clamp((q - .62) / .36)), mv: q < .3 || q > .62 ? 1 : 0, hop: (q < .3 ? q : q - .62) / .09, wind: part(q, .3, .4) * (1 - part(q, .45, .49)), fling: part(q, .45, .49) * (1 - part(q, .53, .6)), fly: (q - .47) / .1, look: q < .3 || q > .96 ? 1 : q < .62 ? 1 : -1 }; };
      let p = at(u < 0 ? t : t - u), beat = 0; if (u >= 0) { const g = part(u, 0, .24); p = { q: 0, x: mix(p.x, -3, g), mv: u < .24 ? 1 : 0, hop: u / .1, wind: 0, fling: 0, fly: -1, look: 0 }; beat = part(u, .26, .34); }
      const step = mod(floor(p.hop * 2), 2), x0 = near((p.x - 7.5 + .5) / 2) * 2 - .5, cx = x0 + 7.5, y0 = -5.5, roar = beat && mod(u, 1.5) < 1.05, swing = p.mv ? sin(PI * p.hop) : 0;
      const arm = (s, hx, hy, c = WHITE) => B.oval(cx + hx * s, hy, 1.9, 1.7, [...FIST, 40]).path([[cx + 6.4 * s, 1.4], [cx + (6.4 + (hx - 6.4) * .55 + 1.2) * s, mix(1.4, hy, .5) + .4], [cx + hx * s, hy]], 1.35, c);
      let rx = 11 + 1.2 * swing, ry = 2.6 - 1.4 * max(0, swing), lx = 11 - 1.2 * swing, ly = 2.6 + 1.4 * min(0, swing); if (u < 0) { rx = mix(mix(rx, 9.5, p.wind), 15, p.fling); ry = mix(mix(ry, -2.4, p.wind), -.4, p.fling); ly = mix(ly, -1, p.fling * .5 + p.wind); } if (beat) { const d = .5 + .5 * sin(u * 21); rx = mix(rx, mix(4.4, 11, d), beat); ry = mix(ry, mix(3, -3.4, d), beat); lx = mix(lx, mix(11, 4.4, d), beat); ly = mix(ly, mix(-3.4, 3, d), beat); }
      if (u < 0 && p.q > .31 && p.q < .47) { const r = 2.6 * part(p.q, .31, .38); B.oval(cx + rx + 3, max(-3, ry - 1.4), r, r, CYAN); } if (p.fly > 0 && p.fly < 1) { const x = mix(cx + 15, HIT, p.fly), y = -1.6 - 1.6 * sin(PI * p.fly); B.oval(x, y, 2.6, 2.5, CYAN); for (let i = 1; i < 5; i++) B.oval(x - i * 2.6, y + (rnd(i, floor(t * 30)) - .5) * 3, .8, .8, WHITE); }
      arm(1, rx, ry); arm(-1, lx, ly); const blink = !roar && mod(t + .7, 2.1) > 2, ROWS = ['.....wwwwww.....', '...wwwwwwwwww...', '..wwwwwwwwwwww..', '..wwwwwwwwwwww..', '.ww.bbbbbbbb.ww.', 'www.bbbbbbbb.www', 'www.bbbbbbbb.www', 'www.bbbbbbbb.www', roar ? 'wwwww......wwwww' : 'wwwwwwwwwwwwwwww', roar ? 'wwwww.w..w.wwwww' : 'wwwwww....wwwwww', p.mv && step ? '.wwwwwwwwwwwwww.' : '.wwwwww..wwwwww.', p.mv ? step ? '.bbbb...........' : '...........bbbb.' : '.bbbb......bbbb.'];
      M.fill((x, y) => { const n = near(y - y0), m = near(x - x0), r = ROWS[n], c = r && r[m]; if (!c || c === '.') return false; const e = m - 5 - p.look, f = m - 9 - p.look; return !((n === 5 || n === 6) && ((e > -1 && e < 2) || (f > -1 && f < 2)) && !(blink && n === 5)); }, (x, y) => ROWS[near(y - y0)][near(x - x0)] === 'b' ? [...ICE, y - y0 < 8 ? 3 : -9] : WHITE);
      if (p.mv) for (let i = 0; i < 7; i++) { const c = t * 3 + i / 7, l = c - floor(c); B.oval(cx + (i % 2 ? 1 : -1) * (7 + 10 * l), 4.8 - 7 * l * (1 - l) * 2 * rnd(floor(c), i), .8, .8, WHITE); }
      const since = u < 0 ? p.q - .57 : -1, slush = since > 0 ? part(since, 0, .02) * (1 - part(since, .36, .42)) : 0; if (since > 0 && since < .16) { const l = since / .16; for (let i = 0; i < 11; i++) { const g = PI * (.55 + .9 * i / 10); B.oval(HIT + 17 * l * cos(g), -2 + 8 * l * sin(g) + 7 * l * l, .85, .85, i % 3 ? CYAN : WHITE); } }
      if (slush > .03) { B.oval(29, -2, 2.6 * slush, 3.6 * slush, CYAN); for (const [i, x] of [27.5, 29.5].entries()) B.line(x, -2, x, mix(-1, [2.6, 4.4][i], part(since, .02, .3)), .9 * slush, CYAN); }
      const pic = M.show(); return (x, y) => { const c = pic(x, y); if (c) return c; if (y > 5) return [...ICE, 0]; for (let i = 0; i < 16; i++) { const X = mod(rnd(i, 1) * 66 - t * (16 + 16 * rnd(i, 2)), 66) - 33, Y = mod(rnd(i, 3) * 12 + t * (3 + 4 * rnd(i, 4)), 12) - 6; if (hyp(x - X, y - Y) < .7) return [...dim(ICE, .8), 0]; } return null; }; },
    mummy(t, u) { // it comes undone on the way there, and gets wrapped on the way back
      const S = 2.9, I = [240, 222, 180], PEG = -27, L = -15, R = 20, at = s => { const k = s / S + .1, q = k - floor(k), g = q < .44 ? ease(q / .44) : q < .52 ? 1 : 1 - ease((q - .52) / .48); return { g, dizzy: bump(q, .42, .54) }; };
      const M = picture(), B = M.at(0, 0); let p = at(u < 0 ? t : t - u), x = mix(L, R, p.g), bare = 0, gone = 0; if (u >= 0) { const a = part(u, 0, .26); x = mix(x, 9, a); p = { g: mix(p.g, 1, a), dizzy: 0 }; bare = u > .24; gone = part(u, .24, .6); }
      const turn = x * .36 + 3.9 + (u < 0 ? 0 : u * 22), wide = 1 - .25 * p.g, lean = .16 * sin(t * 15) * p.dizzy, drop = gone ** 2, face = cos(turn), side = sin(turn);
      if (bare) { const v = u - .24, shake = v < .9 ? near(.8 * sin(v * 44) * clamp(1.2 - v)) : near(.55 * sin(v * 16)), look = v > .2 && v < .42 ? -1 : v > .42 && v < .64 ? 1 : 0, rows = (v > .7 ? SHY : BONES), x0 = 3.5; dots(M, x0 + (v > .2 ? look : shake), -5.5, rows.slice(0, 4), WHITE); dots(M, x0 + shake * (v < .2 ? 1 : 0), -1.5, rows.slice(4, 9), WHITE); dots(M, x0 + shake, 3.5, rows.slice(9), WHITE); }
      else { const x0 = near((x - 5) / 2) * 2 - .5, out = clamp(abs(side) * 1.4 - .2), long = near(5 * out), e0 = near(side * 1.4), eyes = face > .1, WRAP = ['...cccccc...', '..cccccccc..', '..cccccccc..', '..cccccccc..', '...cccccc...', '.cccccccccc.', 'cccccccccccc', out > .3 ? '..cccccccc..' : 'cc.cccccc.cc', out > .3 ? '..cccccccc..' : 'cc.cccccc.cc', '..cccccccc..', '...cccccc...', '...ccc.ccc..'];
        M.fill((X, Y) => { const n = near(Y + 5.5), m = near(X - x0 - (p.dizzy && n < 5 ? 1.2 * sin(t * 15) * p.dizzy : 0)); if (n < 0 || n > 11) return false; if ((n === 5 || n === 6) && out > .3 && m > -1 - long && m < 12 + long) return m < 1 || m > 10 || n === 6 || mod(m + turn * 3, 5) > .9; if (WRAP[n][m] !== 'c') return false; if (n < 5) return !(eyes && (n === 2 || n === 3) && ((m > 2 + e0 && m < 5 + e0) || (m > 6 + e0 && m < 9 + e0))); return m < 2 || m > 9 || mod(m * .5 + n + turn * 3, 3.5) > .95; }, [...I, 20]); }
      { const end = bare ? mix(x - 2, -14, gone) : x - 3 * wide, y1 = bare ? mix(1, 4.3, drop) : 1.4, n = 22; for (let i = 0; i < n; i++) { const a = i / n, b = (i + 1) / n, Y = v => mix(-1.6, y1, v) + (1.5 * sin(v * 11 - t * 13) + 1.6) * sin(PI * v) * (1 - .8 * drop); B.line(mix(PEG, end, a), Y(a), mix(PEG, end, b), Y(b), .5 + .5 * abs(cos(a * 9 - t * 7)), dim(I, .72)); } B.line(PEG, -3.4, PEG, 5, 1, BROWN); }
      if (!bare) for (let i = 0; i < 5; i++) { const c = t * 3.4 + i / 5, l = c - floor(c); B.oval(x + (rnd(floor(c), i) - .5) * 24 * (.4 + l), 4.8 - 4 * l * rnd(i, floor(c)), .7, .7, TAN); }
      return M.show((X, Y) => ground(X, Y)); },
    cyclops(t, u) { // whatever lands in front of it is lunch
      const HOP = .46, P = [-20, -6, 8, 22, 8, -6], INK = [CYAN, ORANGE, RED, GOLD, [255, 120, 190]], M = picture(), B = M.at(0, 0), s = u < 0 ? t : t - u, k = s / HOP + .1, n = floor(k), q = k - n, spot = i => P[mod(i, 6)], I = [176, 222, 44];
      const p = clamp((q - .2) / .8), to = Math.sign(spot(n + 1) - spot(n)), since = (q + (u < 0 ? 0 : 9)) * HOP; let x = mix(spot(n), spot(n + 1), p), h = 2.4 * sin(PI * p), sq = q > .02 && q < .14 ? 1 : 0, mouth = p > .15 && p < .97 ? 2 : 0, look = 2 * to, fat = 0, shut = false;
      if (u >= 0) { const g = clamp(u / .24), v = u - .24; x = mix(x, -4, ease(g)); h = h * (1 - g) + 2 * sin(PI * g); look = near(mix(look, 0, g)); mouth = 0; sq = v > 0 && v < .1 ? 1 : 0; fat = v > .02 && v < .36 ? 1 : 0; if (v > .34 && v < .74) { mouth = 1; shut = true; } if (v > .84) { look = near(2.3 * sin((v - .84) * 5)); shut = mod(v, .8) > .72; } }
      const x0 = near((x - 7) / 2) * 2 - .5 + .0, air = h > .9, y0 = -3.5 - (air ? 2 : 0);
      const ROWS = ['.tt..........tt.', air ? '.ttt........ttt.' : '.ttt.cccccc.ttt.', '.cc..wwwwww..cc.', 'ccc.wwwwwwww.ccc', 'ccc.wwwwwwww.ccc', 'ccc..wwwwww..ccc', ['cccccccccccccccc', 'cccccc....cccccc', 'cccc........cccc'][mouth], ['cccc........cccc', 'cccccc....cccccc', 'cccc........cccc'][mouth], '.cccccccccccccc.', air ? '..cccc....cccc..' : '...ccc....ccc...'];
      if (shut) { ROWS[2] = '.cccccccccccccc.'; ROWS[3] = 'cccccccccccccccc'; ROWS[4] = 'ccc..........ccc'; ROWS[5] = 'cccccccccccccccc'; }
      M.fill((X, Y) => { const r = near(Y - y0), m = near(X - x0), c = ROWS[r] && ROWS[r][m]; if (fat && (m === -1 || m === 16) && r > 3 && r < 8) return true; if (!c || c === '.') return false; return shut || !((r === 3 || r === 4) && m > 6 + look && m < 9 + look); }, (X, Y) => { const c = (ROWS[near(Y - y0)] || '')[near(X - x0)]; return c === 'w' ? [...WHITE, 2] : c === 't' ? [255, 226, 160] : I; });
      const block = (i, y) => { const bx = near(spot(i) / 2) * 2, by = near(y); M.fill((X, Y) => abs(X - bx) < 3.1 && abs(Y - by) < 2.1, INK[mod(i, 5)]); };
      if (u < 0) { block(n + 1, 3); const f = clamp((q - .2) / .7); if (f > 0) block(n + 2, mix(-8, 3, f * f)); if (since < .3) for (let i = 0; i < 9; i++) { const l = since / .3, g = PI * (1.05 + .9 * i / 8); B.oval(spot(n) + 19 * l * cos(g), 2 + 10 * l * sin(g) + 9 * l * l, .9, .9, INK[mod(n, 5)]); } }
      else if (u < .2) block(n + 1, 3 + 20 * u); if (u > .54 && u < 1.6) for (let i = 0; i < 6; i++) { const l = (u - .56 - i * .07) / .6; if (l > 0 && l < 1) B.oval(x + 9 + 19 * l, 2.4 - 6 * l + 1.1 * sin(l * 9 + i), 1.5 * (1 - l) + .5, 1.4 * (1 - l) + .5, GREEN); }
      return M.show((X, Y) => ground(X, Y)); },
    monster(t, u) { // one swing, one bug
      const P = 1.05, CX = -16, HIT = 11, SKIN = [255, 78, 62], HORN = [255, 226, 160], HAIR = [150, 98, 62], CLUB = TAN, M = picture(), B = M.at(0, 0), k = (u < 0 ? t : t - u) / P + .55, n = floor(k), q = k - n, v = u - .3;
      let up = part(q, .24, .46) * (1 - clamp((q - .88) / .12) ** 2), since = q * P, flat = 0; if (u >= 0) { up *= 1 - clamp(u / .16) ** 2; flat = part(u, .2, .36); since = q < .3 && u < .16 ? q * P + u : u - .16; }
      const hit = since >= 0 && since < .14, x0 = near((CX - 9 + (hit ? 2 * (mod(floor(t * 30), 2) ? 1 : 0) : 0)) / 2) * 2 - 1.5 + 0, bx = v < 0 ? 40 : v < 1 ? mix(36, 3, v) : 3 + 7 * (.5 - .5 * cos((v - 1) * 4)), seen = v > .3, look = u < 0 || !seen ? 1 : bx < 8 ? 1 : 2, open = u < 0 ? q < .3 || q > .86 : u < .5;
      const ROWS = ['.tt..............tt.', '.ttt............ttt.', '..tt.rrrrrrrrrr.tt..', '....rrrrrrrrrrrr....', 'hhrrrrrrrrrrrrrrrrhh', 'hhrrrrrrrrrrrrrrrrhh', 'hhrrrrrrrrrrrrrrrrhh', 'hhrrrrrrrrrrrrrrrrhh', 'hhrr............rrhh', open ? '.hrr..ww....ww..rrh.' : '.hrrrrwwrrrrwwrrrrh.', open ? '..rr..ww....ww..rr..' : '..rrrrwwrrrrwwrrrr..', '...rrrwwrrrrwwrrr...'], EYES = [[4, 4, 5], [5, 4, 7], [6, 5, 7]];
      M.fill((X, Y) => { const r = ROWS[near(Y + 5.5)], m = near(X - x0), c = r && r[m], g = look - 1; if (!c || c === '.') return false; return !EYES.some(([n, l, h]) => near(Y + 5.5) === n && ((m >= l + g && m <= h + g) || (m >= 19 - h + g && m <= 19 - l + g))); }, (X, Y) => { const c = ROWS[near(Y + 5.5)][near(X - x0)]; return c === 'w' ? [...WHITE, 9] : c === 't' ? [...HORN, 8] : c === 'h' ? [...HAIR, 7] : [...SKIN, 5]; });
      const hx = CX + 13, hy = mix(mix(1.6, -.4, up), 3.6, flat), a = mix(mix(.13, -.9, up), 0, flat), L = mix(17, 7, up), wob = up > .9 ? .5 * sin(t * 40) : 0, tx = hx + L * cos(a), ty = hy + L * sin(a) * .8 + wob;
      B.oval(hx, hy, 2.1, 1.9, [...SKIN, 6]); for (const [s, o] of [[.5, -1], [.66, 1], [.82, -1], [.98, 1]]) { const g = .9 + up * .4; M.fill(((p, q) => (X, Y) => abs(X - p) < .6 && abs(Y - q) < .6)(near(mix(hx, tx, s) - .5) + .5, near(mix(hy, ty, s) + o * g - .5) + .5), HOLE); }
      B.path([0, .3, .55, 1].map(s => [mix(hx, tx, s), mix(hy, ty, s)]), i => [.8, 1.5, 2.1][i] + up * .7, [...CLUB, 4]);
      const step = mod(floor(t * 14), 2), BUG = ['g..g....', '.gg.ggg.', 'gggggggg', step ? 'g.g..g.g' : '.g.gg.g.'], bug = (x, y) => { const b0 = near((x - 4) / 2) * 2 + .5; dots(M, b0, y, BUG, [...GREEN, 9]); };
      if (u < 0) { bug(mix(34, HIT, clamp(q / .98)), 2.5); }
      else if (v > 0) bug(bx, bx > 15 ? 2.5 : -1.5);
      if (since >= 0 && since < .34) { const l = since / .34; for (let i = 0; i < 11; i++) { const g = PI * (1.06 + .88 * i / 10); B.oval(HIT + 17 * l * cos(g), 3 + 19 * l * sin(g) + 15 * l * l, .85, .85, i % 3 ? GREEN : TAN); } }
      if (u < 0 && q < .62) B.oval(HIT, 4.9, 6 * (1 - part(q, .4, .62)), .9, GREEN);
      return M.show((X, Y) => ground(X, Y)); },
    devil(t, u) { // a program that runs in the background is called a daemon
      const P = 1.3, SPOT = [-14, 8, -5, 4], I = [178, 98, 255], D = dim(I, .7), FORK = [255, 70, 84], M = picture(), k = (u < 0 ? t : t - u) / P + .3, n = floor(k), q = k - n; let cx = SPOT[mod(n, 4)], out = part(q, 0, .17) * (1 - part(q, .76, .94)), jab = bump(q, .24, .44) + bump(q, .46, .66), glee = q > .2 && q < .74 ? 1 : 0, surge = jab, v = -1;
      if (u >= 0) { v = u - .3; if (v < 0) out *= 1 - part(u, 0, .16); else { cx = -3; out = part(v, 0, .2); } jab = v > 0 ? bump(v, .1, .4) : 0; glee = v > .15 ? 1 : 0; surge = 1.5 * bump(u, 0, .6) ; }
      const ha = glee && mod(t, .2) < .1 && !(v > .9 && mod(v, 1.6) > 1.1), x0 = near((cx - 8) / 2) * 2 + .5, y0 = -5.5 + 13 * (1 - out), wink = v > .55 && mod(v - .55, 1.7) < .4, mid = x0 + 7.5;
      const ROWS = ['vv............vv', 'vvv..........vvv', '.vvv.vvvvvv.vvv.', '..vvvvvvvvvvvv..', '.vv.vvvvvvvv.vv.', wink ? '.vvv..vvvvvvvvv.' : '.vvv..vvvv..vvv.', wink ? '.vvv..vvvv....v.' : '.vvv..vvvv..vvv.', '.vvvvvvvvvvvvvv.', ...(ha ? ['.vv..........vv.', '.vvv........vvv.', '..vvv......vvv..'] : ['.vv.vvvvvvvv.vv.', '.vvv........vvv.', '..vvvv....vvvv..']), '...vvvvvvvvvv...'];
      dots(M, x0, near(y0 + .5) - .5, ROWS, [...I, 6]);
      const B = M.at(0, 0), fx = x0 + 19, fy = y0 - 2.4 * jab + 1, F = ['f..ff..f', 'f..ff..f', 'f..ff..f', 'ffffffff', '.ffffff.', '...ff...', '...ff...', '...ff...', '...ff...', '...ff...', '...ff...', '...ff...', '...ff...'];
      if (out > .02) { dots(M, fx, near(fy + .5) - .5, F, [...FORK, 5]); const w = sin(t * 7); B.line(mid - 13.6, y0 + 3.6 + w, mid - 13.6, y0 + 4 + w, 1.3, I).path([[mid - 5, y0 + 10], [mid - 10.5, y0 + 10], [mid - 13.4, y0 + 5 + w]], .7, D); }
      const pic = M.show(), T = t * 7, low = u < 0 ? 1 : mix(1, .75, part(u, .4, .8)), flame = X => { const near_ = 1 - .95 * out * clamp(2.3 - abs(X - mid - 4) / 9), w = .5 + .5 * sin(X * .62 + T * .9) * sin(X * .23 - T * .6), z = .5 + .5 * sin(X * 1.25 - T * 1.7); return (1.6 + (4.6 * w + 1.5 * z) * (1 + .8 * surge)) * near_ * low; };
      return (X, Y) => { const h = flame(X), y = 6 - Y; if (y < h) return y < h * .5 - .9 ? [...GOLD, 61] : y > 4.6 && y > h * .62 ? [...RED, 60] : [...ORANGE, 62]; const c = pic(X, Y); if (c) return c; for (let i = 0; i < 9; i++) { const c = t * 1.5 + i / 9, l = c - floor(c), sx = (rnd(floor(c), i + 30) - .5) * 58 + 1.5 * sin(l * 8 + i); if (hyp(X - sx, Y - 4 + 10 * l) < .75) return [...(i % 2 ? ORANGE : RED), 0]; } return null; }; },
  };
  const TEXT = { zombie: ['Stopping processes', 'Processes stopped'], yeti: ['Freezing versions', 'Versions frozen'], mummy: ['Unpacking files', 'Files unpacked'], cyclops: ['Clearing cache', 'Cache cleared'], monster: ['Fixing errors', 'Errors fixed'], devil: ['Starting daemon', 'Daemon running'] };
  const CREATURES = Object.keys(DRAW), WAIT = .5, FULL = 6, WIDE = 51, HIGH = 35;
  // the picture tears now and then, and once more when it is done. After that it stays calm, but it never freezes
  function put(s, row, kind, t, { text = TEXT[kind][0], said = TEXT[kind][1], end = null } = {}) {
    const u = end !== null && t >= end ? t - end : -1, i = CREATURES.indexOf(kind), torn = u >= 0 ? u < .12 : mod(floor(t * 12) + i * 5 + 8, 19) < 2;
    paint(s, row, 0, DRAW[kind](t, u), { t, i: i + 111, torn, shaky: u < 0 ? .7 : .7 * clamp(1.4 - u) });
    if (u >= WAIT) { s.say(32, row + 1, '✔', GREEN); s.say(34, row + 1, said, WHITE); } else s.say(32, row + 1, text, WHITE);
  }
  function creatureLines(kind, t, o = {}) { const s = sheet(WIDE, 3); put(s, 0, kind, t, o); return s.lines(o); }
  // all six under each other, with their names if the window is tall enough. They stop together
  function creatureAll(t, o = {}) { const tall = o.tall !== false, s = sheet(WIDE, tall ? HIGH : 23); CREATURES.forEach((k, i) => { const row = i * (tall ? 6 : 4); if (tall) s.say(0, row, k, GRAY); put(s, row + (tall ? 2 : 0), k, t, { end: FULL }); }); return s.lines(o); }
  async function main(args = process.argv.slice(2)) {
    const kind = args[0], cmd = args.slice(1);
    if (kind === '--help' || kind === '-h') { console.log(`Six glitch creatures: ${CREATURES.join(', ')}.\n\n  cli-kit creatures                     all six\n  cli-kit creatures zombie npm test     runs it, and the zombies drop when it is done`); return 0; }
    if (!kind) { const tall = (process.stdout.rows || 24) > HIGH; return sheetRun('creatures', [], { rows: tall ? HIGH : 23, cols: WIDE, seconds: 8.4, draw: (t, o) => creatureAll(t, { ...o, tall }) }); }
    if (!DRAW[kind]) { console.error(`No creature called "${kind}" here. Try one of these: ${CREATURES.join(', ')}`); return 1; }
    return sheetRun('creatures', cmd, { rows: 3, cols: WIDE, hold: 1.8, keep: false, seconds: 8.4, draw: (t, o) => creatureLines(kind, t, { ...o, end: cmd.length ? (o.ok ? o.end : null) : FULL }) });
  }
  module.exports = { CREATURES, creatureLines, creatureAll, main };
  if (require.main === module) main(sheetWords(process.argv.slice(2))).then(code => process.exit(code || 0));
})();
