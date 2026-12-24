#!/usr/bin/env python3
# Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
"""UI and UX assets for the terminal, made only of typed characters: loading states, progress bars, spinners, text effects, download waves, and git log as a subway map. Nothing to install besides Python 3.8.

Watch them:        python3 cli_kit.py
Watch one:         python3 cli_kit.py hearts
The two-line ones: python3 cli_kit.py toys
Around a command:  python3 cli_kit.py run installing -- npm install
In a shell script: python3 cli_kit.py bar hearts 40
The window's edge: python3 cli_kit.py border

In your code:
    from cli_kit import track, tqdm, bar, spin
    for x in track(items, 'hearts'): ...
    for x in track(items, 'reindeer'): ...         # one of the 10 two-line ones, see TOYS
    for x in tqdm(items, style='hearts'): ...      # needs tqdm
    for x in tqdm(items, style='stars'): ...       # one of the 12 plain tqdm bars, see TQDM
    with spin('searching', 'the docs'): ...
"""
import math
import os
import re
import signal
import subprocess
import sys
import threading
import time

__all__ = ['BARS', 'TQDM', 'TOYS', 'SPINNERS', 'bar', 'toy', 'spin', 'track', 'tqdm', 'subway', 'waves', 'ZOO', 'EFFECTS', 'effect', 'reveal', 'POSES', 'cat', 'monitor', 'WEATHER', 'weather', 'pet', 'pick', 'pick_run', 'steps', 'steps_run', 'allow', 'allow_run', 'christmas', 'meter', 'Meter', 'compact', 'compact_run', 'border', 'border_each', 'title']

# Every bar is a function (p, w, f, h) that returns pieces of text: (text, 1) is bright, (text, 0) is dim, (text, 'red') is red.
# p = 0 to 1, w = width in characters, f = a tick that goes up 30 times a second, h = 0 to 1 after it reaches 100%.
BARS = {}
FULL, LEFT, UP, NOISE = '█', ' ▏▎▍▌▋▊▉', '▁▂▃▄▅▆▇█', '#%&$?!/<>*+='


def _add(fn):
    BARS[fn.__name__] = fn
    return fn


def _round(x):
    return math.floor(x + .5)


def _hash(a, b=0):
    s = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return s - math.floor(s)


@_add
def smooth(p, w, f, h):
    n = _round(p * w * 8)
    full, part = n >> 3, n & 7
    return [(FULL * full + (LEFT[part] if part else ''), 1), ('·' * (w - full - (1 if part else 0)), 0)]


@_add
def fade(p, w, f, h):
    x, s = p * (w + 3), ''
    for i in range(w):
        d = x - i
        if d >= 4 or p >= 1: s += '█'
        elif d >= 3: s += '▓'
        elif d >= 2: s += '▒'
        elif d >= 1: s += '░'
        else: break
    return [(s, 1), ('·' * (w - len(s)), 0)]


@_add
def water(p, w, f, h):
    a, s = 1.7 * min(1, p * 5) * min(1, (1 - p) * 4), ''
    for i in range(w):
        v = p * 7 + 1 + a * math.sin(i * .62 - f * math.pi * 2 / 40) + a * .5 * math.sin(i * .29 + f * math.pi * 2 / 60)
        s += UP[max(0, min(7, _round(v) - 1))]
    return [(s, 1)]


@_add
def bricks(p, w, f, h):
    n = w // 2
    q = p * n
    k = min(n, math.floor(q))
    r, start = q - k, 2 * n - 2
    at = _round(start + (2 * k - start) * min(1, r * 1.25) ** 2)
    return [(('█▌' * k + (' ' * (at - 2 * k) + '█▌' if k < n else ''))[:w].ljust(w), 1)]


