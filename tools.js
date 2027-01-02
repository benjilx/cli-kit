#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Tool animals: ten that go with the tools developers use, three rows each: gopher, rabbit, dolphin, duck, llama, lobster, panda, robot, ghost, capybara
// Watch them:  node tools.js         around a command:  node tools.js go build
//   toolLines(kind, t, { text, said, end, bg, color })     three lines, 51 wide, t seconds in. end is when the job was done
(function () {
  'use strict';
  const { sheet, sheetRun, sheetWords, sheetFit } = require('./sheet.js');
  const { paint, rnd, near, clamp, ease, mod, hyp, sin, WHITE, RED, CYAN, GOLD, GREEN, GRAY } = require('./glitch.js').glitchPen;
  const { picture, ground, sea, part, mix, dim, HOLE, BROWN, TAN, BLUE } = require('./safari.js').safariPen;
  const { cos, abs, floor, max, min, PI } = Math, ORANGE = [255, 146, 48], drops = (B, x, y, l, n, wide, high, ink) => { if (l > 0 && l < 1) for (let i = 0; i < n; i++) { const s = (i + .5) / n * 2 - 1; B.oval(x + s * wide * (.35 + .65 * l), y - (1 - .55 * abs(s)) * high * 4 * l * (1 - l), .85, .85, ink); } };
  const letter = (M, x, y, g = 0) => { const c = cos(g), s = sin(g), X0 = g ? x : near(x), Y0 = g ? y : near(y); M.fill((X, Y) => abs((X - X0) * c + (Y - Y0) * s) < 3.3 && abs((Y - Y0) * c - (X - X0) * s) < 2.2, (X, Y) => (X - X0) * c + (Y - Y0) * s > .9 && (Y - Y0) * c - (X - X0) * s < -.4 ? [...RED, 1] : WHITE); };
  const fish = (A, x, y, way, t, ink = RED) => A.oval(x, y, 2.2, 1.25, ink).line(x - 1.6 * way, y, x - 3.5 * way, y - 1 + .6 * sin(t * 34), .6, ink).line(x - 1.6 * way, y, x - 3.5 * way, y + 1 + .6 * sin(t * 34), .6, ink);
  // the gopher from the front, dot by dot: c is fur, t is its face, w is an eye or a tooth, and o is a gap
  const FACE = ['cc.wwwccccwww.cc', 'ccwwwwccccwwwwcc', 'ccwoowccccwoowcc', 'ccwoowccccwoowcc', 'cccctttootttcccc', 'ccccttttttttcccc', '.cccttttttttccc.', '..ccttttttttcc..', 'ttccttwwwwttcctt', 'ttccttwwwwttcctt', '..ccttoooottcc..', '..cccccccccccc..'];
  // the panda, the capybara, and the face of the ghost: a hole in it, or the only thing left of it
  const BEAR = ['.....dd..wwwwww..dd.....', '....dddd.wwwwww.dddd....', '....ddddwwwwwwwwdddd....', '.....ddwwwwwwwwwwdd.....', '...wwwwooowwwwooowwww...', '...wwwoooowwwwoooowww...', '...wwoooowwoowwooooww...', '....wwwwwwwwwwwwwwww....', '.ddddd.wwwwwwwwww.ddddd.', 'ddddd.wwwwwwwwwwww.ddddd', 'dddd..wwwwwwwwwwww..dddd', '.ddddd............ddddd.'];
  const CAPY = ['............cc.cc.................', '............ccccc.................', '..cccccccccccccc..................', '.ccccccccccccccc..................', 'dcccccoocccccccc..................', 'dodcccoocccccccc..................', 'ddccccccccccccccbbbbbbbbbbbbbbbbb.', 'coooocccccccccccbbbbbbbbbbbbbbbbbb'];
  const PROMPT = ['oo.....', '.oo....', '..oo...', '.oo....', 'oo..ooo'];
  const HEAD = ['.g......g.', '..gggggg..', '.gggggggg.', 'gg..gg..gg', 'gggggggggg'];
  const dots = (M, rows, x0, y0, ink) => { const at = (x, y) => { const l = rows[near(y - y0)], c = l && l[near(x - x0)]; return c && c !== '.' ? c : ''; }; M.fill((x, y) => at(x, y), (x, y) => ink[at(x, y)] || HOLE); };
  const SPOT = [-8, 15, -1, 21, -7, 9];
  const DRAW = {
    gopher(t, u) { // down one hole, under the floor, and up out of another
      const S = 1.7, TOP = 4, home = -2, at = s => { const k = s / S + .8, n = floor(k), q = k - n, a = SPOT[mod(n, 6)], b = SPOT[mod(n + 1, 6)]; return { a, b, x: mix(a, b, part(q, .1, .56)), up: q < .1 ? 1 - part(q, 0, .1) : q < .56 ? 0 : part(q, .56, .66) + .2 * sin(PI * clamp((q - .6) / .14)), dig: q > .08 && q < .6, look: q > .68 ? sin((q - .68) / .32 * 2 * PI) : 0 }; };
      let p = at(u < 0 ? t : t - u), wave = 0; if (u >= 0) { const s = p; p = { a: s.x, b: home, x: mix(s.x, home, part(u, .1, .32)), up: u < .1 ? s.up * (1 - part(u, 0, .1)) : part(u, .32, .44) + .22 * sin(PI * clamp((u - .38) / .18)), dig: u > .08 && u < .34, look: 0 }; wave = part(u, .44, .6); }
      const M = picture(), way = p.b > p.a ? 1 : -1, lo = min(p.a, p.x), hi = max(p.a, p.x), blink = u >= 0 && mod(u, 1.5) > 1.38, x0 = near(p.x / 2) * 2 - 7.5, y0 = -5.5 + max(-1, near(10 * (1 - p.up))), look = near(p.look);
      if (p.up > .02) { const INK = { c: CYAN, t: [...TAN, .3], w: [...WHITE, .5] }, at = (x, y) => { const m = near(x - x0), n = near(y - y0); if (n > 11 || n < 0 || m < 0 || m > 15) return '.'; let c = FACE[n][m]; if (n === 2 || n === 3) { if (c === 'o') c = 'w'; if (c === 'w' && FACE[n][m - look] === 'o' && !(blink && n === 2)) c = 'o'; } return wave && n > 7 && m > 13 ? '.' : c; };
        M.fill((x, y) => at(x, y) !== '.', (x, y) => INK[at(x, y)] || HOLE); if (wave) { const g = 1.6 * sin(u * 13) * max(.3, 1.4 - u); M.at(x0 + 7.5, 0).path([[7, 3], [11, 2.4], [13 + g, mix(3, -4, wave)]], 1.05, CYAN).oval(13 + g, mix(3, -4, wave), 1.3, 1.2, TAN); } }
      const pic = M.show(), D = picture(), E = D.at(0, 0); // the dirt is in front of it
      if (p.dig) for (let i = 0; i < 9; i++) { const c = t * 3.4 + i / 9, l = c - floor(c), g = rnd(floor(c), i); E.oval(p.x - way * (1 + 11 * l * g), TOP - 1 - (4 + 13 * rnd(i, floor(c))) * l * (1 - l) * 1.5, .8, .8, i % 3 ? BROWN : TAN); }
      const dirt = D.show(), pop = clamp(p.up * 3); return (x, y) => { const d = x - p.x, hill = p.dig ? 3.4 * Math.exp(-((d / 3.8) ** 2)) : 0, lip = pop * max(0, 1.7 * (1 - ((abs(d) - 10) / 2.6) ** 2)), top = TOP - max(hill, lip);
        if (pop && !p.dig && abs(x - x0 - 7.5) < 8 && y < 6) return pic(x, y); if (y > TOP + 1) return p.dig && x > lo - 2 && x < hi + 2 ? null : mod(near(x), 7) === 0 ? [...dim(BROWN, .7), 0] : null; if (y > top) return [...BROWN, 40]; return dirt(x, y) || pic(x, y); }; },
    rabbit(t, u) { // one letter at a time, as fast as it can
      const S = 2.6, BOX = 25.5, L = -14, R = 12, at = s => { const k = s / S + .12, q = k - floor(k), go = q < .42 ? q / .42 : q < .54 ? 1 : q < .94 ? 1 - (q - .54) / .4 : 0; return { q, x: mix(L, R, go), way: q < .46 ? 1 : q < .54 ? cos(PI * (q - .46) / .08) : q < .94 ? -1 : -cos(PI * (q - .94) / .06), mv: q < .42 || (q > .54 && q < .94) ? 1 : 0, hop: q < .42 ? q / .42 * 3 : q > .54 ? (q - .54) / .4 * 3 : 0, has: q < .42, fly: q > .42 ? (q - .42) / .1 : 0 }; };
      let p = at(u < 0 ? t : t - u), sit = 0; if (u >= 0) { const s = p; p = { x: mix(s.x, 6, part(u, 0, .3)), way: s.way < 0 ? mix(s.way, 1, part(u, 0, .12)) : 1, mv: u < .3 ? 1 : 0, hop: u / .15, has: u < .28, fly: u > .28 ? (u - .28) / .2 : 0 }; sit = part(u, .46, .64); }
      const M = picture(), B = M.at(0, 0), b = p.hop - floor(p.hop), air = sin(PI * b) * p.mv, A = M.at(p.x, .6 - 2.3 * air, -.26 * cos(PI * b) * p.mv - .16 * sit, p.way), st = air, flop = p.mv ? 1 - .5 * air : 0, tw = u > .7 ? 2.2 * max(0, sin(u * 7)) ** 3 : 0, sniff = u > .6 ? .7 * max(0, sin(u * 16)) : 0;
      const hx = mix(5, 3.6, sit), hy = mix(-1.5, -2, sit); if (p.has) { const [lx, ly] = A.to(hx + 5.2, hy + 2); letter(M, lx, ly); } if (p.fly > 0 && p.fly < 1) { const [lx, ly] = A.to(hx + 5.2, hy + 2); letter(M, mix(lx, BOX, p.fly), mix(ly, -1.2, p.fly) - 3 * sin(PI * p.fly), p.fly * 2 * PI); }
      A.eye(hx + .6, hy - .4, .7).oval(hx + 2.5, hy + .6 - sniff, .7, .6, WHITE).oval(hx, hy, 2.7, 2.1, ORANGE); for (const o of [0, 1]) A.line(hx - .6 - o, hy - 1.4, hx - mix(.2 + o * 2, 5.4 + o, flop) - o * .4, hy - mix(5 - o * .3 - tw * o, 3 - o * 1.5, flop), .85, o ? dim(ORANGE, .68) : ORANGE);
      A.oval(-6.2, .6, 1.5, 1.4, WHITE).line(2.2, .2, hx - .6, hy + .6, 1.7, ORANGE).oval(-.6, .9, 4.8, 2.4, ORANGE).oval(-3, 1.4, 3, 2.7, ORANGE);
      for (const [o, c] of [[0, ORANGE], [1.3, dim(ORANGE, .6)]]) { A.path([[2.8, 1.6], [3 + 3.6 * st + o * .7, mix(4.3, 3, st)]], .8, c); A.path([[-3, 2.6], [-3.4 - 2.6 * st - o * .5, mix(4.3, 3.4, st)], [-1.2 - 5.8 * st - o * .5, mix(4.3, 4.2, st)]], .8, c); }
      if (p.mv) for (let i = 0; i < 5; i++) { const c = t * 3 + i / 5, l = c - floor(c); B.oval(p.x - p.way * (7 + 11 * l), 5 - 5 * l * (1 - l) * 2 * rnd(floor(c), i), .75, .75, GOLD); }
      const since = u < 0 ? (p.fly > 1 && p.q < .8 ? (p.q - .52) * S : -1) : u - .48, flag = u < 0 ? (since > 0 ? part(since, 0, .1) * (1 - part(since, .5, .66)) : 0) : part(since, 0, .1), jolt = since > 0 && since < .25 ? .9 * sin(since * 50) * (1 - since * 4) : 0;
      B.line(BOX + 3.4 + jolt, -1.4, BOX + 3.4 + jolt, mix(.6, -4.6, flag), .7, RED); M.fill((x, y) => abs(x - BOX - jolt) < 3.1 && y > -3.4 + max(0, abs(x - BOX - jolt) - 1.6) * .9 && y < 1.6, (x, y) => abs(x - BOX - jolt) < 1.6 && abs(y + .5) < .5 ? HOLE : BLUE); B.line(BOX, 1, BOX, 5, .8, GRAY);
      for (let i = 0; i < 3; i++) M.fill((x, y) => abs(x + 26 - (i % 2)) < 2.8 && y > 3.6 - i * 2 && y < 5 - i * 2, WHITE);
      return M.show((x, y) => ground(x, y)); },
    dolphin(t, u) { // out of the water on one side, and back in on the other
      const S = 1.35, LV = 3.2, k = (u < 0 ? t : t - u) / S + .34, n = floor(k), q = k - n, late = u > .32, dir = !late && n % 2 ? -1 : 1, h0 = q * 1.4, h = u < 0 ? h0 : h0 + u * 3.4, M = picture(), B = M.at(0, 0), I = BLUE, D = dim(BLUE, .62);
      const P = p => [dir * (p * 50 - 25), p < 0 ? 5.4 - p * 24 : p > 1 ? 5.4 + (p - 1) * 24 : 5.4 - 7.9 * sin(PI * p)], up = u < 0 ? 0 : part(u, .32, .54);
      { const N = 11, W = [.6, .8, 1.9, 2.3, 2.4, 2.35, 2.1, 1.7, 1.3, 1, .8], hop = late ? 1.5 * abs(sin((u - .5) * 8)) * clamp(1.5 - u) : 0, pts = W.map((_, i) => late ? [8 - i * 2.1, mix(11, -1.3, up) + .05 * (i - 3) ** 2 + (.35 + hop) * sin(t * 7 - i * .55)] : P(h - i * .034)), nrm = i => { const a = pts[max(0, i - 1)], b = pts[min(N - 1, i + 1)], dx = a[0] - b[0], dy = a[1] - b[1], d = hyp(dx, dy) || 1; return [dy / d * dir, -dx / d * dir, dx / d, dy / d]; };
        const off = (i, up_, along = 0) => { const v = nrm(i); return [pts[i][0] + v[0] * up_ + v[2] * along, pts[i][1] + v[1] * up_ + v[3] * along]; }, flap = 1.1 * sin(t * 18);
        B.eye(...off(2, .5), .85); B.path([off(3, -1.5), off(4, -1.8), off(5, -1.8), off(6, -1.5)], .7, WHITE); B.path([off(4, 1.6), off(5.5 | 0, 4), off(6, 1.6)], .7, I); B.path([off(4, -1.4), off(5, -3.6)], .7, I);
        for (const s of [-1, 1]) B.line(...pts[N - 1], ...off(N - 1, s * 2.4 + flap, -3), .9, I); for (let i = 0; i < N - 1; i++) B.line(...pts[i], ...pts[i + 1], (W[i] + W[i + 1]) / 2, I); }
      const splash = (x, when, rate, big = 1) => drops(B, x, LV, (h - when) / rate, 9, 8 * big, 6 * big, CYAN); if (!late) { splash(-dir * 20, .09, .55); splash(dir * 20, .92, .5, 1.1); } if (u >= 0) drops(B, -2, LV, (u - .34) / .4, 11, 15, 6, CYAN);
      const pic = M.show(); return (x, y) => sea(x, y, LV, u < 0 ? t : t - .6 * max(0, u - .5), CYAN) || (y > LV + 1 ? null : pic(x, y)); },
    duck(t, u) { // along the top, upside down, and up with lunch
      const S = 3.2, at = s => { const k = s / S + .22, q = k - floor(k); return { q, x: q < .32 ? mix(-38, 1, q / .32) : q < .76 ? mix(1, 5, (q - .32) / .44) : mix(5, 38, (q - .76) / .24), lean: 1.72 * part(q, .33, .41) * (1 - part(q, .6, .68)), fish: q > .56 && q < .76 ? 1 - part(q, .72, .76) : 0, kick: part(q, .36, .42) * (1 - part(q, .6, .66)) }; };
      let p = at(u < 0 ? t : t - u), flap = 0; if (u >= 0) { const g = part(u, 0, .26); p = { way: p.x > -2 && u < .2 ? -1 : 1, x: mix(p.x, -4, g), lean: p.lean * (1 - g), fish: u > .1 ? 1 : p.fish, kick: p.kick * (1 - g), q: 0 }; flap = part(u, .26, .36) * (1 - part(u, 1, 1.25)); }
      const M = picture(), B = M.at(0, 0), bob = .35 * sin(t * 6), A = M.at(p.x, mix(.1, 2.8, clamp(p.lean)) + bob, p.lean, p.way || 1), tail = sin(t * 20) * (u < 0 ? .5 : .9 * clamp(1.5 - u)), I = GOLD, WING = [226, 148, 20], gulp = u < 0 && p.q > .7 && p.q < .8 ? -.9 * sin(PI * (p.q - .7) / .1) : 0;
      const hy = -3.1 + gulp; if (p.fish > .1) { const [fx, fy] = A.to(11, hy + .9); fish(M.at(fx, fy, 0, 1, p.fish), 1.2, 0, 1, t); }
      A.eye(5.6, hy - .5, .75).path([[7, hy + .4], [9.6, hy + .7]], .95, ORANGE).oval(5, hy, 2.8, 2.3, I); A.line(3.6, 1, 4.6, hy + 1, 1.7, I);
      if (flap > .05) { const w = sin(u * 30); for (const o of [0, 1]) A.path([[-.4 - o, .6], [-3 - o, -2.2 - 2.4 * w * flap], [-6.4 - o * 2, -2.6 - 4 * w * flap]], i => [1.6, 1.1][i], o ? dim(I, .55) : WING); } else A.oval(-1.4, .9, 3.2, 1.3, WING);
      A.path([[-4.6, .8], [-8.2, -1.8 + tail]], 1.2, I).oval(0, 1.5, 6.3, 3.2, I); for (const s of [-1, 1]) { const z = p.kick * 2.2 * sin(t * 24) * s; A.path([[-2.2, 3], [-6.4, 3.4 + s * 1.5 + z], [-8.4, 2.6 + s * 1.5 + z]], .75, ORANGE); }
      if (u < 0) { drops(B, p.x + 4, 3.4, (p.q - .36) / .12, 8, 9, 6, CYAN); drops(B, p.x + 5, 3.4, (p.q - .6) / .13, 9, 11, 6.4, CYAN); }
      const wet = 3.3, pic = M.show(); return (x, y) => { const d = p.x - 7 - x, w = sea(x, y, wet - (d > 0 && d < 22 && p.kick < .5 && u < 0 ? .9 * abs(sin(d * .5)) * (1 - d / 22) : 0), t * .8, CYAN); return w || (y > wet + 1 ? null : pic(x, y)); }; },
    llama(t, u) { // it thinks about it for a while first
      const S = 3.5, HIT = 28.5, X0 = -13, at = s => { const k = s / S + .3, q = k - floor(k); return { q, x: q < .27 ? mix(-42, X0, q / .27) : q < .8 ? X0 : mix(X0, 42, (q - .8) / .2), mv: q < .27 || q > .8 ? 1 : 0, chew: part(q, .27, .31) * (1 - part(q, .52, .56)), back: part(q, .54, .61) * (1 - part(q, .625, .645)), snap: part(q, .625, .645) * (1 - part(q, .7, .76)), spit: (q - .635) * S, gone: part(q, .9, .98) }; };
      let p = at(u < 0 ? t : t - u); if (u >= 0) { const s = p, g = part(u, 0, .2); p = { way: s.x > X0 + 2 && u < .17 ? -1 : 1, x: mix(s.x, X0, g), mv: u < .2 && abs(s.x - X0) > 2 ? 1 : 0, chew: part(u, .7, .8) * .8, back: part(u, .1, .24) * (1 - part(u, .28, .32)), snap: part(u, .28, .32) * (1 - part(u, .44, .6)), spit: u - .3, gone: 0 }; }
      const M = picture(), B = M.at(0, 0), a = t * 21, rate = u < 0 ? 1 : .55, A = M.at(p.x, .3 - .5 * abs(sin(a)) * p.mv, 0, p.way || 1), ch = p.chew * sin(t * 15 * rate), hx = 5.6 - 2.6 * p.back + 2.2 * p.snap, hy = -2.7 - .4 * p.back + 1 * p.snap + .25 * ch + .3 * sin(a) * p.mv, puff = p.back, D = dim(WHITE, .5), tw = sin(t * 3.1) > .9 ? .8 : 0;
      if (p.spit > 0 && p.spit < .17) { const l = p.spit / .17, [mx, my] = A.to(hx + 5, hy + .5); for (let i = 0; i < 6; i++) { const z = l - i * .07; if (z > 0) B.oval(mix(mx, HIT, z), mix(my, -1, z) - 1.8 * sin(PI * z), 1.7 - i * .2, 1.25 - i * .14, GREEN); } }
      const l = p.spit - .17; if (l > 0 && p.gone < 1) { const z = 1 - p.gone; B.oval(HIT + .6, -1, 2.2 * z, 3.4 * part(l, 0, .06) * z, GREEN); for (const [i, x] of [26.6, 28.8].entries()) B.line(x, 0, x, mix(0, [2.6, 4.2][i], part(l, .06, .9)) * z, .85 * z, GREEN); if (l < .3) for (let i = 0; i < 7; i++) { const g = PI * (.6 + .8 * i / 6), d = l / .3; B.oval(HIT + 15 * d * cos(g), -1 + 7 * d * sin(g) + 4 * d * d, .8, .8, GREEN); } }
      A.eye(hx + .9, hy - .5, .7).line(hx + 2, hy + .4, hx + 3.5 + .2 * ch, hy + .5 + .2 * ch, 1 + .35 * puff, WHITE).oval(hx, hy, 2.3 + .4 * puff, 1.7 + .2 * puff, WHITE); for (const o of [0, 1]) A.line(hx - .6 - o * 1.3, hy - 1.2, hx - .5 - o * 1.7 - tw * o, hy - 2.7, .6, WHITE);
      A.line(3, 1.6, hx - .6, hy + .4, 1.35, WHITE); M.fill((x, y) => { const X = x - p.x, Y = y - A.to(0, 0)[1]; return abs(X + 1.5 * (p.way || 1)) < 3 && Y > -.6 && Y < 2; }, (x, y) => mod(near(x - p.x + 20), 4) < 2 ? RED : GOLD);
      A.oval(-1.6, 1.5, 5.6, 2, WHITE).line(-6.6, .6, -7.8, 1.8 + .8 * sin(t * 7), 1, WHITE);
      for (const [x, o, c] of [[2.4, 0, WHITE], [-5, PI, WHITE], [3.8, PI, D], [-3.6, 0, D]]) { const f = a * .5 + o; A.leg(x, 2.6, x + 2.8 * cos(f) * p.mv, 4.7 - 1.6 * max(0, sin(f)) * p.mv, 2.3, x > 0 ? -1 : 1, .8, c); }
      return M.show((x, y) => ground(x, y)); },
    lobster(t, u) { // forward slowly, and backward not slowly
      const S = 1.9, L = -11, R = 13, at = s => { const k = s / S + .25, q = k - floor(k), f = clamp((q - .66) / .16), go = q < .58 ? q / .58 : 1; return { x: q < .66 ? mix(L, R, go) : mix(R, L, 1 - (1 - f) ** 2.4), walk: q < .58 ? 1 : 0, open: q < .58 ? .5 + .5 * cos(q / .58 * 6 * PI) : q < .64 ? part(q, .58, .61) * (1 - part(q, .625, .64)) : q < .86 ? 0 : part(q, .86, 1), curl: part(q, .62, .67) * (1 - part(q, .7, .84)) + .55 * sin(PI * clamp((q - .72) / .14)), rush: q > .66 && q < .84 ? 1 - (q - .66) / .18 : 0 }; };
      let p = at(u < 0 ? t : t - u), al = 0; if (u >= 0) { const s = p; p = { x: mix(s.x, -2, 1 - (1 - clamp(u / .26)) ** 2.4), walk: 0, open: u < .3 ? mix(s.open, 1, part(u, 0, .2)) : u < .95 ? abs(cos((u - .3) / .65 * 3 * PI)) : 1 - .25 * (1 - cos((u - .95) * 3)) / 2, curl: s.curl * (1 - part(u, 0, .2)) + .5 * sin(PI * clamp(u / .24)), rush: max(0, 1 - u / .26) * .7 }; al = part(u, .24, .36); }
      const M = picture(), B = M.at(0, 0), I = [255, 86, 64], D = dim(I, .66), A = M.at(p.x, .25 * sin(t * 7)), c = p.curl, a = t * 26;
      for (const s of [-1, 1]) A.eye(4.3, s * 1.1, .6); A.oval(1.6, 0, 4.4, 2.3, [...I, 9]);
      for (const s of [-1, 1]) { const y = s * 3.1, o = p.open * 1.5, cx = 9.4 - 1.2 * p.rush + .5 * al; A.line(cx + .6, y, cx + 5.2, y - s * .1, .32 + .1 * o, HOLE); A.path([[cx, y + s * .6], [cx + 2.8, y + s * (1.1 + o * .5)], [cx + 5.2, y + s * (.5 + o * .7)]], .95, I).path([[cx, y - s * .6], [cx + 2.6, y - s * (1 + o * .3)], [cx + 4.8, y - s * (.5 + o * .7)]], .75, I).oval(cx - .6, y, 2.1, 1.6, I).path([[3.4, s * 1.2], [5.4, s * 3], [cx - 1, y]], .8, D);
        A.line(5.4, s * .5, 9.4, s * (.5 + .5 * sin(t * 9 + s)), .42, D); for (let i = 0; i < 3; i++) { const w = sin(a + i * 2.1 + (s > 0 ? PI : 0)) * (p.walk ? 1.1 : .2) - p.rush * -1.6; A.path([[2 - i * 2, s * 1.6], [1.6 - i * 2.2 + w * .5, s * 3.4], [1 - i * 2.4 + w, s * 4.7]], .5, D); } }
      const seg_ = 2.3 * (1 - .42 * c); let x = -3.6; for (let i = 0; i < 4; i++) { A.line(x + .9, -2.2, x + .9, 2.2, .34, HOLE).oval(x, 0, 1.6, 2 - i * .17, I); x -= seg_; } for (const s of [-1, 0, 1]) A.line(x + 1, s * .5, x - 2.4 + 1.6 * c, s * (2.5 - 1.1 * c), .95, s ? I : D);
      if (p.rush > .05) for (let i = 0; i < 9; i++) { const y = -4.6 + i * 1.2, far = 8 + 17 * rnd(i, 5); B.line(p.x + far, y, p.x + far + 9 * p.rush, y, .42, GRAY); if (i < 7) B.oval(p.x + 12 + 15 * rnd(i, 9) * (1.4 - p.rush), 4.5 * (rnd(i, 2) * 2 - 1) - 2 * (1 - p.rush), .9, .9, CYAN); }
      return M.show((x, y) => { for (let i = 0; i < 5; i++) { const q = t * .45 + i / 5, l = q - floor(q); if (hyp(x - (rnd(floor(q), i + 2) - .5) * 58 - sin(l * 9), y - 6 + 12 * l) < .8) return [...CYAN, 0]; } return rnd(near(x), near(y) + 40) < .018 ? [...dim(TAN, .6), 0] : null; }); },
    panda(t, u) { // it does not run. It walks up to the bamboo, and then there is less bamboo
      const S = 3.6, V = 92 / S, STALK = [-21, -7, 7, 21], at = s => { const k = s / S + .36, n = floor(k), q = k - n, way = n % 2 ? -1 : 1; return { x: way * mix(-46, 46, q), q, way }; };
      const was = at(u < 0 ? t : t - u), w = u < 0 ? was.way : 1, h = u < 0 ? 0 : part(u, 0, .32), x = mix(was.x, -4, h), walk = u < .32, a = (u < 0 ? t : t - u + min(u, .32)) * 13, M = picture(), B = M.at(0, 0), I = WHITE, D = [108, 108, 124];
      const cut = STALK.map(X => (was.way * (was.x - X) + 15) / V), hit = u < 0 ? cut.findIndex(s => s > -.1 && s < .2) : -1, x0 = near(x / 2) * 2 - 11, mid = x0 + 11.5, step = sin(a) > 0, jig = u < 0 ? near(.8 * sin(a - 1)) : near(1.2 * sin((u - .34) * 19) * clamp(1.1 - (u - .34) * 1.6)), chew = !walk && sin(u * 15) > 0;
      if (hit >= 0) { const s = cut[hit], r = part(s, -.1, 0) * (1 - part(s, .08, .2)), e = mid + w * mix(9, 17, r); B.line(mid + w * 9, 3, e, .8, 1.1, D).oval(e, .6, 1.9, 1.6, D); } // the chop
      if (!walk) { const g = mid + 13, top = mix(-5, .2, clamp((u - .7) / 2)), lean = chew ? 1.2 : 0; B.line(g, 2.2, g - lean, top, .8, GREEN).line(mid + 10, 3.8, g, 3.4, 1.2, D); for (const [o, d] of [[.4, 1], [3, 1]]) if (top + o < 1.4) B.line(g - lean * .8, top + o, g - lean * .8 + d * 3.4, top + o + 1.8, .6, GREEN); }
      const ROWS = BEAR.map((l, i) => i === 11 && walk ? step ? '.ddddd..................' : '..................ddddd.' : i === 7 && chew ? '....wwwwwwoooowwwwww....' : l);
      dots(M, ROWS.slice(0, 8), x0, -5.5, { d: D, w: I }); dots(M, ROWS.slice(8, 11), x0 + jig, 2.5, { d: D, w: I }); dots(M, ROWS.slice(11), x0, 5.5, { d: D });
      if (hit >= 0 && cut[hit] > 0) for (let i = 0; i < 7; i++) { const g = i / 7 * 2 * PI, l = cut[hit] / .2; B.oval(STALK[hit] + 9 * l * cos(g), .4 + 5.5 * l * sin(g), .8, .8, GOLD); }
      STALK.forEach((X, i) => { const s = cut[i], full = part(was.q, 0, .1), tall = (s > 0 ? 2.4 : mix(2.4, 9.6, full)) * (u < 0 ? 1 : 1 - part(u, .02, .3)), y = 5.4 - tall, sway = .5 * sin(t * 3 + i * 2) * tall / 9;
        if (tall > .2) { B.line(X, 5, X + sway, y, .7, GREEN); if (tall > 5) for (const [o, d, l] of [[.8, 1, 3], [3, -1, 3], [5.2, 1, 2.6]]) B.line(X + sway, y + o, X + sway + d * l, y + o + 1.9, .6, o > 1 ? dim(GREEN, .75) : GREEN); }
        if (u < 0 && s > 0 && s < .5) { const l = s / .5, g = s * 17 * w, cx = X + w * 15 * l, cy = -1 - 9 * l + 15 * l * l; B.line(cx - 3.2 * sin(g), cy - 3.2 * cos(g), cx + 3.2 * sin(g), cy + 3.2 * cos(g), .8, GREEN); } }); // the top of it, on its way
      return M.show((x, y) => ground(x, y)); },
    robot(t, u) { // it can run without its head for a while
      const S = 2.7, top = -1.5, hop = (h, a, b, y0, y1, up) => { const l = clamp((h - a) / (b - a)); return mix(y0, y1, l) - up * 4 * l * (1 - l); }, FLOOR = 5.3;
      const at = s => { const k = s / S + .3, q = k - floor(k), h = clamp((q - .24) / .44), on = h <= 0 || h >= 1; return { x: mix(-40, 40, q), on, hx: h < .6 ? -16 * sin(h / .6 * PI / 2) : -16 * (1 - part(h, .6, 1)), hy: on ? 0 : h < .28 ? hop(h, 0, .28, 0, FLOOR, 1.2) : h < .46 ? hop(h, .28, .46, FLOOR, FLOOR, 3.6) : h < .6 ? hop(h, .46, .6, FLOOR, FLOOR, 1.6) : hop(h, .6, 1, FLOOR, 0, 4.4), g: 4 * PI * h }; };
      let p = at(u < 0 ? t : t - u), held = 0, run = 1, wave = 0; if (u >= 0) { const s = p, a = part(u, 0, .28), b = part(u, .3, .46), c = part(u, .5, .6); held = part(u, .1, .24) * (1 - part(u, .46, .6)); run = 1 - part(u, .2, .3); wave = part(u, .66, .78);
        p = { x: mix(s.x, -3, a), hx: mix(mix(s.hx, 7.2, a), 0, b), hy: mix(mix(s.hy, 2.6, a), 0, b) - 1.1 * sin(PI * b), g: mix(mix(s.g > 2 * PI ? s.g - 4 * PI : s.g, .5, a), .3, b) * (1 - c) + (c ? .1 * sin(u * 5) : 0), on: 0 }; }
      const M = picture(), a = t * 23, bob = 0, A = M.at(p.x, -bob, .05 * run), I = GREEN, D = dim(GREEN, .62), [nx, ny] = A.to(0, top), blink = u > .8 && mod(u, 1.1) > .98, X = nx + p.hx, Y = min(ny + p.hy, 4.4), H = M.at(X, Y, p.g), c = cos(p.g), n = sin(p.g), lost = u < 0 && !p.on ? 1 : 0;
      if (p.on || u >= .6) dots(M, HEAD.map((l, i) => blink && i === 3 ? 'gggggggggg' : l), near(p.x) - 4.5, -5.5, { g: I }); // on its neck
      else { for (const s of [-1, 1]) { if (!blink) H.eye(s * 2, -1.1, .8); H.line(s * 2, -2.6, s * 3, -4, .5, I); } M.fill((x, y) => { const q = (x - X) * c + (y - Y) * n, v = (y - Y) * c - (x - X) * n; return v < .2 && hyp(q / 5, v / 3.7) < 1; }, I); }
      for (const s of [-1, 1]) { const w = sin(a + (s > 0 ? PI : 0)) * run, grab = max(held * (s > 0 ? 1 : .0), 0), up = s > 0 ? wave : 0; let hx = s * 6.2 + 1.5 * w, hy = 2.8 - .9 * abs(w); if (lost) { hx = s * 7.8; hy = -.2 + 1.3 * sin(t * 30 + s); } if (grab) { const [gx, gy] = [p.x + p.hx + 1 - A.to(0, 0)[0], Y + 1 - A.to(0, 0)[1]]; hx = mix(hx, max(4, gx), grab); hy = mix(hy, gy, grab); } if (up) { hx = mix(hx, 8 + 1.5 * sin(u * 13), up); hy = mix(hy, -3.6, up); } A.line(s * 5.8, .9, hx, hy, .95, s > 0 ? I : D); }
      M.fill((x, y) => { const q = x - near(p.x), v = y + bob; return abs(q) < 4.6 && v > .4 && v < 3.4; }, I);
      for (const s of [-1, 1]) { const f = a + (s > 0 ? PI : 0); A.line(s * 2, 3, s * 2 + 2.6 * cos(f) * run, 4.7 - 1.7 * max(0, sin(f)) * run, .95, s > 0 ? I : D); }
      if (run > .5) for (let i = 0; i < 4; i++) { const k = t * 3 + i / 4, l = k - floor(k); M.at(0, 0).oval(p.x - 6 - 10 * l, 5 - 5 * l * (1 - l) * rnd(floor(k), i) * 2, .75, .75, GRAY); }
      return M.show((x, y) => ground(x, y)); },
    ghost(t, u) { // here, then not here, then over there. Its face is the prompt
      const S = 1.9, at = s => { const k = s / S + .25, n = floor(k), q = k - n, a = [-17, 12, -4, 19, -12, 5][mod(n, 6)], b = [-1, 1][mod(n, 2)]; return { x: a + b * -9 * (q - .5), y: .7 * sin(q * 2 * PI), dir: b * -1, vis: part(q, 0, .2) * (1 - part(q, .8, 1)) }; };
      let p = at(u < 0 ? t : t - u), boo = 0, out = 0; if (u >= 0) { const s = p, g = part(u, .1, .3); p = u < .1 ? { ...s, vis: s.vis * (1 - u / .1) } : { x: -2, y: .3 * sin(u * 3.4), vis: g }; boo = part(u, .26, .36) * (1 - part(u, .72, .86)); out = part(u, .84, 1.1); }
      const M = picture(), A = M.at(p.x, p.y), I = [188, 160, 255], W = 6 + 1.2 * boo, wob = boo * .4 * sin(u * 46), T = near(t * 15);
      const fx = near(p.x) - 3.5, fy = near(p.y) - 3.5, face = PROMPT.map((l, i) => i === 4 && u >= 0 && mod(u, .7) > .45 ? 'oo.....' : l), inFace = (x, y) => (face[near(y - fy)] || '')[near(x - fx)] === 'o';
      if (boo > .3) { for (const s of [-1, 1]) A.oval(s * 3, -2.4, 1.2, 1.6, HOLE); A.oval(0, 1, 1.9, 1.6 * boo, HOLE); } else if (out < .5) for (const s of [-1, 1]) { const x = near(p.x) + s * 2.5 + (p.dir || 0), y = near(p.y) - 1.5; M.fill((a, b) => abs(a - x) < 1.1 && abs(b - y) < 1.6, HOLE); }
      const arm = boo; if (arm > .05) for (const s of [-1, 1]) A.path([[s * (W - 1), .6], [s * (W + 2 + 1.4 * arm), mix(1.6, -3 + wob * 2, arm)]], 1.15, I);
      const shape = (X, Y, k) => abs(X) < W - k && (Y < -.2 ? hyp(X / (W - k), (Y + .2) / (5.4 - k)) < 1 : Y < 4.3 - k + 1.2 * sin(X * 1.57 + t * 9));
      const here = (x, y) => p.vis > .98 || rnd(near(x) + T * 3, near(y) + T * 7) < p.vis;
      M.fill((x, y) => { const X = x - near(p.x) + wob, Y = y - near(p.y); return shape(X, Y, 0) && here(x, y) && !(out && shape(X, Y, 1.15) && rnd(near(x), near(y)) < out * 1.1 && !(out >= .5 && inFace(x, y))); }, I);
      const pic = M.show(), body = (x, y) => p.vis < .98 && !here(x, y) ? null : pic(x, y);
      return (x, y) => body(x, y) || (() => { const row = near((y + 3.5) / 4), d = y + 3.5 - row * 4; if (abs(d) > .5 || row < 0 || row > 2) return null; const near0 = abs(x - p.x) < 11 && p.vis > .2, X = near(x) + 30, w = floor(X / 7); if (mod(X, 7) > 1 + 4.9 * rnd(w, row + 5) || X > [50, 34, 56][row] || near0 && abs(x - p.x) < 9.5) return null; return [...dim(GRAY, .6), 0]; })(); },
    capybara(t, u) { // it is in the hot spring, and it is not getting out
      const LV = 3.7, x0 = -15, M = picture(), B = M.at(0, 0), I = [200, 126, 70], BODY = [142, 86, 48], FRUIT = [255, 150, 24], s = u < 0 ? t : t - u, P = 2.4, END = x0 + 19.5;
      const at = i => { const k = s / P + i / 3 + .2, q = k - floor(k); if (q < .46) { const x = mix(37, END, q / .46); return { x, y: mix(3.2, 0, part(x, 23, 18)) - 1.1 * abs(sin(q * 26)), q }; } if (q < .74) { const l = (q - .46) / .28; return { x: mix(END, 24, l), y: mix(0, 3.2, l * l) - 7 * l * (1 - l), q }; } return { x: 24 + 13 * (q - .74) / .26, y: 3.2 + .5 * sin(q * 40), q }; }; // down its back, off its head, and into the water
      const fruit = (x, y) => dots(M, ['.cc.', 'cccc', 'cccc', '.cc.'], near((x - 2.5) / 2) * 2 + 1, near(y) - 1.5, { c: FRUIT }), bump = [0, 1, 2].some(i => { const q = at(i).q; return u < 0 && q > .46 && q < .53; });
      for (const [x, y, rx, ry] of [[-30, 5.4, 4, 2.6], [31, 5.4, 3, 2.8]]) B.oval(x, y, rx, ry, [122, 124, 136]);
      dots(M, ['.cccc.', 'cccccc', 'cccccc', '.cccc.'], x0 + 6, -5.5, { c: FRUIT });
      for (let i = 0; i < 3; i++) { const p = at(i), a = part(u, .04 + i * .06, .36 + i * .06); fruit(mix(p.x, x0 + 19.5 + i * 6, a), mix(p.y, 0, a) - 3.5 * sin(PI * a) * (a < 1 ? 1 : 0)); if (u < 0 && p.q > .72 && p.q < .9) { const l = (p.q - .72) / .18; for (let j = 0; j < 7; j++) B.oval(24 + (j - 3) * 3.2 * (.4 + l), LV - 17 * l * (1 - l) * (1 - abs(j - 3) * .2), .85, .85, CYAN); } }
      const shut = u > .5 || u < 0 && mod(t, 1.9) > 1.78, ear = bump || u > .9 && mod(u, 1.1) > .96;
      dots(M, CAPY.map((l, i) => i === 0 && ear ? '...........cc...cc................' : shut && i === 4 ? 'dccccccccccccccc..................' : shut && i === 5 ? 'dodccooooccccccc..................' : l), x0, -3.5, { c: I, b: BODY, d: [108, 64, 36] });
      for (const [n, x] of [-26, -20, -23, 21, 27].entries()) { const c = t * .42 + n * .37, l = c - floor(c), y = 3 - 9 * l; for (let j = 0; j < 3; j++) B.line(x + 1.3 * sin((y - j) * .9 + n), y - j, x + 1.3 * sin((y - j - 1) * .9 + n), y - j - 1, .55, dim(WHITE, .62 * (1 - .6 * l))); }
      const pic = M.show(); return (x, y) => { if (y > LV - 1 && abs(x) > 26) { const c = pic(x, y); if (c && c[0] === 122) return c; } const d = y - LV - .5 * sin(x * .4 + t * 3); return d > 0 ? d < 1.1 || mod(near(x) + near(y) * 2 + floor(t * 3), 4) ? [...(d < 1.1 ? CYAN : dim(CYAN, .6)), 0] : null : pic(x, y); }; },
  };
  // what it is called, the tool it goes with, what it says while it works, and what it says after
  const TOOLS = { gopher: ['Go', 'Building in Go', 'Built'], rabbit: ['RabbitMQ', 'Sending messages', 'All delivered'], dolphin: ['MySQL', 'Asking MySQL', 'Got the rows'], duck: ['DuckDB', 'Searching the data', 'Found it'], llama: ['Ollama', 'Running locally', 'It answered'], lobster: ['OpenClaw', 'Agent is working', 'Agent is done'],
    panda: ['pandas', 'Reading the CSV', 'Table is ready'], robot: ['Android', 'Building the app', 'App is ready'], ghost: ['Ghostty', 'Opening a shell', 'Shell is open'], capybara: ['Capy', 'Running agents', 'All merged'] };
  const ORDER = ['gopher', 'panda', 'rabbit', 'dolphin', 'lobster', 'robot', 'duck', 'ghost', 'capybara', 'llama'], find = w => ORDER.find(k => k === w || TOOLS[k][0].toLowerCase() === w); // the tool's name works too: cli-kit tools capy
  const WAIT = .5, FULL = 6, WIDE = 63, HIGH = 34, TURN = 8, half = s => ({ dot: (x, y, c, o) => s.dot(x + 66, y, c, o), say: (x, y, w, c) => s.say(x + 33, y, w, c) });
  // the picture tears now and then, and once more when it is done. After that it stays calm, but it never freezes
  function put(s, row, kind, t, { text = TOOLS[kind][1], said = TOOLS[kind][2], end = null, under = 0 } = {}) { // under puts what it is doing on the line below
    const u = end !== null && t >= end ? t - end : -1, i = Object.keys(DRAW).indexOf(kind), torn = u >= 0 ? u < .12 : mod(floor(t * 12) + i * 5 + 7, 19) < 2, [c, r] = under ? [0, row + 3] : [32, row + 1];
    paint(s, row, 0, DRAW[kind](t, u), { t, i: i + 91, torn, shaky: u < 0 ? .7 : .7 * clamp(1.4 - u) });
    if (u >= WAIT) { s.say(c, r, '✔', GREEN); s.say(c + 2, r, said, WHITE); } else s.say(c, r, text, WHITE);
  }
  function toolLines(kind, t, o = {}) { const s = sheet(51, 3); put(s, 0, kind, t, o); return s.lines(o); }
  // all ten, two side by side, each with its tool. They stop together. In a small window it is five, and then the other five
  function toolAll(t, o = {}) {
    if (o.tall === false) { const s = sheet(51, 19), later = t >= TURN ? 1 : 0; for (let i = 0; i < 5; i++) put(s, i * 4, ORDER[i + 5 * later], t - TURN * later, { end: FULL }); return s.lines(o); }
    const s = sheet(WIDE, HIGH); ORDER.forEach((k, i) => { const p = i > 4 ? half(s) : s, row = i % 5 * 7; p.say(0, row, `${k} · ${TOOLS[k][0]}`, GRAY); put(p, row + 2, k, t, { end: FULL, under: 1 }); }); return s.lines(o);
  }
  // the command picks the animal: go build is the gopher, ./gradlew assembleDebug is the robot. The words say what is really running
  const DONE = 'Done', has = (a, re) => a.some(w => re.test(w)), RUNS = {
    go: a => ['gopher', ...({ build: [], test: ['Testing in Go', 'Tests passed'], run: ['Running in Go', DONE], get: ['Getting packages', 'Packages ready'], mod: ['Getting packages', 'Packages ready'], install: ['Installing', 'Installed'] }[a[0]] || ['Running Go', DONE])],
    gradle: a => ['robot', ...(has(a, /test/i) ? ['Testing the app', 'Tests passed'] : has(a, /install/i) ? ['Installing the app', 'App installed'] : has(a, /assemble|bundle|build/i) ? [] : has(a, /clean/i) ? ['Cleaning up', 'All clean'] : ['Running Gradle', DONE])],
    adb: a => a[0] === 'shell' && a.length < 2 || a[0] === 'logcat' ? null : ['robot', ...({ install: ['Installing the app', 'App installed'], push: ['Copying files', 'Files copied'], pull: ['Copying files', 'Files copied'] }[a[0]] || ['Talking to Android', DONE])],
    python: a => { const f = a.find(w => /\.py$/.test(w)); let code = ''; try { code = require('fs').readFileSync(f, 'utf8'); } catch { /* no script to look in */ } return /^\s*(import|from)\s+pandas\b/m.test(code) ? ['panda', ...(/read_csv/.test(code) ? [] : ['Running pandas', DONE])] : undefined; },
    duckdb: a => has(a, /^--?(c|s|f|command|file)$/) ? ['duck'] : null,
    mysql: a => has(a, /^(-e|--execute)/) && !has(a, /^(-p|--password)$/) ? ['dolphin'] : null,
    mysqldump: a => has(a, /^(-p|--password)$/) ? null : ['dolphin', 'Backing up MySQL', 'Backup ready'],
    rabbitmqctl: () => ['rabbit', 'Asking RabbitMQ', 'Got an answer'], rabbitmqadmin: a => ['rabbit', ...(has(a, /^publish$/) ? [] : ['Asking RabbitMQ', 'Got an answer'])],
    ollama: a => a[0] === 'run' ? a.length > 2 ? ['llama'] : null : a[0] === 'serve' ? null : ['llama', ...(a[0] === 'pull' ? ['Pulling the model', 'Model is ready'] : a[0] === 'create' ? ['Making the model', 'Model is ready'] : ['Asking Ollama', DONE])],
    openclaw: a => a[0] === 'agent' ? ['lobster'] : null, capy: a => a[0] === 'dock' && (a.length < 2 || a[1] === 'init') ? null : ['capybara', 'Running Capy', DONE], ghostty: () => ['ghost'],
  };
  RUNS.gradlew = RUNS.gradle; RUNS.python3 = RUNS.python;
  // [animal, what it says, what it says after]. null if the tool needs you to type, so it runs with no animal. undefined if the tool has none
  function toolFor(args) { const name = (args[0] || '').split(/[\\/]/).pop().replace(/\.(exe|bat|cmd)$/i, '').toLowerCase(); return Object.hasOwn(RUNS, name) ? RUNS[name](args.slice(1)) : undefined; }
  const plain = args => new Promise(done => { const k = require('child_process').spawn(args[0], args.slice(1), { stdio: 'inherit' }), hold = () => {}; process.on('SIGINT', hold); k.on('error', e => { console.error(`cli-kit tools could not run it: ${e.message}`); done(127); }); k.on('close', c => { process.off('SIGINT', hold); done(c === null ? 130 : c); }); });
  async function main(args = process.argv.slice(2)) {
    if (args[0] === '--help' || args[0] === '-h') { console.log(`Tool animals: ${ORDER.map(k => `${k} (${TOOLS[k][0]})`).join(', ')}.\n\n  cli-kit tools             all ten\n  cli-kit tools go build    runs it, and the gopher shows up because it is Go\n  cli-kit tools gopher      just the gopher\n  cli-kit tools gopher npm test      any animal, around any command\n  cli-kit tools gopher --say "Compiling" --done "Shipped" make build     your own words`); return 0; }
    if (!args[0]) { const tall = (process.stdout.columns || 80) >= WIDE && (process.stdout.rows || 24) > HIGH; return sheetRun('tools', [], { rows: tall ? HIGH : 19, cols: tall ? WIDE : 51, seconds: tall ? 8.4 : TURN + 8.4, draw: (t, o) => toolAll(t, { ...o, tall }) }); }
    const word = args[0].toLowerCase(), animal = Object.hasOwn(DRAW, word) ? word : args.length === 1 ? find(word) : undefined, cmd = animal ? args.slice(1) : args, tied = cmd.length ? toolFor(cmd) : undefined;
    if (tied === null) return plain(cmd); // you type into this one, so it gets the whole terminal
    const kind = animal || tied && tied[0]; if (!kind) { console.error(`No tool animal for "${args[0]}" yet. There is one for each of these: ${ORDER.map(k => TOOLS[k][0]).join(', ')}`); return 1; }
    if (cmd.length && !process.stdin.isTTY) return plain(cmd); // and so does one that gets something piped in
    // its own tool gets its own words. Anything else says what you ran, unless you bring your own words
    const [, text, said] = !cmd.length || tied && tied[0] === kind ? [0, ...[1, 2].map(i => tied && tied[i] || TOOLS[kind][i])] : [0, sheetFit(cmd.join(' '), 19), DONE]; let printed = '';
    const code = await sheetRun('tools', cmd, { rows: 3, cols: 51, hold: 1.8, keep: false, seconds: 8.4, draw: (t, o) => { printed = o.printed; return toolLines(kind, t, { text, said, ...o, end: cmd.length ? (o.ok ? o.end : null) : FULL }); } });
    if (!code && printed.trim()) process.stdout.write((printed.length >= 200000 ? '(only the end of a long output)\n' : '') + printed + (printed.endsWith('\n') ? '' : '\n')); // the rows, or the answer
    return code;
  }
  module.exports = { TOOLS, ORDER, toolFor, toolLines, toolAll, main };
  if (require.main === module) main(sheetWords(process.argv.slice(2))).then(code => process.exit(code || 0));
})();