@_add
def snake(p, w, f, h):
    x = min(w - 1, math.floor(p * w))
    body = ''.join('~' if (i + f // 9) % 2 else '-' for i in range(x))
    return [(body + '@', 1), (''.join('•' if i % 3 == 2 else ' ' for i in range(x + 1, w)), 0)]


@_add
def train(p, w, f, h):
    x = _round(p * w)
    t = ('[oo]-' if f // 9 % 2 else '[••]-') * (w // 5 + 2) + '[##>'
    return [(t[len(t) - x:], 1), ('─' * (w - x), 0)]


@_add
def domino(p, w, f, h):
    x = math.floor(p * (w + 2))
    down = max(0, x - 2)
    lean = min(w, x) - down
    return [('▁' * down + '/' * lean, 1), ('|' * (w - down - lean), 0)]


@_add
def zip(p, w, f, h):
    x = math.floor(p * w)
    return [('╪' * x + ('◆' if x < w else ''), 1), (':' * (w - x - 1), 0)]


@_add
def mow(p, w, f, h):
    x = math.floor(p * w)
    body = '\\o=o'[max(0, 4 - x):]
    n = x - len(body)
    clip = ("'" if p < 1 and (f >> 2) % 2 else '.') if n > 0 else ''
    return [('.' * max(0, n - 1) + clip + ('....' if p >= 1 else body), 1), ('"' * (w - x), 0)]


@_add
def lights(p, w, f, h):
    n, out = w // 2, []
    on = math.floor(p * n + 1e-9)
    for i in range(n):
        out.append(('─', 0))
        out.append(('○' if h > 0 and (i + (f >> 2)) % 3 == 0 else '●', 1) if i < on else ('○', 0))
    return out + [(' ' * (w % 2), 0)]


@_add
def fuse(p, w, f, h):
    if p >= 1:
        m = '*' if h < .18 else '* *' if h < .34 else '*  ·  *' if h < .5 else '*  · boom ·  *'
        a = (w - len(m)) // 2
        return [(' ' * a + m + ' ' * (w - a - len(m)), 1)]
    x = math.floor(p * (w - 1))
    return [(' ' * x, 1), ('*+x+'[(f >> 1) % 4], 1), ('─' * (w - x - 2), 0), ('●', 1)]


@_add
def almost(p, w, f, h):
    x = _round(p * w)
    s = 'i said i was almost there.'.ljust(w)[:x]
    return [(s + '█', 1), ('·' * (w - x - 1), 0)] if x < w else [(s, 1)]


@_add
def pacman(p, w, f, h):
    if p >= 1:
        return [('-' * (w - 1), 0), ('C', 1)]
    x = min(w - 1, math.floor(p * w))
    return [('-' * x, 0), ('C' if (f >> 2) % 2 else 'c', 1), (''.join('•' if i % 3 == 1 else ' ' for i in range(x + 1, w)), 1)]


@_add
def classic(p, w, f, h):
    x = _round(p * (w - 2))
    return [('[' + '#' * x, 1), ('-' * (w - 2 - x), 0), (']', 1)]


@_add
def pong(p, w, f, h):
    x = math.floor(p * (w - 1))
    room = w - 1 - x
    if room < 1:
        return [('█' * (w - 1) + '|', 1)]
    span = max(1, room - 1)
    q = (f * .55) % (2 * span)
    b = min(room - 1, _round(q if q < span else 2 * span - q))
    return [('█' * x + ' ' * b + 'o' + ' ' * (room - 1 - b) + '|', 1)]


@_add
def decode(p, w, f, h):
    x = math.floor(p * w)
    noise = ''.join(NOISE[math.floor(_hash(i, f >> 1) * 12)] for i in range(x, w))
    return [('worth every second of it..'.ljust(w, '.')[:x], 1), (noise, 0)]


@_add
def fish(p, w, f, h):
    x = _round(p * w)
    body = ('><(((º>' if (f >> 3) % 2 else '>-(((º>')[max(0, 7 - x):]
    sea = ''.join('~' if (i + (f >> 2)) % 6 < 3 else '-' for i in range(w))
    return [(sea[:x - len(body)], 0), (body, 1), (sea[x:], 0)]


@_add
def hearts(p, w, f, h):
    n = math.floor(p * (w // 2) + 1e-6)
    return [('♥ ' * n, 1), ('♡ ' * (w // 2 - n) + ' ' * (w % 2), 0)]


@_add
def barcode(p, w, f, h):
    x = math.floor(p * w)
    at = math.floor((h - .1) / .65 * w) if .1 < h < .75 else -1
    code = '▌▏█▌▎▌▏██▌▏▎█▌▌▏█▎▌██▏▌▎█▌'
    return [('│', 'red') if i == at else (code[i % 26], 1) if i < x else ('·', 0) for i in range(w)]


@_add
def battery(p, w, f, h):
    cells = (w - 2) // 3
    n, out = math.floor(p * cells + 1e-6), [('[', 1)]
    for i in range(cells):
        on = i < n or (i == n and (f >> 3) % 2)
        out.append(('██', 1) if on else ('░░', 0))
        if i < cells - 1:
            out.append((' ', 0))
    return out + [(']▪', 1), (' ' * (w - cells * 3 - 2), 0)]


@_add
def disco(p, w, f, h):
    x, s = _round(p * w), ''
    for i in range(x):
        v = (math.sin(f * math.pi * 2 / 20 + i * 1.9) + math.sin(f * math.pi * 2 / 30 + i * .8) + 2) / 4
        s += UP[min(7, math.floor(v * 8))]
    return [(s, 1), ('▁' * (w - x), 0)]


@_add
def bowling(p, w, f, h):
    lane = w - 5
    if p >= 1:
        if h < .45:
            return [('_' * lane, 0), ('\\/i\\/' if h < .15 else '_\\_/_' if h < .3 else '_____', 1)]
        a = (w - 9) // 2
        return [('_' * a, 0), (' strike! ', 1), ('_' * (w - 9 - a), 0)]
    x = min(lane - 1, math.floor(p * lane))
    return [('_' * x, 0), ('●', 1), ('_' * (lane - x - 1), 0), ('iiiii', 1)]


@_add
def popcorn(p, w, f, h):
    n, rank = math.floor(p * w + 1e-6), {}
    for r, i in enumerate(sorted(range(w), key=lambda i: _hash(i, 4))):
        rank[i] = r
    return [('.', 0) if rank[i] >= n else ('*' if p < 1 and rank[i] == n - 1 else 'O' if _hash(i, 9) > .5 else 'o', 1) for i in range(w)]


@_add
def volume(p, w, f, h):
    x = _round(p * w)
    s = ''.join(UP[min(7, math.floor(i / w * 8))] for i in range(w))
    return [(s[:x], 1), (s[x:], 0)]


# name: (what it says, milliseconds per frame, frames)
# Twelve more that are plain tqdm: each is a string you can hand to tqdm yourself, tqdm(items, ascii=' >=').
# The first character is empty, the last one is full, and the ones between are the steps of the leading edge.
TQDM = {'eighths': ' ▏▎▍▌▋▊▉█', 'arrow': ' >=', 'pies': '○◔◑◕●', 'shade': ' ░▒▓█', 'tiles': '▱▰', 'bubbles': ' .oO@', 'braille': ' ⠁⠃⠇⡇⣇⣧⣷⣿', 'lines': '-=≡', 'stars': '☆★', 'rise': ' ▁▂▃▄▅▆▇█', 'dots': '·•●', 'sticks': '_/|'}


def _tq(chars, p, w):
    """tqdm's own rule for drawing a bar from one of those strings (Bar.__format__ in tqdm/std.py)."""
    ns = len(chars) - 1
    full, part = divmod(int(p * w * ns), ns)
    if full >= w:
        return [(chars[ns] * w, 1)]
    return [(chars[ns] * full + (chars[part] if part else ''), 1), (chars[0] * (w - full - (1 if part else 0)), 0)]


def _draw(name):
    return BARS[name] if name in BARS else ZOO[name] if name in ZOO else lambda p, w, f, h: _tq(TQDM[name], p, w)


# Ten more that are two lines tall, drawn in braille dots: eight for the holidays and two desk toys.
# Every toy is a function (c, p, f, h) that sets dots on c, a strip 44 dots wide and 8 tall (22 characters by 2).
# A dot is bright, dim, red, yellow, green, or blue. A character has one color, as in a real terminal.
TOYS = {}
_BRIGHT, _DIM, _RED, _YELLOW, _GREEN, _BLUE = range(6)
_BIT = ((1, 2, 4, 64), (8, 16, 32, 128))
_TAU = math.pi * 2
_FIVE = (6, 14, 22, 30, 38)
_DEER = ('.....#.#.', '......#..', '......##.', '#.....#..', '.######..', '.######..')
_LEGS = (('.#....#..', '.#....#..'), ('.#....#..', '#......#.'), ('.#....#..', '..#..#...'))
_SLEIGH = ('##...........', '.##..........', '.##.......##.', '.###.....##..', '.##########..', '..########...', '...#....#...#', '.###########.')
# a toy train, 37 dots long: three cars and the engine
_TRAIN = ('...........................####....#.', '...........................####....#.', '...........................####....#.', '#######..#######..#######..####.#####', '#######..#######..#######..##########', '#####################################', '##...##..##...##..##...##...##.##.##.')
# the candy cane, one character at a time from the straight end to the tip of the hook: (where, which dots)
_CANE = ((23, 246), (24, 246), (25, 246), (26, 246), (27, 246), (28, 246), (29, 246), (30, 246), (31, 246), (32, 246), (33, 246), (34, 246), (35, 246), (36, 246), (37, 246), (38, 246), (39, 246), (40, 246), (41, 246), (42, 126), (43, 15), (21, 198), (20, 183), (19, 126), (18, 240))


def _toy(fn):
    TOYS[fn.__name__] = fn
    return fn


def _clamp(x):
    return max(0, min(1, x))


def _ease(x):
    x = _clamp(x)
    return x * x * (3 - 2 * x)


class _Strip:
    def __init__(self):
        self.b = [[0] * 44 for _ in range(6)]

    def set(self, l, x, y):
        x, y = _round(x), _round(y)
        if 0 <= x < 44 and 0 <= y < 8:
            self.b[l][(y >> 2) * 22 + (x >> 1)] |= _BIT[x & 1][y & 3]

    def line(self, l, x0, y0, x1, y1):
        n = max(1, math.ceil(max(abs(x1 - x0), abs(y1 - y0))))
        for i in range(n + 1):
            self.set(l, x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)

    def fill(self, l, cx, cy, r):
        for y in range(math.floor(cy - r), math.ceil(cy + r) + 1):
            for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
                if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r + .3:
                    self.set(l, x, y)

    def art(self, l, x, rows):
        for y, s in enumerate(rows):
            for i, ch in enumerate(s):
                if ch == '#':
                    self.set(l, x + i, y)


@_toy
def jinglebells(c, p, f, h):
    """Five bells on strings, and the end ones swing."""
    th = .7 * (1 - _ease(h)) * math.sin(f / 30 * _TAU / 1.2)
    c.line(_DIM, 10, 0, 34, 0)
    for i, x in enumerate((14, 18, 22, 26, 30)):
        a = th if (i == 0 and th < 0) or (i == 4 and th > 0) else 0
        bx, by = x + 5.5 * math.sin(a), 5.5 * math.cos(a)
        c.line(_DIM, x, 1, bx, by - 2)
        c.fill(_BRIGHT, bx, by, 1.5)


@_toy
def sleigh(c, p, f, h):
    """Glides across and leaves a track."""
    x = _round(31 * _ease(p))
    for i in range(0, x, 2):
        c.set(_DIM, i, 7)
    c.art(_BRIGHT, x, _SLEIGH)


@_toy
def toytrain(c, p, f, h):
    """Three cars and an engine pull in, with smoke over the cars."""
    x = _round(-27 + 34 * p)
    for i in range(0, 44, 2):
        if i < x - 1 or i > x + 37:
            c.set(_DIM, i, 7)
    c.art(_BRIGHT, x, _TRAIN)
    for k in range(3):
        px = x + 24 - 7 * k - int(f // 5) % 7
        if k >= 3 * h and px >= 0:
            c.set(_BRIGHT, px, 0)
            if k < 2:
                c.set(_BRIGHT, px + 1, 0)


@_toy
def trees(c, p, f, h):
    """Five trees grow one at a time, and each gets its star when it is done."""
    for k, cx in enumerate(_FIVE):
        q = _clamp(p * 5 - k)
        if not q:
            for dx in (-3, -1, 1, 3):
                c.set(_DIM, cx + dx, 7)
            continue
        n = max(1, _round(q * 7))
        for j, w in enumerate((1, 3, 5, 3, 5, 7, 1)):
            if j >= 7 - n:
                for x in range(w):
                    c.set(_BRIGHT, cx - (w >> 1) + x, j + 1)
        if q >= 1:
            c.set(_BRIGHT, cx, 0)


@_toy
def candycane(c, p, f, h):
    """Stripes fill in from the straight end, and the hook comes last."""
    n, turn = _round(p * len(_CANE)), f // 10 if p < 1 else 0
    for i, (at, dots) in enumerate(_CANE):
        c.b[_DIM if i >= n else _RED if (i + turn) % 2 else _BRIGHT][at] |= dots


@_toy
def snowfall(c, p, f, h):
    """Flakes fall, and the snow on the ground builds up from the left."""
    t, w = f / 30, _round(p * 44)

    def top(x):
        return 8 - min(_round(3.6 + 1.3 * math.sin(x * .45) + .5 * math.sin(x * 1.3 + 1)), w - x)

    for x in range(w):
        for y in range(top(x), 8):
            c.set(_BRIGHT, x, y)
    for i in range(16):
        x = (i * 7 + 3) % 44 + _round(math.sin(t * 1.3 + i))
        y = math.floor((t * (3 + i % 3) + i * 2.7) % 10) - 1
        if y < 9 * h - 1 or x < 0 or x > 43 or (x < w and y >= top(x) - 1):
            continue
        c.set(_BRIGHT, x, y)


@_toy
def slinky(c, p, f, h):
    """A wave runs down the coil until it settles."""
    r = 1 - _ease(h)
    for i in range(601):
        s = i / 600
        c.set(_BRIGHT, 1.5 + s * 41 + 2.4 * r * math.sin(_TAU * (s * 2.5 - f / 30 / 1.2)) * math.sin(math.pi * s), 3.5 + 3.4 * math.sin(_TAU * 10 * s))


@_toy
def reindeer(c, p, f, h):
    """Four trot in, a quarter each, and the one in front has a red nose."""
    for k in range(4):
        back = max(0, (k + 1) / 4 - p) * 136
        x = _round(34 - 11 * k - back)
        if x < -8:
            continue
        c.art(_BRIGHT, x, _DEER + _LEGS[1 + (math.floor(back / 3) & 1) if back > 0 else 0])
        c.set(_RED if k == 0 and back <= 0 else _BRIGHT, x + 8, 2)


@_toy
def fidget(c, p, f, h):
    """Five fidget spinners that slow to a stop."""
    a0 = -math.pi / 2 - 40.5 + (81 * (p - p * p / 2) if p < 1 else 40.5)
    for i, cx in enumerate(_FIVE):
        for k in range(3):
            a = (-1 if i % 2 else 1) * a0 + k * _TAU / 3
            c.fill(_BRIGHT, cx + 2.9 * math.cos(a), 3.5 + 2.9 * math.sin(a), .8)
        c.set(_BRIGHT, cx, 3)
        c.set(_BRIGHT, cx, 4)


@_toy
def presents(c, p, f, h):
    """Five boxes drop in one at a time, and each gets a bow."""
    for k, cx in enumerate(_FIVE):
        q = _clamp(p * 5 - k)
        if not q:
            for dx in (-3, -1, 1, 3):
                c.set(_DIM, cx + dx, 7)
            continue
        off = -_round(max(0, 1 - q / .7) * 5)
        for x in range(-3, 4):
            c.set(_BRIGHT, cx + x, 3 + off)
            if x:
                for y in range(4, 8):
                    c.set(_BRIGHT, cx + x, y + off)
        if q >= 1:
            c.set(_BRIGHT, cx - 1, 1)
            c.set(_BRIGHT, cx + 1, 1)
            c.set(_BRIGHT, cx, 2)


_TONE = (1, 0, 'red', 'yellow', 'green', 'blue')
_CODE = {'red': 31, 'yellow': 33, 'green': 32, 'blue': 34}


def _toy_pieces(name, p, f, h):
    c = _Strip()
    TOYS[name](c, _clamp(p), f, h)
    rows = []
    for row in (0, 1):
        out = []
        for i in range(22):
            at, dots, tone = row * 22 + i, 0, 1
            for l in (_RED, _YELLOW, _GREEN, _BLUE):
                if not dots and c.b[l][at]:
                    dots, tone = c.b[l][at], _TONE[l]
            if not dots:
                dots = c.b[_BRIGHT][at] | c.b[_DIM][at]
                tone = 1 if c.b[_BRIGHT][at] or not dots else 0
            ch = chr(0x2800 + dots) if dots else ' '
            if out and out[-1][1] == tone:
                out[-1][0] += ch
            else:
                out.append([ch, tone])
        rows.append(out)
    return rows


def toy(name, progress, tick=None, after=0, color=True):
    """One of the two-line loading states as two lines of text:  top, bottom = toy('sleigh', 0.4)"""
    _check(name, TOYS)
    rows = _toy_pieces(name, progress, _tick() if tick is None else tick, after)
    return [''.join(s if not color or on == 1 else '\x1b[2m' + s + '\x1b[22m' if on == 0 else '\x1b[{}m{}\x1b[39m'.format(_CODE[on], s) for s, on in row) for row in rows]


SPINNERS = {
    'thinking': ('Thinking', 200, ["◌", "○", "◎", "◉", "◉", "◎", "○", "◌"]),
    'searching': ('Searching', 100, ["●···", "·●··", "··●·", "···●", "···●", "··●·", "·●··", "●···"]),
    'reading': ('Reading', 200, ["▬╍╍╍", "╍▬╍╍", "╍╍▬╍", "╍╍╍▬", "╍╍╍╍"]),
    'writing': ('Writing', 100, ["█   ", "█   ", "▪█  ", "▪█  ", "▪▪█ ", "▪▪█ ", "▪▪▪█", "▪▪▪█", "▪▪▪ ", "▪▪▪ ", "▪▪▪ ", "▪▪▪ ", "▪▪▪█", "▪▪▪█", "▪▪▪█", "▪▪▪█"]),
    'installing': ('Installing', 100, ["▁▁▁▁", "▔▁▁▁", "▀▁▁▁", "▄▁▁▁", "▄▔▁▁", "▄▀▁▁", "▄▄▁▁", "▄▄▔▁", "▄▄▀▁", "▄▄▄▁", "▄▄▄▔", "▄▄▄▀", "▄▄▄▄", "▄▄▄▄", "▄▄▄▄", "▄▄▄▄"]),
    'compiling': ('Compiling', 100, ["▌  ▐", "▌  ▐", "▌  ▐", "▐  ▌", " ▌▐ ", " ▐▌ ", " ▐▌ ", " ▐▌ "]),
    'runningTests': ('Running tests', 200, ["○○○○", "○○○○", "○●○○", "○●○●", "●●○●", "●●●●", "●●●●", "●●●●"]),
    'retrying': ('Retrying', 100, ["●··▕", "●··▕", "●··▕", "●··▕", "●··▕", "●··▕", "·●·▕", "··●▕", "··●▐", "··●▐", "··●▕", "··●▕", "··●▕", "··●▕", "··●▕", "··●▕"]),
    'thinkingDeeper': ('Thinking deeper', 400, ["◐", "◓", "◑", "◒"]),
    'waitingForYou': ('Waiting for you', 500, ["◉", "○"]),
    'deploying': ('Deploying', 100, ["▁▁▁", "▁▁▁", "▂▁▁", "▃▁▁", "▄▁▁", "▅▂▁", "▆▃▁", "▇▄▁", "█▅▂", "▀▆▃", "▔▇▄", " █▅", "▁▀▆", "▁▔▇", "▁ █", "▁▁▀", "▁▁▔", "▁▁ ", "▁▁▁", "▁▁▁"]),
    'planning': ('Planning', 100, ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]),
    'randomSelection': ('Random selection', 100, ["○○○●", "○○●○", "○●○○", "○○●○", "○○○●", "○○●○", "●○○○", "○●○○", "○○○●", "○○○●", "○●○○", "○●○○", "○○○●", "○○○●", "○○●○", "○○●○", "●○○○", "●○○○", "●○○○", "○●○○", "○●○○", "○●○○", "○○●○", "○○●○", "○○●○", "○○●○", "○○●○", "○○●○", "··●·", "··●·", "··●·", "··●·", "··●·", "··●·", "··●·", "··●·", "··●·", "··●·", "··●·", "··●·", "●○○○", "○○●○", "○○○●", "○○●○", "○●○○", "●○○○", "○○○●", "○●○○", "○○●○", "○○●○", "○●○○", "○●○○", "●○○○", "●○○○", "○●○○", "○●○○", "●○○○", "●○○○", "●○○○", "○○●○", "○○●○", "○○●○", "●○○○", "●○○○", "●○○○", "●○○○", "●○○○", "●○○○", "●···", "●···", "●···", "●···", "●···", "●···", "●···", "●···", "●···", "●···", "●···", "●···"]),
    'streaming': ('Streaming', 100, ["▁▃▅▇", "▃▅▇█", "▅▇█▇", "▇█▇▅", "█▇▅▃", "▇▅▃▁", "▅▃▁▃", "▃▁▃▅"]),
    'spinningUp': ('Spinning up', 100, ["|", "/", "-", "\\"]),
    'undoing': ('Undoing', 100, ["···◀", "··◀◀", "·◀◀·", "◀◀··", "◀···"]),
    'handingOff': ('Handing off', 100, ["◉···", "◉···", "◉···", "◉›··", "◉·›·", "◉··›", "◉··●", "◉›·●", "◉·›●", "◉·●●", "◉›●●", "◉●●●", "◉●●●", "◉●●●", "◉●●●", "◉●●●", "◉●●●", "◉●●●", "◉●●●", "◉●●●"]),
    'compacting': ('Compacting', 100, ["░░░░", "░░░░", "░░░░", "░░░░", "░░░░", "▒░░ ", "▒░░ ", "▒▒  ", "▒▒  ", "▓░  ", "▓░  ", "█   ", "█   ", "█   ", "█   ", "█   ", "█   ", "█   ", "█   ", "█   "]),
    'reviewing': ('Reviewing', 200, ["····", "✔···", "✔✔··", "✔✔✘·", "✔✔✘✔", "✔✔✘✔", "✔✔✘✔", "✔✔✘✔", "✔✔✘✔", "····"]),
    'connecting': ('Connecting', 100, ["●──○", "○•─○", "○─•○", "○──●", "○──●", "○─•○", "○•─○", "●──○"]),
    'findingTheBug': ('Finding the bug', 100, ["████", "████", "████", "██··", "██··", "██··", "·█··", "·█··", "·█··", "·▐··", "·▐··", "·▐··", "·▐··", "·▐··", "·▐··", "·▐··", "·▐··", "·▐··", "·▐··", "·▐··"]),
    'rateLimited': ('Rate limited', 500, ["◷", "◶", "◵", "◴"]),
    'done': ('Done', 1000, ["✔"]),
}

# ---------------------------------------------------------------------------
# Ten animals. Same rules as the bars above, and a piece can also be green, yellow, or blue.

ZOO = {}
_COLOR = {'red': 31, 'green': 32, 'yellow': 33, 'blue': 34}


def _zoo(fn):
    ZOO[fn.__name__] = fn
    return fn


def _join(cells):
    """Joins single characters back into pieces."""
    out = []
    for ch, tone in cells:
        if out and out[-1][1] == tone:
            out[-1][0] += ch
        else:
            out.append([ch, tone])
    return [(s, tone) for s, tone in out]


@_zoo
def bunny(p, w, f, h):
    """Hops along a row of carrots and eats every one."""
    x = math.floor(p * (w - 5))

    def row(a, b, on):
        return (''.join(('.' if on else 'v') if i % 3 == 1 and i != x - 1 and i != x + 5 else ' ' for i in range(a, b)), on)
    body = ('(^.^)' if h > .4 else '(\\_/)') if p >= 1 else '(|_|)' if x % 3 else '(\\_/)'
    return [row(0, x, 1), (body, 1), row(x + 5, w, 0)]


@_zoo
def worm(p, w, f, h):
    """Bunches up, then stretches."""
    k = math.floor(p * 2 * ((w - 5) // 2) + 1e-9)
    x = w - 5 if p >= 1 else 2 * (k >> 1)
    if k & 1:
        return [('_' * (x + 2), 1), ('/\\o', 'green'), ('·' * (w - x - 5), 0)]
    return [('_' * x, 1), ('----o', 'green'), ('·' * (w - x - 5), 0)]


@_zoo
def frog(p, w, f, h):
    """Hops from lily pad to lily pad, and leaves its jumps behind it."""
    n = (w - 2) // 6
    s = p * n
    k = min(n, math.floor(s + 1e-9))
    q = s - k if k < n else 0
    air = 1 + min(4, math.floor((q - .6) / .4 * 5)) if q > .6 else 0
    arc, cells = ".·'·.", []
    for i in range(w):
        j = (i - 1) // 6
        d = i - 1 - 6 * j
        if i < 1 or j > n or (j == n and d):
            cells.append((' ', 0))
        elif not d:
            cells.append(('@', 'green') if j == k and not air else ('o', 1 if j <= k else 0))
        elif j < k:
            cells.append((arc[d - 1], 1))
        elif j == k and air:
            cells.append(('@', 'green') if d == air else (arc[d - 1], 1) if d < air else (' ', 0))
        else:
            cells.append((' ', 0))
    return _join(cells)


@_zoo
def lizard(p, w, f, h):
    """Its tongue reaches for a fly, and it changes color on the way: blue, yellow, green."""
    reach = w - 6
    n = math.floor(p * reach) if p < 1 else math.floor(reach * (1 - h) + 1e-9)
    body = ('@=(o>', 'blue' if p < 1 / 3 else 'yellow' if p < 2 / 3 else 'green')
    if p >= 1 and h >= 1:
        return [body, (' ' * (w - 5), 0)]
    if p < 1:
        return [body, ('─' * n, 'red'), (' ' * (reach - n), 0), ('*' if (f >> 2) % 2 else '+', 1)]
    return [body, ('─' * n + '*', 'red'), (' ' * (reach - n), 0)]


@_zoo
def spider(p, w, f, h):
    """Crawls across and spins the thread behind it."""
    x = math.floor(p * (w - 1))
    return [('─' * x, 1), ('Ж' if p < 1 and (f >> 3) % 2 else 'ж', 1), ('·' * (w - 1 - x), 0)]


@_zoo
def ducks(p, w, f, h):
    """Five ducklings swim in behind their mother, one at a time."""
    s = p * 5
    n = min(5, math.floor(s + 1e-9))
    cells = [('~' if (i + (f >> 3)) % 4 < 2 else '-', 0) for i in range(w)]

    def put(at, text, tone):
        for i, ch in enumerate(text):
            if 0 <= at + i < w:
                cells[at + i] = (ch, tone)
    put(w - 5, '_(o)>', 1)
    for k in range(5):
        slot = w - 5 - 4 * (k + 1)
        if k < n:
            put(slot, '_o>', 'yellow')
        elif k == n:
            put(math.floor((s - n) * (slot + 3)) - 3, '_o>', 'yellow')
    return _join(cells)


@_zoo
def snail(p, w, f, h):
    """Takes its time, and leaves a trail."""
    x = math.floor(p * (w - 3))
    return [('_' * x, 1), ('_@ ' if p >= 1 and h > .5 else '_@"' if (f >> 4) % 4 else "_@'", 1), ('_' * (w - 3 - x), 0)]


@_zoo
def bat(p, w, f, h):
    """Flaps across the night, and the stars come out behind it."""
    x = math.floor(p * (w - 9))

    def sky(a, b, tone):
        return (''.join(('*' if tone else '.') if _hash(i, 3) > .62 else ' ' for i in range(a, b)), tone)
    return [sky(0, x, 1), ('\\/^-.-^\\/' if p >= 1 and h > .4 else '\\/^._.^\\/' if (f >> 2) % 2 else '/\\^._.^/\\', 1), sky(x + 9, w, 0)]


@_zoo
def mouse(p, w, f, h):
    """Follows the crumbs to the cheese, and eats it."""
    x = math.floor(p * (w - 10))
    bite = 0 if p < 1 else min(4, math.floor(h * 5 + 1e-9))
    crumbs = ''.join('.' if i % 2 else ' ' for i in range(x + 6, w - 4))
    return [(' ' * (x + bite), 0), ('~(_)°>', 1), (crumbs, 0), ('[o°]'[bite:], 'yellow')]


@_zoo
def crab(p, w, f, h):
    """Walks sideways, and waves when it gets there."""
    x = math.floor(p * (w - 7))
    if p >= 1:
        body = '\\(;,;)/' if (f >> 2) % 2 and h < 1 else 'V(;,;)V'
    else:
        body = 'v(;,;)v' if (f >> 3) % 2 else 'V(;,;)V'
    return [('.' * x, 1), (body, 'red'), ('.' * (w - 7 - x), 0)]


_ALL = dict(BARS, **TQDM)
_ALL.update(ZOO)


def _check(name, table):
    if name not in table:
        raise ValueError('No {} called "{}". Try one of these: {}'.format('loading state' if table is not SPINNERS else 'spinner', name, ', '.join(list(table) + (list(TOYS) if table is _ALL else []))))


def _tick():
    return int(time.time() * 30)


def _live(out):
    return bool(getattr(out, 'isatty', lambda: False)())


def bar(name, progress, width=26, tick=None, after=0, color=True):
    """One bar as text. progress goes from 0 to 1."""
    _check(name, _ALL)
    pieces = _draw(name)(max(0, min(1, progress)), width, _tick() if tick is None else tick, after)
    if not color:
        return ''.join(s for s, _ in pieces)
    return ''.join('\x1b[{}m'.format(_COLOR[on]) + s + '\x1b[39m' if on in _COLOR else s if on else '\x1b[2m' + s + '\x1b[22m' for s, on in pieces if s)


class spin:
    """A spinner that runs until the block ends:  with spin('searching', 'the docs'): ..."""

    def __init__(self, name, detail='', done='Done', out=None):
        _check(name, SPINNERS)
        self.name, self.detail, self.done, self.out = name, detail, done, out or sys.stderr
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        verb, ms, frames = SPINNERS[self.name]
        if not _live(self.out):
            self.out.write((verb + ' ' + self.detail).rstrip() + '\n')
            return self

        def loop():
            i = 0
            while not self._stop.is_set():
                self.out.write('\r\x1b[2K{}  {} \x1b[2m{}\x1b[22m'.format(frames[i % len(frames)], verb, self.detail))
                self.out.flush()
                i += 1
                self._stop.wait(ms / 1000)
        self.out.write('\x1b[?25l')
        self._thread = threading.Thread(target=loop, daemon=True)
        self._thread.start()
        return self

    def stop(self, said=None, mark='✔'):
        said = self.done if said is None else said
        self._stop.set()
        if self._thread:
            self._thread.join()
            self._thread = None
            self.out.write('\r\x1b[2K{}  {}\n\x1b[?25h'.format(mark, said))
        else:
            self.out.write(said + '\n')
        self.out.flush()

    __enter__ = start

    def __exit__(self, kind, *_):
        self.stop('Stopped', '✘') if kind else self.stop()


def track(items, name='classic', total=None, width=26, out=None, title=None):
    """Loops over items and draws a bar while it goes:  for x in track(items, 'hearts'): ...
    The percent in the window's title too:  for x in track(items, 'hearts', title='npm install'): ..."""
    tall = name in TOYS  # the two-line ones
    deep = 8 if name == 'waves' else 0  # the water, eight lines tall
    if not tall and not deep and name != 'border':
        _check(name, _ALL)
    out = out or sys.stderr
    if total is None:
        items = items if hasattr(items, '__len__') else list(items)
        total = len(items)
    if not _live(out):
        for x in items:
            yield x
        return
    named, say = str(title) if title else '', globals()['title']
    if name == 'border':  # the one that runs around the edge of the window
        for x in _border_track(items, total, out, named):
            yield x
        return

    def show(n):
        p = min(1, n / total) if total else 1
        pct = str(int(p * 100 + 1e-9)) + '%'
        if named:
            say(named + ' — ' + pct, out)
        if deep:
            out.write('\n'.join('\r\x1b[2K' + l for l in waves(p, None, 1 if p >= 1 else 0, width, deep)) + '\x1b[{}A\r'.format(deep - 1))
        elif tall:
            top, bottom = toy(name, p, after=1 if p >= 1 else 0)
            out.write('\r\x1b[2K{}\n\x1b[2K{} {:>4}\x1b[1A\r'.format(top, bottom, pct))
        else:
            out.write('\r\x1b[2K{} {:>4}'.format(bar(name, p, width), pct))
        out.flush()
    last, n = 0, 0
    if named:
        _title_keep(out)
    out.write('\x1b[?25l')
    try:
        show(0)
        for x in items:
            yield x
            n += 1
            if time.time() - last > 1 / 30:
                show(n)
                last = time.time()
        show(n)
    finally:
        out.write(('\n' * deep if deep else '\n\n' if tall else '\n') + '\x1b[?25h')
        out.flush()
        if named:
            say('', out)


def tqdm(*args, **kwargs):
    """The real tqdm with one of these bars in it. Takes everything tqdm takes, plus style='hearts' and width=26."""
    try:
        from tqdm import tqdm as real
    except ImportError:
        raise ImportError('This one needs tqdm:  pip install tqdm') from None
    name, width = kwargs.pop('style', 'classic'), kwargs.pop('width', 26)
    _check(name, _ALL)
    if name in TQDM:  # tqdm draws these itself
        kwargs.setdefault('ascii', TQDM[name])
        return real(*args, **kwargs)

    class Styled(real):
        def __str__(self):
            d = self.format_dict
            if d.get('total') and not d.get('bar_format'):
                text = bar(name, d['n'] / d['total'], width, color=_live(getattr(self, 'fp', sys.stderr)))
                text = '{l_bar}' + text.replace('{', '{{').replace('}', '}}')
                line = self.format_meter(**dict(d, bar_format=text + '{r_bar}'))
                # in a small window, leave out the times instead of wrapping onto a second line
                if not d.get('ncols') or len(re.sub('\x1b\\[[0-9;]*m', '', line)) <= d['ncols']:
                    return line
                d = dict(d, bar_format=text + '|')
            return self.format_meter(**d)
    return Styled(*args, **kwargs)


# seconds for one run, and how far along it is at the start
_RUN = dict(smooth=(12, .50), fade=(4, .30), water=(12, .44), bricks=(12, .36), snake=(6, .52), train=(6, .60), domino=(4, .42), zip=(6, .30), mow=(6, .24), lights=(12, .62), fuse=(12, .46), almost=(12, .56), pacman=(12, .42), classic=(12, .30), pong=(12, .36), decode=(6, .40), fish=(12, .52), hearts=(6, .48), barcode=(6, .42), battery=(6, .56), disco=(12, .60), bowling=(4, .34), popcorn=(6, .30), volume=(4, .50),
            eighths=(12, .52), arrow=(6, .30), pies=(12, .62), shade=(4, .44), tiles=(12, .36), bubbles=(6, .56), braille=(12, .24), lines=(4, .70), stars=(12, .48), rise=(6, .40), dots=(12, .66), bunny=(12, .40), worm=(12, .30), frog=(6, .52), lizard=(6, .36), spider=(12, .58), ducks=(12, .46), snail=(12, .24), bat=(6, .30), mouse=(6, .62), crab=(4, .42), sticks=(4, .20))


def _row(name, t):
    if name in TOYS:  # nine seconds to load, then a second and a half at rest, as in the video
        u = t % 10.5
        p = min(1, u / 9)
        top, bottom = toy(name, p, int(t * 30), _clamp(u - 9), _live(sys.stdout))
        return '{:<11} {}\n{:<11} {} {:>4}'.format('', top, name, bottom, str(int(p * 100 + 1e-9)) + '%')
    if name in _ALL:
        secs, off = _RUN[name]
        u = (t / secs + off) % 1
        p = min(1, u / .86)
        return '{:<8} {} {:>4}'.format(name, bar(name, p, 26, int(t * 30), max(0, (u - .86) / .14)), str(int(p * 100 + 1e-9)) + '%')
    verb, ms, frames = SPINNERS[name]
    return '{:<6}{:<18}\x1b[2m{}\x1b[22m'.format(frames[int(t * 1000 / ms) % len(frames)], verb, name)


def _watch(names):
    out = sys.stdout
    if not _live(out):
        print('\n'.join(_row(n, 4 if n in TOYS else 0) for n in names))
        return
    t0, up, stop = time.time(), 0, []
    before = signal.signal(signal.SIGINT, lambda *_: stop.append(1))  # finish the frame, then stop
    out.write('\x1b[?25l\n')
    try:
        while True:
            last = bool(stop)
            t, rows = time.time() - t0, os.get_terminal_size().lines - 2
            tall = 2 if names[0] in TOYS else 1
            per = 12 // tall if len(names) * tall > rows else len(names)
            start = int(t / 12) * per % (-(-len(names) // per) * per)
            lines = [line for n in names[start:start + per] for line in _row(n, t).split('\n')]
            out.write(('\x1b[{}A\r'.format(up) if up else '') + ''.join(s + '\x1b[K\n' for s in lines) + '\x1b[J')
            out.flush()
            up = len(lines)
            if last:
                break
            time.sleep(1 / 30)
    finally:
        signal.signal(signal.SIGINT, before)
        out.write('\x1b[?25h')
        out.flush()


def _run(args):
    if len(args) < 2 or args[0] not in SPINNERS or (args[1] == '--' and len(args) < 3):
        print('Like this:  cli-kit run installing -- npm install\nSpinners: ' + ', '.join(SPINNERS))
        return 1
    command = args[2:] if args[1] == '--' else args[1:]
    s = spin(args[0], ' '.join(command)).start()
    try:
        done = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except KeyboardInterrupt:
        s.stop('Stopped', '✘')
        return 130
    except OSError as e:
        s.stop(str(e), '✘')
        return 127
    s.stop('Done' if done.returncode == 0 else 'Failed', '✔' if done.returncode == 0 else '✘')
    sys.stdout.flush()
    sys.stdout.buffer.write(done.stdout)
    return done.returncode


def _print(args):
    try:
        text = bar(args[0], float(args[1].rstrip('%')) / 100, int(args[2]) if len(args) > 2 else 26)
    except (IndexError, ValueError, KeyError):
        print('Like this:  cli-kit bar hearts 40\nLoading states: ' + ', '.join(_ALL))
        return 1
    print(text)
    return 0


# Twelve ways to print one line: typewriter, flip, decode, slide, unfold, squeeze, wave, fade, highlight, shuffle, glitch, and rain.
# Every effect uses only whole characters in whole cells, so all of them work in a real terminal.
_TEXT_NOISE = '#%&$?!/<>*+='
_TEXT_DROPS = ("'", '·', '.', '_')


_TEXT_ABC = 'abcdefghijklmnopqrstuvwxyz'


def _text_flap(ch, left):
    """A split-flap board: the letter this one shows when it still has `left` flips to go."""
    low = ch.lower()
    a = _TEXT_ABC.find(low) if len(low) == 1 else -1
    if a >= 0:
        c = _TEXT_ABC[(a - left) % 26]
        return c if ch == low else c.upper()
    n = '0123456789'.find(ch)
    return '0123456789'[(n - left) % 10] if n >= 0 else ch


def _text_cells(name, m, s, f):
    """One effect at s seconds, as a row of cells: [character, tone]. Tone 1 is plain, a smaller number is grayer, or 'inv', 'red', 'cyan'."""
    n_all, out, blink = len(m), {}, (f >> 4) % 2 == 0

    def put(c, chars, tone=1):
        for i, ch in enumerate(chars):
            if c + i >= 0:
                out[c + i] = [ch, tone]

    if name == 'typewriter':
        n = min(n_all, math.floor(s / (n_all * .125) * (n_all + 1))) if n_all else 0
        put(0, m[:n])
        if n < n_all or blink:
            put(n, ['█'])
    elif name == 'flip':
        for i, ch in enumerate(m):
            if ch == ' ':
                continue
            left = math.ceil((.5 + i * .08 - s) * 15)
            out[i] = [ch, 1] if left <= 0 else [_text_flap(ch, left), .6]
    elif name == 'decode':
        for i, ch in enumerate(m):
            if s > .25 + i * .1:
                out[i] = [ch, 1]
            elif ch != ' ':
                out[i] = [_TEXT_NOISE[math.floor(_hash(i, f >> 1) * 12)], .5]
    elif name == 'slide':
        u = 1 - _clamp(s / .9)
        x = _round(14 * u * u * u)
        put(x, m)
        if x:
            put(0, ['·'] * x, .3)
    elif name == 'unfold':
        half = n_all / 2
        n = min(math.ceil(half), math.ceil(_clamp(s / .9) * half))
        mid = math.floor(half)
        a, b = max(0, mid - n), min(n_all, mid + n)
        put(a, m[a:b])
        if a > 0 or b < n_all:
            if a >= 1:
                put(a - 1, ['['], .55)
            if b < n_all:
                put(b, [']'], .55)
    elif name == 'squeeze':
        g = 1 - _ease(s / 1.1)
        for i, ch in enumerate(m):
            put(i + _round(i * g), [ch])
    elif name == 'wave':
        x = -2 + (s % 1.5) * (n_all + 1)
        for i, ch in enumerate(m):
            out[i] = [ch.upper(), 1] if abs(i - x) < 1.6 else [ch, .72]
    elif name == 'fade':
        for i, ch in enumerate(m):
            v = _clamp((s - i * .07) / .6)
            if v > .04:
                out[i] = [ch, math.ceil(v * 5) / 5]
    elif name == 'highlight':
        n, a = math.floor(_clamp(s / .5) * n_all), math.floor(_clamp((s - .75) / .5) * n_all)
        put(0, m[:a])
        if n > a:
            put(a, m[a:n], 'inv')
    elif name == 'shuffle':
        # the letters start in a mixed-up order that is the same every time, then go home one by one
        now = sorted(range(n_all), key=lambda i: _hash(i, 7))
        n = min(n_all, max(0, math.floor((s - .2) / .08)))
        for k in range(n):
            j = now.index(k)
            now[j], now[k] = now[k], k
        for i, src in enumerate(now):
            if m[src] != ' ':
                out[i] = [m[src], 1 if i < n else .6]
    elif name == 'glitch':
        for i, ch in enumerate(m):
            h = _hash(i, f >> 1)
            if s < 1.3 and ch != ' ' and h > .72:
                out[i] = [_TEXT_NOISE[math.floor(_hash(i + 40, f >> 1) * 12)], 'red' if h > .86 else 'cyan']
            else:
                out[i] = [ch, 1]
    elif name == 'rain':
        for i, ch in enumerate(m):
            if ch == ' ':
                continue
            k = math.floor((s - _hash(i, 5) * .8) / .1)
            if k >= 0:
                out[i] = [_TEXT_DROPS[k], .7] if k < 4 else [ch, 1]
    else:
        return None
    return [out.get(i, [' ', 1]) for i in range(max(out) + 1)] if out else []


# how many seconds each one takes to finish
_TEXT_LENGTH = {
    'typewriter': lambda m: len(m) * .125, 'flip': lambda m: .5 + len(m) * .08, 'decode': lambda m: .3 + len(m) * .1, 'slide': lambda m: .9,
    'unfold': lambda m: .9, 'squeeze': lambda m: 1.1, 'wave': lambda m: 1.5, 'fade': lambda m: .6 + len(m) * .07, 'highlight': lambda m: 1.25,
    'shuffle': lambda m: .25 + len(m) * .08, 'glitch': lambda m: 1.3, 'rain': lambda m: 1.25,
}
EFFECTS = list(_TEXT_LENGTH)
# the twelve in the video: how long each one's loop is, and where it is when it opens
_TEXT_RUN = {'typewriter': (4, .9), 'flip': (3, .55), 'decode': (2.4, .75), 'slide': (2, .22), 'unfold': (2.4, .42), 'squeeze': (3, .1), 'wave': (3, .85), 'fade': (2.4, .62), 'highlight': (3, .95), 'shuffle': (3, .35), 'glitch': (2, .4), 'rain': (3, .62)}


def _text_paint(row, color):
    out, i = '', 0
    while i < len(row):
        j, s, tone = i, '', row[i][1]
        while j < len(row) and row[j][1] == tone:
            s += row[j][0]
            j += 1
        if not color or tone == 1:
            out += s
        elif tone == 'inv':
            out += '\x1b[7m' + s + '\x1b[27m'
        else:
            out += '\x1b[38;5;{}m{}\x1b[39m'.format(203 if tone == 'red' else 80 if tone == 'cyan' else 232 + _round(tone * 21), s)
        i = j
    return out.rstrip(' ') if color else out.rstrip()


def _text_check(name):
    if name not in _TEXT_LENGTH:
        raise ValueError('No text effect called "{}". Try one of these: {}'.format(name, ', '.join(EFFECTS)))


def effect(name, text, seconds, tick=None, color=True):
    """The line at `seconds` into the effect, as text ready to print. Once the effect has finished it is the plain text.

        print(effect('decode', 'hello, world', 0.6))"""
    _text_check(name)
    m = list(str(text))
    if seconds >= _TEXT_LENGTH[name](m):
        return ''.join(m)
    return _text_paint(_text_cells(name, m, seconds, math.floor(seconds * 30 + 1e-6) if tick is None else tick), color)


def reveal(text, name='typewriter', out=None):
    """Prints the text with an effect, and leaves the plain text on the line when it has finished.

        reveal('hello, world', 'decode')"""
    _text_check(name)
    out = out or sys.stdout
    text = re.sub(r'\s*\n\s*', ' ', str(text))
    if not _live(out):
        out.write(text + '\n')
        return
    total, start, color = _TEXT_LENGTH[name](list(text)), time.time(), not os.environ.get('NO_COLOR')
    out.write('\x1b[?25l')
    try:
        while True:
            s = time.time() - start
            if s >= total:
                break
            out.write('\r\x1b[2K' + effect(name, text, s, color=color))
            out.flush()
            time.sleep(1 / 30)
    finally:
        out.write('\r\x1b[2K' + text + '\n\x1b[?25h')
        out.flush()


def _text_rows(f, color, text='hello, world'):
    m, out = list(text), []
    for n in EFFECTS:
        c, o = _TEXT_RUN[n]
        s = ((f + _round(o * 30)) % _round(c * 30)) / 30
        label = n.ljust(13)
        out.append((('\x1b[38;5;244m' + label + '\x1b[39m' if color else label) + _text_paint(_text_cells(n, m, s, f), color)).rstrip())
    return out


def _text_watch(args):
    out = sys.stdout
    if args and args[0] not in _TEXT_LENGTH:
        print('Nothing called "{}".\nText effects: {}'.format(args[0], ', '.join(EFFECTS)))
        return 1
    if args:
        reveal(' '.join(args[1:]) or 'hello, world', args[0])
        return 0
    if not _live(out):
        print('\n'.join(_text_rows(0, False)))
        return 0
    color, start = not os.environ.get('NO_COLOR'), time.time()
    out.write('\x1b[?25l')
    try:
        while True:
            out.write('\n'.join('\r\x1b[2K' + l for l in _text_rows(math.floor((time.time() - start) * 30), color)) + '\x1b[{}A\r'.format(len(EFFECTS) - 1))
            out.flush()
            time.sleep(1 / 30)
    except KeyboardInterrupt:
        out.write('\n' * len(EFFECTS))
        return 130
    finally:
        out.write('\x1b[?25h')
        out.flush()


# cat, quite literally: a cat for the terminal, and the commands that mean what they say.
# touch pets it, more makes more, sleep 3 is three seconds asleep, and echo makes it meow.
POSES = ['sit', 'touch', 'more', 'sleep', 'meow']
_CAT_LOAF = ['   /\\_____/\\', '  /  -   -  \\', ' (    =^=    )', '(             )', '(___u_____u___)__']
_CAT_KIT = [' /\\___/\\', '( o   o )', '(  =^=  )', ' ) | | (', '(__|_|__)']
_CAT_C, _CAT_CODE = 13, {'pink': '38;5;211', 'dim': '38;5;244'}
_CAT_LENGTH = {'sit': 0, 'touch': 1.5, 'more': .7, 'meow': .6}
_CAT_SHELL = r"""# cat, quite literally. Everything else still goes to the real commands.
cat()   { if [ $# -eq 0 ] && [ -t 0 ]; then cli-kit cat; else command cat "$@"; fi; }
touch() { if [ "$*" = cat ]; then cli-kit cat touch; else command touch "$@"; fi; }
more()  { if [ "$*" = cat ]; then cli-kit cat more; else command more "$@"; fi; }
echo()  { if [ "$*" = cat ]; then cli-kit cat meow; else builtin echo "$@"; fi; }
sleep() { case "$#$1" in 1*[!0-9]*|1) command sleep "$@";; 1*) if [ -t 1 ]; then cli-kit cat sleep "$1"; else command sleep "$@"; fi;; *) command sleep "$@";; esac; }
"""


def _cat_sit(e):
    return ['  /\\       /\\', ' /  \\_____/  \\', '/    ' + e + '   ' + e + '    \\', '\\     =^=     /', ' \\           /', '  )         (', ' (   |   |   )', ' (___|___|___)']


def _cat_rows(pose, u, sleep):
    """A pose as rows; a row is a list of (column, text, color)."""
    c = _CAT_C

    def start(lines):
        return [[(c, s, None)] for s in lines]

    def tail(rows):
        rows[7].append((c + 14, '_', None))
        rows[6].append((c + 15, '/', None))
        return rows

    if pose == 'sit':
        return tail(start(_cat_sit('o')))
    if pose == 'touch':
        rows = tail(start(_cat_sit('^')))
        if u >= .25:
            rows[0].append((c + 7, '♥', 'pink'))
        if u >= .6:
            rows[2].append((c + 19, 'purr', 'dim'))
        if u >= .95:
            rows[0].append((c + 17, '♥', 'pink'))
        return rows
    if pose == 'meow':
        rows = tail(start(_cat_sit('o')))
        if u >= .3:
            rows[4].append((c + 7, 'o', None))
            rows[3].append((c + 19, 'meow', None))
        return rows
    if pose == 'sleep':
        rows, k = start(_CAT_LOAF), 3 if u >= sleep else math.floor((u % 1.5) / .375 + 1e-6)
        if k >= 1:
            rows[2].append((c + 17, 'z', None))
        if k >= 2:
            rows[1].append((c + 19, 'z', None))
        if k >= 3:
            rows[0].append((c + 21, 'Z', None))
        return rows
    rows = tail(start(_cat_sit('o')))
    for i, s in enumerate(_CAT_KIT):
        rows[3 + i].append((1, s, None))
        if u >= .3:
            rows[3 + i].append((31, s, None))
    rows[7].append((10, '_', None))
    rows[6].append((11, '/', None))
    if u >= .3:
        rows[7].append((40, '_', None))
        rows[6].append((41, '/', None))
    return rows


def cat(pose='sit', seconds=None, color=True, sleep=3):
    """The cat as lines of text. `seconds` is how far into the pose it is; leave it out for the pose once it has settled.

        print('\\n'.join(cat('touch')))"""
    if pose not in POSES:
        raise ValueError('No cat pose called "{}". Try one of these: {}'.format(pose, ', '.join(POSES)))
    out = []
    for segs in _cat_rows(pose, math.inf if seconds is None else seconds, sleep):
        # later pieces sit on top of earlier ones, cell by cell
        cells = {}
        for c, s, col in segs:
            for i, ch in enumerate(s):
                if ch != ' ':
                    cells[c + i] = (ch, col if color else None)
        line, on = '', None
        for i in range(max(cells) + 1):
            ch, col = cells.get(i, (' ', on))
            if col != on:
                line += '\x1b[{}m'.format(_CAT_CODE[col]) if col else '\x1b[39m'
                on = col
            line += ch
        out.append(line + '\x1b[39m' if on else line)
    return out


def _cat(args):
    out = sys.stdout
    pose = args[0] if args else 'sit'
    if pose == '--shell':
        out.write(_CAT_SHELL)
        return 0
    if pose not in POSES:
        print('Nothing called "{}".\nThe cat knows: {}'.format(pose, ', '.join(POSES[1:])))
        return 1
    sleep = 3
    if pose == 'sleep' and len(args) > 1:
        try:
            sleep = float(args[1])
        except ValueError:
            sleep = -1
    if not (sleep >= 0) or math.isinf(sleep):
        print('Like this:  cli-kit cat sleep 3')
        return 1
    total, live = sleep if pose == 'sleep' else _CAT_LENGTH[pose], _live(out)
    color = live and not os.environ.get('NO_COLOR')
    if not live or not total:
        if pose == 'sleep' and not live:
            time.sleep(sleep)
        print('\n'.join(cat(pose, None, color, sleep)))
        return 0
    height, start, code = len(cat(pose, 0, color, sleep)), time.time(), 0

    def draw(s):
        out.write('\n'.join('\r\x1b[2K' + l for l in cat(pose, s, color, sleep)))

    out.write('\x1b[?25l')
    try:
        while True:
            s = time.time() - start
            if s >= total:
                break
            draw(s)
            out.write('\x1b[{}A\r'.format(height - 1))
            out.flush()
            time.sleep(1 / 30)
    except KeyboardInterrupt:
        code = 130
    finally:
        draw(None)
        out.write('\n\x1b[?25h')
        out.flush()
    return code


# A download that fills the window with water, drawn in braille dots: the level is the progress.
# A character has one color, as in a real terminal: the waterline is light blue and the water under it is a darker blue.
# Seven bubbles: how fast each one rises, where in its trip it starts, how far across it sits, and how big it is.
_WAVE_SPEED = (16, 21, 14, 23, 18, 20, 15)
_WAVE_START = (.1, .55, .8, .3, .65, .2, .9)
_WAVE_PLACE = (.12, .31, .47, .58, .72, .86, .95)
_WAVE_SIZE = (1.6, 2.1, 1.4, 2.2, 1.8, 1.5, 2)
_WAVE_CODE = {1: '38;5;68', 2: '38;5;153'}


def _wave_pieces(progress, tick=0, after=0, width=43, height=21):
    """The picture as rows of (text, tone): tone 2 is the waterline, 1 is the water, 0 is plain text."""
    p, t, dw, dy = _clamp(progress), tick / 30, width * 2, height * 4
    xs = _round(dw * .14)
    calm = 1 if p < 1 else 1 - _ease(after)
    lvl = dy - p * (dy - 7)
    top, body = [0] * (width * height), [0] * (width * height)

    def put(b, x, y):
        x, y = _round(x), _round(y)
        if 0 <= x < dw and 0 <= y < dy:
            b[(y >> 2) * width + (x >> 1)] |= _BIT[x & 1][y & 3]

    def surf(x):
        d = abs(x - xs)
        return lvl + calm * (1.5 * math.sin(x * .16 + t * 2.6) + math.sin(x * .07 - t * 1.7) + 2.4 * math.exp(-d / 9) * math.sin(t * 10 - d * .7))

    bubbles = []
    for k in range(7):
        y = dy + 4 - ((t * _WAVE_SPEED[k] + _WAVE_START[k] * dy) % (dy + 8))
        x = 5 + _WAVE_PLACE[k] * (dw - 10) + 1.5 * math.sin(t * 3 + k)
        if y > surf(x) + 5:
            bubbles.append((x, y, _WAVE_SIZE[k]))
    hollow = set()  # the dots inside a bubble stay empty
    for bx, by, br in bubbles:
        for x in range(int(bx - br) - 2, int(bx + br) + 3):
            for y in range(int(by - br) - 2, int(by + br) + 3):
                if (x - bx) * (x - bx) + (y - by) * (y - by) <= br * br + 1:
                    hollow.add((x, y))
    for x in range(dw):
        ys = _round(surf(x))
        put(top, x, ys)
        put(top, x, ys + 1)
        bit = _BIT[x & 1]
        for y in range(max(0, ys + 3) + (x + max(0, ys + 3)) % 2, dy, 2):
            if (x, y) not in hollow:
                body[(y >> 2) * width + (x >> 1)] |= bit[y & 3]
    for x, y, r in bubbles:
        n = math.ceil(r * 8)
        for i in range(n):
            a = i / n * 2 * math.pi
            put(top, x + r * math.cos(a), y + r * math.sin(a))
    if p < 1:  # the stream that pours in while it loads
        y = 0
        while y < surf(xs):
            put(top, xs + (1 if (y + tick) % 7 == 0 else 0), y)
            put(top, xs + 1, y)
            y += 1
    # the percent rides one line above the water
    label = str(int(p * 100 + 1e-9)) + '%'
    lr = max(0, math.floor((lvl - 3) / 4) - 1)
    lc = max(0, min(width - len(label), _round(width * .65) - 1))
    rows = []
    for r in range(height):
        out = []

        def add(ch, tone):
            if out and out[-1][1] == tone:
                out[-1][0] += ch
            else:
                out.append([ch, tone])
        for c in range(width):
            if r == lr and lc <= c < lc + len(label):
                add(label[c - lc], 0)
                continue
            at = r * width + c
            dots = top[at] | body[at]
            add(chr(0x2800 + dots) if dots else ' ', 2 if top[at] else 1 if dots else 0)
        rows.append(out)
    return rows


# ---------------------------------------------------------------------------
# ping, but it's a heart monitor: every reply is a beat, and a lost one is a flat line.

_MON_BIT, _MON_CELLS, _MON_DW, _MON_BEAT, _MON_ROWS, _MON_MID, _MON_WIDE, _MON_TALL = [[1, 2, 4, 64], [8, 16, 32, 128]], 40, 80, 16, 9, 23, 43, 20
_MON_CODE = {1: '32', 2: '31', 3: '2', 4: '2;32', 5: '2;31'}
_MON_DEMO = [23.9, 24.6, 22.8, 25.1, 23.4, 24.2, None, 31.7, 24.9, 23.6]
_MON_DIG = {'0': ['111', '101', '101', '101', '111'], '1': ['110', '010', '010', '010', '111'], '2': ['111', '001', '111', '100', '111'], '3': ['111', '001', '111', '001', '111'], '4': ['101', '101', '111', '001', '001'],
            '5': ['111', '100', '111', '001', '111'], '6': ['111', '100', '111', '101', '111'], '7': ['111', '001', '001', '001', '001'], '8': ['111', '101', '111', '101', '111'], '9': ['111', '101', '111', '001', '111']}


def _mon_digits(s):
    """Big numbers out of half blocks, three lines tall."""
    rows, out = ['0'.join(_MON_DIG[ch][y] for ch in s) for y in range(5)], []
    for y in range(0, 5, 2):
        line = ''
        for x in range(len(rows[0])):
            a, b = rows[y][x] == '1', y + 1 < 5 and rows[y + 1][x] == '1'
            line += '█' if a and b else '▀' if a else '▄' if b else ' '
        out.append(line)
    return out


def _mon_wave(u):
    """One beat, u = 0 to 1 across it: a small bump, the spike, a dip, a slow wave."""
    def g(m, w):
        return math.exp(-math.pow((u - m) / w, 2))
    return -3 * g(.2, .05) + 3.4 * g(.335, .018) - 20 * g(.38, .022) + 7 * g(.43, .02) - 4.6 * g(.64, .07)


def _mon_pieces(beats, t, host='1.1.1.1', first=0):
    """The picture as rows of (text, tone): 0 plain, 1 green, 2 red, 3 dim, 4 dim green, 5 dim red."""
    t = max(0, t)
    cells, dw, bt, nrows, mid, wide = _MON_CELLS, _MON_DW, _MON_BEAT, _MON_ROWS, _MON_MID, _MON_WIDE
    grid = [[[' ', 0] for _ in range(wide)] for _ in range(_MON_TALL)]

    def put(r, c, s, tone):
        for i, ch in enumerate(s):
            if ch != ' ' and c + i < wide:
                grid[r][c + i] = [ch, tone]

    def known(k):
        return 0 <= k < len(beats)

    def y_at(x):
        k = math.floor(x / bt)
        return mid + (0 if not known(k) or beats[k] is None else _mon_wave(x / bt - k))
    head = t * bt
    hx, cur = head % dw, math.floor(t + 1e-6)
    beat = t - cur
    last = cur - (1 if beat < .38 else 0)
    # the trace: everything behind the sweep is this pass, everything ahead of the gap is the pass before
    ok, bad = bytearray(cells * nrows), bytearray(cells * nrows)

    def dot(b, x, y):
        x, y = math.floor(x + .5), math.floor(y + .5)
        if x < 0 or y < 0 or x >= dw or y >= nrows * 4:
            return
        b[(y >> 2) * cells + (x >> 1)] |= _MON_BIT[x & 1][y & 3]

    def line(b, x0, y0, x1, y1):
        n = max(1, math.ceil(max(abs(x1 - x0), abs(y1 - y0))))
        for i in range(n + 1):
            dot(b, x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)
    for i in range(dw * 4):
        x = i / 4
        gap = (x - hx + dw) % dw
        if 0 < gap < 5:
            continue
        gx = head - hx + x if x <= hx else head - hx - dw + x
        k = math.floor(gx / bt)
        if not known(k):
            continue
        pen = bad if beats[k] is None else ok
        dot(pen, x, y_at(gx))
        if i > 0:
            line(pen, x - .25, y_at(gx - .25), x, y_at(gx))
    for r in range(nrows):
        for c in range(cells):
            a, b = ok[r * cells + c], bad[r * cells + c]
            if a | b:
                grid[6 + r][1 + c] = [chr(0x2800 + (a | b)), 2 if b else 1]
    # the reading
    have = known(last)
    v = beats[last] if have else None
    lost = have and v is None
    pulse = .38 <= beat < .55 and known(cur) and beats[cur] is not None
    put(0, 1, '♥', 5 if lost else 1 if pulse else 4)
    put(0, 3, host[:wide - 4], 3)
    if not have:
        put(4, 1, 'waiting for the first reply', 3)
    elif lost:
        put(3, 1, '▀▀▀ ▀▀▀', 2)
        put(4, 9, 'no reply', 2)
    else:
        whole, part = '{:.1f}'.format(v).split('.')
        big = _mon_digits(whole)
        for i, b in enumerate(big):
            put(2 + i, 1, b, 1)
        put(4, 2 + len(big[0]), '.' + part + ' ms', 1)
    # the last four pings, newest last
    for i in range(4):
        k = last - 3 + i
        if not known(k):
            continue
        m, q = beats[k], first + k
        put(16 + i, 1, 'Request timeout for icmp_seq {}'.format(q) if m is None else '64 bytes: icmp_seq={} time={:.1f} ms'.format(q, m), 2 if m is None else 0 if i == 3 else 3)
    rows = []
    for row in grid:
        out = []
        for ch, tone in row:
            if out and out[-1][1] == tone:
                out[-1][0] += ch
            else:
                out.append([ch, tone])
        rows.append(out)
    return rows


def monitor(beats, t, host='1.1.1.1', first=0, color=True):
    """ping, but it's a heart monitor: 20 lines of text, 41 characters wide.

        print('\n'.join(monitor([23.9, 24.6, None, 25.1], 3.5)))

    beats has one entry per ping, oldest first: the reply time in ms, or None when no reply came.
    t is seconds on the monitor's clock: beat k is drawn during second k. first is the number of the first ping."""
    return [''.join('\x1b[{}m{}\x1b[0m'.format(_MON_CODE[tone], s) if color and tone else s for s, tone in row).rstrip() for row in _mon_pieces(beats, t, host, first)]


def _mon_read(text):
    """What one line from ping means: a reply time in ms, None for a lost one, False for anything else."""
    import re
    m = re.search(r'time[=<]\s*([\d.]+)\s*ms', text, re.I)
    if m:
        return float(m.group(1))
    return None if re.search(r'timeout|timed out|no answer|unreachable', text, re.I) else False


def _monitor(args):
    import subprocess
    import threading
    out, demo = sys.stdout, args[:1] == ['--demo']
    host = '1.1.1.1' if demo or not args else args[0]
    count = 10 if demo else int(args[1]) if len(args) > 1 and args[1].isdigit() else 0
    if host.startswith('-'):
        print('Usage: cli-kit monitor [host] [how many pings]\n       cli-kit monitor --demo', file=sys.stderr)
        return 1
    if not _live(out):
        print('\n'.join(monitor(_MON_DEMO, 5.9, host, 20, False)))
        return 0
    color, beats, lag, tall = not os.environ.get('NO_COLOR'), [], 1.15, _MON_TALL
    state = {'over': demo, 'error': '', 't0': time.time() + lag if demo else 0}
    child = None
    if demo:
        beats.extend(_MON_DEMO)
    else:
        if os.name == 'nt':
            flags = ['-n', str(count)] if count else ['-t']
        else:
            flags = (['-O'] if sys.platform.startswith('linux') else []) + (['-c', str(count)] if count else [])
        try:
            child = subprocess.Popen(['ping'] + flags + [host], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors='replace')
        except OSError as e:
            print('Could not run ping: {}'.format(e), file=sys.stderr)
            return 1

        def listen():
            for text in child.stdout:
                v = _mon_read(text)
                if v is not False:
                    if not beats:
                        state['t0'] = time.time()
                    beats.append(v)
            state['error'] = child.stderr.read()
            child.wait()
            state['over'] = True
        threading.Thread(target=listen, daemon=True).start()
    out.write('\x1b[?25l')
    try:
        while True:
            over = state['over']
            end = len(beats) - .001
            t = min(end, time.time() - state['t0'] - lag if state['t0'] else -1)
            last = over and t >= end
            if over and not beats:
                out.write('\r\x1b[J')
                break
            out.write('\n'.join('\r\x1b[2K' + l for l in monitor(beats, t, host, 20 if demo else 0, color)) + ('\n' if last else '\x1b[{}A\r'.format(tall - 1)))
            out.flush()
            if last:
                return 0
            time.sleep(1 / 30)
    except KeyboardInterrupt:
        out.write('\n' * tall)
        return 130
    finally:
        if child and child.poll() is None:
            child.kill()
        out.write('\x1b[?25h')
        out.flush()
    print(state['error'].strip() or 'ping gave no replies for ' + host, file=sys.stderr)
    return 1



# ---------------------------------------------------------------------------
# The weather outside, inside your terminal: it rains, snows, or shines in the window.

WEATHER = ['clear', 'cloudy', 'fog', 'drizzle', 'rain', 'snow', 'storm']
_WX_W, _WX_H, _WX_TOP = 43, 18, 5
_WX_CODE = {1: '2', 'blue': '34', 'yellow': '33'}
_WX_CLOUD = ['   .--.    ', '.-(    ).  ', '(___.__)__)']
_WX_SUN = [['  \\ | /  ', ' -- O -- ', '  / | \\  '], ['    |    ', ' -  O  - ', '    |    ']]
_WX_MOON = [' ,-.', '(  (', " `-'"]
# the buildings: where each one starts, how wide, how tall
_WX_TOWN = [(1, 5, 4), (7, 5, 6), (13, 7, 3), (21, 5, 7), (27, 5, 4), (33, 5, 5), (38, 5, 3)]


def _wx_pieces(kind, t, city='', temp='', night=False):
    """The picture as rows of (text, tone): 0 plain, 1 dim, 'blue', 'yellow'."""
    w, h, top = _WX_W, _WX_H, _WX_TOP
    ground = h - 1
    grid = [[[' ', 0] for _ in range(w)] for _ in range(h)]

    def put(r, c, s, tone):
        for i, ch in enumerate(s):
            if ch != ' ' and 0 <= r < h and 0 <= c + i < w:
                grid[r][c + i] = [ch, tone]
    wet = kind in ('drizzle', 'rain', 'storm')
    grey = wet or kind in ('snow', 'cloudy')
    # the line at the top: the place on the left, the reading on the right
    label = (temp + ' ' if temp else '') + kind
    put(0, 0, city[:w - len(label) - 2], 0)
    put(0, w - len(label), label, 1)
    if temp:
        put(0, w - len(label), temp, 0)
    # the sky
    if not grey and kind != 'fog':
        if night:
            for j in range(3):
                put(2 + j, w - 8, _WX_MOON[j], 0)
            for i in range(26):
                r, c = 2 + math.floor(_hash(i, 11) * 9), math.floor(_hash(i, 12) * (w - 10))
                k = math.floor(_hash(i, 13 + math.floor(t * 1.5 + _hash(i, 14) * 4)) * 4)
                put(r, c, '.·+*'[k], 0 if k > 1 else 1)
        else:
            for j, s in enumerate(_WX_SUN[math.floor(t) % 2]):
                put(2 + j, w - 11, s, 'yellow')
    if grey:
        for at, row in ((2, 2), (20, 2), (38, 2)):
            x = math.floor((at + t) % (w + 11)) - 11
            for j, s in enumerate(_WX_CLOUD):
                put(row + j, x, s, 0 if kind == 'cloudy' and not night else 1)
    if kind == 'fog':
        for r in range(3, ground, 2):
            for c in range(w):
                if (c + math.floor(t * (1 + r % 3)) + r * 5) % 11 < 7:
                    put(r, c, '~' if r % 4 == 1 else '-', 1)
    # a few buildings, with lights on at night
    for b, (x, wide, tall) in enumerate(_WX_TOWN):
        roof = ground - tall
        put(roof, x + 1, '_' * (wide - 2), 1)
        for r in range(roof + 1, ground):
            put(r, x, '|', 1)
            put(r, x + wide - 1, '|', 1)
            for c in range(x + 1, x + wide - 1):
                if (c - x) % 2 == 1 and (r - roof) % 2 == 1:
                    lit = night and _hash(b * 31 + c, r + math.floor(t / 5 + _hash(c, r))) > .45
                    put(r, c, '▪' if lit else '.', 'yellow' if lit else 1)
    # what falls
    if wet:
        thick, span = (.3 if kind == 'drizzle' else .55 if kind == 'rain' else .7), ground - top
        for c in range(w):
            for k in range(2):
                if _hash(c, 1 + k) >= thick:
                    continue
                y = (t * (7 if kind == 'drizzle' else 12 + 5 * _hash(c, 3)) + _hash(c, 4 + k) * span) % span
                put(top + math.floor(y), c, "'" if kind == 'drizzle' else '|', 'blue')
        if kind == 'storm' and t % 4 < .2:
            for j, s in enumerate(('  /', ' / ', '/_ ', ' / ', '/  ')):
                put(top + j, 8 + math.floor(_hash(math.floor(t / 4), 9) * 24), s, 'yellow')
    if kind == 'snow':
        span = ground - top
        for i in range(34):
            y = (t * (2.2 + 1.6 * _hash(i, 21)) + _hash(i, 22) * span) % span
            c = math.floor(_hash(i, 23) * w + 1.6 * math.sin(t * .9 + i))
            put(top + math.floor(y), (c + w) % w, '*' if i % 3 else '.', 0 if i % 3 else 1)
    # the ground: puddles spread while it rains, and snow piles up
    for c in range(w):
        if wet:
            on = _hash(c, 31) < min(1, t / 12) * .75
            put(ground, c, ('~' if (c + math.floor(t * 3)) % 3 else '-') if on else '_', 'blue' if on else 1)
        elif kind == 'snow':
            level = min(4, math.floor(t / 4 * (.5 + _hash(c, 32))))
            put(ground, c, '_▁▂▃▄'[level], 0 if level else 1)
        else:
            put(ground, c, '_', 1)
    rows = []
    for row in grid:
        out = []
        for ch, tone in row:
            if out and out[-1][1] == tone:
                out[-1][0] += ch
            else:
                out.append([ch, tone])
        rows.append(out)
    return rows


def weather(kind, t, city='', temp='', night=False, color=True):
    """The weather as a picture: 18 lines of text, 43 characters wide.

        print('\n'.join(weather('rain', seconds, city='New York', temp='58°F')))

    kind is one of WEATHER, and t is seconds since it started."""
    if kind not in WEATHER:
        raise ValueError('No weather called "{}". Try one of these: {}'.format(kind, ', '.join(WEATHER)))
    return [''.join('\x1b[{}m{}\x1b[0m'.format(_WX_CODE[tone], s) if color and tone else s for s, tone in row).rstrip() for row in _wx_pieces(kind, t, city, temp, night)]


def _wx_kind(code):
    """The forecast's number for the weather (a WMO code) as one of the kinds above."""
    for top_code, kind in ((1, 'clear'), (3, 'cloudy'), (48, 'fog'), (57, 'drizzle'), (67, 'rain'), (77, 'snow'), (82, 'rain'), (86, 'snow')):
        if code <= top_code:
            return kind
    return 'storm'


_WX_STATES = dict(p.replace('_', ' ').split(':') for p in 'AL:Alabama AK:Alaska AZ:Arizona AR:Arkansas CA:California CO:Colorado CT:Connecticut DE:Delaware FL:Florida GA:Georgia HI:Hawaii ID:Idaho IL:Illinois IN:Indiana IA:Iowa KS:Kansas KY:Kentucky LA:Louisiana ME:Maine MD:Maryland MA:Massachusetts MI:Michigan MN:Minnesota MS:Mississippi MO:Missouri MT:Montana NE:Nebraska NV:Nevada NH:New_Hampshire NJ:New_Jersey NM:New_Mexico NY:New_York NC:North_Carolina ND:North_Dakota OH:Ohio OK:Oklahoma OR:Oregon PA:Pennsylvania RI:Rhode_Island SC:South_Carolina SD:South_Dakota TN:Tennessee TX:Texas UT:Utah VT:Vermont VA:Virginia WA:Washington WV:West_Virginia WI:Wisconsin WY:Wyoming DC:District_of_Columbia'.split(' '))


def _wx_look(place):
    """The reading for a place by name, from open-meteo.com. Only the place name is sent.
    "paris, texas" or "portland maine": the words after the name pick the state or the country."""
    import json
    import urllib.parse
    import urllib.request

    def get(url):
        with urllib.request.urlopen(url, timeout=10) as res:
            return json.loads(res.read().decode('utf-8'))

    def same(a, b):
        return str(a or '').lower() == b
    words, tries, names = place.split(), [], [v.lower() for v in _WX_STATES.values()]
    if ',' in place:
        tries.append((place[:place.index(',')].strip(), place[place.index(',') + 1:].strip()))
    else:
        first, rest = [], []   # a state at the end goes first: "portland me" is Portland, Maine
        for k in (1, 2):
            if k < len(words):
                w = ' '.join(words[-k:]).replace('.', '')
                (first if w.upper() in _WX_STATES or w.lower() in names else rest).append((' '.join(words[:-k]), w))
        tries = first + [(place.strip(), '')] + rest
    found = None
    for name, where in [(n, w) for n0, w in tries for n in ([n0, 'St. ' + n0[6:]] if n0.lower().startswith('saint ') and w else [n0])]:
        rows = get('https://geocoding-api.open-meteo.com/v1/search?count={}&name={}'.format(20 if where else 1, urllib.parse.quote(name))).get('results') or []
        w = where.lower().replace('.', '')
        if where:
            rows = [r for r in rows if same(r.get('admin1'), w) or same(r.get('country'), w) or same(r.get('country_code'), w) or (r.get('country_code') == 'US' and same(_WX_STATES.get(w.upper()), str(r.get('admin1') or '').lower()))]
        if rows:
            found = rows[:1]
            break
    if not found:
        raise LookupError('Could not find a place called "{}".'.format(place))
    f = found[0].get('country_code') in ('US', 'BS', 'KY', 'LR', 'PW', 'FM', 'MH')
    now = get('https://api.open-meteo.com/v1/forecast?latitude={}&longitude={}&current=temperature_2m,weather_code,is_day{}'.format(found[0]['latitude'], found[0]['longitude'], '&temperature_unit=fahrenheit' if f else ''))['current']
    return {'city': found[0]['name'], 'kind': _wx_kind(now['weather_code']), 'temp': str(math.floor(now['temperature_2m'] + .5)) + ('°F' if f else '°C'), 'night': not now['is_day']}


def _weather(args):
    out = sys.stdout
    if args[:1] == ['--demo']:
        now = {'city': 'New York', 'kind': args[1] if len(args) > 1 else 'rain', 'temp': '58°F', 'night': False}
        if now['kind'] not in WEATHER:
            print('No weather called "{}". Try one of these: {}'.format(now['kind'], ', '.join(WEATHER)), file=sys.stderr)
            return 1
    else:
        place = ' '.join(args)
        if not place:  # with no name, the city your clock is set to: America/New_York means New York
            zone = os.environ.get('TZ') or (os.path.realpath('/etc/localtime') if os.path.exists('/etc/localtime') else '')
            place = zone.split('/')[-1].replace('_', ' ') if '/' in zone else ''
        if not place or place in ('UTC', 'localtime'):
            print('Which place?  cli-kit weather tokyo', file=sys.stderr)
            return 1
        try:
            now = _wx_look(place)
        except LookupError as e:
            print(e, file=sys.stderr)
            return 1
        except Exception:
            print('Could not reach the forecast. Try  cli-kit weather --demo rain', file=sys.stderr)
            return 1
    if not _live(out):
        print('\n'.join(weather(now['kind'], 6, now['city'], now['temp'], now['night'], False)))
        return 0
    color, start = not os.environ.get('NO_COLOR'), time.time()
    out.write('\x1b[?25l')
    try:
        while True:
            out.write('\n'.join('\r\x1b[2K' + l for l in weather(now['kind'], time.time() - start, now['city'], now['temp'], now['night'], color)) + '\x1b[{}A\r'.format(_WX_H - 1))
            out.flush()
            time.sleep(.05)
    except KeyboardInterrupt:
        out.write('\n' * _WX_H)
        return 130
    finally:
        out.write('\x1b[?25h')
        out.flush()



# ---------------------------------------------------------------------------
# A small pet that lives on your prompt:  eval "$(cli-kit pet --shell)"

_PET_SHELL = '# cli-kit pet: a small pet on your prompt. It lasts until you close this window.\n_pet_dir="${XDG_STATE_HOME:-$HOME/.local/state}"; _pet_file="$_pet_dir/cli-kit-pet"; _pet_days=1\n_pet_count() {  # how many days in a row you have opened a terminal with the pet\n  local today last n; today=$(date +%F); last=; n=0\n  mkdir -p "$_pet_dir" 2>/dev/null; [ -r "$_pet_file" ] && read -r last n < "$_pet_file"\n  case "$n" in \'\'|*[!0-9]*) n=0;; esac\n  if [ "$last" != "$today" ]; then\n    if [ "$last" = "$(date -v-1d +%F 2>/dev/null || date -d yesterday +%F 2>/dev/null)" ]; then n=$((n + 1)); else n=1; fi\n  fi\n  [ "$n" -lt 1 ] && n=1\n  printf \'%s %s\\n\' "$today" "$n" > "$_pet_file" 2>/dev/null; _pet_days=$n\n}\n_pet_count\nif [ -n "$ZSH_VERSION" ]; then zmodload zsh/datetime 2>/dev/null; _pet_now() { _pet_t=$EPOCHSECONDS; }; else _pet_now() { _pet_t=$(date +%s); }; fi\n_pet_now; _pet_last=$_pet_t; _pet_at=0; _pet_mood=ok; _pet_ran=0; _pet_face=; _pet_tone=\n_pet_draw() {  # the face, from how the last command went, the clock, and how long you have been idle\n  local idle since eyes left right tail pad\n  _pet_now; idle=$((_pet_t - _pet_last)); since=$((_pet_t - _pet_at)); left=\'(\'; right=\')\'; tail=; _pet_tone=\n  if [ "$since" -lt 2 ] && [ "$_pet_mood" = good ]; then eyes=\'^o^\'; left=\'\\(\'; right=\')/\'; _pet_tone=good\n  elif [ "$since" -lt 2 ] && [ "$_pet_mood" = bad ]; then eyes=\'>.<\'; _pet_tone=bad\n  elif [ "$idle" -ge 5 ]; then eyes=\'-.-\'; _pet_tone=asleep; if [ $((_pet_t % 2)) -eq 0 ]; then tail=\' zz\'; else tail=\' zZ\'; fi\n  elif [ "$idle" -eq 4 ]; then eyes=\'-o-\'\n  elif [ $((_pet_t % 4)) -eq 3 ]; then eyes=\'-.-\'\n  else eyes=\'o.o\'; fi\n  if [ "$_pet_days" -ge 7 ]; then pad=\'  \'; elif [ "$_pet_days" -ge 3 ]; then pad=\' \'; else pad=; fi\n  _pet_face="$left$pad$eyes$pad$right$tail"\n}\nif [ -n "$ZSH_VERSION" ]; then\n  _pet_show() { _pet_draw; case $_pet_tone in good) RPROMPT="%F{green}${_pet_face}%f";; bad) RPROMPT="%F{red}${_pet_face}%f";; asleep) RPROMPT="%F{8}${_pet_face}%f";; *) RPROMPT=$_pet_face;; esac; }\n  _pet_precmd() { local s=$?; if [ "$_pet_ran" = 1 ]; then if [ $s -eq 0 ]; then _pet_mood=good; else _pet_mood=bad; fi; _pet_now; _pet_at=$_pet_t; fi; _pet_ran=0; _pet_now; _pet_last=$_pet_t; _pet_show; }\n  _pet_preexec() { _pet_ran=1; }\n  autoload -Uz add-zsh-hook; add-zsh-hook precmd _pet_precmd; add-zsh-hook preexec _pet_preexec\n  _pet_key() { _pet_now; _pet_last=$_pet_t; zle .self-insert; }; zle -N self-insert _pet_key\n  setopt transient_rprompt\n  TMOUT=1; TRAPALRM() { _pet_show; zle && zle reset-prompt; }\nelse\n  _pet_ps1=$PS1; _pet_seen=$(history 1 2>/dev/null | awk \'{print $1}\')\n  _pet_prompt() { local s=$? n; n=$(history 1 2>/dev/null | awk \'{print $1}\'); if [ "$n" != "$_pet_seen" ]; then if [ $s -eq 0 ]; then _pet_mood=good; else _pet_mood=bad; fi; _pet_now; _pet_at=$_pet_t; _pet_seen=$n; fi; _pet_now; _pet_last=$_pet_t; _pet_draw; PS1="${_pet_face//\\\\/\\\\\\\\} $_pet_ps1"; }\n  PROMPT_COMMAND="_pet_prompt${PROMPT_COMMAND:+; $PROMPT_COMMAND}"\nfi'


def pet(mood='ok', since=99, idle=0, clock=0, days=1):
    """The pet's face and tone, as (face, tone).

    mood is how the last command went: 'ok', 'good', or 'bad'. since is seconds since it finished, idle is seconds since you last typed,
    clock is the time in whole seconds (for the blink), and days is days in a row. tone is '', 'good', 'bad', or 'asleep'."""
    eyes, left, right, tail, tone = 'o.o', '(', ')', '', ''
    if since < 2 and mood == 'good':
        eyes, left, right, tone = '^o^', '\\(', ')/', 'good'
    elif since < 2 and mood == 'bad':
        eyes, tone = '>.<', 'bad'
    elif idle >= 5:
        eyes, tone, tail = '-.-', 'asleep', ' zZ' if clock % 2 else ' zz'
    elif idle == 4:
        eyes = '-o-'
    elif clock % 4 == 3:
        eyes = '-.-'
    pad = '  ' if days >= 7 else ' ' if days >= 3 else ''
    return left + pad + eyes + pad + right + tail, tone


def _pet_streak():
    """Days in a row, from the same file the shell lines keep."""
    import datetime
    path = os.path.join(os.environ.get('XDG_STATE_HOME') or os.path.join(os.path.expanduser('~'), '.local', 'state'), 'cli-kit-pet')
    try:
        with open(path) as f:
            day, n = f.read().split()[:2]
        today = datetime.date.today()
        return max(1, int(n)) if day in (str(today), str(today - datetime.timedelta(days=1))) else 0
    except (OSError, ValueError):
        return 0


def _pet(args):
    if args[:1] == ['--shell']:
        print(_PET_SHELL)
        return 0
    if args:
        print('Usage: cli-kit pet\n       eval "$(cli-kit pet --shell)"', file=sys.stderr)
        return 1
    days = _pet_streak()
    print(pet(days=days or 1)[0] + '  ' + ('{} {} in a row'.format(days, 'day' if days == 1 else 'days') if days else 'not on your prompt yet'))
    print('\nPut it on your prompt:  eval "$(cli-kit pet --shell)"')
    return 0





def waves(progress, tick=None, after=0, width=43, height=21, color=True):
    """A download that fills the window with water: `height` lines of text, each `width` characters.

        print('\n'.join(waves(done / total)))

    tick goes up 30 times a second, and after runs from 0 to 1 once it has reached 100% (the water settles)."""
    if tick is None:
        tick = int(time.time() * 30)
    return [''.join('\x1b[{}m{}\x1b[39m'.format(_WAVE_CODE[tone], s) if color and tone else s for s, tone in row).rstrip(' ') for row in _wave_pieces(progress, tick, after, width, height)]


def _waves_watch():
    """The download in the video: 840 MB in nine seconds, then the water settles."""
    import shutil
    out, size = sys.stdout, shutil.get_terminal_size((80, 24))
    w, h, mb = max(24, min(43, size.columns - 1)), max(6, min(21, size.lines - 4)), 840

    def frame(T, color):
        u = _clamp(T / 9)
        p = 1 if T >= 9 else .08 + .92 * (u + .035 * math.sin(u * math.pi * 4))
        got, word = '{} of {} MB'.format(int(mb * p + 1e-6), mb), 'downloading' if p < 1 else 'downloaded'
        gap = ' ' * (w - len(word) - len(got))
        head = '\x1b[2m{}\x1b[22m{}{}'.format(word, gap, got if p < 1 else '\x1b[32m' + got + '\x1b[39m') if color else word + gap + got
        return [head, ''] + waves(p, _round(T * 30), _clamp((T - 9) / 1.3), w, h, color)
    if not _live(out):
        print('\n'.join(frame(4.5, False)))
        return 0
    color, start, rows = not os.environ.get('NO_COLOR'), time.time(), h + 2
    out.write('\x1b[?25l')
    try:
        while True:
            T = min(10.4, time.time() - start)
            out.write('\n'.join('\r\x1b[2K' + l for l in frame(T, color)) + ('\x1b[{}A\r'.format(rows - 1) if T < 10.4 else '\n'))
            out.flush()
            if T >= 10.4:
                break
            time.sleep(1 / 30)
    except KeyboardInterrupt:
        out.write('\n' * rows)
        return 130
    finally:
        out.write('\x1b[?25h')
        out.flush()
    return 0


# The history of a git project as a subway map: branches are lines, commits are stations, and merges are transfers.
# Every cell holds which ways its line goes (up 1, down 2, left 4, right 8) and which lane colors it.
_SUBWAY_COLORS = (220, 203, 75, 114, 141, 215)
_SUBWAY_BOX = {1: '│', 2: '│', 3: '│', 4: '─', 8: '─', 12: '─', 10: '╭', 6: '╮', 9: '╰', 5: '╯', 11: '├', 7: '┤', 14: '┬', 13: '┴', 15: '┼'}


def _subway_ref(refs):
    parts = [r.strip() for r in refs.split(',') if r.strip()]
    for r in parts:
        if r.startswith('HEAD -> '):
            return r[8:]
    for r in parts:
        if not r.startswith('tag: ') and r != 'HEAD' and not r.endswith('/HEAD'):
            return r[7:] if r.startswith('origin/') else r
    return ''


def _subway_merged(subject, k):
    found = re.findall(r"'([^']+)'", subject) if re.match(r'Merge (?:remote-tracking )?branch', subject) else []
    m = re.search(r'Merge pull request #\d+ from [^/\s]+/(\S+)', subject)
    name = found[k] if k < len(found) else m.group(1) if m and not k else ''
    return name[7:] if name.startswith('origin/') else name


def _subway_wide(text):
    """How many columns the text takes: emoji and Chinese, Japanese, and Korean characters take two."""
    n = 0
    for ch in text:
        c = ord(ch)
        n += 2 if c >= 0x1F000 or 0x1100 <= c <= 0x115F or 0x2E80 <= c <= 0xA4CF or 0xAC00 <= c <= 0xD7A3 or 0xF900 <= c <= 0xFAFF or 0xFE30 <= c <= 0xFE4F or 0xFF00 <= c <= 0xFF60 or 0xFFE0 <= c <= 0xFFE6 else 1
    return n


def _subway_draw(commits, color=False, width=72):
    """commits is a list of (hash, [parents], subject, refs), newest first. Gives the lines, or None when more than 8 lines run side by side."""
    lanes, rows, names, most = [], [], [], 0

    def free():
        for i, l in enumerate(lanes):
            if l is None:
                return i
        lanes.append(None)
        return len(lanes) - 1

    def put(cells, x, bits, lane):
        c = cells.setdefault(x, [0, lane])
        c[0] |= bits
        if bits & 12:
            c[1] = lane

    def across(cells, a, b, lane):
        lo, hi = 1 + 3 * min(a, b), 1 + 3 * max(a, b)
        put(cells, lo, 8, lane)
        put(cells, hi, 4, lane)
        for x in range(lo + 1, hi):
            put(cells, x, 12, lane)

    def call(lane, text):
        if text and text not in [n for _, n in names]:
            names.append((lane, text))

    for at, (h, parents, subject, refs) in enumerate(commits):
        waiting = [i for i, l in enumerate(lanes) if l == h]
        if at:
            cells = {}
            for i, l in enumerate(lanes):
                if l is not None:
                    put(cells, 1 + 3 * i, 1 if i in waiting[1:] else 3, i)
            for i in reversed(waiting[1:]):
                across(cells, waiting[0], i, i)
                lanes[i] = None
            if waiting[1:]:
                cells[1 + 3 * waiting[0]][1] = waiting[0]
            rows.append((cells, None))
        col = waiting[0] if waiting else free()
        if not waiting:
            call(col, _subway_ref(refs))
        cells = {}
        for i, l in enumerate(lanes):
            if l is not None and i != col:
                put(cells, 1 + 3 * i, 3, i)
        lanes[col] = parents[0] if parents else None
        for k, p in enumerate(parents[1:]):
            found = [i for i, l in enumerate(lanes) if l == p and i != col]
            if found:
                j = found[0]
            else:
                lanes[col], keep = 'taken', lanes[col]
                j = free()
                lanes[col] = keep
                lanes[j] = p
                put(cells, 1 + 3 * j, 2, j)
                call(j, _subway_merged(subject, k))
            across(cells, col, j, j)
        most = max(most, len(lanes))
        rows.append((cells, (col, len(parents) > 1, at)))
        while lanes and lanes[-1] is None:
            lanes.pop()
    if most > 8:
        return None

    def paint(text, code):
        return '\x1b[{}m{}\x1b[0m'.format(code, text) if color and code and text else text

    def tone(lane):
        return '38;5;{}'.format(_SUBWAY_COLORS[lane % len(_SUBWAY_COLORS)])

    # nothing runs past the window: a narrow one loses the short code first, then the text, then the right side of the map
    tx = max(10, 3 * most + 1)
    code = width - 9 - tx >= 12
    room = max(0, width - 9 - tx if code else width - tx)
    out = ['']
    for cells, station in rows:
        line = ''
        for x in range(min(tx, width)):
            if station and x == 1 + 3 * station[0]:
                line += paint('◉', '') if station[1] else paint('●', tone(station[0]))
            elif x in cells:
                line += paint(_SUBWAY_BOX[cells[x][0]], tone(cells[x][1]))
            else:
                line += ' '
        if station and room >= 2:
            h, parents, subject, refs = commits[station[2]]
            here = '  ← you are here' if ('HEAD' in [r.strip().split(' ')[0] for r in refs.split(',')]) else ''
            if _subway_wide(subject) + len(here) > room and room - len(here) < 12:
                here = ''
            if _subway_wide(subject) + len(here) > room:
                while subject and _subway_wide(subject) + len(here) > room - 1:
                    subject = subject[:-1]
                subject += '…'
            line += paint(subject, '2' if station[1] else '') + paint(here, tone(station[0]))
            if code:
                line += ' ' * max(2, width - 7 - tx - _subway_wide(subject) - len(here)) + paint(h[:7], '2')
        out.append(line.rstrip())
    legend, used = '', 0
    for l, n in names[:6]:
        if used + 3 + _subway_wide(n) + (2 if legend else 0) > width:
            break
        legend += ('   ' if legend else ' ') + paint('●', tone(l)) + ' ' + n
        used += 3 + _subway_wide(n) + (2 if used else 0)
    if legend:
        out += ['', legend]
    return out


def subway(count=20, cwd=None, color=False, width=72):
    """The last commits of a git project as a subway map: a list of lines to print.

        print('\\n'.join(subway(12)))

    Gives None when more than 8 branches run side by side, which is too wide to draw."""
    got = subprocess.run(['git', 'log', '--topo-order', '-n', str(int(count)), '--format=%h%x1f%p%x1f%s%x1f%D'], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if got.returncode:
        raise RuntimeError('Not inside a git project with commits.')
    commits = []
    for row in got.stdout.decode('utf-8', 'replace').split('\n'):
        f = row.split('\x1f')
        if len(f) == 4:
            commits.append((f[0], f[1].split(), f[2], f[3]))
    return _subway_draw(commits, color, width)


def _subway(args):
    import shutil
    size = shutil.get_terminal_size((80, 24))
    count = int(args[0]) if args and args[0].isdigit() else max(5, min(20, (size.lines - 4) // 2))
    tty = bool(getattr(sys.stdout, 'isatty', lambda: False)())
    try:
        lines = subway(count, None, tty and not os.environ.get('NO_COLOR'), max(20, min(72, size.columns)))
    except (RuntimeError, OSError):
        print('Run this inside a git project that has commits.')
        return 1
    if lines is None:
        print('More than 8 branches run side by side here, so this is git\'s own drawing:\n')
        return subprocess.call(['git', '--no-pager', 'log', '--graph', '--oneline', '-n', str(count)])
    for line in lines:
        print(line, flush=True)
        if tty:
            time.sleep(.02)
    return 0


# ---------------------------------------------------------------------------
# The edge of the window is the progress bar, and the percent sits in the window's title.

_BORDER_LIGHT = {'h': '─', 'v': '│', 'tl': '╭', 'tr': '╮', 'br': '╯', 'bl': '╰'}
_BORDER_HEAVY = {'h': '━', 'v': '┃', 'tl': '┏', 'tr': '┓', 'br': '┛', 'bl': '┗'}
_BORDER_SECS, _BORDER_PACKAGES = 8, 212
_BORDER_NAMES = ['react', 'react-dom', 'vite', 'typescript', 'eslint', 'prettier', 'tailwindcss', 'postcss', 'zod', 'vitest', 'esbuild', 'rollup', 'chalk', 'semver', 'glob', 'yaml']
_BORDER_SPIN = '⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏'
_BORDER_PAINT = re.compile(r'\x1b\[[0-9;]*m')


def _border_plain(s):
    return _BORDER_PAINT.sub('', str(s))


def _border_edge(i, W, H):
    """Where the i-th step of the bar sits: (row, column, which piece of the box)."""
    if i < W:
        return 0, i, 'tl' if i == 0 else 'tr' if i == W - 1 else 'h'
    i -= W
    if i < H - 2:
        return i + 1, W - 1, 'v'
    i -= H - 2
    if i < W:
        return H - 1, W - 1 - i, 'br' if i == 0 else 'bl' if i == W - 1 else 'h'
    i -= W
    return H - 2 - i, 0, 'v'


def _border_pieces(progress, width=40, height=15, lines=(), failed=False):
    """The picture as rows of (text, tone): tone 2 is the part that is done (3 when it failed), 1 is the part still to go, 0 is your text."""
    W, H = max(8, int(width)), max(3, int(height))
    N = 2 * (W + H) - 4
    n = _round(_clamp(progress) * N)
    grid = [[None] * W for _ in range(H)]
    for i in range(N):
        r, c, k = _border_edge(i, W, H)
        grid[r][c] = (_BORDER_HEAVY[k], 3 if failed else 2) if i < n else (_BORDER_LIGHT[k], 1)
    room, rows = W - 6, []
    for r in range(H):
        out = []

        def add(s, tone):
            if not s:
                return
            if out and out[-1][1] == tone:
                out[-1][0] += s
            else:
                out.append([s, tone])
        if r == 0 or r == H - 1:
            for c in range(W):
                add(*grid[r][c])
            rows.append(out)
            continue
        text = str(lines[r - 2]) if 2 <= r < H - 1 and r - 2 < len(lines) and lines[r - 2] is not None else ''
        if len(_border_plain(text)) > room:
            text = _border_plain(text)[:max(0, room - 1)] + ('…' if room > 0 else '')
        add(*grid[r][0])
        add('  ' + text + ' ' * (W - 4 - len(_border_plain(text))), 0)
        add(*grid[r][W - 1])
        rows.append(out)
    return rows


def border(progress, width=40, height=15, lines=(), color=True, failed=False):
    """The edge of the window is the progress bar: `height` lines of text, each `width` characters.
    progress goes from 0 to 1, and it runs clockwise from the top left. Your lines sit inside, one row and two columns in.
    failed=True turns the part that is done red."""
    return [''.join(s if not color or not tone else '\x1b[32m' + s + '\x1b[39m' if tone == 2 else '\x1b[31m' + s + '\x1b[39m' if tone == 3 else '\x1b[2m' + s + '\x1b[22m' for s, tone in row) for row in _border_pieces(progress, width, height, lines, failed)]


def title(text='', out=None):
    """Puts text in the title of the terminal window or tab, so the percent shows while you are somewhere else. title() gives the old title back."""
    out = out or sys.stderr
    if not _live(out):
        return
    clean = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', str(text))
    out.write('\x1b]0;' + clean + '\x07' if clean else '\x1b]0;\x07\x1b[23;0t')
    out.flush()


def _title_keep(out):
    """Remembers the title the window has now, so title() can give it back."""
    if _live(out):
        out.write('\x1b[22;0t')


def _border_spread(four, height):
    """Four lines of text laid out the way the video has them: a line apart, with the percent lower down."""
    four = [x or '' for x in four]
    if height >= 13:
        return ['', four[0], '', four[1], '', four[2], '', '', '', four[3]]
    return four if height >= 7 else four[max(0, 4 - max(0, height - 3)):]


def _border_percent(p):
    return str(int(p * 100 + 1e-9)) + '%'


class _BorderScreen:
    """One whole window: goes to the other screen, so what was there comes back when it ends."""

    def __init__(self, out):
        self.out, self.size = out, None

    def open(self):
        self.out.write('\x1b[?1049h\x1b[?25l\x1b[?7l\x1b[2J')

    def draw(self, progress, lines, color, failed=False):
        try:
            W, H = os.get_terminal_size(self.out.fileno())
        except (OSError, ValueError, AttributeError):
            W, H = 80, 24
        if self.size != (W, H):
            self.size = (W, H)
            self.out.write('\x1b[2J')
        self.out.write(''.join('\x1b[{};1H{}'.format(r + 1, l) for r, l in enumerate(border(progress, W, H, lines(H), color, failed))))
        self.out.flush()

    def close(self):
        self.out.write('\x1b[?7h\x1b[?25h\x1b[?1049l')
        self.out.flush()


def _border_track(items, total, out, name):
    color, scr = not os.environ.get('NO_COLOR'), _BorderScreen(out)
    dim = (lambda s: '\x1b[2m' + s + '\x1b[22m') if color else (lambda s: s)
    state = {'n': 0, 'now': ''}

    def show():
        p = min(1, state['n'] / total) if total else 1
        scr.draw(p, lambda H: _border_spread([name, state['now'], dim('{} of {}'.format(state['n'], total)), _border_percent(p)], H), color)
        if name:
            title(name + ' — ' + _border_percent(p), out)
    if name:
        _title_keep(out)
    scr.open()
    last = 0
    try:
        show()
        for x in items:
            state['now'] = str(x) if isinstance(x, (str, int, float)) and not isinstance(x, bool) else ''
            if time.time() - last > 1 / 30:
                show()
            yield x
            state['n'] += 1
            if time.time() - last > 1 / 30:
                show()
                last = time.time()
        show()
    finally:
        scr.close()
        if name:
            title('', out)


def border_each(items, fn, title='', out=None, hold=1.5):
    """The same bar around your own steps:  border_each(packages, install, title='npm install')
    When a step raises, the edge turns red where it stopped, the error's first line shows in the window, it holds for a moment, and the error is raised on to you."""
    out, say = out or sys.stderr, globals()['title']
    items = items if hasattr(items, '__len__') else list(items)
    total, name = len(items), str(title) if title else ''
    if not _live(out):
        for x in items:
            fn(x)
        return
    color, scr = not os.environ.get('NO_COLOR'), _BorderScreen(out)
    dim = (lambda s: '\x1b[2m' + s + '\x1b[22m') if color else (lambda s: s)
    red = (lambda s: '\x1b[31m' + s + '\x1b[39m') if color else (lambda s: s)
    state = {'n': 0, 'now': ''}

    def at():
        return min(1, state['n'] / total) if total else 1

    def show():
        scr.draw(at(), lambda H: _border_spread([name, state['now'], dim('{} of {}'.format(state['n'], total)), _border_percent(at())], H), color)
        if name:
            say(name + ' — ' + _border_percent(at()), out)
    if name:
        _title_keep(out)
    scr.open()
    try:
        show()
        for x in items:
            state['now'] = str(x) if isinstance(x, (str, int, float)) and not isinstance(x, bool) else ''
            show()
            fn(x)
            state['n'] += 1
            show()
    except Exception as e:
        why = (str(e) or type(e).__name__).split('\n')[0]
        scr.draw(at(), lambda H: _border_spread([name, red('✖') + ' ' + why, dim('{} of {}'.format(state['n'], total)), red('failed at ' + _border_percent(at()))], H), color, True)
        if name:
            say(name + ' — failed', out)
        time.sleep(hold)
        raise
    finally:
        scr.close()
        if name:
            say('', out)


_BORDER_FAIL, _BORDER_MISSING = 5, 'lodahs'  # with --fail the install stops after five seconds on a package that does not exist


def _border_at(T):
    u = _clamp(T / _BORDER_SECS)
    return 1 if T >= _BORDER_SECS else .12 + .88 * (u + .05 * math.sin(u * math.pi * 4))


def _border_lines(T, height, color=True, failed=False):
    p, done, f = _border_at(T), T >= _BORDER_SECS, int(T * 30 + 1e-6)
    green = (lambda s: '\x1b[32m' + s + '\x1b[39m') if color else (lambda s: s)
    dim = (lambda s: '\x1b[2m' + s + '\x1b[22m') if color else (lambda s: s)
    red = (lambda s: '\x1b[31m' + s + '\x1b[39m') if color else (lambda s: s)
    if failed:
        return _border_spread(['npm install', red('✖') + ' 404 not found ' + dim(_BORDER_MISSING), dim('{} of {} packages'.format(int(p * _BORDER_PACKAGES), _BORDER_PACKAGES)), red('failed at ' + _border_percent(p))], height)
    return _border_spread([
        'npm install',
        green('✔') + ' added {} packages'.format(_BORDER_PACKAGES) if done else green(_BORDER_SPIN[(f >> 1) % 10]) + ' installing ' + dim(_BORDER_NAMES[int(p * _BORDER_PACKAGES / 3) % len(_BORDER_NAMES)]),
        dim('in {}s'.format(_BORDER_SECS) if done else '{} of {} packages'.format(min(_BORDER_PACKAGES, int(p * _BORDER_PACKAGES)), _BORDER_PACKAGES)),
        green('100%') if done else _border_percent(p)], height)


def _border_watch(args=()):
    """The install in the video: 212 packages in eight seconds. With --fail it stops after five, and the edge turns red."""
    out, fail = sys.stdout, '--fail' in args
    if not _live(out):
        T = _BORDER_FAIL if fail else 4
        print('\n'.join(border(_border_at(T), lines=_border_lines(T, 15, False, fail), color=False, failed=fail)))
        return 0
    color, scr, start = not os.environ.get('NO_COLOR'), _BorderScreen(out), time.time()
    _title_keep(out)
    scr.open()
    try:
        while True:
            T = min(_BORDER_SECS + 1, time.time() - start)
            if fail and T >= _BORDER_FAIL:  # the edge turns red where it stopped, and it holds for a moment
                scr.draw(_border_at(_BORDER_FAIL), lambda H: _border_lines(_BORDER_FAIL, H, color, True), color, True)
                title('npm install — failed', out)
                time.sleep(1.5)
                scr.close()
                title('', out)
                print('npm error 404 Not Found: ' + _BORDER_MISSING, file=sys.stderr)
                return 1
            scr.draw(_border_at(T), lambda H: _border_lines(T, H, color), color)
            title('npm install — ' + _border_percent(_border_at(T)), out)
            if T >= _BORDER_SECS + 1:
                break
            time.sleep(.033)
    except KeyboardInterrupt:
        scr.close()
        title('', out)
        return 130
    scr.close()
    title('', out)
    print('added {} packages in {}s'.format(_BORDER_PACKAGES, _BORDER_SECS))
    return 0


# ---------------------------------------------------------------------------
# A usage meter for agents, in big digits, the way a taxi shows the fare: how much of your plan is used, or what the run has cost.

_METER_FONT = {'0': ['███', '█ █', '█ █', '█ █', '███'], '1': [' █ ', '██ ', ' █ ', ' █ ', '███'], '2': ['███', '  █', '███', '█  ', '███'], '3': ['███', '  █', '███', '  █', '███'], '4': ['█ █', '█ █', '███', '  █', '  █'], '5': ['███', '█  ', '███', '  █', '███'], '6': ['███', '█  ', '███', '█ █', '███'], '7': ['███', '  █', '  █', '  █', '  █'], '8': ['███', '█ █', '███', '█ █', '███'], '9': ['███', '█ █', '███', '  █', '███'], '%': ['██  █', '██ █ ', '  █  ', ' █ ██', '█  ██']}
_METER_SPIN = '⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏'
_METER_CODE = {1: ('\x1b[2m', '\x1b[22m'), 'yellow': ('\x1b[33m', '\x1b[39m'), 'green': ('\x1b[32m', '\x1b[39m'), 'red': ('\x1b[31m', '\x1b[39m')}
_METER_DEMO = [('Read auth.js', 1.2, 2), ('Read session.js', 1.2, 2), ('Edit auth.js', 2.0, 5), ('Run npm test', 2.4, 3)]
_METER_RUN = sum(s[1] for s in _METER_DEMO)
_METER_PLAN, _METER_FROM, _METER_RESETS = [1, 1, 3, 2], 47, 8043  # on a plan the same run takes it from 47% to 54%, with 2 h 14 m until it resets


def _meter_money(cost):
    cents = int(math.floor(max(0, cost) * 100 + .5))
    return '{}.{:02d}'.format(cents // 100, cents % 100)


def _meter_count(n):
    n = max(0, int(math.floor(n)))
    return '{} tokens'.format(n) if n < 1000 else '{:.1f}k tokens'.format(n // 100 / 10) if n < 1e6 else '{:.1f}M tokens'.format(n // 100000 / 10)


def _meter_cut(s, n):
    s = str(s)
    return s[:max(0, n - 1)] + '…' if len(s) > n else s


def _meter_share(p):
    v = math.floor(max(0, p) * 10 + .5) / 10
    return '+' + (str(int(v)) if v % 1 == 0 else '{:.1f}'.format(v)) + '%'


def _meter_until(s):
    s = max(0, int(math.floor(s)))
    return 'resets in ' + ('{} h {} m'.format(s // 3600, s % 3600 // 60) if s >= 3600 else '{} m'.format(s // 60) if s >= 60 else '{} s'.format(s))


def _meter_big(text, dollars=True):
    """The five rows of the big number, with the $ in front of dollars."""
    rows = ['', '', '', '', '']
    for i, ch in enumerate(text):
        dot = ch == '.'
        gap = '' if i == 0 else ' ' if dot or text[i - 1] == '.' else '  '
        for r in range(5):
            rows[r] += gap + (('▄' if r == 4 else ' ') if dot else _METER_FONT[ch][r])
    return [('$ ' if r == 2 else '  ') + s for r, s in enumerate(rows)] if dollars else rows


def _meter_pieces(cost=0, tokens=0, seconds=0, steps=(), title='USAGE METER', tick=0, percent=None, resets=None):
    """The picture as rows of (text, tone): 0 is plain, 1 is dim, 'yellow' and 'green' are colors."""
    plan = percent is not None
    used = int(math.floor(max(0, percent) + 1e-9)) if plan else 0
    tone = 'yellow' if not plan else 'red' if used > 80 else 'yellow' if used > 50 else 'green'
    digits, name = _meter_big(str(used) + '%', False) if plan else _meter_big(_meter_money(cost)), _meter_cut(title, 30)
    inner = max(25, len(digits[0]) + 4, len(name) + 6)
    info = (_meter_until(resets) if isinstance(resets, (int, float)) else _meter_cut(resets, inner - 8)) if plan and resets is not None else _meter_count(tokens)
    left, secs = (inner - len(digits[0])) // 2, '{} s'.format(int(math.floor(max(0, seconds) + 1e-6)))
    rows = [[('╭─ ', 1), (name, 0), (' ' + '─' * (inner - 3 - len(name)) + '╮', 1)], [('│' + ' ' * inner + '│', 1)]]
    for d in digits:
        rows.append([('│', 1), (' ' * left + d + ' ' * (inner - left - len(d)), tone), ('│', 1)])
    rows.append([('│' + ' ' * inner + '│', 1)])
    rows.append([('│ ' + info + ' ' * max(1, inner - 2 - len(info) - len(secs)) + secs + ' │', 1)])
    rows.append([('╰' + '─' * inner + '╯', 1)])
    for s in steps:
        price = _meter_share(s.get('percent') or 0) if plan else '$' + _meter_money(s.get('cost') or 0)
        label = _meter_cut(s.get('name') or '', inner - 3 - len(price))
        rows.append([('●', 'green') if s.get('done') else (_METER_SPIN[tick % 10], 0), (' ' + label + ' ' * (inner - 1 - len(label) - len(price)), 0), (' ' + price, 1)])
    return rows


def _meter_paint(rows, color):
    return [''.join(s if not color or not tone else _METER_CODE[tone][0] + s + _METER_CODE[tone][1] for s, tone in row) for row in rows]


def meter(cost=0, tokens=0, seconds=0, steps=(), title='USAGE METER', tick=0, color=True, percent=None, resets=None):
    """A usage meter for agents, in big digits. With cost it shows dollars. With percent it shows how much of a plan is used,
    green, yellow past 50, red past 80, and resets is the seconds until the plan resets. You pass the numbers in.
    steps is a list of {'name': ..., 'cost': ..., 'done': ...}: a step that is not done gets a spinner, and tick moves it on."""
    return _meter_paint(_meter_pieces(cost, tokens, seconds, steps, title, tick, percent, resets), color)


class Meter:
    """A live meter under your agent: it redraws itself ten times a second, and the seconds are the real clock.
    m = Meter(); m.step('Read auth.js'); m.add(tokens=680, cost=0.02); ...; m.stop()
    On a plan: m = Meter(percent=47, resets=8043); m.add(percent=1)   percent of the plan used, and seconds until it resets."""

    def __init__(self, title='USAGE METER', out=None, percent=None, resets=None):
        self.out, self.title, self.percent, self.resets = out or sys.stderr, title, percent, resets
        self.cost, self.tokens, self.steps = 0, 0, []
        self._start, self._height, self._tick, self._live, self._lock = time.time(), 0, 0, _live(self.out), threading.Lock()
        self._color, self._end = not os.environ.get('NO_COLOR'), threading.Event()
        if self._live:
            self.out.write('\x1b[?25l')
            self._draw()
            threading.Thread(target=self._loop, daemon=True).start()

    def _draw(self):
        with self._lock:
            secs = time.time() - self._start
            lines = meter(self.cost, self.tokens, secs, [dict(s) for s in self.steps], self.title, self._tick, self._color, self.percent, self.resets - secs if isinstance(self.resets, (int, float)) else self.resets)
            self._tick += 1
            self.out.write(('\x1b[{}A'.format(self._height) if self._height else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n')
            self.out.flush()
            self._height = len(lines)

    def _loop(self):
        while not self._end.wait(.1):
            self._draw()

    def step(self, name):
        """A new step begins, and the one before it is done."""
        if self.steps:
            self.steps[-1]['done'] = True
        self.steps.append({'name': str(name), 'cost': 0, 'percent': 0, 'done': False})

    def add(self, tokens=0, cost=0, percent=0):
        """Tokens, dollars, and percent of the plan spent just now; the dollars and the percent also go on the step that is running."""
        self.tokens += tokens
        self.cost += cost
        if percent:
            self.percent = (self.percent or 0) + percent
        if self.steps and not self.steps[-1]['done']:
            self.steps[-1]['cost'] += cost
            self.steps[-1]['percent'] += percent

    def stop(self):
        if self.steps:
            self.steps[-1]['done'] = True
        if self._live:
            self._end.set()
            self._draw()
            self.out.write('\x1b[?25h')
            self.out.flush()
        return {'cost': self.cost, 'tokens': self.tokens, 'percent': self.percent, 'seconds': time.time() - self._start}


def _meter_demo(T, plan=False):
    """The run in the videos: four steps in 6.8 seconds."""
    t0, cents, steps = 0, 0, []
    if plan:
        for i, (name, secs, _) in enumerate(_METER_DEMO):
            c = _METER_PLAN[i]
            u = max(0, min(1, (T - t0) / secs))
            got = c if u >= 1 else int(math.floor(u * c + 1e-6))
            cents += got
            if T >= t0:
                steps.append({'name': name, 'percent': got, 'done': u >= 1})
            t0 += secs
        return {'percent': _METER_FROM + cents, 'resets': _METER_RESETS - min(T, _METER_RUN), 'seconds': min(T, _METER_RUN), 'steps': steps, 'tick': int(T * 30 + 1e-6) >> 1}
    for name, secs, c in _METER_DEMO:
        u = max(0, min(1, (T - t0) / secs))
        got = c if u >= 1 else int(math.floor(u * c + 1e-6))
        cents += got
        if T >= t0:
            steps.append({'name': name, 'cost': got / 100, 'done': u >= 1})
        t0 += secs
    return {'cost': cents / 100, 'tokens': cents * 340, 'seconds': min(T, _METER_RUN), 'steps': steps, 'tick': int(T * 30 + 1e-6) >> 1}


def _meter(args):
    out, plan = sys.stdout, '--cost' not in args
    if not _live(out):
        print('\n'.join(meter(color=False, **_meter_demo(_METER_RUN, plan))))
        return 0
    color, start, height = not os.environ.get('NO_COLOR'), time.time(), 0
    out.write('\x1b[?25l')
    try:
        while True:
            T = time.time() - start
            lines = meter(color=color, **_meter_demo(T, plan))
            out.write(('\x1b[{}A'.format(height) if height else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n')
            out.flush()
            height = len(lines)
            if T >= _METER_RUN:
                break
            time.sleep(.033)
    except KeyboardInterrupt:
        out.write('\x1b[?25h')
        return 130
    out.write('\x1b[?25h')
    out.flush()
    return 0


# ---------------------------------------------------------------------------
# Compacting, quite literally: the lines of a session are pressed into one, and the context bar drops with the press.

_COMPACT_DEMO = ['> fix the login bug', '● Read auth.js', '● Read session.js', '  The token expires an hour early.', '● Edit auth.js', '● Run npm test', '  2 failed', '● Edit session.js', '● Run npm test', '  12 passed', '> add a logout button', '● Edit nav.js']
_COMPACT_SAID = 'Login fixed, 12 tests pass. Next: logout'
_COMPACT_HOLD, _COMPACT_PRESS, _COMPACT_MOST, _COMPACT_BAR = .5, 2.2, 16, 22


def _compact_cut(s, n):
    s = re.sub(r'\x1b\[[0-9;]*m', '', str(s)).replace('\t', '  ')
    return s[:max(0, n - 1)] + '…' if len(s) > n else s


def _compact_row(s, dim):
    """One line of the session: a green dot in front of "● ...", plain for "> ...", dim for the rest."""
    if s[:1] == '●':
        return [('●', 1 if dim else 'green'), (s[1:], 1 if dim else 0)]
    return [(s, 1 if dim or s[:1] != '>' else 0)]


def _compact_pieces(lines=(), summary='', progress=0, start=.92, end=.08, width=43):
    """The picture as rows of (text, tone): 0 is plain, 1 is dim, 'green', 'yellow' and 'red' are colors."""
    W = max(40, int(width))
    rows_in = [_compact_cut(l, W) for l in lines]
    N, q = len(rows_in), _clamp(progress)
    ease = q * q * (3 - 2 * q)
    full = _clamp(start + (end - start) * ease)
    e = _round(full * _COMPACT_BAR * 8)
    bar = '█' * (e >> 3) + ('▏▎▍▌▋▊▉'[(e & 7) - 1] if e & 7 else '')
    pct = str(int(full * 100 + 1e-9)) + '%'
    label = 'Context' if q <= 0 else 'Compacting' if q < 1 else 'Compacted'
    rows = [[(label + ' ' * (12 - len(label)), 1), (bar, 'red' if full > .8 else 'yellow' if full > .5 else 'green'), ('░' * (_COMPACT_BAR - len(bar)), 1), (' ' * (6 - len(pct)) + pct, 0)]]
    if q >= 1 or N == 0:
        rows.append([])
        rows.append(_compact_row(_compact_cut(summary if summary[:1] == '●' else '● ' + summary, W), False))
    else:
        k, press = max(1, _round(N + (1 - N) * ease)), q > 0
        rows.append([('▁' * W, 1)] if press else [])
        for j in range(k):
            rows.append(_compact_row(rows_in[min(N - 1, int((j + .5) * N / k))], ease > .55))
        rows.append([('▔' * W, 1)] if press else [])
    while len(rows) < N + 3:
        rows.append([])
    return rows


def compact(lines=(), summary='', progress=0, start=.92, end=.08, width=43, color=True):
    """Compacting, quite literally: len(lines) + 3 lines of text. progress goes from 0 (nothing pressed yet) to 1 (only the summary is left).
    start and end are how full the context is, 0 to 1. The summary is yours to write: this only draws the press."""
    return _meter_paint(_compact_pieces(lines, summary, progress, start, end, width), color)


def compact_run(lines=(), summary='', start=.92, end=.08, out=None):
    """Plays the press in place, then leaves the bar and the summary on the screen."""
    out = out or sys.stdout
    said = summary if summary[:1] == '●' else '● ' + summary
    if not _live(out):
        out.write(said + '\n')
        return
    import shutil
    rows_in = list(lines)[-_COMPACT_MOST:]
    width, color, began, H, drawn = max(40, min(72, shutil.get_terminal_size((80, 24)).columns - 1)), not os.environ.get('NO_COLOR'), time.time(), len(rows_in) + 3, False
    out.write('\x1b[?25l')
    try:
        while True:
            progress = _clamp((time.time() - began - _COMPACT_HOLD) / _COMPACT_PRESS)
            out.write(('\x1b[{}A'.format(H) if drawn else '') + '\n'.join('\r\x1b[2K' + l for l in compact(rows_in, summary, progress, start, end, width, color)) + '\n')
            out.flush()
            drawn = True
            if progress >= 1:
                break
            time.sleep(.033)
        if H > 3:
            out.write('\x1b[{}A'.format(H - 3))  # the cursor goes back up to just under the summary
    finally:
        out.write('\x1b[?25h')
        out.flush()


def _compact(args):
    args = list(args)

    def opt(name, default):
        if name not in args:
            return default
        i = args.index(name)
        try:
            v = float(args[i + 1])
        except (IndexError, ValueError):
            v = default
        del args[i:i + 2]
        return v / 100 if v > 1 else v
    start, end, summary, lines = opt('--from', .92), opt('--to', .08), ' '.join(args), _COMPACT_DEMO
    if not sys.stdin.isatty():
        lines = [l for l in sys.stdin.read().split('\n') if l.strip()]
    elif summary:
        print('Pipe some lines in:  your-log | cli-kit compact "what it comes down to"', file=sys.stderr)
        return 1
    try:
        compact_run(lines, summary or _COMPACT_SAID, start, end)
    except KeyboardInterrupt:
        print()
        return 130
    return 0


# ---------------------------------------------------------------------------
# A Christmas tree in your terminal, made of the characters git log --graph draws with. The lights twinkle and it snows.

_XMAS_TREE = ['*', '/|\\', '/*|\\', '//|*\\', '/*/|\\\\', '//|*|\\\\', '/*/||*\\\\', '//|/*|\\\\*\\', '//*/||\\\\*\\', '/|*//|\\|*\\\\', '/*//|*|\\\\|*\\', '//|*//|\\*\\|\\\\', '|||', '|||']
_XMAS_DEMO = [('4fe21c0', 'add star'), ('b71d9a3', 'hang lights'), ('09ce5f2', 'fix lights'), ('e3a8b14', 'fix lights'), ('71c04dd', 'lights final'), ('c5520ea', 'water tree'), ('a10f3b7', 'buy tree')]
_XMAS_COLORS = ['red', 'yellow', 'green', 'blue', 'magenta']
_XMAS_CODE = {'red': 31, 'yellow': 33, 'green': 32, 'blue': 34, 'magenta': 35}
_XMAS_MID, _XMAS_AT, _XMAS_LOOP = 9, 19, 8


def _xmas_hash(i, k):
    """A number from 0 to 1 that is always the same for the same two whole numbers."""
    M = 0xffffffff
    x = ((i * 73856093) & M) ^ ((k * 19349663) & M)
    x = ((x ^ (x >> 13)) * 1274126177) & M
    x = x ^ (x >> 16)
    return x / 4294967296


def _xmas_frac(x):
    return x - math.floor(x)


def _xmas_sway(x):
    u = _xmas_frac(x)
    return 4 * u - 1 if u < .5 else 3 - 4 * u


def _xmas_pieces(t=0, commits=None, width=43):
    """The picture as rows of (text, tone): 0 is plain, 1 is dim, a color name is that color, and a color name with - after it is that color dimmed."""
    commits = list(commits or [])
    W, H = max(40, int(width)), len(_XMAS_TREE)
    mid = _XMAS_MID if commits else (W - 1) // 2
    T = _xmas_frac(max(0, t) / _XMAS_LOOP) * _XMAS_LOOP
    grid = [[None] * W for _ in range(H)]

    def put(r, c, ch, tone):
        if 0 <= r < H and 0 <= c < W:
            grid[r][c] = (ch, tone)
    for r, s in enumerate(_XMAS_TREE):
        x = mid - len(s) // 2
        for i, ch in enumerate(s):
            if ch != '*':
                put(r, x + i, ch, 0 if r > 11 else 1)
            elif r == 0:
                put(r, x + i, '★', 'yellow')
            else:
                n = r * 31 + i * 7
                off, color = _xmas_frac(T / 1.6 + _xmas_hash(n, 2)) > .62, _XMAS_COLORS[n % 5]
                put(r, x + i, 'o' if off else '●', color + '-' if off else color)
    for n, (short, said) in enumerate(commits[:7]):
        said = str(said)
        room = W - _XMAS_AT - 8
        text = said[:max(0, room - 1)] + '…' if len(said) > room else said
        for i, ch in enumerate(str(short)[:7]):
            put(n * 2, _XMAS_AT + i, ch, 'yellow')
        for i, ch in enumerate(text):
            put(n * 2, _XMAS_AT + 8 + i, ch, 0)
    for i in range(26):  # snow falls through the empty places, and keeps one column clear of the tree and the words
        laps = 1 + i % 2
        r = int(math.floor(_xmas_frac(T / _XMAS_LOOP * laps + _xmas_hash(i, 1)) * 15))
        c = int(math.floor(_xmas_hash(i, 2) * (W - 2) + _xmas_sway(T / _XMAS_LOOP * laps + _xmas_hash(i, 3)) * 1.2 + .5))
        if r >= H or c < 0 or c >= W or grid[r][c] or (c > 0 and grid[r][c - 1]) or (c < W - 1 and grid[r][c + 1]):
            continue
        grid[r][c] = ('·' if i % 3 else '*', 1)
    rows = []
    for line in grid:
        end = W
        while end > 0 and not line[end - 1]:
            end -= 1
        out = []
        for c in range(end):
            ch, tone = line[c] or (' ', 0)
            if out and out[-1][1] == tone:
                out[-1][0] += ch
            else:
                out.append([ch, tone])
        rows.append(out)
    rows.append([['~' * (W - 1), 1]])
    return rows


def christmas(t=0, commits=None, width=43, color=True):
    """A Christmas tree: 15 lines of text. t is seconds; it loops every 8. The tree sits in the middle.
    commits is a list of (hash, message), newest first: with it the tree moves left and up to seven hang beside it."""
    def paint(s, tone):
        if not color or not tone:
            return s
        if tone == 1:
            return '\x1b[2m' + s + '\x1b[22m'
        if tone.endswith('-'):
            return '\x1b[2;{}m{}\x1b[22;39m'.format(_XMAS_CODE[tone[:-1]], s)
        return '\x1b[{}m{}\x1b[39m'.format(_XMAS_CODE[tone], s)
    return [''.join(paint(s, tone) for s, tone in row) for row in _xmas_pieces(t, commits, width)]


def _xmas_recent():
    """The last seven commits of the project you are in, newest first; None when this is not a git project."""
    try:
        got = subprocess.run(['git', 'log', '-n', '7', '--format=%h%x1f%s'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError:
        return None
    text = got.stdout.decode('utf-8', 'replace').strip()
    if got.returncode or not text:
        return None
    return [tuple(p) for p in (l.split('\x1f') for l in text.split('\n')) if len(p) == 2]


def _christmas(args):
    import shutil
    out, commits = sys.stdout, (_xmas_recent() or _XMAS_DEMO) if '--log' in args else None
    if not _live(out):
        print('\n'.join(christmas(1, commits, color=False)))
        return 0
    color, start, tall = not os.environ.get('NO_COLOR'), time.time(), len(_XMAS_TREE) + 1
    out.write('\x1b[?25l')
    try:
        while True:
            width = max(40, min(72, shutil.get_terminal_size((80, 24)).columns - 1))
            out.write('\n'.join('\r\x1b[2K' + l for l in christmas(time.time() - start, commits, width, color)) + '\x1b[{}A\r'.format(tall - 1))
            out.flush()
            time.sleep(.05)
    except KeyboardInterrupt:
        out.write('\n' * tall + '\x1b[?25h')
        out.flush()
        return 130


# ---------------------------------------------------------------------------
# Pick, Steps, and the Permission card: three small things that ask or run, drawn in place.

_UI_CODE = {1: ('\x1b[2m', '\x1b[22m'), 'green': ('\x1b[32m', '\x1b[39m'), 'red': ('\x1b[31m', '\x1b[39m')}
_PICK_DEMO = ['main', 'dark-mode', 'fix/login-redirect', 'fix/typo-in-readme', 'feature/billing', 'feature/search', 'release/2.0', 'experiment/new-nav']
_ALLOW_CHOICES = [('once', 'Allow once'), ('always', 'Always allow'), ('no', 'No')]
_STEPS_SPIN = '⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏'


def _ui_cut(s, n):
    s = str(s)
    return s[:max(0, n - 1)] + '…' if len(s) > n else s


def _ui_paint(rows, color):
    return [''.join(s if not color or not tone else _UI_CODE[tone][0] + s + _UI_CODE[tone][1] for s, tone in row) for row in rows]


class _Terminal:
    """The keyboard and the screen of the terminal itself, even when stdin and stdout are pipes."""

    def __init__(self):
        import termios
        import tty
        self.fd = os.open('/dev/tty', os.O_RDWR)
        self.old = termios.tcgetattr(self.fd)
        tty.setraw(self.fd)
        self.drawn = 0

    def columns(self):
        try:
            return os.get_terminal_size(self.fd).columns
        except OSError:
            return 80

    def write(self, s):
        os.write(self.fd, s.replace('\n', '\r\n').encode('utf-8'))

    def draw(self, lines):
        self.write(('\x1b[{}A'.format(self.drawn) if self.drawn else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n')
        self.drawn = len(lines)

    def key(self):
        """One key press: an arrow comes as its three characters together."""
        import select
        raw = os.read(self.fd, 1)
        while raw and raw[0] >= 0xc0 and len(raw) < (2 if raw[0] < 0xe0 else 3 if raw[0] < 0xf0 else 4):  # a letter that takes more than one byte
            raw += os.read(self.fd, 1)
        s = raw.decode('utf-8', 'replace')
        if s == '\x1b':
            while select.select([self.fd], [], [], .03)[0] and len(s) < 3:
                s += os.read(self.fd, 1).decode('utf-8', 'replace')
        return s

    def close(self, last=''):
        import termios
        self.write(('\x1b[{}A'.format(self.drawn) if self.drawn else '') + '\x1b[J' + last + '\x1b[?25h')
        termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old)
        os.close(self.fd)


def _pick_match(items, query):
    q = str(query or '').lower()
    return [s for s in (str(x) for x in items) if q in s.lower()]


def _pick_pieces(items=(), at=0, query='', title='', height=7, width=43):
    """The picture as rows of (text, tone): 0 is plain, 1 is dim, 'green' is green."""
    W, tall, found = max(20, int(width)), max(1, int(height)), _pick_match(items, query)
    n = len(found)
    sel, rows = max(0, min(n - 1, int(math.floor(at)))) if n else 0, []
    if title:
        rows.append([('? ', 'green'), (_ui_cut(title, W - 2), 0)])
    rows.append([('/ ', 1), (_ui_cut(query, W - 2), 0)] if query else [('/ type to filter', 1)])
    top = max(0, min(sel - tall // 2, n - tall))
    for i in range(top, top + tall):
        rows.append([] if i >= n else [('❯ ', 'green'), (_ui_cut(found[i], W - 2), 0)] if i == sel else [('  ' + _ui_cut(found[i], W - 2), 1)])
    rows.append([('{} of {}'.format(sel + 1, n) if n else 'nothing matches', 1)])
    return rows


def pick(items=(), at=0, query='', title='', height=7, width=43, color=True):
    """Pick one, as a picture: the list with the chosen row marked. at is the row, query is what was typed to filter."""
    return _ui_paint(_pick_pieces(items, at, query, title, height, width), color)


def pick_run(items, title='', height=7):
    """Shows the list and waits: up and down move, typing filters, Enter chooses, Esc leaves. Gives back the item, or None."""
    items = [str(x) for x in items]
    try:
        t = _Terminal()
    except (OSError, ImportError):
        raise RuntimeError('pick needs a terminal to ask in.')
    color, at, query, choice = not os.environ.get('NO_COLOR'), 0, '', None
    try:
        t.write('\x1b[?25l')
        while True:
            t.draw(pick(items, at, query, title, height, max(20, min(72, t.columns() - 1)), color))
            k, found = t.key(), _pick_match(items, query)
            if k in ('\x1b[A', '\x1bOA'):
                at = max(0, at - 1)
            elif k in ('\x1b[B', '\x1bOB'):
                at = min(max(0, len(found) - 1), at + 1)
            elif k in ('\r', '\n'):
                choice = found[min(at, len(found) - 1)] if found else None
                break
            elif k in ('\x03', '\x1b'):
                break
            elif k in ('\x7f', '\b'):
                query, at = query[:-1], 0
            elif k and k[0] != '\x1b' and k >= ' ':
                query, at = query + k, 0
    finally:
        t.close()
    return choice


def _pick(args):
    items = _PICK_DEMO
    if not sys.stdin.isatty():
        items = [l.strip() for l in sys.stdin.read().split('\n') if l.strip()]
    if not items:
        return 1
    try:
        choice = pick_run(items, ' '.join(args) or ('Which branch' if items is _PICK_DEMO else ''))
    except RuntimeError as e:
        print(e, file=sys.stderr)
        return 1
    if choice is None:
        return 130
    print(choice)
    return 0


def _steps_took(s):
    return '{:.1f}s'.format(math.floor(max(0, s) * 10 + 1e-6) / 10)


def _steps_pieces(items=(), tick=0, width=43):
    """The picture as rows of (text, tone). items is a list of {'name', 'state', 'seconds'}; state is 'todo', 'run', 'done', or 'fail'."""
    W = max(24, int(width))
    room = W - 9
    wide, rows, total, done, failed = min(room, max([0] + [len(str(s['name'])) for s in items])), [], 0, 0, False
    for s in items:
        name, state, secs = _ui_cut(s['name'], room), s.get('state', 'todo'), s.get('seconds') or 0
        pad, time_ = ' ' * (wide - len(name)), '' if state == 'todo' else _steps_took(secs)
        tail = (' ' * (7 - len(time_)) + time_, 1)
        if state == 'done':
            done, total = done + 1, total + secs
            rows.append([('✔ ', 'green'), (name + pad, 0), tail])
        elif state == 'fail':
            failed, total = True, total + secs
            rows.append([('✖ ', 'red'), (name + pad, 0), tail])
        elif state == 'run':
            rows.append([(_STEPS_SPIN[tick % 10] + ' ', 0), (name + pad, 0), tail])
        else:
            rows.append([('· ' + name, 1)])
    n = len(items)
    word = ' step' if n == 1 else ' steps'
    rows.append([('Stopped at step {} of {}'.format(done + 1, n), 'red')] if failed else [('{}{} in {}'.format(n, word, _steps_took(total)), 1)] if done == n and n else [('{} of {}{}'.format(done, n, word), 1)])
    return rows


def steps(items=(), tick=0, width=43, color=True):
    """Steps, as a picture: a checklist with a tick and a time for each step that is done, a spinner on the one that is running."""
    return _ui_paint(_steps_pieces(items, tick, width), color)


def steps_run(todo, out=None):
    """Runs the steps in order. A step is a command for the shell, or (name, function). It stops at the first one that fails,
    prints what that one said, and gives back {'ok', 'code', 'failed', 'seconds'}."""
    import shutil
    out = out or sys.stderr
    items = [{'name': s, 'run': s, 'state': 'todo', 'seconds': 0} if isinstance(s, str) else {'name': str(s[0]), 'run': s[1], 'state': 'todo', 'seconds': 0} for s in todo]
    live, color, began = _live(out), not os.environ.get('NO_COLOR'), time.time()
    state, lock, end = {'drawn': 0, 'tick': 0, 'now': None, 'at': 0}, threading.Lock(), threading.Event()

    def draw():
        with lock:
            if state['now'] is not None:
                state['now']['seconds'] = time.time() - state['at']
            lines = steps([dict(s) for s in items], state['tick'], max(24, min(72, shutil.get_terminal_size((80, 24)).columns - 1)), color)
            state['tick'] += 1
            out.write(('\x1b[{}A'.format(state['drawn']) if state['drawn'] else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n')
            out.flush()
            state['drawn'] = len(lines)

    def loop():
        while not end.wait(.08):
            draw()
    if live:
        out.write('\x1b[?25l')
        draw()
        threading.Thread(target=loop, daemon=True).start()
    result = {'ok': True, 'code': 0, 'failed': None}
    said = ''
    try:
        for s in items:
            s['state'], state['now'], state['at'] = 'run', s, time.time()
            if isinstance(s['run'], str):
                got = subprocess.run(s['run'], shell=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                code, text = got.returncode, got.stdout.decode('utf-8', 'replace')
            else:
                try:
                    s['run']()
                    code, text = 0, ''
                except Exception:
                    import traceback
                    code, text = 1, traceback.format_exc()
            with lock:
                state['now'] = None
                s['seconds'], s['state'] = time.time() - state['at'], 'fail' if code else 'done'
            if not live:
                out.write(('failed ' if code else 'ok ') + s['name'] + ' ' + _steps_took(s['seconds']) + '\n')
            if code:
                result, said = {'ok': False, 'code': code, 'failed': s['name']}, text
                break
    finally:
        if live:
            end.set()
            draw()
            out.write('\x1b[?25h')
        out.flush()
    if said:
        out.write('\n' + said + ('' if said.endswith('\n') else '\n'))
        out.flush()
    result['seconds'] = time.time() - began
    return result


def _steps(args):
    if not args:
        print('Give it the commands to run:  cli-kit steps "npm install" "npm test" "npm run build"', file=sys.stderr)
        return 1
    return steps_run(list(args))['code']


def _allow_pieces(who='agent', what='run a command', detail='', at=0, width=41):
    """The picture as rows of (text, tone): 0 is plain, 1 is dim, 'green' is green."""
    W = max(30, int(width))
    inner, sel = W - 2, max(0, min(2, int(math.floor(at))))

    def line(parts):
        used = sum(len(p[0]) for p in parts)
        return [('│ ', 1)] + parts + [(' ' * max(0, inner - 1 - used) + '│', 1)]
    rows = [[('╭─ ', 1), ('Permission', 0), (' ' + '─' * (inner - 13) + '╮', 1)], line([(_ui_cut(who + ' wants to ' + what, inner - 2), 0)]), line([]), line([('  ' + _ui_cut(detail, inner - 4), 0)]), line([])]
    for i, (_, label) in enumerate(_ALLOW_CHOICES):
        rows.append(line([('❯ ', 'green'), (label, 0)] if i == sel else [('  ' + label, 1)]))
    rows.append([('╰' + '─' * inner + '╯', 1)])
    return rows


def allow(who='agent', what='run a command', detail='', at=0, width=41, color=True):
    """A permission card for agents, as a picture: who wants to do what, and Allow once, Always allow, or No. at is the chosen row."""
    return _ui_paint(_allow_pieces(who, what, detail, at, width), color)


def allow_run(who='agent', what='run a command', detail=''):
    """Shows the card and waits: up and down move, Enter chooses, and y, a, and n choose straight away. Esc is a no.
    Gives back 'once', 'always', or 'no'. Remembering an "always" is yours to do: this only asks."""
    try:
        t = _Terminal()
    except (OSError, ImportError):
        return 'no'  # nobody to ask is a no
    color, at, answer = not os.environ.get('NO_COLOR'), 0, 'no'
    try:
        t.write('\x1b[?25l')
        while True:
            t.draw(allow(who, what, detail, at, max(30, min(60, t.columns() - 1)), color))
            k = t.key()
            if k in ('\x1b[A', '\x1bOA', 'k'):
                at = max(0, at - 1)
            elif k in ('\x1b[B', '\x1bOB', 'j'):
                at = min(2, at + 1)
            elif k in ('\r', '\n'):
                answer = _ALLOW_CHOICES[at][0]
                break
            elif k in ('y', 'a'):
                answer = 'once' if k == 'y' else 'always'
                break
            elif k in ('n', '\x1b', '\x03'):
                break
    finally:
        mark = '✖ Not allowed: ' if answer == 'no' else '✔ Always allowed: ' if answer == 'always' else '✔ Allowed once: '
        t.close(('\x1b[2m' + mark + detail + '\x1b[22m' if color else mark + detail) + '\n')
    return answer


def _allow(args):
    args = list(args)

    def opt(name, default):
        if name not in args:
            return default
        i = args.index(name)
        v = args[i + 1] if i + 1 < len(args) else default
        del args[i:i + 2]
        return v
    who, what = opt('--who', 'agent'), opt('--what', 'run a command')
    answer = allow_run(who, what, ' '.join(args) or 'git push origin main')
    print(answer)
    return 1 if answer == 'no' else 0


def main():
    if os.name == 'nt':
        os.system('')  # turns on colors in the Windows terminal
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, 'reconfigure'):
            s.reconfigure(encoding='utf-8')
    args = sys.argv[1:]
    if args[:1] == ['run']:
        return _run(args[1:])
    if args[:1] == ['bar']:
        return _print(args[1:])
    if args[:1] == ['print']:
        return _text_watch(args[1:])
    if args[:1] == ['waves']:
        return _waves_watch()
    if args[:1] == ['border']:
        return _border_watch(args[1:])
    if args[:1] == ['cat']:
        return _cat(args[1:])
    if args[:1] == ['monitor']:
        return _monitor(args[1:])
    if args[:1] in (['christmas'], ['xmas']):
        return _christmas(args[1:])
    if args[:1] == ['pick']:
        return _pick(args[1:])
    if args[:1] == ['steps']:
        return _steps(args[1:])
    if args[:1] == ['allow']:
        return _allow(args[1:])
    if args[:1] == ['meter']:
        return _meter(args[1:])
    if args[:1] == ['compact']:
        return _compact(args[1:])
    if args[:1] == ['weather']:
        return _weather(args[1:])
    if args[:1] == ['pet']:
        return _pet(args[1:])
    if args[:1] == ['subway']:
        return _subway(args[1:])
    if not args or args[0] in ('bars', 'spinners', 'tqdm', 'toys', 'zoo'):
        _watch(list(SPINNERS if args[:1] == ['spinners'] else TQDM if args[:1] == ['tqdm'] else TOYS if args[:1] == ['toys'] else ZOO if args[:1] == ['zoo'] else BARS))
        return 0
    if args[0] not in _ALL and args[0] not in SPINNERS and args[0] not in TOYS:
        print('Nothing called "{}".\nLoading states: {}\nAnimals: {}\nTwo lines tall: {}\nSpinners: {}'.format(args[0], ', '.join(n for n in _ALL if n not in ZOO), ', '.join(ZOO), ', '.join(TOYS), ', '.join(SPINNERS)))
        return 1
    _watch([args[0]])
    return 0


if __name__ == '__main__':
    sys.exit(main())
