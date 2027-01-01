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
import json
import math
import os
import re
import signal
import subprocess
import sys
import threading
import time

__all__ = ['elevator_lines', 'ACTIONS', 'action_lines', 'action_all', 'action_spin', 'CHROME', 'chrome_start', 'chrome_step', 'chrome_down', 'chrome_drag', 'chrome_up', 'chrome_auto', 'chrome_lines', 'DOWNLOADS', 'download_lines', 'download_all', 'FAILS', 'fail_lines', 'fail_all', 'UPLOADS', 'upload_lines', 'upload_all', 'zip_lines', 'zip_list', 'zip_near', 'zip_sample', 'toast_lines', 'toast_sample', 'touch_parse', 'lamp_start', 'lamp_step', 'lamp_near', 'lamp_lines', 'lamp_colors', 'play', 'play_run', 'burn', 'burn_check', 'typo', 'heat', 'trail', 'trail_stops', 'trail_read', 'cursor', 'cursor_done', 'cursor_run', 'snow_start', 'snow_step', 'snow_text', 'snow_draw', 'snow_run', 'globe', 'globe_where', 'globe_done', 'globe_run', 'sun_times', 'sunset_tint', 'sunset_strip', 'sunset_play', 'toss_scene', 'toss_shot', 'toss_zone', 'toss_bar', 'toss_frame', 'toss_check', 'toss_run', 'LIVE', 'MORSE', 'live', 'live_lines', 'live_spin', 'morse_units', 'beat', 'loader_lines', 'LINE_LOADERS', 'control_wheel', 'control_toggle', 'control_search', 'control_dial', 'wheel_step', 'toggle_step', 'search_step', 'search_key', 'dial_step', 'stepper_step', 'range_key', 'range_step', 'pair_key', 'pair_keys', 'pair_view', 'pair_fill', 'pair_invite', 'pair_clean', 'pair_host', 'pair_join', 'LOADERS', 'loader', 'control_color', 'control_range', 'control_button', 'control_stepper', 'control_chips', 'control_dropdown', 'controls_frame', 'BARS', 'TQDM', 'TOYS', 'SPINNERS', 'bar', 'toy', 'spin', 'track', 'tqdm', 'subway', 'waves', 'ZOO', 'BLOOD', 'make', 'make_press', 'make_run', 'statusline', 'statusline_read', 'agents', 'agents_demo', 'agents_live', 'receipt', 'think', 'think_demo', 'think_live', 'think_size', 'aquarium', 'aquarium_run', 'parallel', 'parallel_demo', 'parallel_live', 'parallel_run', 'board', 'board_flap', 'board_settle', 'board_demo', 'board_live', 'board_run', 'board_line', 'waterfall', 'waterfall_demo', 'waterfall_settle', 'waterfall_run', 'EFFECTS', 'effect', 'reveal', 'POSES', 'cat', 'monitor', 'push', 'CHARTS', 'chart', 'WEATHER', 'weather', 'pet', 'pick', 'pick_run', 'steps', 'steps_run', 'allow', 'allow_run', 'ask', 'ask_run', 'XMAS', 'xmas', 'xmas_grid', 'xmas_list', 'xmas_loading', 'christmas', 'meter', 'Meter', 'compact', 'compact_run', 'border', 'border_each', 'title']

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
    return BARS[name] if name in BARS else ZOO[name] if name in ZOO else BLOOD[name] if name in BLOOD else lambda p, w, f, h: _tq(TQDM[name], p, w)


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
    'delegating': ('Delegating', 100, [" ●  ", " ●  ", " ●  ", "•●• ", "●●● ", "○●● ", "●○● ", "●●○ ", "○●● ", "●○● ", "●●○ ", "○●● ", "●○● ", "●●○ ", "●●● ", "●●● ", "•●• ", " ●  ", " ●  ", " ●  "]),
    'callingTools': ('Calling tools', 100, ["▁▁▁▁", "▂▁▂▁", "▃▂▄▂", "▄▃▅▂", "▅▄▇▃", "▆▄█▄", "▇▅█▄", "█▆█▅", "█▇█▅", "█▇█▆", "███▇", "███▇", "████", "████", "████", "████"]),
    'askingToRun': ('Asking to run', 500, ["y/n▌", "y/n "]),
    'clicking': ('Clicking', 100, ["▶   ", "▶   ", " ▶  ", " ▶  ", "  ▶ ", "  ▶ ", "   ▶", "   ▶", "   ◉", "   ◉", "   ○", "   ○", "   ◉", "   ◉", "    ", "    "]),
    'remembering': ('Remembering', 100, ["●  □", "●  □", " ● □", " ● □", "  ●□", "  ●□", "   ■", "   ■", "   ■", "   □"]),
    'fixingConflicts': ('Fixing conflicts', 200, ["<<<<", "<<<<", "====", "====", ">>>>", ">>>>", "    ", "    "]),
    'sleeping': ('Sleeping', 500, ["z   ", "zZ  ", "zZz ", "    "]),
    'spending': ('Spending', 500, ["$   ", "$$  ", "$$$ ", "$$$$"]),
    'goingInCircles': ('Going in circles', 200, ["→", "↓", "←", "↑"]),
    'doubleChecking': ('Double-checking', 200, ["○", "◔", "◑", "◕", "●", "●", "✔", "✔"]),
    'listening': ('Listening', 100, ["▁▃▁ ", "▂▅▂ ", "▃▇▃ ", "▅█▅ ", "▃▇▃ ", "▂▅▂ ", "▁▃▁ ", "▁▂▁ "]),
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


# ---------------------------------------------------------------------------
# Six in blood red, to go with bpm (the heart monitor written in Blood). Same rules as the bars above.

BLOOD = {}


def _blood(fn):
    BLOOD[fn.__name__] = fn
    return fn


def _part(v):
    full = math.floor(v + 1e-9)
    rest = math.floor((v - full) * 8 + 1e-9)
    return ('█' * full + ('▏▎▍▌▋▊▉'[rest - 1] if rest else '')).ljust(4)


@_blood
def pulse(p, w, f, h):
    """Flat until it gets there, then it beats."""
    x = _round(p * w)
    return [(''.join('__/\\__'[(i - (f >> 2)) % 6] for i in range(x)), 'red'), ('_' * (w - x), 0)]


@_blood
def drip(p, w, f, h):
    """Drop by drop."""
    n = math.floor(p * w + 1e-6)
    free = w - n
    if not free:
        return [('●' * w, 'red')]
    d = math.floor((f % 18) / 18 * free)
    return [('·' * d, 0), ('•', 'red'), ('·' * (free - d - 1), 0), ('●' * n, 'red')]


@_blood
def donor(p, w, f, h):
    """One bag empties into the other."""
    cells = [('•', 'red') if 0 < p < 1 and (i - (f >> 1)) % 5 == 0 else ('─', 0) for i in range(w - 12)]
    return [('[', 1), (_part((1 - p) * 4), 'red'), (']', 1)] + _join(cells) + [('[', 1), (_part(p * 4), 'red'), (']', 1)]


@_blood
def stitch(p, w, f, h):
    """Closes the cut one stitch at a time."""
    x = _round(p * w)
    return [('┼' * x, 1), ('─' * (w - x), 'red')]


@_blood
def vein(p, w, f, h):
    """Cells flow as far as it has got."""
    x = _round(p * w)
    return [(''.join('● · '[(i - (f >> 2)) % 4] for i in range(x)), 'red'), ('─' * (w - x), 0)]


@_blood
def vials(p, w, f, h):
    """Six vials, filled one after the other."""
    out = []
    for k in range(6):
        n = math.floor(max(0, min(1, p * 6 - k)) * 8 + 1e-9)
        out += [('|', 1), ('▁▂▃▄▅▆▇█'[n - 1] if n else ' ', 'red'), ('|', 1), (' ' if k < 5 else ' ' * (w - 23), 0)]
    return out


_ALL = dict(BARS, **TQDM)
_ALL.update(ZOO)
_ALL.update(BLOOD)


def _check(name, table, extra=()):
    if name not in table:
        raise ValueError('No {} called "{}". Try one of these: {}'.format('loading state' if table is not SPINNERS else 'spinner', name, ', '.join(list(table) + list(extra))))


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
    """A spinner that runs until the block ends:  with spin('searching', 'the docs'): ...
    One you drew with cli-kit make works too:  with spin({'verb': 'Brewing', 'interval': 100, 'frames': ['●  ', ' ● ', '  ●']}): ..."""

    def __init__(self, name, detail='', done='Done', out=None):
        # a name, or one of your own: {'verb', 'interval', 'frames'}
        self.own = (name.get('verb', 'Loading'), name.get('interval', 100), list(name['frames'])) if isinstance(name, dict) and name.get('frames') else None
        if not self.own:
            _check(name, SPINNERS)
        self.name, self.detail, self.done, self.out = name, detail, done, out or sys.stderr
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        verb, ms, frames = self.own or SPINNERS[self.name]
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
        _check(name, _ALL, TOYS)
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
            eighths=(12, .52), arrow=(6, .30), pies=(12, .62), shade=(4, .44), tiles=(12, .36), bubbles=(6, .56), braille=(12, .24), lines=(4, .70), stars=(12, .48), rise=(6, .40), dots=(12, .66), bunny=(12, .40), worm=(12, .30), frog=(6, .52), lizard=(6, .36), spider=(12, .58), ducks=(12, .46), snail=(12, .24), bat=(6, .30), mouse=(6, .62), crab=(4, .42), sticks=(4, .20),
            pulse=(6, .40), drip=(12, .30), donor=(12, .52), stitch=(6, .24), vein=(12, .62), vials=(6, .46))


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
# git push, but it's a rocket launch: the engines light when git starts talking, and it lifts off when the push lands.

_PUSH_ROCKET = ['   /\\   ', '  /  \\  ', '  |  |  ', '  |()|  ', '  |  |  ', ' /|  |\\ ', '/_|__|_\\']
_PUSH_WIDE, _PUSH_TALL, _PUSH_COL, _PUSH_TOP, _PUSH_GONE = 43, 16, 17, 6, 2.5
_PUSH_STARS = [(0, 5, '.'), (0, 31, '*'), (1, 12, '.'), (1, 38, '.'), (2, 2, '*'), (2, 27, '.'), (3, 9, '.'), (3, 34, '.'), (3, 41, '*'), (4, 4, '.'), (4, 29, '.'), (5, 13, '*'), (5, 37, '.'), (6, 1, '.'), (6, 30, '.'), (8, 7, '.'), (8, 40, '.'), (10, 33, '*'), (11, 3, '.')]
_PUSH_CODE = {1: '33', 2: '38;5;208', 3: '2', 4: '31'}
_PUSH_DEMO = {'enumerate': .3, 'write': .8, 'written': 3.0, 'ignite': 2.5, 'liftoff': .7, 'to': ['To github.com:ben/app.git', '   8c1f3a2..e4f5a6b  main -> main']}


def _push_pieces(t, liftoff=None):
    """The picture as rows of [text, tone]: 0 plain, 1 yellow, 2 orange, 3 dim, 4 red."""
    wide, tall, col, top = _PUSH_WIDE, _PUSH_TALL, _PUSH_COL, _PUSH_TOP
    grid = [[[' ', 0] for _ in range(wide)] for _ in range(tall)]

    def put(r, c, s, tone):
        if r < 0 or r >= tall:
            return
        for i, ch in enumerate(s):
            if ch != ' ' and 0 <= c + i < wide:
                grid[r][c + i] = [ch, tone]
    rnd = lambda x: int(math.floor(x + .5))
    up = liftoff is not None and t >= liftoff
    since = t - liftoff if up else 0
    dy = -rnd(3.6 * since * since) if up else 0
    for r, c, ch in _PUSH_STARS:
        put(r, c, ch, 3)
    put(tall - 1, 0, '─' * wide, 3)
    if t >= 0:
        # smoke along the pad: it builds for a second, and clears once the rocket is away
        n = rnd(9 * min(1, t / 1.2) * (max(0, 1 - max(0, since - .8)) if up else 1))
        for j in range(1, n + 1):
            put(tall - 2, col - j, 'oO°o'[j % 4], 3)
            put(tall - 2, col + 7 + j, 'oO°o'[j % 4], 3)
    for i, s in enumerate(_PUSH_ROCKET):
        put(top + i + dy, col, s, 0)
    if t >= 0 and since < _PUSH_GONE:
        r, a = top + 7 + dy, int(math.floor(t * 12)) % 2
        if up:
            for j in range(3, 9):
                if r + j <= tall - 2:
                    put(r + j, col + 3 + (j + int(math.floor(t * 6))) % 2, '.', 3)
        put(r, col + 2, '\\||/' if a else '/||\\', 1)
        if up:
            put(r + 1, col + 2, ' \\/ ' if a else ' || ', 2)
            put(r + 2, col + 2, ' :  ' if a else '  : ', 4)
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


def push(t, liftoff=None, color=True):
    """git push, but it's a rocket launch: 16 lines of text, 43 characters wide.

        print('\n'.join(push(1.5, 0.7)))

    t is seconds since the engines lit (below 0: engines off, the rocket waits on the pad).
    liftoff is the second it leaves the pad, on the same clock, or None while it is still waiting."""
    return [''.join('\x1b[{}m{}\x1b[0m'.format(_PUSH_CODE[tone], s) if color and tone else s for s, tone in row).rstrip() for row in _push_pieces(t, liftoff)]


def _push_said(text):
    """What git has said so far, as the lines a terminal would be showing."""
    lines = []
    for l in text.split('\n'):
        parts = [x for x in l.split('\r') if x.strip()]
        if parts and parts[-1].rstrip():
            lines.append(parts[-1].rstrip())
    return lines


def _push_demo_said(T, landed):
    d, lines = _PUSH_DEMO, []
    p = min(1, max(0, (T - d['write']) / (d['written'] - d['write'])))
    if T >= d['enumerate']:
        lines.append('Enumerating objects: 12, done.')
    if T >= d['write']:
        lines.append('Writing objects: {}% ({}/7){}'.format(int(math.floor(p * 100 + 1e-6)), int(math.floor(p * 7 + 1e-6)), ', done.' if p >= 1 else ''))
    if landed:
        lines.extend(d['to'])
    return lines


def _push(args):
    import shutil
    out, demo = sys.stdout, args[:1] == ['--demo']
    cols = shutil.get_terminal_size((80, 24)).columns
    if not _live(out) or cols < _PUSH_WIDE + 1:
        if demo:
            print('\n'.join(_push_demo_said(9, True) + [''] + push(-1, None, False)))
            return 0
        try:
            return subprocess.call(['git', 'push'] + list(args))
        except OSError as e:
            print('Could not run git: {}'.format(e), file=sys.stderr)
            return 127
    color, start, gone, d = not os.environ.get('NO_COLOR'), time.time(), _PUSH_GONE, _PUSH_DEMO
    now = lambda: time.time() - start
    state = {'text': '', 'lit': None, 'liftoff': None, 'over': False, 'code': 0, 'failed': False}
    child = None
    if not demo:
        try:
            child = subprocess.Popen(['git', 'push', '--progress'] + list(args), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        except OSError as e:
            print('Could not run git: {}'.format(e), file=sys.stderr)
            return 127

        def listen():
            while True:
                data = os.read(child.stdout.fileno(), 4096)
                if not data:
                    break
                state['text'] += data.decode('utf-8', 'replace')
                if state['lit'] is None:
                    state['lit'] = now()
            code = child.wait()
            state['code'] = code
            if code != 0 or re.search(r'up[- ]to[- ]date', state['text'], re.I):
                state['failed'] = code != 0
                if code == 0:
                    state['lit'] = None
            else:
                if state['lit'] is None:
                    state['lit'] = now()
                state['liftoff'] = max(.7, now() - state['lit'])
            state['over'] = True
        threading.Thread(target=listen, daemon=True).start()

    def show(lines, last):
        fit = [l[:cols - 1] for l in lines]
        out.write('\n'.join('\r\x1b[2K' + l for l in fit) + '\x1b[J' + ('\n' if last else ('\x1b[{}A'.format(len(fit) - 1) if len(fit) > 1 else '') + '\r'))
        out.flush()
    out.write('\x1b[?25l')
    try:
        while True:
            if demo:
                T = now()
                t = T - d['ignite']
                liftoff = d['liftoff'] if t >= d['liftoff'] else None
                lines = _push_demo_said(T, T >= d['ignite'] + d['liftoff'] + gone + .3)
                if T >= d['ignite'] + d['liftoff'] + gone + 1.6:
                    show(_push_demo_said(T, True), True)
                    break
            else:
                over, liftoff = state['over'], state['liftoff']
                t = -1 if state['lit'] is None or state['failed'] else now() - state['lit']
                away = liftoff is not None and t >= liftoff + gone
                every = _push_said(state['text'])
                to = next((i for i, l in enumerate(every) if l.startswith('To ')), -1)
                lines = every[:to] if liftoff is not None and not away and to >= 0 else every   # the last lines land when the rocket is gone
                if over and (liftoff is None or away):
                    show(every or ['git push said nothing.'], True)
                    break
            show(lines + [''] + push(t, liftoff, color), False)
            time.sleep(.05)
    except KeyboardInterrupt:
        if child:
            child.terminate()
        out.write('\r\x1b[J\x1b[?25h')
        out.flush()
        return 130
    out.write('\x1b[?25h')
    out.flush()
    return state['code']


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


def _ask_wrap(s, n):
    out, line = [], ''
    for w in [x for x in str(s).split(' ') if x]:
        word = w[:n]
        if line and len(line) + 1 + len(word) > n:
            out.append(line)
            line = word
        else:
            line = line + ' ' + word if line else word
    if line or not out:
        out.append(line)
    return out


def _ask_pieces(question='', options=(), at=0, text='', width=41):
    """The picture as rows of (text, tone): 0 is plain, 1 is dim, 'green' is green."""
    W, options = max(30, int(width)), [str(o) for o in options]
    inner, n = W - 2, len(options)
    sel = max(0, min(n, int(math.floor(at))))

    def line(parts):
        used = sum(len(p[0]) for p in parts)
        return [('│ ', 1)] + parts + [(' ' * max(0, inner - 1 - used) + '│', 1)]
    rows = [[('╭─ ', 1), ('Question', 0), (' ' + '─' * (inner - 11) + '╮', 1)]]
    for l in _ask_wrap(question, inner - 2):
        rows.append(line([(l, 0)]))
    rows.append(line([]))
    for i, o in enumerate(options):
        rows.append(line([('❯ ', 'green'), (_ui_cut(o, inner - 4), 0)] if i == sel else [('  ' + _ui_cut(o, inner - 4), 1)]))
    typed = str(text)[-(inner - 5):]
    rows.append(line([('  Something else', 1)] if sel != n else [('❯ ', 'green'), (typed + '█', 0)] if typed else [('❯ ', 'green'), ('█', 0), ('Type your answer', 1)]))
    rows.append([('╰' + '─' * inner + '╯', 1)])
    return rows


def ask(question='', options=(), at=0, text='', width=41, color=True):
    """A question card for agents, as a picture: the question, its choices, and a last row, "Something else", to type in.
    at is the chosen row, and text is what was typed on the last row."""
    return _ui_paint(_ask_pieces(question, options, at, text, width), color)


def ask_run(question='', options=()):
    """Shows the card and waits: up and down move, Enter chooses, and on the last row you type your own answer. Esc leaves.
    Gives back the answer, or None if you left or there is nobody to ask."""
    options = [str(o) for o in options]
    try:
        t = _Terminal()
    except (OSError, ImportError):
        return None
    color, at, text, answer, n = not os.environ.get('NO_COLOR'), 0, '', None, len(options)
    try:
        t.write('\x1b[?25l')
        while True:
            lines = ask(question, options, at, text, max(30, min(60, t.columns() - 1)), color)
            if t.drawn and t.drawn != len(lines):
                t.write('\x1b[{}A\x1b[J'.format(t.drawn))
                t.drawn = 0
            t.draw(lines)
            k = t.key()
            if k in ('\x1b[A', '\x1bOA'):
                at = max(0, at - 1)
            elif k in ('\x1b[B', '\x1bOB'):
                at = min(n, at + 1)
            elif k in ('\r', '\n'):
                if at < n:
                    answer = options[at]
                    break
                if text.strip():
                    answer = text.strip()
                    break
            elif k in ('\x1b', '\x03'):
                break
            elif at == n and k in ('\x7f', '\b'):
                text = text[:-1]
            elif at == n and k and k[0] != '\x1b' and k >= ' ':
                text += k
    finally:
        t.close('' if answer is None else ('\x1b[2m✔ ' + answer + '\x1b[22m' if color else '✔ ' + answer) + '\n')
    return answer


def _ask(args):
    question = args[0] if args else 'Which sign-in should I add?'
    options = list(args[1:]) if len(args) > 1 else [] if args else ['Email and password', 'Google']
    answer = ask_run(question, options)
    if answer is None:
        return 130
    print(answer)
    return 0


# ---------------------------------------------------------------------------
# Make your own spinner: draw it frame by frame, watch it move while you do, and get the code back.
# What you get works with spin() here, and with ora and cli-spinners, which use the same shape.

_MAKE_SET = list(' ·•●○◉◌◐◓◑◒■□▪▫◆◇▲△▶▷▼▽◀◁★☆←↑→↓█▌▐▀▄▁▃▅▇░▒▓─│╱╲+×✔✖')
_MAKE_START = ['●   ', ' ●  ', '  ● ', '   ●']
_MAKE_SPEEDS = [50, 80, 100, 125, 200, 250, 400, 500, 1000]
_MAKE_HELP = ('← → move · ↑ ↓ browse · or type', 'tab next frame · ^N add · ^X remove', '^F faster · ^S slower · enter done')
_UI_CODE['cursor'] = ('\x1b[7m', '\x1b[27m')


def _make_pieces(frames=None, at=0, cell=0, interval=100, verb='Loading', ms=0, width=41):
    frames = frames or _MAKE_START
    W = max(41, int(width))
    inner, n, w, rows = W - 2, len(frames), len(frames[0]), []

    def line(parts):
        used = sum(len(p[0]) for p in parts)
        return [('│ ', 1)] + parts + [(' ' * max(0, inner - 1 - used) + '│', 1)]
    rows.append([('╭─ ', 1), ('Make a spinner', 0), (' ' + '─' * (inner - 17) + '╮', 1)])
    rows.append(line([]))
    speed = '{} ms'.format(interval)
    word = verb[:min(len(verb), inner - w - len(speed) - 6)]
    rows.append(line([(frames[int(ms // interval) % n], 0), ('  ' + word, 0), (' ' * (inner - 1 - w - 2 - len(word) - len(speed) - 1) + speed, 1)]))
    rows.append(line([]))
    first = max(0, min(n - 6, at - 4))
    for i in range(first, first + 6):
        if i >= n:
            rows.append(line([]))
            continue
        f, num = frames[i], str(i + 1).rjust(2)
        if i == at:
            rows.append(line([('❯ ', 'green'), (num + ' ', 0), ('[', 1), (f[:cell], 0), (f[cell], 'cursor'), (f[cell + 1:], 0), (']', 1)]))
        else:
            rows.append(line([('  ' + num + ' [', 1), (f, 1), (']', 1)]))
    rows.append(line([]))
    for text in _MAKE_HELP:
        rows.append(line([(text, 1)]))
    rows.append([('╰' + '─' * inner + '╯', 1)])
    return [[p for p in row if p[0] != ''] for row in rows]


def make(frames=None, at=0, cell=0, interval=100, verb='Loading', ms=0, width=41, color=True):
    """The card for drawing a spinner, as lines of text: the frames, which one and which cell you are on, and the spinner moving on top."""
    return _ui_paint(_make_pieces(frames, at, cell, interval, verb, ms, width), color)


def make_press(frames, at, cell, interval, key):
    """One key press changes the drawing: gives back the new (frames, at, cell, interval)."""
    frames, w = list(frames), len(frames[0])

    def put(ch):
        frames[at] = frames[at][:cell] + ch + frames[at][cell + 1:]
    if key in ('\x1b[D', '\x1bOD'):
        cell = max(0, cell - 1)
    elif key in ('\x1b[C', '\x1bOC'):
        cell = min(w - 1, cell + 1)
    elif key in ('\x1b[A', '\x1bOA', '\x1b[B', '\x1bOB'):
        ch = frames[at][cell]
        i = _MAKE_SET.index(ch) if ch in _MAKE_SET else 0
        put(_MAKE_SET[(i + (1 if key.endswith('A') else -1)) % len(_MAKE_SET)])
    elif key == '\t':
        at = (at + 1) % len(frames)
    elif key == '\x1b[Z':
        at = (at - 1) % len(frames)
    elif key == '\x0e':
        frames.insert(at + 1, frames[at])
        at += 1
    elif key == '\x18':
        if len(frames) > 1:
            del frames[at]
            at = min(at, len(frames) - 1)
    elif key in ('\x06', '\x13'):
        i = _MAKE_SPEEDS.index(interval) if interval in _MAKE_SPEEDS else 2
        interval = _MAKE_SPEEDS[max(0, min(len(_MAKE_SPEEDS) - 1, i + (-1 if key == '\x06' else 1)))]
    elif key in ('\x7f', '\b'):
        cell = max(0, cell - 1)
        put(' ')
    elif key and key[0] != '\x1b' and key >= ' ' and len(key) == 1:
        put(key)
        cell = min(w - 1, cell + 1)
    return frames, at, cell, interval


def make_run(verb='Loading', width=4, frames=None):
    """Shows the card and waits while you draw. Gives back {'verb', 'interval', 'frames'}, or None if you left or there is nobody to ask."""
    import select
    w = max(1, min(12, int(width or 4)))
    try:
        t = _Terminal()
    except (OSError, ImportError):
        return None
    frames = [f[:w].ljust(w) for f in (frames or (_MAKE_START if w == 4 else ['●' + ' ' * (w - 1)]))]
    color, at, cell, interval, made, t0 = not os.environ.get('NO_COLOR'), 0, 0, 100, None, time.time()
    try:
        t.write('\x1b[?25l')
        while True:
            t.draw(make(frames, at, cell, interval, verb, (time.time() - t0) * 1000, 41, color))
            if not select.select([t.fd], [], [], .05)[0]:
                continue
            k = t.key()
            if k in ('\r', '\n'):
                made = {'verb': verb, 'interval': interval, 'frames': frames}
                break
            if k in ('\x1b', '\x03'):
                break
            frames, at, cell, interval = make_press(frames, at, cell, interval, k)
    finally:
        t.close()
    return made


def _make(args):
    import json
    words = [a for a in args if not a.isdigit()]
    sizes = [int(a) for a in args if a.isdigit()]
    made = make_run(words[0] if words else 'Loading', sizes[0] if sizes else 4)
    if made is None:
        return 130
    print('{{\n  "interval": {},\n  "frames": {}\n}}'.format(made['interval'], json.dumps(made['frames'], ensure_ascii=False, separators=(',', ':'))))
    return 0


# ---------------------------------------------------------------------------
# A subagent tree: an agent and the agents it started, as a live tree. Each one has its own spinner, what it is doing, and its time.
# An agent is {'name', 'state', 'detail', 'seconds', 'children'}. state is 'run', 'done', 'fail', or 'wait'.

_AGENTS_FRAMES = ['◌', '○', '◎', '◉', '●', '◉', '◎', '○']


def _agents_cut(s, w):
    return s if len(s) <= w else '' if w < 1 else s[:w - 1] + '…'


def _agents_took(s):
    s = max(0, int(s))
    return '{}s'.format(s) if s < 60 else '{}m {:02d}s'.format(s // 60, s % 60)


def _agents_flat(agents, bars=(), out=None):
    out = [] if out is None else out
    for i, a in enumerate(agents):
        last = i == len(agents) - 1
        out.append((a, ''.join('│  ' if b else '   ' for b in bars) + ('└─ ' if last else '├─ ')))
        if a.get('children'):
            _agents_flat(a['children'], tuple(bars) + (not last,), out)
    return out


def _agents_mark(state, ms, i):
    if state == 'done':
        return ('✔', 'green')
    if state == 'fail':
        return ('✖', 'red')
    if state == 'wait':
        return ('·', 1)
    return (_AGENTS_FRAMES[(int(ms // 120) + i * 3) % len(_AGENTS_FRAMES)], 0)


def _agents_pieces(title='Agents', agents=(), seconds=None, state=None, ms=0, width=41, column=0):
    """The picture as rows of (text, tone): 0 is plain, 1 is dim, 'green' is green, 'red' is red."""
    W, rows = max(24, int(width)), _agents_flat(list(agents))
    time_of = lambda a: '' if a.get('seconds') is None or a.get('state') == 'wait' else _agents_took(a['seconds'])
    top = '' if seconds is None else _agents_took(seconds)
    time_w = max([len(top)] + [len(time_of(a)) for a, _ in rows])
    right = time_w + 1 if time_w else 0
    col = min(max([column - 2] + [len(pre) + 2 + len(str(a.get('name') or '')) for a, pre in rows]) + 2, W - right - 4)
    states = [a.get('state') or 'run' for a, _ in rows]
    whole = 'fail' if 'fail' in states and 'run' not in states and 'wait' not in states else 'done' if states and all(x == 'done' for x in states) else 'run'
    head = _agents_cut(str(title), W - 2 - right)
    out = [[_agents_mark(state or whole, ms, 0), (' ' + head, 0), (' ' * (W - 2 - len(head) - len(top)) + top, 1)]]
    for i, (a, pre) in enumerate(rows):
        st = a.get('state') or 'run'
        name, t = _agents_cut(str(a.get('name') or ''), col - 2 - len(pre) - 2), time_of(a)
        detail = _agents_cut(str(('waiting' if st == 'wait' else '') if a.get('detail') is None else a['detail']), W - col - right)
        out.append([(pre, 1), _agents_mark(st, ms, i + 1), (' ' + name, 1 if st == 'wait' else 0), (' ' * (col - len(pre) - 2 - len(name)) + detail, 1), (' ' * (W - col - len(detail) - len(t)) + t, 1)])
    trimmed = []
    for row in out:
        row = [list(p) for p in row]
        while row and not row[-1][0].strip():
            row.pop()
        if row:
            row[-1][0] = row[-1][0].rstrip()
        trimmed.append([tuple(p) for p in row if p[0] != ''])
    return trimmed


def agents(title='Agents', agents=(), seconds=None, state=None, ms=0, width=41, column=0, color=True):
    """A subagent tree as lines of text: an agent and the agents it started, each with its spinner, what it is doing, and its time."""
    return _ui_paint(_agents_pieces(title, agents, seconds, state, ms, width, column), color)


def agents_demo(t):
    """A sample run, t seconds in: four agents fix a bug one after another, and the tests start two of their own."""
    def step(name, start, end, doing, said, children=None):
        a = {'name': name}
        if t < start:
            a['state'] = 'wait'
        elif t < end:
            a.update(state='run', seconds=t - start, detail=doing(t - start) if callable(doing) else doing)
        else:
            a.update(state='done', seconds=end - start, detail=said)
        if children and t >= start:
            a['children'] = children
        return a
    return {'title': 'Fix the checkout bug', 'seconds': min(t, 9), 'column': 17, 'agents': [
        step('explore', 0, 2, lambda s: 'reading cart.js' if s < 1 else 'reading checkout.js', 'found the bug'),
        step('fix', 2, 4, 'editing checkout.js', '1 file changed'),
        step('tests', 4, 7, 'running 12 tests', '12 of 12 passed', [step('unit', 4.2, 5.2, 'running', '8 passed'), step('browser', 4.2, 6.2, 'running', '4 passed')]),
        step('review', 7, 9, 'reading the diff', 'looks good'),
    ]}


class agents_live:
    """A tree that stays on the screen and redraws as you change it:  with agents_live('Fix the checkout bug') as tree: tree.set([...])"""
    def __init__(self, title='Agents', out=None, width=None):
        self.title, self.out, self.width, self.list, self.drawn, self.t0 = title, out or sys.stderr, width, [], 0, time.time()
        self.tty = self.out.isatty()
        self.color = self.tty and not os.environ.get('NO_COLOR')

    def _draw(self, seconds=None):
        import shutil
        now = time.time() - self.t0
        width = self.width or min(60, (shutil.get_terminal_size().columns or 80) - 1)
        lines = agents(self.title, self.list, now if seconds is None else seconds, None, now * 1000, width, 0, self.color)
        self.out.write(('\x1b[{}A'.format(self.drawn) if self.drawn else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n\x1b[J')
        self.out.flush()
        self.drawn = len(lines)

    def _loop(self):
        while not self.done.wait(.06):
            self._draw()

    def __enter__(self):
        import threading
        self.done = threading.Event()
        if self.tty:
            self.out.write('\x1b[?25l')
            self.thread = threading.Thread(target=self._loop, daemon=True)
            self.thread.start()
        return self

    def set(self, agent_list):
        self.list = list(agent_list or [])

    def __exit__(self, *exc):
        self.done.set()
        if self.tty:
            self.thread.join()
            self._draw(time.time() - self.t0)
            self.out.write('\x1b[?25h')
        else:
            self.out.write('\n'.join(agents(self.title, self.list, time.time() - self.t0, None, 0, self.width or 41, 0, False)) + '\n')
        self.out.flush()


def _agents(args):
    import shutil
    out, end = sys.stdout, 9
    width = min(41, (shutil.get_terminal_size().columns or 80) - 1)
    if not out.isatty():
        print('\n'.join(agents(color=False, width=width, **agents_demo(end))))
        return 0
    color, t0, drawn = not os.environ.get('NO_COLOR'), time.time(), 0
    out.write('\x1b[?25l')
    try:
        while True:
            t = time.time() - t0
            lines = agents(ms=t * 1000, width=width, color=color, **agents_demo(min(t, end)))
            out.write(('\x1b[{}A'.format(drawn) if drawn else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n\x1b[J')
            out.flush()
            drawn = len(lines)
            if t >= end:
                break
            time.sleep(.06)
    except KeyboardInterrupt:
        return 130
    finally:
        out.write('\x1b[?25h')
        out.flush()
    return 0


# ---------------------------------------------------------------------------
# An agent receipt: what a run took, printed as a paper receipt. Time, tool calls, files, tests, and what the tokens cost.
# run is a dict, every key optional: title, model, date, seconds, turns, tools, files, added, removed, tests: [passed, total],
# tokensIn, tokensOut, cost, items: [[label, value]]. The keys are the same as in Node, so one JSON file works in both.

_RECEIPT_W, _RECEIPT_IN, _RECEIPT_BARS, _RECEIPT_FEED = 32, 28, '▌│█║▌║ █▐│║▌█║', .11
_RECEIPT_CODE = {'paper': ('\x1b[7m', '\x1b[27m'), 'bold': ('\x1b[1;7m', '\x1b[22;27m')}
_RECEIPT_SAMPLE = {'title': 'Fix the checkout bug', 'model': 'Fable 5.2', 'seconds': 134, 'tools': 31, 'files': 3, 'added': 48, 'removed': 12, 'tests': [12, 12], 'tokensIn': 84210, 'tokensOut': 6932, 'costIn': 0.25, 'costOut': 0.17}


def _receipt_cut(s, w):
    return s if len(s) <= w else s[:w - 1] + '…'


def _receipt_took(s):
    s = max(0, int(s))
    return '{}s'.format(s) if s < 60 else '{}m {:02d}s'.format(s // 60, s % 60) if s < 3600 else '{}h {:02d}m'.format(s // 3600, s % 3600 // 60)


def _receipt_count(n):
    return '{:,}'.format(int(math.floor(n + .5)))


def _receipt_stamp(d):
    return '{} {}, {}  {}:{:02d} {}'.format(('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')[d.month - 1], d.day, d.year, d.hour % 12 or 12, d.minute, 'AM' if d.hour < 12 else 'PM')


def _receipt_barcode(seed, w):
    h = 2166136261
    for ch in str(seed):
        h = ((h ^ ord(ch)) * 16777619) & 0xffffffff
    out = ''
    for _ in range(w):
        h = (h * 1103515245 + 12345) & 0xffffffff
        out += _RECEIPT_BARS[(h >> 16) % len(_RECEIPT_BARS)]
    return out


def _receipt_text(v):
    """Numbers as JSON writes them, so 3.0 is 3 here as it is in Node."""
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, float) and v == int(v):
        return str(int(v))
    return str(v)


def _receipt_pieces(run=None):
    """The receipt as rows of (text, tone): 'paper' is dark on white, 'bold' is the same in bold, 0 is the torn edge under it."""
    import datetime
    run, rows, W, IN = run or {}, [], _RECEIPT_W, _RECEIPT_IN
    has = lambda k: run.get(k) is not None and run.get(k) != ''
    money = lambda n: '${:.2f}'.format(math.floor(float(n) * 100 + .5) / 100)

    def mid(s, tone='paper'):
        s = _receipt_cut(str(s), IN)
        left = (W - len(s)) // 2
        rows.append([(' ' * left + s + ' ' * (W - left - len(s)), tone)])

    def pair(label, value, tone='paper'):
        value = _receipt_cut(_receipt_text(value), IN - 2)
        label = _receipt_cut(_receipt_text(label), IN - len(value) - 1)
        rows.append([('  ' + label + ' ' * (IN - len(label) - len(value)) + value + '  ', tone)])
    blank = lambda: rows.append([(' ' * W, 'paper')])
    rule = lambda: rows.append([('  ' + '-' * IN + '  ', 'paper')])
    left = lambda s: rows.append([('  ' + _receipt_cut(_receipt_text(s), IN).ljust(IN) + '  ', 'paper')])
    blank()
    mid('AGENT RECEIPT', 'bold')
    mid(run['date'] if has('date') else _receipt_stamp(datetime.datetime.now()))
    blank()
    if has('title'):
        left(run['title'])
    if has('model'):
        left(run['model'])
    work = []
    if has('seconds'):
        work.append(('Time', _receipt_took(run['seconds'])))
    if has('turns'):
        work.append(('Turns', _receipt_count(run['turns'])))
    if has('tools'):
        work.append(('Tool calls', _receipt_count(run['tools'])))
    if has('files'):
        work.append(('Files changed', _receipt_count(run['files'])))
    if has('added'):
        work.append(('Lines added', _receipt_count(run['added'])))
    if has('removed'):
        work.append(('Lines removed', _receipt_count(run['removed'])))
    if isinstance(run.get('tests'), (list, tuple)) and len(run['tests']) == 2:
        work.append(('Tests passed', '{} of {}'.format(_receipt_count(run['tests'][0]), _receipt_count(run['tests'][1]))))
    for item in run.get('items') or []:
        work.append((item[0], item[1]))
    if work:
        rule()
        for a, b in work:
            pair(a, b)
    if has('tokensIn') or has('tokensOut'):
        rule()
        if has('tokensIn'):
            pair('Tokens in', _receipt_count(run['tokensIn']) + (money(run['costIn']).rjust(9) if has('costIn') else ''))
        if has('tokensOut'):
            pair('Tokens out', _receipt_count(run['tokensOut']) + (money(run['costOut']).rjust(9) if has('costOut') else ''))
    total = float(run['cost']) if has('cost') else float(run.get('costIn') or 0) + float(run.get('costOut') or 0) if has('costIn') or has('costOut') else None
    if total is not None:
        rule()
        pair('TOTAL', money(total), 'bold')
    blank()
    mid(_receipt_barcode(''.join(_receipt_text(run.get(k) or '') for k in ('title', 'date', 'cost')), IN - 4))
    blank()
    rows.append([('◥◤' * (W // 2), 0)])
    return rows


def receipt(run=None, color=True):
    """An agent receipt as lines of text: what a run took, as a paper receipt. Without color the paper is left out."""
    lines = [''.join(s if not color or not tone else _RECEIPT_CODE[tone][0] + s + _RECEIPT_CODE[tone][1] for s, tone in row) for row in _receipt_pieces(run)]
    return lines if color else [l.rstrip() for l in lines]


def _receipt(args):
    import json
    run, text = _RECEIPT_SAMPLE, sys.stdin.read() if args[:1] == ['-'] else ' '.join(args)
    if text.strip():
        try:
            run = json.loads(text)
        except ValueError:
            print('cli-kit receipt: that is not JSON. Try: cli-kit receipt \'{"title":"Fix the checkout bug","seconds":134,"cost":0.42}\'', file=sys.stderr)
            return 2
    tty = sys.stdout.isatty()
    lines = receipt(run, tty and not os.environ.get('NO_COLOR'))
    if not tty:
        print('\n'.join(lines))
        return 0
    # Control-C cuts the paper: the printing stops there, and the torn edge goes under the last line that made it out
    cut = False
    try:
        for line in lines[:-1]:
            sys.stdout.write(line + '\n')
            sys.stdout.flush()
            time.sleep(_RECEIPT_FEED)
    except KeyboardInterrupt:
        cut = True
    sys.stdout.write(('\r\x1b[2K' if cut else '') + lines[-1] + '\n')
    sys.stdout.flush()
    return 130 if cut else 0


# ---------------------------------------------------------------------------
# Thinking that folds: an agent's thinking streams in as dim text, a few lines at a time, then folds into one line, "Thought for 6s".

_THINK_SPEED = 50
_THINK_FRAMES = ['◌', '○', '◎', '◉', '●', '◉', '◎', '○']
_THINK_SAMPLE = 'The total is too high at checkout. Tax is added in cart.js when an item goes in, and again in checkout.js when the order is placed. The tests expect tax once, at checkout. So the fix is to take it out of cart.js and keep the one in checkout.js. The cart test checks the old total, so that changes too.'


def _think_took(s):
    s = max(0, int(s))
    return '{}s'.format(s) if s < 60 else '{}m {:02d}s'.format(s // 60, s % 60)


def _think_wrap(text, w):
    """The text as lines no wider than w, broken at spaces; a word wider than the line is cut."""
    out = []
    for para in str(text).split('\n'):
        line = ''
        for word in [x for x in para.split(' ') if x]:
            while len(word) > w:
                if line:
                    out.append(line)
                    line = ''
                out.append(word[:w])
                word = word[w:]
            if not line:
                line = word
            elif len(line) + 1 + len(word) <= w:
                line += ' ' + word
            else:
                out.append(line)
                line = word
        out.append(line)
    while out and not out[-1]:
        out.pop()
    return out


def think_size(text, width=41):
    """How many characters the text has once it is wrapped: what shown counts up to."""
    return sum(len(l) for l in _think_wrap(text, max(8, int(width)) - 2))


def _think_pieces(text='', shown=None, seconds=0, fold=0, lines=4, ms=0, width=41):
    """The picture as rows of (text, tone): 0 is plain, 1 is dim."""
    W = max(8, int(width))
    time_text = _think_took(seconds)
    if fold >= 1:
        return [[('▶ Thought for ' + time_text, 1)]]
    left, got = float('inf') if shown is None else max(0, int(shown)), []
    for l in _think_wrap(text, W - 2):
        if left <= 0:
            break
        got.append(l if left == float('inf') else l[:int(left)])
        left -= len(l)
    body = got[-max(1, int(lines)):]
    rows = int(math.ceil(len(body) * (1 - max(0, fold))))
    return [[(_THINK_FRAMES[int(ms // 120) % len(_THINK_FRAMES)], 0), (' Thinking', 0), ('  ' + time_text, 1)]] + [[('│ ' + l, 1)] for l in body[:rows]]


def think(text='', shown=None, seconds=0, fold=0, lines=4, ms=0, width=41, color=True):
    """Thinking as lines of text: a spinner and the last few lines of dim text. fold goes from 0, open, to 1, the one line "Thought for 6s"."""
    return _ui_paint(_think_pieces(text, shown, seconds, fold, lines, ms, width), color)


def think_demo(t, width=41):
    """The sample t seconds in: the text arrives at 50 characters a second, then folds in 0.4 s."""
    n = think_size(_THINK_SAMPLE, width)
    end = n / _THINK_SPEED
    return {'text': _THINK_SAMPLE, 'shown': min(n, int(t * _THINK_SPEED)), 'seconds': min(t, end), 'fold': max(0, min(1, (t - end - .3) / .4)), 'width': width}


class think_live:
    """Thinking that stays on the screen while it arrives:  with think_live() as t: t.write('The total is too high')  It folds when the block ends."""
    def __init__(self, out=None, lines=4, width=None):
        self.out, self.lines, self.width, self.text, self.drawn, self.t0 = out or sys.stderr, lines, width, '', 0, time.time()
        self.tty = self.out.isatty()
        self.color = self.tty and not os.environ.get('NO_COLOR')

    def _draw(self, fold=0):
        import shutil
        now = time.time() - self.t0
        rows = think(self.text, None, now, fold, self.lines, now * 1000, self.width or min(72, (shutil.get_terminal_size().columns or 80) - 1), self.color)
        self.out.write(('\x1b[{}A'.format(self.drawn) if self.drawn else '') + '\n'.join('\r\x1b[2K' + l for l in rows) + '\n\x1b[J')
        self.out.flush()
        self.drawn = len(rows)

    def _loop(self):
        while not self.stop.wait(.06):
            self._draw()

    def __enter__(self):
        self.stop = threading.Event()
        if self.tty:
            self.out.write('\x1b[?25l')
            self.thread = threading.Thread(target=self._loop, daemon=True)
            self.thread.start()
        return self

    def write(self, more):
        self.text += more

    def __exit__(self, *exc):
        self.stop.set()
        if self.tty:
            self.thread.join()
            start = time.time()
            while True:
                f = min(1, (time.time() - start) / .4)
                self._draw(f)
                if f >= 1:
                    break
                time.sleep(.04)
            self.out.write('\x1b[?25h')
        else:
            self.out.write('\n'.join(think(self.text, None, time.time() - self.t0, 1, color=False)) + '\n')
        self.out.flush()


def _think(args):
    import shutil
    own = sys.stdin.read().strip() if args[:1] == ['-'] else ' '.join(args)
    text, out = own or _THINK_SAMPLE, sys.stdout
    width = min(72 if own else 41, (shutil.get_terminal_size().columns or 80) - 1)
    n = think_size(text, width)
    end = n / _THINK_SPEED
    at = lambda t: dict(text=text, shown=min(n, int(t * _THINK_SPEED)), seconds=min(t, end), fold=max(0, min(1, (t - end - .3) / .4)), width=width)
    if not out.isatty():
        print('\n'.join(think(color=False, **at(end + 1))))
        return 0
    color, t0, drawn = not os.environ.get('NO_COLOR'), time.time(), 0
    out.write('\x1b[?25l')
    try:
        while True:
            t = time.time() - t0
            rows = think(ms=t * 1000, color=color, **at(t))
            out.write(('\x1b[{}A'.format(drawn) if drawn else '') + '\n'.join('\r\x1b[2K' + l for l in rows) + '\n\x1b[J')
            out.flush()
            drawn = len(rows)
            if t >= end + .7:
                break
            time.sleep(.04)
    except KeyboardInterrupt:
        return 130
    finally:
        out.write('\x1b[?25h')
        out.flush()
    return 0


# ---------------------------------------------------------------------------
# An aquarium for slow commands: fish swim across the window while a command runs, and scatter when it finishes.
# t is seconds since it started, and it keeps running while they leave. gone is seconds since the fish were told to leave, or None while they stay.

_AQUA_H, _AQUA_LEAVE, _AQUA_WAVES = 10, .8, '~~ ~  ~~~ ~ '
# five fish, a shark with its fin on the row above it, and a turtle near the sand: (rows, the row the body is on, speed, start, tone)
_AQUA_FISH = [(['><>'], 1, 7, 3, 'yellow'), (['<°)))><'], 2, -4, 30, 'cyan'), (['     /|', '><(_____°>'], 4, 6, 30, 'white'), (['<><'], 5, -8, 20, 'yellow'), (['><(((°>'], 6, 5, 12, 'magenta'), (['><>'], 7, 6, 25, 'cyan'), (['o(:::)='], 8, -2, 24, 'green')]
_AQUA_WEED, _AQUA_BUBBLES = [(6, 2), (30, 3), (35, 2)], [(4, 2.2, 0), (15, 1.6, 4), (22, 2.6, 7), (37, 1.9, 2)]
_AQUA_CODE = {1: ('\x1b[2m', '\x1b[22m'), 'white': ('', ''), 'yellow': ('\x1b[33m', '\x1b[39m'), 'cyan': ('\x1b[36m', '\x1b[39m'), 'magenta': ('\x1b[35m', '\x1b[39m'), 'green': ('\x1b[32m', '\x1b[39m'), 'red': ('\x1b[31m', '\x1b[39m')}


def _aqua_paint(rows, color):
    return [''.join(s if not color or not tone else _AQUA_CODE[tone][0] + s + _AQUA_CODE[tone][1] for s, tone in row) for row in rows]


def _aquarium_pieces(t=0, gone=None, width=41):
    """The picture as rows of (text, tone): 0 is plain, 1 is dim, 'white' is the shark, and 'yellow', 'cyan', 'magenta', 'green' are colors."""
    W, H = max(20, int(width)), _AQUA_H
    grid = [[(' ', 0)] * W for _ in range(H)]

    def put(r, c, ch, tone):
        if 0 <= r < H and 0 <= c < W and ch != ' ':
            grid[r][c] = (ch, tone)
    near = lambda x: int(math.floor(x + .5))
    shift = int(math.floor(t * 3))
    for c in range(W):
        put(0, c, _AQUA_WAVES[(c + shift) % len(_AQUA_WAVES)], 1)
        put(H - 1, c, '▁', 1)
    for c, rate, phase in _AQUA_BUBBLES:
        y = H - 2 - int(math.floor((t * rate + phase) % (H + 1)))
        if y >= 1:
            put(y, near(c * (W - 1) / 40), 'o' if y >= 4 else '°', 1)
    for c, tall in _AQUA_WEED:
        for k in range(tall):
            put(H - 2 - k, near(c * (W - 1) / 40), '(' if (int(math.floor(t * 1.5)) + k) % 2 else ')', 'green')
    for s, row, v, x0, tone in _AQUA_FISH:
        n = max(len(l) for l in s)
        x = int(math.floor((x0 + v * t) % (W + n))) - n + (0 if gone is None else near((1 if v > 0 else -1) * 90 * max(0, gone) * max(0, gone)))
        for k, l in enumerate(s):
            for i, ch in enumerate(l):
                put(row - (len(s) - 1 - k), x + i, ch, tone)
    rows = []
    for row in grid:
        end = len(row)
        while end and row[end - 1][0] == ' ':
            end -= 1
        out = []
        for ch, tone in row[:end]:
            if out and (out[-1][1] == tone or ch == ' '):
                out[-1][0] += ch
            else:
                out.append([ch, 0 if ch == ' ' else tone])
        rows.append([tuple(p) for p in out])
    return rows


def aquarium(t=0, gone=None, width=41, color=True):
    """An aquarium as lines of text, t seconds in. gone is seconds since the fish were told to leave, or None while they stay."""
    return _aqua_paint(_aquarium_pieces(t, gone, width), color)


def _aqua_took(s):
    s = max(0, int(s))
    return '{}s'.format(s) if s < 60 else '{}m {:02d}s'.format(s // 60, s % 60)


def _aqua_running(cmd, seconds, color=True):
    return _aqua_paint([[(cmd, 0), ('  ' + _aqua_took(seconds), 1)]], color)[0]


def _aqua_ended(cmd, seconds, code, color=True):
    row = [('✖ ', 'red'), (cmd, 0), ('  failed after {}, exit {}'.format(_aqua_took(seconds), code), 1)] if code else [('✔ ', 'green'), (cmd, 0), ('  done in ' + _aqua_took(seconds), 1)]
    return _aqua_paint([row], color)[0]


def aquarium_run(cmd, out=None, show=None):
    """Runs the command with fish on the screen until it ends. Gives back {'code', 'seconds', 'output'}."""
    import shutil
    out, show = out or sys.stderr, show or sys.stdout
    argv = [cmd] if isinstance(cmd, str) else list(cmd)
    name, tty, t0 = ' '.join(argv), out.isatty(), time.time()
    color, width, drawn = tty and not os.environ.get('NO_COLOR'), min(41, (shutil.get_terminal_size().columns or 80) - 1), [0]

    def draw(t, gone):
        lines = aquarium(t + (gone or 0), gone, width, color) + ['', _aqua_running(name, t, color)]
        out.write(('\x1b[{}A'.format(drawn[0]) if drawn[0] else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n')
        out.flush()
        drawn[0] = len(lines)
    try:
        child = subprocess.Popen(argv if len(argv) > 1 else argv[0], shell=len(argv) == 1, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except OSError as e:
        out.write(_aqua_ended(name, 0, 127, color) + '\n')
        show.write('cli-kit aquarium: could not run {}: {}\n'.format(argv[0], e))
        return {'code': 127, 'seconds': 0, 'output': ''}
    chunks = []
    reader = threading.Thread(target=lambda: chunks.append(child.stdout.read()), daemon=True)
    reader.start()
    if tty:
        out.write('\x1b[?25l')
    try:
        while child.poll() is None:
            if tty:
                draw(time.time() - t0, None)
            time.sleep(.07)
        seconds = time.time() - t0
        if tty:
            start = time.time()
            while time.time() - start < _AQUA_LEAVE:
                draw(seconds, time.time() - start)
                time.sleep(.04)
    except KeyboardInterrupt:
        child.kill()
        seconds = time.time() - t0
    finally:
        if tty:
            out.write(('\x1b[{}A'.format(drawn[0]) if drawn[0] else '') + '\r\x1b[J\x1b[?25h')
    reader.join(2)
    code = child.wait()
    output = (chunks[0] if chunks else b'').decode('utf-8', 'replace')
    out.write(_aqua_ended(name, seconds, code, color) + '\n')
    out.flush()
    if output:
        show.write(output if output.endswith('\n') else output + '\n')
        show.flush()
    return {'code': code, 'seconds': seconds, 'output': output}


def _aquarium(args):
    import shutil
    if args:
        return aquarium_run(args)['code']
    out = sys.stdout
    width = min(41, (shutil.get_terminal_size().columns or 80) - 1)
    if not out.isatty():
        print('\n'.join(aquarium(2, None, width, False)))
        return 0
    color, t0, drawn, left = not os.environ.get('NO_COLOR'), time.time(), 0, None
    out.write('\x1b[?25l')
    try:
        term = _Terminal() if sys.stdin.isatty() else None
    except (OSError, ImportError):
        term = None
    try:
        import select
        while True:
            t = time.time() - t0
            lines = aquarium(t, None if left is None else t - left, width, color)
            out.write(('\x1b[{}A'.format(drawn) if drawn else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n')
            out.flush()
            drawn = len(lines)
            if left is not None and t - left >= _AQUA_LEAVE:
                break
            if left is None and ((term and select.select([term.fd], [], [], 0)[0]) or (not term and t >= 8)):
                left = t
            time.sleep(.07)
    except KeyboardInterrupt:
        pass
    finally:
        if term:
            term.close()
        out.write('\x1b[?25h')
        out.flush()
    return 0


# ---------------------------------------------------------------------------
# A small game to play while a slow command runs: a runner crosses the window, and every warning the command prints
# comes at it as a word to jump over. Errors come in red. When the command ends, the runner reaches the flag.
# Hit a word and the runner falls, gets up a second later, and the streak goes back to zero. Clear every one for a clean run.

_PLAY_SPEED, _PLAY_AT, _PLAY_JUMP, _PLAY_HIGH, _PLAY_ROWS, _PLAY_GROUND, _PLAY_GAP, _PLAY_DOWN = 24, 6, .62, 3.4, 10, 8, 18, 1
_PLAY_WORDS = ['eslint', 'TODO', 'unused', 'any', 'null', 'peer']
_PLAY_CODE = {1: ('\x1b[2m', '\x1b[22m'), 'yellow': ('\x1b[33m', '\x1b[39m'), 'red': ('\x1b[31m', '\x1b[39m'), 'green': ('\x1b[32m', '\x1b[39m')}
_PLAY_SAMPLE = [(0, 'compiling'), (.7, 'warn  Button.tsx: unexpected any'), (1.9, 'warn  api.ts: TODO remove this'), (3, 'checking types'), (3.3, 'warn  user.ts: possibly null'), (4.4, 'warn  page.tsx: eslint react-hooks/exhaustive-deps'), (5.6, 'linting'), (6, 'warn  left-pad is deprecated'), (7.4, 'collecting pages'), (7.9, 'warn  unused variable: tmp'), (9.2, 'warn  peer dependency missing'), (9.8, 'optimizing'), (12, 'built in 12s')]


def _play_took(s):
    s = max(0, int(s))
    return '{}s'.format(s) if s < 60 else '{}m {:02d}s'.format(s // 60, s % 60)


def _play_height(t, jumps):
    """How high the runner is, in rows, at t seconds, given the times it jumped."""
    for at in reversed(list(jumps)):
        u = (t - at) / _PLAY_JUMP
        if 0 <= u < 1:
            return 4 * _PLAY_HIGH * u * (1 - u)
    return 0


def _play_word(line):
    """The word a line of output turns into, or None if the line is not a warning or an error."""
    import re
    bad, warn = re.search(r'\b(error|err!|failed|exception)\b', line, re.I), re.search(r'\bwarn(ing|ings)?\b', line, re.I)
    if not bad and not warn:
        return None
    found = next((w for w in _PLAY_WORDS if re.search(r'\b' + w + r'\b', line, re.I)), None)
    return {'word': 'error' if bad else found or 'warn', 'tone': 'red' if bad else 'yellow'}


def _play_pieces(t=0, obstacles=(), jumps=(), flag=None, width=42, step='', name='', jumped=0, warnings=0, hit=9, ended=False, streak=0, clean=False, hop=0):
    import re
    W, s = max(24, int(math.floor(width))), t * _PLAY_SPEED
    grid = [[(' ', 0)] * W for _ in range(_PLAY_ROWS)]

    def put(r, c, text, tone=0):
        for i, ch in enumerate(text):
            if 0 <= r < _PLAY_ROWS and 0 <= c + i < W and ch != ' ':
                grid[r][c + i] = (ch, tone)
    put(0, 0, re.sub(r'\s+', ' ', step).strip()[:W], 1)
    right = _play_took(t)
    put(1, 0, 'jumped {} of {}'.format(jumped, warnings))
    put(1, W - len(right), right, 1)
    if clean:
        put(1, 16, 'clean run', 'green')
    elif streak > 1:
        put(1, 16, 'streak {}'.format(streak), 1)
    for x, row, cloud in ((4, 3, '.--.'), (26, 2, '.-~-.'), (47, 4, '.--.')):
        put(row, int(math.floor((x - s * .18) % 56)) - 6, cloud, 1)
    for x in range(W):
        g = math.floor(x + s)
        put(_PLAY_GROUND, x, '─', 1)
        if _hash(g, 1) > .78:
            put(_PLAY_GROUND + 1, x, '.' if _hash(g, 2) > .5 else ',', 1)
    for o in obstacles:
        put(_PLAY_GROUND - 1, _round(o['x'] - s), o['word'], 'red' if o.get('hit') else o.get('tone') or 'yellow')
    if flag is not None:
        a = _round(flag - s)
        put(_PLAY_GROUND - 3, a, '│▀▀▀', 'green')
        put(_PLAY_GROUND - 2, a, '│', 'green')
        put(_PLAY_GROUND - 1, a, '│', 'green')
    down = not ended and hit < _PLAY_DOWN
    y, leg = _round(hop if ended else 0 if down else _play_height(t, jumps)), int(math.floor(t * 10)) % 4
    r, tone = _PLAY_GROUND - 1 - y, 'red' if down else 0
    if down and .12 <= hit < .7:      # flat on the ground
        put(r, _PLAY_AT, '>-o', 'red')
    elif down and hit >= .7:          # getting up
        put(r - 1, _PLAY_AT, ' o ', 'red')
        put(r, _PLAY_AT, '/|_', 'red')
    else:
        put(r - 2, _PLAY_AT, ' x ' if down else ' o ', tone)
        put(r - 1, _PLAY_AT, ('\\|/' if clean else '/|\\') if ended else '/|/' if y else ['/|\\', '-|\\', '/|\\', '/|-'][leg], tone)
        put(r, _PLAY_AT, '/ \\' if ended else '/ >' if y else ['/ \\', ' |\\', ' | ', '/| '][leg], tone)
    rows = []
    for row in grid:
        end = len(row)
        while end and row[end - 1][0] == ' ':
            end -= 1
        out = []
        for ch, tn in row[:end]:
            if out and (out[-1][1] == tn or ch == ' '):
                out[-1][0] += ch
            else:
                out.append([ch, 0 if ch == ' ' else tn])
        rows.append(out)
    return rows


def play(t=0, obstacles=(), jumps=(), flag=None, width=42, step='', name='', jumped=0, warnings=0, hit=9, ended=False, color=True, streak=0, clean=False, hop=0):
    """The game as 10 lines of text, t seconds in. obstacles = [{'x', 'word', 'tone'}] with x in track columns, jumps = the times the runner jumped,
    hit = seconds since it last fell, streak = jumps in a row, clean = it ended with every warning jumped, hop = how high it is while it celebrates."""
    rows = _play_pieces(t, obstacles, jumps, flag, width, step, name, jumped, warnings, hit, ended, streak, clean, hop)
    return [''.join(s if not color or not tone else _PLAY_CODE[tone][0] + s + _PLAY_CODE[tone][1] for s, tone in row) for row in rows]


def _play_summary(name, seconds, code, result, color):
    c = (lambda s, tone: _PLAY_CODE[tone][0] + s + _PLAY_CODE[tone][1]) if color else (lambda s, tone: s)
    if code:
        return c('✖ ', 'red') + name + c('  failed after {}, exit {}'.format(_play_took(seconds), code), 1)
    extra = c('  ·  {} {} of {} warnings'.format('clean run:' if result.get('clean') else 'jumped', result['jumped'], result['warnings']), 1) if result and result['warnings'] else ''
    return c('✔ ', 'green') + name + c('  done in ' + _play_took(seconds), 1) + extra


def _play_game(out, name, auto, width, color, lines, over):
    """Plays until over() says the command has ended and the runner has reached the flag. lines() gives the new lines of output."""
    import select
    fd, saved = None, None
    if not auto:
        try:
            import termios, tty
            fd = sys.stdin.fileno()
            saved = termios.tcgetattr(fd)
            tty.setcbreak(fd)
        except Exception:
            fd, auto = None, True
    t0, obstacles, jumps = time.time(), [], []
    step, flag, hit_at, jumped, last_x, end_t, drawn, streak, best, hits = '', None, -9, 0, 0, None, 0, 0, 0, 0

    def jump(t):
        if end_t is None and t - hit_at >= _PLAY_DOWN and _play_height(t, jumps) == 0:
            jumps.append(t)
    out.write('\x1b[?25l')
    try:
        while True:
            t = time.time() - t0
            s = t * _PLAY_SPEED
            for line in lines():
                if not line.strip():
                    continue
                step, w = line, _play_word(line)
                if w and flag is None:
                    x = max(s + width + 2, last_x + _PLAY_GAP)
                    last_x = x + len(w['word'])
                    obstacles.append(dict(w, x=x, seen=False))
            if flag is None and over():
                flag = max(s + width - 6, last_x + 10)
            if fd is not None:
                while select.select([fd], [], [], 0)[0]:
                    k = os.read(fd, 8)
                    if not k:
                        break
                    if k in (b' ', b'\x1b[A', b'w', b'k'):
                        jump(t)
            y = 0 if t - hit_at < _PLAY_DOWN else _play_height(t, jumps)
            for o in obstacles:
                a = o['x'] - s
                if auto and not o['seen'] and a + len(o['word']) / 2 - (_PLAY_AT + 1.5) <= _PLAY_SPEED * _PLAY_JUMP / 2:
                    jump(t)
                if not o['seen'] and a < _PLAY_AT + 2 and a + len(o['word']) > _PLAY_AT + 1 and y < .9:
                    o['seen'], o['hit'], hits, streak = True, True, hits + 1, 0
                    if t - hit_at >= _PLAY_DOWN:
                        hit_at = t
                if not o['seen'] and a + len(o['word']) <= _PLAY_AT:
                    o['seen'] = True
                    jumped, streak = jumped + 1, streak + 1
                    best = max(best, streak)
            if flag is not None and flag - s <= _PLAY_AT + 4 and end_t is None:
                end_t = t
            clean, u = end_t is not None and hits == 0 and len(obstacles) > 0, 0 if end_t is None else (t - end_t) / .45
            hop = 4 * 1.6 * (u % 1) * (1 - u % 1) if clean and u < 2 else 0
            rows = play(t if end_t is None else end_t, obstacles, jumps, flag, width, step, name, jumped, len(obstacles), t - hit_at, end_t is not None, color, streak, clean, hop)
            out.write(('\x1b[{}A'.format(drawn) if drawn else '') + '\n'.join('\r\x1b[2K' + l for l in rows) + '\n')
            out.flush()
            drawn = len(rows)
            if end_t is not None and t - end_t > (1.3 if clean else .7):
                return {'jumped': jumped, 'warnings': len(obstacles), 'streak': best, 'clean': clean}
            time.sleep(.033)
    finally:
        out.write(('\x1b[{}A'.format(drawn) if drawn else '') + '\r\x1b[J\x1b[?25h')
        out.flush()
        if saved is not None:
            import termios
            termios.tcsetattr(fd, termios.TCSADRAIN, saved)


def play_run(cmd, out=None, show=None, auto=False):
    """Runs the command with the game on the screen until it ends. Gives back {'code', 'seconds', 'output', 'jumped', 'warnings', 'streak', 'clean'}."""
    import shutil
    out, show = out or sys.stderr, show or sys.stdout
    argv = [cmd] if isinstance(cmd, str) else list(cmd)
    name, tty, t0 = ' '.join(argv), out.isatty(), time.time()
    color, width = tty and not os.environ.get('NO_COLOR'), min(42, (shutil.get_terminal_size().columns or 80) - 1)
    try:
        child = subprocess.Popen(argv if len(argv) > 1 else argv[0], shell=len(argv) == 1, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except OSError as e:
        out.write(_play_summary(name, 0, 127, None, color) + '\n')
        show.write('cli-kit play: could not run {}: {}\n'.format(argv[0], e))
        return {'code': 127, 'seconds': 0, 'output': '', 'jumped': 0, 'warnings': 0}
    chunks, fresh, lock = [], [], threading.Lock()

    def read():
        for raw in iter(child.stdout.readline, b''):
            chunks.append(raw)
            with lock:
                fresh.append(raw.decode('utf-8', 'replace').rstrip('\r\n'))

    def lines():
        with lock:
            got = fresh[:]
            del fresh[:]
        return got
    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    result, code, ended = None, None, []

    def over():
        if child.poll() is None:
            return False
        if not ended:
            ended.append(time.time())
        return True
    try:
        if tty:
            result = _play_game(out, name, auto or not sys.stdin.isatty(), width, color, lines, over)
        code = child.wait()
    except KeyboardInterrupt:
        child.kill()
        child.wait()
        code = 130
    seconds = (ended[0] if ended else time.time()) - t0
    reader.join(2)
    output = b''.join(chunks).decode('utf-8', 'replace')
    out.write(_play_summary(name, seconds, code, result, color) + '\n')
    out.flush()
    if output:
        show.write(output if output.endswith('\n') else output + '\n')
        show.flush()
    return {'code': code, 'seconds': seconds, 'output': output, 'jumped': result['jumped'] if result else 0, 'warnings': result['warnings'] if result else 0, 'streak': result['streak'] if result else 0, 'clean': bool(result and result['clean'])}


def _play(args):
    import shutil
    auto = args[:1] == ['--auto']
    args = args[1:] if auto else args
    args = args[1:] if args[:1] == ['--'] else args
    if args:
        return play_run(args, auto=auto)['code']
    out = sys.stdout
    if not out.isatty():
        print('\n'.join(play(2, [{'x': 70, 'word': 'warn'}], name='npm run build', step='compiling', color=False)))
        return 0
    color, t0, sent = not os.environ.get('NO_COLOR'), time.time(), [0]

    def lines():
        got = []
        while sent[0] < len(_PLAY_SAMPLE) and time.time() - t0 >= _PLAY_SAMPLE[sent[0]][0]:
            got.append(_PLAY_SAMPLE[sent[0]][1])
            sent[0] += 1
        return got
    try:
        result = _play_game(out, 'npm run build', auto or not sys.stdin.isatty(), min(42, (shutil.get_terminal_size().columns or 80) - 1), color, lines, lambda: sent[0] >= len(_PLAY_SAMPLE))
    except KeyboardInterrupt:
        return 130
    print(_play_summary('npm run build', 12, 0, result, color))
    return 0


# ---------------------------------------------------------------------------
# rm -rf with a fuse, and without the danger. A fuse burns back along every line of the folder, then it goes:
# to the Trash, never deleted, so you can put it back.
# What keeps it safe:
#   1. Nothing is deleted. The folder is moved to the Trash in one step, and only after the fuse has burned all the way.
#   2. Control-C at any moment before that puts the fuse out, and nothing has been touched.
#   3. It only takes things inside the folder you are in. Never that folder itself, never your home folder, never a link,
#      never .git, never a folder that is a project of its own, and it will not run from your home folder or the top of the disk.
#   4. It asks first and shows the size. If nobody can answer (a script), it stops unless --yes is given.

_BURN_W, _BURN_PER, _BURN_START, _BURN_BOOM, _BURN_SPARK = 40, .3, .5, 1.3, ['*', '+', 'x']
_BURN_DEMO = [{'name': n, 'bytes': mb * 1000000} for n, mb in (('next', 142), ('swc', 96), ('typescript', 68), ('sharp', 52), ('date-fns', 38), ('tailwindcss', 31), ('esbuild', 29), ('zod', 14), ('eslint', 11), ('webpack', 9), ('react-dom', 7), ('and 5 more', 12))]


def _burn_size(n):
    return '{:.1f} GB'.format(n / 1e9) if n >= 1e9 else '{} MB'.format(_round(n / 1e6)) if n >= 1e6 else '{} KB'.format(_round(n / 1e3)) if n >= 1e3 else '{} B'.format(n)


def burn_check(target, cwd=None):
    """Is it safe to take this? Gives {'ok', 'why', 'path'}. It only reads."""
    def no(why):
        return {'ok': False, 'why': why, 'path': None}
    try:
        here = os.path.realpath(cwd or os.getcwd())
        os.lstat(here)
    except OSError:
        return no('cannot read the folder you are in')
    home = os.path.realpath(os.path.expanduser('~'))
    if here == home or here == os.path.abspath(os.sep) or os.path.dirname(here) == here:
        return no('go into a project folder first: this will not run from your home folder or the top of the disk')
    full = target if os.path.isabs(target) else os.path.join(here, target)
    try:
        st = os.lstat(full)
    except OSError:
        return no('there is nothing called {} here'.format(target))
    import stat
    if stat.S_ISLNK(st.st_mode):
        return no('{} is a link to somewhere else, so it is left alone'.format(target))
    real = os.path.realpath(full)
    if real == here:
        return no('that is the folder you are in')
    if not real.startswith(here + os.sep):
        return no('{} is outside the folder you are in'.format(target))
    if real == home or home.startswith(real + os.sep):
        return no('that holds your home folder')
    if '.git' in real.split(os.sep):
        return no('.git is the history of the project, so it is left alone')
    if stat.S_ISDIR(st.st_mode) and os.path.exists(os.path.join(real, '.git')):
        return no('{} is a project of its own (it has its own history), so it is left alone'.format(target))
    return {'ok': True, 'why': '', 'path': real}


def _burn_weigh(p):
    """How big it is, without following links: (bytes, items)."""
    import stat
    size, items, todo = 0, 0, [p]
    while todo:
        q = todo.pop()
        try:
            st = os.lstat(q)
        except OSError:
            continue
        items += 1
        size += st.st_size
        if stat.S_ISDIR(st.st_mode):
            try:
                todo.extend(os.path.join(q, n) for n in os.listdir(q))
            except OSError:
                pass
    return size, items - 1


def _burn_rows(p, most=12):
    try:
        names = os.listdir(p) if os.path.isdir(p) and not os.path.islink(p) else []
    except OSError:
        names = []
    rows = sorted(({'name': n, 'bytes': _burn_weigh(os.path.join(p, n))[0]} for n in names), key=lambda r: -r['bytes'])
    if len(rows) <= most:
        return rows
    rest = rows[most - 1:]
    return rows[:most - 1] + [{'name': 'and {:,} more'.format(len(rest)), 'bytes': sum(r['bytes'] for r in rest)}]


def _burn_line(r, last):
    W, sz, name = _BURN_W, _burn_size(r['bytes']), r['name']
    if len(name) > W - 8 - len(sz):
        name = name[:W - 9 - len(sz)] + '…'
    return ('╰─ ' if last else '├─ ') + name + ' ' + '─' * max(1, W - 5 - len(name) - len(sz)) + ' ' + sz


def burn(rows=(), name='node_modules', t=-1, color=True):
    """The picture as lines of text. rows = [{'name', 'bytes'}], t = seconds since the fuse was lit (below zero: not lit yet)."""
    W, rows = _BURN_W, list(rows)
    n = len(rows)
    end, total, k = _BURN_START + n * _BURN_PER, sum(r['bytes'] for r in rows), (t - _BURN_START) / _BURN_PER
    cur, f = math.floor(k), int(math.floor(max(0, t) * 30))

    def c(s, code):
        return '\x1b[{}m{}\x1b[0m'.format(code, s) if color and s.strip() else s

    def dim(s):
        return c(s, 2)
    if t >= end:
        b, H = t - end, n + 2
        grid = [[' '] * (W + 1) for _ in range(H)]
        if b < _BURN_BOOM - .2:
            for i in range(70):
                a, v = _hash(i, 1) * math.pi * 2, .3 + _hash(i, 2) * .7
                d = v * (1 - math.exp(-b * 4.2))
                x, y = _round(W / 2 + math.cos(a) * d * 22), _round(H / 2 + math.sin(a) * d * H * .55)
                if 0 <= x <= W and 0 <= y < H and _hash(i, 3) >= b * .9 - .1:
                    grid[y][x] = '█' if b < .16 else '●' if b < .36 else '*' if b < .66 else '·'
        if .35 < b < _BURN_BOOM:
            for i, ch in enumerate('* boom *'):
                grid[H // 2][W // 2 - 4 + i] = ch
        out = []
        for y, row in enumerate(grid):
            s = ''.join(row).rstrip()
            out.append(s if y == H // 2 and b > .35 else c(s, 33 if b < .36 else 31))
        return out
    out, freed = [name + '/'], 0
    for i in range(n):
        o = n - 1 - i                       # the order it burns in: the bottom row first
        if t >= _BURN_START and o < cur:
            freed += rows[i]['bytes']
            age = k - o - 1
            ash = ''.join(('·' if age < 1 else '.') if age < 2.4 and _hash(x, i * 3 + (f >> 2)) > .86 + age * .05 else ' ' for x in range(W))
            out.append(dim(ash.rstrip()))
            continue
        s, back = _burn_line(rows[i], i == n - 1), o % 2 == 0
        u = k - o if o == cur and t >= _BURN_START else 0
        head, tail = int(math.floor(u * W)), s[3:]
        name_end = 3 + next((j for j in range(len(tail)) if tail[j] == ' ' and tail[j + 1:j + 2] == '─'), -1)
        if u > 0:
            freed += _round(rows[i]['bytes'] * u)
        text = ''
        for x, ch in enumerate(s):
            q = W - 1 - x if back else x
            if u > 0 and q < head:
                far = head - q
                text += c('•', 33) if far < 3 and _hash(far, f) > .35 else c('·', 31) if far < 5 and _hash(far, f) > .35 else ' '
            elif u > 0 and q == head:
                text += c(_BURN_SPARK[(f >> 1) % 3], '1;33')
            else:
                text += dim(ch) if ch in '─├╰' else ch if 3 <= x < name_end else dim(ch)
        out.append(text)
    out.append('')
    out.append((_burn_size(freed) if t >= _BURN_START else _burn_size(total)) + dim(' burned' if t >= _BURN_START else ' in {}'.format(name)))
    return out


def _burn_note():
    return os.path.join(os.environ.get('XDG_STATE_HOME') or os.path.join(os.path.expanduser('~'), '.local', 'state'), 'cli-kit-burn')


def _burn_trash(real):
    """Moves it to the Trash and gives back where it went. It is one rename, so it either moved whole or not at all."""
    base, stamp = os.path.basename(real), time.strftime('%H.%M.%S')

    def into(folder):
        os.makedirs(folder, exist_ok=True)
        to = os.path.join(folder, base)
        if os.path.lexists(to):
            to = os.path.join(folder, '{} {}'.format(base, stamp))
        os.rename(real, to)
        return to
    if sys.platform == 'darwin':
        vol = os.sep.join(real.split(os.sep)[:3]) if real.startswith('/Volumes/') else None
        for folder in [f for f in (vol and os.path.join(vol, '.Trashes', str(os.getuid())), os.path.join(os.path.expanduser('~'), '.Trash')) if f]:
            try:
                return into(folder)
            except OSError:
                pass
        raise OSError('could not reach the Trash')
    if sys.platform.startswith('win'):
        raise OSError('not on Windows yet')
    root = os.path.join(os.environ.get('XDG_DATA_HOME') or os.path.join(os.path.expanduser('~'), '.local', 'share'), 'Trash')
    to = into(os.path.join(root, 'files'))
    try:
        from urllib.parse import quote
        os.makedirs(os.path.join(root, 'info'), exist_ok=True)
        with open(os.path.join(root, 'info', os.path.basename(to) + '.trashinfo'), 'w') as fh:
            fh.write('[Trash Info]\nPath={}\nDeletionDate={}\n'.format(quote(real), time.strftime('%Y-%m-%dT%H:%M:%S')))
    except OSError:
        pass
    return to


def _burn_undo():
    import json
    try:
        with open(_burn_note()) as fh:
            last = json.load(fh)
    except (OSError, ValueError):
        return {'ok': False, 'why': 'nothing to put back'}
    if not os.path.lexists(last['to']):
        return {'ok': False, 'why': '{} is no longer in the Trash'.format(os.path.basename(last['from']))}
    if os.path.lexists(last['from']):
        return {'ok': False, 'why': 'there is a new {} in its place'.format(os.path.basename(last['from']))}
    try:
        os.rename(last['to'], last['from'])
    except OSError as e:
        return {'ok': False, 'why': str(e)}
    for extra in (os.path.join(os.path.dirname(os.path.dirname(last['to'])), 'info', os.path.basename(last['to']) + '.trashinfo'), _burn_note()):
        try:
            os.unlink(extra)
        except OSError:
            pass
    return {'ok': True, 'from': last['from']}


def _burn_fuse(rows, name, out):
    """Plays the fuse. True if it burned all the way, False if Control-C put it out. Gives back (burned, wipe, boom)."""
    color, end, drawn = out.isatty() and not os.environ.get('NO_COLOR'), _BURN_START + len(rows) * _BURN_PER, [0]

    def draw(t):
        lines = burn(rows, name, t, color)
        out.write(('\x1b[{}A'.format(drawn[0]) if drawn[0] else '') + '\r\x1b[J' + '\n'.join(lines) + '\n')
        out.flush()
        drawn[0] = len(lines)

    def wipe():
        out.write(('\x1b[{}A'.format(drawn[0]) if drawn[0] else '') + '\r\x1b[J\x1b[?25h')
        out.flush()

    def light():
        out.write('\x1b[?25l')
        t0 = time.time()
        try:
            while time.time() - t0 < end:
                draw(time.time() - t0)
                time.sleep(.033)
        except KeyboardInterrupt:
            wipe()
            return False
        return True

    def boom():
        t0 = time.time()
        try:
            while time.time() - t0 < _BURN_BOOM:
                draw(end + time.time() - t0)
                time.sleep(.033)
        except KeyboardInterrupt:
            pass
        wipe()
    return draw, wipe, light, boom


# ---------------------------------------------------------------------------
# cli-kit loaders: eighteen loaders built from blocks, dots, lines, and color instead of letters.
# loader(name, progress, width, t, h, text, color) gives one line of text. loader_lines(name, progress, width, rows, steps, t, color)
# gives the tall ones as a list of lines. The same as loaders.js.
_LD_EIGHT, _LD_TRACK, _LD_WHITE, _LD_GREY, _LD_RED = ' ▏▎▍▌▋▊▉█', (58, 58, 60), (255, 255, 255), (110, 110, 112), (255, 69, 58)
_LD_GREEN = (48, 209, 88)
_LD_BIT = ((1, 2, 4, 64), (8, 16, 32, 128))
_LD_SHINE = ((10, 132, 255), (191, 90, 242), (255, 55, 95))
_LD_RING = ((0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (3, 3), (2, 3), (1, 3), (0, 3), (0, 2), (0, 1))
_LD_RUN = {'shine': (6, .10), 'comet': (12, .45), 'shimmer': (4, .70), 'liquid': (6, .55), 'sand': (12, .20), 'scanner': (6, .85),
           'wave': (6, .10), 'dots': (4, .70), 'ring': (6, .50), 'aurora': (12, .20), 'helix': (6, .85), 'equalizer': (12, .45),
           'dominoes': (6, .30), 'cells': (6, .60), 'roller': (12, .05), 'typewriter': (12, .30), 'tide': (12, .55), 'thread': (12, .15)}
LOADERS = {}


def _ld(fn):
    LOADERS[fn.__name__[4:]] = fn
    return fn


def _ld_rnd(x):
    return math.floor(x + .5)


def _ld_io(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def _ld_mixc(a, b, k):
    return tuple(_ld_rnd(v + (b[i] - v) * k) for i, v in enumerate(a))


def _ld_pad(cells, w):
    return (cells + [(' ', None, None)] * w)[:w]


def _ld_fill(w, v, color_at, tip=None):
    """A bar filled to v characters, in eighths."""
    full = math.floor(v + 1e-9)
    rest = math.floor((v - full) * 8 + 1e-9)
    return [('█', color_at(i), _LD_TRACK) if i < full else (_LD_EIGHT[rest], tip or color_at(i), _LD_TRACK) if i == full and rest else (' ', None, _LD_TRACK) for i in range(w)]


@_ld
def _ld_shine(p, w, t, h, text):
    """A color bar, and a band of light that sweeps across what is filled."""
    c = -4 + ((t * .62) % 1) * (w + 8)

    def color_at(i):
        u = (i + .5) / w
        base = _ld_mixc(_LD_SHINE[0], _LD_SHINE[1], u / .55) if u < .55 else _ld_mixc(_LD_SHINE[1], _LD_SHINE[2], (u - .55) / .45)
        return _ld_mixc(base, _LD_WHITE, .6 * math.exp(-((i + .5 - c) ** 2) / 4.5))
    return _ld_fill(w, p * w, color_at)


@_ld
def _ld_comet(p, w, t, h, text):
    """A ring of dots: a head and a short tail go round, and the ring closes when it is done."""
    head, bits = math.floor(t / .9 * 12) % 12, [0, 0]
    for i, (x, y) in enumerate(_LD_RING):
        if p >= 1 or (head - i + 12) % 12 < 4:
            bits[x >> 1] |= _LD_BIT[x & 1][y]
    said = text or ('installed' if p >= 1 else 'installing')
    return _ld_pad([(chr(0x2800 + bits[0]), None, None), (chr(0x2800 + bits[1]), None, None), (' ', None, None)] + [(ch, None if p >= 1 else (190, 190, 192), None) for ch in said], w)


@_ld
def _ld_shimmer(p, w, t, h, text):
    """The words are the loader: a light passes through the letters."""
    s = text or 'Downloading update'
    c = -5 + ((t / 1.6) % 1) * (len(s) + 10)
    cells = []
    for i, ch in enumerate(s):
        v = .36 + .64 * math.exp(-((i - c) ** 2) / 9)
        if p >= 1:
            v = v + (1 - v) * _ld_io(h * 4)
        g = _ld_rnd(255 * v)
        cells.append((ch, (g, g, g), None))
    return _ld_pad(cells, w)


@_ld
def _ld_liquid(p, w, t, h, text):
    """A tube that fills: the front sloshes, and settles as it gets there."""
    slosh = .7 * math.sin(t * 7) * min(1, p * 8) * (1 - p) ** .6
    v = max(0, min(w, p * w + slosh))
    full = math.floor(v + 1e-9)
    return _ld_fill(w, v, lambda i: (143, 219, 247) if i == full - 1 and p < 1 else (42, 168, 224), (201, 238, 251))


@_ld
def _ld_sand(p, w, t, h, text):
    """Grains fall in from the right and pile up into the bar."""
    cols = w * 2
    total = cols * 4
    n = math.floor(p * total + 1e-9)
    piled, flying = [0] * w, [0] * w
    for j in range(n):
        c = j >> 2
        piled[c >> 1] |= _LD_BIT[c & 1][3 - (j & 3)]
    for m in range(3):
        j = n + m
        if j >= total:
            break
        u, c = (t * 1.8 + m / 3) % 1, j >> 2
        start = min(cols - 1, c + 16)
        x = _ld_rnd(start + (c - start) * u)
        y = _ld_rnd((3 - (j & 3)) * (u * u))
        flying[x >> 1] |= _LD_BIT[x & 1][y]
    return [(chr(0x2800 + (b | flying[i])), None, None) if b else (chr(0x2800 + (flying[i] | 192)), (170, 170, 172), None) if flying[i] else (chr(0x2800 + 192), _LD_GREY, None) for i, b in enumerate(piled)]


@_ld
def _ld_scanner(p, w, t, h, text):
    """A light runs back and forth, its trail shrinks away behind it, and the line under it fills."""
    done, ph = _ld_rnd(p * w), (t / 1.5) % 1
    u, way = (ph * 2, 1) if ph < .5 else (2 - ph * 2, -1)
    x, off, cells = _ld_rnd(_ld_io(u) * (w - 2)), p >= 1 and h > .5, []
    for i in range(w):
        behind = x - i if way > 0 else i - (x + 1)
        lit = not off and i in (x, x + 1)
        trail = not off and not lit and 0 < behind <= 6
        cells.append(('█', _LD_RED, None) if lit else ('▁▂▃▄▅▆▇'[7 - behind], tuple(_ld_rnd(v * (1 - behind / 9)) for v in _LD_RED), None) if trail else ('▁', None if i < done else _LD_GREY, None))
    return cells


@_ld
def _ld_wave(p, w, t, h, text):
    """One thin wave in dots: calm ahead, bright behind, and it lies flat when it is done."""
    front = p * w * 2 + (6 if p >= 1 else 0)
    flat = 1 - _ld_io(h * 2.2) if p >= 1 else 1
    bits = [0] * w
    for i in range(w * 2):
        k = _ld_io((front - i) / 5)
        bits[i >> 1] |= _LD_BIT[i & 1][max(0, min(3, _ld_rnd(1.5 + math.sin(i * .42 - t * 4.2) * 1.5 * k * flat)))]
    return [(chr(0x2800 + b), None if i * 2 + 1 < front else _LD_GREY, None) for i, b in enumerate(bits)]


@_ld
def _ld_dots(p, w, t, h, text):
    """Five dots that swell and shrink, one after the other."""
    cells = []
    for i in range(5):
        s = 1 if p >= 1 else .5 + .5 * math.sin(t * 5.2 - i * .9)
        g = _ld_rnd(90 + 165 * s)
        cells += [('·•●'[min(2, math.floor(s * 3))], None if p >= 1 else (g, g, g), None), (' ', None, None)]
    said = text or ('synced' if p >= 1 else 'syncing')
    return _ld_pad(cells + [(ch, None if p >= 1 else (190, 190, 192), None) for ch in said], w)


@_ld
def _ld_ring(p, w, t, h, text):
    """A circle that draws itself clockwise, and turns green when it closes."""
    n, bits, c = 12 if p >= 1 else math.floor(p * 12 + 1e-9), [0, 0], _LD_GREEN if p >= 1 else None
    for i, (x, y) in enumerate(_LD_RING):
        if i < n:
            bits[x >> 1] |= _LD_BIT[x & 1][y]
    said = text or ('uploaded' if p >= 1 else 'uploading')
    return _ld_pad([(chr(0x2800 + bits[0]), c, None), (chr(0x2800 + bits[1]), c, None), (' ', None, None)] + [(ch, None if p >= 1 else (190, 190, 192), None) for ch in said], w)


@_ld
def _ld_aurora(p, w, t, h, text):
    """Slow bands of green and violet drift across the bar as it fills."""
    def color_at(i):
        u = (i + .5) / w
        a, b = .5 + .5 * math.sin(u * 7 - t * .9), .5 + .5 * math.sin(u * 11 + t * .6 + 1.7)
        return _ld_mixc(_ld_mixc(_LD_GREEN, (64, 200, 224), b), (175, 82, 222), a * a)
    return _ld_fill(w, p * w, color_at)


@_ld
def _ld_helix(p, w, t, h, text):
    """Two strands of dots, and the twist travels along as it loads."""
    front, bits = p * w * 2 + (6 if p >= 1 else 0), [0] * w
    for i in range(w * 2):
        s = math.sin(i * .5 - t * 3.4) * 1.5 * _ld_io((front - i) / 5)
        bits[i >> 1] |= _LD_BIT[i & 1][max(0, min(3, _ld_rnd(1.5 + s)))] | _LD_BIT[i & 1][max(0, min(3, _ld_rnd(1.5 - s)))]
    return [(chr(0x2800 + b), _LD_GREY if i * 2 + 1 >= front else None if math.cos(i - t * 3.4) > 0 else (100, 210, 255), None) for i, b in enumerate(bits)]


@_ld
def _ld_equalizer(p, w, t, h, text):
    """Thin bars that bounce, and each one settles as its part finishes."""
    n, cells = -(-w // 2), []
    for k in range(n):
        q = max(0, min(1, p * n - k))
        b = abs(math.sin(t * (3.1 + (k * 7 % 5) * .45) + k * 1.9)) * (.55 + .45 * math.sin(t * 1.3 + k))
        lvl = 3 if q >= 1 else max(1, min(8, _ld_rnd(1 + 7 * b)))
        cells += [('▁▂▃▄▅▆▇█'[lvl - 1], _LD_GREEN if q >= 1 else (200, 200, 202), None), (' ', None, None)]
    return _ld_pad(cells, w)


def _ld_code(c, ground, color):
    if color == 256:
        return '\x1b[{};5;{}m'.format(48 if ground else 38, 16 + 36 * ((c[0] * 5 + 127) // 255) + 6 * ((c[1] * 5 + 127) // 255) + (c[2] * 5 + 127) // 255)
    return '\x1b[{};2;{};{};{}m'.format(48 if ground else 38, c[0], c[1], c[2])


def _ld_paint(cells, color):
    if not color:
        return ''.join('░' if ch == ' ' and bg is _LD_TRACK else ch for ch, fg, bg in cells)
    out, f, b = '', '', ''
    for ch, fg, bg in cells:
        nf, nb = _ld_code(fg, 0, color) if fg else '', _ld_code(bg, 1, color) if bg else ''
        if nf != f:
            out += nf or '\x1b[39m'
            f = nf
        if nb != b:
            out += nb or '\x1b[49m'
            b = nb
        out += ch
    return out + ('\x1b[39m' if f else '') + ('\x1b[49m' if b else '')


def loader(name, progress=0, width=26, t=None, h=0, text='', color=True, tasks=12, failed=None, cells=5):
    """One loader as a line of text: shine, comet, shimmer, liquid, sand, scanner, wave, dots, ring, aurora, helix, equalizer,
    dominoes, cells, or roller.

    t is seconds, for the parts that move by themselves. h is 0 to 1, how long it has been finished.
    color is True for full color, 256 for older terminals, False for none.
    tasks is how many dominoes stand in the row, and failed is the number of the task that failed, counting from 0.
    cells is how many battery cells."""
    if name not in LOADERS:
        raise ValueError('No loader called "{}". Try one of these: {}'.format(name, ', '.join(LOADERS)))
    more = ({'tasks': tasks, 'failed': failed, 'cells': cells},) if name in _LD_MORE else ()
    return _ld_paint(LOADERS[name](max(0, min(1, progress)), max(4, int(width)), time.time() % 3600 if t is None else t, max(0, min(1, h)), text, *more), color)


# a domino standing, two shapes on the way over, nearly down, and lying flat: each is two characters
_LD_TILT = ('▌ ', '▞ ', '▄▀', '▂▄', '▂▂')
_LD_STAND, _LD_CHARGE, _LD_PAINT, _LD_INK, _LD_BACK = (170, 170, 172), (126, 226, 156), (94, 92, 230), (174, 174, 178), 1 / 12
_LD_SEA, _LD_DEEP, _LD_SURF, _LD_THREAD = (10, 132, 255), (0, 84, 204), (140, 200, 255), (255, 159, 10)
_LD_STEPS = ('Fetch packages', 'Compile', 'Bundle', 'Upload')
_LD_MORE = ('dominoes', 'cells', 'roller')
LINE_LOADERS = {}


def _ll(fn):
    LINE_LOADERS[fn.__name__[4:]] = fn
    return fn


@_ld
def _ld_dominoes(p, w, t, h, text, o):
    """One domino per task: each tips into the next and ends lying down. One takes 1.6 tasks to fall, so the next is hit while it is still on its way.

    A task that failed stays standing, in red with a cross beside it, and the ones after it are never touched."""
    n, failed = max(1, min(w >> 1, int(o['tasks']))), o['failed']
    bad = isinstance(failed, (int, float)) and not isinstance(failed, bool) and failed == math.floor(failed) and 0 <= failed < n
    m = int(failed) if bad else n
    u = min(1, p * n / m) * (m + .6) if m else 0

    def lean(k):
        q = (u - k) / 1.6 + 1e-9
        return 4 if q >= 1 else 3 if q >= .68 else 2 if q >= .38 else 1 if q >= .1 else 0
    cells = []
    for k in range(n):
        s = lean(k) if k < m else 0
        hit = bad and k == m and (not m or lean(m - 1) >= 2)
        c = _LD_RED if hit else _LD_GREEN if s == 4 else _LD_WHITE if s else _LD_STAND
        cells += [(_LD_TILT[s][0], c, None), ('×' if hit else _LD_TILT[s][1], c, None)]
    return _ld_pad(cells, w)


@_ld
def _ld_cells(p, w, t, h, text, o):
    """Battery cells that charge one at a time: a light crosses the one that has just filled, and the last one glows when all are full."""
    n = max(1, min(w >> 1, int(o['cells'])))
    cw, v, out = max(1, (w - n) // n), p * n, []
    for k in range(n):
        q, flash, g = max(0, min(1, v - k)), max(0, min(1, 1 - (v - k - 1) / .2)), -1 + ((t / .25) % 1) * (cw + 2)
        glow = _ld_mixc(_LD_GREEN, _LD_WHITE, .4 * (.5 + .5 * math.sin(t * 5)) * (1 - _ld_io(h)))
        if q < 1:
            out += _ld_fill(cw, q * cw, lambda i: _LD_CHARGE, (206, 246, 218))
        elif k == n - 1:
            out += _ld_fill(cw, cw, lambda i: glow)
        else:
            out += _ld_fill(cw, cw, lambda i: _ld_mixc(_LD_GREEN, _LD_WHITE, flash * (.3 + .5 * math.exp(-((i + .5 - g) ** 2) / 1.5))))
        out.append((' ', None, None) if k < n - 1 else ('▍', _LD_GREEN if p >= 1 else _LD_GREY, None))
    return _ld_pad(out, w)


@_ld
def _ld_roller(p, w, t, h, text, o):
    """A paint roller goes back and forth over what is painted, the paint behind it is still wet, and it parks at the far end."""
    full, cells = math.floor(p * w + 1e-9), _ld_fill(w, p * w, lambda i: _LD_PAINT, (170, 168, 255))
    ph, park = (t / 1.4) % 1, _ld_io((p - .9) / .1)
    sweep = _ld_io(ph * 2 if ph < .5 else 2 - ph * 2)
    x = _ld_rnd(min(w - 2, full) * (sweep + (1 - sweep) * park))
    for d in (1, 2, 3):
        i = x - d if ph < .5 else x + 1 + d
        if 0 <= i < full:
            cells[i] = ('█', _ld_mixc(_LD_PAINT, _LD_WHITE, .36 * (1 - park) * (4 - d) / 3), _LD_TRACK)
    for j in (0, 1):
        cells[x + j] = ('▐▌'[j], _LD_WHITE, _LD_PAINT if x + j < full else _LD_TRACK)
    return cells


@_ll
def _ll_typewriter(p, w, rows, steps, t):
    """A typewriter: the carriage types a line for the step, a tick and the step's name take its place, and the carriage goes back to the left one line down.

    Going back takes the first twelfth of the next step."""
    w, n = max(8, int(w)), len(steps)
    v = p * n
    k = min(n, math.floor(v + 1e-9))
    q = max(0, min(1, v - k))
    back = k > 0 and q < _LD_BACK
    x = _ld_rnd((w - 2) * (1 - _ld_io(q / _LD_BACK))) if back else min(w - 2, math.floor(((q - _LD_BACK) / (1 - _LD_BACK) if k else q) * (w - 1) + 1e-9))
    lines = []
    for i, s in enumerate(steps):
        if i < k:
            lines.append(_ld_pad([('✔', _LD_GREEN, None), (' ', None, None)] + [(ch, None, None) for ch in s], w))
        elif i > k:
            lines.append(_ld_pad([], w))
        else:
            lines.append([('█', _LD_WHITE, _LD_TRACK) if c in (x, x + 1) else ('▄', _LD_INK, _LD_TRACK) if not back and c < x else (' ', None, _LD_TRACK) for c in range(w)])
    return lines


@_ll
def _ll_tide(p, w, rows, steps, t):
    """Water rises in dots with a wave on top, and the percent floats on it like a buoy."""
    w, rows = max(6, int(w)), max(1, int(rows))
    high, level = rows * 4, p * rows * 4
    amp = min(1, level, high - level)
    top = [max(0, min(high, _ld_rnd(level + amp * math.sin(x * .33 - t * 2.6)))) for x in range(w * 2)]
    label, start = ' ' + (str(math.floor(p * 100 + 1e-9)) + '%').rjust(4) + ' ', (w - 6) >> 1
    afloat = rows - 1 - min(rows - 1, math.floor(max(0, level - 1e-9) / 4))
    lines = []
    for r in range(rows):
        base, line = (rows - 1 - r) * 4, []
        for c in range(w):
            if r == afloat and start <= c < start + 6:
                line.append((label[c - start], None, None))
                continue
            bits = 0
            for s in (0, 1):
                for y in range(4):
                    if base + 3 - y < top[c * 2 + s]:
                        bits |= _LD_BIT[s][y]
            if not bits:
                line.append((' ', None, None))
            else:
                line.append((chr(0x2800 + bits), _LD_SURF if max(top[c * 2], top[c * 2 + 1]) <= base + 4 else _ld_mixc(_LD_DEEP, _LD_SEA, (rows - 1 - r) / (rows - 1) if rows > 1 else 1), None))
        lines.append(line)
    return lines


@_ll
def _ll_thread(p, w, rows, steps, t):
    """One thread ties the list: it runs through each finished step, turns at the end of the line, and comes back through the next."""
    names = [list(s)[:36] for s in steps]
    n, w = len(names), max(len(s) for s in names) + 7
    v = p * n
    k = min(n, math.floor(v + 1e-9))
    f = math.floor(max(0, min(1, v - k)) * w + 1e-9)
    tip = _ld_mixc(_LD_THREAD, _LD_WHITE, .5 + .5 * math.sin(t * 6))
    lines = []
    for i, s in enumerate(names):
        right, last, line = i % 2 == 0, i == n - 1, []
        for c in range(w):
            j, end = c if right else w - 1 - c, c in (0, w - 1)
            if not end:
                g = '─'
            elif right:
                g = ('╴' if last else '╮') if c else '╰' if i else '╶'
            else:
                g = '╯' if c else '╶' if last else '╭'
            if 3 <= c < 3 + len(s):
                line.append((s[c - 3], None if i < k or (i == k and j <= f) else (160, 160, 162) if i == k else _LD_GREY, None))
            elif c == 2 or c == 3 + len(s) or i > k or (i == k and j > f):
                line.append((' ', None, None))
            elif i == k and j == f:
                line.append((g if end else '╼' if right else '╾', tip, None))
            else:
                line.append((g, _LD_THREAD, None))
        lines.append(line)
    return lines


def loader_lines(name, progress=0, width=30, rows=5, steps=None, t=None, color=True):
    """One of the tall loaders as a list of lines, ready to print one under the other: typewriter, tide, or thread.

    The list is always the same length. steps is the names of the steps, for typewriter and thread. rows is how many lines of water, for tide.
    t is seconds, for the parts that move by themselves. color is True for full color, 256 for older terminals, False for none."""
    if name not in LINE_LOADERS:
        raise ValueError('No tall loader called "{}". Try one of these: {}'.format(name, ', '.join(LINE_LOADERS)))
    steps = [str(s) for s in steps] if steps else list(_LD_STEPS)
    return [_ld_paint(cells, color) for cells in LINE_LOADERS[name](max(0, min(1, progress)), width, rows, steps, time.time() % 3600 if t is None else t)]


def _ld_row(n, t, color):
    """A loader with its name in front: one line with the percent after it, or a few lines for the tall ones."""
    secs, off = _LD_RUN[n]
    u = (t / secs + off) % 1
    p, h = min(1, u / .86), max(0, (u - .86) / .14)
    if n in LINE_LOADERS:
        return [(' ' * 12 if i else n.ljust(12)) + s for i, s in enumerate(loader_lines(n, p, t=u * secs, color=color))]
    return ['{}{}  {}'.format(n.ljust(12), loader(n, p, t=u * secs, h=h, color=color), (str(math.floor(p * 100 + 1e-9)) + '%').rjust(4))]


def _loaders(args):
    out = sys.stdout
    pick = next((a for a in args if not a.startswith('-')), None)
    if pick and pick not in _LD_RUN:
        print('No loader called "{}". Try one of these: {}'.format(pick, ', '.join(_LD_RUN)))
        return 1
    if not out.isatty():
        print('\n'.join(s for n in ([pick] if pick else _LD_RUN) for s in _ld_row(n, 3, False)))
        return 0
    # the tall ones join the page only when the window has room for them: a page longer than the window cannot be drawn over
    room = os.get_terminal_size().lines
    names = [pick] if pick else list(_LD_RUN) if sum(len(_ld_row(n, 0, False)) for n in _LD_RUN) < room else list(LOADERS)
    high = sum(len(_ld_row(n, 0, False)) for n in names)
    color = False if os.environ.get('NO_COLOR') else True if re.search('truecolor|24bit', os.environ.get('COLORTERM', ''), re.I) else 256
    t0, up, stop = time.time(), 0, []
    before = signal.signal(signal.SIGINT, lambda *_: stop.append(1))
    out.write('\x1b[?25l\n')
    try:
        while True:
            last, t, lines = bool(stop), time.time() - t0, []
            roomy = room > high + len(names)
            for i, n in enumerate(names):
                if i and roomy:
                    lines.append('')
                lines += _ld_row(n, t, color)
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
    return 0


# ---------------------------------------------------------------------------
# cli-kit controls: ten controls drawn as text. The same as controls.js.
# Each one takes what it should show and gives back text. They draw; your code decides what the keys do.
_CT_WHITE, _CT_GREY, _CT_TRACK, _CT_KEY, _CT_BLUE, _CT_GREEN = (255, 255, 255), (110, 110, 112), (58, 58, 60), (72, 72, 74), (10, 132, 255), (48, 209, 88)
_CT_TONE = {'blue': (_CT_BLUE, (8, 88, 176)), 'green': (_CT_GREEN, (30, 142, 62)), 'grey': ((90, 90, 94), (58, 58, 61))}
_CT_CHIP = ((255, 69, 58), _CT_BLUE, (191, 90, 242), (255, 159, 10), _CT_GREEN, (100, 210, 255))


def _ct_hue(u):
    h = max(0, min(1, u)) * 300

    def f(n):
        k = (n + h / 60) % 6
        return _ld_rnd(255 * (1 - max(0, min(k, 4 - k, 1))))
    return (f(5), f(3), f(1))


def _ct_hex(c):
    return '#' + ''.join('{:02X}'.format(v) for v in c)


_CT_SOFT, _CT_DARK, _CT_BAND, _CT_DULL, _CT_OFF, _CT_QUIET = (170, 170, 172), (40, 40, 42), (44, 44, 46), (150, 150, 154), (84, 84, 88), (142, 142, 147)
_CT_SHADE = (_CT_WHITE, (152, 152, 157), (99, 99, 102), (68, 68, 70))
_CT_RING, _CT_DIAL = ('⡴⠋⠙⢦', '⠳⣄⣠⠞'), (None, (84, 84, 88), (128, 128, 132), _CT_BLUE, _CT_WHITE)
_CT_GAP = .13   # how far a search row's fade trails the row above it, so rows close up one at a time


def _ct_clamp(x, a=0, b=1):
    return max(a, min(b, x))


def _ct_paint(cells, color):
    """Cells are (text, its color, the color behind it, bold); bold may be left off."""
    out, f, b, w = '', '', '', False
    for cell in cells:
        ch, fg, bg, bold = cell[0], cell[1], cell[2], len(cell) > 3 and bool(cell[3])
        nf, nb = _ld_code(fg, 0, color) if fg else '', _ld_code(bg, 1, color) if bg else ''
        if nf != f:
            out += nf or '\x1b[39m'
            f = nf
        if nb != b:
            out += nb or '\x1b[49m'
            b = nb
        if bold != w:
            w = bold
            out += '\x1b[1m' if w else '\x1b[22m'
        out += ch
    return out + ('\x1b[39m' if f else '') + ('\x1b[49m' if b else '') + ('\x1b[22m' if w else '')


def _ct_num(x):
    """A number as JavaScript writes it: 20.0 reads 20."""
    if isinstance(x, float) and x == math.floor(x) and abs(x) < 1e15:
        return str(int(x))
    return str(x)


def _ct_cut(s, n):
    n = max(1, n)
    return s[:n - 1] + '…' if len(s) > n else s


def _ct_mixc(a, b, k):
    k = _ct_clamp(k)
    return tuple(_ld_rnd(v + (b[i] - v) * k) for i, v in enumerate(a))


def _ct_shade(d):
    """How bright a wheel row is, by how many rows it sits from the middle."""
    i = min(3, math.floor(d))
    return _ct_mixc(_CT_SHADE[i], _CT_SHADE[min(3, i + 1)], d - i)


def _ct_spring(x, v, to, dt, w, z):
    """A spring toward `to`, worked out in small slices so any dt gives the same motion. Gives (where, speed)."""
    dt = _ct_clamp(dt, 0, .25)
    n = max(1, math.ceil(dt * 240))
    h = dt / n
    for _ in range(n):
        v += (-w * w * (x - to) - 2 * z * w * v) * h
        x += v * h
    return (to, 0) if abs(x - to) < .002 and abs(v) < .05 else (x, v)


def _ct_places(s):
    d = 0
    while d < 6 and abs(s * 10 ** d - _ld_rnd(s * 10 ** d)) > 1e-9:
        d += 1
    return d


def _ct_step_text(value, lowest, unit):
    """A value as text in whole steps, without the stray digits that fractions leave behind."""
    d = max(_ct_places(unit), _ct_places(lowest))
    p = 10 ** d
    n = _ld_rnd(lowest * p) + _ld_rnd((value - lowest) / unit) * _ld_rnd(unit * p)
    a = abs(n)
    whole = a // p
    return ('-' if n < 0 else '') + str(whole) + ('.' + str(a - whole * p).rjust(d, '0') if d else '')


def _ct_range_new(lo, hi, lowest, highest, w, prefix, color, active, smooth, where):
    span = (highest - lowest) or 1
    fa, fb = _ct_clamp(((where[0] if where else lo) - lowest) / span), _ct_clamp(((where[1] if where else hi) - lowest) / span)
    cells = [(prefix + _ct_num(lo) + ' ', _CT_WHITE if active == 'lo' else _CT_SOFT if active else None, None, active == 'lo')]
    if not smooth or not color:
        a, b = _ld_rnd(fa * (w - 1)), _ld_rnd(fb * (w - 1))
        low, high = min(a, b), max(a, b)
        for i in range(w):
            on = (i == a and active == 'lo') or (i == b and active == 'hi')
            cells.append(('◉' if on else '●', _CT_WHITE if on else None, None) if i in (a, b) else ('━', _CT_BLUE, None) if low < i < high else ('─', _CT_GREY, None))
    else:
        # everything in eighths of a character: (where a knob starts, where it ends, its middle)
        total = 8 * w

        def ends(f, wide):
            c = _ld_rnd(4 + f * (total - 8))
            s = _ct_clamp(c - wide // 2, 0, total - wide)
            return (s, s + wide, c)
        A, B = ends(fa, 12 if active == 'lo' else 8), ends(fb, 12 if active == 'hi' else 8)
        low, high = min(A[2], B[2]), max(A[2], B[2])
        ca, cb = _CT_DULL if active == 'hi' else _CT_WHITE, _CT_DULL if active == 'lo' else _CT_WHITE

        def at(p):
            in_a, in_b = A[0] <= p < A[1], B[0] <= p < B[1]
            return (cb if active == 'hi' else ca) if in_a and in_b else ca if in_a else cb if in_b else _CT_BLUE if low <= p < high else _CT_KEY
        # one character shows two colors at most: the left part as a block, the rest as what is behind it
        for i in range(w):
            first, e = at(8 * i), 1
            while e < 8 and at(8 * i + e) == first:
                e += 1
            cells.append((' ', None, first) if e == 8 else (_LD_EIGHT[e], first, at(8 * i + 7)))
    cells.append((' ' + prefix + _ct_num(hi), _CT_WHITE if active == 'hi' else _CT_SOFT if active else None, None, active == 'hi'))
    return _ct_paint(cells, color) if color else ''.join(c[0] for c in cells)


def _ct_stepper_new(n, minus, plus, color, roll, was, rows, digits):
    r = _ct_clamp(roll or 0, -1, 1)
    m, s, to = abs(r), -1 if r < 0 else 1, _ct_num(n)
    was = _ct_num(was) if m and was is not None else to
    wide = max(len(to), len(was), math.floor(digits or 0))
    A, B, tall = was.rjust(wide), to.rjust(wide), math.floor(rows or 1) >= 3
    near, far = (s if m > .5 else 0), (0 if m > .5 else -s)

    def cell(j, a, b):
        if a == b:
            return (' ', 0) if j else (b, 1)
        if not tall:
            return (' ', 0) if j else (a, 2 * m - 1) if m > .5 else (b, 1 - 2 * m)
        return (b, 1 - m) if j == near else (a, m) if j == far else (' ', 0)

    def line(j):
        row, band = [cell(j, a, B[i]) for i, a in enumerate(A)], _CT_BAND if tall else None
        if not color:
            return ('    ' + ''.join(ch if k >= .3 else ' ' for ch, k in row)).rstrip(' ') if j else '[-] ' + ''.join(c[0] for c in row) + ' [+]'
        cells = [(' ', None, None if j else band) if k < .06 else (ch, _CT_WHITE if k >= 1 else _ct_mixc(_CT_DARK, _CT_WHITE, k), None if j else band) for ch, k in row]
        if j:
            while cells and cells[-1][0] == ' ':
                cells.pop()
            return _ct_paint([('    ', None, None)] + cells, color) if cells else ''
        return _ct_paint([(' − ', _CT_WHITE, _CT_GREY if minus else _CT_KEY), (' ', None, band)] + cells + [(' ', None, band), (' + ', _CT_WHITE, _CT_GREY if plus else _CT_KEY)], color)
    return [line(-1), line(0), line(1)] if tall else line(0)


def control_color(v=0, width=16, color=True):
    """A rainbow strip, a knob, a swatch, and the hex code. v is 0 to 1."""
    w = max(4, int(width))
    k, c = _ld_rnd(max(0, min(1, v)) * (w - 1)), _ct_hue(v)
    if not color:
        return '─' * k + '█' + '─' * (w - 1 - k) + '  ' + _ct_hex(c)
    cells = [('█', _CT_WHITE, None) if i == k else ('▄', _ct_hue(i / (w - 1)), None) for i in range(w)]
    return _ld_paint(cells + [('  ', None, None), ('██', c, None), (' ' + _ct_hex(c), None, None)], color)


def control_range(lo=0, hi=100, min=0, max=100, width=18, prefix='', color=True, active=None, smooth=False, at=None):
    """Two knobs, and the part between them lit. active ('lo' or 'hi') rings the knob the keys move and
    brightens its number. smooth draws a solid bar whose knobs move in eighths of a character, and
    at=(lo, hi) says where to draw the knobs when that is not where the numbers are, as while they glide."""
    lowest, highest = min, max
    import builtins
    w = builtins.max(4, int(width))
    if active is not None or smooth or at is not None:
        return _ct_range_new(lo, hi, lowest, highest, w, prefix, color, active, smooth, at)

    def place(x):
        return _ld_rnd(builtins.max(0, builtins.min(1, (x - lowest) / ((highest - lowest) or 1))) * (w - 1))
    a, b = builtins.min(place(lo), place(hi)), builtins.max(place(lo), place(hi))
    cells = [('{}{} '.format(prefix, lo), None, None)]
    cells += [('●', None, None) if i in (a, b) else ('━', _CT_BLUE, None) if a < i < b else ('─', _CT_GREY, None) for i in range(w)]
    cells.append((' {}{}'.format(prefix, hi), None, None))
    return _ld_paint(cells, color) if color else ''.join(c[0] for c in cells)


def control_button(text='OK', tone='blue', pressed=False, color=True):
    """A button. tone is blue, green, or grey."""
    t = _CT_TONE.get(tone, _CT_TONE['blue'])
    if not color:
        return ('[[' if pressed else '[ ') + text + (']]' if pressed else ' ]')
    return _ld_paint([('  ' + text + '  ', _CT_WHITE, t[1] if pressed else t[0])], color)


def control_stepper(n=0, minus=False, plus=False, color=True, roll=None, from_=None, rows=None, digits=None):
    """A number between a minus and a plus key. minus or plus lights that key.
    roll and from_ roll the digits that change like an odometer: roll runs from 1 (from_, just pressed) down
    to 0 (n, at rest), and below zero the digits come down from above. rows=3 gives three lines, so the old
    digit can leave through the line above as the new one arrives from below. digits keeps the number that wide."""
    if roll is not None or rows is not None or digits is not None:
        return _ct_stepper_new(n, minus, plus, color, roll, from_, rows, digits)
    if not color:
        return '[-] {} [+]'.format(n)
    return _ld_paint([(' − ', _CT_WHITE, _CT_GREY if minus else _CT_KEY), (' {} '.format(n), None, None), (' + ', _CT_WHITE, _CT_GREY if plus else _CT_KEY)], color)


def control_chips(items=(), picked=(), color=True):
    """A row of tags. The picked ones fill with color."""
    cells = []
    for i, s in enumerate(items):
        on = s in picked
        if i:
            cells.append((' ', None, None))
        cells.append((' ' + s + ' ', _CT_WHITE if on else (170, 170, 172), _CT_CHIP[i % len(_CT_CHIP)] if on else _CT_TRACK) if color else (('[' if on else '(') + s + (']' if on else ')'), None, None))
    return _ld_paint(cells, color) if color else ''.join(c[0] for c in cells)


def control_dropdown(options=(), value=0, open=False, highlight=None, width=0, color=True):
    """A dropdown, as lines: the box, then the list when it is open."""
    options = [str(o) for o in options]
    highlight = value if highlight is None else highlight
    wide = max(max([len(o) for o in options] + [1]) + 4, int(width or 0))

    def fit(s):
        return (' ' + s).ljust(wide - 2)
    now = options[value] if 0 <= value < len(options) else ''
    lines = [_ld_paint([(fit(now) + ('▴ ' if open else '▾ '), _CT_WHITE, _CT_KEY)], color) if color else '[' + fit(now) + ('^' if open else 'v') + ']']
    if open:
        for i, o in enumerate(options):
            lines.append(_ld_paint([(fit(o) + '  ', _CT_WHITE if i == highlight else (200, 200, 202), _CT_BLUE if i == highlight else _CT_TRACK)], color) if color else ('>' if i == highlight else ' ') + fit(o))
    return lines


def control_wheel(options=(), pos=0, rows=5, width=None, wrap=False, color=True):
    """A picker wheel, as lines. The middle line is the picked one. pos may sit between two items while it
    turns: text cannot move by part of a line, so the lines trade brightness instead."""
    items = [str(o) for o in options]
    n, R = len(items), max(1, math.floor(rows))
    mid, W = R // 2, _ct_clamp(math.floor(width or max([1] + [len(s) for s in items]) + 6), 8, 43)
    c = _ld_rnd(pos)
    f, lines = pos - c, []
    for r in range(R):
        j = r - mid
        d, i, inset = abs(j - f), (c + j - math.floor((c + j) / n) * n if wrap and n else c + j), min(2, abs(j))
        s = _ct_cut(items[i], W - 4 - inset) if 0 <= i < n else ''
        if not color:
            lines.append((' ' * (2 + inset) if j else '› ') + s if s else '' if j else '›')
        elif not j:
            lines.append(_ct_paint([(('  ' + s).ljust(W), _ct_shade(d), _CT_BAND, d < .25)], color))
        else:
            lines.append(_ct_paint([(' ' * (2 + inset) + s, _ct_shade(d), None)], color) if s else '')
    return lines


def control_toggle(on=False, label='', k=None, color=True):
    """A switch. k is where the knob is, 0 for off to 1 for on, and may run a little past either end."""
    k = (1 if on else 0) if k is None else k
    if not color:
        p = _ld_rnd(_ct_clamp(k) * 3)
        return '(' + ' ' * p + ('●' if k > .5 else '○') + ' ' * (3 - p) + ') ' + (label + ' ' if label else '') + ('on' if on else 'off')
    # the track is 48 eighths wide and the knob 16, resting 2 in from either end
    g = _ld_io((k - .2) / .6)
    track, x, cells = _ct_mixc(_CT_OFF, _CT_GREEN, g), _ct_clamp(_ld_rnd(2 + k * 28), 0, 32), []
    for i in range(6):
        a = x - 8 * i
        b = a + 16
        cells.append((' ', None, track) if a >= 8 or b <= 0 else (' ', None, _CT_WHITE) if a <= 0 and b >= 8 else (_LD_EIGHT[a], track, _CT_WHITE) if a > 0 else (_LD_EIGHT[b], _CT_WHITE, track))
    if label:
        cells.append((' ' + label, _ct_mixc(_CT_QUIET, _CT_WHITE, g), None))
    return _ct_paint(cells, color)


def control_search(query='', items=(), fade=None, rows=None, width=30, caret=True, mark=None, color=True):
    """A search box and its list, as lines. fade says how far each row that stopped matching has gone,
    {text: 0 to 1}: up to 0.6 it dims where it is, then its line goes and the rows below close up."""
    fade = fade or {}
    q, items = str(query), [str(s) for s in items]
    ql, n = q.lower(), len(items)
    R, W = n if rows is None else max(0, math.floor(rows)), _ct_clamp(math.floor(width), 12, 43)
    m = ('⌕' if color else '>') if mark is None else str(mark)
    room = max(1, W - 6 - len(m))
    shown = q[-room:]
    gap, bar = ' ' * (room - len(shown)), '▏' if caret else ' '
    if not color:
        lines = ['╭' + '─' * (W - 2) + '╮', '│ ' + m + ' ' + shown + bar + gap + ' │', '╰' + '─' * (W - 2) + '╯']
    else:
        lines = [_ct_paint([('╭' + '─' * (W - 2) + '╮', _CT_GREY, None)], color), _ct_paint([('│ ' + m + ' ', _CT_GREY, None), (shown, _CT_WHITE, None), (bar, _CT_BLUE, None), (gap + ' │', _CT_GREY, None)], color), _ct_paint([('╰' + '─' * (W - 2) + '╯', _CT_GREY, None)], color)]
    found = False
    for i, item in enumerate(items):
        if len(lines) >= 3 + R:
            break
        f = fade.get(item)
        f = _ct_clamp(f) if isinstance(f, (int, float)) and not isinstance(f, bool) else 0
        s, hit = _ct_cut(item, W - 2), item.lower().find(ql)
        if hit >= 0:
            found = True
        if f >= .6 + .4 * i / n:
            continue
        if not color:
            lines.append('  ' + s if f < .3 else '')
            continue
        if f >= .6:
            lines.append('')
            continue
        a, b = (0, 0) if hit < 0 or not q else (min(hit, len(s)), min(hit + len(q), len(s)))
        base = _ct_mixc(_CT_SOFT, _CT_DARK, f / .6)
        lines.append(_ct_paint([c for c in (('  ' + s[:a], base, None), (s[a:b], _ct_mixc(_CT_WHITE, _CT_DARK, f / .6), None, f < .3), (s[b:], base, None)) if c[0]], color))
    if len(lines) == 3 and R and not found:
        lines.append(_ct_paint([('  No matches', _CT_GREY, None)], color) if color else '  No matches')
    return lines + [''] * (3 + R - len(lines))


def control_dial(value=0, min=0, max=100, step=None, label='', color=True):
    """A round knob, as four lines. It sweeps three quarters of a turn, from lower left round the top to
    lower right. Each tick is one dot until the pointer reaches it, then two."""
    lowest, highest = min, max
    import builtins
    span = (highest - lowest) or 1
    v = _ct_clamp(value, builtins.min(lowest, highest), builtins.max(lowest, highest))
    u = _ct_clamp((v - lowest) / span)
    stepped = step is not None and step > 0
    nt = _ld_rnd(abs(span) / step) if stepped else 10
    if not 1 <= nt <= 12:
        nt = 10

    def turn(k):
        return (225 - 270 * k) * math.pi / 180
    # 16 dots by 16, as 4 lines of 8 braille characters; kind picks the color and the brightest in a character wins
    g, kind = [[0] * 8 for _ in range(4)], [[0] * 8 for _ in range(4)]

    def dot(x, y, k):
        if x < 0 or y < 0 or x > 15 or y > 15:
            return
        g[y >> 2][x >> 1] |= _LD_BIT[x & 1][y & 3]
        kind[y >> 2][x >> 1] = builtins.max(kind[y >> 2][x >> 1], k)

    def put(r, a, k):
        # a dot r dots out from the middle at angle a; one that lands dead centre takes both middle columns
        dx, y = r * math.cos(a), _ld_rnd(7.5 - r * math.sin(a) + 1e-9)
        if abs(dx) < 1e-6:
            dot(7, y, k)
            dot(8, y, k)
        else:
            dot(_ld_rnd(7.5 + dx + 1e-9), y, k)
    for r in range(2):
        for c in range(4):
            g[1 + r][2 + c], kind[1 + r][2 + c] = ord(_CT_RING[r][c]) - 0x2800, 2
    for i in range(nt + 1):
        lit = (v - lowest) / span >= i / nt - 1e-9
        put(7.5, turn(i / nt), 3 if lit else 1)
        if lit:
            put(6.4, turn(i / nt), 3)
    for r in (.9, 1.8, 2.7):
        put(r, turn(u), 4)
    text = _ct_step_text(v, lowest, step if stepped else 1)
    under, lines = len(text) <= 4, []
    for r in range(4):
        cells = [(chr(0x2800 + g[r][c]), _CT_DIAL[kind[r][c]], None) if g[r][c] else (' ', None, None) for c in range(8)]
        if r == 3 and under:
            cells[2:6] = [((' ' * ((4 - len(text)) // 2) + text).ljust(4), _CT_WHITE, None)]
        side = _ct_cut(str(label), 33) if r == 1 else text if r == 2 and not under else ''
        if side:
            cells.append(('  ' + side, _CT_SOFT if r == 1 else _CT_WHITE, None))
        while cells and not cells[-1][0].strip(' '):
            cells.pop()
        if cells:
            cells[-1] = (cells[-1][0].rstrip(' '), cells[-1][1], cells[-1][2])
        lines.append(_ct_paint(cells, color) if color else ''.join(c[0] for c in cells))
    return lines


# The motion. Each takes the state (a dict) and gives back a new one; nothing here touches the terminal.
def wheel_step(state=None, key='', dt=1 / 30):
    """State {pos, to, v}, and n (how many items) to stop at the ends, or n with wrap to go round.
    'up' and 'down' move the target one place; pos eases after it."""
    state = state or {}
    pos = state.get('pos', 0)
    to, v, n, wrap = state.get('to', pos), state.get('v', 0), state.get('n', 0), state.get('wrap', False)
    to += -1 if key == 'up' else 1 if key == 'down' else 0
    if n and not wrap:
        to = _ct_clamp(to, 0, n - 1)
    pos, v = _ct_spring(pos, v, to, dt, 26, 1)
    if n and wrap and pos == to and (to < 0 or to >= n):
        pos = to = to - math.floor(to / n) * n
    return dict(state, pos=pos, to=to, v=v)


def toggle_step(state=None, dt=1 / 30):
    """State {on, k, v}: the knob springs to the side `on` says, a little past it, and back."""
    state = state or {}
    on = state.get('on', False)
    x, s = _ct_spring(state.get('k', 1 if on else 0), state.get('v', 0), 1 if on else 0, dt, 14, .67)
    return dict(state, on=on, k=_ct_clamp(x, -.12, 1.12), v=s)


def search_step(state=None, dt=1 / 30):
    """State {query, items, fade}: every row that does not match fades toward 1, every row that does fades
    back to 0. A row still fading waits for the one above it, so lines close up one at a time, and they come back from the bottom up."""
    state = state or {}
    fade = state.get('fade') or {}
    items = [str(s) for s in (state['items'] if state.get('items') is not None else fade)]
    q, by, out = str(state.get('query') or '').lower(), _ct_clamp(dt, 0, .25) / .35, {}

    def was(s):
        f = fade.get(s)
        return _ct_clamp(f) if isinstance(f, (int, float)) and not isinstance(f, bool) else 0
    above, below = 1, 0
    for s in items:
        if q not in s.lower():
            f = was(s)
            if f >= 1:
                out[s] = 1
            else:
                out[s] = above = min(1 if above >= 1 else max(f, above - _CT_GAP), f + by)
    for s in reversed(items):
        if q in s.lower():
            f = was(s)
            if f <= 0:
                out[s] = 0
            else:
                out[s] = below = max(0 if below <= 0 else min(f, below + _CT_GAP), f - by)
    return dict(state, items=items, fade=out)


def search_key(state=None, key=''):
    """Typing in the search box: a character adds to the query, 'back' takes the last one away."""
    state = state or {}
    q = str(state.get('query') or '')
    return dict(state, query=q[:-1] if key == 'back' else q + ' ' if key == 'space' else q + key if len(key) == 1 and key >= ' ' and key != '\x7f' else q)


def dial_step(state=None, key='', dt=1 / 30):
    """State {value, to, min, max, step}: 'left' and 'right' move `to` one step, and value eases after it,
    slowing as it crosses each tick so the turn has a click to it. pos and v are kept in the state for the easing."""
    state = state or {}
    lowest, highest = state.get('min', 0), state.get('max', 100)
    step = state['step'] if (state.get('step') or 0) > 0 else ((highest - lowest) / 10 or 1)
    value = state.get('value', lowest)
    to, pos, v = state.get('to', value), state.get('pos', value), state.get('v', 0)
    to += -step if key == 'left' else step if key == 'right' else 0
    to = _ct_clamp(to, min(lowest, highest), max(lowest, highest))
    p, s = _ct_spring((pos - lowest) / step, v, (to - lowest) / step, dt, 20, 1)
    whole = math.floor(p)
    part, still = p - whole, p == (to - lowest) / step
    eased = part + (part * part * (3 - 2 * part) - part) * .7
    return dict(state, value=to if still else lowest + (whole + eased) * step, to=to, pos=to if still else lowest + p * step, v=s)


def stepper_step(state=None, key='', dt=1 / 30):
    """State {n, from, roll}, and min and max if it has ends: 'up' and 'down' change n and start the roll,
    and lit names the key to light ('plus' or 'minus') for a moment after a press."""
    state = state or {}
    n = state.get('n', 0)
    was, roll, v, lit, hold = state.get('from', n), state.get('roll', 0), state.get('v', 0), state.get('lit', ''), state.get('hold', 0)
    d = 1 if key in ('up', 'right', '+') else -1 if key in ('down', 'left', '-') else 0
    if d:
        m = max(state.get('min', -math.inf), min(state.get('max', math.inf), n + d))
        lit, hold = 'plus' if d > 0 else 'minus', .18
        if m != n:
            was, n, roll, v = n, m, d, 0
    roll, v = _ct_spring(roll, v, 0, dt, 22, 1)
    hold = max(0, hold - _ct_clamp(dt, 0, .25))
    if not hold:
        lit = ''
    out = dict(state, n=n, roll=roll, v=v, lit=lit, hold=hold)
    out['from'] = was
    return out


def range_key(state=None, key=''):
    """State {lo, hi, active, min, max, step}: 'tab' swaps the knob the keys move, 'left' and 'right' move it
    a step. The knobs can meet but never cross; set gap to keep them further apart."""
    state = state or {}
    lo, hi, active = state.get('lo', 0), state.get('hi', 100), state.get('active', 'lo')
    lowest, highest, step, gap = state.get('min', 0), state.get('max', 100), state.get('step', 1), state.get('gap', 0)
    d = -step if key == 'left' else step if key == 'right' else 0
    if key == 'tab':
        active = 'hi' if active == 'lo' else 'lo'
    elif d and active == 'lo':
        lo = max(lowest, min(hi - gap, lo + d))
    elif d:
        hi = min(highest, max(lo + gap, hi + d))
    return dict(state, lo=lo, hi=hi, active=active)


def range_step(state=None, dt=1 / 30):
    """Eases state['at'], the two places the knobs are drawn, toward lo and hi."""
    state = state or {}
    lo, hi, lowest, highest = state.get('lo', 0), state.get('hi', 100), state.get('min', 0), state.get('max', 100)
    unit = ((highest - lowest) or 1) / 20
    at, v = state.get('at') or [lo, hi], state.get('v') or [0, 0]
    a, b = _ct_spring((at[0] - lowest) / unit, v[0], (lo - lowest) / unit, dt, 24, 1), _ct_spring((at[1] - lowest) / unit, v[1], (hi - lowest) / unit, dt, 24, 1)
    return dict(state, at=[lo if a[1] == 0 and a[0] == (lo - lowest) / unit else lowest + a[0] * unit, hi if b[1] == 0 and b[0] == (hi - lowest) / unit else lowest + b[0] * unit], v=[a[1], b[1]])


def _ct_cyc(T, seq, d=.3):
    i = len(seq) - 1
    for k in range(len(seq)):
        if T >= seq[k][0]:
            i = k
    if T < seq[0][0]:
        return seq[-1][1]
    a, b = seq[(i - 1) % len(seq)][1], seq[i][1]
    return a + (b - a) * _ld_io((T - seq[i][0]) / d)


def controls_frame(t=0, color=True):
    """All six at one moment of the 8-second loop, as lines of text."""
    T = t % 8
    done = 2.37 <= T < 6.9

    def within(ts):
        return any(x <= T < x + .22 for x in ts)
    is_open = _ct_cyc(T, [(1.2, 1), (3.5, 0), (5.0, 1), (6.7, 0)], .25) > .5
    drop = control_dropdown(['Local', 'Staging', 'Production'], value=2 if 3.5 <= T < 6.7 else 1, open=is_open, highlight=_ld_rnd(_ct_cyc(T, [(2.2, 2), (5.8, 1)], .28)), width=15, color=color)
    return [
        'color'.ljust(10) + control_color(_ct_cyc(T, [(.6, .1), (2.6, .56), (4.7, .84), (6.5, .3)], .9), color=color), '',
        'range'.ljust(10) + control_range(_ld_rnd(_ct_cyc(T, [(1.2, .35), (5.6, .15)], .7) * 100), _ld_rnd(_ct_cyc(T, [(2.6, .6), (4.2, .9), (6.4, .75)], .7) * 100), prefix='$', color=color), '',
        'button'.ljust(10) + control_button('Saved ✔' if done else 'Save', tone='green' if done else 'blue', pressed=2.2 <= T < 2.37, color=color) + '  ' + control_button('Cancel', tone='grey', color=color), '',
        'stepper'.ljust(10) + control_stepper(_ld_rnd(_ct_cyc(T, [(1, 3), (1.8, 4), (2.6, 5), (4.6, 4), (5.4, 3), (6.2, 2)], .3)), minus=within([4.6, 5.4, 6.2]), plus=within([1, 1.8, 2.6]), color=color) + ' guests', '',
        'chips'.ljust(10) + control_chips(['bug', 'docs', 'design', 'urgent'], [s for s, a, b in (('bug', .8, 6.6), ('design', 2.0, 6.8), ('urgent', 3.2, 7.0)) if a <= T < b], color=color), '',
        'dropdown'.ljust(10) + drop[0]] + [' ' * 10 + drop[i] if i < len(drop) else '' for i in (1, 2, 3)]


def _controls(args):
    out = sys.stdout
    if not out.isatty():
        print('\n'.join(controls_frame(3, False)))
        return 0
    color = False if os.environ.get('NO_COLOR') else True if re.search('truecolor|24bit', os.environ.get('COLORTERM', ''), re.I) else 256
    t0, up, stop = time.time(), 0, []
    before = signal.signal(signal.SIGINT, lambda *_: stop.append(1))
    out.write('\x1b[?25l\n')
    try:
        while True:
            last, lines = bool(stop), controls_frame(time.time() - t0, color)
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
    return 0

# ---- snake: play snake while the install runs; everything the command installs is its food ----
_SN_DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1)]
_SN_FOODS = [81, 255, 39, 44, 177, 105, 220, 214, 203, 204]
_SN_STOP = {'npm', 'http', 'fetch', 'get', 'post', 'warn', 'info', 'error', 'the', 'and', 'for', 'with', 'from', 'added', 'done', 'using'}
_SN_SAMPLE = ['react', 'next', 'typescript', 'tailwindcss', 'zod', 'eslint', 'lodash', 'date-fns', 'sharp', 'swc']


def snake_start(width=20, height=10, seed=7):
    """A new board."""
    w, h = max(6, int(width)), max(4, int(height))
    y = h >> 1
    return {'w': w, 'h': h, 'body': [(4, y), (3, y), (2, y)], 'dir': 0, 'grow': 0, 'food': None, 'foods': 0, 'eaten': 0, 'crashes': 0, 'hurt': 0, 'seed': seed}


def snake_step(s, name='', steer=None):
    """One move; name is the food waiting to come in, if any; steer is 0 right, 1 down, 2 left, 3 up. Leave steer out and the snake finds its own way. Gives back True when it ate."""
    if not s['food'] and name:
        taken = set(s['body'])
        free = [(x, y) for y in range(s['h']) for x in range(s['w']) if (x, y) not in taken]
        if free:
            s['seed'] = (s['seed'] * 48271) % 2147483647
            x, y = free[s['seed'] % len(free)]
            s['food'] = {'x': x, 'y': y, 'name': str(name), 'n': s['foods']}
            s['foods'] += 1
    blocked = set(s['body'] if s['grow'] else s['body'][:-1])
    hx, hy = s['body'][0]

    def is_open(x, y):
        return 0 <= x < s['w'] and 0 <= y < s['h'] and (x, y) not in blocked
    food = s['food']
    if s['hurt']:
        s['hurt'] -= 1
    if steer in (0, 1, 2, 3):
        d = s['dir'] if (steer + 2) % 4 == s['dir'] else steer
        nx, ny = (hx + _SN_DIRS[d][0]) % s['w'], (hy + _SN_DIRS[d][1]) % s['h']
        s['dir'] = d
        if (nx, ny) in blocked:
            del s['body'][3:]
            s['grow'], s['hurt'] = 0, 5
            s['crashes'] += 1
            return False
        s['body'].insert(0, (nx, ny))
        ate = False
        if food and (nx, ny) == (food['x'], food['y']):
            ate, s['food'] = True, None
            s['eaten'] += 1
            if len(s['body']) < s['w'] * s['h'] / 3:
                s['grow'] += 1
        if s['grow']:
            s['grow'] -= 1
        else:
            s['body'].pop()
        return ate
    go = -1
    if food:
        seen, q, i = {(hx, hy)}, [(hx, hy, -1)], 0
        while i < len(q) and go < 0:
            x, y, first = q[i]
            i += 1
            for d in range(4):
                nx, ny = x + _SN_DIRS[d][0], y + _SN_DIRS[d][1]
                if not is_open(nx, ny) or (nx, ny) in seen:
                    continue
                f = d if first < 0 else first
                seen.add((nx, ny))
                if nx == food['x'] and ny == food['y']:
                    go = f
                    break
                q.append((nx, ny, f))
    if go < 0:
        for d in (s['dir'], (s['dir'] + 1) % 4, (s['dir'] + 3) % 4):
            if is_open(hx + _SN_DIRS[d][0], hy + _SN_DIRS[d][1]):
                go = d
                break
    if go < 0:
        return False
    s['dir'] = go
    s['body'].insert(0, (hx + _SN_DIRS[go][0], hy + _SN_DIRS[go][1]))
    ate = False
    if food and s['body'][0] == (food['x'], food['y']):
        ate, s['food'] = True, None
        s['eaten'] += 1
        if len(s['body']) < s['w'] * s['h'] / 3:
            s['grow'] += 1
    if s['grow']:
        s['grow'] -= 1
    else:
        s['body'].pop()
    return ate


def snake(s, label='', right='', color=True, hint=''):
    """The board as lines of text: a line of words on top, then the box."""
    W, body, head, f = s['w'] * 2, set(s['body']), s['body'][0], s['food']

    def tone(t, c):
        return '\x1b[{}m{}\x1b[0m'.format(c, t) if color else t
    fc = '38;5;{}'.format(_SN_FOODS[f['n'] % len(_SN_FOODS)]) if f else ''
    name = f['name'] if f else ''
    room = W + 2 - len(right) - len(label) - (4 if f else 1)
    shown = name[:max(0, room - 1)] + '…' if len(name) > room else name
    left = label + (' ' + tone('■', fc) + ' ' + shown if f else '')
    used = len(label) + (3 + len(shown) if f else 0)
    first = ('\x1b[2m{}\x1b[0m'.format(label) + left[len(label):] if color and label else left) + ' ' * max(1, W + 2 - used - len(right)) + tone(right, 2)
    lines = [first, tone('╭' + '─' * W + '╮', 2)]
    for y in range(s['h']):
        row = ''
        for x in range(s['w']):
            if (x, y) == head:
                row += tone('██' if color else '▓▓', 91 if s['hurt'] else 92)
            elif (x, y) in body:
                row += tone('██', 32)
            elif f and f['x'] == x and f['y'] == y:
                row += tone('▐▌' if color else '<>', fc)
            else:
                row += tone('· ', 2)
        lines.append(tone('│', 2) + row + tone('│', 2))
    lines.append(tone('╰' + '─' * W + '╯', 2))
    if hint:
        lines.append(tone(hint, 2))
    return lines


def snake_name_of(line):
    """What a line is about: (name, is_package), or None."""
    import re
    from urllib.parse import unquote
    text = re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', str(line))
    m = re.search(r'registry\.[\w.-]+/((?:@|%40)[\w.-]+(?:/|%2[fF])[\w.-]+|[\w.-]+)', text, re.A)
    if m:
        return None if m.group(1)[0] == '-' else (unquote(m.group(1))[:24], True)
    m = re.match(r'\s*(?:Collecting|Downloading|Installing|Compiling|Fetching|Unpacking|Building|Resolving)\s+([^\s(]+)', text)
    if m:
        return (re.sub(r'[=<>~!].*$', '', m.group(1))[:24], True)
    for w in text.split():
        c = re.sub(r'^[^A-Za-z@]+|[^A-Za-z0-9]+$', '', w)
        if len(c) >= 2 and c.lower() not in _SN_STOP:
            return (c[:24], False)
    return None


def _sn_summary(name, seconds, code, r, color):
    def t(s, c):
        return '\x1b[{}m{}\x1b[0m'.format(c, s) if color else s
    took = '{}s'.format(_ld_rnd(seconds)) if seconds < 60 else '{}m {}s'.format(int(seconds // 60), _ld_rnd(seconds % 60))
    if code:
        return t('✖ ', 31) + name + t('  failed after {}, exit {}'.format(took, code), 2)
    ate = ''
    if r and r['seen']:
        ate = '  ·  ate {} of {} {}'.format(r['eaten'], r['seen'], ('package' if r['seen'] == 1 else 'packages') if r['pkg'] else ('line' if r['seen'] == 1 else 'lines'))
    return t('✔ ', 32) + name + t('  done in {}'.format(took) + ate, 2)


_SN_KEYS = {'\x1b[C': 0, '\x1bOC': 0, 'd': 0, 'l': 0, '\x1b[B': 1, '\x1bOB': 1, 's': 1, 'j': 1, '\x1b[D': 2, '\x1bOD': 2, 'a': 2, 'h': 2, '\x1b[A': 3, '\x1bOA': 3, 'w': 3, 'k': 3}


def _sn_game(out, label, color, lines, over, auto=False):
    """Plays on the screen until over() is true, with a moment for the last bite. Gives back {'eaten', 'seen', 'pkg', 'crashes'}."""
    import re
    import select
    import shutil
    s = snake_start(min(20, ((shutil.get_terminal_size().columns or 80) - 3) // 2), 10)
    fd = saved = None
    if not auto and sys.stdin.isatty():
        try:
            import termios
            import tty
            fd = sys.stdin.fileno()
            saved = termios.tcgetattr(fd)
            tty.setcbreak(fd)
        except Exception:
            fd = saved = None
    names, had, turns, given, up, pkg, ended = [], set(), [], 0, 0, False, None
    out.write('\x1b[?25l')
    try:
        while True:
            for line in lines():
                n = snake_name_of(line)
                if not n or (pkg and not n[1]) or (n[1] and n[0] in had):
                    continue
                had.add(n[0])
                names.append(n[0])
                pkg = pkg or n[1]
            if fd is not None:
                while select.select([fd], [], [], 0)[0]:
                    for k in re.findall(r'\x1b[\[O][A-D]|[a-zA-Z]', os.read(fd, 64).decode('utf-8', 'replace')):
                        d, last = _SN_KEYS.get(k.lower() if len(k) == 1 else k), turns[-1] if turns else s['dir']
                        if d is not None and d != last and (d + 2) % 4 != last and len(turns) < 2:
                            turns.append(d)
            if up:
                nxt = ''
                if not s['food'] and given < len(names):
                    nxt, given = names[given], given + 1
                if fd is not None:
                    snake_step(s, nxt, turns.pop(0) if turns else s['dir'])
                else:
                    snake_step(s, nxt)
            rows = snake(s, label if s['food'] else 'waiting', '{} eaten'.format(s['eaten']), color, 'arrow keys steer' if fd is not None else '')
            out.write(('\x1b[{}A\r'.format(up) if up else '') + ''.join(r + '\x1b[K\n' for r in rows))
            out.flush()
            up = len(rows)
            if over():
                ended = ended or time.time()
                if not s['food'] or time.time() - ended > 2.5:
                    break
            time.sleep(1 / (8 if fd is not None else 12))
    finally:
        if saved is not None:
            import termios
            termios.tcsetattr(fd, termios.TCSADRAIN, saved)
        if up:
            out.write('\x1b[{}A\r\x1b[J'.format(up))
        out.write('\x1b[?25h')
        out.flush()
    return {'eaten': s['eaten'], 'seen': len(names), 'pkg': pkg, 'crashes': s['crashes']}


def snake_run(cmd, out=None, show=None, auto=False):
    """Runs the command with the snake on the screen until it ends. Gives back {'code', 'seconds', 'output', 'eaten', 'seen'}."""
    import re
    out, show = out or sys.stderr, show or sys.stdout
    argv = [cmd] if isinstance(cmd, str) else list(cmd)
    name, tty, t0 = ' '.join(argv), out.isatty(), time.time()
    color = tty and not os.environ.get('NO_COLOR')
    asked = tty and bool(re.search(r'(^|[/\s])npm(\s|$)', argv[0])) and not os.environ.get('npm_config_loglevel')
    env = dict(os.environ, npm_config_loglevel='http') if asked else None
    try:
        child = subprocess.Popen(argv if len(argv) > 1 else argv[0], shell=len(argv) == 1, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    except OSError as e:
        out.write(_sn_summary(name, 0, 127, None, color) + '\n')
        show.write('cli-kit snake: could not run {}: {}\n'.format(argv[0], e))
        return {'code': 127, 'seconds': 0, 'output': '', 'eaten': 0, 'seen': 0}
    chunks, fresh, lock = [], [], threading.Lock()

    def read():
        for raw in iter(child.stdout.readline, b''):
            chunks.append(raw)
            with lock:
                fresh.append(raw.decode('utf-8', 'replace').rstrip('\r\n'))

    def lines():
        with lock:
            got = fresh[:]
            del fresh[:]
        return got
    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    result, ended = None, []

    def over():
        if child.poll() is None:
            return False
        if not ended:
            ended.append(time.time())
        return True
    try:
        if tty:
            result = _sn_game(out, 'installing', color, lines, over, auto)
        code = child.wait()
    except KeyboardInterrupt:
        child.kill()
        child.wait()
        code, result = 130, None
    seconds = (ended[0] if ended else time.time()) - t0
    reader.join(2)
    output = b''.join(chunks).decode('utf-8', 'replace')
    if asked:
        output = '\n'.join(l for l in output.split('\n') if not re.match(r'npm (http|sill|verb|info) ', l)).lstrip('\n')
    out.write(_sn_summary(name, seconds, code, result, color) + '\n')
    out.flush()
    if output.strip():
        show.write(output if output.endswith('\n') else output + '\n')
        show.flush()
    return {'code': code, 'seconds': seconds, 'output': output, 'eaten': result['eaten'] if result else 0, 'seen': result['seen'] if result else 0}


def _snake(args):
    auto = args[:1] == ['--auto']
    args = args[1:] if auto else args
    args = args[1:] if args[:1] == ['--'] else args
    if args:
        return snake_run(args, auto=auto)['code']
    out = sys.stdout
    if not out.isatty():
        s = snake_start()
        snake_step(s, 'react')
        for _ in range(6):
            snake_step(s, '')
        print('\n'.join(snake(s, 'installing', '0 eaten', False)))
        return 0
    color, t0, sent = not os.environ.get('NO_COLOR'), time.time(), [0]

    def lines():
        got = []
        while sent[0] < len(_SN_SAMPLE) and time.time() - t0 >= .3 + sent[0] * .85:
            got.append('npm http fetch GET 200 https://registry.npmjs.org/' + _SN_SAMPLE[sent[0]])
            sent[0] += 1
        return got
    try:
        r = _sn_game(out, 'installing', color, lines, lambda: sent[0] >= len(_SN_SAMPLE), auto)
    except KeyboardInterrupt:
        return 130
    out.write(_sn_summary('npm install', time.time() - t0, 0, r, color) + '\n')
    return 0

# ---- breakout: play breakout while your tests run; every test file the command names becomes a brick ----
_BO_W, _BO_H, _BO_BW, _BO_PER, _BO_ROWS, _BO_PW, _BO_MID = 41, 12, 9, 4, 5, 9, 4
_BO_ROWC = [33, 135, 37, 208, 205]
_BO_STOP = {'npm', 'run', 'test', 'tests', 'pass', 'fail', 'ok', 'the', 'and', 'for', 'with', 'from', 'running', 'done', 'using', 'ran'}
_BO_SAMPLE = ['auth', 'cart', 'pay', 'user', 'api', 'mail', 'hooks', 'store', 'utils', 'routes', 'db', 'ui']
_BO_KEYS = {'\x1b[C': 1, '\x1bOC': 1, 'd': 1, 'l': 1, '\x1b[D': -1, '\x1bOD': -1, 'a': -1, 'h': -1}


def breakout_start():
    """A new board."""
    return {'w': _BO_W, 'h': _BO_H, 'bricks': [None] * (_BO_PER * _BO_ROWS), 'paddle': (_BO_W - _BO_PW) // 2, 'x': (_BO_W - 1) // 2, 'y': _BO_H - 2, 'dx': 1, 'dy': -1,
            'wait': 6, 'broke': 0, 'misses': 0, 'hits': 0, 'since': 0, 'flash': None}


def breakout_add(s, name):
    """A new brick with this name; False when the wall is full."""
    if None not in s['bricks']:
        return False
    s['bricks'][s['bricks'].index(None)] = str(name)
    return True


def _bo_brick_at(s, x, y):
    if y < 0 or y >= _BO_ROWS or x < 1:
        return -1
    col = (x - 1) // (_BO_BW + 1)
    if col >= _BO_PER or (x - 1) % (_BO_BW + 1) >= _BO_BW:
        return -1
    i = y * _BO_PER + col
    return i if s['bricks'][i] else -1


def breakout_step(s, move=None):
    """One tick; move is -1 left, 1 right, 0 stay. Leave it out and the paddle plays itself. Gives back how many bricks broke."""
    if s['flash']:
        s['flash']['n'] -= 1
        if s['flash']['n'] <= 0:
            s['flash'] = None
    if move is None:
        t = -1
        for i in range(len(s['bricks']) - 1, -1, -1):
            if s['bricks'][i]:
                t = i
                break
        far = 0 if t < 0 else (t % _BO_PER) * (_BO_BW + 1) + 1 + _BO_MID - s['x']
        want = s['x'] - ([1, 8, 3, 5][s['hits'] % 4] if s['since'] > 60 else 1 if far < -8 else 3 if far < 0 else 5 if far <= 8 else 8)
        move = -1 if want < s['paddle'] - 1 else 1 if want > s['paddle'] + 1 else 0
    s['since'] += 1
    s['paddle'] = max(0, min(_BO_W - _BO_PW, s['paddle'] + move * 3))
    if s['wait']:
        s['wait'] -= 1
        s['x'], s['y'] = s['paddle'] + _BO_MID, _BO_H - 2
        return 0
    broke = [0]

    def hit(i):
        s['flash'] = {'i': i, 'n': 2, 'name': s['bricks'][i]}
        s['bricks'][i] = None
        s['broke'] += 1
        s['since'] = 0
        broke[0] += 1
    sx = 1 if s['dx'] > 0 else -1
    for _ in range(abs(s['dx'])):
        nx = s['x'] + sx
        if nx < 0 or nx >= _BO_W:
            s['dx'] = -s['dx']
            break
        b = _bo_brick_at(s, nx, s['y'])
        if b >= 0:
            hit(b)
            s['dx'] = -s['dx']
            break
        s['x'] = nx
    ny = s['y'] + s['dy']
    if ny < 0:
        s['dy'] = 1
    elif _bo_brick_at(s, s['x'], ny) >= 0:
        hit(_bo_brick_at(s, s['x'], ny))
        s['dy'] = -s['dy']
    elif ny == _BO_H - 1:
        off = s['x'] - s['paddle']
        if -1 <= off <= _BO_PW:
            s['dy'] = -1
            s['hits'] += 1
            s['dx'] = [-2, 1, -1, 2][s['hits'] % 4] if s['since'] > 150 else -2 if off < 2 else -1 if off < 5 else 1 if off < 7 else 2
        else:
            s['misses'] += 1
            s['wait'], s['dy'], s['dx'] = 8, -1, 1 if s['dx'] > 0 else -1
            s['x'], s['y'] = s['paddle'] + _BO_MID, _BO_H - 2
    else:
        s['y'] = ny
    return broke[0]


def breakout(s, label='', right='', color=True, hint=''):
    """The board as lines of text."""
    def tone(t, c):
        return '\x1b[{}m{}\x1b[0m'.format(c, t) if color else t
    lines = [tone(label, 2) + ' ' * max(1, _BO_W + 2 - len(label) - len(right)) + tone(right, 2), tone('╭' + '─' * _BO_W + '╮', 2)]
    for y in range(_BO_H):
        row, x = '', 0
        while x < _BO_W:
            if y < _BO_ROWS and x >= 1 and (x - 1) % (_BO_BW + 1) == 0 and (x - 1) // (_BO_BW + 1) < _BO_PER:
                i = y * _BO_PER + (x - 1) // (_BO_BW + 1)
                name, gone = s['bricks'][i], bool(s['flash']) and s['flash']['i'] == i
                if name or gone:
                    t = (name or s['flash']['name'])[:_BO_BW - 2]
                    pad = _BO_BW - len(t)
                    text = ' ' * (pad >> 1) + t + ' ' * (pad - (pad >> 1))
                    if not color:
                        row += '[' + text[1:-1] + ']'
                    elif gone:
                        row += '\x1b[30;47m{}\x1b[0m'.format(text)
                    else:
                        row += '\x1b[97;48;5;{}m{}\x1b[0m'.format(_BO_ROWC[y], text)
                    x += _BO_BW
                    continue
            if x == s['x'] and y == s['y']:
                row += tone('●', 97)
            elif y == _BO_H - 1 and s['paddle'] <= x < s['paddle'] + _BO_PW:
                row += tone('▀', 97)
            else:
                row += ' '
            x += 1
        lines.append(tone('│', 2) + row + tone('│', 2))
    lines.append(tone('╰' + '─' * _BO_W + '╯', 2))
    if hint:
        lines.append(tone(hint, 2))
    return lines


def breakout_name_of(line):
    """What a line is about: (name, is_test), or None."""
    import re
    text = re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', str(line))
    m = (re.search(r'([\w-]+)[._-](?:test|spec)\.[a-z]+', text, re.A) or re.search(r'(?:^|[/\s])test_(\w+)\.py', text, re.A)
         or re.search(r'(?:^|[/\s])(\w+)_test\.(?:go|py|rb|dart)', text, re.A) or re.match(r'test (?:[\w:]+::)?(\w+) \.\.\. ', text, re.A))
    if m:
        return (m.group(1)[:24], True)
    for w in text.split():
        c = re.sub(r'^[^A-Za-z@]+|[^A-Za-z0-9]+$', '', w)
        if len(c) >= 2 and c.lower() not in _BO_STOP:
            return (c[:24], False)
    return None


def _bo_summary(name, seconds, code, r, color):
    def t(s, c):
        return '\x1b[{}m{}\x1b[0m'.format(c, s) if color else s
    took = '{}s'.format(_ld_rnd(seconds)) if seconds < 60 else '{}m {}s'.format(int(seconds // 60), _ld_rnd(seconds % 60))
    tail = ''
    if r and r['seen']:
        tail = '  ·  broke {} of {} {}'.format(r['broke'], r['seen'], ('test' if r['seen'] == 1 else 'tests') if r['test'] else ('line' if r['seen'] == 1 else 'lines'))
    if code:
        return t('✖ ', 31) + name + t('  failed after {}, exit {}'.format(took, code) + tail, 2)
    return t('✔ ', 32) + name + t('  done in {}'.format(took) + tail, 2)


def _bo_game(out, label, color, lines, over, auto=False, most=4):
    """Plays on the screen until over() is true, with a moment to clear the wall. Gives back {'broke', 'seen', 'test', 'misses'}."""
    import re
    import select
    s = breakout_start()
    fd = saved = None
    if not auto and sys.stdin.isatty():
        try:
            import termios
            import tty
            fd = sys.stdin.fileno()
            saved = termios.tcgetattr(fd)
            tty.setcbreak(fd)
        except Exception:
            fd = saved = None
    names, had, given, up, test, ended = [], set(), 0, 0, False, None
    out.write('\x1b[?25l')
    try:
        while True:
            for line in lines():
                n = breakout_name_of(line)
                if not n or (test and not n[1]) or (n[1] and n[0] in had):
                    continue
                had.add(n[0])
                names.append(n[0])
                test = test or n[1]
            move = 0
            if fd is not None:
                while select.select([fd], [], [], 0)[0]:
                    for k in re.findall(r'\x1b[\[O][A-D]|[a-zA-Z]', os.read(fd, 64).decode('utf-8', 'replace')):
                        move += _BO_KEYS.get(k.lower() if len(k) == 1 else k, 0)
            if up:
                while given < len(names) and breakout_add(s, names[given]):
                    given += 1
                if fd is not None:
                    breakout_step(s, max(-2, min(2, move)))
                else:
                    breakout_step(s)
            rows = breakout(s, label, '{} of {}'.format(s['broke'], len(names)), color, 'arrow keys move the paddle' if fd is not None else '')
            out.write(('\x1b[{}A\r'.format(up) if up else '') + ''.join(r + '\x1b[K\n' for r in rows))
            out.flush()
            up = len(rows)
            if over():
                ended = ended or time.time()
                if s['broke'] >= len(names) or time.time() - ended > most:
                    break
            time.sleep(1 / 12)
    finally:
        if saved is not None:
            import termios
            termios.tcsetattr(fd, termios.TCSADRAIN, saved)
        if up:
            out.write('\x1b[{}A\r\x1b[J'.format(up))
        out.write('\x1b[?25h')
        out.flush()
    return {'broke': s['broke'], 'seen': len(names), 'test': test, 'misses': s['misses']}


def breakout_run(cmd, out=None, show=None, auto=False):
    """Runs the command with the game on the screen until it ends. Gives back {'code', 'seconds', 'output', 'broke', 'seen'}."""
    out, show = out or sys.stderr, show or sys.stdout
    argv = [cmd] if isinstance(cmd, str) else list(cmd)
    name, tty, t0 = ' '.join(argv), out.isatty(), time.time()
    color = tty and not os.environ.get('NO_COLOR')
    try:
        child = subprocess.Popen(argv if len(argv) > 1 else argv[0], shell=len(argv) == 1, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except OSError as e:
        out.write(_bo_summary(name, 0, 127, None, color) + '\n')
        show.write('cli-kit breakout: could not run {}: {}\n'.format(argv[0], e))
        return {'code': 127, 'seconds': 0, 'output': '', 'broke': 0, 'seen': 0}
    chunks, fresh, lock = [], [], threading.Lock()

    def read():
        for raw in iter(child.stdout.readline, b''):
            chunks.append(raw)
            with lock:
                fresh.append(raw.decode('utf-8', 'replace').rstrip('\r\n'))

    def lines():
        with lock:
            got = fresh[:]
            del fresh[:]
        return got
    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    result, ended = None, []

    def over():
        if child.poll() is None:
            return False
        if not ended:
            ended.append(time.time())
        return True
    try:
        if tty:
            result = _bo_game(out, 'testing', color, lines, over, auto)
        code = child.wait()
    except KeyboardInterrupt:
        child.kill()
        child.wait()
        code, result = 130, None
    seconds = (ended[0] if ended else time.time()) - t0
    reader.join(2)
    output = b''.join(chunks).decode('utf-8', 'replace')
    out.write(_bo_summary(name, seconds, code, result, color) + '\n')
    out.flush()
    if output.strip():
        show.write(output if output.endswith('\n') else output + '\n')
        show.flush()
    return {'code': code, 'seconds': seconds, 'output': output, 'broke': result['broke'] if result else 0, 'seen': result['seen'] if result else 0}


def _breakout(args):
    auto = args[:1] == ['--auto']
    args = args[1:] if auto else args
    args = args[1:] if args[:1] == ['--'] else args
    if args:
        return breakout_run(args, auto=auto)['code']
    out = sys.stdout
    if not out.isatty():
        s = breakout_start()
        for n in _BO_SAMPLE:
            breakout_add(s, n)
        for _ in range(12):
            breakout_step(s)
        print('\n'.join(breakout(s, 'testing', '0 of 12', False)))
        return 0
    color, t0, sent = not os.environ.get('NO_COLOR'), time.time(), [0]

    def lines():
        got = []
        while sent[0] < len(_BO_SAMPLE) and time.time() - t0 >= .1 + sent[0] * .25:
            got.append(' ✓ src/{}.test.ts'.format(_BO_SAMPLE[sent[0]]))
            sent[0] += 1
        return got
    try:
        r = _bo_game(out, 'testing', color, lines, lambda: sent[0] >= len(_BO_SAMPLE), auto, 60)
    except KeyboardInterrupt:
        return 130
    out.write(_bo_summary('npm test', time.time() - t0, 0, r, color) + '\n')
    return 0


# cli-kit typo: autocorrect for the command line, the way a phone does it. zsh only.
# The zsh code below is the same text as typo.zsh, kept here because this is one file.
_TYPO_ZSH = r'''# Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license.
# cli-kit typo: autocorrect for the command line, the way a phone does it. zsh only.
# A small bubble shows the fix above the word you mistyped, and space takes it.
# Backspace right after puts back what you typed, and that word is left alone for the rest of the line.
# Enter never changes anything: what runs is what you see.
# It fixes three things: the command (gti), the word after git, npm, brew and a few more (isntall),
# and a file or folder for commands that open things (cd Dekstop).
# It lasts until you close this window. Turn it off sooner with: typo-off
zmodload zsh/zle
autoload -Uz add-zle-hook-widget add-zsh-hook is-at-least

typeset -gA _typo_subs _typo_set
_typo_subs=(
  git 'add bisect blame branch checkout cherry-pick clone commit config diff fetch grep init log merge mv pull push rebase reflog remote reset restore revert rm show stash status switch tag worktree'
  npm 'audit ci config create exec init install link login outdated pack publish rebuild run start stop test uninstall update version'
  pnpm 'add audit build create dev dlx exec init install link list outdated publish remove run start test update'
  yarn 'add audit build create dev dlx exec init install link list outdated publish remove run start test upgrade'
  brew 'cleanup doctor info install list outdated reinstall search services tap uninstall update upgrade'
  cargo 'add bench build check clean clippy doc fmt init install new publish run test update'
  docker 'build compose exec images inspect login logs network ps pull push restart rm rmi run start stop volume'
)
# commands that open something that is already there, so a near miss is a typo and not a new name
typeset -ga _typo_opens _typo_no _typo_common
# for a command, two swapped letters may become any command you have. Any other slip only becomes one of these,
# so a name it does not know is never turned into some other command that happens to be one letter away.
_typo_common=(git npm npx node python python3 pip pip3 docker brew cargo make code curl grep echo touch mkdir clear sudo ssh yarn pnpm vim nano open kill which chmod)
_typo_opens=(cd ls cat less more open code vim nvim nano bat head tail)
typeset -g _typo_fix= _typo_word= _typo_last= _typo_after= _typo_undo= _typo_was= _typo_mode=cmd
typeset -gi _typo_start=0 _typo_drawn=0 _typo_pw=0 _typo_above=1 _typo_strict=0

_typo_has() {
  if [[ $_typo_mode == cmd ]]; then (( _typo_strict == 0 || ${_typo_common[(Ie)$1]} )) && (( $+commands[$1] || $+aliases[$1] || $+functions[$1] || $+builtins[$1] || ${reswords[(Ie)$1]} ))
  else (( $+_typo_set[$1] )); fi
}

# the nearest real word, one slip away: two letters swapped, one missing, one extra, or one wrong. Sets REPLY.
_typo_near() {
  emulate -L zsh
  local w=$1 c ch abc=abcdefghijklmnopqrstuvwxyz0123456789-_.
  integer i n=${#1}
  REPLY=; _typo_strict=0
  for (( i = 1; i < n; i++ )); do c=${w[1,i-1]}${w[i+1]}${w[i]}${w[i+2,-1]}; [[ $c != $w ]] && _typo_has $c && { REPLY=$c; return 0 }; done
  _typo_strict=1
  for (( i = 0; i <= n; i++ )); do for ch in ${(s::)abc}; do c=${w[1,i]}$ch${w[i+1,-1]}; _typo_has $c && { REPLY=$c; return 0 }; done; done
  for (( i = 1; i <= n; i++ )); do c=${w[1,i-1]}${w[i+1,-1]}; (( ${#c} > 1 )) && _typo_has $c && { REPLY=$c; return 0 }; done
  for (( i = 1; i <= n; i++ )); do for ch in ${(s::)abc}; do c=${w[1,i-1]}$ch${w[i+1,-1]}; [[ $c != $w ]] && _typo_has $c && { REPLY=$c; return 0 }; done; done
  return 1
}

# looks at the word the cursor is at the end of, and sets _typo_fix (empty when there is nothing to fix)
_typo_look() {
  emulate -L zsh; setopt extendedglob
  if [[ -n $RBUFFER && $RBUFFER != ' '* ]] || [[ $BUFFER == *$'\n'* ]]; then _typo_fix=; _typo_last=; return; fi
  local word=${LBUFFER##* } before
  before=${LBUFFER[1,$(( ${#LBUFFER} - ${#word} ))]}
  if [[ "$before|$word" == $_typo_last ]]; then return; fi
  _typo_last="$before|$word"; _typo_fix=; _typo_word=$word; _typo_start=${#before}
  (( ${#word} < 3 )) && return
  [[ $word == -* || $word == *[^A-Za-z0-9._/~-]* ]] && return
  (( ${_typo_no[(Ie)$word]} )) && return
  local -a words; words=(${=before})
  local first=${words[1]} prev=${words[-1]}
  if (( ${#words} == 0 )) || [[ $prev == (sudo|'|'|'&&'|'||'|';') ]]; then
    [[ $word == */* ]] && return
    _typo_mode=cmd; _typo_strict=0
    _typo_has $word && return
    (( $+_typo_subs[$word] || ${_typo_common[(Ie)$word]} )) && return   # a real tool, even if it is not installed here
    [[ -n ${commands[(i)${(b)word}*]} || -n ${aliases[(i)${(b)word}*]} || -n ${functions[(i)${(b)word}*]} || -n ${builtins[(i)${(b)word}*]} ]] && return   # still typing a longer one
    _typo_near $word && _typo_fix=$REPLY
    return
  fi
  local x
  if (( ${#words} == 1 )) && (( $+_typo_subs[$first] )); then
    _typo_set=(); for x in ${=_typo_subs[$first]}; do _typo_set[$x]=1; done
    _typo_mode=set
    _typo_has $word && return
    [[ -n ${_typo_set[(i)${(b)word}*]} ]] && return
    _typo_near $word && _typo_fix=$REPLY
    return
  fi
  if (( ${_typo_opens[(Ie)$first]} )); then
    local full=${word/#\~/$HOME} dir base
    [[ -e $full ]] && return
    if [[ $full == */* ]]; then dir=${full%/*}; base=${full##*/}; [[ -z $dir ]] && dir=/; else dir=.; base=$full; fi
    [[ -d $dir && ${#base} -ge 3 ]] || return
    local -a names; names=($dir/*(N:t) $dir/.[^.]*(N:t))
    (( ${#names} == 0 || ${#names} > 400 )) && return
    local low=${(L)base} name hit=
    _typo_set=()
    for name in $names; do
      [[ ${(L)name} == $low ]] && hit=$name                       # only the capitals were wrong
      [[ ${(L)name} == ${low}* && ${(L)name} != $low ]] && return  # still typing a longer one
      _typo_set[${(L)name}]=$name
    done
    if [[ -z $hit ]]; then _typo_mode=set; _typo_near $low && hit=${_typo_set[$REPLY]}; fi
    [[ -n $hit ]] && _typo_fix=${word%$base}$hit
  fi
}

# draws the bubble on the empty line above the prompt, or under the line when the prompt has no room above it
_typo_show() {
  emulate -L zsh
  if is-at-least 5.9; then region_highlight=("${(@)region_highlight:#*memo=cli-kit-typo}"); fi
  if [[ -z $_typo_fix ]]; then
    if (( _typo_drawn == 1 )); then print -n -- $'\e7\e[A\e[2K\e8' > /dev/tty; elif (( _typo_drawn == 2 )); then zle -M ''; fi
    _typo_drawn=0; return
  fi
  if is-at-least 5.9; then region_highlight+=("$_typo_start $(( _typo_start + ${#_typo_word} )) bg=24,memo=cli-kit-typo"); fi
  integer col=$(( _typo_pw + _typo_start ))
  if (( _typo_above && _typo_pw + ${#BUFFER} + 1 < COLUMNS && col + ${#_typo_fix} + 2 <= COLUMNS )); then
    (( col < 1 )) && col=1
    print -n -- $'\e7\e[A\e[2K\e['$col$'G\e[48;5;255m\e[38;5;26m '"$_typo_fix"$' \e[0m\e8' > /dev/tty
    _typo_drawn=1
  else
    zle -M "$_typo_fix  (space takes it)"
    _typo_drawn=2
  fi
}
_typo_redraw() { _typo_look; _typo_show }

# a new line: forget the last one, and measure the prompt so the bubble lands above the right letters
_typo_init() {
  emulate -L zsh; setopt extendedglob
  _typo_fix=; _typo_last=; _typo_after=; _typo_drawn=0; _typo_no=()
  local p=${(%%)PROMPT}
  if [[ $p == *$'\n'* ]]; then _typo_above=0; else _typo_above=1; fi
  p=${p##*$'\n'}; p=${p//$'\e'\[[0-9;]#[a-zA-Z]/}
  _typo_pw=${#p}
}
_typo_finish() { (( _typo_drawn == 1 )) && print -n -- $'\e7\e[A\e[2K\e8' > /dev/tty; _typo_drawn=0; _typo_fix= }
# keeps one empty line above the prompt for the bubble
_typo_precmd() { [[ ${(%%)PROMPT} == *$'\n'* ]] || print }

_typo_space() {
  if [[ -n $_typo_fix && ( -z $RBUFFER || $RBUFFER == ' '* ) && ${LBUFFER[_typo_start+1,-1]} == $_typo_word ]]; then
    _typo_undo=$LBUFFER; _typo_was=$_typo_word
    LBUFFER=${LBUFFER[1,_typo_start]}$_typo_fix
    _typo_after="$LBUFFER "; _typo_fix=
  else
    _typo_after=
  fi
  zle ${_typo_space_was:-self-insert}
}
_typo_back() {
  if [[ -n $_typo_after && $LBUFFER == $_typo_after ]]; then
    LBUFFER=$_typo_undo; _typo_no+=($_typo_was); _typo_after=; _typo_last=
  else
    _typo_after=
    zle ${_typo_back_was:-backward-delete-char}
  fi
}

typo-off() {
  add-zle-hook-widget -d line-pre-redraw _typo_redraw; add-zle-hook-widget -d line-init _typo_init; add-zle-hook-widget -d line-finish _typo_finish
  add-zsh-hook -d precmd _typo_precmd
  bindkey ' ' ${_typo_space_was:-self-insert}; bindkey '^?' ${_typo_back_was:-backward-delete-char}; bindkey '^H' ${_typo_back_was:-backward-delete-char}
  print 'Autocorrect is off.'
}

() {
  local was
  was=${${(z)"$(bindkey ' ')"}[-1]}; [[ -n $was && $was != _typo_space ]] && typeset -g _typo_space_was=$was
  was=${${(z)"$(bindkey '^?')"}[-1]}; [[ -n $was && $was != _typo_back ]] && typeset -g _typo_back_was=$was
}
zle -N _typo_space; zle -N _typo_back
bindkey ' ' _typo_space; bindkey '^?' _typo_back; bindkey '^H' _typo_back
add-zle-hook-widget line-pre-redraw _typo_redraw
add-zle-hook-widget line-init _typo_init
add-zle-hook-widget line-finish _typo_finish
add-zsh-hook precmd _typo_precmd
'''
_TYPO_HOW = """Autocorrect for zsh. A bubble shows the fix above a mistyped word, and space takes it.
Backspace right after puts back what you typed. Enter never changes the line.

Turn it on in this window:   eval "$(cli-kit typo)"
Keep it on:                  echo 'eval "$(cli-kit typo)"' >> ~/.zshrc
Turn it off:                 typo-off"""


def typo():
    """The zsh code for cli-kit typo, as text."""
    return _TYPO_ZSH


def _typo(args):
    if '--help' in args or '-h' in args or (sys.stdout.isatty() and '--shell' not in args):
        print(_TYPO_HOW)
        return 0
    sys.stdout.write(_TYPO_ZSH)
    return 0

_HEAT_ZSH = r'''# Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license.
# cli-kit heat: thermal typing. zsh only.
# Each letter you type takes a color from how fast you are typing, like a thermal camera:
# blue when slow, then purple, red, orange, and yellow when fast. It cools back to normal in about three seconds.
# The cell behind each warm letter is tinted too, like a heat map. Turn the tint off with CLI_KIT_HEAT_GLOW=0.
# Only the color changes. What you type, and what runs, stay exactly the same.
# Pasted text and lines brought back from history stay cool.
# It lasts until you close this window. Turn it off sooner with: heat-off
zmodload zsh/zle zsh/datetime zsh/mathfunc
autoload -Uz add-zle-hook-widget is-at-least
if ! is-at-least 5.9; then print -u2 'cli-kit heat needs zsh 5.9 or newer. This is zsh '$ZSH_VERSION'.'; return 1; fi

typeset -ga _heat_t _heat_h
typeset -g _heat_prev='' _heat_fd=''
typeset -gF _heat_last=0
typeset -g _heat_true=0
[[ $COLORTERM == (truecolor|24bit) ]] && _heat_true=1

# the window's own background color, asked of the terminal once, so the tint can fade into it. Dark grey if it does not answer
typeset -ga _heat_base=(30 30 30)
typeset -g _heat_glow=${CLI_KIT_HEAT_GLOW:-1}
_heat_ask() {
  setopt localoptions extendedglob
  [[ -t 0 && -t 1 && -w /dev/tty ]] || return 0
  local c r=''
  print -n '\e]11;?\a' > /dev/tty
  while read -rs -k 1 -t 0.15 c < /dev/tty; do
    r+=$c
    [[ $c == $'\a' || $r == *$'\e\\' || $#r -gt 48 ]] && break
  done
  if [[ $r == (#b)*rgb:([0-9a-fA-F](#c2))[0-9a-fA-F]#/([0-9a-fA-F](#c2))[0-9a-fA-F]#/([0-9a-fA-F](#c2))* ]]; then
    _heat_base=( $(( 16#$match[1] )) $(( 16#$match[2] )) $(( 16#$match[3] )) )
  fi
  return 0
}
(( _heat_true && _heat_glow )) && _heat_ask

# a temperature from 0 to 1, as a color: reply is red, green, blue
_heat_rgb() {
  local -F t=$1 u
  local -a a b
  if (( t <= .35 )); then a=(110 130 255) b=(176 59 255); (( u = t / .35 ))
  elif (( t <= .6 )); then a=(176 59 255) b=(255 69 58); (( u = (t - .35) / .25 ))
  elif (( t <= .8 )); then a=(255 69 58) b=(255 159 10); (( u = (t - .6) / .2 ))
  else a=(255 159 10) b=(255 229 92); (( u = (t - .8) / .2 )); (( u > 1 )) && u=1
  fi
  reply=( $(( int(a[1] + (b[1] - a[1]) * u) )) $(( int(a[2] + (b[2] - a[2]) * u) )) $(( int(a[3] + (b[3] - a[3]) * u) )) )
}

# colors every letter that is still warm, and tints the cell behind it like a heat map. Returns 0 while anything is warm
_heat_paint() {
  local -F now=$EPOCHREALTIME k kn a w
  local -i i n=$#BUFFER hot=0 light=0
  local -a ks
  local spec
  (( _heat_base[1] + _heat_base[2] + _heat_base[3] > 384 )) && light=1
  # zsh stretches a color over letters typed next to it, so ours are tagged and taken out whole each time
  region_highlight=( ${region_highlight:#*memo=cli-kit-heat} )
  for (( i = 1; i <= n; i++ )); do
    k=0
    if (( ${_heat_h[i]:-0} > 0 )); then
      (( k = _heat_h[i] * exp(-(now - _heat_t[i]) / 1.15) ))
      if (( k < .06 )); then _heat_h[i]=0; k=0; fi
    fi
    ks[i]=$k
  done
  for (( i = 1; i <= n; i++ )); do
    k=${ks[i]} kn=0
    (( i > 1 && ks[i-1] > kn )) && kn=${ks[i-1]}
    (( i < n && ks[i+1] > kn )) && kn=${ks[i+1]}
    spec=''
    if (( ! _heat_true )); then
      (( k >= .06 )) || continue
      if (( k < .3 )); then spec='fg=63'; elif (( k < .5 )); then spec='fg=135'; elif (( k < .7 )); then spec='fg=203'; elif (( k < .9 )); then spec='fg=214'; else spec='fg=221'; fi
    elif (( ! _heat_glow )); then
      (( k >= .06 )) || continue
      _heat_rgb $k
      printf -v spec 'fg=#%02x%02x%02x' $reply
    else
      # the cell takes its own heat, and half of a neighbor's, so the tint spills one letter to each side
      (( k < .06 && kn < .12 )) && continue
      if (( k >= .06 )); then
        _heat_rgb $k
        if (( light )); then printf -v spec 'fg=#%02x%02x%02x,' $(( reply[1] * 55 / 100 )) $(( reply[2] * 55 / 100 )) $(( reply[3] * 55 / 100 ))
        else printf -v spec 'fg=#%02x%02x%02x,' $(( reply[1] + (255 - reply[1]) * 7 / 10 )) $(( reply[2] + (255 - reply[2]) * 7 / 10 )) $(( reply[3] + (255 - reply[3]) * 7 / 10 )); fi
      fi
      (( a = k > kn * .5 ? k : kn * .5, w = k > kn ? k : kn ))
      _heat_rgb $w
      (( a *= .5 ))
      spec+="bg=#${(l:2::0:)$(( [##16] int(_heat_base[1] + (reply[1] - _heat_base[1]) * a) ))}${(l:2::0:)$(( [##16] int(_heat_base[2] + (reply[2] - _heat_base[2]) * a) ))}${(l:2::0:)$(( [##16] int(_heat_base[3] + (reply[3] - _heat_base[3]) * a) ))}"
    fi
    region_highlight+=( "$(( i - 1 )) $i $spec memo=cli-kit-heat" )
    hot=1
  done
  (( hot ))
}

# while letters are warm, the line is repainted about 14 times a second so they cool smoothly
_heat_start() {
  [[ -n $_heat_fd ]] && return
  exec {_heat_fd}< <(while sleep 0.07; do print; done)
  zle -F -w $_heat_fd _heat_tick
}
_heat_stop() {
  [[ -n $_heat_fd ]] || return
  zle -F $_heat_fd 2>/dev/null
  exec {_heat_fd}<&-
  _heat_fd=''
}
_heat_tick() {
  local l
  if ! read -r -u $1 l 2>/dev/null; then _heat_stop; return; fi
  _heat_paint || _heat_stop
  zle -R
}

# before each redraw: find what changed in the line. One new letter is typing, and takes the heat of your speed
_heat_redraw() {
  if [[ $BUFFER != $_heat_prev ]]; then
    local -i n=$#BUFFER m=$#_heat_prev p=0 s=0 i mid
    while (( p < n && p < m )) && [[ ${BUFFER[p+1]} == ${_heat_prev[p+1]} ]]; do (( p++ )); done
    while (( s < n - p && s < m - p )) && [[ ${BUFFER[n-s]} == ${_heat_prev[m-s]} ]]; do (( s++ )); done
    local -F now=$EPOCHREALTIME h=0
    (( mid = n - p - s ))
    if (( mid == 1 && m - p - s == 0 )); then
      (( h = .3 + (.24 - (now - _heat_last)) / .2 * .7 ))
      (( h > 1 )) && h=1
      (( h < .3 )) && h=.3
      _heat_last=$now
    fi
    local -a nt nh
    (( p )) && nt=( ${_heat_t[1,p]} ) nh=( ${_heat_h[1,p]} )
    for (( i = 0; i < mid; i++ )); do nt+=( $now ); nh+=( $h ); done
    (( s )) && nt+=( ${_heat_t[m-s+1,m]} ) && nh+=( ${_heat_h[m-s+1,m]} )
    _heat_t=( $nt )
    _heat_h=( $nh )
    _heat_prev=$BUFFER
  fi
  _heat_paint && _heat_start
  return 0
}
_heat_init() { _heat_t=() _heat_h=() _heat_prev=''; return 0 }
# the line that runs is left in its normal color
_heat_finish() { _heat_stop; _heat_h=(); region_highlight=( ${region_highlight:#*memo=cli-kit-heat} ); zle -R; return 0 }

zle -N _heat_tick
add-zle-hook-widget line-pre-redraw _heat_redraw
add-zle-hook-widget line-init _heat_init
add-zle-hook-widget line-finish _heat_finish

heat-off() {
  _heat_stop
  add-zle-hook-widget -d line-pre-redraw _heat_redraw
  add-zle-hook-widget -d line-init _heat_init
  add-zle-hook-widget -d line-finish _heat_finish
  zle -D _heat_tick 2>/dev/null
  unfunction _heat_ask _heat_rgb _heat_paint _heat_start _heat_stop _heat_tick _heat_redraw _heat_init _heat_finish heat-off 2>/dev/null
  unset _heat_t _heat_h _heat_prev _heat_fd _heat_last _heat_true _heat_base _heat_glow
}
'''
_HEAT_HOW = """Thermal typing for zsh. Each letter takes a color from how fast you type, like a thermal camera:
blue when slow, then purple, red, orange, and yellow when fast. It cools back to normal in about three seconds.
Only the color changes. What you type, and what runs, stay the same.

Turn it on in this window:   eval "$(cli-kit heat)"
Keep it on:                  echo 'eval "$(cli-kit heat)"' >> ~/.zshrc
Turn it off:                 heat-off"""


def heat():
    """The zsh code for cli-kit heat, thermal typing, as text."""
    return _HEAT_ZSH


def _heat(args):
    if '--help' in args or '-h' in args or (sys.stdout.isatty() and '--shell' not in args):
        print(_HEAT_HOW)
        return 0
    sys.stdout.write(_HEAT_ZSH)
    return 0


# ---- trail: your day in the terminal, as a map. Every folder you worked in today is a stop; pick one and jump back ----
_TRAIL_ZSH = r'''# cli-kit trail: notes the time, the folder, and the command each time you run one, on this machine only
zmodload zsh/datetime
autoload -Uz add-zsh-hook
_cli_kit_trail_note() { print -r -- "$EPOCHSECONDS"$'\t'"$PWD"$'\t'"${1//$'\n'/ }" >> "${CLI_KIT_TRAIL:-$HOME/.cli-kit-trail}" }
add-zsh-hook preexec _cli_kit_trail_note
trail() { if (( $# )); then command cli-kit trail "$@"; return; fi; local d; d="$(command cli-kit trail --pick)" && [[ -n "$d" ]] && cd -- "$d" }
'''


def _trail_file():
    return os.environ.get('CLI_KIT_TRAIL') or os.path.join(os.path.expanduser('~'), '.cli-kit-trail')


def trail_read(text, since=0):
    """The notes file as entries [{'t', 'dir', 'cmd'}]. since is the earliest time to keep, in seconds."""
    out = []
    for line in str(text).split('\n'):
        a = line.find('\t')
        b = line.find('\t', a + 1)
        if a < 0 or b < 0:
            continue
        try:
            t = float(line[:a])
        except ValueError:
            continue
        if not t >= since:
            continue
        out.append({'t': int(t) if t == int(t) else t, 'dir': line[a + 1:b], 'cmd': line[b + 1:]})
    return out


def trail_stops(entries):
    """Commands in a row in the same folder are one stop: [{'t', 'dir', 'count', 'cmds'}]."""
    stops = []
    for e in entries:
        if stops and stops[-1]['dir'] == e['dir']:
            stops[-1]['count'] += 1
            stops[-1]['cmds'].append(e['cmd'])
        else:
            stops.append({'t': e['t'], 'dir': e['dir'], 'count': 1, 'cmds': [e['cmd']]})
    return stops


def _trail_clock(t):
    d = time.localtime(t)
    return '%d:%02d' % (d.tm_hour % 12 or 12, d.tm_min)


def _trail_short(d, home):
    if home and d == home:
        return '~'
    if home and d.startswith(home + '/'):
        return d[len(home) + 1:]
    return d


def _trail_fit(s, n):
    if len(s) <= n:
        return s
    return s[:max(0, n)] if n < 2 else '…' + s[len(s) - n + 1:]


def _trail_recent(cmds, n):
    seen = []
    for c in reversed(cmds):
        if len(seen) >= 3:
            break
        c = c.strip()
        if c and c not in seen:
            seen.insert(0, c)
    while len(seen) > 1 and len(' · '.join(seen)) > n:
        seen.pop(0)
    s = ' · '.join(seen)
    return s if len(s) <= n else s[:max(0, n - 1)] + '…'


def trail(stops, selected=-1, home='', color=True, width=44, clock=None, max_stops=9):
    """The map as lines of text. selected is the stop under the cursor, or -1 for none."""
    clock = clock or _trail_clock
    tone = (lambda t, c: '\x1b[%sm%s\x1b[0m' % (c, t)) if color else (lambda t, c: t)
    total = sum(s['count'] for s in stops)
    W = max(30, width) - (2 if color else 0)   # in color, one space each side, so the bar under the cursor has room
    first = max(0, min(len(stops) - max_stops, len(stops) - max_stops if selected < 0 else selected - (max_stops >> 1)))
    shown = stops[first:first + max_stops]
    right = '%d %s' % (total, 'command' if total == 1 else 'commands')
    pad = ' ' if color else ''
    lines = [pad + tone('today', 2) + ' ' * max(1, W - 5 - len(right)) + tone(right, 2)]
    if first > 0:
        lines.append(pad + tone(' ' * 7 + '┆  %d earlier' % first, 2))
    for k, s in enumerate(shown):
        i = first + k
        sel = i == selected
        when = clock(s['t'])
        n = str(s['count'])
        name = _trail_fit(_trail_short(s['dir'], home), W - 11 - len(n) - 1)
        gap = ' ' * max(1, W - 10 - len(name) - len(n))
        row = ' ' * (5 - len(when)) + when + '  ●  ' + name + gap + n
        if not color:
            lines.append('>' + row[1:] if sel else row)
        else:
            lines.append('\x1b[7m ' + row[:7] + '●  \x1b[1m' + name + '\x1b[22m' + gap + n + ' \x1b[0m' if sel else ' \x1b[2m' + row[:7] + '\x1b[22m\x1b[38;5;33m●\x1b[39m  ' + name + gap + '\x1b[2m' + n + '\x1b[22m\x1b[0m')
        if sel:
            lines.append(pad + tone(' ' * 7, 2) + tone('│' if i < len(stops) - 1 else ' ', '38;5;33') + tone('  ' + _trail_recent(s['cmds'], W - 10), 2))
        elif k < len(shown) - 1:
            lines.append(pad + ' ' * 7 + tone('│', '38;5;33'))
    return lines


def _trail_demo():
    t0 = int(time.mktime(time.localtime()[:3] + (9, 12, 0, 0, 0, -1)))
    H = '/Users/ben'
    at = lambda h, m: t0 + (h - 9) * 3600 + (m - 12) * 60
    many = lambda t, d, n, cmds: [{'t': t + i * 20, 'dir': d, 'cmd': cmds[i % len(cmds)]} for i in range(n)]
    return H, (many(at(9, 12), H, 3, ['ls', 'git status', 'cd acme-site']) + many(at(9, 20), H + '/acme-site', 11, ['npm install', 'npm run dev', 'git commit'])
               + many(at(11, 45), H + '/Downloads', 2, ['ls', 'open logo.png']) + many(at(12, 30), H + '/cli-kit', 24, ['git pull', 'npm test', 'git push'])
               + many(at(14, 40), H + '/acme-site/src', 8, ['ls', 'code .', 'git diff']))


def _trail_pick(stops, ui, home, color):
    """The map on the screen: up and down pick a stop, Enter chooses it. Gives back the stop's folder, or '' when cancelled."""
    import termios
    import tty
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)
    sel, up = len(stops) - 1, 0
    hint = '↑ ↓ pick   enter go there   q close'
    try:
        tty.setcbreak(fd)
        ui.write('\x1b[?25l')
        while True:
            try:
                cols = os.get_terminal_size(ui.fileno()).columns
            except OSError:
                cols = 80
            lines = trail(stops, selected=sel, home=home, color=color, width=min(44, cols - 1)) + ['\x1b[2m ' + hint + '\x1b[0m' if color else hint]
            ui.write(('\x1b[%dA\r' % up if up else '') + ''.join(l + '\x1b[K\n' for l in lines) + '\x1b[J')
            ui.flush()
            up = len(lines)
            while True:
                try:
                    k = os.read(fd, 16).decode('utf-8', 'replace')
                except KeyboardInterrupt:
                    k = '\x03'
                if k in ('', '\x03', 'q', '\x1b'):
                    return ''
                if k in ('\r', '\n'):
                    return stops[sel]['dir']
                if k in ('\x1b[A', '\x1bOA', 'k'):
                    sel = max(0, sel - 1)
                    break
                if k in ('\x1b[B', '\x1bOB', 'j'):
                    sel = min(len(stops) - 1, sel + 1)
                    break
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
        ui.write('\x1b[%dA\r\x1b[J\x1b[?25h' % up if up else '\x1b[?25h')
        ui.flush()


def _trail(args):
    if args[:1] == ['init']:
        sys.stdout.write(_TRAIL_ZSH)
        return 0
    if args[:1] == ['clear']:
        try:
            os.unlink(_trail_file())
        except OSError:
            pass
        print('Trail cleared.')
        return 0
    demo, picking = '--demo' in args, '--pick' in args
    ui = sys.stderr if picking else sys.stdout
    color = ui.isatty() and not os.environ.get('NO_COLOR')
    if demo:
        home, entries = _trail_demo()
    else:
        home = os.path.expanduser('~')
        today = int(time.mktime(time.localtime()[:3] + (0, 0, 0, 0, 0, -1)))
        try:
            with open(_trail_file(), encoding='utf-8', errors='replace') as f:
                entries = trail_read(f.read(), today)
        except OSError:
            entries = []
    stops = trail_stops(entries)
    if not stops:
        ui.write('Nothing on the trail yet today.\nAdd this line to ~/.zshrc, open a new window, and run a few commands:\n\n  eval "$(cli-kit trail init)"\n')
        return 1 if picking else 0
    if not ui.isatty() or not sys.stdin.isatty():
        ui.write('\n'.join(trail(stops, home=home, color=color)) + '\n')
        return 0
    d = _trail_pick(stops, ui, home, color)
    if not d:
        return 1 if picking else 0
    ok = '\x1b[32m✔\x1b[0m ' if color else '✔ '
    if picking:
        ui.write(ok + 'back in ' + _trail_short(d, home) + '\n')
        ui.flush()
        sys.stdout.write(d + '\n')
        return 0
    tip = '' if demo else ('\x1b[2m' if color else '') + 'To have Enter take you there, add  eval "$(cli-kit trail init)"  to ~/.zshrc and run  trail' + ('\x1b[0m' if color else '') + '\n'
    ui.write(ok + d + '\n' + tip)
    return 0


# ---- cursor: the cursor is the loader. It rounds into a ring while a command runs, then lands as a check ----
_CURSOR_MORPH = ['█', '▆', '■', '●']
_CURSOR_RING = ['◐', '◓', '◑', '◒']
_CURSOR_TICK = 0.1


def cursor(seconds):
    """The one character to show, this long after Enter: a block, shrinking to a dot, then a ring that turns."""
    i = max(0, int(math.floor(seconds / _CURSOR_TICK + 1e-9)))
    return _CURSOR_MORPH[i] if i < len(_CURSOR_MORPH) else _CURSOR_RING[(i - len(_CURSOR_MORPH)) % len(_CURSOR_RING)]


def _cursor_took(s):
    if s < 0.95:
        return str(max(1, math.floor(s * 10 + 0.5)) / 10) + 's'
    if s < 59.5:
        return '%ds' % math.floor(s + 0.5)
    return '%dm %ds' % (math.floor((s + 0.5) / 60), math.floor(s + 0.5) % 60)


def cursor_done(code, seconds, color=True):
    """The line it lands on: ✔ done in 3s, or ✘ failed after 3s, exit 1."""
    ok = code == 0
    mark = '✔' if ok else '✘'
    text = 'done in ' + _cursor_took(seconds) if ok else 'failed after ' + _cursor_took(seconds) + ', exit ' + str(code)
    return '\x1b[%dm%s\x1b[0m %s' % (32 if ok else 31, mark, text) if color else mark + ' ' + text


def cursor_run(cmd, sample=0):
    """Runs the command with the cursor as its loader. cmd is a list, or a string for the shell. Gives back {'code', 'seconds'}."""
    ui = sys.stderr
    tty = ui.isatty()
    color = tty and not os.environ.get('NO_COLOR')
    t0 = time.time()
    lock = threading.Lock()
    st = {'fresh': True, 'shown': False}

    def clear():
        if st['shown']:
            ui.write('\r\x1b[K')
            ui.flush()
            st['shown'] = False

    def draw():
        with lock:
            if tty and st['fresh']:
                ui.write('\r' + cursor(time.time() - t0) + '\r')
                ui.flush()
                st['shown'] = True

    def pump(pipe, fd):
        while True:
            chunk = os.read(pipe.fileno(), 65536)
            if not chunk:
                return
            with lock:
                clear()
                os.write(fd, chunk)
                st['fresh'] = chunk.endswith(b'\n')

    code, proc, threads = 0, None, []
    if tty:
        ui.write('\x1b[?25l')
        draw()
    try:
        if not sample:
            try:
                proc = subprocess.Popen(cmd, shell=isinstance(cmd, str), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            except FileNotFoundError:
                with lock:
                    clear()
                sys.stderr.write('cli-kit cursor: command not found: %s\n' % (cmd if isinstance(cmd, str) else cmd[0]))
                code = 127
            if proc:
                threads = [threading.Thread(target=pump, args=(proc.stdout, 1), daemon=True), threading.Thread(target=pump, args=(proc.stderr, 2), daemon=True)]
                for t in threads:
                    t.start()
        while (sample and time.time() - t0 < sample) or (proc and proc.poll() is None):
            try:
                time.sleep(_CURSOR_TICK)
            except KeyboardInterrupt:
                st['fresh'] = False   # Ctrl-C goes to the command; this waits for it to stop and then says so, on a line of its own
            draw()
        if proc:
            for t in threads:
                t.join(1)
            code = proc.returncode if proc.returncode >= 0 else 128 - proc.returncode
    finally:
        seconds = time.time() - t0
        with lock:
            clear()
            if tty:
                ui.write(('' if st['fresh'] else '\n') + cursor_done(code, seconds, color) + '\n\x1b[?25h')
                ui.flush()
    return {'code': code, 'seconds': seconds}


def _cursor(args):
    args = args[1:] if args[:1] == ['--'] else args
    if args[:1] in (['--help'], ['-h']):
        print('The cursor is the loader: it rounds into a ring while a command runs, then lands as a check.\n\n  cli-kit cursor npm run build     run a command with it\n  cli-kit cursor                   a three second sample')
        return 0
    if args:
        return cursor_run(args)['code']
    if not sys.stderr.isatty():
        print(' '.join(_CURSOR_MORPH + _CURSOR_RING) + '\n' + cursor_done(0, 3, False))
        return 0
    return cursor_run(None, sample=3)['code']


# ---- snow: it's snowing in the terminal. Snow falls around a command's output and settles on top of the letters ----
_SNOW_CAP = ['▁', '▂', '▃']
_SNOW_FLAKE = ['·', '•', '*']
_SNOW_TICK = 0.1
_SNOW_M = 2147483647
_SNOW_STRIP = re.compile(r'\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07\x1b]*(\x07|\x1b\\)|\x1b[()][A-Za-z0-9]|\r')


def _snow_untab(s):
    o = ''
    for ch in s:
        o += ' ' * (8 - len(o) % 8) if ch == '\t' else ch
    return o


def _snow_rnd(st):
    st['seed'] = st['seed'] * 48271 % _SNOW_M
    return st['seed'] / _SNOW_M


def _snow_grid(lines, width, height):
    top = min(2, max(0, height - 1))
    room = max(0, height - top)
    text = lines[max(0, len(lines) - room):]
    rows = []
    for r in range(height):
        row = list(_snow_untab(_SNOW_STRIP.sub('', str(text[r - top]))))[:width] if r >= top and r - top < len(text) else []
        rows.append(row + [' '] * (width - len(row)))
    return rows


def snow_start(lines=(), width=80, height=24, seed=1):
    """A screen of text with no snow yet."""
    return {'w': width, 'h': height, 'rows': _snow_grid(list(lines), width, height), 'flakes': [], 'caps': {}, 'seed': seed % _SNOW_M or 1, 'tick': 0}


def snow_text(st, lines):
    """Swaps the text under the snow, for output that is still arriving."""
    st['rows'] = _snow_grid(list(lines), st['w'], st['h'])
    for k in list(st['caps']):
        r, c = k // st['w'], k % st['w']
        if st['rows'][r][c] != ' ' or (r + 1 < st['h'] and st['rows'][r + 1][c] == ' '):
            del st['caps'][k]
    st['flakes'] = [f for f in st['flakes'] if st['rows'][max(0, int(math.floor(f['y'])))][f['x']] == ' ']
    return st


def _snow_solid(st, r, c):
    return r >= st['h'] or st['rows'][r][c] != ' '


def snow_step(st):
    """A tenth of a second later: new flakes, each one a little lower, some settled."""
    st['tick'] += 1
    born = st['tick'] * st['w'] // 28 - (st['tick'] - 1) * st['w'] // 28
    for _ in range(born):
        x = int(_snow_rnd(st) * st['w'])
        v = 0.3 + 0.5 * _snow_rnd(st)
        k = int(_snow_rnd(st) * 3)
        if not _snow_solid(st, 0, x):
            st['flakes'].append({'x': x, 'y': -1, 'v': v, 'k': k})
    keep = []
    for f in st['flakes']:
        d = _snow_rnd(st)
        row = int(math.floor(f['y']))
        if d < 0.08 and row >= 0:
            nx = f['x'] + (-1 if d < 0.04 else 1)
            if 0 <= nx < st['w'] and not _snow_solid(st, row, nx):
                f['x'] = nx
        to = f['y'] + f['v']
        landed = False
        for r in range(max(0, row + 1), int(math.floor(to)) + 1):
            if _snow_solid(st, r, f['x']):
                if r >= 1:
                    key = (r - 1) * st['w'] + f['x']
                    st['caps'][key] = min(6, st['caps'].get(key, 0) + 1)
                landed = True
                break
        if not landed:
            f['y'] = to
            keep.append(f)
    st['flakes'] = keep
    return st


def snow_draw(st, color=False):
    """The screen as lines of text."""
    snow = [{} for _ in st['rows']]
    for f in st['flakes']:
        r = int(math.floor(f['y']))
        if 0 <= r < st['h']:
            snow[r][f['x']] = _SNOW_FLAKE[f['k']]
    for k, n in st['caps'].items():
        snow[k // st['w']][k % st['w']] = _SNOW_CAP[2 if n >= 6 else 1 if n >= 3 else 0]
    lines = []
    for r, row in enumerate(st['rows']):
        s = ''
        for c in range(st['w']):
            ch = snow[r].get(c)
            s += row[c] if not ch or row[c] != ' ' else ch if not color else '\x1b[2m·\x1b[22m' if ch == '·' else '\x1b[97m%s\x1b[39m' % ch
        lines.append(s if color else s.rstrip(' '))
    return lines


def snow_run(cmd=None, seconds=0):
    """Runs the command, or reads piped text, and lets it snow until a key is pressed. Gives back the command's exit code."""
    out = sys.stdout
    piped = not cmd and not sys.stdin.isatty()
    if not out.isatty():   # nowhere to snow: pass the output through
        if piped:
            data = sys.stdin.buffer.read()
            out.flush()
            os.write(out.fileno(), data)
            return 0
        if not cmd:
            return 0
        try:
            return subprocess.call(cmd)
        except FileNotFoundError:
            sys.stderr.write('cli-kit snow: command not found: %s\n' % cmd[0])
            return 127
    import select
    color = not os.environ.get('NO_COLOR')

    def size():
        try:
            z = os.get_terminal_size(out.fileno())
            return z.columns, z.lines
        except OSError:
            return 80, 24

    chunks, lock, state = [], threading.Lock(), {'ended': not cmd and not piped, 'dirty': False}
    proc, code, failed, keys, saved = None, 0, '', None, None

    def pump(fd, last):
        while True:
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                chunk = b''
            if not chunk:
                break
            with lock:
                chunks.append(chunk)
                state['dirty'] = True
        if last:
            state['ended'] = True

    if cmd:
        try:
            proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, COLUMNS=str(size()[0])))
        except FileNotFoundError:
            sys.stderr.write('cli-kit snow: command not found: %s\n' % cmd[0])
            return 127
        threading.Thread(target=pump, args=(proc.stdout.fileno(), True), daemon=True).start()
    elif piped:
        threading.Thread(target=pump, args=(sys.stdin.fileno(), True), daemon=True).start()
    try:
        import termios, tty
        keys = os.open('/dev/tty', os.O_RDONLY)
        saved = termios.tcgetattr(keys)
        tty.setcbreak(keys)
    except Exception:
        keys = None
    lines, dims = [], size()
    st = snow_start(lines, dims[0], dims[1], int(time.time() * 1000) % _SNOW_M or 1)
    out.write('\x1b[?1049h\x1b[?25l\x1b[2J')
    try:
        while True:
            if keys is not None:
                if select.select([keys], [], [], _SNOW_TICK)[0]:
                    os.read(keys, 64)
                    break
            else:
                time.sleep(_SNOW_TICK)
            if size() != dims:
                dims = size()
                st = snow_start(lines, dims[0], dims[1], st['seed'])
                out.write('\x1b[2J')
            with lock:
                if state['dirty']:
                    state['dirty'] = False
                    lines = b''.join(chunks).decode('utf-8', 'replace').split('\n')
                    if lines and lines[-1] == '':
                        lines.pop()
                    snow_text(st, lines)
            snow_step(st)
            out.write('\x1b[H' + '\r\n'.join(snow_draw(st, color)))
            out.flush()
            if seconds and st['tick'] * _SNOW_TICK >= seconds and state['ended']:
                break
    except KeyboardInterrupt:
        pass
    finally:
        if keys is not None:
            termios.tcsetattr(keys, termios.TCSADRAIN, saved)
            os.close(keys)
        if proc and proc.poll() is None and not state['ended']:
            proc.kill()
        out.write('\x1b[?1049l\x1b[?25h')
        out.flush()
        with lock:
            os.write(out.fileno(), b''.join(chunks))
    if proc:
        proc.wait()
        code = proc.returncode if proc.returncode >= 0 else 128 - proc.returncode
    return code


def _snow(args):
    seconds = 0
    if args[:1] in (['--help'], ['-h']):
        print("It's snowing in the terminal: snow falls around a command's output and settles on top of the letters.\n\n  cli-kit snow cal            run a command and let it snow on what it prints. Any key stops it\n  git log | cli-kit snow      or pipe text in. Ctrl-C stops it\n  cli-kit snow                only snow\n  cli-kit snow --seconds 10   stop by itself after ten seconds")
        return 0
    if args[:1] == ['--seconds']:
        try:
            seconds = max(0, float(args[1]))
        except (IndexError, ValueError):
            seconds = 0
        args = args[2:]
    if args[:1] == ['--']:
        args = args[1:]
    return snow_run(args or None, seconds)


# ---- globe: a globe for network requests. It turns while the request is out, then stops on the city the reply came from ----
# land, on a grid of 48 by 24 squares, 7.5 degrees each, from 180 west and 90 north: per row, the runs of squares that are land
_GLOBE_LAND = [[], [[11, 13], [15, 21], [26, 26], [37, 37]], [[2, 5], [7, 13], [17, 21], [26, 27], [30, 47]], [[2, 10], [13, 15], [17, 18], [21, 21], [25, 47]], [[3, 3], [7, 11], [13, 15], [23, 23], [25, 42], [45, 45]], [[7, 15], [23, 43]], [[7, 14], [23, 29], [31, 42]], [[8, 13], [23, 40], [42, 42]], [[9, 10], [13, 13], [22, 40]], [[10, 12], [13, 14], [22, 31], [34, 35], [36, 38], [40, 40]], [[12, 12], [14, 15], [22, 30], [34, 34], [37, 38], [40, 40]], [[14, 17], [23, 30], [34, 34], [37, 39]], [[13, 19], [25, 29], [37, 40], [42, 43]], [[14, 19], [26, 29], [38, 39], [41, 43]], [[14, 18], [26, 30], [40, 43]], [[14, 17], [26, 28], [30, 30], [39, 44]], [[14, 16], [26, 27], [39, 40], [42, 44]], [[14, 15], [43, 43], [46, 47]], [[14, 15], [46, 46]], [[14, 14]], [[15, 16], [30, 43]], [[0, 47]], [[0, 47]], [[0, 47]]]
_GLOBE_PLACES = 'IAD|Ashburn|VA|USA|39|-77.5;EWR|Newark|NJ|USA|40.7|-74.2;JFK|Manhattan|NY|USA|40.75|-74;LGA|Manhattan|NY|USA|40.75|-74;BOS|Boston|MA|USA|42.4|-71;PHL|Philadelphia|PA|USA|39.9|-75.2;ATL|Atlanta|GA|USA|33.6|-84.4;MIA|Miami|FL|USA|25.8|-80.3;ORD|Chicago|IL|USA|42|-87.9;MSP|Minneapolis|MN|USA|44.9|-93.2;DEN|Denver|CO|USA|39.9|-104.7;DFW|Dallas|TX|USA|32.9|-97;IAH|Houston|TX|USA|30|-95.3;PHX|Phoenix|AZ|USA|33.4|-112;LAX|Los Angeles|CA|USA|33.9|-118.4;SJC|San Jose|CA|USA|37.4|-121.9;SFO|San Francisco|CA|USA|37.6|-122.4;SEA|Seattle|WA|USA|47.4|-122.3;PDX|Portland|OR|USA|45.6|-122.6;CLE|Cleveland|OH|USA|41.4|-81.8;CMH|Columbus|OH|USA|40|-82.9;SLC|Salt Lake City|UT|USA|40.8|-112;LAS|Las Vegas|NV|USA|36.1|-115.2;BNA|Nashville|TN|USA|36.1|-86.7;DTW|Detroit|MI|USA|42.2|-83.4;PIT|Pittsburgh|PA|USA|40.5|-80.2;MCI|Kansas City|MO|USA|39.3|-94.7;STL|St. Louis|MO|USA|38.7|-90.4;CLT|Charlotte|NC|USA|35.2|-80.9;TPA|Tampa|FL|USA|28|-82.5;HNL|Honolulu|HI|USA|21.3|-157.9;YYZ|Toronto|ON|Canada|43.7|-79.6;YUL|Montreal|QC|Canada|45.5|-73.7;YVR|Vancouver|BC|Canada|49.2|-123.2;MEX|Mexico City||Mexico|19.4|-99.1;QRO|Querétaro||Mexico|20.6|-100.2;GRU|São Paulo||Brazil|-23.4|-46.5;GIG|Rio de Janeiro||Brazil|-22.8|-43.2;EZE|Buenos Aires||Argentina|-34.8|-58.5;SCL|Santiago||Chile|-33.4|-70.8;BOG|Bogotá||Colombia|4.7|-74.1;LIM|Lima||Peru|-12|-77.1;LHR|London||UK|51.5|-0.5;MAN|Manchester||UK|53.4|-2.3;DUB|Dublin||Ireland|53.4|-6.3;AMS|Amsterdam||Netherlands|52.3|4.8;FRA|Frankfurt||Germany|50|8.6;MUC|Munich||Germany|48.4|11.8;DUS|Düsseldorf||Germany|51.3|6.8;HAM|Hamburg||Germany|53.6|10;BER|Berlin||Germany|52.4|13.5;TXL|Berlin||Germany|52.6|13.3;CDG|Paris||France|49|2.5;MRS|Marseille||France|43.4|5.2;MAD|Madrid||Spain|40.5|-3.6;BCN|Barcelona||Spain|41.3|2.1;LIS|Lisbon||Portugal|38.8|-9.1;MXP|Milan||Italy|45.6|8.7;FCO|Rome||Italy|41.8|12.2;ZRH|Zurich||Switzerland|47.5|8.5;GVA|Geneva||Switzerland|46.2|6.1;VIE|Vienna||Austria|48.1|16.6;PRG|Prague||Czechia|50.1|14.3;WAW|Warsaw||Poland|52.2|21;BRU|Brussels||Belgium|50.9|4.5;CPH|Copenhagen||Denmark|55.6|12.6;ARN|Stockholm||Sweden|59.6|17.9;OSL|Oslo||Norway|60.2|11.1;HEL|Helsinki||Finland|60.3|24.9;ATH|Athens||Greece|37.9|23.9;IST|Istanbul||Türkiye|41.3|28.7;OTP|Bucharest||Romania|44.6|26.1;BUD|Budapest||Hungary|47.4|19.3;SOF|Sofia||Bulgaria|42.7|23.4;KBP|Kyiv||Ukraine|50.3|30.9;DXB|Dubai||UAE|25.3|55.4;TLV|Tel Aviv||Israel|32|34.9;DOH|Doha||Qatar|25.3|51.6;RUH|Riyadh||Saudi Arabia|25|46.7;BAH|Manama||Bahrain|26.3|50.6;JNB|Johannesburg||South Africa|-26.1|28.2;CPT|Cape Town||South Africa|-34|18.6;LOS|Lagos||Nigeria|6.6|3.3;NBO|Nairobi||Kenya|-1.3|36.9;CAI|Cairo||Egypt|30.1|31.4;BOM|Mumbai||India|19.1|72.9;DEL|Delhi||India|28.6|77.1;MAA|Chennai||India|13|80.2;BLR|Bengaluru||India|13.2|77.7;HYD|Hyderabad||India|17.2|78.4;SIN|Singapore||Singapore|1.4|104;KUL|Kuala Lumpur||Malaysia|2.7|101.7;BKK|Bangkok||Thailand|13.7|100.7;CGK|Jakarta||Indonesia|-6.1|106.7;MNL|Manila||Philippines|14.5|121;HKG|Hong Kong||China|22.3|113.9;TPE|Taipei||Taiwan|25.1|121.2;NRT|Tokyo||Japan|35.8|140.4;HND|Tokyo||Japan|35.5|139.8;KIX|Osaka||Japan|34.4|135.2;ICN|Seoul||South Korea|37.5|126.4;SGN|Ho Chi Minh City||Vietnam|10.8|106.7;HAN|Hanoi||Vietnam|21.2|105.8;SYD|Sydney||Australia|-33.9|151.2;MEL|Melbourne||Australia|-37.7|144.8;BNE|Brisbane||Australia|-27.4|153.1;PER|Perth||Australia|-31.9|116;AKL|Auckland||New Zealand|-37|174.8'
_GLOBE_WHERE = {}
for _p in _GLOBE_PLACES.split(';'):
    _c = _p.split('|')
    _GLOBE_WHERE[_c[0]] = {'code': _c[0], 'city': _c[1], 'region': _c[2], 'country': _c[3], 'name': ', '.join(x for x in (_c[1], _c[2], _c[3]) if x), 'lat': float(_c[4]), 'lon': float(_c[5])}
_GLOBE_STATUS = { 200: 'OK', 201: 'Created', 202: 'Accepted', 204: 'No Content', 301: 'Moved Permanently', 302: 'Found', 304: 'Not Modified', 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found', 405: 'Method Not Allowed', 429: 'Too Many Requests', 500: 'Internal Server Error', 502: 'Bad Gateway', 503: 'Service Unavailable', 504: 'Gateway Timeout' }
_GLOBE_RAD = math.pi / 180
_GLOBE_BIT = [[1, 2, 4, 64], [8, 16, 32, 128]]
_GLOBE_TICK = 0.08


def _globe_land(lat, lon):
    r = min(23, max(0, int(math.floor((90 - lat) / 7.5))))
    c = int(math.floor((lon + 180) / 7.5)) % 48
    return any(a <= c <= b for a, b in _GLOBE_LAND[r])


def globe(lon=0, lat=0, size=16, mark=None, color=False):
    """The globe as lines of braille dots, facing this longitude and latitude: size characters wide and half as many tall."""
    W = max(4, size - size % 2)
    H, D = W // 2, W * 2
    R = D / 2
    cells = [0] * (W * H)
    sl, cl = math.sin(lat * _GLOBE_RAD), math.cos(lat * _GLOBE_RAD)
    rim = (1 - 1.9 / R) * (1 - 1.9 / R)
    for py in range(D):
        for px in range(D):
            x, y = (px + 0.5 - R) / R, (R - py - 0.5) / R
            rr = x * x + y * y
            if rr > 1:
                continue
            z = math.sqrt(1 - rr)
            wy, wz = y * cl + z * sl, z * cl - y * sl
            if rr > rim or _globe_land(math.asin(max(-1, min(1, wy))) / _GLOBE_RAD, lon + math.atan2(x, wz) / _GLOBE_RAD):
                cells[(py >> 2) * W + (px >> 1)] |= _GLOBE_BIT[px & 1][py & 3]
    at = -1
    if mark:
        p, d = mark['lat'] * _GLOBE_RAD, (mark['lon'] - lon) * _GLOBE_RAD
        x, y0, z0 = math.cos(p) * math.sin(d), math.sin(p), math.cos(p) * math.cos(d)
        y, z = y0 * cl - z0 * sl, y0 * sl + z0 * cl
        if z > 0.05:
            at = min(H - 1, max(0, int(math.floor((R - y * R) / 4)))) * W + min(W - 1, max(0, int(math.floor((x * R + R) / 2))))
    dot = '\x1b[38;5;214m●\x1b[39m' if color else '●'
    return [''.join(dot if r * W + c == at else chr(0x2800 + cells[r * W + c]) for c in range(W)) for r in range(H)]


def globe_where(headers):
    """Where the reply came from, read from its own headers: {'code', 'city', 'region', 'country', 'name', 'lat', 'lon', 'via'}, or None. name reads like Manhattan, NY, USA."""
    h = dict((str(k).lower(), str(v)) for k, v in dict(headers or {}).items())
    tries = [('x-vercel-id', r'^([a-z]{3})\d', 'Vercel'), ('fly-request-id', r'-([a-z]{3})$', 'Fly'), ('cf-ray', r'-([A-Z]{3})$', 'Cloudflare'), ('x-amz-cf-pop', r'^([A-Z]{3})', 'CloudFront'), ('x-served-by', r'-([A-Z]{3})$', 'Fastly')]
    for name, pattern, via in tries:
        if not h.get(name):
            continue
        m = re.search(pattern, h[name].split(',')[-1].strip())
        w = m and _GLOBE_WHERE.get(m.group(1).upper())
        if w:
            return dict(w, via=via)
    return None


def _globe_took(s):
    return '%dms' % max(1, int(math.floor(s * 1000 + 0.5))) if s < 0.9995 else _js_num_1(math.floor(s * 10 + 0.5) / 10) + 's'


def _js_num_1(x):
    return str(int(x)) if x == int(x) else str(x)


def globe_done(status, seconds, color=True):
    """The line it ends on: ✔ 200 OK in 300ms."""
    ok = 200 <= status < 400
    mark = '✔' if ok else '✘'
    text = '%d%s in %s' % (status, ' ' + _GLOBE_STATUS[status] if status in _GLOBE_STATUS else '', _globe_took(seconds))
    return '\x1b[%dm%s\x1b[0m %s' % (32 if ok else 31, mark, text) if color else mark + ' ' + text


def globe_run(url, size=16):
    """Asks the site with the globe turning. Gives back {'status', 'seconds', 'where'}."""
    import urllib.request, urllib.error, urllib.parse, socket
    if not re.match(r'^[a-z]+://', url, re.I):
        url = 'https://' + url
    host = urllib.parse.urlparse(url).netloc
    if not host:
        sys.stderr.write('cli-kit globe: not an address: %s\n' % url)
        return {'status': 0, 'seconds': 0, 'where': None}
    ui = sys.stdout
    tty = ui.isatty()
    color = tty and not os.environ.get('NO_COLOR')
    H = size // 2
    t0 = time.time()
    r = {'status': 0, 'seconds': 0, 'where': None, 'failed': '', 'ready': False}
    dim = (lambda s: '\x1b[2m%s\x1b[22m' % s) if color else (lambda s: s)

    def ask():
        try:
            try:
                res = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'cli-kit'}), timeout=15)
            except urllib.error.HTTPError as e:
                res = e
            r['seconds'] = time.time() - t0
            r['status'] = res.getcode()
            r['where'] = globe_where(dict(res.headers.items()))
            res.close()
        except Exception as e:
            r['seconds'] = time.time() - t0
            reason = getattr(e, 'reason', e)
            r['failed'] = 'no reply after 15s' if isinstance(reason, socket.timeout) else 'no such site: ' + host if isinstance(reason, socket.gaierror) else 'could not reach ' + host
        r['ready'] = True

    t = threading.Thread(target=ask, daemon=True)
    t.start()
    place = lambda: r['where']['name']
    end = lambda c: (('\x1b[31m✘\x1b[0m ' if c else '✘ ') + r['failed']) if r['failed'] else globe_done(r['status'], r['seconds'], c)
    if not tty:
        t.join()
        ui.write('GET ' + host + '\n' + (place() + '\n' if r['where'] else '') + end(False) + '\n')
        return {'status': r['status'], 'seconds': r['seconds'], 'where': r['where']}
    lon, lat, up, got, spin, move = -30.0, 15.0, 0, False, 0, None
    ui.write('\x1b[?25l')
    try:
        while True:
            where = r['where'] if got else None
            text = [''] * H
            m = H >> 1
            text[m - 2] = dim('GET ') + host
            text[m] = dim('connecting' + '.' * (1 + (spin >> 2) % 3)) if not got else ('\x1b[38;5;214m%s\x1b[39m' % place() if color else place()) if where else '' if r['failed'] else dim('the reply does not say where')
            text[m + 1] = end(color) if got and not move else ''
            g = globe(lon, lat, size, where if got and not move else None, color)
            ui.write(('\x1b[%dA\r' % up if up else '') + ''.join(' ' + l + '   ' + text[i] + '\x1b[K\n' for i, l in enumerate(g)))
            ui.flush()
            up = H
            if got and not move:
                break
            time.sleep(_GLOBE_TICK)
            spin += 1
            if r['ready'] and not got and spin >= 8:
                got = True
                if r['where']:
                    to = r['where']['lon']
                    while to > lon:
                        to -= 360
                    move = {'lon': lon, 'lat': lat, 'to': to, 'lat2': max(-50, min(50, r['where']['lat'])) * 0.7, 'n': 0}
            if not got:
                lon -= 6
            elif move:
                move['n'] += 1
                p = move['n'] / 12
                e = 1 - (1 - p) * (1 - p) * (1 - p)
                lon = move['lon'] + (move['to'] - move['lon']) * e
                lat = move['lat'] + (move['lat2'] - move['lat']) * e
                if move['n'] >= 12:
                    move = None
    finally:
        ui.write('\x1b[?25h')
        ui.flush()
    return {'status': r['status'], 'seconds': r['seconds'], 'where': r['where']}


def _globe(args):
    if args[:1] in (['--help'], ['-h']):
        print("A globe for network requests: it turns while the request is out, then stops on the city the reply came from.\n\n  cli-kit globe example.com    ask a site: where the reply came from, the status, and how long it took\n  cli-kit globe                the same for the npm registry\n\nThe city is read from the reply's own headers. Nothing is sent anywhere else to look it up.")
        return 0
    r = globe_run(args[0] if args else 'registry.npmjs.org')
    return 0 if 200 <= r['status'] < 400 else 1 if r['status'] else 2


# ---- sunset: the window's background warms through golden hour, turns to dusk, and cools at night, from your real sunrise and sunset ----
_SUNSET_DARK = {'night': [8, 14, 36], 'dawn': [76, 42, 52], 'gold': [92, 50, 12], 'dusk': [66, 28, 76]}
_SUNSET_LIGHT = {'night': [214, 222, 240], 'dawn': [255, 228, 225], 'gold': [255, 232, 196], 'dusk': [240, 214, 240]}
_SUNSET_ZONES = 'America/New_York|40.7|-74;America/Detroit|42.3|-83;America/Toronto|43.7|-79.4;America/Chicago|41.9|-87.6;America/Denver|39.7|-105;America/Phoenix|33.4|-112.1;America/Los_Angeles|34.1|-118.2;America/Vancouver|49.3|-123.1;America/Anchorage|61.2|-149.9;Pacific/Honolulu|21.3|-157.9;America/Mexico_City|19.4|-99.1;America/Bogota|4.7|-74.1;America/Lima|-12|-77;America/Santiago|-33.4|-70.7;America/Sao_Paulo|-23.5|-46.6;America/Argentina/Buenos_Aires|-34.6|-58.4;America/Halifax|44.6|-63.6;Europe/London|51.5|-0.1;Europe/Dublin|53.3|-6.3;Europe/Lisbon|38.7|-9.1;Europe/Madrid|40.4|-3.7;Europe/Paris|48.9|2.4;Europe/Brussels|50.8|4.4;Europe/Amsterdam|52.4|4.9;Europe/Berlin|52.5|13.4;Europe/Zurich|47.4|8.5;Europe/Rome|41.9|12.5;Europe/Vienna|48.2|16.4;Europe/Prague|50.1|14.4;Europe/Warsaw|52.2|21;Europe/Copenhagen|55.7|12.6;Europe/Stockholm|59.3|18.1;Europe/Oslo|59.9|10.8;Europe/Helsinki|60.2|24.9;Europe/Athens|38|23.7;Europe/Istanbul|41|29;Europe/Kyiv|50.5|30.5;Europe/Bucharest|44.4|26.1;Europe/Moscow|55.8|37.6;Africa/Cairo|30|31.2;Africa/Lagos|6.5|3.4;Africa/Nairobi|-1.3|36.8;Africa/Johannesburg|-26.2|28;Asia/Jerusalem|31.8|35.2;Asia/Dubai|25.2|55.3;Asia/Riyadh|24.7|46.7;Asia/Tehran|35.7|51.4;Asia/Karachi|24.9|67;Asia/Kolkata|22.6|88.4;Asia/Dhaka|23.8|90.4;Asia/Bangkok|13.8|100.5;Asia/Ho_Chi_Minh|10.8|106.7;Asia/Jakarta|-6.2|106.8;Asia/Singapore|1.4|103.8;Asia/Kuala_Lumpur|3.1|101.7;Asia/Manila|14.6|121;Asia/Hong_Kong|22.3|114.2;Asia/Shanghai|31.2|121.5;Asia/Taipei|25|121.6;Asia/Seoul|37.6|127;Asia/Tokyo|35.7|139.7;Australia/Perth|-32|115.9;Australia/Adelaide|-34.9|138.6;Australia/Brisbane|-27.5|153;Australia/Sydney|-33.9|151.2;Australia/Melbourne|-37.8|145;Pacific/Auckland|-36.8|174.8'
_SUNSET_ZSH = '# cli-kit sunset: the window\'s background follows the sun, checked once a minute at the prompt\nzmodload zsh/datetime\nautoload -Uz add-zsh-hook\n_cli_kit_sunset_ask() { [[ -t 0 && -t 1 ]] || return; local r=""; printf \'\\e]11;?\\a\' > /dev/tty; IFS= read -rs -t 0.15 -d $\'\\a\' r < /dev/tty 2>/dev/null; [[ $r == *rgb:* ]] && export CLI_KIT_SUNSET_BASE="${r##*rgb:}" }\n[[ -z $CLI_KIT_SUNSET_BASE ]] && _cli_kit_sunset_ask\n_cli_kit_sunset_at=0\n_cli_kit_sunset() { (( EPOCHSECONDS - _cli_kit_sunset_at < 60 )) && return; _cli_kit_sunset_at=$EPOCHSECONDS; command cli-kit sunset --apply > /dev/tty 2>/dev/null }\nadd-zsh-hook precmd _cli_kit_sunset\nsunset-off() { add-zsh-hook -d precmd _cli_kit_sunset; printf \'\\e]111\\a\' > /dev/tty }\n'


def sun_times(year, month, day, lat, lon):
    """Sunrise and sunset for a date and a place, in minutes after midnight UTC: {'rise', 'set'}."""
    import datetime
    n = datetime.date(year, month, day).timetuple().tm_yday - 1
    g = 2 * math.pi / 365 * n
    eq = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    dec = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g)
    rad = math.pi / 180
    c = math.cos(90.833 * rad) / (math.cos(lat * rad) * math.cos(dec)) - math.tan(lat * rad) * math.tan(dec)
    ha = math.acos(max(-1, min(1, c))) / rad
    return {'rise': 720 - 4 * (lon + ha) - eq, 'set': 720 - 4 * (lon - ha) - eq}


def sunset_tint(minute, rise, set, base=(30, 30, 30)):
    """The phase and the background for a minute of the day: {'name', 'rgb'}."""
    T = _SUNSET_LIGHT if (base[0] * 299 + base[1] * 587 + base[2] * 114) / 1000 > 128 else _SUNSET_DARK
    m = minute % 1440
    keys = [(rise - 40, T['night'], 1), (rise, T['dawn'], 1), (rise + 30, T['dawn'], 0), (set - 60, T['gold'], 0), (set - 15, T['gold'], 1), (set + 15, T['dusk'], 1), (set + 50, T['night'], 1)]
    color, k = T['night'], 1
    for i in range(len(keys) - 1):
        if keys[i][0] <= m < keys[i + 1][0]:
            p = (m - keys[i][0]) / (keys[i + 1][0] - keys[i][0])
            color = [keys[i][1][j] + (keys[i + 1][1][j] - keys[i][1][j]) * p for j in range(3)]
            k = keys[i][2] + (keys[i + 1][2] - keys[i][2]) * p
    name = 'night' if m < rise - 40 else 'sunrise' if m < rise + 30 else 'day' if m < set - 60 else 'golden hour' if m < set else 'dusk' if m < set + 50 else 'night'
    return {'name': name, 'rgb': [int(math.floor(base[i] + (color[i] - base[i]) * (0.85 * k) + 0.5)) for i in range(3)]}


def sunset_strip(rise, set, base=(30, 30, 30), width=40):
    """The whole day as a strip of colored cells."""
    return ''.join('\x1b[48;2;%d;%d;%dm ' % tuple(sunset_tint((i + 0.5) * 1440 / width, rise, set, base)['rgb']) for i in range(width)) + '\x1b[0m'


def sunset_play(now, rise, set, steps=160):
    """The minutes to show when the last 24 hours are played through in this many steps: it lingers around sunrise, and longer around sunset."""
    start = now - 1440
    near = lambda m, a, b: (m - a) % 1440 < b - a
    w = [9 if near(start + k + 0.5, set - 75, set + 55) else 5 if near(start + k + 0.5, rise - 45, rise + 35) else 1 for k in range(1440)]
    total = sum(w)
    out, k, done = [], 0, 0
    for i in range(steps + 1):
        want = total * i / steps
        while k < 1440 and done + w[k] <= want:
            done += w[k]
            k += 1
        out.append(now if k >= 1440 else start + k + (want - done) / w[k])
    return out


def _sunset_clock(minute):
    m = int(math.floor(minute + 0.5)) % 1440
    h = m // 60
    return '%d:%02d %s' % (h % 12 or 12, m % 60, 'AM' if h < 12 else 'PM')


def _sunset_file():
    return os.environ.get('CLI_KIT_SUNSET') or os.path.join(os.path.expanduser('~'), '.cli-kit-sunset')


def _sunset_place():
    try:
        m = re.match(r'\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)', open(_sunset_file()).read())
        if m:
            return float(m.group(1)), float(m.group(2))
    except (OSError, ValueError):
        pass
    zone = os.environ.get('TZ', '')
    if not zone:
        try:
            zone = os.path.realpath('/etc/localtime').split('zoneinfo/')[-1]
        except OSError:
            zone = ''
    for z in _SUNSET_ZONES.split(';'):
        name, lat, lon = z.split('|')
        if name == zone:
            return float(lat), float(lon)
    return 40.0, time.localtime().tm_gmtoff / 240


def _sunset_base():
    m = re.match(r'([0-9a-f]{2,4})/([0-9a-f]{2,4})/([0-9a-f]{2,4})', os.environ.get('CLI_KIT_SUNSET_BASE', ''), re.I)
    return [int(m.group(i)[:2], 16) for i in (1, 2, 3)] if m else [30, 30, 30]


def _sunset_ask():
    """Asks the terminal for its own background, after putting it back, so a tint from an earlier run is not taken for yours."""
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        return None
    try:
        import termios, tty, select
        fd = sys.stdin.fileno()
        saved = termios.tcgetattr(fd)
    except Exception:
        return None
    try:
        tty.setcbreak(fd)
        sys.stdout.write('\x1b]111\x07\x1b]11;?\x07')
        sys.stdout.flush()
        got, end = '', time.time() + 0.2
        while time.time() < end:
            if select.select([fd], [], [], max(0, end - time.time()))[0]:
                got += os.read(fd, 64).decode('latin-1')
                m = re.search(r'rgb:([0-9a-f]{2,4})/([0-9a-f]{2,4})/([0-9a-f]{2,4})', got, re.I)
                if m:
                    return [int(m.group(i)[:2], 16) for i in (1, 2, 3)]
        return None
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)


def _sunset(args):
    out = sys.stdout
    if args[:1] in (['--help'], ['-h']):
        print('Sunset terminal: the background warms through golden hour, turns to dusk, and cools at night, from your real sunrise and sunset.\n\n  eval "$(cli-kit sunset init)"     add to ~/.zshrc to keep the background in step\n  cli-kit sunset                    today\'s times, and the last 24 hours played through\n  cli-kit sunset --at 40.75,-74     say where you are, once\n  cli-kit sunset off                back to your own background')
        return 0
    if args[:1] == ['init']:
        out.write(_SUNSET_ZSH)
        return 0
    if args[:1] == ['off']:
        if out.isatty():
            out.write('\x1b]111\x07')
        return 0
    if '--at' in args:
        i = args.index('--at')
        m = re.match(r'^(-?[\d.]+),(-?[\d.]+)$', args[i + 1] if i + 1 < len(args) else '')
        if not m or abs(float(m.group(1))) > 90 or abs(float(m.group(2))) > 180:
            sys.stderr.write('cli-kit sunset: --at takes latitude,longitude, like 40.75,-74\n')
            return 1
        open(_sunset_file(), 'w').write(m.group(1) + ',' + m.group(2) + '\n')
    now = time.localtime()
    lat, lon = _sunset_place()
    off = now.tm_gmtoff / 60
    t = sun_times(now.tm_year, now.tm_mon, now.tm_mday, lat, lon)
    rise, sset, minute = t['rise'] + off, t['set'] + off, now.tm_hour * 60 + now.tm_min + now.tm_sec / 60
    hooked = bool(os.environ.get('CLI_KIT_SUNSET_BASE'))
    apply = '--apply' in args
    base = _sunset_base() if hooked or apply else _sunset_ask() or _sunset_base()

    def put(rgb):
        out.write('\x1b]11;#%02x%02x%02x\x07' % tuple(rgb))

    if apply:
        if out.isatty():
            put(sunset_tint(minute, rise, sset, base)['rgb'])
        return 0
    color = out.isatty() and not os.environ.get('NO_COLOR')
    dim = (lambda s: '\x1b[2m%s\x1b[22m' % s) if color else (lambda s: s)
    W = 40
    out.write(' %s %s   %s %s\n' % (dim('sunrise'), _sunset_clock(rise), dim('sunset'), _sunset_clock(sset)))
    line = lambda m: ' %s  %s' % (_sunset_clock(m), sunset_tint(m, rise, sset, base)['name'])
    if not color:
        out.write(line(minute) + '\n')
        return 0
    mark = lambda m: ' ' + ' ' * min(W - 1, int(math.floor((m % 1440) * W / 1440))) + '▲'
    out.write(' ' + sunset_strip(rise, sset, base, W) + '\n\x1b[?25l')
    N = 160
    play = sunset_play(minute, rise, sset, N)
    try:
        for i in range(N + 1):
            m = play[i]
            put(sunset_tint(m, rise, sset, base)['rgb'])
            out.write(('\x1b[2A\r' if i else '') + mark(m) + '\x1b[K\n' + line(m) + '\x1b[K\n')
            out.flush()
            if i < N:
                time.sleep(0.05)
        if not hooked:
            out.write(dim(' cli-kit sunset off puts your own background back') + '\n')
    except KeyboardInterrupt:
        put(sunset_tint(minute, rise, sset, base)['rgb'])
        out.write('\n\x1b[?25h')
        return 130
    out.write('\x1b[?25h')
    out.flush()
    return 0


# ---- toss: delete a file by crumpling it into a paper ball and shooting it at a bin. A make moves it to the Trash, a miss leaves it ----

_TOSS_BIT = ((1, 2, 4, 64), (8, 16, 32, 128))
_TOSS_COLS, _TOSS_ROWS, _TOSS_SHEET, _TOSS_CRUMPLE = 50, 10, 15, 18
_TOSS_JIT = (0.2, -0.3, 0.35, -0.1, 0.3, -0.35, 0.15, -0.2, 0.35, -0.3)
_TOSS_EDGE = ((-6, -8), (0, -8), (6, -8), (6, -3), (6, 3), (6, 8), (0, 8), (-6, 8), (-6, 3), (-6, -3))
_TOSS_GAP = (((1, 0), (-1, -1)), ((-1, 1), (0, 0)), ((0, -1), (1, 1)), ((1, -1), (-1, 1)))
_TOSS_MISS = {'rim': 'off the rim', 'short': 'short', 'long': 'too long'}


def _toss_geo(cols, rows):
    """The hand the ball leaves from, the bin's rim, and the floor, in dots."""
    f = rows * 4 - 1
    return cols * 2, rows * 4, f, 10, f - 16, f - 13


def _toss_near(v):
    return math.floor(v + 0.5)


def toss_scene(cols=50, rows=10, bin=70, crumple=None, ball=None, spin=0, color=False):
    """The bin, the floor, and the sheet or the ball, as lines of text drawn in braille dots."""
    W, H, F, hx, hy, rim = _toss_geo(cols, rows)
    back, front = [0] * (cols * rows), [0] * (cols * rows)
    cells = [back]

    def dot(x, y):
        x, y = _toss_near(x), _toss_near(y)
        if 0 <= x < W and 0 <= y < H:
            cells[0][(y >> 2) * cols + (x >> 1)] |= _TOSS_BIT[x & 1][y & 3]

    def line(x0, y0, x1, y1):
        n = max(1, math.ceil(max(abs(x1 - x0), abs(y1 - y0))))
        for i in range(n + 1):
            dot(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)

    def blob(cx, cy, s):
        # the paper ball: a small round of dots with two missing, so it reads as crumpled and turns as it flies
        g = _TOSS_GAP[s % 4]
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 7 and (dx, dy) != g[0] and (dx, dy) != g[1]:
                    dot(cx + dx, cy + dy)
    line(0, F, W - 1, F)
    line(bin - 9, rim, bin - 7, F - 1)
    line(bin + 9, rim, bin + 7, F - 1)
    line(bin - 10, rim, bin - 9, rim)
    line(bin + 9, rim, bin + 10, rim)
    cells[0] = front
    if crumple is not None:
        t = max(0, min(1, crumple))
        if t >= 1:
            blob(hx, hy, spin)
        else:
            # ten points around the sheet's edge, each pulled in toward a small, uneven ball
            pts = []
            for i, (ex, ey) in enumerate(_TOSS_EDGE):
                a, r = math.atan2(ey, ex), 3 * (1 + _TOSS_JIT[i])
                pts.append((hx + ex + (math.cos(a) * r - ex) * t, hy + ey + (math.sin(a) * r - ey) * t))
            for i, p in enumerate(pts):
                q = pts[(i + 1) % len(pts)]
                line(p[0], p[1], q[0], q[1])
            if t < 0.3:
                for dy in (-4, -1, 2):
                    line(hx - 3, hy + dy, hx + (1 if dy == 2 else 3), hy + dy)
    if ball:
        blob(ball[0], ball[1], spin)
    out = []
    for r in range(rows):
        s, faint = '', False
        for c in range(cols):
            f, b = front[r * cols + c], back[r * cols + c]
            want = bool(color and not f and b > 0)
            if want != faint:
                s += '\x1b[2m' if want else '\x1b[22m'
                faint = want
            s += chr(0x2800 + (f | b)) if f | b else ' '
        out.append(s + ('\x1b[22m' if faint else ''))
    return out


def toss_shot(power, bin=70, cols=50, rows=10):
    """One shot, thirty steps a second. Gives {'path', 'result'}: where the ball goes, and 'in', 'rim', 'short', or 'long'."""
    W, H, F, hx, hy, rim = _toss_geo(cols, rows)
    speed = 2.3 + max(0, min(1, power)) * 1.5
    x, y, vx, vy = hx, hy, speed * 0.7071, -speed * 0.7071
    inside, rim_hit, result, out, i = False, False, '', [], 0
    while i < 400 and not result:
        i += 1
        px, py = x, y
        vy += 0.16
        x += vx
        y += vy
        if not inside and vy > 0 and py < rim and y >= rim:
            xc = px + (x - px) * (rim - py) / (y - py)
            d = abs(xc - bin)
            if d < 7.4:
                inside = True
            elif d <= 10:
                rim_hit, x, y = True, xc, rim - 0.5
                vy = -vy * 0.45
                vx = (-1 if xc < bin else 1) * max(0.8, abs(vx) * 0.5)
        if inside:
            if abs(x - bin) > 4.5:
                x = bin + (-4.5 if x < bin else 4.5)
                vx = -vx * 0.3
            if y >= F - 4:
                y = F - 4
                if abs(vy) < 0.9:
                    result = 'in'
                vy = -vy * 0.3
                vx *= 0.5
        else:
            if y > rim and abs(x - bin) < 10 and abs(px - bin) >= 10:
                x = bin + (-10 if px < bin else 10)
                vx = -vx * 0.4
            if y >= F - 3:
                y = F - 3
                if abs(vy) < 0.9:
                    result = 'rim' if rim_hit else 'short' if x < bin else 'long'
                vy = -vy * 0.4
                vx *= 0.6
            if x > W + 6 or x < -6:
                result = 'rim' if rim_hit else 'long'
        out.append([_toss_near(x * 100) / 100, _toss_near(y * 100) / 100])
    return {'path': out, 'result': result or 'long'}


def toss_zone(bin=70, cols=50, rows=10):
    """[from, to]: the powers that go in."""
    start = to = -1
    for i in range(201):
        ok = toss_shot(i / 200, bin, cols, rows)['result'] == 'in'
        if ok and start < 0:
            start = i
        if ok:
            to = i
        if not ok and start >= 0:
            break
    return [0, 0] if start < 0 else [start / 200, to / 200]


def toss_bar(power, zone=(0, 0), width=50, color=False):
    """The power bar. A cell is marked only when stopping the bar on it is a sure make."""
    fill, s = _toss_near(max(0, min(1, power)) * width), ''
    for i in range(width):
        hot = (i + 0.5) / width >= zone[0] and (i + 1.5) / width <= zone[1]
        ch = '█' if i < fill else '▒' if hot else '░'
        s += ch if not color else '\x1b[32m{}\x1b[39m'.format(ch) if hot else ch if i < fill else '\x1b[2m{}\x1b[22m'.format(ch)
    return s


def _toss_sweep(seconds):
    p = (seconds / 2.4) % 1
    return p * 2 if p < 0.5 else 2 - p * 2


def toss_frame(name='notes.txt', size='', cols=50, rows=10, bin=70, zone=None, phase='aim', tick=0, power=0, path=(), result='', streak=0, color=False):
    """The whole screen for one moment, as lines: the name, the picture, the power bar, and what to press."""
    z = zone or toss_zone(bin, cols, rows)

    def c(s, code, off):
        return '\x1b[{}m{}\x1b[{}m'.format(code, s, off) if color else s

    def dim(s):
        return c(s, 2, 22)
    last = path[-1] if path else None
    crumple = 0 if phase == 'sheet' else min(1, tick / _TOSS_CRUMPLE) if phase == 'crumple' else 1 if phase in ('aim', 'kept') else None
    ball = (path[min(tick, len(path) - 1)] if path else None) if phase == 'fly' else last if phase in ('missed', 'made') else None
    scene = toss_scene(cols, rows, bin, crumple, ball, tick // 3 if phase == 'fly' else 0, color)
    if phase == 'made':
        foot = ' {} {} is in the Trash{}'.format(c('✔', 32, 39), name, ', {} in a row'.format(streak) if streak > 1 else '')
    elif phase == 'kept':
        foot = ' {} stays'.format(name)
    elif phase == 'missed':
        foot = ' {} {}   {}'.format(c('✘', 31, 39), _TOSS_MISS.get(result, 'missed'), dim('space again   q keeps it'))
    else:
        foot = ' ' + dim('space shoots   q keeps it') if phase == 'aim' else ''
    return [' ' + c(name, 1, 22) + ('  ' + dim(size) if size else '')] + [' ' + l for l in scene] + ['', ' ' + toss_bar(0 if phase in ('sheet', 'crumple') else power, z, cols, color), foot]


def toss_check(target, cwd=None):
    """Is it safe to take this? Gives {'ok', 'why', 'path'}. It only reads."""
    def no(why):
        return {'ok': False, 'why': why, 'path': None}
    cwd = cwd or os.getcwd()
    full = os.path.normpath(os.path.join(cwd, target))
    if not os.path.lexists(full):
        return no('there is nothing called {} here'.format(target))
    if os.path.islink(full):
        return no('{} is a link to somewhere else, so it is left alone'.format(target))
    real, here, home = os.path.realpath(full), os.path.realpath(cwd), os.path.realpath(os.path.expanduser('~'))
    if real == home or home.startswith(real + os.sep) or os.path.dirname(real) == real:
        return no('that holds your home folder')
    if real == here or here.startswith(real + os.sep):
        return no('you are inside it')
    if '.git' in real.split(os.sep):
        return no('.git is the history of the project, so it is left alone')
    return {'ok': True, 'why': '', 'path': real}


def _toss_amount(b):
    if b < 1000:
        return '{} B'.format(b)
    v, i = b / 1000, 0
    while v >= 1000 and i < 3:
        v, i = v / 1000, i + 1
    return ('{:.1f}'.format(v) if v < 10 else str(_toss_near(v))) + ' ' + ('KB', 'MB', 'GB', 'TB')[i]


def _toss_state():
    return os.path.join(os.environ.get('XDG_STATE_HOME') or os.path.join(os.path.expanduser('~'), '.local', 'state'), 'cli-kit-toss')


def _toss_keep(n=None):
    """Reads the run of makes, or saves a new one."""
    import json
    try:
        if n is None:
            with open(_toss_state()) as fh:
                return json.load(fh).get('streak') or 0
        os.makedirs(os.path.dirname(_toss_state()), exist_ok=True)
        with open(_toss_state(), 'w') as fh:
            json.dump({'streak': n}, fh)
    except (OSError, ValueError, AttributeError):
        pass
    return 0


def toss_run(target, out=None):
    """One file: the sheet crumples, you shoot until it goes in or you press q. Gives back True when it went to the Trash."""
    import json
    import random
    import select
    import shutil
    import termios
    import tty
    out = out or sys.stdout
    ok = toss_check(target)
    name = os.path.basename(target.rstrip('/\\')) or target
    if not ok['ok']:
        out.write('Nothing was touched: {}.\n'.format(ok['why']))
        return False
    cols, rows = min(_TOSS_COLS, (shutil.get_terminal_size().columns or 80) - 2), _TOSS_ROWS
    lo = max(58, cols * 2 * 6 // 10)
    bin = lo + random.randrange(max(lo, cols * 2 - 12) - lo + 1)
    try:
        size = _toss_amount(_burn_weigh(ok['path'])['bytes'] if os.path.isdir(ok['path']) else os.path.getsize(ok['path']))
    except Exception:
        size = ''
    st = dict(name=name, size=size, cols=cols, rows=rows, bin=bin, zone=toss_zone(bin, cols, rows), phase='sheet', tick=0, power=0, path=[], result='', streak=0, color=not os.environ.get('NO_COLOR'))
    up, t0, why, went = 0, 0.0, '', False
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)
    tty.setcbreak(fd)
    out.write('\x1b[?25l')

    def draw():
        lines = toss_frame(**st)
        if why:
            lines[-1] = ' Nothing was touched: {}.'.format(why)
        out.write(('\x1b[{}A\r'.format(up) if up else '') + ''.join(l + '\x1b[K\n' for l in lines))
        out.flush()
        return len(lines)
    try:
        up = draw()
        while True:
            time.sleep(1 / 30)
            keys = ''
            while select.select([fd], [], [], 0)[0]:
                keys += os.read(fd, 64).decode('utf-8', 'replace')
            for k in keys:
                if k in 'qQ\x1b\x03':
                    if st['phase'] != 'fly':
                        st['phase'] = 'kept'
                elif k in ' \r\n':
                    if st['phase'] == 'aim':
                        st['power'] = _toss_sweep(time.time() - t0)
                        st.update(toss_shot(st['power'], bin, cols, rows))
                        st['phase'], st['tick'] = 'fly', -1
                    elif st['phase'] == 'missed':
                        st.update(phase='aim', path=[], result='')
                        t0 = time.time()
            if st['phase'] == 'kept':
                break
            st['tick'] += 1
            if st['phase'] == 'sheet' and st['tick'] >= _TOSS_SHEET:
                st['phase'], st['tick'] = 'crumple', 0
            elif st['phase'] == 'crumple' and st['tick'] >= _TOSS_CRUMPLE:
                st['phase'], t0 = 'aim', time.time()
            elif st['phase'] == 'fly' and st['tick'] >= len(st['path']) - 1:
                if st['result'] != 'in':
                    _toss_keep(0)
                    st['phase'] = 'missed'
                    up = draw()
                    continue
                again = toss_check(target)
                if not again['ok'] or again['path'] != ok['path']:
                    why = again['why'] or 'it changed while the ball was in the air'
                    break
                try:
                    to = _burn_trash(ok['path'])
                except OSError as e:
                    why = str(e)
                    break
                try:
                    os.makedirs(os.path.dirname(_burn_note()), exist_ok=True)
                    with open(_burn_note(), 'w') as fh:
                        json.dump({'from': ok['path'], 'to': to, 'when': time.strftime('%Y-%m-%dT%H:%M:%S')}, fh)
                except OSError:
                    pass
                st['streak'] = _toss_keep() + 1
                _toss_keep(st['streak'])
                st['phase'], went = 'made', True
                break
            if st['phase'] == 'aim':
                st['power'] = _toss_sweep(time.time() - t0)
            if st['phase'] != 'missed':
                up = draw()
    except KeyboardInterrupt:
        st['phase'] = 'kept'
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
        up = draw()
        out.write('\x1b[?25h')
        out.flush()
    return went


def _toss(args):
    if args[:1] in (['--help'], ['-h']):
        print('Toss it in the bin: delete a file by crumpling it into a paper ball and shooting it at a bin.\n\n  cli-kit toss notes-old.txt     a power bar sweeps, and space shoots. Make it and the file goes to the Trash. q keeps it\n  cli-kit toss --undo            puts the last one back where it was\n\nNothing is deleted for good, and a miss leaves the file where it is.')
        return 0
    if '--undo' in args:
        r = _burn_undo()
        print('✔ {} is back'.format(os.path.basename(r['from'])) if r['ok'] else 'Nothing was moved: {}.'.format(r['why']))
        return 0 if r['ok'] else 1
    files = [a for a in args if not a.startswith('-')]
    if not files:
        print('Say what to toss:\n\n  cli-kit toss notes-old.txt')
        return 0
    for f in files:
        ok = toss_check(f)
        if not ok['ok']:
            sys.stderr.write('Nothing was touched: {}.\n'.format(ok['why']))
            return 1
    import shutil
    if not sys.stdout.isatty() or not sys.stdin.isatty() or sys.platform.startswith('win'):
        sys.stderr.write('cli-kit toss is a game, so it needs a terminal. Nothing was touched.\n')
        return 1
    if (shutil.get_terminal_size().columns or 80) < 38:
        sys.stderr.write('cli-kit toss needs a window at least 38 columns wide. Nothing was touched.\n')
        return 1
    done = True
    for f in files:
        if not toss_run(f):
            done = False
    return 0 if done else 1


# ---- pair: multiplayer terminal. Someone on your Wi-Fi joins your command line with their own caret and name tag. Only the host can run the line ----
# In the line: arrows, word jumps, up and down for earlier lines, Tab for commands and file names. A guest's Enter asks the host to run it.

_PAIR_COLORS = ((10, 132, 255), (191, 90, 242), (48, 209, 88), (255, 159, 10), (255, 55, 95))  # one per seat: the host is seat 0
_PAIR_MOVES = ('left', 'right', 'home', 'end', 'back', 'del', 'wleft', 'wright', 'wback', 'kill')
_PAIR_EXTRA = ('up', 'down', 'tab')
_PAIR_SEQ = {'\x1b[D': 'left', '\x1bOD': 'left', '\x1b[C': 'right', '\x1bOC': 'right', '\x1b[H': 'home', '\x1bOH': 'home', '\x1b[1~': 'home', '\x1b[F': 'end', '\x1bOF': 'end', '\x1b[4~': 'end', '\x1b[3~': 'del',
             '\x1b[A': 'up', '\x1bOA': 'up', '\x1b[B': 'down', '\x1bOB': 'down', '\x1bb': 'wleft', '\x1bf': 'wright', '\x1b[1;3D': 'wleft', '\x1b[1;3C': 'wright', '\x1b[1;5D': 'wleft', '\x1b[1;5C': 'wright', '\x1b\x7f': 'wback'}
_PAIR_CTRL = {'\x7f': 'back', '\b': 'back', '\x01': 'home', '\x05': 'end', '\x02': 'left', '\x06': 'right', '\x15': 'clear', '\x03': 'int', '\x04': 'quit', '\r': 'enter', '\n': 'enter', '\t': 'tab', '\x17': 'wback', '\x0b': 'kill', '\x10': 'up', '\x0e': 'down'}


def _pair_one(k):
    return isinstance(k, str) and len(k) == 1 and ord(k) >= 32 and ord(k) != 127 and not 128 <= ord(k) < 160


def pair_key(state, id, key):
    """The shared line after one key from one person. state = {'text', 'at': {id: caret}, 'seen': [ids who typed]}."""
    chars, at, old = list(state.get('text') or ''), dict(state.get('at') or {}), list(state.get('seen') or [])
    seen = old if id in old else old + [id]
    p = max(0, min(len(chars), at[id] if id in at else len(chars)))

    def back():  # where the word before the caret starts
        q = p
        while q > 0 and chars[q - 1] == ' ':
            q -= 1
        while q > 0 and chars[q - 1] != ' ':
            q -= 1
        return q
    if key == 'clear':
        at = {k: 0 for k in at}
        at[id] = 0
        return {'text': '', 'at': at, 'seen': seen}
    if _pair_one(key):
        if len(chars) < 2000:
            chars.insert(p, key)
            for k in at:
                if k != id and at[k] > p:
                    at[k] += 1
            p += 1
    elif key == 'back':
        if p > 0:
            del chars[p - 1]
            for k in at:
                if k != id and at[k] >= p:
                    at[k] -= 1
            p -= 1
    elif key == 'del':
        if p < len(chars):
            del chars[p]
            for k in at:
                if k != id and at[k] > p:
                    at[k] -= 1
    elif key == 'wback':
        q = back()
        cut = p - q
        del chars[q:p]
        for k in at:
            if k != id:
                if at[k] >= p:
                    at[k] -= cut
                elif at[k] > q:
                    at[k] = q
        p = q
    elif key == 'kill':
        del chars[p:]
        for k in at:
            if k != id and at[k] > p:
                at[k] = p
    elif key == 'wleft':
        p = back()
    elif key == 'wright':
        while p < len(chars) and chars[p] == ' ':
            p += 1
        while p < len(chars) and chars[p] != ' ':
            p += 1
    elif key == 'left':
        p = max(0, p - 1)
    elif key == 'right':
        p = min(len(chars), p + 1)
    elif key == 'home':
        p = 0
    elif key == 'end':
        p = len(chars)
    else:
        return {'text': state.get('text') or '', 'at': at, 'seen': old}
    at[id] = p
    for k in at:  # someone who has not typed on this line yet waits at its end
        if k not in seen:
            at[k] = len(chars)
    return {'text': ''.join(chars), 'at': at, 'seen': seen}


def pair_keys(chunk):
    """What a burst of typing means: letters, 'left', 'right', 'home', 'end', 'back', 'del', 'wleft', 'wright', 'wback', 'kill', 'clear', 'up', 'down', 'tab', 'enter', 'int', 'quit'."""
    out, s, i = [], str(chunk), 0
    while i < len(s):
        if s[i] == '\x1b':
            m = re.match(r'\x1b(?:\[[0-9;]*[A-Za-z~]|O[A-Za-z]|[bf\x7f])', s[i:i + 12])
            if m:
                if m.group(0) in _PAIR_SEQ:
                    out.append(_PAIR_SEQ[m.group(0)])
                i += len(m.group(0))
            else:
                i += 1
            continue
        ch = s[i]
        i += 1
        if ch in _PAIR_CTRL:
            out.append(_PAIR_CTRL[ch])
        elif _pair_one(ch):
            out.append(ch)
    return out


def pair_view(state, me, prompt='', names=None, color=False, width=0):
    """Gives {'tags', 'line', 'col'}: the row of name tags, the line itself, and where your own cursor goes."""
    names = names or {}
    chars, at, lead = list(state.get('text') or ''), state.get('at') or {}, len(prompt)
    mine = at[me] if me in at else len(chars)
    room = max(8, width - lead - 1) if width else len(chars) + 1
    off = mine - (room - 1) if mine > room - 1 else 0
    vis = chars[off:off + room]
    peers = sorted(((at[k] - off, int(k), k) for k in (state.get('seen') or []) if k != me and k in at and 0 <= at[k] - off <= len(vis)))

    def paint(s, id):
        c = _PAIR_COLORS[int(id) % len(_PAIR_COLORS)]
        return '\x1b[48;2;{};{};{}m\x1b[97m{}\x1b[0m'.format(c[0], c[1], c[2], s) if color else s
    tags, used = '', 0
    for pos, _, k in peers:
        label = ' {} '.format(names.get(k) or 'guest') if color else (names.get(k) or 'guest')
        start = max(lead + pos, used + 1 if used else 0)
        if width:
            start = min(start, width - 1 - len(label))
        if start < (used + 1 if used else 0):
            continue
        tags += ' ' * (start - used) + paint(label, k)
        used = start + len(label)
    line = prompt
    for i in range(len(vis) + 1):
        p = next((k for pos, _, k in peers if pos == i), None)
        if i == len(vis):
            if p is not None and color:
                line += paint(' ', p)
        else:
            line += paint(vis[i], p) if p is not None and color else vis[i]
    return {'tags': tags, 'line': line, 'col': lead + mine - off}


def pair_fill(start, names):
    """What Tab adds: the rest of the one name that starts that way, or as far as they all agree. Names of folders end in a slash."""
    hits = sorted(set(n for n in names if isinstance(n, str) and n.startswith(start) and n != start))
    if not hits:
        return ''
    if len(hits) == 1:
        return hits[0][len(start):] + ('' if hits[0].endswith('/') else ' ')
    a, b, n = hits[0], hits[-1], 0
    while n < len(a) and n < len(b) and a[n] == b[n]:
        n += 1
    return a[:n][len(start):]


def pair_invite(address, port, code):
    """The join command."""
    return 'cli-kit pair {}:{} {}'.format(address, port, code)


def pair_clean(text):
    """Output from the other machine with everything but text, color, and moves within the line taken out."""
    return re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)?|\x1b[^\n]?|[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', lambda m: m.group(0) if re.match(r'\x1b\[[0-9;]*[mKABCDG]$', m.group(0)) else '', str(text))


def _pair_name(s):
    return re.sub(r'[^A-Za-z0-9 _.-]', '', '' if s is None else str(s)).strip()[:12].strip() or 'guest'


def _pair_prompt(user, host, cwd, home):
    return '{}@{} {} % '.format(user, str(host).split('.')[0], '~' if cwd == home else os.path.basename(cwd) or '/')


def _pair_me():
    try:
        import getpass
        return getpass.getuser()
    except Exception:
        return 'host'


def _pair_dot(id, color):
    c = _PAIR_COLORS[int(id) % len(_PAIR_COLORS)]
    return '\x1b[38;2;{};{};{}m●\x1b[0m'.format(c[0], c[1], c[2]) if color else '●'


def _pair_send(sock, m):
    import json
    try:
        sock.sendall((json.dumps(m, ensure_ascii=False) + '\n').encode('utf-8'))
    except OSError:
        pass


def _pair_read(sock, q, tag):
    """Reads one JSON message per line from a socket into the queue, then says it closed."""
    import json
    buf = b''
    try:
        while True:
            d = sock.recv(65536)
            if not d:
                break
            buf += d
            if len(buf) > 262144:
                break
            while b'\n' in buf:
                raw, buf = buf.split(b'\n', 1)
                try:
                    m = json.loads(raw.decode('utf-8', 'replace'))
                except ValueError:
                    continue
                if isinstance(m, dict):
                    q.put(('msg', tag, m))
    except OSError:
        pass
    q.put(('closed', tag, None))


_PAIR_PLAIN = re.compile(r'[A-Za-z0-9._@%+=:,-]+/?$')
_PAIR_CMDS = []


def _pair_complete(text, caret):
    """What Tab adds for the word before a caret: a command for the first word, a file or folder for the rest. Names that would need quoting are left out."""
    chars, s = list(text), caret
    while s > 0 and chars[s - 1] != ' ':
        s -= 1
    word, first = ''.join(chars[s:caret]), not ''.join(chars[:s]).strip()
    if first and '/' not in word:
        if not word:
            return ''
        if not _PAIR_CMDS:
            for d in (os.environ.get('PATH') or '').split(os.pathsep):
                try:
                    _PAIR_CMDS.extend(n for n in os.listdir(d) if _PAIR_PLAIN.match(n))
                except OSError:
                    pass
            _PAIR_CMDS.append('cd')
        return pair_fill(word, _PAIR_CMDS)
    cut = word.rfind('/')
    folder, base = (word[:cut + 1], word[cut + 1:]) if cut >= 0 else ('', word)
    real, names = os.path.join(os.path.expanduser('~'), folder[2:]) if folder.startswith('~/') else folder or '.', []
    try:
        with os.scandir(real) as it:
            for e in it:
                if (base.startswith('.') or not e.name.startswith('.')) and _PAIR_PLAIN.match(e.name):
                    try:
                        is_dir = e.is_dir()
                    except OSError:
                        is_dir = False
                    names.append(e.name + ('/' if is_dir else ''))
    except OSError:
        pass
    return pair_fill(base, names)


def _pair_aside(put, state, id, text):
    """A short word after the line, gone at the next key."""
    put('\x1b7\x1b[{}C'.format(max(0, len(state['text']) - (state['at'].get(id) or 0)) + 2) + text + '\x1b[K\x1b8')


def _pair_rows(put, v):
    """The two rows of a prompt: name tags above, the line below. The cursor rests on the line."""
    put('\r\x1b[1A' + v['tags'] + '\x1b[K\r\n' + v['line'] + '\x1b[K\r' + ('\x1b[{}C'.format(v['col']) if v['col'] else ''))


def pair_host(on=None, copy=True, name=None, out=None):
    """Hosts a shared command line until you close it. Guests can edit the line. Only your Enter runs it, on this machine."""
    import codecs
    import queue
    import secrets
    import select
    import shutil
    import socket
    import termios
    import tty
    out = out or sys.stdout
    color = not os.environ.get('NO_COLOR')

    def put(s):
        out.write(s)
        out.flush()

    def dim(s):
        return '\x1b[2m{}\x1b[22m'.format(s) if color else s
    code = ''.join(secrets.choice('abcdefghjkmnpqrstuvwxyz23456789') for _ in range(4))
    who = _pair_name(name or _pair_me())
    names, peers, notes, waiting, hist, q = {'0': who}, {}, [], {}, [], queue.Queue()
    S = {'state': {'text': '', 'at': {'0': 0}, 'seen': []}, 'next': 1, 'wrong': 0, 'busy': False, 'child': None, 'shown': False, 'last': '\n', 'over': False, 'hpos': -1, 'stash': '', 'own': False, 'sig': None}

    def prompt():
        return _pair_prompt(_pair_me(), socket.gethostname(), os.getcwd(), os.path.expanduser('~'))

    def everyone(m):
        for p in list(peers.values()):
            _pair_send(p, m)

    def draw():
        _pair_rows(put, pair_view(S['state'], '0', prompt(), names, color, shutil.get_terminal_size().columns or 80))

    def fresh():
        put('\r\n')
        draw()

    def sync():
        everyone({'t': 'state', 'state': S['state']})
        draw()

    def note(text, id):
        everyone({'t': 'note', 'text': text, 'id': id, 'names': names})
        if S['busy'] or not S['shown']:
            notes.append((text, id))
            return
        put('\r\x1b[1A\x1b[J' + _pair_dot(id, color) + ' ' + text + '\r\n')
        fresh()

    def stop(why=None):
        if S['over']:
            return
        S['over'] = True
        everyone({'t': 'bye'})
        if S['child'] is not None:
            try:
                S['child'].terminate()
            except OSError:
                pass
        put(('\r\x1b[1A\x1b[J' if S['shown'] else '\r\x1b[2K') + (why or 'pair ended') + '\r\n')

    def emit(text):
        if not text:
            return
        S['last'] = text[-1]
        put(re.sub(r'\r?\n', '\r\n', text))
        for i in range(0, len(text), 8000):
            everyone({'t': 'out', 'd': text[i:i + 8000]})

    def done(code_):
        if S['last'] != '\n':
            emit('\n')
        S['child'], S['busy'] = None, False
        S['state'] = {'text': '', 'at': {k: 0 for k in S['state']['at']}, 'seen': []}
        if S['own']:
            S['own'] = False
            signal.signal(signal.SIGINT, S['sig'])
            tty.setraw(fd)
        everyone({'t': 'done', 'code': code_, 'prompt': prompt(), 'state': S['state']})
        for text, id in notes:
            put(_pair_dot(id, color) + ' ' + text + '\r\n')
        del notes[:]
        fresh()

    def pump(child):
        dec = codecs.getincrementaldecoder('utf-8')('replace')
        fd_ = child.stdout.fileno()
        while True:
            try:
                d = os.read(fd_, 4096)
            except OSError:
                d = b''
            if not d:
                break
            q.put(('out', None, dec.decode(d)))
        rc = child.wait()
        q.put(('exit', None, 130 if rc < 0 else rc))

    def set_line(text, id):  # a whole line put in place, as history does: everyone's caret goes to its end
        S['state'] = {'text': text, 'at': {k: len(text) for k in S['state']['at']}, 'seen': [id]}

    def special(id, k):
        if k == 'up':
            if not hist:
                return
            if S['hpos'] < 0:
                S['stash'], S['hpos'] = S['state']['text'], len(hist)
            if S['hpos'] > 0:
                S['hpos'] -= 1
                set_line(hist[S['hpos']], id)
        elif k == 'down':
            if S['hpos'] < 0:
                return
            S['hpos'] += 1
            if S['hpos'] >= len(hist):
                S['hpos'] = -1
                set_line(S['stash'], id)
            else:
                set_line(hist[S['hpos']], id)
        elif k == 'tab':
            st = S['state']
            for ch in _pair_complete(st['text'], st['at'][id] if id in st['at'] else len(st['text'])):
                S['state'] = pair_key(S['state'], id, ch)

    def run():
        line = S['state']['text']
        S['state'] = pair_key(S['state'], '0', 'end')
        S['state']['seen'] = []  # a line that has run keeps no tags
        draw()
        put('\r\n')
        everyone({'t': 'run', 'state': S['state']})
        S['busy'], S['last'], S['hpos'] = True, '\n', -1
        if not line.strip():
            return done(0)
        if not hist or hist[-1] != line:
            hist.append(line)
        cd = re.match(r'\s*cd(?:\s+(.*?))?\s*$', line)
        if cd:
            arg = re.sub(r'^([\'"])(.*)\1$', r'\2', cd.group(1) or '~')
            to = os.path.expanduser('~') if arg == '~' else os.path.join(os.path.expanduser('~'), arg[2:]) if arg.startswith('~/') else arg
            try:
                os.chdir(to)
            except OSError:
                emit('cd: no such file or directory: {}\n'.format(arg))
                return done(1)
            return done(0)
        sh = os.environ.get('SHELL') or '/bin/sh'
        # through `script` the command gets a real terminal: its colors stay, and it can ask you things. Your keys go straight to it until it ends
        real = None
        if not os.environ.get('CLI_KIT_PAIR_PLAIN') and os.path.exists('/usr/bin/script'):
            real = ['-q', '/dev/null', sh, '-c', line] if sys.platform == 'darwin' else ['-qefc', line, '/dev/null'] if sys.platform.startswith('linux') else None
        try:
            if real:
                S['own'], S['sig'] = True, signal.signal(signal.SIGINT, lambda *a: None)
                termios.tcsetattr(fd, termios.TCSADRAIN, saved)
                S['child'] = subprocess.Popen(['/usr/bin/script'] + real, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            else:
                S['child'] = subprocess.Popen([sh, '-c', line], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        except OSError as e:
            emit('could not run it: {}\n'.format(e))
            return done(127)
        threading.Thread(target=pump, args=(S['child'],), daemon=True).start()

    def on_keys(text):
        for k in pair_keys(text):
            if S['over']:
                return
            if S['busy']:
                if k == 'int' and S['child'] is not None:
                    try:
                        S['child'].send_signal(signal.SIGINT)
                    except OSError:
                        pass
                continue
            if not S['shown']:
                if k in ('int', 'quit', 'q'):
                    return stop('pair ended, nobody joined')
                continue
            if k == 'enter':
                run()
            elif k == 'quit':
                if not S['state']['text']:
                    return stop()
                S['state'] = pair_key(S['state'], '0', 'del')
                sync()
            elif k == 'int':
                if not S['state']['text']:
                    return stop()
                S['state'] = pair_key(S['state'], '0', 'clear')
                S['state']['seen'] = []
                S['hpos'] = -1
                sync()
            elif k in _PAIR_EXTRA:
                special('0', k)
                sync()
            else:
                S['state'] = pair_key(S['state'], '0', k)
                sync()

    def on_msg(sock, m):
        id = waiting.get(sock, {}).get('id')
        if id is None:
            if m.get('t') != 'hello':
                return sock.close()
            if S['wrong'] >= 5:
                _pair_send(sock, {'t': 'no', 'why': 'this invite is closed'})
                return sock.close()
            if m.get('code') != code:
                S['wrong'] += 1
                _pair_send(sock, {'t': 'no', 'why': 'that code is not right'})
                if S['wrong'] >= 5:
                    note('five wrong codes, so the invite is closed', '0')
                return sock.close()
            if len(peers) >= 4:
                _pair_send(sock, {'t': 'no', 'why': 'it is full'})
                return sock.close()
            id = str(S['next'])
            S['next'] += 1
            waiting[sock]['id'] = id
            names[id] = _pair_name(m.get('name'))
            peers[id] = sock
            S['state']['at'][id] = len(S['state']['text'])
            _pair_send(sock, {'t': 'welcome', 'id': id, 'host': who, 'names': names, 'prompt': prompt(), 'state': S['state'], 'busy': S['busy']})
            if not S['shown']:
                S['shown'] = True
                everyone({'t': 'note', 'text': '{} joined'.format(names[id]), 'id': id, 'names': names})
                put('\r\x1b[2K' + _pair_dot(id, color) + ' {} joined\r\n'.format(names[id]))
                fresh()
            else:
                note('{} joined'.format(names[id]), id)
            return
        k = m.get('k')
        if S['busy']:
            return
        if m.get('t') == 'key' and (k in _PAIR_MOVES or _pair_one(k)):
            S['state'] = pair_key(S['state'], id, k)
            sync()
        elif m.get('t') == 'key' and k in _PAIR_EXTRA:
            special(id, k)
            sync()
        elif m.get('t') == 'ask' and S['state']['text'].strip():
            draw()
            _pair_aside(put, S['state'], '0', dim('{} asks to run it'.format(names[id])))

    def on_closed(sock):
        id = waiting.pop(sock, {}).get('id')
        try:
            sock.close()
        except OSError:
            pass
        if id is None or S['over'] or id not in peers:
            return
        del peers[id]
        S['state']['at'].pop(id, None)
        S['state']['seen'] = [k for k in S['state']['seen'] if k != id]
        note('{} left'.format(names[id]), id)
        if not S['busy']:
            sync()

    def accept(srv):
        while True:
            try:
                sock, _ = srv.accept()
            except OSError:
                return
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            q.put(('conn', sock, None))
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        srv.bind((on or '0.0.0.0', 0))
        srv.listen(8)
    except OSError as e:
        put('cli-kit pair could not listen: {}\n'.format(e))
        return 1
    address = on
    if not address:
        probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            probe.connect(('10.255.255.255', 1))  # nothing is sent: this only asks which address the machine would use
            address = probe.getsockname()[0]
        except OSError:
            address = '127.0.0.1'
        finally:
            probe.close()
    invite, copied = pair_invite(address, srv.getsockname()[1], code), False
    if copy:
        for cmd in ([['pbcopy']] if sys.platform == 'darwin' else [['clip']] if sys.platform.startswith('win') else [['wl-copy'], ['xclip', '-selection', 'clipboard']]):
            try:
                if subprocess.run(cmd, input=invite.encode(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2).returncode == 0:
                    copied = True
                    break
            except (OSError, subprocess.SubprocessError):
                pass
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)
    tty.setraw(fd)
    put((('\x1b[32m✔\x1b[0m' if color else '✔') + ' invite copied' if copied else 'send this to the other person:') + '\r\n  ' + dim(invite) + '\r\n  ' + dim('waiting for someone to join…'))
    threading.Thread(target=accept, args=(srv,), daemon=True).start()
    try:
        while not S['over']:
            if S['own']:  # a running command has the keyboard
                time.sleep(0.03)
            elif select.select([fd], [], [], 0.03)[0]:
                on_keys(os.read(fd, 1024).decode('utf-8', 'replace'))
            now = time.time()
            for sock, w in list(waiting.items()):
                if w['id'] is None and now - w['t'] > 5:
                    on_closed(sock)
            while not S['over']:
                try:
                    kind, sock, m = q.get_nowait()
                except queue.Empty:
                    break
                if kind == 'conn':
                    waiting[sock] = {'id': None, 't': time.time()}
                    threading.Thread(target=_pair_read, args=(sock, q, sock), daemon=True).start()
                elif kind == 'msg':
                    if sock in waiting:
                        on_msg(sock, m)
                elif kind == 'closed':
                    on_closed(sock)
                elif kind == 'out':
                    emit(m)
                elif kind == 'exit':
                    done(m)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
        for sock in list(waiting):
            try:
                sock.close()
            except OSError:
                pass
        srv.close()
    return 0


def pair_join(address, port, code, name=None, out=None):
    """Joins a shared command line on another machine. You can edit the line. Only the host can run it."""
    import queue
    import select
    import shutil
    import socket
    import termios
    import tty
    out = out or sys.stdout
    color = not os.environ.get('NO_COLOR')

    def put(s):
        out.write(s)
        out.flush()

    def dim(s):
        return '\x1b[2m{}\x1b[22m'.format(s) if color else s
    try:
        sock = socket.create_connection((address, int(port)), timeout=5)
        sock.settimeout(None)
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    except (OSError, ValueError):
        put('Could not reach {}:{}. Are you both on the same Wi-Fi?\n'.format(address, port))
        return 1
    q = queue.Queue()
    G = {'id': None, 'host': 'host', 'names': {}, 'prompt': '', 'state': {'text': '', 'at': {}, 'seen': []}, 'busy': False, 'over': False, 'shown': False, 'exit': 0}

    def draw():
        _pair_rows(put, pair_view(G['state'], G['id'], G['prompt'], G['names'], color, shutil.get_terminal_size().columns or 80))

    def fresh():
        put('\r\n')
        draw()
        G['shown'] = True

    def stop(why, code_):
        if G['over']:
            return
        G['over'], G['exit'] = True, code_
        put(('\r\x1b[1A\x1b[J' if G['shown'] and not G['busy'] else '' if G['id'] is None else '\r\n') + why + '\r\n')

    def on_msg(m):
        t = m.get('t')
        if t == 'no':
            return stop('Could not join: {}.'.format(pair_clean(str(m.get('why')))[:80]), 1)
        if t == 'welcome':
            G.update(id=str(m.get('id')), host=_pair_name(m.get('host')), names=m.get('names') or {}, prompt=pair_clean(str(m.get('prompt') or '')), state=m.get('state'), busy=bool(m.get('busy')))
            put(_pair_dot('0', color) + " joined {}'s terminal\r\n  ".format(G['host']) + dim('type with them. Enter asks {} to run the line'.format(G['host'])) + '\r\n')
            if not G['busy']:
                fresh()
            return
        if G['id'] is None:
            return
        if t == 'state':
            G['state'] = m.get('state')
            if not G['busy']:
                draw()
        elif t == 'run':
            G['state'] = m.get('state')
            draw()
            put('\r\n')
            G['busy'], G['shown'] = True, False
        elif t == 'out':
            put(re.sub(r'\r?\n', '\r\n', pair_clean(str(m.get('d')))))
        elif t == 'done':
            G['busy'], G['prompt'], G['state'] = False, pair_clean(str(m.get('prompt') or '')), m.get('state')
            fresh()
        elif t == 'note':
            G['names'] = m.get('names') or G['names']
            if str(m.get('id')) == G['id']:
                return
            text = _pair_dot(m.get('id'), color) + ' ' + pair_clean(str(m.get('text')))[:80]
            if G['busy'] or not G['shown']:
                put(text + '\r\n')
            else:
                put('\r\x1b[1A\x1b[J' + text + '\r\n')
                fresh()
        elif t == 'bye':
            stop('pair ended', 0)
    _pair_send(sock, {'t': 'hello', 'code': code, 'name': _pair_name(name or _pair_me())})
    threading.Thread(target=_pair_read, args=(sock, q, None), daemon=True).start()
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)
    tty.setraw(fd)
    try:
        while not G['over']:
            if select.select([fd], [], [], 0.03)[0]:
                for k in pair_keys(os.read(fd, 1024).decode('utf-8', 'replace')):
                    if G['over']:
                        break
                    if k in ('int', 'quit'):
                        stop('you left', 0)
                    elif G['id'] is None or G['busy']:
                        continue
                    elif k == 'enter':
                        draw()
                        if G['state']['text'].strip():
                            _pair_send(sock, {'t': 'ask'})
                            _pair_aside(put, G['state'], G['id'], dim('asked {} to run it'.format(G['host'])))
                        else:
                            _pair_aside(put, G['state'], G['id'], dim('only {} can run it'.format(G['host'])))
                    elif k != 'clear':
                        _pair_send(sock, {'t': 'key', 'k': k})
            while not G['over']:
                try:
                    kind, _, m = q.get_nowait()
                except queue.Empty:
                    break
                if kind == 'msg':
                    on_msg(m)
                else:
                    stop('pair ended', 0)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
        try:
            sock.close()
        except OSError:
            pass
    return G['exit']


def _pair(args):
    args = list(args)
    if args[:1] in (['--help'], ['-h']):
        print('Multiplayer terminal: someone on your Wi-Fi joins your command line, with their own caret and name tag. Only you can run the line.\n\n  cli-kit pair                            prints a join command and copies it\n  cli-kit pair 192.168.1.24:51234 k7mq    joins, from the other machine\n  cli-kit pair --as Alex ...              the name on your tag\n\nIn the line: arrows, up and down for earlier lines, Tab for commands and file names. A guest\'s Enter asks the host to run it.\nNothing leaves your network and nothing is encrypted, so use it on a network you trust.')
        return 0

    def flag(n):
        if n not in args:
            return None
        i = args.index(n)
        v = args[i + 1] if i + 1 < len(args) else ''
        del args[i:i + 2]
        return v
    name, on = flag('--as'), flag('--on')
    copy = '--no-copy' not in args
    rest = [a for a in args if not a.startswith('--')]
    if not sys.stdout.isatty() or not sys.stdin.isatty() or sys.platform.startswith('win'):
        sys.stderr.write('cli-kit pair needs a terminal.\n')
        return 1
    if not rest:
        return pair_host(on or None, copy, name)
    m = re.match(r'(.+):(\d{1,5})$', rest[0])
    if not m or len(rest) < 2:
        sys.stderr.write('To join, paste the whole command the host sent, like:\n\n  cli-kit pair 192.168.1.24:51234 k7mq\n')
        return 1
    return pair_join(m.group(1), m.group(2), rest[1], name)


def _burn(args):
    import json
    out, yes, targets = sys.stdout, '--yes' in args or '-y' in args, [a for a in args if not a.startswith('-')]
    if '--undo' in args:
        r = _burn_undo()
        print('✔ {} is back'.format(os.path.basename(r['from'])) if r['ok'] else 'Nothing was moved: {}.'.format(r['why']))
        return 0 if r['ok'] else 1
    if '--demo' in args:
        if not out.isatty():
            print('\n'.join(burn(_BURN_DEMO, 'node_modules', 1.4, False)))
            return 0
        draw, wipe, light, boom = _burn_fuse(_BURN_DEMO, 'node_modules', out)
        if light():
            boom()
            print('✔ {} back (a sample: nothing was touched)'.format(_burn_size(sum(r['bytes'] for r in _BURN_DEMO))))
        else:
            print('\r\x1b[2KPut out.')
        return 0
    if len(targets) != 1:
        sys.stderr.write('Usage: cli-kit burn node_modules     moves it to the Trash, after a fuse\n       cli-kit burn --yes dist        does not ask first\n       cli-kit burn --undo            puts the last one back\n       cli-kit burn --demo            only the fuse, nothing is touched\n')
        return 1
    target = targets[0]
    ok, name = burn_check(target), os.path.basename(os.path.abspath(target))
    if not ok['ok']:
        sys.stderr.write('Nothing was touched: {}.\n'.format(ok['why']))
        return 1
    size, items = _burn_weigh(ok['path'])
    rows = _burn_rows(ok['path']) or [{'name': name, 'bytes': size}]
    tty = out.isatty()
    if not yes and not (tty and sys.stdin.isatty()):
        sys.stderr.write('Nothing was touched: there is nobody to ask, so add --yes.\n')
        return 1
    draw, wipe, light, boom = _burn_fuse(rows, name, out)
    if tty:
        draw(-1)
    if not yes:
        try:
            answer = input('Burn {}? {}, {:,} {}. It goes to the Trash. [y/N] '.format(name, _burn_size(size), items, 'item' if items == 1 else 'items'))
        except (KeyboardInterrupt, EOFError):
            answer = ''
            print()
        if answer.strip().lower() not in ('y', 'yes'):
            print('Nothing was touched.')
            return 0
        out.write('\x1b[1A\r\x1b[2K')
    if tty and not light():
        print('\r\x1b[2KPut out. Nothing was touched.')
        return 130
    # only now, with the fuse burned all the way, is anything moved. The check is run again in case something changed meanwhile.
    again = burn_check(target)
    if not again['ok'] or again['path'] != ok['path']:
        if tty:
            wipe()
        sys.stderr.write('Nothing was touched: {}.\n'.format(again['why'] or 'it changed while the fuse burned'))
        return 1
    try:
        to = _burn_trash(ok['path'])
    except OSError as e:
        if tty:
            wipe()
        sys.stderr.write('Nothing was touched: {}.\n'.format(e))
        return 1
    try:
        os.makedirs(os.path.dirname(_burn_note()), exist_ok=True)
        with open(_burn_note(), 'w') as fh:
            json.dump({'from': ok['path'], 'to': to, 'when': time.strftime('%Y-%m-%dT%H:%M:%S')}, fh)
    except OSError:
        pass
    if tty:
        boom()
    print('✔ {} is in the Trash  ·  {}  ·  put it back: cli-kit burn --undo'.format(name, _burn_size(size)))
    return 0


# ---------------------------------------------------------------------------
# Parallel bars: several progress bars at once, one for each thing that is running, finishing in any order.
# A task is {'name', 'state', 'done', 'note'}. state is 'run', 'busy', 'done', 'fail', or 'wait'. done is how far along it is, from 0 to 1.
# 'busy' is for work that can't say how far along it is, like a shell command: a block slides back and forth until it ends.

_PAR_FRAMES, _PAR_PART = ['◌', '○', '◎', '◉', '●', '◉', '◎', '○'], ' ▏▎▍▌▋▊▉'
_PAR_CODE = {1: ('\x1b[2m', '\x1b[22m'), 'green': ('\x1b[32m', '\x1b[39m'), 'red': ('\x1b[31m', '\x1b[39m')}
# six checks on a project: when each starts, and how long it takes. They overlap, and the short ones finish first.
_PAR_DEMO, _PAR_END = [('lint', 0, 2.4), ('unit tests', .2, 5.6), ('types', .4, 3.4), ('format', 1.0, 1.6), ('build', 2.6, 3.6), ('docs', 3.0, 2.2)], 6.2


def _par_cut(s, w):
    return s if len(s) <= w else s[:max(0, w - 1)] + '…'


def _par_slide(ms, i, bar):
    """Where the sliding block of a busy row is, in cells from the left of its bar."""
    phase = (ms / 1400 + i * .23) % 2
    return (phase if phase < 1 else 2 - phase) * max(0, bar - 4)


def _par_took(s):
    s = max(0, int(s))
    return '{}s'.format(s) if s < 60 else '{}m {:02d}s'.format(s // 60, s % 60)


def _parallel_pieces(tasks=(), seconds=None, ms=0, width=41):
    """The bars as rows of (text, tone): 0 is plain, 1 is dim, 'green' and 'red' are colors."""
    tasks = list(tasks or [])
    W, NOTE = max(24, int(width)), 7
    names = min(14, W - 5 - NOTE, max([4] + [len(str(t.get('name'))) for t in tasks]))
    BAR, rows = W - 2 - names - 2 - 1 - NOTE, []
    for i, t in enumerate(tasks):
        state = t.get('state') or 'run'
        try:
            f = 1 if state == 'done' else min(1, max(0, float(t.get('done') or 0)))
        except (TypeError, ValueError):
            f = 0
        eighths = int(math.floor(f * BAR * 8 + 1e-9))
        full, part = eighths // 8, eighths % 8
        busy = state == 'busy'
        bar = ' ' * int(math.floor(_par_slide(ms, i, BAR) + .5)) + '█' * min(4, BAR) if busy else '█' * full + (_PAR_PART[part] if part else '')
        mark = ('✔ ', 'green') if state == 'done' else ('✖ ', 'red') if state == 'fail' else ('· ', 1) if state == 'wait' else (_PAR_FRAMES[(int(ms // 120) + i * 3) % len(_PAR_FRAMES)] + ' ', 0)
        note = _par_cut(str(t['note']) if t.get('note') is not None else 'waiting' if state == 'wait' else 'failed' if state == 'fail' else 'done' if state == 'done' else '' if busy else '{}%'.format(int(math.floor(f * 100 + 1e-9))), NOTE)
        rows.append([mark, (_par_cut(str(t.get('name')), names).ljust(names) + '  ', 1 if state == 'wait' else 0), (bar, 'green' if state == 'done' else 'red' if state == 'fail' else 1 if busy else 0), (' ' * (BAR - len(bar) + 1 + NOTE - len(note)), 0), (note, 1)])
    if seconds is not None:
        n, bad = len([t for t in tasks if t.get('state') == 'done']), len([t for t in tasks if t.get('state') == 'fail'])
        rows.append([])
        rows.append([('{} of {} done'.format(n, len(tasks)) + (', {} failed'.format(bad) if bad else '') + '  ' + _par_took(seconds), 1)])
    return rows


def parallel(tasks=(), seconds=None, ms=0, width=41, color=True):
    """Several progress bars at once, as lines of text. A task is {'name', 'state', 'done', 'note'}."""
    return [''.join(s if not color or not tone else _PAR_CODE[tone][0] + s + _PAR_CODE[tone][1] for s, tone in row) for row in _parallel_pieces(tasks, seconds, ms, width)]


def parallel_demo(t):
    """The sample t seconds in: what to hand to parallel()."""
    tasks = [{'name': name, 'state': 'wait'} if t < start else {'name': name, 'state': 'done', 'note': '{:.1f}s'.format(dur)} if t >= start + dur else {'name': name, 'state': 'run', 'done': (t - start) / dur} for name, start, dur in _PAR_DEMO]
    return {'seconds': min(t, _PAR_END), 'ms': int(math.floor(t * 1000 + .5)), 'tasks': tasks}


class _ParTask:
    def __init__(self):
        self.task = {'name': '', 'state': 'run', 'done': 0}
        self.at = time.time()

    def set(self, done):
        self.task['done'] = done

    def done(self, note=None):
        self.task.update(state='done', note=note if note is not None else '{:.1f}s'.format(time.time() - self.at))

    def fail(self, note=None):
        self.task.update(state='fail', note=note)


class parallel_live:
    """Bars that stay on the screen and redraw as you change them:  with parallel_live() as bars: a = bars.add('lint'); a.set(.4); a.done()"""
    def __init__(self, out=None, width=None):
        self.out, self.width, self.tasks, self.drawn, self.t0 = out or sys.stderr, width, [], 0, time.time()
        self.tty = self.out.isatty()
        self.color = self.tty and not os.environ.get('NO_COLOR')

    def _draw(self):
        import shutil
        now = time.time() - self.t0
        lines = parallel(self.tasks, now, now * 1000, self.width or min(60, (shutil.get_terminal_size().columns or 80) - 1), self.color)
        self.out.write(('\x1b[{}A'.format(self.drawn) if self.drawn else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n\x1b[J')
        self.out.flush()
        self.drawn = len(lines)

    def _loop(self):
        while not self.stopped.wait(.07):
            self._draw()

    def __enter__(self):
        self.stopped = threading.Event()
        if self.tty:
            self.out.write('\x1b[?25l')
            self.thread = threading.Thread(target=self._loop, daemon=True)
            self.thread.start()
        return self

    def add(self, name):
        t = _ParTask()
        t.task['name'] = name
        self.tasks.append(t.task)
        return t

    def __exit__(self, *exc):
        self.stopped.set()
        if self.tty:
            self.thread.join()
            self._draw()
            self.out.write('\x1b[?25h')
        else:
            self.out.write('\n'.join(parallel(self.tasks, time.time() - self.t0, 0, self.width or 41, False)) + '\n')
        self.out.flush()


def parallel_run(cmds, out=None, show=None, always=False, width=None):
    """Runs every command at once, with a row for each. Gives back {'code', 'results'}, where a result is {'cmd', 'code', 'seconds', 'output'}."""
    import shutil
    out, show, cmds = out or sys.stderr, show or sys.stdout, list(cmds)
    tty, t0, drawn = out.isatty(), time.time(), [0]
    color, w = tty and not os.environ.get('NO_COLOR'), width or min(41, (shutil.get_terminal_size().columns or 80) - 1)
    tasks = [{'name': c, 'state': 'busy', 'note': '0s'} for c in cmds]
    results = [{'cmd': c, 'code': None, 'seconds': 0, 'output': ''} for c in cmds]

    def draw():
        now = time.time() - t0
        for t in tasks:
            if t['state'] == 'busy':
                t['note'] = _par_took(now)
        lines = parallel(tasks, now, now * 1000, w, color)
        out.write(('\x1b[{}A'.format(drawn[0]) if drawn[0] else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n\x1b[J')
        out.flush()
        drawn[0] = len(lines)

    def work(i):
        r = results[i]
        try:
            done = subprocess.run(cmds[i], shell=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            r['output'], code = done.stdout.decode('utf-8', 'replace'), done.returncode
        except OSError as e:
            r['output'], code = 'could not run it: {}\n'.format(e), 127
        r['seconds'] = time.time() - t0
        tasks[i].update(state='fail' if code else 'done', note='exit {}'.format(code) if code else '{:.1f}s'.format(r['seconds']))
        r['code'] = code
    threads = [threading.Thread(target=work, args=(i,), daemon=True) for i in range(len(cmds))]
    if tty:
        out.write('\x1b[?25l')
    try:
        for t in threads:
            t.start()
        while any(t.is_alive() for t in threads):
            if tty:
                draw()
            time.sleep(.07)
    except KeyboardInterrupt:
        pass
    finally:
        if tty:
            draw()
            out.write('\x1b[?25h')
        else:
            out.write('\n'.join(parallel(tasks, time.time() - t0, 0, w, False)) + '\n')
        out.flush()
    for r in results:
        if r['output'] and (r['code'] or always):
            head = '── ' + r['cmd'] + ' '
            show.write((_PAR_CODE[1][0] + head + _PAR_CODE[1][1] if show.isatty() and not os.environ.get('NO_COLOR') else head) + '\n' + (r['output'] if r['output'].endswith('\n') else r['output'] + '\n'))
    show.flush()
    bad = [r['code'] for r in results if r['code']]
    return {'code': bad[0] if bad else 0, 'results': results}


def _parallel(args):
    import shutil
    always = args[:1] == ['--show']
    if always:
        args = args[1:]
    if args:
        return parallel_run(args, always=always)['code']
    out = sys.stdout
    width = min(41, (shutil.get_terminal_size().columns or 80) - 1)
    if not out.isatty():
        d = parallel_demo(_PAR_END)
        print('\n'.join(parallel(d['tasks'], d['seconds'], d['ms'], width, False)))
        return 0
    color, t0, drawn = not os.environ.get('NO_COLOR'), time.time(), 0
    out.write('\x1b[?25l')
    try:
        while True:
            t = time.time() - t0
            d = parallel_demo(t)
            lines = parallel(d['tasks'], d['seconds'], d['ms'], width, color)
            out.write(('\x1b[{}A'.format(drawn) if drawn else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n')
            out.flush()
            drawn = len(lines)
            if t >= _PAR_END:
                break
            time.sleep(.05)
    except KeyboardInterrupt:
        pass
    finally:
        out.write('\x1b[?25h')
        out.flush()
    return 0


# ---------------------------------------------------------------------------
# A departure board: tasks on a split-flap board like the ones in train stations
# ---------------------------------------------------------------------------
# python3 cli_kit.py board "pytest" "ruff check ." "mypy ."     runs them all at once, one row each
# python3 cli_kit.py board --show "pytest" "ruff check ."       prints what each one printed, too
# ./deploy.sh | python3 cli_kit.py board -      each line it prints, like "api: building", sets that row's status
# python3 cli_kit.py board                      a sample
# In code: with board_live() as b: b.set('api', 'building'); ...; b.set('api', 'done')
#
# A row is {'name', 'status', 'time', 'tone'}. tone colors the status: 'yellow', 'green', 'red', 1 for dim, or 0 for white.
# Left out, it follows the word: DONE, OK, PASSED, and READY are green, FAILED and ERROR are red, WAITING and QUEUED are dim, and anything else is yellow.

_BOARD_ALPHA = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.:-/'
_BOARD_RATE, _BOARD_STAGGER, _BOARD_STATW, _BOARD_TIMEW = 28, .035, 8, 5
_BOARD_CODE = {0: '\x1b[1;97m', 1: '\x1b[38;5;245m', 'yellow': '\x1b[1;38;5;221m', 'green': '\x1b[1;38;5;114m', 'red': '\x1b[1;38;5;203m', 'head': '\x1b[38;5;179m'}
_BOARD_TILE = ['\x1b[48;5;238m', '\x1b[48;5;240m']
_BOARD_WORDS = {'DONE': 'green', 'OK': 'green', 'PASSED': 'green', 'READY': 'green', 'FAILED': 'red', 'ERROR': 'red', 'WAITING': 1, 'QUEUED': 1, '': 1}
_BOARD_DEMO, _BOARD_END = [['fix checkout bug', 0, 3.4], ['write tests', 1.2, 5.6], ['update docs', 2.4, 4.6], ['review pull request', 3.6, 6.4]], 6.4


def _board_caps(s):
    """Capitals, the way a board has them. Only a to z change, so every language's letters stay as they are."""
    return re.sub('[a-z]', lambda m: chr(ord(m.group()) - 32), str(s))


def _board_fit(s, w):
    a = list(re.sub('[\x00-\x1f\x7f]', ' ', _board_caps(s)))
    return a[:w] + [' '] * max(0, w - len(a))


def _board_turn(a, b, steps):
    """One flap, a number of steps after it started turning from a to b."""
    if a == b:
        return b
    ia, ib, n = _BOARD_ALPHA.find(a), _BOARD_ALPHA.find(b), len(_BOARD_ALPHA)
    if ia < 0 or ib < 0:
        return b if steps > 0 else a
    return b if steps >= (ib - ia + n) % n else _BOARD_ALPHA[(ia + steps) % n]


def board_flap(old, new, t, width):
    """What a field shows t seconds after it started changing: each flap steps through the alphabet until it lands, and they start left to right."""
    a, b = _board_fit(old, width), _board_fit(new, width)
    return ''.join(_board_turn(ch, b[i], int(math.floor(max(0, t - i * _BOARD_STAGGER) * _BOARD_RATE + 1e-9))) for i, ch in enumerate(a))


def board_settle(width):
    """How long the longest change can take, in seconds."""
    return (width - 1) * _BOARD_STAGGER + (len(_BOARD_ALPHA) - 1) / _BOARD_RATE


def _board_tone(status):
    return _BOARD_WORDS.get(_board_caps(status).strip(), 'yellow')


def _board_clock(s):
    s = max(0, int(math.floor(s)))
    return '{}:{:02d}'.format(min(99, s // 60), s % 60)


def _board_pieces(rows=(), width=41):
    """The board as rows of (text, tone, tile): tile is 0 or 1 for the two shades of flap, and None where there is no flap."""
    W = max(24, int(math.floor(width)))
    NAMEW = W - 2 - _BOARD_STATW - 2 - _BOARD_TIMEW
    out = [[('TASK'.ljust(NAMEW) + '  ' + 'STATUS'.ljust(_BOARD_STATW) + '  ' + 'TIME', 'head', None)]]
    for r, row in enumerate(rows):
        line, tone = [], row.get('tone')
        if tone is None:
            tone = _board_tone(row.get('status') or '')
        for text, w, t in ((row.get('name'), NAMEW, 0), (row.get('status'), _BOARD_STATW, tone), (row.get('time'), _BOARD_TIMEW, 0)):
            if line:
                line.append(('  ', 0, None))
            c = sum(len(p[0]) for p in line)
            for k, ch in enumerate(_board_fit('' if text is None else text, w)):
                line.append((ch, t, (r + c + k) % 2))
        out.append(line)
    return out


def board(rows=(), width=41, color=True):
    """The board as lines of text."""
    lines = []
    for row in _board_pieces(rows, width):
        if color:
            lines.append(''.join(_BOARD_CODE[tone] + s + '\x1b[0m' if tile is None else _BOARD_TILE[tile] + _BOARD_CODE[tone] + s + '\x1b[0m' for s, tone, tile in row))
        else:
            lines.append(''.join(p[0] for p in row).rstrip(' '))
    return lines


def board_demo(t, width=41):
    """The sample: four tasks, each waiting, then running, then done, with its own clock."""
    NAMEW = max(24, int(math.floor(width))) - 2 - _BOARD_STATW - 2 - _BOARD_TIMEW
    rows = []
    for r, (name, start_at, to) in enumerate(_BOARD_DEMO):
        start = r * .12
        state = 'DONE' if t >= to else 'RUNNING' if t >= start_at else 'WAITING'
        was = 'RUNNING' if t >= to else 'WAITING' if t >= start_at and start_at > 0 else ''
        since = to if t >= to else start_at if t >= start_at and start_at > 0 else start
        rows.append({'name': board_flap('', name, t - start, NAMEW), 'status': board_flap(was, state, t - since, _BOARD_STATW),
                     'time': board_flap('', _board_clock(min(t, to) - start_at), t - max(start_at, start), _BOARD_TIMEW) if t >= start_at else '', 'tone': _board_tone(state)})
    return {'rows': rows, 'width': width}


class board_live:
    """A live board: set(name, status) adds a row or flips it to its new status, stop() ends it."""

    def __init__(self, out=None, width=None):
        import shutil
        self.out = out or sys.stderr
        self.tty = self.out.isatty()
        self.color = self.tty and not os.environ.get('NO_COLOR')
        self.w = width or min(41, (shutil.get_terminal_size().columns or 80) - 1)
        self.namew = max(24, self.w) - 2 - _BOARD_STATW - 2 - _BOARD_TIMEW
        self.t0, self.rows, self.drawn, self.lock, self.on = time.time(), [], 0, threading.Lock(), True
        self.thread = None
        if self.tty:
            self.out.write('\x1b[?25l')
            self.thread = threading.Thread(target=self._loop, daemon=True)
            self.thread.start()

    def _now(self):
        return time.time() - self.t0

    def _shown(self, row, t, landed=False):
        f = 1e6 if landed else 0  # landed is for the last picture, when nothing is still turning
        if row['time'] is not None:
            clock = board_flap('', row['time'], f + t - row['at'], _BOARD_TIMEW)
        elif row['start'] is None:
            clock = ''
        else:
            clock = board_flap('', _board_clock((t if row['end'] is None else row['end']) - row['start']), f + t - row['start'], _BOARD_TIMEW)
        return {'name': board_flap('', row['name'], f + t - row['born'], self.namew), 'status': board_flap(row['was'], row['status'], f + t - row['at'], _BOARD_STATW), 'time': clock, 'tone': row['tone']}

    def _draw(self):
        with self.lock:
            t = self._now()
            lines = board([self._shown(r, t) for r in self.rows], self.w, self.color)
            self.out.write(('\x1b[{}A'.format(self.drawn) if self.drawn else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n\x1b[J')
            self.out.flush()
            self.drawn = len(lines)

    def _loop(self):
        while self.on:
            self._draw()
            time.sleep(.033)

    def set(self, name, status, time=None, tone=None):
        """time is the words for the last column: left out, it is a clock that runs while the row is under way."""
        with self.lock:
            t = self._now()
            row = next((r for r in self.rows if r['name'] == name), None)
            if row is None:
                row = {'name': name, 'status': '', 'was': '', 'at': t, 'born': t, 'start': None, 'end': None, 'time': None, 'tone': 1}
                self.rows.append(row)
            row['was'] = self._shown(row, t)['status']
            row.update(status=str(status), at=t, time=time, tone=_board_tone(status) if tone is None else tone)
            # the clock starts when the row is first under way, and stops when it turns green or red
            if row['tone'] in ('yellow', 0):
                if row['start'] is None or row['end'] is not None:
                    row['start'] = t
                row['end'] = None
            elif row['tone'] != 1:
                if row['start'] is None:
                    row['start'] = t
                if row['end'] is None:
                    row['end'] = t

    def stop(self):
        """Waits for the last flaps to land, then leaves the board on screen."""
        if not self.on:
            return
        if self.tty:
            last = max([0] + [max(r['at'] + board_settle(_BOARD_STATW), r['born'] + board_settle(self.namew)) for r in self.rows]) - self._now()
            try:
                time.sleep(max(0, last) + .06)
            except KeyboardInterrupt:
                pass
        self.on = False
        if self.thread:
            self.thread.join()
        if self.tty:
            self._draw()
            self.out.write('\x1b[?25h')
        else:
            t = self._now()
            self.out.write('\n'.join(board([self._shown(r, t, True) for r in self.rows], self.w, False)) + '\n')
        self.out.flush()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.stop()


def board_run(cmds, out=None, show=None, always=False, width=None):
    """Runs every command at once, one row each. Gives back {'code', 'results'}, where a result is {'cmd', 'code', 'seconds', 'output'}."""
    show, cmds = show or sys.stdout, list(cmds)
    live, t0 = board_live(out, width), time.time()
    results = [{'cmd': c, 'code': None, 'seconds': 0, 'output': ''} for c in cmds]

    def work(i):
        r = results[i]
        try:
            done = subprocess.run(cmds[i], shell=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            r['output'], code = done.stdout.decode('utf-8', 'replace'), done.returncode
        except OSError as e:
            r['output'], code = 'could not run it: {}\n'.format(e), 127
        r['seconds'], r['code'] = time.time() - t0, code
        live.set(cmds[i], 'failed' if code else 'done')
    threads = [threading.Thread(target=work, args=(i,), daemon=True) for i in range(len(cmds))]
    try:
        for i, t in enumerate(threads):
            live.set(cmds[i], 'running')
            t.start()
        while any(t.is_alive() for t in threads):
            time.sleep(.05)
    except KeyboardInterrupt:
        pass
    live.stop()
    for r in results:
        if r['output'] and (r['code'] or always):
            head = '── ' + r['cmd'] + ' '
            show.write(('\x1b[2m' + head + '\x1b[22m' if show.isatty() and not os.environ.get('NO_COLOR') else head) + '\n' + (r['output'] if r['output'].endswith('\n') else r['output'] + '\n'))
    show.flush()
    bad = [r['code'] for r in results if r['code']]
    return {'code': bad[0] if bad else 0, 'results': results}


def board_line(line):
    """A line like "api: building" or "api<tab>building" is a row and its status."""
    m = re.match(r'^\s*(.*?)\s*(?:\t|: )\s*(.*?)\s*$', line)
    return [m.group(1), m.group(2)] if m and m.group(1) else None


def _board(args):
    import shutil
    always = args[:1] == ['--show']
    if always:
        args = args[1:]
    if args[:1] == ['-']:
        live = board_live()
        try:
            for raw in sys.stdin:
                row = board_line(raw.rstrip('\n'))
                if row:
                    live.set(row[0], row[1])
        except KeyboardInterrupt:
            pass
        live.stop()
        return 0
    if args:
        return board_run(args, always=always)['code']
    out = sys.stdout
    width, end = min(41, (shutil.get_terminal_size().columns or 80) - 1), _BOARD_END + board_settle(_BOARD_STATW)
    if not out.isatty():
        print('\n'.join(board(board_demo(end, width)['rows'], width, False)))
        return 0
    color, t0, drawn = not os.environ.get('NO_COLOR'), time.time(), 0
    out.write('\x1b[?25l')
    try:
        while True:
            t = min(end, time.time() - t0)
            lines = board(board_demo(t, width)['rows'], width, color)
            out.write(('\x1b[{}A'.format(drawn) if drawn else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n')
            out.flush()
            drawn = len(lines)
            if t >= end:
                break
            time.sleep(.033)
    except KeyboardInterrupt:
        pass
    finally:
        out.write('\x1b[?25h')
        out.flush()
    return 0


# ---------------------------------------------------------------------------
# A waterfall: steps that run one after another, drawn as water
# ---------------------------------------------------------------------------
# python3 cli_kit.py waterfall "pip install -r requirements.txt" "pytest"     runs them in order, and stops at the first one that fails
# python3 cli_kit.py waterfall --show "make" "make test"                      prints what each one printed, too
# python3 cli_kit.py waterfall                  a sample
# In code: print('\n'.join(waterfall(steps, now)))
#
# Each step is a river as long as the time it took, and when it ends the water falls to the next one.
# A step is {'name', 'start', 'end', 'state', 'note'}. start and end are seconds since the first step began, and end is left out while it runs.
# state is 'run', 'done', 'fail', or 'wait'. note is the words at the end of its row: left out, it is the time the step took.

_WF_FRAMES, _WF_RIVER, _WF_FALL, _WF_SPLASH = ['◌', '○', '◎', '◉', '●', '◉', '◎', '○'], '▁▂▃▄▃▂', ['█', '▓', '█', '▒'], ['▆', '▅']
_WF_NAMEW, _WF_NOTE, _WF_FALLS, _WF_DROP, _WF_MINSPAN, _WF_HEAD, _WF_POOL, _WF_POND = 13, 6, 2, .07, 6, .92, 40, '▁▂▃▂'
# the blue of each piece of water: the crest of a wave and the thin part of a fall are the palest
_WF_BLUE = {'▁': 'a', '▂': 'a', '▃': 'b', '▄': 'c', '█': 'a', '▓': 'b', '▒': 'c'}
_WF_CODE = {1: ('\x1b[2m', '\x1b[22m'), 'green': ('\x1b[32m', '\x1b[39m'), 'red': ('\x1b[31m', '\x1b[39m'), 'a': ('\x1b[38;5;39m', '\x1b[39m'), 'b': ('\x1b[38;5;45m', '\x1b[39m'), 'c': ('\x1b[38;5;123m', '\x1b[39m')}
# three steps of a build, one after another: how long each takes
_WF_DEMO, _WF_END = [('install', 1.8), ('build', 2.6), ('test', 2.0)], 6.4


def _wf_cut(s, w):
    return s if len(s) <= w else s[:max(0, w - 1)] + '…'


def _wf_took(s):
    s = max(0, int(math.floor(s)))
    return '{}s'.format(s) if s < 60 else '{}m {:02d}s'.format(s // 60, s % 60)


def _wf_num(v):
    try:
        return float(v) if v is not None else 0
    except (TypeError, ValueError):
        return 0


def _wf_layout(steps, now, width):
    """Where the picture stands: how wide the chart is, how many seconds it spans, and the last moment anything ran."""
    W = max(28, int(math.floor(width)))
    CH = W - 2 - _WF_NAMEW - 1 - _WF_NOTE
    ends = [_wf_num(s.get('end')) for s in steps if s.get('state') in ('done', 'fail')]
    over = len(steps) > 0 and all(s.get('state') in ('done', 'fail', 'wait') for s in steps) and len(ends) > 0
    last = max(ends) if ends else 0
    T = last if over else max(0, now)
    return {'W': W, 'CH': CH, 'over': over, 'last': last, 'T': T, 'span': max(_WF_MINSPAN, T / _WF_HEAD)}


def _waterfall_pieces(steps=(), now=0, width=41):
    """The picture as rows of (text, tone): 0 is plain, 1 is dim, 'green' and 'red' are colors, and 'a', 'b', and 'c' are three blues of water."""
    steps, now = list(steps), max(0, _wf_num(now))
    L = _wf_layout(steps, now, width)
    W, CH, LEFT, rows = L['W'], L['CH'], 2 + _WF_NAMEW + 1, []
    tick = lambda n: int(math.floor(now * n + 1e-9))

    def pack(cells):
        out = []
        for ch, tone in cells:
            if out and out[-1][1] == tone:
                out[-1][0] += ch
            else:
                out.append([ch, tone])
        return [tuple(p) for p in out]
    blank = lambda: [[' ', 0] for _ in range(W)]
    all_done = len(steps) > 0 and all(s.get('state') == 'done' for s in steps)
    land, land_at = None, 0
    for i, step in enumerate(steps):
        state, line = step.get('state') or 'run', blank()
        flowing = state in ('run', 'done', 'fail')
        line[0] = ['✔', 'green'] if state == 'done' else ['✖', 'red'] if state == 'fail' else ['·', 1] if state == 'wait' else [_WF_FRAMES[tick(1000 / 120) % len(_WF_FRAMES)], 0]
        for k, ch in enumerate(_wf_cut(str(step.get('name')), _WF_NAMEW)):
            line[2 + k] = [ch, 1 if state == 'wait' else 0]
        start = _wf_num(step.get('start'))
        end = L['T'] if state == 'run' else _wf_num(step.get('end'))
        if step.get('note') is not None:
            note = str(step.get('note'))
        else:
            note = '' if state == 'wait' else _wf_took(end - start) if state == 'run' else '{:.1f}s'.format(math.floor((end - start) * 10 + .5) / 10)
        note = _wf_cut(note, _WF_NOTE)
        for k, ch in enumerate(note):
            line[W - len(note) + k] = [ch, 1]
        a, b = 0, -1
        if flowing:
            a = min(CH - 1, int(math.floor(start / L['span'] * CH)))
            b = max(a, min(CH - 1, int(math.ceil(end / L['span'] * CH)) - 1))
            for c in range(a, b + 1):
                p = (c - tick(9)) % len(_WF_RIVER)
                line[LEFT + c] = [_WF_RIVER[p], 'red' if state == 'fail' else _WF_BLUE[_WF_RIVER[p]]]
            # the water stands taller where it lands from the step above, and the front of a river that is still running is pale
            if state != 'fail' and i > 0 and b > a:
                line[LEFT + a] = [_WF_SPLASH[tick(4) % len(_WF_SPLASH)], 'c']
            if state == 'run':
                line[LEFT + b] = ['▄', 'c']
        rows.append(pack(line))
        # the fall under a finished step: it drops a row at a time, and it is always the same height, so nothing below it moves
        for k in range(_WF_FALLS):
            fall = blank()
            if state == 'done' and now >= end + k * _WF_DROP:
                # two cells wide where the river is, so it reads as water and not as a line
                for c in range(max(a, b - 1), b + 1):
                    f = (tick(12) - k + (b - c) * 2) % len(_WF_FALL)
                    fall[LEFT + c] = [_WF_FALL[f], _WF_BLUE[_WF_FALL[f]]]
            rows.append(pack(fall))
        if state == 'done' and i == len(steps) - 1:
            land, land_at = LEFT + b, end + _WF_FALLS * _WF_DROP
    # the pool at the bottom: it spreads from where the last fall lands, once every step is done
    pool = blank()
    if all_done and land is not None and now >= land_at:
        r = int(math.floor((now - land_at) * _WF_POOL))
        for c in range(max(0, land - r), min(W - 1, land + r) + 1):
            p = (c + tick(5)) % len(_WF_POND)
            pool[c] = [_WF_POND[p], _WF_BLUE[_WF_POND[p]]]
    rows.append(pack(pool))
    done, failed = len([s for s in steps if s.get('state') == 'done']), len([s for s in steps if s.get('state') == 'fail'])
    rows += [[('', 0)], [(_wf_cut('{} of {} done{}  {}'.format(done, len(steps), ', {} failed'.format(failed) if failed else '', _wf_took(L['T'])), W), 1)]]
    return rows


def waterfall(steps=(), now=0, width=41, color=True):
    """The picture as lines of text, ready to print."""
    return [''.join(s if not color or not tone else _WF_CODE[tone][0] + s + _WF_CODE[tone][1] for s, tone in row).rstrip(' ') for row in _waterfall_pieces(steps, now, width)]


def waterfall_settle(width=41):
    """How long the pool takes to reach both sides once the last step is done, in seconds."""
    return _WF_FALLS * _WF_DROP + max(28, int(math.floor(width))) / _WF_POOL


def waterfall_demo(t):
    """The sample t seconds in: what to hand to waterfall()."""
    at, steps = 0, []
    for name, dur in _WF_DEMO:
        start = at
        at += dur
        steps.append({'name': name, 'start': start, 'end': at, 'state': 'done'} if t >= at else {'name': name, 'start': start, 'state': 'run'} if t >= start else {'name': name, 'state': 'wait'})
    return {'steps': steps, 'now': t}


def waterfall_run(cmds, out=None, show=None, always=False, width=None):
    """Runs the commands one after another, and stops at the first one that fails. Gives back {'code', 'results'}, where a result is {'cmd', 'code', 'seconds', 'output'}."""
    import shutil
    out, show, cmds = out or sys.stderr, show or sys.stdout, list(cmds)
    tty, t0, drawn = out.isatty(), time.time(), [0]
    color, w = tty and not os.environ.get('NO_COLOR'), width or min(41, (shutil.get_terminal_size().columns or 80) - 1)
    steps = [{'name': c, 'state': 'wait'} for c in cmds]
    results = [{'cmd': c, 'code': None, 'seconds': 0, 'output': ''} for c in cmds]
    now = lambda: time.time() - t0

    def draw():
        lines = waterfall(steps, now(), w, color)
        out.write(('\x1b[{}A'.format(drawn[0]) if drawn[0] else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n\x1b[J')
        out.flush()
        drawn[0] = len(lines)

    def work():
        for i, cmd in enumerate(cmds):
            r, step = results[i], steps[i]
            step['start'] = now()
            step['state'] = 'run'
            try:
                done = subprocess.run(cmd, shell=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                r['output'], code = done.stdout.decode('utf-8', 'replace'), done.returncode
            except OSError as e:
                r['output'], code = 'could not run it: {}\n'.format(e), 127
            step['end'] = now()
            r['seconds'], r['code'] = step['end'] - step['start'], code
            if code:
                step['note'] = 'exit {}'.format(code)
                step['state'] = 'fail'
                return
            step['state'] = 'done'
    thread = threading.Thread(target=work, daemon=True)
    if tty:
        out.write('\x1b[?25l')
    try:
        thread.start()
        while thread.is_alive():
            if tty:
                draw()
            time.sleep(.05)
        # the pool gets its moment when everything passed
        if tty and steps and all(s['state'] == 'done' for s in steps):
            until = time.time() + waterfall_settle(w)
            while time.time() < until:
                draw()
                time.sleep(.05)
    except KeyboardInterrupt:
        pass
    finally:
        if tty:
            draw()
            out.write('\x1b[?25h')
        else:
            out.write('\n'.join(waterfall(steps, now() + 99, w, False)) + '\n')
        out.flush()
    for r in results:
        if r['output'] and (r['code'] or always):
            head = '── ' + r['cmd'] + ' '
            show.write(('\x1b[2m' + head + '\x1b[22m' if show.isatty() and not os.environ.get('NO_COLOR') else head) + '\n' + (r['output'] if r['output'].endswith('\n') else r['output'] + '\n'))
    show.flush()
    bad = [r['code'] for r in results if r['code']]
    return {'code': bad[0] if bad else 0, 'results': results}


def _waterfall(args):
    import shutil
    always = args[:1] == ['--show']
    if always:
        args = args[1:]
    if args:
        return waterfall_run(args, always=always)['code']
    out = sys.stdout
    width = min(41, (shutil.get_terminal_size().columns or 80) - 1)
    end = _WF_END + waterfall_settle(width)
    if not out.isatty():
        print('\n'.join(waterfall(waterfall_demo(end + 99)['steps'], end + 99, width, False)))
        return 0
    color, t0, drawn = not os.environ.get('NO_COLOR'), time.time(), 0
    out.write('\x1b[?25l')
    try:
        while True:
            t = min(end, time.time() - t0)
            lines = waterfall(waterfall_demo(t)['steps'], t, width, color)
            out.write(('\x1b[{}A'.format(drawn) if drawn else '') + '\n'.join('\r\x1b[2K' + l for l in lines) + '\n')
            out.flush()
            drawn = len(lines)
            if t >= end:
                break
            time.sleep(.05)
    except KeyboardInterrupt:
        pass
    finally:
        out.write('\x1b[?25h')
        out.flush()
    return 0


# ---------------------------------------------------------------------------
# A status line for coding agents: a spinner, the model, how much of your plan is used and when it resets, and how full the context is.
# Works where the agent runs a command for its status line and hands it JSON: Claude Code, Grok Build, and the Antigravity CLI.

_STATUS_DEMO = {'model': {'display_name': 'Fable 5.2'}, 'context_window': {'used_percentage': 31}, 'cost': {'total_cost_usd': 0.42}, 'rate_limits': {'five_hour': {'used_percentage': 41, 'resets_at': 8043}, 'seven_day': {'used_percentage': 22, 'resets_at': 400000}}}
_STATUS_CODE = {1: ('\x1b[2m', '\x1b[22m'), 'green': ('\x1b[32m', '\x1b[39m'), 'yellow': ('\x1b[33m', '\x1b[39m'), 'red': ('\x1b[31m', '\x1b[39m')}
_STATUS_SETUP = """Claude Code: add to ~/.claude/settings.json

  "statusLine": { "type": "command", "command": "cli-kit statusline", "refreshInterval": 1 }

Grok Build: add to ~/.grok/config.toml, then start Grok again

  [ui.status_line]
  type = "command"
  command = "cli-kit statusline"
  refresh_interval = 1

Antigravity CLI: add to ~/.gemini/antigravity-cli/settings.json

  "statusLine": { "type": "command", "command": "cli-kit statusline" }

Codex takes a status line only through its experimental provider, OpenCode through a plugin, and T3 Code not at all, so they are not here yet."""


def _status_num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None


def _status_pct(v):
    return None if _status_num(v) is None else max(0, min(100, v))


def _status_until(s):
    s = max(0, math.floor(s))
    if s >= 86400:
        return 'resets in {} d {} h'.format(s // 86400, s % 86400 // 3600)
    if s >= 3600:
        return 'resets in {} h {} m'.format(s // 3600, s % 3600 // 60)
    return 'resets in {} m'.format(s // 60) if s >= 60 else 'resets in {} s'.format(s)


def statusline_read(data, now=None):
    """What the agent sent, whichever agent it was: model, plan and context (percents used), resets (seconds from now), cost (dollars), width.
    Anything it did not send is None."""
    now = time.time() if now is None else now
    d = data if isinstance(data, dict) else {}
    m = d.get('model')
    model = (m.get('display_name') or m.get('id')) if isinstance(m, dict) else m if isinstance(m, str) else None
    plan = resets = None
    limits = d.get('rate_limits')
    for w in (limits.values() if isinstance(limits, dict) else ()):  # Claude Code: the fuller window is the one that matters
        used = _status_pct(w.get('used_percentage')) if isinstance(w, dict) else None
        if used is not None and (plan is None or used > plan):
            plan, resets = used, None if _status_num(w.get('resets_at')) is None else w['resets_at'] - now
    quota = d.get('quota')
    for b in (quota.values() if isinstance(quota, dict) else ()):  # Antigravity CLI: the emptiest bucket is the one that matters
        left = _status_num(b.get('remaining_fraction')) if isinstance(b, dict) else None
        if left is None:
            continue
        used = _status_pct((1 - left) * 100)
        if plan is None or used > plan:
            plan, resets = used, _status_num(b.get('reset_in_seconds'))
    cw = d.get('context_window') if isinstance(d.get('context_window'), dict) else {}
    cost = d.get('cost') if isinstance(d.get('cost'), dict) else {}
    return {'model': str(model) if model else None, 'plan': plan, 'resets': resets, 'context': _status_pct(cw.get('used_percentage')),
            'cost': cost.get('total_cost_usd') if _status_num(cost.get('total_cost_usd')) is not None else _status_num(cost.get('total_usd')), 'width': _status_num(d.get('terminal_width'))}


def _status_pieces(data, now=None, spinner='thinking', width=None):
    now = time.time() if now is None else now
    r = statusline_read(data, now)
    frames = SPINNERS.get(spinner, SPINNERS['thinking'])[2]
    dot = (' · ', 1)
    limit = max(20, math.floor(width if _status_num(width) is not None else r['width'] if r['width'] is not None else 80))
    parts = [[9, [(frames[math.floor(now) % len(frames)], 0), (' ' + (r['model'] or 'agent'), 0)], False]]
    if r['plan'] is not None:
        used = math.floor(r['plan'] + 1e-9)
        tone = 'red' if used > 80 else 'yellow' if used > 50 else 'green'
        full = max(0, min(10, math.floor(r['plan'] / 10 + .5)))
        parts.append([3, [dot, ('█' * full, tone), ('░' * (10 - full), 1)], False])
        parts.append([8, [(' {}%'.format(used), tone)], True])
        if r['resets'] is not None and r['resets'] > 0:
            parts.append([1, [dot, (_status_until(r['resets']), 1)], False])
    elif r['cost'] is not None:
        cents = math.floor(max(0, r['cost']) * 100 + .5)
        parts.append([8, [dot, ('${}.{:02d}'.format(cents // 100, cents % 100), 0)], False])
    if r['context'] is not None:
        parts.append([2, [dot, ('context {}%'.format(math.floor(r['context'] + 1e-9)), 1)], False])
    while sum(len(q[0]) for x in parts for q in x[1]) > limit and len(parts) > 1:  # too wide: the least needed part goes first
        low = min(x[0] for x in parts[1:])
        del parts[next(i for i, x in enumerate(parts) if i and x[0] == low)]
    out = []
    for i, (keep, p, glue) in enumerate(parts):
        if glue and parts[i - 1][0] != 3:  # a percent with no bar in front of it still needs its dot
            out += [dot, (p[0][0].strip(), p[0][1])]
        else:
            out += p
    return out


def statusline(data, now=None, spinner='thinking', width=None, color=True):
    """The status line as text, from the JSON an agent hands its status line command."""
    return ''.join(s if not color or not tone else _STATUS_CODE[tone][0] + s + _STATUS_CODE[tone][1] for s, tone in _status_pieces(data, now, spinner, width))


def _statusline(args):
    import json
    color = not os.environ.get('NO_COLOR')
    spinner = next((a for a in args if not a.startswith('-')), 'thinking')
    if '--setup' in args:
        print(_STATUS_SETUP)
        return 0
    if '--demo' in args:
        print(statusline(_STATUS_DEMO, 0, spinner, None, color and sys.stdout.isatty()))
        return 0
    if sys.stdin.isatty():
        print('This runs inside an agent, which hands it the numbers. To see how to set it up:  cli-kit statusline --setup\nTo see one line from sample numbers:               cli-kit statusline --demo')
        return 0
    try:
        data = json.loads(sys.stdin.read())
    except ValueError:
        data = {}
    _xr_keep(data)
    cols = os.environ.get('COLUMNS', '')
    print(statusline(data, None, spinner, int(cols) - 4 if cols.isdigit() and int(cols) > 0 else None, color))
    return 0


# ---------------------------------------------------------------------------
# Twelve Christmas loaders, drawn in color with half blocks: each is 17 characters wide and 9 lines tall, and loops every 6 seconds.

XMAS = ['tree', 'cane', 'globe', 'deer', 'wreath', 'snowman', 'stocking', 'flake', 'cookie', 'chimney', 'gift', 'fire']
_XMAS_DATA = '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'
_xmas_raw = []


def _xmas_bytes():
    """Every dot of every frame: 12 loaders, 60 frames each, 17 by 17 dots, three bytes a dot; black is an empty dot."""
    if not _xmas_raw:
        import base64
        import zlib
        _xmas_raw.append(zlib.decompress(base64.b64decode(_XMAS_DATA)))
    return _xmas_raw[0]


def _xmas_pixels(name, seconds=0):
    if name not in XMAS:
        raise ValueError('No Christmas loader called "{}". Try: {}'.format(name, ', '.join(XMAS)))
    data, at = _xmas_bytes(), (XMAS.index(name) * 60 + int(math.floor(seconds * 10 + 1e-6)) % 60) * 867
    return [tuple(data[at + i * 3:at + i * 3 + 3]) if any(data[at + i * 3:at + i * 3 + 3]) else None for i in range(289)]


def _xmas_code(p, ground, color):
    lead = '\x1b[' + ('48' if ground else '38')
    if color == 256:
        return lead + ';5;{}m'.format(16 + 36 * ((p[0] * 5 + 127) // 255) + 6 * ((p[1] * 5 + 127) // 255) + (p[2] * 5 + 127) // 255)
    return lead + ';2;{};{};{}m'.format(p[0], p[1], p[2])


def xmas(name, seconds=0, color=True):
    """One Christmas loader as 9 lines: tree, cane, globe, deer, wreath, snowman, stocking, flake, cookie, chimney, gift, or fire.
    color is True for full color, 256 for older terminals, False for none."""
    px, lines = _xmas_pixels(name, seconds), []
    for r in range(9):
        s, inked = '', False
        for x in range(17):
            top, bot = px[2 * r * 17 + x], px[(2 * r + 1) * 17 + x] if 2 * r + 1 < 17 else None
            if not top and not bot:
                s += ('\x1b[0m' if inked else '') + ' '
                inked = False
            elif not color:
                s += '█' if top and bot else '▀' if top else '▄'
            else:
                s += '\x1b[0m' + (_xmas_code(top, False, color) + _xmas_code(bot, True, color) + '▀' if top and bot else _xmas_code(top, False, color) + '▀' if top else _xmas_code(bot, False, color) + '▄')
                inked = True
        lines.append(s + ('\x1b[0m' if inked else ''))
    return lines


def xmas_grid(seconds=0, width=80, height=24, color=True):
    """A page of the loaders side by side with their names under them; the page changes every 4 seconds."""
    across = max(1, min(6, (width + 3) // 20))
    down = max(1, min(-(-12 // across), (height + 1) // 11))
    pages = -(-12 // (across * down))
    page, lines = int(math.floor(seconds / 4 + 1e-6)) % pages, []
    for d in range(down):
        names = XMAS[(page * down + d) * across:(page * down + d + 1) * across]
        if not names:
            break
        if d:
            lines.append('')
        blocks = [xmas(n, seconds, color) for n in names]
        for r in range(9):
            lines.append('   '.join(b[r] for b in blocks))
        cells = []
        for n in names:
            left = (17 - len(n)) // 2
            cells.append(' ' * left + ('\x1b[2m' + n + '\x1b[22m' if color else n) + ' ' * (17 - left - len(n)))
        lines.append('   '.join(cells).rstrip(' '))
    return lines


def xmas_list(seconds=0, height=24, color=True):
    """The same loaders as a list, one under the other, with the name beside each."""
    per = max(1, min(12, (height + 1) // 10))
    page, lines = int(math.floor(seconds / 4 + 1e-6)) % -(-12 // per), []
    for k, n in enumerate(XMAS[page * per:(page + 1) * per]):
        if k:
            lines.append('')
        for r, l in enumerate(xmas(n, seconds, color)):
            lines.append(l + '   ' + ('\x1b[2m' + n + '\x1b[22m' if color else n) if r == 4 else l)
    return lines


def _xmas_mode():
    if os.environ.get('NO_COLOR'):
        return False
    return True if re.search('truecolor|24bit', os.environ.get('COLORTERM', ''), re.I) else 256


class _XmasPlay:
    """Draws lines() again and again in place until stop() is called."""

    def __init__(self, lines, out):
        self.lines, self.out, self.drawn, self.began, self.end = lines, out, 0, time.time(), threading.Event()
        out.write('\x1b[?25l')
        self.draw()
        self.thread = threading.Thread(target=self.loop, daemon=True)
        self.thread.start()

    def draw(self):
        l = self.lines(time.time() - self.began)
        self.out.write(('\x1b[{}A'.format(self.drawn) if self.drawn else '') + '\n'.join('\r\x1b[2K' + x for x in l) + '\n')
        self.out.flush()
        self.drawn = len(l)

    def loop(self):
        while not self.end.wait(.1):
            self.draw()

    def stop(self, keep=False):
        self.end.set()
        self.thread.join()
        self.out.write(('' if keep or not self.drawn else '\x1b[{}A\x1b[J'.format(self.drawn)) + '\x1b[?25h')
        self.out.flush()


class xmas_loading:
    """One Christmas loader while your own work runs:  with xmas_loading('gift'): work()"""

    def __init__(self, name='gift', out=None):
        _xmas_pixels(name)
        self.name, self.out, self.play = name, out or sys.stderr, None

    def __enter__(self):
        if _live(self.out):
            self.play = _XmasPlay(lambda s: xmas(self.name, s, _xmas_mode()), self.out)
        return self

    def __exit__(self, *a):
        if self.play:
            self.play.stop()
        return False


def _xmas(args):
    import shutil
    as_list, args = '--list' in args, [a for a in args if a != '--list']
    cmd = args[args.index('--') + 1:] if '--' in args else None
    name = (args[:args.index('--')] if '--' in args else args)[:1]
    name = name[0] if name else 'loaders'
    if name != 'loaders' and name not in XMAS:
        print('No Christmas loader called "{}". Try: {}'.format(name, ', '.join(XMAS)), file=sys.stderr)
        return 1
    if cmd:
        if name == 'loaders':
            print('Name one to run with a command:  cli-kit christmas gift -- npm install', file=sys.stderr)
            return 1
        with xmas_loading(name):
            try:
                got = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                code, said, err = got.returncode, got.stdout, got.stderr
            except OSError as e:
                code, said, err = 127, b'', (str(e) + '\n').encode()
        sys.stdout.flush()
        sys.stdout.buffer.write(said)
        sys.stdout.flush()
        sys.stderr.buffer.write(err)
        sys.stderr.flush()
        return code

    def lines(s):
        size = shutil.get_terminal_size((80, 24))
        if name == 'loaders' and as_list:
            return xmas_list(s, size.lines - 1, _xmas_mode())
        return xmas_grid(s, size.columns - 1, size.lines - 1, _xmas_mode()) if name == 'loaders' else xmas(name, s, _xmas_mode())
    if not sys.stdout.isatty():
        print('\n'.join(lines(0)))
        return 0
    p = _XmasPlay(lines, sys.stdout)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        p.stop(True)
    return 130


# Six charts in typed characters. Each one gives rows of (text, tone): tone 0 is plain, 1 is dim.
CHARTS = ['line', 'columns', 'candles', 'heat', 'bars', 'ring']


class _ChartDots:
    """A drawing surface of braille dots: w x h characters, 2w x 4h dots."""

    def __init__(self, w, h):
        self.w, self.h, self.b = w, h, [0] * (w * h)

    def set(self, x, y):
        x, y = _round(x), _round(y)
        if 0 <= x < self.w * 2 and 0 <= y < self.h * 4:
            self.b[(y >> 2) * self.w + (x >> 1)] |= _BIT[x & 1][y & 3]

    def line(self, x0, y0, x1, y1):
        n = max(1, math.ceil(max(abs(x1 - x0), abs(y1 - y0))))
        for i in range(n + 1):
            self.set(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)

    def rows(self):
        return [[(''.join(chr(0x2800 + v) if v else ' ' for v in self.b[r * self.w:(r + 1) * self.w]), 0)] for r in range(self.h)]


def _chart_squeeze(v, n):
    """More numbers than there is room for: neighbors share a place, as their average."""
    if len(v) <= n:
        return v
    out = []
    for i in range(n):
        a, b, total = i * len(v) // n, (i + 1) * len(v) // n, 0
        for k in range(a, b):
            total += v[k]
        out.append(total / (b - a))
    return out


def _chart_range(v, low, high):
    low = min(v) if low is None else low
    high = max(v) if high is None else high
    return low, high if high > low else low + 1


def _chart_at(x, a, b):
    return max(a, min(b, x))


def _chart_line(v, w, h, low, high):
    v = _chart_squeeze(v, w * 2)
    low, high = _chart_range(v, low, high)
    d, spots = _ChartDots(w, h), []
    for i, q in enumerate(v):
        spots.append((i * (w * 2 - 1) / (len(v) - 1) if len(v) > 1 else 0, (h * 4 - 1) * (1 - (q - low) / (high - low))))
    for i, (x, y) in enumerate(spots):
        d.line(*spots[max(0, i - 1)], x, y)
    return d.rows()


def _chart_columns(v, w, h, low, high):
    v = _chart_squeeze(v, w)
    low, high = _chart_range(v, min([0] + list(v)) if low is None else low, high)
    gap, e = ' ' if len(v) * 2 <= w else '', [_chart_at(_round((q - low) / (high - low) * h * 8), 1, h * 8) for q in v]
    return [[(''.join(gap + (' ' + UP)[_chart_at(q - (h - 1 - r) * 8, 0, 8)] for q in e), 0)] for r in range(h)]


def _chart_candles(v, w, h, low, high):
    gap, v = ' ' if len(v) * 2 <= w else '', v[-w:]
    low, high = _chart_range([q for c in v for q in c], low, high)

    def row(q):
        return _chart_at(math.floor((high - q) / (high - low) * h), 0, h - 1)
    out = []
    for r in range(h):
        line = []
        for o, top, bottom, c in v:
            line.append((gap, 0))
            line.append(('█' if c >= o else '░', 0) if row(max(o, c)) <= r <= row(min(o, c)) else ('│', 1) if row(top) <= r <= row(bottom) else (' ', 0))
        out.append(line)
    return out


def _chart_heat(v, w, h, low, high):
    low, high = _chart_range([q for row in v for q in row], low, high)
    return [[('·░▒█'[k], 0 if k else 1) for k in (_chart_at(math.floor((q - low) / (high - low) * 4), 0, 3) for q in _chart_squeeze(row, w))] for row in v]


def _chart_bars(v, w, h, low, high):
    names = [str(n) for n, _ in v]
    wide = min(max(len(n) for n in names), max(1, w >> 1))
    room, low = max(1, w - wide - 1), 0 if low is None else low
    high = _chart_range([q for _, q in v], low, high)[1]
    out = []
    for i, (_, q) in enumerate(v):
        e = _chart_at(_round((q - low) / (high - low) * room * 8), 0, room * 8)
        out.append([(names[i][:wide].ljust(wide + 1), 1), ('█' * (e >> 3) + (LEFT[e & 7] if e & 7 else ''), 0)])
    return out


def _chart_ring(p, w, h, low, high):
    p = _chart_at(p, 0, 1)
    d, cx, cy, big, n = _ChartDots(h * 2 + 1, h), h * 2 + .5, h * 2 - .5, h * 2 - .6, max(240, h * 48)
    small = big * 32 / 47
    for a in range(n):
        q = a / n
        angle = q * 2 * math.pi - math.pi / 2
        cos, sin = math.cos(angle), math.sin(angle)
        if q <= p and p > 0:
            k = 0
            while small + k * .5 <= big + .01:
                d.set(cx + (small + k * .5) * cos, cy + (small + k * .5) * sin)
                k += 1
        else:
            d.set(cx + (big - .2) * cos, cy + (big - .2) * sin)
    return d.rows()


_CHART_DRAW = {'line': _chart_line, 'columns': _chart_columns, 'candles': _chart_candles, 'heat': _chart_heat, 'bars': _chart_bars, 'ring': _chart_ring}


def _chart_paint(rows, color):
    return [''.join('\x1b[2m{}\x1b[22m'.format(s) if color and tone and s.strip() else s for s, tone in row).rstrip(' ') for row in rows]


def chart(kind, data, width=40, height=5, low=None, high=None, color=True):
    """A chart in typed characters, as lines of text:

        print('\\n'.join(chart('line', [3, 9, 4, 7])))

    line and columns take a list of numbers, candles a list of (open, high, low, close), heat a list of rows,
    bars a list of (name, number), and ring one number from 0 to 1. low and high are the bottom and the top;
    leave them out and they come from your numbers. See CHARTS for the names."""
    if kind not in _CHART_DRAW:
        raise ValueError('Nothing called "{}". There is {}.'.format(kind, ', '.join(CHARTS)))
    if kind != 'ring':
        data = list(data.items()) if isinstance(data, dict) else list(data)
        if not data:
            return []
    return _chart_paint(_CHART_DRAW[kind](data, max(1, width), max(1, height), low, high), color)


def _charts_demo(T, color=True):
    """The six in the video, T seconds in. Every wave repeats inside 8 seconds, so it loops."""
    tau = 2 * math.pi

    def w(k, ph=0):
        return math.sin(tau * (k * T / 8) + ph)

    def noise(a, b):
        s = math.sin(a * 127.1 + b * 311.7) * 43758.5453
        return s - math.floor(s)

    def price(i):
        return 10 + 5.6 * math.sin(tau * i / 16) + 2.6 * math.sin(tau * 3 * i / 16 + .8)
    line = [10 - 5.2 * math.sin(tau * (x / 38 + T / 8)) - 3 * math.sin(tau * (x * 2 / 38 + T / 4) + 1) for x in range(38)]
    cols = [20 + 13 * w(1, i * .7) + 6 * w(2, i * 1.9) for i in range(9)]
    s = math.floor(T * 2)
    u = T * 2 - s
    ease, candles = u * u * (3 - 2 * u), []
    for k in range(9):
        i = s + k
        o = price(i)
        c = o + (price(i + 1) - o) * ease if k == 8 else price(i + 1)
        candles.append((o, max(o, c) + 1.4 + 1.8 * noise(i % 16, 3), min(o, c) - 1.4 - 1.8 * noise(i % 16, 5), c))
    heat = [[(2 + w(1, x * .45 + y * .9) + w(1, -x * .22 + y * 1.7 + 2)) / 4 for x in range(19)] for y in range(5)]
    total = sum(min(3, math.floor(v * 4)) for row in heat for v in row)
    days = [(n, 6.5 + 3.4 * w(1, i * 1.3) + 1.6 * w(2, i * 2.1)) for i, n in enumerate(('mon', 'tue', 'wed', 'thu', 'fri'))]
    ring, last = .58 + .2 * w(1, .4), 90 + candles[8][3]

    def put(kind, value, data, low=None, high=None, pad=0):
        return [[(kind, 1), (value.rjust(19 - len(kind)), 0)]] + [[(' ' * pad, 0)] + r for r in _CHART_DRAW[kind](data, 19, 5, low, high)]
    pairs = [
        (put('line', '$' + str(_round(184 + (10 - line[37]) * 2.1)), [19 - y for y in line], 0, 19), put('columns', str(_round(max(cols))), cols, 0, 40)),
        (put('candles', '{:.1f}'.format(math.floor(last * 10 + .5) / 10), candles, -.1, 19.9), put('heat', str(total), heat, 0, 1)),
        (put('bars', str(_round(max(v for _, v in days) * 4)) + 'h', days, 0, 15), put('ring', str(math.floor(ring * 100 + 1e-9)) + '%', ring, pad=4)),
    ]
    rows = []
    for i, (a, b) in enumerate(pairs):
        if i:
            rows.append([])
        for left, right in ((a[r], b[r]) for r in range(6)):
            rows.append(left + [(' ' * (22 - sum(len(t) for t, _ in left)), 0)] + right)
    return _chart_paint(rows, color)


def _charts_read(kind, text):
    """Text to numbers. One line is one candle, one row of the heat map, or one bar: "name 12"."""
    def nums(l):
        return [float(m.group(0)) for m in re.finditer(r'-?([0-9]+\.?[0-9]*|\.[0-9]+)([eE][-+]?[0-9]+)?', l)]
    lines = [l for l in re.split(r'\r?\n', text) if l.strip()]
    if kind == 'ring':
        found = nums(text)
        return None if not found else found[0] / 100 if '%' in text or found[0] > 1 else found[0]
    if kind == 'bars':
        found = [re.match(r'(.*?)[\s,:=]+(-?[0-9.]+)\S*\s*$', l) for l in lines]
        return [(m.group(1).strip(), float(m.group(2))) for m in found if m]
    if kind == 'candles':
        return [r[-4:] for r in map(nums, lines) if len(r) > 3]
    if kind == 'heat':
        return [r for r in map(nums, lines) if r]
    return nums(text)


def _charts(args):
    import shutil
    out, cols = sys.stdout, shutil.get_terminal_size((80, 24)).columns
    color = _live(out) and not os.environ.get('NO_COLOR')
    if args:
        kind = args[0]
        if kind not in _CHART_DRAW:
            print('Nothing called "{}".\nCharts: {}'.format(kind, ', '.join(CHARTS)))
            return 1
        data = _charts_read(kind, '\n'.join(args[1:]) if args[1:] else '' if sys.stdin.isatty() else sys.stdin.read())
        if data is None or data == []:
            print('Give it numbers:  ' + {'line': 'seq 1 20 | cli-kit charts line', 'columns': 'cli-kit charts columns 3 9 4 7', 'candles': 'cli-kit charts candles "10 14 9 12" "12 13 8 9"', 'heat': 'cli-kit charts heat "1 2 3" "4 5 6"', 'bars': 'cli-kit charts bars "mon 6" "tue 9"', 'ring': 'cli-kit charts ring 65%'}[kind])
            return 1
        print('\n'.join(chart(kind, data, min(60, cols - 1), 5 if kind == 'ring' else 8, color=color)))
        return 0
    if not _live(out) or cols < 42:
        print('\n'.join(_charts_demo(0, False)))
        return 0
    start, rows = time.time(), 20
    out.write('\x1b[?25l')
    try:
        while True:
            out.write('\n'.join('\r\x1b[2K' + l for l in _charts_demo((time.time() - start) % 8, color)) + '\x1b[{}A\r'.format(rows - 1))
            out.flush()
            time.sleep(1 / 30)
    except KeyboardInterrupt:
        out.write('\n' * rows)
    finally:
        out.write('\x1b[?25h')
        out.flush()
    return 0


# ---------------------------------------------------------------------------
# cli-kit live: six spinners that show what the job is doing. The same as live.js.
# Each one reacts to something real instead of looping through frames:
#   radar       a line sweeps round a small scope, and every find leaves a dot that fades away
#   breath      one dot grows and shrinks at a calm breathing pace, for when all there is to do is wait
#   morse       one light blinks the name of the current step in real Morse code
#   orbit       a planet with one moon for every job running at once
#   metronome   an arm that swings faster the busier the job is
#   dice        a die tumbles while the job works, and lands on how many things it did
_LV_WHITE, _LV_GREY, _LV_GREEN, _LV_PALE, _LV_DEEP = (255, 255, 255), (110, 110, 112), (48, 209, 88), (214, 255, 224), (20, 70, 36)
_LV_BIT = ((1, 2, 4, 64), (8, 16, 32, 128))
# radar: the twelve dots round the edge of two braille characters, clockwise from the top left
_LV_RING = ((0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (3, 3), (2, 3), (1, 3), (0, 3), (0, 2), (0, 1))
_LV_SWEEP, _LV_FADE = 1.6, 3
# breath: the order the dots come on, from the middle out
_LV_SWELL = ((1, 1), (2, 2), (2, 1), (1, 2), (1, 0), (2, 3), (3, 1), (0, 2), (2, 0), (1, 3), (3, 2), (0, 1), (0, 0), (3, 3), (3, 0), (0, 3))
# morse: International Morse code. A dot is one unit on, a dash three, with one off between them, three between letters, seven between words
MORSE = {'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.', 'G': '--.', 'H': '....', 'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..', 'M': '--',
         'N': '-.', 'O': '---', 'P': '.--.', 'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-', 'Y': '-.--', 'Z': '--..',
         '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-', '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.',
         '.': '.-.-.-', ',': '--..--', '?': '..--..', '/': '-..-.', '-': '-....-', '=': '-...-', '+': '.-.-.', ':': '---...', '@': '.--.-.'}
_LV_UNIT = .09
_LV_FACES, _LV_FLIP, _LV_SLOW = '⚀⚁⚂⚃⚄⚅', .09, .6
_LV_VERB = {'radar': 'Scanning', 'breath': 'Waiting', 'morse': 'Running', 'orbit': 'Running', 'metronome': 'Working', 'dice': 'Working', 'pulse': 'Waiting', 'lock': 'Running'}
_LV_DRAW = {}


def _lv(fn):
    _LV_DRAW[fn.__name__[4:]] = fn
    return fn


def _lv_rnd(x):
    # the nearest whole number. A millionth of slack settles the exact halves, so every language rounds them the same way
    return math.floor(math.floor(x * 1e6 + .5) / 1e6 + .5)


def _lv_turn(x):
    return x - math.floor(x)


def _lv_mixc(a, b, k):
    return tuple(_lv_rnd(v + (b[i] - v) * k) for i, v in enumerate(a))


class _LvSheet:
    """A sheet of braille dots, w characters wide and h lines tall."""

    def __init__(self, w, h=1):
        self.w, self.h, self.bits, self.lit = w, h, [0] * (w * h), [0] * (w * h)

    def put(self, x, y, v=1):
        # lights a dot. v is how bright its character should be
        if x < 0 or y < 0 or x >= self.w * 2 or y >= self.h * 4:
            return
        i = (y >> 2) * self.w + (x >> 1)
        self.bits[i] |= _LV_BIT[x & 1][y & 3]
        self.lit[i] = max(self.lit[i], v)

    def rows(self, color_of):
        # the lines, as cells: a cell is (character, its color), and a color is (r, g, b)
        return [[(chr(0x2800 + self.bits[r * self.w + c]), color_of(self.lit[r * self.w + c], c)) for c in range(self.w)] for r in range(self.h)]


def _lv_glow(v, c=0):
    return _lv_mixc(_LV_GREEN, _LV_PALE, (v - .6) / .4) if v >= .6 else _lv_mixc(_LV_DEEP, _LV_GREEN, v / .6)


def _lv_fresh(found, t):
    return [f for f in found or () if 0 <= t - f < _LV_FADE]


def _lv_plan(text):
    # for every unit of time: is the light on, which letter is being sent, and how many of its dots and dashes have started
    units, code, sent = [], [], []
    words = [w for w in ([ch for ch in word if ch in MORSE] for word in str(text).upper().split()) if w]
    for w in words:
        for at, ch in enumerate(w):
            m = MORSE[ch]
            for i, mark in enumerate(m):
                for on, n in ((1, 3 if mark == '-' else 1), (0, 1 if i < len(m) - 1 else 3 if at < len(w) - 1 else 7)):
                    units += [on] * n
                    code += [m] * n
                    sent += [i + 1] * n
    return units, code, sent


def morse_units(text):
    """What the Morse light does for these words, one number per unit of time: 1 is on, 0 is off."""
    return _lv_plan(text)[0]


def beat(phase, rate, dt):
    """Moves the metronome's arm on by dt seconds, and gives back where it is. rate is 0 to 1, how busy.

    phase counts swings: 0 is the middle, 0.5 is hard right, 1 the middle again, 1.5 hard left, and 2 is 0.
    One swing takes 1.6 seconds when idle and half a second when flat out."""
    p = phase + dt / (1.6 - 1.1 * max(0, min(1, rate)))
    return p - 2 * math.floor(p / 2)


def _lv_mash(k, a, b):
    x = ((k % 65521) * a + b) % 65521
    return x * x % 65521 >> 3


def _lv_tumble(k):
    # a face for every tumble, 0 to 5, never the same twice in a row. The even ones are picked freely, and each odd one keeps clear of both its neighbours
    # counted back from the stop, the first is the face it lands on and the third is never that face, so the number is new when it lands
    def even(m):
        return _lv_mash(m, 3571, 1237) % 6 if m > 1 else m * 3
    if k % 2 == 0:
        return even(k // 2)
    a, b = even((k - 1) // 2), even((k + 1) // 2)
    rest = [f for f in range(6) if f != a and f != b]
    return rest[_lv_mash(k, 2749, 811) % len(rest)]


@_lv
def _lv_radar(t, o):
    """A hand turns round a scope two characters wide, and each find stays on the rim where the hand was, fading out."""
    def at(s):
        return (1 + math.floor(_lv_turn(s / _LV_SWEEP) * 12)) % 12
    s = _LvSheet(2)
    x, y = _LV_RING[at(t)]
    s.put(x, y, .6)
    s.put(max(1, min(2, x)), max(1, min(2, y)), .6)
    for f in _lv_fresh(o.get('found'), t):
        s.put(_LV_RING[at(f)][0], _LV_RING[at(f)][1], 1 - (t - f) / _LV_FADE)
    return s.rows(_lv_glow)[0]


@_lv
def _lv_breath(t, o):
    """Four seconds in, four seconds out, through sixteen sizes."""
    e = .5 - .5 * math.cos(math.pi * 2 * _lv_turn(t / 8))
    n, s, c = 1 + _lv_rnd(15 * e), _LvSheet(2), _lv_mixc((64, 120, 200), (140, 196, 255), e)
    for i in range(n):
        s.put(_LV_SWELL[i][0], _LV_SWELL[i][1])
    return s.rows(lambda v, i: c)[0]


@_lv
def _lv_morse(t, o):
    """The light, then the dots and dashes of the letter it is sending, so anyone can check it."""
    units, code, sent = _lv_plan('wait' if o.get('text') is None else o['text'])
    n = len(units)
    i = math.floor(max(0, t) / _LV_UNIT) % n if n else 0
    on = n > 0 and units[i] == 1
    # there is room for four, the most a letter has, and for more when the text has digits or signs
    wide = max([4] + [len(m) for m in code])
    cells = [('●', (255, 214, 102)) if on else ('·', _LV_GREY), (' ', None)]
    for k in range(wide):
        cells.append(('–' if code[i][k] == '-' else '·', _LV_WHITE if on and k == sent[i] - 1 else (150, 150, 152)) if n and k < sent[i] else (' ', None))
    return cells


@_lv
def _lv_orbit(t, o):
    """The orbit is seen a little from above: a moon crosses low in front of the planet and comes back behind it, out of sight."""
    jobs = max(1, min(4, 1 if o.get('jobs') is None else o['jobs']))
    s = _LvSheet(4)
    for x, y in ((3, 1), (4, 1), (3, 2), (4, 2)):
        s.put(x, y)
    for k in range(math.ceil(jobs - 1e-9)):
        a = math.pi * 2 * _lv_turn(t / 2 + k / jobs)
        s.put(_lv_rnd(3.5 + 3.5 * math.cos(a)), _lv_rnd(1.75 + 1.25 * math.sin(a)))
    return s.rows(lambda v, c: (255, 159, 10) if c in (1, 2) else (200, 204, 214))[0]


@_lv
def _lv_metronome(t, o):
    """The arm is a line of dots from the pivot at the bottom of the middle character to a tip that swings fourteen dots wide."""
    rate = max(0, min(1, o.get('rate') or 0))
    tip = math.sin(math.pi * (beat(0, rate, max(0, t)) if o.get('phase') is None else o['phase']))
    s, c = _LvSheet(7), _lv_mixc((196, 196, 202), (255, 159, 10), rate)
    s.put(6, 3)
    s.put(7, 3)
    for i in range(27):
        s.put(_lv_rnd(6.5 + 6.5 * tip * i / 26), _lv_rnd(3 - 3 * i / 26))
    return s.rows(lambda v, i: c)[0]


@_lv
def _lv_dice(t, o):
    """The tumbles left before it stops shrink with the square of the time left, so it slows evenly to a stop."""
    v = o.get('value')
    vals = [max(1, min(6, math.floor(x))) for x in (v if isinstance(v, (list, tuple)) else [1 if v is None else v])]
    count, cells = max(1, min(6, math.floor(len(vals) if o.get('count') is None else o['count']))), []
    for d in range(count):
        value = vals[d % len(vals)]
        face, still = _lv_tumble(1 + math.floor(max(0, t) / _LV_FLIP) + 7 * d), False
        if o.get('done') is not None:
            left = o['done'] + .15 * d + _LV_SLOW - t
            k = 0 if left <= 0 else left * left / (2 * _LV_SLOW * _LV_FLIP) if left < _LV_SLOW else _LV_SLOW / (2 * _LV_FLIP) + (left - _LV_SLOW) / _LV_FLIP
            j = math.ceil(k - 1e-9)
            face, still = (value - 1 + _lv_tumble(j)) % 6, j == 0
        if d:
            cells.append((' ', None))
        cells.append((_LV_FACES[face], _LV_WHITE if still else (176, 176, 182)))
    return cells


@_lv
def _lv_pulse(t, o):
    """The line moves left twelve dots a second. Each answer is a small rise, a tall spike, and a dip, and the line is green for two seconds after one."""
    s, col, age = _LvSheet(7), [[2, 2] for _ in range(14)], 9
    for b in (o.get('beats') or o.get('found') or ()):
        if b > t:
            continue
        x, age = _lv_rnd(13 - (t - b) * 12), min(age, t - b)
        for dx, y0, y1 in ((-1, 1, 2), (0, 0, 2), (1, 2, 3)):
            if 0 <= x + dx < 14:
                col[x + dx] = [y0, y1]
    for x in range(14):
        for y in range(col[x][0], col[x][1] + 1):
            s.put(x, y)
    c = _lv_mixc((120, 124, 132), _LV_GREEN, max(0, min(1, 1 - age / 2)))
    return s.rows(lambda v, i: c)[0]


@_lv
def _lv_lock(t, o):
    """A dial still spinning shows a new digit every 80 milliseconds, in grey. One that has clicked shows its digit in white, and all of them go green together at the end."""
    n = max(1, min(6, math.floor(3 if o.get('steps') is None else o['steps'])))
    done = max(0, min(n, math.floor(0 if o.get('done') is None else o['done'])))
    code = [ch for ch in str('' if o.get('code') is None else o['code']) if '0' <= ch <= '9']
    tick, cells = math.floor(max(0, t) / .08), []
    for i in range(n):
        if i:
            cells.append((' ', None))
        cells.append(((code[i] if i < len(code) else str((4, 7, 2, 9, 1, 6)[i])), _LV_GREEN if done == n else _LV_WHITE) if i < done else (str((tick * 7 + i * 3 + 1) % 10), _LV_GREY))
    return cells


LIVE = list(_LV_DRAW)


def _lv_scope(t, o):
    # the radar two lines tall: a rim, a hand from the middle, and each find at its own distance along the hand
    def ang(s):
        return math.pi * 2 * _lv_turn(s / _LV_SWEEP)
    s, a = _LvSheet(4, 2), ang(t)
    for y in range(8):
        for x in range(8):
            if (2 * x - 7) * (2 * x - 7) + (2 * y - 7) * (2 * y - 7) in (50, 58):
                s.put(x, y, .25)
    for i in range(1, 7):
        s.put(_lv_rnd(3.5 + i * .5 * math.sin(a)), _lv_rnd(3.5 - i * .5 * math.cos(a)), .6)
    for f in _lv_fresh(o.get('found'), t):
        r = (2.5, 1.5, 2, 3)[math.floor(_lv_turn(f * 7.3) * 4) % 4]
        s.put(_lv_rnd(3.5 + r * math.sin(ang(f))), _lv_rnd(3.5 - r * math.cos(ang(f))), 1 - (t - f) / _LV_FADE)
    return s.rows(_lv_glow)


def _lv_paint(cells, color):
    # cells to one line of text
    if not color:
        return ''.join(ch for ch, fg in cells)
    out, f = '', ''
    for ch, fg in cells:
        nf = f if ch == ' ' else '' if not fg else '\x1b[38;5;{}m'.format(16 + 36 * ((fg[0] * 5 + 127) // 255) + 6 * ((fg[1] * 5 + 127) // 255) + (fg[2] * 5 + 127) // 255) if color == 256 else '\x1b[38;2;{};{};{}m'.format(*fg)
        if nf != f:
            out += nf or '\x1b[39m'
            f = nf
        out += ch
    return out + ('\x1b[39m' if f else '')


def _lv_need(name):
    if name not in _LV_DRAW:
        raise ValueError('No live spinner called "{}". Try one of these: {}'.format(name, ', '.join(LIVE)))


def live(name, t=None, found=None, text=None, jobs=None, rate=0, phase=None, value=None, done=None, color=True, count=None, beats=None, steps=None, code=None):
    """One spinner that shows what the job is doing, as a line of text: radar, breath, morse, orbit, metronome, dice, pulse, or lock.

    t is seconds. Leave it out and it is the clock.
    radar: found is the times, in seconds, at which something was found. morse: text is the words to send, such as the name of the step.
    orbit: jobs is 1 to 4. A number in between, such as 2.5, draws the moons part way through spreading out.
    metronome: rate is 0 to 1, how busy. phase is where the arm is: keep it with beat(phase, rate, dt), so a change of rate never makes the arm jump.
    dice: done is the time the job finished: the die slows for 0.6 seconds from then, and stops on value, 1 to 6. For several dice give count, and value as a list.
    pulse: beats is the times at which something answered. lock: steps is how many dials, and for lock done is how many have clicked, code the digits they stop on.
    color is True for full color, 256 for older terminals, False for none."""
    _lv_need(name)
    return _lv_paint(_LV_DRAW[name](time.time() % 3600 if t is None else t, dict(found=found, text=text, jobs=jobs, rate=rate, phase=phase, value=value, done=done, count=count, beats=beats, steps=steps, code=code)), color)


def live_lines(name, t=None, color=True, **opts):
    """The same as lines: the radar two lines tall, with a rim, and one line for the rest."""
    _lv_need(name)
    if name != 'radar':
        return [live(name, t, color=color, **opts)]
    return [_lv_paint(row, color) for row in _lv_scope(time.time() % 3600 if t is None else t, opts)]


def _lv_lines(name, t, o, color):
    # the spinner, its verb, and the detail in grey, cut short so the whole line fits in `width` characters. With tall set, the radar's second line follows
    rows = _lv_scope(t, o) if o.get('tall') and name == 'radar' else [_LV_DRAW[name](t, o)]
    verb, d = str(_LV_VERB[name] if o.get('verb') is None else o['verb']), str('' if o.get('detail') is None else o['detail'])
    room = max(0, (o.get('width') or 43) - len(rows[0]) - 3 - len(verb))
    if len(d) > room:
        d = d[:max(0, room - 1)] + '…'
    return ['{}  {} {}'.format(_lv_paint(rows[0], color), verb, '\x1b[2m' + d + '\x1b[22m' if color and d else d)] + [_lv_paint(row, color) for row in rows[1:]]


class live_spin:
    """A spinner that shows what the job is doing, and that you feed while it runs:

        with live_spin('radar', 'src/') as s: ... s.found() ... s.set(detail='src/  3 found')
        s.set(rate=0.8)   s.set(jobs=3)   s.set(text='test', detail='step 2 of 4')
        s.set(value=4, done=True), then, a little over half a second later, s.stop('4 files formatted')

    Besides what live() takes: verb, width (43, the most characters the line may take), and tall=True for the two-line radar."""

    def __init__(self, name, detail='', said='Done', out=None, **opts):
        _lv_need(name)
        self.name, self.said, self.out = name, said, out or sys.stderr
        self.o = dict(opts, detail=detail)
        self._finds, self._t0 = list(opts.get('found') or ()), time.time()
        self._stop, self._thread, self._up = threading.Event(), None, 0

    def _clock(self):
        return time.time() - self._t0

    def set(self, **more):
        """Changes what it shows: rate, jobs, text, value, verb, detail. done=True means the job finished just now."""
        if more.get('done') is True:
            more['done'] = self._clock()
        self.o.update(more)
        return self

    def found(self):
        """The job found something just now."""
        t = self._clock()
        self._finds = [f for f in self._finds if t - f < _LV_FADE] + [t]
        return self

    def start(self):
        self._t0 = time.time()
        if not _live(self.out):
            self.out.write(((_LV_VERB[self.name] if self.o.get('verb') is None else self.o['verb']) + ' ' + str(self.o['detail'])).strip() + '\n')
            return self
        color = False if os.environ.get('NO_COLOR') else True if re.search('truecolor|24bit', os.environ.get('COLORTERM', ''), re.I) else 256

        def loop():
            # the arm and the moons keep their own place between frames, so a new rate or a new number of jobs is eased in, never jumped to
            last, phase, jobs = 0, 0, max(1, min(4, self.o.get('jobs') or 1))
            while not self._stop.is_set():
                t = self._clock()
                dt, last = t - last, t
                phase = beat(phase, self.o.get('rate') or 0, dt)
                jobs += max(-2.5 * dt, min(2.5 * dt, max(1, min(4, self.o.get('jobs') or 1)) - jobs))
                rows = _lv_lines(self.name, t, dict(self.o, found=list(self._finds), phase=phase, jobs=jobs), color)
                self.out.write(('\x1b[{}A'.format(self._up) if self._up else '') + '\r' + '\n'.join('\x1b[2K' + row for row in rows))
                self.out.flush()
                self._up = len(rows) - 1
                self._stop.wait(.045)
        self.out.write('\x1b[?25l')
        self._thread = threading.Thread(target=loop, daemon=True)
        self._thread.start()
        return self

    def stop(self, said=None, mark='✔'):
        said = self.said if said is None else said
        self._stop.set()
        if self._thread:
            self._thread.join()
            self._thread = None
            self.out.write(('\x1b[{}A'.format(self._up) if self._up else '') + '\r\x1b[J{}  {}\n\x1b[?25h'.format(mark, said))
        else:
            self.out.write(said + '\n')
        self.out.flush()

    __enter__ = start

    def __exit__(self, kind, *_):
        self.stop('Stopped', '✘') if kind else self.stop()


def _lv_io(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def _lv_show_orbit(u, run):
    jobs = 1 + 2 * (_lv_io((u - .8) / .8) - _lv_io((u - 3.2) / .8))
    return dict(jobs=jobs, detail='1 job' if _lv_rnd(jobs) == 1 else '{} jobs at once'.format(_lv_rnd(jobs)))


def _lv_show_metronome(u, run):
    rate = .5 - .5 * math.cos(math.pi * 2 * u / 4.8)
    return dict(rate=rate, verb='Sending', detail='{} requests a second'.format(_lv_rnd(40 + 560 * rate)))


# what the demo feeds each one, so there is something real to react to: how long a run is, the line it ends on, and what the job is doing at second u of run number `run`
_LV_HITS = (.5, 1.3, 2.4, 2.9, 4.1)
_LV_SHOW = {
    'radar': (4.8, '5 found', lambda u, run: dict(found=[f for f in [h + (run - 1) * 4.8 for h in _LV_HITS] + [h + run * 4.8 for h in _LV_HITS] if 0 <= f <= u + run * 4.8], detail='src/  {} found'.format(len([h for h in _LV_HITS if h <= u])))),
    'breath': (8, 'Server is up', lambda u, run: dict(detail='for the server')),
    'morse': (len(morse_units('build')) * _LV_UNIT, 'Built', lambda u, run: dict(text='build', detail='build')),
    'orbit': (4.8, '3 jobs finished', _lv_show_orbit),
    'metronome': (4.8, 'Load test passed', _lv_show_metronome),
    'dice': (4.8, '4 files formatted', lambda u, run: dict(value=1 + (3 + run * 5) % 6, done=2.6 + run * 4.8 if u >= 2.6 else None, verb='Formatting', detail='src/')),
    'pulse': (4.8, 'Server is up', lambda u, run: dict(beats=[f for f in [h + (run - 1) * 4.8 for h in _LV_HITS] + [h + run * 4.8 for h in _LV_HITS] if 0 <= f <= u + run * 4.8], detail='for the server')),
    'lock': (4.8, '3 steps done', lambda u, run: dict(steps=3, done=0 if u < 1.4 else 1 if u < 2.8 else 2 if u < 4.2 else 3, detail='step {} of 3'.format(min(3, (0 if u < 1.4 else 1 if u < 2.8 else 2 if u < 4.2 else 3) + 1)))),
}


def _lv_feed(name, T):
    secs, _, at = _LV_SHOW[name]
    run = math.floor(T / secs)
    return at(T - run * secs, run)


def _live_watch(args):
    out = sys.stdout
    pick = next((a for a in args if not a.startswith('-')), None)
    names = [pick] if pick else LIVE
    if pick and pick not in _LV_DRAW:
        print('No live spinner called "{}". Try one of these: {}'.format(pick, ', '.join(LIVE)))
        return 1
    if not out.isatty():
        for n in names:
            o = _lv_feed(n, 3)
            print(n.ljust(11) + _lv_lines(n, 3, dict(o, phase=beat(0, o.get('rate') or 0, 3)), False)[0])
        return 0
    color = False if os.environ.get('NO_COLOR') else True if re.search('truecolor|24bit', os.environ.get('COLORTERM', ''), re.I) else 256
    stop = []
    before = signal.signal(signal.SIGINT, lambda *_: stop.append(1))
    out.write('\x1b[?25l')
    try:
        # all six: each one runs once and ends on its own line. One by name: it runs until ctrl-C
        for n in names:
            t0, last, phase = time.time(), 0, 0
            while not stop:
                T = time.time() - t0
                if not pick and T >= _LV_SHOW[n][0]:
                    out.write('\r\x1b[2K✔  {}\n'.format(_LV_SHOW[n][1]))
                    break
                o = _lv_feed(n, T)
                phase, last = beat(phase, o.get('rate') or 0, T - last), T
                out.write('\r\x1b[2K' + _lv_lines(n, T, dict(o, phase=phase), color)[0])
                out.flush()
                time.sleep(.045)
            if stop:
                out.write('\n')
                break
    finally:
        signal.signal(signal.SIGINT, before)
        out.write('\x1b[?25h')
        out.flush()
    return 0


# ---- things you can grab with the mouse ----

_TC_ARROWS = {'A': 'up', 'B': 'down', 'C': 'right', 'D': 'left', 'H': 'home', 'F': 'end'}


def _tc_near(v):
    return math.floor(v + .5)


def _tc_clamp(v, a, b):
    return max(a, min(b, v))


def touch_parse(text):
    """What the terminal sent, as (events, rest). An event is a dict: t is down, drag, move, up, or wheel, with x and y in characters from the top left, or t is key, with k."""
    events, i = [], 0
    while i < len(text):
        s = text[i:]
        if s[0] != '\x1b':
            events.append(dict(t='key', k={'\x03': 'int', '\r': 'enter', '\n': 'enter', ' ': 'space'}.get(s[0], s[0])))
            i += 1
            continue
        m = re.match(r'\x1b\[<(\d+);(\d+);(\d+)([Mm])', s)
        if m:
            b, x, y = int(m.group(1)), int(m.group(2)) - 1, int(m.group(3)) - 1
            i += len(m.group(0))
            if b & 64:
                events.append(dict(t='wheel', x=x, y=y, by=1 if b & 1 else -1))
            elif b & 32:
                events.append(dict(t='move' if b & 3 == 3 else 'drag', x=x, y=y))
            else:
                events.append(dict(t='down' if m.group(4) == 'M' else 'up', x=x, y=y))
            continue
        m = re.match(r'\x1b[\[O]([A-Z])', s)
        if m:
            if m.group(1) in _TC_ARROWS:
                events.append(dict(t='key', k=_TC_ARROWS[m.group(1)]))
            i += len(m.group(0))
            continue
        if len(s) > 1 and re.fullmatch(r'\x1b\[[<0-9;?]*', s):
            return events, s
        m = re.match(r'\x1b\[[0-9;?]*[ -/]*[@-~]', s)
        if m:
            i += len(m.group(0))
            continue
        events.append(dict(t='key', k='esc'))
        i += 1
    return events, ''


class _TouchStage:
    """A strip of the window to draw in, with the mouse and the keys. Use it in a with block."""
    ON, OFF = '\x1b[?1000h\x1b[?1002h\x1b[?1003h\x1b[?1006h', '\x1b[?1006l\x1b[?1003l\x1b[?1002l\x1b[?1000l'

    def __init__(self, rows, alt=False, colors=False):
        import codecs
        self.high, self.alt, self.base, self.rest, self.top, self.last = _tc_size()[1], alt, None, '', 1, None
        self.rows, self.colors, self.dec = min(rows, self.high - 1), colors, codecs.getincrementaldecoder('utf-8')('ignore')

    def _ask(self, q, pattern):
        import select
        sys.stdout.write(q)
        sys.stdout.flush()
        got, end = '', time.time() + .25
        while time.time() < end:
            if select.select([self.fd], [], [], max(0, end - time.time()))[0]:
                got += os.read(self.fd, 1024).decode('utf-8', 'ignore')
                m = re.search(pattern, got, re.I)
                if m:
                    return m
        return None

    def __enter__(self):
        import termios
        import tty
        self.fd = sys.stdin.fileno()
        self.saved = termios.tcgetattr(self.fd)
        tty.setraw(self.fd)
        out = sys.stdout
        if self.colors:
            seen = []
            for c in ('11', '10'):
                m = self._ask('\x1b]' + c + ';?\x07', r'\x1b\]' + c + r';rgb:([0-9a-f]{2})[0-9a-f]*/([0-9a-f]{2})[0-9a-f]*/([0-9a-f]{2})')
                if not m:
                    break
                seen.append(tuple(int(v, 16) for v in m.groups()))
            self.base = dict(bg=seen[0], fg=seen[1]) if len(seen) == 2 else None
        if self.alt:
            out.write('\x1b[?1049h\x1b[2J')
        else:
            out.write('\r\n' * (self.rows - 1) + '\x1b[{}A\r'.format(self.rows - 1))
            m = self._ask('\x1b[6n', r'\x1b\[(\d+);\d+R')
            self.top = int(m.group(1)) if m else self.high - self.rows + 1
        out.write('\x1b[?25l' + self.ON)
        out.flush()
        return self

    def __exit__(self, *_):
        import termios
        out = sys.stdout
        if self.last is not None:
            self.draw(self.last)
        out.write(self.OFF + ('\x1b[?1049l' if self.alt else '\x1b[{};1H'.format(self.top + self.rows - 1)) + '\x1b[?25h' + ('' if self.alt else '\r\n'))
        out.flush()
        termios.tcsetattr(self.fd, termios.TCSADRAIN, self.saved)

    def draw(self, lines):
        sys.stdout.write('\x1b[?2026h' + ''.join('\x1b[{};1H{}\x1b[0m\x1b[K'.format(self.top + i, lines[i] if i < len(lines) else '') for i in range(self.rows)) + '\x1b[?2026l')
        sys.stdout.flush()

    def events(self, until):
        """Everything that happens before a moment in time."""
        import select
        found = []
        while True:
            left = until - time.time()
            if not select.select([self.fd], [], [], max(0, left))[0]:
                return found
            d = os.read(self.fd, 4096)
            if not d:
                return found + [dict(t='key', k='int')]
            more, self.rest = touch_parse(self.rest + self.dec.decode(d))
            for e in more:
                if 'y' in e:
                    e['y'] -= self.top - 1
            found += more
            if left <= 0:
                return found


def _tc_size():
    try:
        return tuple(os.get_terminal_size(sys.stdout.fileno()))
    except OSError:
        return 80, 24


def _tc_ok(what, cols=38):
    if not sys.stdout.isatty() or not sys.stdin.isatty() or os.name == 'nt':
        print('cli-kit {} needs a terminal to run in.'.format(what), file=sys.stderr)
        return False
    if _tc_size()[0] < cols:
        print('cli-kit {} needs a window at least {} columns wide.'.format(what, cols), file=sys.stderr)
        return False
    return True


# lamp: dark mode on a pull cord

_LM_N, _LM_LONG, _LM_REACH, _LM_CLICK = 14, 26, 11, 7


def lamp_start(cols=41, rows=17):
    """A lamp with its cord hanging still."""
    ax, ay = cols + 7, 19
    return dict(cols=cols, rows=rows, ax=ax, ay=ay, pts=[[ax, ay + i * _LM_LONG / _LM_N, ax, ay + i * _LM_LONG / _LM_N] for i in range(_LM_N + 1)], out=0, held=False, armed=False, on=False, glow=0)


def lamp_step(l, hand=None):
    """Moves the lamp on by a sixtieth of a second. hand is (x, y) in dots while the cord is held, and None when it is not."""
    ax, ay, pts, n = l['ax'], l['ay'], l['pts'], _LM_N
    if hand:
        l['held'] = True
        dx, dy = hand[0] - ax, hand[1] - ay
        d = math.sqrt(dx * dx + dy * dy) or 1
        k = min(1, (_LM_LONG + _LM_REACH) / d)
        dx, dy = dx * k, dy * k
        l['out'] = _tc_clamp(d * k - _LM_LONG, 0, _LM_REACH)
        if l['out'] >= _LM_CLICK:
            l['armed'] = True
        e = pts[n]
        e[2], e[3], e[0], e[1] = e[0], e[1], ax + dx, ay + dy
    else:
        if l['held'] and l['armed']:
            l['on'] = not l['on']
        # let go: the cord slides back up at its own pace, so it does not fly into the lamp
        if l['held']:
            for p in pts:
                p[2], p[3] = p[0], p[1]
        l['held'] = l['armed'] = False
        l['out'] = max(0, l['out'] - .55)
    for i in range(1, n + 1):
        if hand and i == n:
            continue
        p = pts[i]
        vx, vy = (p[0] - p[2]) * .978, (p[1] - p[3]) * .978
        p[2], p[3] = p[0], p[1]
        p[0] += vx
        p[1] += vy + .05
    seg = (_LM_LONG + l['out']) / n
    for _ in range(24):
        for i in range(n):
            a, b = pts[i], pts[i + 1]
            dx, dy = b[0] - a[0], b[1] - a[1]
            d = math.sqrt(dx * dx + dy * dy) or 1
            if d <= seg:
                continue
            g, fa, fb = (d - seg) / d, i == 0, bool(hand) and i == n - 1
            wa, wb = 0 if fa else 1 if fb else .5, 0 if fb else 1 if fa else .5
            a[0] += dx * g * wa
            a[1] += dy * g * wa
            b[0] -= dx * g * wb
            b[1] -= dy * g * wb
    l['glow'] = _tc_clamp(l['glow'] + (1 if l['on'] else -1) / 14, 0, 1)
    return l


def lamp_near(l, x, y):
    """Is this character on the pull at the end of the cord?"""
    px, py = l['pts'][_LM_N][:2]
    return abs(x * 2 + 1 - px) <= 7 and abs(y * 4 + 2 - py - 2) <= 10


def lamp_lines(l, color=False):
    """The lamp as lines of braille dots."""
    cols, rows, bit = l['cols'], l['rows'], ((1, 2, 4, 64), (8, 16, 32, 128))
    shade, bulb, cord = ([0] * (cols * rows) for _ in range(3))
    cx, pts = cols, l['pts']

    def dot(g, x, y):
        x, y = _tc_near(x), _tc_near(y)
        if 0 <= x < cols * 2 and 0 <= y < rows * 4:
            g[(y >> 2) * cols + (x >> 1)] |= bit[x & 1][y & 3]
    for y in range(5):
        dot(shade, cx, y)
    for y in range(5, 19):
        w = 4 + (y - 5)
        for x in range(-w, w + 1):
            dot(shade, cx + x, y)
    for y in range(5):
        for x in range(-5, 6):
            if x * x + y * y <= 26:
                dot(bulb, cx + x, 20 + y)
    for i in range(_LM_N):
        a, b = pts[i], pts[i + 1]
        for k in range(4):
            dot(cord, a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4)
    px, py = _tc_near(pts[_LM_N][0]), _tc_near(pts[_LM_N][1])
    for y in range(6):
        w = 1 if y in (0, 5) else 2
        for x in range(-w, w + 1):
            dot(cord, px + x, py + y)
    lit, out = '38;2;255;176;0' if l['glow'] > .5 else '38;2;120;120;124', []
    for r in range(rows):
        s, f = '', ''
        for c in range(cols):
            i = r * cols + c
            ch, b = cord[i] or shade[i] or bulb[i], cord[i] | shade[i] if cord[i] else shade[i] | bulb[i]
            want = lit if color and not cord[i] and not shade[i] and bulb[i] else ''
            if ch and want != f:
                s += '\x1b[' + want + 'm' if want else '\x1b[39m'
                f = want
            s += chr(0x2800 + b) if ch else ' '
        out.append((s + ('\x1b[39m' if f else '')).rstrip(' '))
    return out


def lamp_colors(l, start, end):
    """The window's colors at this moment, as a dict with bg and fg, between two pairs of colors."""
    p = l['glow'] * l['glow'] * (3 - 2 * l['glow'])
    return {k: tuple(_tc_near(v + (end[k][i] - v) * p) for i, v in enumerate(start[k])) for k in ('bg', 'fg')}


def _lamp_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('Dark mode on a pull cord.\n\n  cli-kit lamp          drag the cord down and let go, or press space. q leaves the window as it is\n  cli-kit lamp off      puts your own colors back')
        return 0
    if args[:1] == ['off']:
        if sys.stdout.isatty():
            sys.stdout.write('\x1b]110\x07\x1b]111\x07')
            sys.stdout.flush()
        return 0
    if not _tc_ok('lamp'):
        return 1
    with _TouchStage(18, colors=True) as st:
        if not st.base:
            st.last = [' This terminal does not let a command change its colors, so the lamp stays off.']
            return 1
        l, c = lamp_start(min(41, _tc_size()[0] - 2), st.rows - 1), st.base['bg']
        day = c[0] * .3 + c[1] * .59 + c[2] * .11 > 128
        dark, light = (dict(bg=(40, 40, 40), fg=(255, 255, 255)), st.base) if day else (st.base, dict(bg=(250, 250, 247), fg=(29, 29, 31)))
        if day:
            l['on'], l['glow'] = True, 1
        hand = soft = None
        off, auto, was, moved, going, tick = (0, 0), 0, -1, False, True, time.time()

        def paint(foot):
            nonlocal was
            if l['glow'] != was:
                was = l['glow']
                c = lamp_colors(l, dark, light)
                sys.stdout.write('\x1b]11;#{:02x}{:02x}{:02x}\x07\x1b]10;#{:02x}{:02x}{:02x}\x07'.format(*(c['bg'] + c['fg'])))
            st.draw(lamp_lines(l, True) + [foot])
        while going:
            for _ in range(2):
                if auto > 0:
                    auto -= 1
                    moved = True
                end = l['pts'][_LM_N]
                if auto > 0:
                    lamp_step(l, (l['ax'] - 3, l['ay'] + _LM_LONG + _LM_REACH * (1 - auto / 20) * 1.4))
                else:
                    # the mouse reports whole characters, so the hand glides between them
                    soft = None if hand is None else (end[0], end[1]) if soft is None else (soft[0] + (hand[0] - soft[0]) * .35, soft[1] + (hand[1] - soft[1]) * .35)
                    lamp_step(l, soft)
            paint(' \x1b[2m{}\x1b[22m'.format('q leaves it like this' if moved else 'pull the cord'))
            tick = max(time.time(), tick + 1 / 30)
            for e in st.events(tick):
                end = l['pts'][_LM_N]
                if e['t'] == 'down' and lamp_near(l, e['x'], e['y']):
                    off = (end[0] - e['x'] * 2, end[1] - e['y'] * 4)
                    hand = (end[0], end[1])
                elif e['t'] == 'drag' and hand:
                    hand = (e['x'] * 2 + off[0], e['y'] * 4 + off[1])
                elif e['t'] == 'up' and hand:
                    moved, hand = moved or l['armed'], None
                elif e['t'] == 'key' and e['k'] == 'space' and not hand:
                    auto = 20
                elif e['t'] == 'key' and e['k'] in ('q', 'esc', 'int', 'enter'):
                    going = False
        if l['held']:
            lamp_step(l, None)
        l['glow'] = 1 if l['on'] else 0
        paint('')
        st.last = lamp_lines(l, True) + [' \x1b[2mcli-kit lamp off puts your colors back\x1b[22m' if moved else '']
    return 0


# ---- small pictures ----

def _tc_mode():
    return False if os.environ.get('NO_COLOR') else True if re.search('truecolor|24bit', os.environ.get('COLORTERM', ''), re.I) else 256


class _Pix:
    """A picture with two pixels in every character, one above the other."""

    def __init__(self, cols, rows):
        self.w, self.h = cols, rows * 2
        self.d = [None] * (self.w * self.h)

    def paint(self, x0, y0, x1, y1, fn):
        w, d = self.w, self.d
        for y in range(max(0, math.floor(y0)), min(self.h, math.ceil(y1))):
            for x in range(max(0, math.floor(x0)), min(w, math.ceil(x1))):
                p = fn(x + .5, y + .5)
                if not p or p[3] <= 0:
                    continue
                a, q = min(1, p[3]), d[y * w + x]
                if not q or a >= 1:
                    d[y * w + x] = (p[0], p[1], p[2], a)
                    continue
                o = q[3] * (1 - a)
                s = a + o
                d[y * w + x] = ((p[0] * a + q[0] * o) / s, (p[1] * a + q[1] * o) / s, (p[2] * a + q[2] * o) / s, s)

    def lines(self, color=True, bg=(40, 40, 40), text=(), over=None):
        w, d, out = self.w, self.d, []

        def at(x, y):
            p = d[y * w + x]
            return None if not p or p[3] < .06 else tuple(_tc_near(v) for v in _px_mix(bg, p, p[3]))

        def much(x, y):
            p = d[y * w + x]
            return p[3] if p else 0
        for r in range(self.h // 2):
            s, f, words = '', '', text[r] if r < len(text) else ''
            for x in range(w):
                t = words[x] if x < len(words) else ' '
                cover = much(x, r * 2) + much(x, r * 2 + 1)
                o = over(x, r, cover) if over else None
                if o:
                    ch, want = o
                elif t != ' ' and cover < 1:
                    ch, want = t, ''
                else:
                    a, b = at(x, r * 2), at(x, r * 2 + 1)
                    if not color:
                        a, b = [bool(c and c[0] * .3 + c[1] * .59 + c[2] * .11 > 100) for c in (a, b)]
                        ch, want = ('█' if b else '▀') if a else '▄' if b else ' ', ''
                    elif not a and not b:
                        ch, want = ' ', ''
                    elif not b:
                        ch, want = '▀', _px_code(a, 38, color)
                    else:
                        ch, want = '▄', _px_code(b, 38, color) + (';' + _px_code(a, 48, color) if a else '')
                if want != f:
                    s += ('\x1b[0m' if f else '') + ('\x1b[' + want + 'm' if want else '')
                    f = want
                s += ch
            out.append(s + '\x1b[0m' if f else s.rstrip(' '))
        return out


def _px_box(x, y, cx, cy, hw, hh, r):
    dx, dy = abs(x - cx) - hw + r, abs(y - cy) - hh + r
    ox, oy = max(dx, 0), max(dy, 0)
    return max(0, min(1, .5 - (math.sqrt(ox * ox + oy * oy) + min(max(dx, dy), 0) - r)))


def _px_mix(a, b, p):
    return (a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p)


def _px_code(c, k, color):
    if color == 256 and color is not True:
        return '{};5;{}'.format(k, 16 + 36 * _tc_near(c[0] / 51) + 6 * _tc_near(c[1] / 51) + _tc_near(c[2] / 51))
    return '{};2;{};{};{}'.format(k, *c)


def _px_one(v):
    return max(0, min(1, v))


def _px_ease(p):
    return p * p * (3 - 2 * p)


def _px_window():
    """The window's own background. Dark gray when the terminal does not say."""
    if not sys.stdin.isatty() or not sys.stdout.isatty() or os.name == 'nt':
        return 40, 40, 40
    import select
    import termios
    import tty
    fd = sys.stdin.fileno()
    saved, got, end = termios.tcgetattr(fd), '', time.time() + .25
    try:
        tty.setraw(fd)
        sys.stdout.write('\x1b]11;?\x07')
        sys.stdout.flush()
        while time.time() < end:
            if select.select([fd], [], [], max(0, end - time.time()))[0]:
                got += os.read(fd, 1024).decode('utf-8', 'ignore')
                m = re.search(r'\x1b\]11;rgb:([0-9a-f]{2})[0-9a-f]*/([0-9a-f]{2})[0-9a-f]*/([0-9a-f]{2})[0-9a-f]*(\x07|\x1b\\)', got, re.I)
                if m:
                    return tuple(int(m.group(i), 16) for i in (1, 2, 3))
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
    return 40, 40, 40


class _PxStrip:
    """A strip of the window that is drawn over and over, without the mouse."""

    def __init__(self, rows):
        self.rows = rows

    def __enter__(self):
        sys.stdout.write('\x1b[?25l' + '\n' * (self.rows - 1) + '\x1b[{}A\r'.format(self.rows - 1))
        sys.stdout.flush()
        return self

    def draw(self, lines):
        sys.stdout.write('\x1b[?2026h' + '\n'.join('\r{}\x1b[0m\x1b[K'.format(lines[i] if i < len(lines) else '') for i in range(self.rows)) + '\x1b[{}A\r\x1b[?2026l'.format(self.rows - 1))
        sys.stdout.flush()

    def __exit__(self, *_):
        sys.stdout.write('\x1b[{}B\n\x1b[?25h'.format(self.rows - 1))
        sys.stdout.flush()


def _px_cut(s, n):
    return s[:n - 1] + '…' if len(s) > n else s


# toast: a toaster for slow commands

_TO_ROWS = 18


def _to_lift(t, end):
    if end is None or t < end:
        p = _px_one(t / .42)
        return 26 * (1 - p * p) + (math.sin((t - .42) / .2 * math.pi) * 1.2 if .42 < t < .62 else 0)
    u = t - end
    if u < .27:
        q = 1 - u / .27
        return 18 * (1 - q * q)
    if u < .5:
        q = (u - .27) / .23
        return 18 - 9 * q * q
    if u < .7:
        return 9 + math.sin((u - .5) / .2 * math.pi) * 1.8
    return 9 + math.sin((u - .7) / .14 * math.pi) * .6 if u < .84 else 9


def toast_lines(t, end=None, ok=True, out=0, cols=43, bg=(40, 40, 40), color=True):
    """The toaster t seconds in. end is when the command ended, and out is how long ago the toast was taken out."""
    g, c, done, mix, box, one = _Pix(cols, _TO_ROWS), cols / 2, end is not None and t >= end, _px_mix, _px_box, _px_one
    u, up = t - end if done else 0, _to_lift(t, end) + (out * out * 190 if out > 0 else 0)
    heat = one(1 - u / .5) if done else one((t - .3) / .5)
    brown = (.72 + .28 * one(u / .2) if ok else .72 + 1.28 * one(u / .22)) if done else .72 * (1 - math.exp(-max(0, t - .4) / 1.6))
    y0 = math.sin(u / .16 * math.pi) * 1.1 if done and u < .16 else math.sin((t - .4) / .16 * math.pi) * .9 if .4 < t < .56 else 0
    top = 20.5 - up

    def three(a, b, d, p):
        return mix(a, b, p) if p < 1 else mix(b, d, p - 1)

    def bread(x, y):
        def whole(i):
            return max(box(x, y, c, top + 4, 9.2 - i, 4 - i, 3.6 - i), box(x, y, c, top + 8.5, 7.8 - i, 6.5 - i, 1.4))
        a = whole(0)
        if a <= 0:
            return None
        inner, mid = whole(1.35), 1 - one(math.sqrt((x - c) * (x - c) + (y - top - 7.5) * (y - top - 7.5)) / 9)
        b = one(brown) * (.8 + .3 * mid) + max(0, brown - 1)
        spot = one(1 - u / 1.5) * {0: .9, 7: .7}.get((math.floor(x) * 7 + math.floor(y - top) * 11) % 13, 0) * mid if not ok and done else 0
        k = mix(three((206, 146, 76), (150, 84, 32), (64, 44, 36), b), three((252, 233, 190), (222, 146, 62), (30, 22, 20), b), inner)
        return mix(k, (255, 106, 28), spot) + (a,)
    if done and out <= 0:
        # steam, or smoke
        for i in range(5 if ok else 8):
            a = u - .3 - i * (.13 if ok else .11)
            q = a / .85
            if a <= 0 or q >= 1 or u > (1.5 if ok else 1.7):
                continue
            px, py, r, k = c + ((i * 5) % 13 - 6) * 1.15 + math.sin(a * 5 + i * 2) * 1.2, 11 - q * 12, 1.2 + q * (1.6 if ok else 2.6), math.sin(math.pi * q) * (.42 if ok else .75)

            def puff(x, y):
                d = math.sqrt((x - px) * (x - px) + (y - py) * (y - py)) / r
                return None if d > 1.6 else ((235, 235, 240) if ok else (112, 108, 110)) + (k * _px_ease(one(1.6 - d)),)
            g.paint(px - 5, py - 5, px + 5, py + 5, puff)
    g.paint(c - 11, top - 1, c + 11, 21, bread)
    if heat > 0:
        g.paint(c - 12, 13, c + 12, 21, lambda x, y: (255, 132, 34, .42 * heat * one((y - 13) / 7) * one((y - 13) / 7) * one((11.5 - abs(x - c)) / 3)))
    g.paint(c - 14, 34, c + 14, 36, lambda x, y: (44, 45, 49, max(box(x, y, c - 10, 34.6, 2.4, 1.1, .6), box(x, y, c + 10, 34.6, 2.4, 1.1, .6))))
    down = one(1 - u / .09) if done else _px_ease(one((t - .1) / .32))
    ly = 23.5 + 7 * down + y0
    g.paint(c + 14, 21, c + 20, 35, lambda x, y: (150, 154, 163, box(x, y, c + 16.6, ly, 2.2, 1.3, 1)))

    def body(x, y):
        a = box(x, y, c, 27 + y0, 15.5, 7.5 - y0 * .15, 4.2)
        if a <= 0:
            return None
        p = one((y - 19.5 - y0) / 15)
        k = mix((255, 255, 255), (214, 219, 226), p / .16) if p < .16 else mix((214, 219, 226), (158, 165, 176), (p - .16) / .54) if p < .7 else mix((158, 165, 176), (104, 110, 121), (p - .7) / .3)
        if heat > 0 and p < .12:
            k = mix(k, (255, 176, 92), heat * .7 * one((12 - abs(x - c)) / 3))
        return k + (a,)
    g.paint(c - 17, 18, c + 17, 36, body)
    g.paint(c - 11, 19, c + 11, 22, lambda x, y: mix((34, 30, 30), (255, 138, 38), heat) + (box(x, y, c, 20.4 + y0, 9.8, .7, .6),))
    wy = 28 + y0
    g.paint(c - 12, 22, c + 12, 34, lambda x, y: (66, 70, 78, box(x, y, c, wy, 11.5, 5.6, 2.6)))

    def window(x, y):
        a = box(x, y, c, wy, 10.5, 4.6, 1.8)
        if a <= 0:
            return None
        k, s = mix((27, 22, 22), (96, 34, 12), heat), bread(x, y)
        if s:
            k = mix(k, mix(s, (255, 120, 30), .16 * heat), s[3])
        e, hum = min(abs(y - wy + 3.5), abs(y - wy - 3.5)), .9 + .1 * math.sin(t * 5 + x * .5)
        return mix(k, mix((88, 82, 82), (255, 150, 44), heat), one(1.15 - e) * (.55 + .45 * heat) * (hum if heat > 0 else 1)) + (a,)
    g.paint(c - 12, 22, c + 12, 34, window)
    return g.lines(color, bg)


def _to_status(name, t, end, ok, last, wide):
    def s(v):
        return '{}.{}s'.format(_tc_near(v * 10) // 10, _tc_near(v * 10) % 10) if v < 60 else '{}m {}s'.format(int(v // 60), int(v % 60))
    under = ' \x1b[2m{}\x1b[22m'.format(_px_cut(last, wide - 2)) if last else ''
    if end is None or t < end:
        return [' {}  \x1b[2m{}\x1b[22m'.format(_px_cut(name, wide - 12), s(t)), under]
    if ok:
        return [' \x1b[32m✔\x1b[39m {}  \x1b[2m{}\x1b[22m'.format(_px_cut(name, wide - 16), s(end)), under]
    return [' \x1b[31m✘\x1b[39m {} failed  \x1b[2m{}\x1b[22m'.format(_px_cut(name, wide - 24), s(end)), under]


def toast_sample(s, cols=43, bg=(40, 40, 40), color=True):
    """The sample s seconds in: one slice that burns, and one that does not. None when it is over."""
    at = 0
    for i, (end, ok, last) in enumerate(((1.9, False, 'login.test.js: expected 200, got 500'), (2.1, True, '42 passed'))):
        stay, t = end + (2.9 if i else 1.95), s - at
        if t < stay:
            return toast_lines(t, end, ok, 0 if i else max(0, t - end - 1.6), cols, bg, color) + [''] + _to_status('npm test', t, end, ok, last if t >= end else '', cols)
        at += stay
    return None


def _toast_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('A toaster for slow commands. It pops when they are done: golden if it worked, burnt if it failed.\n\n  cli-kit toast npm test      runs it, and shows what it printed if it failed\n  cli-kit toast               a sample')
        return 0
    size = _tc_size()
    if not sys.stdout.isatty() or size[0] < 38 or size[1] < _TO_ROWS + 4:
        if not args:
            print('cli-kit toast needs a terminal, at least 38 columns wide and 22 lines tall.', file=sys.stderr)
            return 1
        try:
            code = subprocess.call(args)
        except OSError as e:
            print('cli-kit toast could not run it: {}'.format(e), file=sys.stderr)
            return 127
        return 1 if code < 0 else code
    cols, color, bg, kid, state = min(43, size[0]), _tc_mode(), _px_window(), None, dict(text='', last='', end=None, code=0)
    t0 = time.time()
    if args:
        try:
            kid = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, FORCE_COLOR=os.environ.get('FORCE_COLOR') or '1'))
        except OSError as e:
            print('cli-kit toast could not run it: {}'.format(e), file=sys.stderr)
            return 127

        def read():
            import codecs
            dec = codecs.getincrementaldecoder('utf-8')('replace')
            while True:
                d = os.read(kid.stdout.fileno(), 65536)
                if not d:
                    break
                state['text'] = (state['text'] + dec.decode(d))[-200000:]
                rows = [re.sub(r'[\x00-\x1f\x7f]', ' ', v).strip() for v in re.split(r'[\r\n]+', re.sub(r'\x1b\[[0-9;?]*[ -/]*[@-~]', '', state['text'][-4000:]))]
                state['last'] = ([v for v in rows if v] or [state['last']])[-1]
            code = kid.wait()
            state['code'] = 130 if code < 0 else code
            state['end'] = max(.7, time.time() - t0)
        threading.Thread(target=read, daemon=True).start()
    stop, before = [], None

    def on_int(*_):
        stop.append(1)
        if kid and kid.poll() is None:
            kid.send_signal(signal.SIGINT)
    before = signal.signal(signal.SIGINT, on_int)
    try:
        with _PxStrip(_TO_ROWS + 3) as st:
            tick = time.time()
            while True:
                t, end = time.time() - t0, state['end']
                lines = toast_lines(t, end, state['code'] == 0, 0, cols, bg, color) + [''] + _to_status(' '.join(args), t, end, state['code'] == 0, state['last'], cols) if kid else toast_sample(t, cols, bg, color)
                if lines:
                    st.draw(lines)
                if not lines or (kid and end is not None and t > end + 1.75) or (stop and not kid):
                    break
                tick = max(time.time(), tick + 1 / 30)
                time.sleep(max(0, tick - time.time()))
    finally:
        signal.signal(signal.SIGINT, before)
    if not kid:
        return 130 if stop else 0
    if state['code']:
        sys.stdout.write(state['text'] + ('' if state['text'].endswith('\n') else '\n'))
    return state['code']


# unzip, quite literally

_ZP_TOP = 3.5


def _zp_y(pull, rows):
    return _ZP_TOP + pull * (rows * 2 - _ZP_TOP - 2)


def zip_lines(pull, open=0, cols=43, rows=18, text=(), bg=(40, 40, 40), color=True):
    """The zipper. pull and open are 0 to 1: how far down it is, and how far the sides have fallen away. text is what is behind it."""
    g, c, H, mix, box, one = _Pix(cols, rows), cols / 2, rows * 2, _px_mix, _px_box, _px_one
    Y, slide = _zp_y(pull, rows) + open * open * 16, open * open * (c + 6)
    for py in range(H):
        d = max(0, Y - 1 - (py + .5))
        w = d * d / (d + 9) * .8 * min(1.25, 36 / H) + slide

        def side(x, y):
            left, u = x < c, abs(x - c) - w
            a = one(u + .5)
            if -2.1 < u < 1.6 and (py >> 1) % 2 == (0 if left else 1):
                return ((246, 205, 108) if left else (214, 164, 66)) + (one(u + 2.1),)
            if a <= 0:
                return None
            n = math.floor(u)
            twill, far = -9 if (n + py) % 3 == 0 else 4 if (n + py) % 3 == 1 else 0, one(u / 20) * 16
            k = (30, 48, 88) if u < 2.6 else (62 + twill - far * .5, 98 + twill - far * .7, 162 + twill - far)
            return ((236, 150, 62) if n in (5, 7) and py % 4 < 3 else k) + (a,)
        g.paint(0, py, cols, py + 1, side)
    tab = Y + 7.5

    def pulltab(x, y):
        a = box(x, y, c, tab, 2.6, 5.4, 2)
        return None if a <= 0 else mix(mix((255, 224, 140), (206, 152, 52), one((x - c + 2.6) / 5.2)), (96, 66, 20), box(x, y, c, tab + 2.6, 1, 1.5, .9)) + (a,)

    def slider(x, y):
        a = box(x, y, c, Y, 4.4, 3, 1.6)
        return None if a <= 0 else mix((120, 82, 22), mix((255, 236, 170), (212, 158, 58), one((y - Y + 2.4) / 4.8)), box(x, y, c, Y, 3.6, 2.3, 1.1)) + (a,)
    g.paint(c - 6, Y - 5, c + 6, Y + 15, pulltab)
    g.paint(c - 6, Y - 5, c + 6, Y + 5, slider)
    return g.lines(color, bg, text)


def _zp_size(n):
    def one(v):
        return str(_tc_near(v)) if v >= 10 else '{}.{}'.format(math.floor(v * 10 + .5) // 10, math.floor(v * 10 + .5) % 10)
    return '{} B'.format(n) if n < 1000 else one(n / 1e3) + ' KB' if n < 1e6 else one(n / 1e6) + ' MB' if n < 1e9 else one(n / 1e9) + ' GB'


def zip_list(files, cols=43, rows=18):
    """The files behind the zipper, as lines of text. files is a list of (name, size)."""
    room, wide = rows - 4, min(cols - 6, 29)
    pad, few = ' ' * ((cols - wide) // 2), files if len(files) <= room else files[:room - 1]
    out = []
    for name, n in few:
        s = _zp_size(n)
        m = _px_cut(name, wide - len(s) - 2)
        out.append(pad + m + ' ' * (wide - len(m) - len(s)) + s)
    if len(files) > room:
        out.append('{}and {} more'.format(pad, len(files) - len(few)))
    return [''] * max(1, (rows - len(out)) // 2) + out


def zip_near(pull, x, y, cols=43, rows=18):
    """Is this character on the zip's tab?"""
    return abs(x + .5 - cols / 2) <= 5 and _zp_y(pull, rows) - 4 <= y * 2 + 1 <= _zp_y(pull, rows) + 15


def zip_sample():
    return [('beach.jpg', 4210000), ('cabin.jpg', 3870000), ('dinner.jpg', 2640000), ('ferry.jpg', 5120000), ('first-snow.mov', 84300000), ('garden.jpg', 3310000), ('harbor.jpg', 4760000), ('market.jpg', 2980000), ('pier.jpg', 3540000), ('porch.jpg', 2210000), ('sunset.jpg', 6030000), ('trip-notes.txt', 1840)]


def _unzip_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('Unzip, quite literally.\n\n  cli-kit unzip photos.zip      pull the zip down, or press space. The files go in a new folder named after it\n  cli-kit unzip                 a sample')
        return 0
    import zipfile
    files, name, src = zip_sample(), '', args[0] if args else None
    if src:
        if not os.path.exists(src):
            print('There is no {} here.'.format(src), file=sys.stderr)
            return 1
        try:
            with zipfile.ZipFile(src) as z:
                files = [(re.sub(r'[\x00-\x1f\x7f]', '?', i.filename), i.file_size) for i in z.infolist() if not i.filename.endswith('/') and not i.filename.startswith('__MACOSX/')]
        except (zipfile.BadZipFile, OSError):
            print('{} does not open as a zip file.'.format(src), file=sys.stderr)
            return 1
        name = re.sub(r'\.zip$', '', os.path.basename(src), flags=re.I) or 'files'
    many = '{} file{}'.format(len(files), '' if len(files) == 1 else 's')

    def take():
        if not src:
            return 0, ' \x1b[32m✔\x1b[39m ' + many
        folder, n = name, 2
        while True:  # a new folder every time, made on the spot, so nothing is ever written over
            try:
                os.mkdir(folder)
                break
            except FileExistsError:
                folder, n = '{} {}'.format(name, n), n + 1
            except OSError as e:
                return 1, ' \x1b[31m✘\x1b[39m could not make a folder here ({})'.format(e.strerror)
        try:
            with zipfile.ZipFile(src) as z:
                z.extractall(folder)
        except (zipfile.BadZipFile, OSError, RuntimeError, NotImplementedError) as e:
            try:
                os.rmdir(folder)  # only goes if it is empty
            except OSError:
                pass
            why = str(e).split('\n')[0]
            return 1, ' \x1b[31m✘\x1b[39m ' + ('it needs a password' if 'password' in why else why[:60])
        return 0, ' \x1b[32m✔\x1b[39m {} in {}/'.format(many, folder)
    size = _tc_size()
    if not sys.stdout.isatty() or not sys.stdin.isatty() or size[1] < 20 or size[0] < 38 or os.name == 'nt':
        code, line = take()
        print(re.sub(r'\x1b\[\d+m', '', line).strip())
        return code
    cols, rows, bg, color = min(43, size[0]), 18, _px_window(), _tc_mode()
    text = zip_list(files, cols, rows)

    def at(y):
        return (y * 2 + 1 - _ZP_TOP) / (rows * 2 - _ZP_TOP - 2)
    with _TouchStage(20) as st:
        pull = want = fall = code = 0
        off, auto, foot, tick = None, False, ' \x1b[2mpull the zip down\x1b[22m', time.time()
        while fall < 1:
            if auto:
                want = min(1, want + 1 / 42)
            pull += (want - pull) * .42
            if not fall and pull > .955:
                fall = .001
                code, foot = take()
            if fall:
                fall, pull = min(1, fall + 1 / 20), min(1, pull + .01)
            st.draw(zip_lines(pull, fall, cols, rows, text, bg, color) + ['', foot])
            tick = max(time.time(), tick + 1 / 30)
            for e in st.events(tick):
                k = e.get('k')
                if fall:
                    continue
                if e['t'] == 'down' and zip_near(pull, e['x'], e['y'], cols, rows):
                    off = pull - at(e['y'])
                elif e['t'] == 'drag' and off is not None:
                    want = _px_one(at(e['y']) + off)
                elif e['t'] == 'up':
                    off = None
                elif k in ('space', 'enter'):
                    auto = True
                elif k in ('q', 'esc', 'int'):
                    st.last = zip_lines(pull, 0, cols, rows, text, bg, color) + ['', ' \x1b[2mleft zipped, nothing was taken out\x1b[22m']
                    return 130 if k == 'int' else 0
        st.last = text + [''] * (rows - len(text)) + ['', foot]
    return code


# ---- a sheet to draw on: pixels, dots, and words together ----

class _Sheet:
    """A character is one pixel across and two down, or two dots across and four down. Words go over dots, and dots over pixels."""

    def __init__(self, cols, rows):
        self.cols, self.rows, self.top, self.low = cols, rows, 0, rows * 2
        self.p, self.d, self.t = [None] * (cols * rows * 2), [None] * (cols * rows), [None] * (cols * rows)

    def px(self, x, y, c, a=1):
        x, y = math.floor(x), math.floor(y)
        if not c or a <= .02 or x < 0 or y < self.top or y >= self.low or x >= self.cols:
            return
        i, a = y * self.cols + x, min(1, a)
        q = self.p[i]
        if not q or a >= 1:
            self.p[i] = (c[0], c[1], c[2], a)
            return
        o = q[3] * (1 - a)
        n = a + o
        self.p[i] = ((c[0] * a + q[0] * o) / n, (c[1] * a + q[1] * o) / n, (c[2] * a + q[2] * o) / n, n)

    def box(self, x, y, w, h, fn):
        """Every pixel in a box, from fn(x, y): (r, g, b) or (r, g, b, a), or None. x and y are the middle of the pixel, from the corner of the box."""
        for j in range(h):
            for i in range(w):
                c = fn(i + .5, j + .5)
                if c:
                    self.px(x + i, y + j, c, c[3] if len(c) > 3 else 1)

    def dot(self, x, y, c, over=0):
        x, y = math.floor(x), math.floor(y)
        if x < 0 or y < 0 or x >= self.cols * 2 or y >= self.rows * 4:
            return
        i = (y >> 2) * self.cols + (x >> 1)
        q = self.d[i]
        if not q:
            q = self.d[i] = [0, [0, 0, 0], 0, over]
        q[0] |= ((1, 2, 4, 64), (8, 16, 32, 128))[x & 1][y & 3]
        if over < q[3]:
            return
        if over > q[3]:
            q[1:] = [[0, 0, 0], 0, over]
        for k in range(3):
            q[1][k] += c[k]
        q[2] += 1

    def say(self, x, y, text, c=None):
        for i, ch in enumerate(text):
            if ch != ' ' and 0 <= x + i < self.cols and 0 <= y < self.rows:
                self.t[y * self.cols + x + i] = (ch, c)

    def lines(self, bg=(40, 40, 40), color=True):
        w, out = self.cols, []

        def at(i):
            q = self.p[i]
            return _px_mix(bg, q, q[3]) if q and q[3] >= .05 else None

        def lit(c):
            return bool(c and c[0] * .3 + c[1] * .59 + c[2] * .11 > 100)

        def code(c, k):
            return _px_code(tuple(_tc_near(v) for v in c), k, color)
        for r in range(self.rows):
            o, f = '', ''
            for x in range(w):
                a, b, t, d = at(r * 2 * w + x), at((r * 2 + 1) * w + x), self.t[r * w + x], self.d[r * w + x]
                if d and not t:
                    t = (chr(0x2800 + d[0]), [_tc_near(v / d[2]) for v in d[1]])
                ch, want = ' ', ''
                if t:
                    ch = t[0]
                    if color:
                        want = ';'.join(([code(t[1], 38)] if t[1] else []) + ([code(_px_mix(a or bg, b or bg, .5), 48)] if a or b else []))
                elif not color:
                    ch = ('█' if lit(b) else '▀') if lit(a) else '▄' if lit(b) else ' '
                elif a and not b:
                    ch, want = '▀', code(a, 38)
                elif b:
                    ch, want = '▄', code(b, 38) + (';' + code(a, 48) if a else '')
                if want != f:
                    o += ('\x1b[0m' if f else '') + ('\x1b[' + want + 'm' if want else '')
                    f = want
                o += ch
            out.append(o + '\x1b[0m' if f else o.rstrip(' '))
        return out


_SHEET_TALL = 29


def _sheet_stack(names, tall, draw):
    """Several pieces, one under the other, each with its name on top. If the window is short, the name goes beside it."""
    s = _Sheet(47, _SHEET_TALL if tall else 23)
    for i, n in enumerate(names):
        y = i * (5 if tall else 4)
        s.say(0 if tall else 30, y, n, (255, 255, 255) if tall else (150, 150, 150))
        y += 1 if tall else 0
        s.top, s.low = y * 2, min(s.rows * 2, y * 2 + (7 if tall else 8))
        draw(s, y, n, i)
    return s


def _sheet_percent(text):
    p = None
    for m in re.finditer(r'([0-9]{1,3}(?:\.[0-9]+)?)\s?%|\[\s*([0-9]{1,6})/([0-9]{1,6})\]', text):
        v = float(m.group(1)) / 100 if m.group(1) is not None else int(m.group(2)) / int(m.group(3)) if int(m.group(3)) else 0
        if v <= 1:
            p = v
    return p


def _sheet_run(name, args, rows, cols, hold, seconds, draw, keep=True, seen=None):
    """Runs a command and draws while it runs. draw(t, p, end, ok, bg, color) gives the lines. p follows the percent the command prints. keep False leaves at once if it fails. seen is a dict that gets what the command printed."""
    size = _tc_size()
    if not sys.stdout.isatty() or size[0] < cols or size[1] <= rows:
        if not args:
            print('cli-kit {} needs a terminal, at least {} columns wide and {} lines tall.'.format(name, cols, rows + 1), file=sys.stderr)
            return 1
        try:
            code = subprocess.call(args)
        except OSError as e:
            print('cli-kit {} could not run it: {}'.format(name, e), file=sys.stderr)
            return 127
        return 1 if code < 0 else code
    bg, color, kid, st = _px_window(), _tc_mode(), None, dict(text='', p=None, end=None, code=0)
    t0 = time.time()
    if args:
        try:
            kid = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONUNBUFFERED='1'))
        except OSError as e:
            print('cli-kit {} could not run it: {}'.format(name, e), file=sys.stderr)
            return 127

        def read():
            import codecs
            dec = codecs.getincrementaldecoder('utf-8')('replace')
            while True:
                d = os.read(kid.stdout.fileno(), 65536)
                if not d:
                    break
                st['text'] = (st['text'] + dec.decode(d))[-200000:]
                if seen is not None:
                    seen['text'] = st['text']
                v = _sheet_percent(re.sub(r'\x1b\[[0-9;?]*[ -/]*[@-~]', '', st['text'][-4000:]))
                if v is not None:
                    st['p'] = max(st['p'] or 0, v)
            code = kid.wait()
            st['code'] = 130 if code < 0 else code
            st['end'] = max(.5, time.time() - t0)
        threading.Thread(target=read, daemon=True).start()
    stop, soft = [], 0

    def on_int(*_):
        stop.append(1)
        if kid and kid.poll() is None:
            kid.send_signal(signal.SIGINT)
    before = signal.signal(signal.SIGINT, on_int)
    try:
        with _PxStrip(rows) as strip:
            tick = time.time()
            while True:
                t, end = time.time() - t0, st['end']
                go = .9 * (1 - math.exp(-t / 8)) if st['p'] is None else st['p']
                soft = min(1, soft + .08) if end is not None and not st['code'] else soft + (max(soft, go) - soft) * .2
                strip.draw(draw(t, soft, end, not st['code'], bg, color))
                if (end is not None and (stop or (st['code'] and not keep) or t >= end + hold)) if kid else (stop or t >= seconds):
                    break
                tick = max(time.time(), tick + 1 / 30)
                time.sleep(max(0, tick - time.time()))
    finally:
        signal.signal(signal.SIGINT, before)
    if not kid:
        return 130 if stop else 0
    if st['code'] and not stop:
        sys.stdout.write(st['text'] + ('' if st['text'].endswith('\n') else '\n'))
    return st['code']


# upload: six upload states

_UP_WHITE, _UP_RED, _UP_BLUE, _UP_ORANGE, _UP_YELLOW = (255, 255, 255), (255, 76, 70), (64, 156, 255), (255, 146, 40), (255, 226, 110)


def _up_rnd(n):
    v = math.sin(n * 127.1 + 311.7) * 43758.5453
    return v - math.floor(v)


def _up_smoke(g, x, y, v, n, wide):
    for i in range(n):
        a, r = _up_rnd(i) * 6.3, v * wide * (.4 + .6 * _up_rnd(i + 20))
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            g(x + math.cos(a) * r + dx, y + math.sin(a) * r * .5 + dy - v, (206, 206, 212), .85 * (1 - v))


def _up_down(g):
    return lambda x, y, c, a=1: g(x, y + 1, c, a)


# they all leave .3 seconds after the last byte, are out of sight .8 later, and everything is still by 1.5
def _up_leave(u):
    return 0 if u < .3 else ((u - .3) / .8) ** 2


def _up_calm(u):
    return _px_one((u - 1.1) / .4)


def _up_flow(u):
    v = _up_calm(u)
    return min(u, 1.1) + (v - v * v / 2) * .4


# every one draws in 24 pixels by 6, and leaves past the right edge. g(x, y, color, a) sets a pixel. u is seconds since it finished, or -1
def _up_rocket(g, t, p, u):
    go, mix, one = 20 * _up_leave(u), _px_mix, _px_one
    x0 = _tc_near(4 + go)
    for x in range(2, 23):
        g(x, 5, (84, 86, 96) if x % 3 else (120, 122, 134))
    g = _up_down(g)
    if u >= 0:
        f = one(u / .3) * (4 + math.sin(t * 41) * 1.3 + one(go / 12) * 9)
        i = 0
        while i < f:
            k = i / f
            for y in range(1, 4) if k < .4 else (2,):
                g(x0 - 1 - i, y, _UP_WHITE if k < .3 else mix(_UP_YELLOW, (255, 90, 30), (k - .3) / .7), 1 - k * .3)
            i += 1
        if u < 1.5:
            _up_smoke(g, 3, 4, one(u / 1.5), 9, 6)
    for x in range(15):
        for y in range(5):
            d, c = abs(y - 2), None
            if x < 3 and d == 2:
                c = _UP_RED if x < 2 else (214, 50, 50)
            elif x == 0 and d < 2:
                c = (96, 98, 110)
            elif d <= (1 if x < 13 else 0):
                c = _UP_RED if x >= 11 else (246, 248, 252) if y == 1 else (170, 176, 192) if y == 3 else (222, 226, 236)
            elif x == 3 and d == 2:
                c = _UP_RED
            if 1 < x < 8 and d == 0:
                c = mix((46, 50, 62), _UP_ORANGE, one(p * 6 - (x - 2)))
            if x == 9 and d == 0:
                c = (90, 190, 255)
            if c:
                g(x0 + x, y, c)


def _up_tube(g, t, p, u):
    air, still = t * .5 if u < 0 else (t - u) * .5 + _up_flow(u) * 2.6, _up_calm(u)
    go, back = 21 * _up_leave(u), -math.sin(u / .3 * math.pi) * 1.2 if 0 <= u < .3 else 0
    x0, page = _tc_near(3 + go + back), (240, 242, 248)
    for x in range(24):
        for y in range(2, 5):
            g(x, y, (120, 170, 210), .15)
        g(x, 1, (176, 202, 224), .8)
        g(x, 5, (130, 156, 180), .8)
    for x in (1, 12, 22):
        for y in (1, 5):
            g(x, y, _UP_WHITE)
    for i in range(7):
        v, n = (air + i / 7) % 1, 4 if u >= 0 else 2
        for j in range(n):
            g(v * 24 - j, 2 + i % 3, (206, 232, 255), (.6 if u >= 0 else .26) * (1 - still) * (1 - j / n))
    if x0 < 23:
        for x in range(11):
            for y in range(2, 5):
                if x in (0, 10):
                    g(x0 + x, y, (255, 120, 112) if y == 2 else _UP_RED)
                else:
                    g(x0 + x, y, _px_mix((44, 48, 60), page if y != 3 or x % 4 == 0 else _UP_BLUE, _px_one(p * 9 - (x - 1))))


def _up_truck(g, t, p, u):
    go, side = 21 * _up_leave(u), (222, 226, 236)
    x0, n, shut = _tc_near(3 + go), p * 5, u >= .1
    for x in range(24):
        g(x, 5, (92, 92, 98) if (x + 99) % 5 < 3 else (66, 66, 72))
    g = _up_down(g)
    for x in range(11):
        for y in range(4):
            g(x0 + x, y, ((250, 250, 252) if y == 0 else (186, 190, 202) if x == 0 else side) if shut else side if y in (0, 3) or x == 10 else (40, 42, 50))
    if not shut:
        for i, k in enumerate(((255, 205, 66), (255, 92, 88), (48, 209, 88), (186, 130, 255), (255, 150, 44))):
            f = _px_one(n - i)
            x = -3 + (12 - i * 2) * _px_ease(f) if f < 1 else 9 - i * 2 - 1
            if f > 0:
                for a in range(2):
                    for y in (1, 2):
                        g(_tc_near(x) + a if f < 1 else x0 - 3 + x + a + 1, y, _px_mix(k, _UP_WHITE, .35) if y == 1 else k)
    else:
        for x in range(3, 8):
            g(x0 + x, 2, _UP_BLUE)
    for x in range(12, 17):
        for y in range(1, 4):
            if not (x == 16 and y == 1):
                g(x0 + x, y, (150, 214, 255) if x > 13 and y == 1 else (96, 176, 255) if y == 1 else _UP_BLUE if y == 2 else (44, 118, 214))
    g(x0 + 11, 3, (90, 92, 102))
    g(x0 + 16, 3, _UP_YELLOW)
    for w in (2, 8, 13):
        for a in range(2):
            g(x0 + w + a, 4, (150, 152, 164) if a == math.floor(t * (12 if go else 0)) % 2 else (24, 24, 28))
    if go > 0 and u < 2:
        for i in range(4):
            v = (t * 2.4 + i / 4) % 1
            g(x0 - 1 - v * 5, 3 - v * 1.5, (180, 180, 186), .6 * (1 - v))


def _up_bottle(g, t, p, u):
    one, mix, go = _px_one, _px_mix, 20 * _up_leave(u)
    swell, crest = 0 if u < 0 else math.sin(one(u / 1.5) * math.pi) * 1.9, -3 + max(0, u) / .3 * 7 if u < .3 else 4 + go
    now, still = t if u < 0 else t - u + _up_flow(u), _up_calm(u)

    def top(x):
        return 4.4 + math.sin(x * .5 - now * 2.4) * .45 * (1 - still) - swell * math.exp(-((x - crest) / 4) ** 2)
    x0 = _tc_near(4 + go)
    y0 = _tc_near(top(x0 + 7) - 3.5 + math.sin(now * 2) * .2)
    glass, deep, page = (104, 206, 164), (48, 134, 104), (252, 246, 226)
    for x in range(15):
        for y in range(4):
            c = None
            if x < 9:
                if x == 0 and y in (0, 3):
                    c = None
                elif y == 0:
                    c = (186, 248, 220)
                elif y == 3:
                    c = deep
                elif x == 0:
                    c = glass
                else:
                    c = mix((44, 74, 70), page if y == 1 or x % 3 == 0 else _UP_BLUE, one(p * 7 - (x - 1)) * (1 if x < 8 else 0))
            elif x == 9 and y > 0:
                c = glass
            elif 9 < x < 13 and y in (1, 2):
                c = (160, 236, 202) if y == 1 else glass
            elif x >= 13 and y in (1, 2):
                c = (222, 166, 108) if y == 1 else (186, 130, 80)
            if c:
                g(x0 + x, y0 + y, c)
    for x in range(24):
        w = top(x + .5)
        for y in range(6):
            c, foam = one(y + 1 - w), y < w + .5
            if c > 0:
                g(x, y, (168, 220, 255) if foam else mix((46, 134, 236), (18, 62, 146), one((y - w) / 3)), c * (.8 if foam else .9))


def _up_airship(g, t, p, u):
    one, mix = _px_one, _px_mix
    go, bob, full = 25 * _up_leave(u), math.sin(t * 2.4) * .2, .5 + .5 * _px_ease(one(p))
    cx, rx, ry = 11 + go, 5 + full * 5.4, 1.95 * full
    for y in range(5):
        x = math.floor(cx - rx) - 3
        while x < cx + rx + 2:
            dx, dy = (x + .5 - cx) / rx, (y + .5 - 2.8 - bob * (1 if p > .8 else 0)) / ry
            d = (math.hypot(dx, dy) - 1) * ry
            if d < .5:
                g(x, y, mix(mix((255, 206, 70) if abs(dy) < .32 else _UP_RED, _UP_WHITE, one(-dy - .15) * .55), (0, 0, 0), one(dy) * .25), one(.8 - d * 1.6))
            x += 1
    tail, c = _tc_near(cx - rx), _tc_near(cx)
    for a, b in ((-2, 1), (-1, 1), (-2, 2), (-1, 4), (-2, 4)):
        if full > .8 or b == 2:
            g(tail + a + 1, b, (214, 160, 40))
    for i in range(-2, 3):
        g(c + i, 4, (150, 214, 255) if i == 2 else (96, 98, 112))
    for i in range(-1, 2):
        g(c + i, 5, _UP_WHITE if i == 0 else _UP_BLUE, .35 if u < 0 and p < .15 else 1)
    if math.floor(t * 12) % 2:
        g(c - 3, 4, _UP_WHITE, .8)
    else:
        g(c - 3, 3, _UP_WHITE, .5)
        g(c - 3, 5, _UP_WHITE, .5)


def _up_cannon(g, t, p, u):
    one, mix = _px_one, _px_mix
    if u >= 0:
        u -= .3  # the last of the fuse
    kick, v = 0 if u < 0 else 2.4 * math.exp(-u * 5) * (u / .05 if u < .05 else 1), 0 if u < 0 else u * 24
    x0, light, low = _tc_near(5 - kick), (150, 158, 178), (60, 64, 78)
    for x in range(24):
        g(x, 5, (86, 120, 78))
    g = _up_down(g)
    if 0 <= u < 1.6:
        fx, fy = 17 + v, _tc_near(1.4 - math.sin(one(v / 30) * math.pi) * 1.2)
        for a in range(4):
            for b in range(3):
                g(fx + a, fy + b, _UP_BLUE if b == 1 and a < 3 else (244, 244, 248))
        for i in range(1, 9):
            g(fx - i, fy + 1, (255, 226, 160), .7 * (1 - i / 9))
    for x in range(13):
        for y in range(1, 4):
            if x or y == 2:
                g(x0 + x, y, mix(light if y == 1 else (92, 98, 116) if y == 2 else low, _UP_ORANGE, one(.6 - u) if u >= 0 and x > 8 else 0))
    g(x0 + 12, 0, light)
    g(x0 + 12, 4, low)
    g(x0 + 11, 0, light)
    for a, b in ((4, 3), (5, 3), (3, 4), (6, 4), (4, 5), (5, 5), (3, 5), (6, 5)):
        g(x0 + a, b, (186, 130, 76))
    g(x0 + 4, 4, (120, 80, 46))
    g(x0 + 5, 4, (120, 80, 46))
    if u < 0:
        left = (1 - p) * 5
        for i in range(math.ceil(left)):
            g(x0 + 2 - (i - 1 if i > 1 else 0), 0, (206, 190, 160))
        a = max(0, math.ceil(left) - 1)
        sx = x0 + 2 - (a - 1 if a > 1 else 0)
        g(sx, 0, _UP_WHITE if math.sin(t * 40) > 0 else _UP_YELLOW)
        g(sx - 1, math.floor(t * 20) % 2, _UP_YELLOW, .75)
        g(sx + (1 if math.floor(t * 14) % 2 else -1), 1 - math.floor(t * 17) % 2, _UP_ORANGE, .6)
        return
    if u < .22:
        k = u / .22
        for x in range(9):
            for y in range(6):
                d = math.hypot(x - 1, (y - 2) * 1.3)
                if d < 1.6 + k * 1.6:
                    g(18 + x, y, mix(_UP_WHITE, _UP_ORANGE, one(d / 4 + k * .4)), 1 - k * .7)
    if u < 1.2:
        _up_smoke(g, 20, 2.6, one(u / 1.2), 10, 6)


_UP_DRAW = {'rocket': (_up_rocket, 'app.js'), 'tube': (_up_tube, 'data.csv'), 'truck': (_up_truck, 'site.zip'), 'bottle': (_up_bottle, 'notes.md'), 'airship': (_up_airship, 'logo.svg'), 'cannon': (_up_cannon, 'demo.mov')}
UPLOADS, _UP_FULL = list(_UP_DRAW), 4.2


def _up_put(s, row, kind, t, p, name=None, end=None):
    u, name = t - end if end is not None and t >= end else -1, name or _UP_DRAW[kind][1]
    p = 1 if u >= 0 else _px_one(p)

    def g(x, y, c, a=1):
        x, y = math.floor(x), math.floor(y)
        if 0 <= x < 24 and 0 <= y < 6:
            s.px(x, row * 2 + y, c, a)
    _UP_DRAW[kind][0](g, t, p, u)
    if u >= 0:
        s.say(30, row + 1, '✔', (48, 209, 88))
        s.say(32, row + 1, name[:15], _UP_WHITE)
        return
    n = '{}%'.format(math.floor(p * 100))
    w = name[:16 - len(n)]
    s.say(30, row + 1, w)
    s.say(31 + len(w), row + 1, n, (150, 150, 150))


def upload_lines(kind, t, p, name=None, end=None, bg=(40, 40, 40), color=True):
    """One upload state: 3 lines, 47 wide. kind is one of UPLOADS, t is seconds, p is 0 to 1, and end is when it finished."""
    s = _Sheet(47, 3)
    _up_put(s, 0, kind, t, p, name, end)
    return s.lines(bg, color)


def upload_all(t, tall=True, bg=(40, 40, 40), color=True):
    """All six, one under the other, t seconds in. They fill up together, and leave together. 29 lines, or 23 if tall is False."""
    return _sheet_stack(UPLOADS, tall, lambda s, row, k, i: _up_put(s, row, k, t, t / _UP_FULL, None, _UP_FULL)).lines(bg, color)


def _upload_main(args):
    kind, cmd = args[0] if args else None, args[1:]
    if kind in ('--help', '-h'):
        print('Six upload states: {}.\n\n  cli-kit upload                                 all six\n  cli-kit upload rocket aws s3 cp app.js s3://me    runs it. The rocket fuels up with the percent it prints'.format(', '.join(UPLOADS)))
        return 0
    if not kind:
        tall = _tc_size()[1] > _SHEET_TALL
        return _sheet_run('upload', [], _SHEET_TALL if tall else 23, 47, 0, 7.7, lambda t, p, end, ok, bg, color: upload_all(t, tall, bg, color))
    if kind not in _UP_DRAW:
        print('No upload state called "{}". Try one of these: {}'.format(kind, ', '.join(UPLOADS)), file=sys.stderr)
        return 1
    if not cmd:
        return _sheet_run('upload', [], 3, 47, 0, 7, lambda t, p, end, ok, bg, color: upload_lines(kind, t, t / 5, None, 5, bg, color))
    name = next((os.path.basename(v) for v in cmd[1:] if os.path.isfile(v)), cmd[0])  # the first file it was given
    return _sheet_run('upload', cmd, 3, 47, 2, None, lambda t, p, end, ok, bg, color: upload_lines(kind, t, p, name, end if ok else None, bg, color))

# fail: six error states

_FA_WIDE, _FA_GREEN, _FA_RED, _FA_ORANGE, _FA_YELLOW, _FA_WHITE, _FA_BLACK = 24, (48, 209, 88), (255, 69, 58), (255, 140, 36), (255, 226, 110), (255, 255, 255), (0, 0, 0)


def _fa_bar(x, y, p, ink=_FA_GREEN):
    """The bar itself, 24 pixels by 4. A lighter line on top, a darker one below, and round ends."""
    if x < 0 or y < 0 or x >= _FA_WIDE or y >= 4:
        return None
    c = _px_mix((70, 70, 76), ink, _px_one(p * _FA_WIDE - math.floor(x)))
    c = _px_mix(c, _FA_WHITE, .28) if y < 1 else _px_mix(c, _FA_BLACK, .22) if y >= 3 else c
    return (*c, .45 if (x < 1 or x >= _FA_WIDE - 1) and (y < 1 or y >= 3) else 1)


# each one runs, then everything in the air clears, and it is still 3 seconds after it failed
def _fa_rest(u):
    v = _px_one((u - 2.6) / .4)
    return u if u < 2.6 else 2.6 + (v - v * v / 2) * .4


def _fa_clear(u):
    return _px_one((2.8 - u) / .5)


def _fa_smoke(s, x, y, t, k, n=4):
    for i in range(n):
        v = (t * .75 + i / n) % 1
        s.px(x + math.sin(v * 5 + i * 2) * 1.2 + i % 2, y - v * 5, (168, 164, 164), k * .5 * _fa_clear(t) * math.sin(v * math.pi))


# u is seconds since it failed. oy is the top of the block, and the bar starts one pixel below it
def _fa_crack(s, oy, u, p):
    # six pieces, cut on a slant. The cracks run out from the end of the progress, and then the pieces drop and tip
    cuts, at = ((4.2, .7), (8.1, -.9), (12.2, .5), (16, -.8), (19.8, .9)), p * _FA_WIDE
    tip, slide, low = (.42, -.5, .46, -.4, .5, -.44), (-.2, -.5, .2, -.3, .5, .4), (1.8, .6, 2, .8, 1.9, 1)

    def who(x, y):
        return sum(1 for c, k in cuts if x + (y - 2) * k > c)
    if u < .7:
        far = _px_ease(_px_one(u / .45)) * 24
        s.box(math.floor(u * 60) % 2 if u < .14 else 0, oy + 1, _FA_WIDE, 4, lambda x, y: (20, 24, 22) if abs(x - at) < far and who(x, y) != who(x + 1, y) else _fa_bar(x, y, p))
        return
    v = u - .7
    mid = [((cuts[i - 1][0] if i else 0) + (cuts[i][0] if i < 5 else _FA_WIDE)) / 2 for i in range(6)]

    def piece(x, y):
        x -= 1
        for i in range(6):
            w = max(0, v - i % 3 * .05)
            fall = min(1, 11 * w * w)
            a, dx, dy = tip[i] * fall, x - mid[i] - slide[i] * fall, y - 3 - low[i] * fall
            bx, by = dx * math.cos(a) + dy * math.sin(a) + mid[i], dy * math.cos(a) - dx * math.sin(a) + 2
            if who(bx, by) != i or who(bx + 1, by) != i:
                continue
            c = _fa_bar(bx, by, p)
            if c:
                return (*_px_mix(c, _FA_BLACK, fall * .14), c[3])
        return None
    s.box(-1, oy, _FA_WIDE + 2, 8, piece)
    for i in range(8):
        y = 2 - (6 + _up_rnd(i + 5) * 9) * v + 32 * v * v
        if -1 < y < 7:
            s.px(at + (_up_rnd(i) - .5) * 26 * v, oy + y, _px_mix(_FA_GREEN, _FA_WHITE, .6), _px_one(1.6 - v * 2.4))
    if v < .1:
        s.box(0, oy + 1, _FA_WIDE, 4, lambda x, y: (*_FA_WHITE, .4 * (1 - v / .1)))


def _fa_fuse(s, oy, u, p):
    end, run, one, mix = math.ceil(p * _FA_WIDE), .75, _px_one, _px_mix
    x0, dead = one(u / run) * end, u >= run

    def ink(x, y):
        c = _fa_bar(x, y, p)
        if x >= end:
            return (*mix(c, _FA_BLACK, .3 * one((u - run) * 4)), c[3]) if dead else c
        hot = one(1 - (x0 - x) / 3)
        return (*mix((92, 84, 84) if y < 1 else (68, 62, 62), _FA_RED, one(1 - (u - run) * 2.2) * hot if dead else hot), c[3]) if x < x0 else c
    s.box(0, oy + 1, _FA_WIDE, 4, ink)
    if not dead:
        def spark(x, y):
            r = math.hypot(x - 2.5, y - 3)
            return (*mix(_FA_WHITE, _FA_YELLOW, one(r / 2)), one(1.5 - r / 2)) if r < 2.7 else None
        s.box(_tc_near(x0) - 2, oy, 5, 6, spark)
        for i in range(6):
            v = (u * 4.2 + i / 6) % 1
            a = _up_rnd(i + math.floor(u * 4.2 + i / 6) * 9) * 3.1 + 1.6
            s.px(x0 + math.cos(a) * v * 5, oy + 3 - math.sin(a) * v * 4 + v * v * 3, _FA_YELLOW, 1 - v)
        return
    v = (u - run) / .35
    if v < 1:
        def blast(x, y):
            r, k = math.hypot(x - 6.5, (y - 4) * 1.2), 1.5 + v * 5
            return (*mix(_FA_WHITE, _FA_ORANGE, one(r / k + v * .4)), (1 - v) * 1.2) if r < k else None
        s.box(_tc_near(end) - 6, oy - 1, 13, 9, blast)
    _fa_smoke(s, _tc_near(end) - 1, oy + 1, u, one((u - run - .2) * 2) * 1.6)
    if u > run + .6 and (u * 2.3) % 1 < .16:
        s.px(_tc_near(end) - 1 + math.floor(u * 2.3) % 3, oy + 1, _FA_YELLOW, .9)


def _fa_melt(s, oy, u, p):
    one, mix, end = _px_one, _px_mix, p * _FA_WIDE
    heat, go = _px_ease(one(u / .6)), one((u - .35) / 1.9)
    for x in range(_FA_WIDE):
        lit = x + .5 < end
        wet = .35 + .65 * abs(math.sin(x * 1.05 + .6)) if lit else .12
        top, low = 1 + _px_ease(go) * wet * 2.7, 5 + go ** 1.3 * (3 if lit and x % 4 == 1 else wet * 1.2)
        ink = mix(_FA_GREEN, mix((255, 70, 40), _FA_ORANGE, .5 + .5 * math.sin(x * .8 + u * 3)), heat) if lit else _FA_GREEN
        for y in range(8):
            cover = one(min(y + 1, low) - max(y, top))
            if cover <= 0:
                continue
            c = _fa_bar(x + .5, min(3.5, max(.5, (y + .5 - top) / max(1, low - top) * 4)), p, ink)
            s.px(x, oy + y, mix(c, _FA_YELLOW, heat * one((y - top) / 9)) if lit else c, cover * (1 if 1 < y < 4 else c[3]))
    for i in range(4):
        x, v = 1 + 4 * ((i * 3 + 1) % max(1, math.floor(end / 4))), u * .9 + i * .27 - 1.1
        if v > 0 and v % 1 < .5:
            s.px(x, oy + 5 + v % 1 * 6, _FA_ORANGE, .95 * _fa_clear(u))


def _fa_snap(s, oy, u, p):
    at, v, mix = 13, u - .75, _px_mix
    if v < 0:
        bend = (u / .75) ** 1.6
        for x in range(_FA_WIDE):
            w = x + .5
            k = 1 - ((w - at) / (at if w < at else _FA_WIDE - at)) ** 2
            up = 1 + 1.4 - bend * 2.4 * k - 1.4 * (1 - bend) + (math.sin(u * 90) * .12 if bend > .6 else 0)
            for y in range(-1, 8):
                c = _px_one(min(y + 1, up + 4) - max(y, up))
                if c > 0:
                    q = _fa_bar(w, min(3.5, max(.5, y + .5 - up)), p)
                    s.px(x, oy + y, mix(q, _FA_WHITE, bend * .5 * k * k), c * q[3])
        return
    a, low = .3 * (1 - math.exp(-v * 7) * math.cos(v * 16)), min(1, v * 6)

    def half(x, y):
        x, y = x - 1, y - 1
        for left in (True, False):
            px, th = 0 if left else _FA_WIDE, a if left else -a
            dx, dy = x - px, y - 3 - low * .4
            bx, by = dx * math.cos(th) + dy * math.sin(th) + px, dy * math.cos(th) - dx * math.sin(th) + 2
            tooth = at + (.8 if math.floor(by * 1.3) % 2 else -.7)
            if bx < tooth - .3 if left else bx > tooth + .5:
                c = _fa_bar(bx, by, p)
                if c:
                    return (*mix(c, _FA_WHITE, .45), c[3]) if abs(bx - tooth) < 1.3 else c
        return None
    s.box(-1, oy - 1, _FA_WIDE + 2, 9, half)
    for i in range(7):
        y = 2 + (-10 - _up_rnd(i + 5) * 12) * v + 30 * v * v
        if -1 < y < 7:
            s.px(at + (_up_rnd(i) - .5) * 22 * v, oy + y, mix(_FA_GREEN, _FA_WHITE, .5), _px_one(1.6 - v * 2))


def _fa_sink(s, oy, u, p):
    one, ease = _px_one, _px_ease
    rise, tilt, down = ease(one(u / .5)), .2 * ease(one((u - .3) / .8)), one((u - .4) / 2) ** 1.7 * 7.5

    def top(x):
        return 8 - rise * 4.2 + math.sin(x * .55 + u * 4) * .45 * rise * _fa_clear(u)

    def ink(x, y):
        x, y = x - 1, y - 1
        dx, dy = x - 9, y - 3 - down
        return _fa_bar(dx * math.cos(tilt) + dy * math.sin(tilt) + 9, dy * math.cos(tilt) - dx * math.sin(tilt) + 2, p) if y < 8 else None
    s.box(-1, oy - 1, _FA_WIDE + 3, 9, ink)
    for x in range(_FA_WIDE):
        w = top(x)
        for y in range(8):
            c, foam = one(y + 1 - w), y < w + .5
            if c > 0 and u > 0:
                s.px(x, oy + y, (150, 214, 255) if foam else _px_mix((40, 128, 235), (16, 62, 140), one((y - w) / 4)), c * (.95 if foam else .74))
    for i in range(6):
        v = u * 1.1 - .9 - i * .33
        if 0 < v < 1.1:
            y = 8 - v * 4.2
            if y > top(6 + i * 2.4) + .3:
                s.px(5 + i * 7 % 13 + math.sin(v * 9) * .6, oy + y, (214, 240, 255), .9 * _fa_clear(u))


def _fa_burn(s, oy, u, p):
    one, mix, end = _px_one, _px_mix, math.ceil(p * _FA_WIDE)
    front, out = end - one(u / 2.1) * (end + 1), one((u - 2.1) / .3)

    def ink(x, y):
        c = _fa_bar(x, y, p)
        if x >= end:
            return (*mix(c, _FA_BLACK, .2 * out), c[3])
        if x < front:
            return (*mix(c, _FA_ORANGE, one(1 - (front - x) / 4) * .7), c[3])
        thin = 1.9 * one((x - front) / 7) * (.6 + .4 * _up_rnd(math.floor(x)))
        if y < thin or y > 4 - thin * .3:
            return None
        return mix((84, 80, 80), _FA_ORANGE, one(one(1 - (x - front) / 3.5) * (1 - out) + one(math.sin(x * 2.7 + u * 5) - .72) * 1.6 * one(1.6 - out * 1.2)))
    s.box(0, oy + 1, _FA_WIDE, 4, ink)
    if out < 1:
        def flame(x, y):
            d, h = x - 3.5, (7 - y) / ((6.4 + math.sin(u * 23) * .9 + math.sin(u * 37) * .6) * (1 - out))
            w, lean = 2.7 * math.sqrt(max(0, 1 - h)) * (.55 + .7 * min(1, h * 2.2)), math.sin(u * 15 + h * 2) * h * .8
            if h < 0 or h > 1 or abs(d - lean) > w:
                return None
            k = (abs(d - lean) / w * .6 if w else 0) + h * .7
            return mix(_FA_WHITE, _FA_YELLOW, k * 2.6) if k < .38 else mix(_FA_YELLOW, (255, 84, 24), one((k - .38) * 1.7))
        s.box(_tc_near(front) - 3, oy - 1, 7, 8, flame)
    _fa_smoke(s, _tc_near(max(1, front)) + 1, oy + 1, u, one((u - 2.1) * 2), 3)


_FA_DRAW = {'crack': (_fa_crack, 'Building', 'Build broke', .9, .75), 'fuse': (_fa_fuse, 'Starting', 'Crashed', 1.6, .625), 'melt': (_fa_melt, 'Training', 'GPU too hot', 2.3, .875),
            'snap': (_fa_snap, 'Connecting', 'No internet', 3, .75), 'sink': (_fa_sink, 'Saving', 'Disk full', 3.6, .917), 'burn': (_fa_burn, 'Waiting', 'Timed out', 4.1, .792)}
FAILS = list(_FA_DRAW)


def _fa_put(s, row, kind, t, p, text=None, said=None, end=None, ok=False):
    draw, a, b = _FA_DRAW[kind][:3]
    text, said, u, x = text or a, said or b, t - end if end is not None and t >= end else -1, _FA_WIDE + 6
    if u >= 0 and not ok:
        draw(s, row * 2, _fa_rest(u), p)
        at, w = '{}%'.format(math.floor(p * 100)), said[:15]
        s.say(x, row + 1, '✘', _FA_RED)
        s.say(x + 2, row + 1, w)
        if len(w) + len(at) < 15:  # and how far it got
            s.say(x + 3 + len(w), row + 1, at, (150, 150, 150))
        return
    p, glint = 1 if u >= 0 else p, (t * 26) % 60

    def ink(a, b):
        c = _fa_bar(a, b, p)
        return (*_px_mix(c, _FA_WHITE, _px_one(1 - abs(a - glint + b * .6) / 3) * .35), c[3]) if a < p * _FA_WIDE else c
    s.box(0, row * 2 + 1, _FA_WIDE, 4, ink)
    if u >= 0:
        s.say(x, row + 1, '✔', _FA_GREEN)
        s.say(x + 2, row + 1, text[:15])
        return
    s.say(x, row + 1, text[:12])
    s.say(x + len(text[:12]) + 1, row + 1, '{}%'.format(math.floor(p * 100)), (150, 150, 150))


def fail_lines(kind, t, p, text=None, said=None, end=None, ok=False, bg=(40, 40, 40), color=True):
    """One error state: 4 lines, 47 wide. kind is one of FAILS, t is seconds, p is 0 to 1, and end is when it failed."""
    s = _Sheet(47, 4)
    _fa_put(s, 0, kind, t, p, text, said, end, ok)
    return s.lines(bg, color)


def fail_all(t, tall=True, bg=(40, 40, 40), color=True):
    """All six, one under the other, t seconds in. Each stops at its own percent. 29 lines, or 23 if tall is False."""
    def draw(s, row, k, i):
        when, stop = _FA_DRAW[k][3:]
        _fa_put(s, row, k, t, stop * (1 - (1 - _px_one((t + 1.2) / (when + 1.2))) ** 1.5), None, None, when)
    return _sheet_stack(FAILS, tall, draw).lines(bg, color)


def _fail_main(args):
    kind, cmd = args[0] if args else None, args[1:]
    if kind in ('--help', '-h'):
        print('Six error states: {}.\n\n  cli-kit fail                    all six\n  cli-kit fail melt npm test      runs it. The bar follows the percent it prints, and if the command fails, it melts'.format(', '.join(FAILS)))
        return 0
    if not kind:
        tall = _tc_size()[1] > _SHEET_TALL
        return _sheet_run('fail', [], _SHEET_TALL if tall else 23, 47, 0, 8.2, lambda t, p, end, ok, bg, color: fail_all(t, tall, bg, color))
    if kind not in _FA_DRAW:
        print('No error state called "{}". Try one of these: {}'.format(kind, ', '.join(FAILS)), file=sys.stderr)
        return 1
    if not cmd:
        return _sheet_run('fail', [], 4, 47, 0, 6, lambda t, p, end, ok, bg, color: fail_lines(kind, t, .8 * _px_one(t / 2), None, None, 2, False, bg, color))
    return _sheet_run('fail', cmd, 4, 47, 2.8, None, lambda t, p, end, ok, bg, color: fail_lines(kind, t, p, ' '.join(cmd), 'It failed', end, ok, bg, color))

# win: six ways to finish. Each one is a progress bar until the job is done, and then it pays off

_WN_GOLD, _WN_RED, _WN_GRAY, _WN_SKIN, _WN_BLUE, _WN_GREEN = (255, 206, 66), (255, 34, 46), (96, 100, 112), (255, 214, 170), (84, 170, 255), (90, 232, 130)
_WN_PARTY = [_WN_GOLD, (255, 84, 96), (84, 214, 255), _WN_GREEN, (255, 255, 255)]
_WN_SEVEN = ['1111111', '1111111', '0000111', '0001110', '0011100', '0011100', '0011000', '0011000']
_WN_FRUIT = [['0011100', '0111110', '1111111', '1111111', '1111111', '0111110', '0011100', '0001000'], ['0001000', '0011100', '0111110', '1111111', '1111111', '0111110', '0011100', '0001000'], ['1111111', '1000001', '1011101', '1011101', '1011101', '1011101', '1000001', '1111111']]


# each one gives the color of a dot, from the middle: x is -30 to 30, y is -8 to 8. A fourth number says which color wins in a character
def _wn_bullseye(t, p, u):
    # the arrow is the bar, and it never misses
    sin, exp, hyp, one, floor, rnd, pi = math.sin, math.exp, math.hypot, _px_one, math.floor, _el_rnd, math.pi
    cx, hit = 20, u >= 0
    shake = 1.5 * sin(u * 62) * exp(-u * 6) if hit else 0
    tip = -16 + (cx + 15.4) * p
    wob = 2.2 * sin(u * 48) * exp(-u * 4.5) if hit else .9 * sin(t * 21) * (1 - p * .5)

    def pic(x, y):
        X = x - cx - shake * .4
        d, k = hyp(X * 1.25, y), one((tip - x) / 14)
        ay = wob * k * k + 1.2 * sin(p * pi) * -1
        off = abs(y - ay)
        if tip - 14 < x < tip + .6:
            if off < .62:
                return ((214, 220, 232) if x > tip - 2.4 else (214, 158, 92)) + (6,)
            if x < tip - 9.6 and abs(off - (tip - 9.2 - x) * .42) < .8 and off < 2.6:
                return 255, 84, 96, 5
            if not hit and x > tip - 2.6 and off < (tip + .6 - x) * .55:
                return 214, 220, 232, 6
        if d < 1.7:
            return _WN_GOLD + (4,)
        if 3.1 < d < 4.9 or 6.3 < d < 8:
            return (250, 250, 252, 3) if d < 5 else (255, 60, 72, 2)
        if hit and u < .5 and abs(hyp(X * 1.05, y * 1.5) - 8 - u * 34) < 1 and (math.atan2(y, X) / pi * 8) % 1 < .5:
            return _WN_GOLD + (1,)
        if not hit and tip - 30 < x < tip - 15 and abs(off - 2) < .5 and rnd(floor(x * .5 + t * 22), floor(y)) > .55:
            return _WN_GRAY + (0,)
        return (150, 110, 70, 0) if y > 7 and cx - 6 < x < cx + 6 and abs(abs(X) - 4) < .8 else None
    return pic


def _wn_champagne(t, p, u):
    # it shakes harder and harder, and then the cork goes
    sin, one, floor, rnd = math.sin, _px_one, math.floor, _el_rnd
    pop, neck = u >= 0, -4.5
    j = -1.8 * math.exp(-u * 9) if pop else (rnd(floor(t * 26), 1) - .5) * 3 * p ** 1.5
    jy = 0 if pop else (rnd(floor(t * 26), 2) - .5) * 2.2 * p ** 1.5
    cork, cy = neck + 1 + (150 * u if pop else 0), -1.5 * u if pop else 0
    spray = one(u / .16) * (1 - .5 * one((u - .45) / 1.1)) if pop else 0
    c, s = (math.cos(u * 26), sin(u * 26)) if pop else (1, 0)

    def pic(x, y):
        X, Y = x - j, y - jy
        h = 5.2 if X < -14 else 5.2 - 3.1 * _ease((X + 14) / 5) if X < -9 else 2.1
        if -29.5 < X < neck and abs(Y) < h:
            if X > -9.5:
                return _WN_GOLD + (4,)
            if -26 < X < -16.5:
                return (186, 146, 60, 5) if abs(Y) < 2.2 and -24 < X < -18.5 else (244, 236, 214, 4)
            return (214, 255, 170, 4) if rnd(floor(X * 1.1), floor(Y + t * 10)) > 1.02 - .4 * p else (32, 128, 74, 4)
        kx, ky = x - cork - (0 if pop else j), y - cy - (0 if pop else jy)
        qx, qy = kx * c + ky * s, ky * c - kx * s
        if -1 < qx < 3 and abs(qy) < (2.7 if qx > .8 else 1.9):
            return 222, 172, 112, 6
        if spray and x > neck:
            far = (x - neck) / 34
            w, fall = 1.4 + 6.4 * math.sqrt(one(far)) * spray + 1.6 * sin(x * .4 - t * 16), 4 * far * far * (1.3 - spray)
            if far < spray * 1.02 and abs(y - fall) < w and rnd(floor(x * .8 - t * 34), floor(y)) < (.98 - .62 * far) * math.sqrt(spray):
                return _px_mix((255, 255, 255), (255, 214, 92), one(far * 1.3)) + (3,)
        if not pop and p > .55 and neck + 3 < x < neck + 7 and abs(abs(y) - (x - neck - 1) * .7) < .7 and floor(t * 9) % 2:
            return _WN_GOLD + (1,)
        return None
    return pic


def _wn_finish(t, p, u):
    # someone runs the whole bar, and breaks the tape
    sin, cos, hyp, floor, rnd, seg, white = math.sin, math.cos, math.hypot, math.floor, _el_rnd, _gl_seg, (235, 238, 245, 4)
    line, run = 17, u < 0
    x0 = -25 + (line - 2 + 25) * p if run else line - 2 + 6 * (1 - math.exp(-u * 3))
    slow, f, arms = (1, t * 11, 0) if run else (0, 0, _ease(_px_one(u / .22)))
    hop = abs(sin(f)) * 1.1 if run else 1.6 * abs(sin(u * 8)) * _px_one(1.5 - u)
    hy, lean = -3.6 - hop, slow * .22

    def leg(a):
        if run:
            return 1.6 * sin(a), hy + 6.8, 4 * sin(a) - 1.8 * max(0, -cos(a)), 6.9 - 3 * max(0, cos(a))
        side = 1 if a > 1 else -1
        return 1.4 * side, hy + 6.8, 1.8 * side, 6.9 - hop
    legs = leg(f), leg(f + math.pi)
    bits = [] if run else [(rnd(i, 7) * 60 - 30 + sin(u * 5 + i), -9 + (u * (6 + 6 * rnd(i, 8)) + rnd(i, 9) * 5) % 16.5, _WN_PARTY[i % 5] + (0,)) for i in range(26)]

    def pic(x, y):
        X = x - x0
        cx = X - (3 - y) * lean * .5
        if hyp(cx - .4 * slow, y - hy + 1) < 1.75:
            return _WN_SKIN + (6,)
        if seg(cx, y, 0, hy + 1.4, 0, hy + 5.4) < 1.35:
            return 64, 168, 255, 5
        for a, b, c, d in legs:
            if seg(X, y, 0, hy + 5.4, a, b) < .8 or seg(X, y, a, b, c, d) < .8:
                return white
        if arms:
            if seg(cx, y, 0, hy + 1.8, -4.6, hy - 2.2) < .62 or seg(cx, y, 0, hy + 1.8, 4.6, hy - 2.2) < .62:
                return _WN_SKIN + (5,)
        elif seg(cx, y, 0, hy + 2, 2.6 * sin(f + math.pi) + .6, hy + 4) < .75 or seg(cx, y, 0, hy + 2, 2.6 * sin(f) + .6, hy + 4) < .75:
            return _WN_SKIN + (5,)
        if not run:
            q = _px_one(u / .5)
            for s in (-1, 1):
                if line - 1 < x < line + 13 * q and abs(X) > 2.6 and abs(y - s * (2.2 + 1.6 * sin((x - line) * .5 - t * 9) * q) + 1) < .7 and u < 9:
                    return _WN_RED + (2,)
        if y > 7:
            if line - 2 < x < line + 2:
                return (255, 255, 255, 1) if floor(x) % 2 else None
            return _WN_GREEN + (1,) if x < x0 else (78, 82, 94, 1)
        if abs(x - line) < 1.6 if run else line - 1.6 < x < line + 1.6 and y < -8:
            return (255, 255, 255, 1) if (floor((x - line + 1.6) / 1.6) + floor(y / 2)) % 2 else None
        for a, b, c in bits:
            if abs(x - a) < .6 and abs(y - b) < .8 and b < u * 14 - 7:
                return c
        return None
    return pic


def _wn_jackpot(t, p, u):
    # each reel stops at a third of the way
    floor, rnd, won = math.floor, _el_rnd, u >= 0
    blink = won and u < 1.1 and floor(u * 5.6) % 2
    reel = [None if p >= s and not (i == 2 and not won) else t * (30 - i * 3) for i, s in enumerate((.36, .7, 1))]
    coins = [(10 if i % 2 else -10, -8 + (u * 17 + rnd(i, 4) * 17) % 17) for i in range(12)] if won else []

    def pic(x, y):
        for i in range(3):
            X = x + 20 - i * 20
            if abs(X) > 8.6:
                continue
            if abs(X) > 7.6 or abs(y) > 7:
                if abs(X) > 7.6 and abs(y) > 7:
                    return None
                return ((255, 255, 255) if blink else _WN_GOLD if won or reel[i] is None else _WN_GRAY) + (1,)
            gx = floor(X + 3.5)
            if gx < 0 or gx > 6:
                return None
            if reel[i] is None:
                gy = floor(y + 4)
                return ((255, 255, 255, 3) if blink else (255, 60, 72, 3)) if 0 <= gy < 8 and _WN_SEVEN[gy][gx] == '1' else None
            r = y + 6 + reel[i]
            gy, k = floor(r % 12 - 2), (floor(r / 12) * 2 + i) % 4
            if gy < 0 or gy > 7 or (_WN_SEVEN if k == 3 else _WN_FRUIT[k])[gy][gx] != '1':
                return None
            return tuple(v * .8 for v in ((255, 60, 72) if k == 3 else _WN_PARTY[k + 1])) + (2,)
        for a, b in coins:
            if abs(x - a) < 1.1 and abs(y - b) < .9:
                return _WN_GOLD + (4,)
        return None
    return pic


def _wn_summit(t, p, u):
    # up the mountain, and the flag goes in at the top
    sin, hyp, floor, one, seg, top, up = math.sin, math.hypot, math.floor, _px_one, _gl_seg, 10, u < 0

    def ground(x):
        if x < top:
            return -4.4 + 11.6 * ((top - x) / 40) ** .8 + 1.1 * sin(x * .55) * one((top - x) / 7)
        return -4.4 + (x - top) * .62 + .9 * sin(x * .8) * one((x - top) / 4)
    px = -29 + (top + 29) * p
    py, wave, peak, here, st = ground(px) - 1.6, 0 if up else one(u / .2), ground(top), ground(top - 3), sin(t * 12)
    c1, c2 = (t * 1.4 + 22) % 74 - 37, (t * 1.4 + 26) % 74 - 37

    def pic(x, y):
        g = ground(x)
        d = y - g
        if not up:
            if abs(x - top) < .6 and -8 < y < peak:
                return 230, 234, 242, 5
            fx = x - top - .6
            if 0 < fx < 10 * wave and abs(y + 5.6 - sin(fx * .7 - t * 8) * one(fx / 5)) < 2.2:
                return _WN_RED + (6,)
            if hyp(x - top + 3, y - here + 2.9) < 1.3:
                return 255, 190, 90, 6
            if seg(x, y, top - 3, here - 1.6, top - 3, here) < 1 or seg(x, y, top - 2.6, here - 1.4, top - .4, peak - 3) < .6:
                return _WN_BLUE + (5,)
        else:
            if hyp(x - px, y - py + 2.2) < 1.3:
                return 255, 190, 90, 6
            if seg(x, y, px, py - .7, px, py + .8) < 1:
                return _WN_BLUE + (5,)
            if seg(x, y, px + 1, py - .6, px + 2.6, py + 1.6 + st * .5) < .45:
                return 200, 204, 214, 5
        if d > 0:
            if d < 1.05 and x < px and up:
                return _WN_GREEN + (4,)
            if g < -.6 + 1.2 * sin(x * .9) and d < 3.2 - (g + 4.4) * .7:
                return 246, 250, 255, 2
            return _px_mix((64, 72, 92), (104, 116, 142), _el_rnd(floor(x * .7 + d * .5), floor(d * .5)) * (.9 if x < top else .35)) + (1,)
        return (150, 158, 174, 0) if hyp((x - c1) / 3.2, y + 5.4) < 1 or hyp((x - c2) / 3.4, y + 4.7) < 1 else None
    return pic


def _wn_fireworks(t, p, u):
    # the fuse burns along the line, and then it all goes up
    sin, hyp, floor, rnd, party = math.sin, math.hypot, math.floor, _el_rnd, _WN_PARTY
    end, fx = 24, -29 + 53 * p
    fy = 5.4 + .9 * sin(fx * .32)
    up = []
    for bx, by, at, c in ((-18, -1, 0, 0), (2, -2.4, .16, 1), (20, -.6, .32, 2), (-7, 1.6, .62, 3), (12, 1, .8, 0)):
        if u >= at:
            q = (u - at) % (1.5 + at * .3)
            up.append((bx, by, q, 11.5 * (1 - math.exp(-q * 5)), _px_mix(party[c], (255, 255, 255), _px_one(.5 - q)) + (4,)))

    def pic(x, y):
        if u < 0:
            w, d = 5.4 + .9 * sin(x * .32), hyp(x - fx, y - fy)
            if d < 1.4:
                return 255, 255, 255, 6
            if d < 5.6 and rnd(floor(x + 40 + t * 31), floor(y + t * 17)) > .55 + d * .07:
                return _px_mix(_WN_GOLD, (255, 92, 30), d / 6) + (5,)
            if abs(y - w) < .75:
                if fx < x < end:
                    return 196, 160, 112, 2
                if x < fx:
                    return 70, 66, 64, 1
            for i in range(3):
                X, top = abs(x - 21.6 - i * 3.6), -3.4 + i * 1.1
                if X < 1.35 and top < y < 6.6:
                    return party[i] + (3,)
                if -6.2 + i * 1.1 < y <= top and X < (y + 6.6 - i * 1.1) * .55:
                    return 240, 242, 248, 3
            return None
        for bx, by, q, R, ink in up:
            d = hyp((x - bx) * .82, y - by - 1.6 * q * q)
            if q < .09 and d < 3.4:
                return 255, 255, 255, 6
            if R - 2.8 - 2 * (1 - q) < d < R and q < 1.15 and abs((math.atan2(y - by, x - bx) / (2 * math.pi) * 12 + bx * .13) % 1 - .5) * d * .52 < .62 and (q < .6 or rnd(floor(x * 2 + t * 13), floor(y)) > (q - .6) * 1.7):
                return ink
        return None
    return pic


_WN_KINDS = {'bullseye': (_wn_bullseye, 'Bullseye'), 'champagne': (_wn_champagne, 'Champagne'), 'finish': (_wn_finish, 'Finish line'), 'jackpot': (_wn_jackpot, 'Jackpot'), 'summit': (_wn_summit, 'Summit'), 'fireworks': (_wn_fireworks, 'Fireworks')}
WINS = list(_WN_KINDS)


def _stack_lines(rows, bg=(40, 40, 40), color=True):
    """Small pictures made of dots, one under the other, with a name and a word beside each. A row is (pic, name, note, ink)."""
    g = _Sheet(47, len(rows) * 5 - 1)
    for i, (pic, name, note, ink) in enumerate(rows):
        for y in range(16):
            for x in range(60):
                c = pic(x - 29.5, y - 7.5)
                if c:
                    g.dot(x, i * 20 + y, c, c[3])
        g.say(32, i * 5 + 1, name, (255, 255, 255))
        g.say(32, i * 5 + 2, note, ink)
    return g.lines(bg, color)


def _wn_row(kind, t, p=0, end=None, ok=True, known=True):
    if kind not in _WN_KINDS:
        raise ValueError('No finish called "{}". Try: {}'.format(kind, ', '.join(WINS)))
    fn, name = _WN_KINDS[kind]
    over = end is not None and t >= end
    u = t - end if over and ok else -1
    pic = fn(end if over and not ok else t, 1 if u >= 0 else min(p, .995), u)
    if over:
        return (pic, name, '✔ done', _GL_GREEN) if ok else (pic, name, '✖ failed', _GL_RED)
    return pic, name, '{}%'.format(math.floor(p * 100 + 1e-6)) if known else 'working', (150, 150, 150)


def win_lines(kind, t, p=0, end=None, ok=True, bg=(40, 40, 40), color=True):
    """One success state at t seconds: four lines, 47 wide. p is 0 to 1, end is when the job was done, and ok is False if it failed."""
    return _stack_lines([_wn_row(kind, t, p, end, ok)], bg, color)


def win_all(t, bg=(40, 40, 40), color=True):
    """All six success states, 29 lines."""
    return _stack_lines([_wn_row(k, t, _px_one(.08 + t / 4.6), 4.23) for k in WINS], bg, color)


def _win_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('Six ways to finish. Each one is a progress bar, and it only pays off if the job worked.\n\n  cli-kit win                        all six\n  cli-kit win champagne npm test     one, around a command\n\nPieces: ' + ', '.join(WINS))
        return 0
    one = args[0] if args and args[0] in _WN_KINDS else None
    cmd = args[1:] if one else args
    show = [one or WINS[0]] if one or cmd else WINS
    if _tc_size()[1] <= len(show) * 5:
        show = show[:4]
    seen, st = {}, dict(known=False)

    def draw(t, p, end, ok, bg, color):
        if cmd:
            st['known'] = st['known'] or _sheet_percent(re.sub(r'\x1b\[[0-9;?]*[ -/]*[@-~]', '', seen.get('text', '')[-4000:])) is not None
            known = st['known']
        else:
            t, ok, known = t % 7.6, True, True
            p, end = min(1, .06 + t / 5.4), 5.4 * .94 if t >= 5.4 * .94 else None
        return _stack_lines([_wn_row(k, t, 1 if end is not None and ok else p, end, ok, known) for k in show], bg, color)
    return _sheet_run('win', cmd, len(show) * 5 - 1, 47, 1.8, math.inf, draw, True, seen)


# space: six loaders from space. Each one is a real progress bar

_SP_GOLD, _SP_HOT, _SP_WHITE = (255, 206, 84), (255, 140, 40), (255, 255, 255)


def _sp_mix(a, b, p, z=None):
    c = a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p
    return c if z is None else c + (z,)


def _sp_sky(seed, t, n=15):
    # a few stars behind each one. They twinkle, but stay where they are
    floor, rnd, stars = math.floor, _el_rnd, {}
    for i in range(n):
        k = .3 + .7 * rnd(i + seed * 40, floor(t * 1.6 + rnd(i, seed) * 6))
        stars[floor(rnd(i, seed) * 60), floor(rnd(i, seed + 9) * 16)] = (150 * k + 30, 156 * k + 30, 176 * k + 30, -1)
    return lambda x, y: stars.get((floor(x + 30), floor(y + 8)))


# each one gives the color of a dot, from the middle: x is -30 to 30, y is -8 to 8. A fourth number says which color wins in a character
def _sp_moon(t, p, u):
    # it goes from new to full on its way across
    hyp, floor = math.hypot, math.floor
    cx, cy, R, back = -21 + 42 * _ease(p), 2.6 * (2 * _ease(p) - 1) ** 2 - .6, 7.1, _sp_sky(1, t)
    dents = [(-2.4, -2, 1.7), (2.2, 1.4, 2.1), (-1, 3.4, 1.3), (3.4, -3, 1.2), (-4.2, 1.4, 1.1)]
    glow = 0 if u < 0 else _px_one(u / .3)

    def pic(x, y):
        X, Y = x - cx, y - cy
        d = hyp(X, Y)
        if d < R:
            if X / R <= math.cos(math.pi * p) * math.sqrt(1 - (Y / R) ** 2) - .001:
                return 66, 70, 84, 2
            return (158, 152, 138, 3) if any(hyp(X - a, Y - b) < r for a, b, r in dents) else (250, 246, 226, 3)
        if glow and R + 1.2 < d < R + 2.4 and floor(math.atan2(Y, X) * 6 + t * 3) % 2:
            return 250, 240, 190, 1
        return back(x, y)
    return pic


def _sp_eclipse(t, p, u):
    # the moon slides over the sun, and at the end only the light around it is left
    hyp, floor, sin, pi = math.hypot, math.floor, math.sin, math.pi
    R, mx, full, back = 6.4, -15.4 * (1 - p), _px_one((p - .9) / .1), _sp_sky(2, t)
    flash = 0 if u < 0 else _px_one(1 - u / .35)
    w = 1.2 + .5 * sin(t * 4)

    def pic(x, y):
        d, md, a = hyp(x, y), hyp(x - mx, y), math.atan2(y, x)
        m = md < R + .25
        if d < R:
            if m:
                return (84, 74, 62, 4) if md > R - .8 and full < 1 else None
            return _sp_mix((255, 170, 40), (255, 236, 150), _px_one(1.2 - d / R), 3)
        if m and x < 0 and d > R + .3 and full < .5:
            return (96, 96, 108, 2) if md > R - .75 else None
        if full > 0:
            e = hyp(x / 3.6, y / 1.15)
            ray = 5.4 + 3.4 * full * (.45 + .55 * abs(sin(a * 5 + .5 * sin(t * 1.3)))) + flash * 2
            if d < R + 1.3:
                return 255, 255, 255, 5
            if e < ray and _el_rnd(floor(a * 26), floor(d * .8 - t * 7)) > .18 + .5 * (e / ray):
                return _sp_mix((255, 246, 222), _SP_HOT, _px_one((d - R) / 15), 2)
        elif R + 1.4 < d < R + 3.4 + w and (a / (2 * pi) * 14 + t * .5) % 1 < .28:
            return _SP_GOLD + (1,)
        return back(x, y)
    return pic


def _sp_saturn(t, p, u):
    # the rings are drawn, one turn from start to end
    hyp, floor, pi = math.hypot, math.floor, math.pi
    R, ct, st, back, shine = 5.6, math.cos(-.2), math.sin(-.2), _sp_sky(3, t), 0 if u < 0 else 1 - _px_one(u / .5)

    def pic(x, y):
        X, Y = x * ct + y * st, -x * st + y * ct
        d, ry = hyp(X, Y), Y / .27
        r, a, front = hyp(X, ry), ((math.atan2(ry, X) + pi) % (2 * pi)) / (2 * pi), Y > 0
        if 8.6 < r < 25 and not 16.6 < r < 18.2 and a < p and (front or d > R):
            spin = _el_rnd(floor(a * 90 + t * (26 / math.sqrt(r)) * 1.6), floor(r * .8))
            c = _sp_mix((226, 186, 116), (255, 232, 180), spin) if r < 16.6 else _sp_mix((150, 128, 104), (196, 172, 140), spin)
            return _sp_mix(c, _SP_WHITE, .9 if abs(a - p) < .02 and u < 0 else shine * .7, 4 if front else 2)
        if d < R:
            b, sh = floor((Y + .5 * math.sin(X * .5 + t * 2)) * .8 + 9) % 3, .62 + .38 * _px_one((3 - X) / 7 + .2)
            return tuple(v * sh for v in ((232, 150, 74), (250, 190, 112), (214, 124, 60))[b]) + (3,)
        return back(x, y)
    return pic


def _sp_blackhole(t, p, u):
    # it pulls the light in, and gets brighter the more it eats
    hyp, floor, rnd = math.hypot, math.floor, _el_rnd
    far, back, beam = 9 + 20 * p, _sp_sky(4, t, 22), 0 if u < 0 else 1 - _px_one((u - .1) / .7)
    falling = []
    if u < 0:
        for i in range(7):
            s = (t * .42 + i / 7) % 1
            R, b = 30 * (1 - s ** 2) + 5, i * 2.4 + s * s * 5
            falling.append((R * math.cos(b), R * .26 * math.sin(b)))

    def pic(x, y):
        d, ry, over = hyp(x, y), y / .17, hyp(x / 1.02, (y + .2) / 1.02)
        r, a = hyp(x, ry), math.atan2(ry, x)
        if 5 < r < far and (y > .9 or d > 4.6) and abs(y) < 4.2:
            if rnd(floor(a * 5 + t * 34 / (2 + r * .32)), floor(r * .55)) > .12 + .42 * (r / far) ** 2:
                return _sp_mix((255, 250, 226), _SP_HOT if r < far * .55 else (214, 62, 24), _px_one((r - 6) / (far - 6) * 1.25), 6)
        if 4.6 < over < 6.7 and y < .6:
            return _sp_mix((255, 236, 190), _SP_HOT, _px_one((over - 4.6) / 2.1) * (.6 + .4 * rnd(floor(a * 8 + t * 14), 3)), 4)
        if d < 4.3:
            return None
        if 4.6 < over < 5.5:
            return 220, 96, 34, 3
        if beam and abs(x) < .3 + beam * .8 and abs(y) > 5.6:
            return 190, 226, 255, 5
        q = back(x, y)
        if q:
            return q
        return (240, 240, 255, 5) if any(hyp(x - fx, y - fy) < .8 for fx, fy in falling) else None
    return pic


def _sp_comet(t, p, u):
    # its tail is the bar
    hyp, floor, sin, pi = math.hypot, math.floor, math.sin, math.pi
    hx, hy, back, pop = -27 + 50 * p, 1.6 * sin(p * 5 + .6), _sp_sky(5, t), 0 if u < 0 else _px_one(u / .45)

    def pic(x, y):
        d = hyp(x - hx, y - hy)
        if pop:
            if d < 2.6 + 1.6 * (1 - pop):
                return 255, 255, 255, 6
            if pop < 1 and pop * 9 < d < pop * 13 and (math.atan2(y - hy, x - hx) / (2 * pi) * 12) % 1 < .4:
                return _SP_GOLD + (5,)
            s = abs(y - hy) if abs(x - hx) < .6 else abs(x - hx) * .7 if abs(y - hy) < .6 else 99
            if s < 5.6 + .8 * sin(t * 7):
                return 255, 255, 255, 5
        if d < 2.5:
            return 255, 255, 255, 6
        if d < 3.7:
            return 170, 232, 255, 5
        X, cy = hx - x, 1.6 * sin((x + 27) / 50 * 5 + .6)
        w = 3.3 * _px_one(1 - X / 62) + .4
        if X > 0 and x > -29.6 and abs(y - cy) < w and _el_rnd(floor(x * .5 + t * 26), floor((y - cy) * 1.3 + 40)) > .1 + .62 * _px_one(X / 50):
            return _sp_mix((190, 240, 255), (36, 110, 214), _px_one(X / 40 + abs(y - cy) / w * .35), 3)
        return back(x, y)
    return pic


def _sp_landing(t, p, u):
    # a booster comes home. It is upright by the time it gets there
    floor, rnd, one, back, burn = math.floor, _el_rnd, _px_one, _sp_sky(6, t), u < 0
    x0, y0, lean = -25 + 45 * (1 - (1 - p) ** 1.55), -3.4 + 5.9 * (1 - (1 - p) ** 2), -.95 * (1 - p) ** 1.1
    c, s, legs = math.cos(lean), math.sin(lean), one((p - .82) / .14)
    fl, near = 4.6 + 2 * rnd(floor(t * 24), 3) + 2 * (1 - p), one((p - .84) / .16)
    dust = near if burn else one(1 - (u - .1) / .8)

    def pic(x, y):
        dx, dy = x - x0, y - y0
        X, Y = dx * c - dy * s, dx * s + dy * c
        if abs(X) < 1.6 and -5 < Y < 3.4:
            if Y < -3.4 and abs(X) > (Y + 5.5) * .8:
                return None
            return (40, 44, 54, 6) if 1.2 < Y < 2.2 else (255, 70, 60, 6) if Y < -2.2 else (240, 242, 248, 6)
        if legs and abs(abs(X) - 1.6 - (Y - 1.6) * 1.1 * legs) < .8 and 1.6 < Y < 4.8:
            return 170, 176, 188, 5
        if burn and 3.4 <= Y < 3.4 + fl and abs(X) < 1.7 * (1 - (Y - 3.4) / fl) + .3:
            return (255, 250, 220, 5) if Y < 5 else _sp_mix(_SP_GOLD, (255, 92, 30), one((Y - 5) / 3), 5)
        if y > 7:
            if 9 < x < 30:
                lit = floor(x) % 4 < 2 and u >= 0 and (floor(t * 5) + floor(x / 4)) % 2
                return (_SP_GOLD if lit else (120, 126, 138)) + (2,)
            return (70, 74, 84, 0) if floor(x) % 3 else None
        if dust and 3.6 < y < 7:
            away = abs(x - x0)
            if 2.4 < away < 4 + 11 * (near if burn else 1) and rnd(floor(x - (1 if x > x0 else -1) * t * 22), floor(y)) < .62 * dust * one(1.4 - away / 15) * one((y - 2.4) / 3):
                return 176, 170, 160, 3
        if -30 < x < x0 - 2 and floor(x) % 4 < 1 and u < 1.2:
            by = -3.4 + 5.9 * (1 - (1 - (1 - (1 - one((x + 25) / 45)) ** (1 / 1.55))) ** 2)
            if abs(y - by) < .55:
                return 112, 118, 132, 0
        return back(x, y)
    return pic


_SP_KINDS = {'moon': (_sp_moon, 'Moon'), 'eclipse': (_sp_eclipse, 'Eclipse'), 'saturn': (_sp_saturn, 'Saturn'),
             'blackhole': (_sp_blackhole, 'Black hole'), 'comet': (_sp_comet, 'Comet'), 'landing': (_sp_landing, 'Landing')}
SPACE, _SP_FAIL = list(_SP_KINDS), (255, 86, 86)


def _sp_row(kind, t, p=0, end=None, ok=True, known=True):
    if kind not in _SP_KINDS:
        raise ValueError('No space loader called "{}". Try: {}'.format(kind, ', '.join(SPACE)))
    fn, name = _SP_KINDS[kind]
    over = end is not None and t >= end
    u = t - end if over and ok else -1
    pic = fn(end if over and not ok else t, 1 if u >= 0 else p, u)
    if over:
        return (pic, name, '✔ done', _GL_GREEN) if ok else (pic, name, '✖ failed', _SP_FAIL)
    return pic, name, '{}%'.format(math.floor(p * 100 + 1e-6)) if known else 'working', (150, 150, 150)


def space_lines(kind, t, p=0, end=None, ok=True, bg=(40, 40, 40), color=True):
    """One space loader at t seconds: four lines, 47 wide. p is 0 to 1, end is when the job was done, and ok is False if it failed."""
    return _stack_lines([_sp_row(kind, t, p, end, ok)], bg, color)


def space_all(t, bg=(40, 40, 40), color=True):
    """All six space loaders, 29 lines."""
    return _stack_lines([_sp_row(k, t, _px_one(.05 + t / 5.6), 5.32) for k in SPACE], bg, color)


def _space_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('Six loaders from space, and each one is a real progress bar.\n\n  cli-kit space                      all six\n  cli-kit space eclipse npm test     one, around a command\n\nPieces: ' + ', '.join(SPACE))
        return 0
    one = args[0] if args and args[0] in _SP_KINDS else None
    cmd = args[1:] if one else args
    show = [one or SPACE[0]] if one or cmd else SPACE
    if _tc_size()[1] <= len(show) * 5:
        show = show[:4]
    seen, st = {}, dict(known=False)

    def draw(t, p, end, ok, bg, color):
        if cmd:
            st['known'] = st['known'] or _sheet_percent(re.sub(r'\x1b\[[0-9;?]*[ -/]*[@-~]', '', seen.get('text', '')[-4000:])) is not None
            known = st['known']
        else:
            t, ok, known = t % 7.6, True, True
            p, end = min(1, .06 + t / 5.4), 5.4 * .94 if t >= 5.4 * .94 else None
        return _stack_lines([_sp_row(k, t, 1 if end is not None and ok else p, end, ok, known) for k in show], bg, color)
    return _sheet_run('space', cmd, len(show) * 5 - 1, 47, 1.8, math.inf, draw, True, seen)


# planets: the sun, four planets, and Pluto. Each one is a real progress bar

def _pl_mix(a, b, p, z=None):
    p = _px_one(p)
    c = a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p
    return c if z is None else c + (z,)


def _pl_dim(c, v, z):
    return c[0] * v, c[1] * v, c[2] * v, z


def _pl_soft(x, y, s):
    # smooth noise that goes round, for land and clouds
    i, j = math.floor(x), math.floor(y)
    f, g = x - i, y - j
    a, b, s = f * f * (3 - 2 * f), g * g * (3 - 2 * g), s * 17
    p, q, r = i % 12 + s, (i + 1) % 12 + s, j + 40
    return (_el_rnd(p, r) * (1 - a) + _el_rnd(q, r) * a) * (1 - b) + (_el_rnd(p, r + 1) * (1 - a) + _el_rnd(q, r + 1) * a) * b


def _pl_on(X, Y, R, turn):
    # the place on a ball: across, 0 to 12 for one turn, and down, -1 to 1
    w = math.sqrt(max(.001, 1 - (Y / R) ** 2))
    return ((math.asin(max(-1, min(1, X / R / w))) / math.pi + turn) * 6) % 12, Y / R


def _pl_sun(t, p, u):
    # its light gets to both sides
    hyp, floor, rnd = math.hypot, math.floor, _el_rnd
    R, back, far, pop = 6.2, _sp_sky(1, t, 8), 7.5 + 22 * p, 0 if u < 0 else 1 - _px_one(u / .8)

    def pic(x, y):
        d = hyp(x, y)
        if d < R:
            n = _pl_soft(x * .45 + t * .7, y * .45 + 8, 1) * .6 + _pl_soft(x * .9 - t * .9, y * .9 + 4, 2) * .4
            return _pl_mix(_pl_mix((255, 96, 24), (255, 226, 110), n * 1.7 - .35), (255, 255, 255), pop * .6 + _px_one((1.6 - d) / 5), 5)
        if d < R + 1.3 + 1.1 * _pl_soft(math.atan2(y, x) * 2.4 + 12, t * 1.6 + 8, 3) + pop * 2:
            return 255, 122, 34, 4
        lane, s = floor((y + 8) / 2), abs(x)
        if 8 < s < far * (.8 + .2 * rnd(lane, 5)) + (6 if u >= 0 else 0) and abs(y) < 7:
            if (s * .5 - t * 9 + rnd(lane, 3) * 20 + lane * 3) % 7 < 3.4 - 1.6 * (s / 30) and floor(y + 8) % 2 == 0:
                return _pl_mix((255, 214, 120), (220, 84, 34), s / 30, 3)
        return back(x, y)
    return pic


def _pl_earth(t, p, u):
    # morning comes all the way round
    hyp, floor, sin, cos, pi = math.hypot, math.floor, math.sin, math.cos, math.pi
    R, back, q = 7.4, _sp_sky(2, t, 16), t * .55 + 2.4
    mx, my, behind, glow = 21 * cos(q), 4.4 * sin(q), sin(q) < 0, 0 if u < 0 else 1 - _px_one(u / .9)
    line, air = -cos(pi * _px_one(p * .97 + .03)), -cos(pi * p)
    trail = [(21 * cos(r), 4.4 * sin(r), sin(r) > 0) for r in (q - i * .13 for i in range(1, 10))]

    def pic(x, y):
        d = hyp(x, y)
        if hyp(x - mx, y - my) < 1.9 and (not behind or d > R):
            return 206, 206, 198, 7
        if d < R:
            a, b = _pl_on(x, y, R, t * .16)
            high = _pl_soft(a * .8, b * 2.2 + 9, 4) * .65 + _pl_soft(a * 1.7, b * 4 + 5, 5) * .35
            land, day = high > .5, x / R < line * math.sqrt(1 - (y / R) ** 2)
            if land and high < .53:
                return None
            if not day:
                if not land:
                    return 40, 54, 98, 2
                return (255, 200, 100, 4) if _el_rnd(floor((x + 30) / 2), floor((y + 8) / 4) + floor(t * .55 * 2)) > .8 else (70, 84, 122, 3)
            if abs(b) > .86 or _pl_soft(a * 1.1 + t * .16, b * 5 + 12, 6) > .74:
                return 240, 246, 250, 4
            return (84, 178, 88, 4) if land else (44, 124, 226, 4)
        if d < R + 1.1 and x / d < air:
            return 120, 190, 255, 1
        if glow and d < R + 2.6:
            return 150, 210, 255, 1
        if any(hyp(x - a, y - b) < .6 and (front or d > R + 1) for a, b, front in trail):
            return 110, 114, 126, 0
        return back(x, y)
    return pic


def _pl_mars(t, p, u):
    # dust comes together, until there is a planet
    hyp, floor, sin, cos = math.hypot, math.floor, math.sin, math.cos
    R, back, hit, out = 1.6 + 5.6 * _gl_ease(p), _sp_sky(3, t, 16), 0 if u < 0 else 1 - _px_one(u / .6), 29 - 12 * p
    moons = [(r * cos(t * s + k), r * .24 * sin(t * s + k), .9 if k else 1.3, sin(t * s + k) > 0) for r, s, k in ((12, 1.9, 0), (19, 1.15, 2.1))]

    def pic(x, y):
        d = hyp(x, y)
        if d < R:
            a, b = _pl_on(x, y, R, t * .15)
            n, sh = _pl_soft(a, b * 2.6 + 9, 7), .62 + .42 * _px_one((4 - x) / 9)
            c = (250, 238, 226) if b < -.8 else (150, 62, 36) if n > .6 else (214, 98, 52) if n > .36 else (240, 146, 88)
            return _pl_mix(_pl_dim(c, sh, 0), (255, 255, 255), hit * .5, 4)
        ry = y / .3
        r = hyp(x, ry)
        if u < 0 and R + 1.5 < r < out and (y > 0 or d > R + .6):
            n = floor(r * .62)
            if _el_rnd(floor(math.atan2(ry, x) * 5.4 + t * 26 / (3 + r * .5) + n * .8) % 34, n) > .3 + .5 * p * (r / out):
                return _pl_mix((250, 170, 104), (140, 62, 40), r / out, 5 if y > 0 else 2)
        if u >= 0 and any(hyp(x - a, y - b) < w and (front or d > R) for a, b, w, front in moons):
            return 196, 178, 164, 6
        return back(x, y)
    return pic


def _pl_jupiter(t, p, u):
    # four moons come out, one for every quarter. The far one goes first, so none has to pass another
    hyp, floor, sin = math.hypot, math.floor, math.sin
    R, cx, back = 7.5, -19, _sp_sky(4, t, 16)
    bands = (196, 142, 100), (206, 146, 100), (178, 104, 66), (166, 112, 82)
    moons, red = [], set()
    for i, (mx, r, c) in enumerate(((25, 2.9, (150, 144, 150)), (14.5, 3.3, (186, 166, 142)), (4.5, 2.4, (214, 226, 236)), (-5, 2.6, (246, 222, 110)))):
        q = _px_one((p - i * .25) / .22)
        if q > 0:
            moons.append((cx + (mx - cx) * _gl_ease(q), .4 * sin(t * 2 + i), r + (.6 * sin(math.pi * _px_one((u - (3 - i) * .09) / .35)) if u >= 0 else 0), c + (5,)))
    for i in range(20):
        for j in range(16):
            X, Y = i - 29.5 - cx, j - 7.5
            if hyp(X, Y) < R:
                a, b = _pl_on(X, Y, R, t * .3)
                if hyp(((a + 3) % 12 - 6) / .72, (b - .267) / .25) < 1:
                    red.add((i, j))
    near = {(i // 2, j // 4) for i, j in red}  # a character has one color, so the dots around the spot are left out where they would turn red too

    def pic(x, y):
        X = x - cx
        d = hyp(X, y)
        if d < R:
            i, j = floor(x + 30), floor(y + 8)
            if (i, j) in red:
                return 226, 74, 44, 5
            if (i // 2, j // 4) in near or any(abs(y - v - .9 * sin(X * .7 - t * 3 + v)) < .5 for v in (-4, 0, 4)):
                return None
            return _pl_dim(bands[max(0, min(3, j // 4))], .66 + .36 * _px_one((5 - X) / 8), 4)
        for px, py, r, c in moons:
            e = hyp(x - px, y - py)
            if e < r:
                return c
            if e < r + 2 and d > R + 1:
                return None
        return back(x, y)
    return pic


def _pl_saturn(t, p, u):
    # its rings go all the way round
    hyp, floor, pi = math.hypot, math.floor, math.pi
    R, back, c, s, shine = 5.6, _sp_sky(5, t, 16), math.cos(.34), math.sin(.34), 0 if u < 0 else 1 - _px_one(u / .6)
    white = 255, 255, 255

    def pic(x, y):
        d, X, Y = hyp(x, y), x * c + y * s, -x * s + y * c
        if Y > 0 or d > R + .5:
            a = (math.atan2(Y / .2, X) + pi * .5) % (2 * pi) / (2 * pi)
            if a < p:
                for w, col in ((22, (240, 212, 156)), (26, (176, 142, 96)), (17, (206, 170, 116))):
                    if abs(hyp(X / w, Y / (w * .2)) - 1) < .95 / (w * .2 + abs(X) * .35):
                        return _pl_mix(col if _el_rnd(floor(a * 70 + t * 5), w) > .35 else _pl_mix(col, white, .5), white, max(shine, 1 if u < 0 and p - a < .03 and d > R + 3 else 0), 6 if Y > 0 else 2)
        if d < R:
            n = _pl_soft(X * .22 + t * .5 + 6, Y * .7 + 9, 8)
            return _pl_dim(_pl_mix((214, 156, 76), (255, 226, 150), n * .8 + _px_one((1 - X) / 14)), .72 + .3 * _px_one((4 - x) / 7), 4)
        return back(x, y)
    return pic


_PL_HEART = '.###..###.', '####..####', '##########', '##########', '.########.', '..######..', '...####...', '....##....'
_PL_PROBE = '.....', '#..##', '#####', '#..##'


def _pl_pluto(t, p, u):
    # a probe flies past, and we get to see its heart
    hyp, floor = math.hypot, math.floor
    R, back, at = 7.7, _sp_sky(6, t, 16), floor(-1 + 54 * p)
    seen, warm = at + 2, _pl_mix((255, 244, 226), (255, 120, 136), (0 if u < 0 else max(0, math.sin(u * 6)) ** 2) * .85, 6)

    def pic(x, y):
        i, j, X = floor(x + 30), floor(y + 8), x - 1
        d, q, c = hyp(X, y), i - at, i // 2
        if j < 4 and -2 < q < 7:  # nothing touches the probe
            return (255, 214, 110, 9) if 0 <= q < 5 and _PL_PROBE[j][q] == '#' else None
        if d < R:
            if u < 0 and seen // 2 == c and j > 3:
                return 130, 226, 255, 8
            if i >= seen:
                return None if (i + j) % 2 else (84, 84, 94, 2)
            if 4 <= j < 12 and 25 < i < 36:
                if _PL_HEART[j - 4][i - 26] == '#':
                    return warm
                top, k = 0 if j < 8 else 4, (c - 13) * 2
                if any('#' in _PL_HEART[top + r][k:k + 2] for r in range(4)):
                    return None
            return _pl_dim(_pl_mix((124, 78, 60), (212, 164, 126), _pl_soft(X * .4 + 9, y * .5 + 9, 9) * 1.2 - .1), .72 + .3 * _px_one((5 - X) / 9), 4)
        if j == 2:
            return (112, 118, 132, 0) if i < at - 2 and i % 4 == 0 and d > R + 1.6 else None
        return back(x, y)
    return pic


_PL_KINDS = {'sun': (_pl_sun, 'Sun'), 'earth': (_pl_earth, 'Earth'), 'mars': (_pl_mars, 'Mars'),
             'jupiter': (_pl_jupiter, 'Jupiter'), 'saturn': (_pl_saturn, 'Saturn'), 'pluto': (_pl_pluto, 'Pluto')}
PLANETS = list(_PL_KINDS)


def _pl_row(kind, t, p=0, end=None, ok=True, known=True):
    if kind not in _PL_KINDS:
        raise ValueError('No planets loader called "{}". Try: {}'.format(kind, ', '.join(PLANETS)))
    fn, name = _PL_KINDS[kind]
    over = end is not None and t >= end
    u = t - end if over and ok else -1
    pic = fn(end if over and not ok else t, 1 if u >= 0 else p, u)
    if over:
        return (pic, name, '✔ done', (48, 209, 88)) if ok else (pic, name, '✖ failed', (255, 86, 86))
    return pic, name, '{}%'.format(math.floor(p * 100 + 1e-6)) if known else 'working', (150, 150, 150)


def planets_lines(kind, t, p=0, end=None, ok=True, bg=(40, 40, 40), color=True):
    """One planet at t seconds: four lines, 47 wide. p is 0 to 1, end is when the job was done, and ok is False if it failed."""
    return _stack_lines([_pl_row(kind, t, p, end, ok)], bg, color)


def planets_all(t, bg=(40, 40, 40), color=True):
    """All six, 29 lines."""
    return _stack_lines([_pl_row(k, t, _px_one(.05 + t / 5.6), 5.32) for k in PLANETS], bg, color)


def _planets_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('Six planets, or close to it, and each one is a real progress bar.\n\n  cli-kit planets                    all six\n  cli-kit planets earth npm test     one, around a command\n\nPieces: ' + ', '.join(PLANETS))
        return 0
    one = args[0] if args and args[0] in _PL_KINDS else None
    cmd = args[1:] if one else args
    show = [one or PLANETS[0]] if one or cmd else PLANETS
    if _tc_size()[1] <= len(show) * 5:
        show = show[:4]
    seen, st = {}, dict(known=False)

    def draw(t, p, end, ok, bg, color):
        if cmd:
            st['known'] = st['known'] or _sheet_percent(re.sub(r'\x1b\[[0-9;?]*[ -/]*[@-~]', '', seen.get('text', '')[-4000:])) is not None
            known = st['known']
        else:
            t, ok, known = t % 7.6, True, True
            p, end = min(1, .06 + t / 5.4), 5.4 * .94 if t >= 5.4 * .94 else None
        return _stack_lines([_pl_row(k, t, 1 if end is not None and ok else p, end, ok, known) for k in show], bg, color)
    return _sheet_run('planets', cmd, len(show) * 5 - 1, 47, 1.8, math.inf, draw, True, seen)


# illusion: six optical illusions. Each one is a real progress bar

_IL_WHITE, _IL_GRAY, _IL_GREEN = (246, 248, 252), (120, 126, 140), (48, 209, 88)


def _il_bulge(t, p, u):
    # a ball goes along under the board
    cx, hyp, floor = -34 + 68 * p, math.hypot, math.floor

    def pic(x, y):
        X = x - cx
        d, a, b, up = hyp(X, y * 1.25) / 12, x, y, 0
        if d < 1:
            k = .42 + .58 * d ** 1.4
            a, b, up = cx + X * k, y * k, 1 - d
        if not (floor((a + 60) / 3) + floor((b + 30) / 3)) % 2:
            return None
        done = _px_one((u - (x + 30) / 60 * .5) * 5) if u >= 0 else 0
        c, k = _pl_mix(_pl_mix(_IL_WHITE, (96, 214, 255), .65) if x < cx else _IL_GRAY, _IL_WHITE, up * 1.3), done * max(0, 1 - (u - .5) * .9)
        return c[0] + (110 - c[0]) * k, c[1] + (236 - c[1]) * k, c[2] + (160 - c[2]) * k, 2
    return pic


def _il_spiral(t, p, u):
    # it pulls you in
    turn, far, pi = t * 3.2 + (6 * _gl_ease(_px_one(u / 1.2)) if u >= 0 else 0), 2 + 15 * p, math.pi

    def pic(x, y):
        X = x / 1.9
        d = math.hypot(X, y)
        if ((math.atan2(y, X) * 2 + math.log(d + .7) * 3.1 * 1.55 + turn) / (2 * pi)) % 1 > .5:
            return None
        if d > far:
            return (84, 88, 100, 0) if (math.floor(x) + math.floor(y)) % 2 else None
        return _pl_mix(_pl_mix((255, 226, 120), (255, 92, 72), d / 9), (180, 34, 70), (d - 8) / 7, 2)
    return pic


def _il_tunnel(t, p, u):
    # it goes in and in, and there is a light at the end
    sin, pi, floor = math.sin, math.pi, math.floor
    go, light = t * 1.5, .4 + 2.7 * p ** 2 + (2.4 * sin(pi * _px_one(u / .8)) if u >= 0 else 0)
    sx, sy = 5 * sin(t * .8) * (1 - p), 1.6 * sin(t * 1.1) * (1 - p)

    def pic(x, y):
        X, Y = x - sx, y - sy
        if math.hypot(X / 2.2, Y) < light:
            return 255, 250, 226, 4
        d = max(abs(X) / 3.6, abs(Y))
        if (floor((7 / (d + .25) + go) * 2) + floor((math.atan2(Y * 3.6, X) / (2 * pi) + .5) % 1 * 12)) % 2:
            return _pl_mix((52, 74, 120), (150, 206, 255), d / 7, 2)
        return None
    return pic


def _il_moire(t, p, u):
    # two sets of rings, until they are one
    gap, dy, hyp = 12.5 * (1 - p), 1.2 * math.sin(t * 1.3) * (1 - p), math.hypot
    both = _pl_mix(_IL_GREEN, _IL_WHITE, 1 - u / .8, 2) if u >= 0 else _IL_WHITE + (2,)

    def pic(x, y):
        a, b = (hyp(x - gap, y + dy) - t * 2.6) % 3 < 1.35, (hyp(x + gap, y + dy) - t * 2.6) % 3 < 1.35
        if a and b:
            return both
        if a == b or u >= 0:
            return None
        return (96, 206, 255, 1) if a else (255, 120, 96, 1)
    return pic


def _il_waves(t, p, u):
    # flat lines that are not flat
    at, sin = -36 + 72 * p, math.sin

    def pic(x, y):
        k = math.exp(-(((x - at) / 11) ** 2))
        swell = 1.7 * sin(x * .22 - u * 9) * max(0, 1 - u / 1.7) if u >= 0 else 0
        if (y + 4.6 * k * math.cos((x - at) * .33) + .55 * sin(x * .3 - t * 2.4) + swell + 40) % 2.7 >= 1.25:
            return None
        if x < at:
            return _pl_mix((255, 196, 84), _IL_WHITE, .5 + .5 * sin((x - at) * .33 + 1) * k * 1.4, 1)
        return _pl_mix(_IL_GRAY, _IL_WHITE, k, 1)
    return pic


def _il_hidden(t, p, u):
    # stop it, and there is nothing there
    cx, step, g = -23 + 46 * p, math.floor(t * 13), _px_one(u / .25)

    def pic(x, y):
        X, Y, ball = math.floor(x + 30), math.floor(y + 8), math.hypot(x - cx, y) < 6.8
        if (_el_rnd(X - step + 400, Y + 90) if ball else _el_rnd(X, Y + 7)) <= .52:
            return None
        if u < 0:
            return 226, 230, 238, 1
        return _pl_mix(_IL_WHITE, _IL_GREEN, g, 2) if ball else _pl_mix(_IL_WHITE, (112, 118, 132), g, 1)
    return pic


_IL_KINDS = {'bulge': (_il_bulge, 'Bulge'), 'spiral': (_il_spiral, 'Spiral'), 'tunnel': (_il_tunnel, 'Tunnel'),
             'moire': (_il_moire, 'Moiré'), 'waves': (_il_waves, 'Waves'), 'hidden': (_il_hidden, 'Hidden')}
ILLUSIONS = list(_IL_KINDS)


def _il_row(kind, t, p=0, end=None, ok=True, known=True):
    if kind not in _IL_KINDS:
        raise ValueError('No illusion loader called "{}". Try: {}'.format(kind, ', '.join(ILLUSIONS)))
    fn, name = _IL_KINDS[kind]
    over = end is not None and t >= end
    u = t - end if over and ok else -1
    pic = fn(end if over and not ok else t, 1 if u >= 0 else p, u)
    if over:
        return (pic, name, '✔ done', (48, 209, 88)) if ok else (pic, name, '✖ failed', (255, 86, 86))
    return pic, name, '{}%'.format(math.floor(p * 100 + 1e-6)) if known else 'working', (150, 150, 150)


def illusions_lines(kind, t, p=0, end=None, ok=True, bg=(40, 40, 40), color=True):
    """One illusion at t seconds: four lines, 47 wide. p is 0 to 1, end is when the job was done, and ok is False if it failed."""
    return _stack_lines([_il_row(kind, t, p, end, ok)], bg, color)


def illusions_all(t, bg=(40, 40, 40), color=True):
    """All six, 29 lines."""
    return _stack_lines([_il_row(k, t, _px_one(.05 + t / 5.6), 5.32) for k in ILLUSIONS], bg, color)


def _illusion_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('Six optical illusions, and each one is a real progress bar.\n\n  cli-kit illusion                   all six\n  cli-kit illusion bulge npm test    one, around a command\n\nPieces: ' + ', '.join(ILLUSIONS))
        return 0
    one = args[0] if args and args[0] in _IL_KINDS else None
    cmd = args[1:] if one else args
    show = [one or ILLUSIONS[0]] if one or cmd else ILLUSIONS
    if _tc_size()[1] <= len(show) * 5:
        show = show[:4]
    seen, st = {}, dict(known=False)

    def draw(t, p, end, ok, bg, color):
        if cmd:
            st['known'] = st['known'] or _sheet_percent(re.sub(r'\x1b\[[0-9;?]*[ -/]*[@-~]', '', seen.get('text', '')[-4000:])) is not None
            known = st['known']
        else:
            t, ok, known = t % 7.6, True, True
            p, end = min(1, .06 + t / 5.4), 5.4 * .94 if t >= 5.4 * .94 else None
        return _stack_lines([_il_row(k, t, 1 if end is not None and ok else p, end, ok, known) for k in show], bg, color)
    return _sheet_run('illusion', cmd, len(show) * 5 - 1, 47, 1.8, math.inf, draw, True, seen)


# bubbles: what is taking up your disk

_BB_W, _BB_H, _BB_DIM = 47, 52, (150, 150, 150)
_BB_HUE = [(92, 200, 255), (255, 128, 150), (255, 206, 92), (110, 232, 160), (255, 158, 88), (130, 170, 255), (120, 236, 226), (255, 178, 200)]
# things that stay where they are, whatever you click
_BB_KEEP = set(['Library', 'Applications', 'Desktop', 'Documents', 'System', 'Users', 'usr', 'bin', 'etc', 'var', 'private', '.git', '.ssh', '.gnupg', '.config', '.zshrc', '.bashrc', '.profile', '.local', '.aws', '.kube', '.docker', '.claude', '.codex', '.password-store', 'home', 'root', 'boot', 'dev', 'proc', 'sys', 'run', 'lib', 'lib64', 'sbin', 'opt', 'srv', 'Volumes'])


def _bb_size(b):
    i = 0
    while b >= 999.5 and i < 4:
        b, i = b / 1000, i + 1
    return '{} {}'.format('{:.1f}'.format(b) if i > 1 and b < 99.95 else _round(b), ('B', 'KB', 'MB', 'GB', 'TB')[i])


def bubbles_start(items):
    """The biggest eleven items as bubbles, sized by their bytes. An item is a dict with name and bytes."""
    top = sorted([v for v in items if v['bytes'] > 0], key=lambda v: -v['bytes'])[:11]
    total = sum(v['bytes'] for v in top) or 1
    k = math.sqrt(_BB_W * _BB_H * .56 / math.pi / (sum(max(v['bytes'] / total, .012) for v in top) or 1))
    s = dict(t=0, total=sum(v['bytes'] for v in items), freed=0, last=None, on=None, drops=[], list=[])
    for i, v in enumerate(top):
        a, r = i * 2.4, max(2.6, min(14.5, k * math.sqrt(max(v['bytes'] / total, .012))))
        s['list'].append(dict(v, r=r, x=_BB_W / 2 + math.cos(a) * (4 + i * 2), y=_BB_H / 2 + math.sin(a) * (4 + i * 2), vx=0, vy=0, hue=_BB_HUE[i % 8], i=i, grow=0))
    return s


def bubbles_step(s, dt):
    """Moves them on by dt seconds. They drift to the middle, and push each other out of the way."""
    s['t'] += dt
    t, L, slow = s['t'], s['list'], math.exp(-dt * 2.2)
    for b in L:
        b['vx'] = (b['vx'] + ((_BB_W / 2 - b['x']) * 2.6 + 5 * math.sin(t * .9 + b['i'] * 2)) * dt) * slow
        b['vy'] = (b['vy'] + ((_BB_H / 2 - b['y']) * 2.6 * .8 + 5 * math.cos(t * .8 + b['i'] * 1.3)) * dt) * slow
        b['x'] += b['vx'] * dt
        b['y'] += b['vy'] * dt
        b['grow'] = min(1, b['grow'] + dt * 2.5)
    for _ in range(6):
        for i, a in enumerate(L):
            for b in L[i + 1:]:
                dx, dy = b['x'] - a['x'], b['y'] - a['y']
                d = math.sqrt(dx * dx + dy * dy) or .01
                gap = a['r'] + b['r'] + .5 - d
                if gap <= 0:
                    continue
                m, p, ux, uy = a['r'] ** 2 + b['r'] ** 2, gap * .5, dx / d, dy / d
                wa, wb = b['r'] ** 2 / m, a['r'] ** 2 / m
                a['x'] -= ux * p * wa * 1.6
                a['y'] -= uy * p * wa * 1.6
                b['x'] += ux * p * wb * 1.6
                b['y'] += uy * p * wb * 1.6
                v = (b['vx'] - a['vx']) * ux + (b['vy'] - a['vy']) * uy
                if v < 0:
                    a['vx'] += ux * v * wa
                    a['vy'] += uy * v * wa
                    b['vx'] -= ux * v * wb
                    b['vy'] -= uy * v * wb
        for b in L:
            b['x'], b['y'] = max(b['r'], min(_BB_W - b['r'], b['x'])), max(b['r'], min(_BB_H - b['r'], b['y']))
    for d in s['drops']:
        d['a'] += dt
        d['x'] += d['vx'] * dt
        d['y'] += d['vy'] * dt
        d['vy'] += 46 * dt
    s['drops'] = [d for d in s['drops'] if d['a'] < d['life']]
    return s


def bubbles_at(s, x, y):
    """The bubble at a character, or None."""
    return next((b for b in s['list'] if math.sqrt((x - b['x']) ** 2 + (y * 2 - b['y']) ** 2) < b['r'] + .3), None)


def bubbles_pick(s, b):
    s['on'] = b
    if b:
        s['last'] = None
    return s


def bubbles_pop(s):
    """Pops the picked bubble on screen. It does not touch the disk."""
    b = s['on']
    if not b:
        return None
    s['list'] = [v for v in s['list'] if v is not b]
    s['on'], s['last'], s['freed'], n = None, b, s['freed'] + b['bytes'], math.floor(18 + b['r'] * 5)
    for i in range(n):
        a, v = i / n * 2 * math.pi + _el_rnd(i, 3), 14 + 34 * _el_rnd(i, 4)
        s['drops'].append(dict(x=b['x'] + math.cos(a) * b['r'] * .95, y=b['y'] + math.sin(a) * b['r'] * .95, vx=math.cos(a) * v, vy=math.sin(a) * v - 10, a=0, life=.35 + .5 * _el_rnd(i, 5), hue=b['hue']))
    for q in s['list']:
        dx, dy = q['x'] - b['x'], q['y'] - b['y']
        d = math.sqrt(dx * dx + dy * dy) or 1
        q['vx'] += dx / d * 260 / (d + 6)
        q['vy'] += dy / d * 260 / (d + 6)
    return b


def bubbles_lines(s, bg=(40, 40, 40), color=True, foot=None):
    """30 lines, 47 wide."""
    g, t, white = _Sheet(_BB_W, 30), s['t'], (255, 255, 255)
    for b in s['list']:
        on, i, hue = s['on'] is b, b['i'], b['hue']
        wob, r = _px_one(math.sqrt(b['vx'] ** 2 + b['vy'] ** 2) / 60) * .12, b['r'] * _gl_ease(b['grow']) * (1 + .035 * math.sin(t * 9) if on else 1)
        if r < .6:
            continue
        x0, y0, side = math.floor(b['x'] - r - 2), math.floor(b['y'] - r - 2), math.ceil(2 * r + 4)
        for v in range(side):
            for u in range(side):
                x, y = x0 + u + .5 - b['x'], y0 + v + .5 - b['y']
                an = math.atan2(y, x)
                rr = r * (1 + wob * math.cos(2 * an + t * 8) + .012 * math.sin(3 * an + t * 2 + i))
                d = math.sqrt(x * x + y * y) / rr
                edge = _px_one((1 - d) * rr + .5)
                if edge <= 0:
                    continue
                c, a, rim = _px_mix(hue, bg, .36 - .2 * d), (.34 + .3 * d * d) * edge, _px_one(1 - (1 - d) * rr / (1.5 + r * .1))
                if rim > 0:
                    c = _px_mix(c, white if on else _px_mix(hue, _BB_HUE[(i + 3) % 8], .5 + .5 * math.sin(an * 2 + t * 1.1 + i)), rim * .9)
                    a = max(a, (.55 + .45 * rim) * edge)
                hx, hy = x / rr + .42, y / rr + .5
                sp = _px_one(1.25 - math.sqrt((hx * 1.1 + hy * .5) ** 2 + (hy * 1.7 - hx * .5) ** 2) * 5.4)
                if r > 3 and sp > 0:
                    c, a = _px_mix(c, white, sp), max(a, sp * .95)
                g.px(math.floor(b['x'] - r - 2) + u, math.floor(b['y'] - r - 2) + v, c, a)
    for d in s['drops']:
        g.px(d['x'], d['y'], _px_mix(d['hue'], white, .4), 1 - (d['a'] / d['life']) ** 2)
    for b in s['list']:
        if b['grow'] < 1:
            continue
        row, big = _round(b['y'] / 2 - .5), b['r'] > 7

        def span(q):
            return math.floor(2 * math.sqrt(max(0, b['r'] ** 2 - (q * 2 + 1 - b['y']) ** 2)) - 1.4)

        def put(q, w, c):
            n = span(q)
            w = w if len(w) <= n else w[:max(1, n - 1)] + '…'
            if len(w) > 2:
                g.say(_round(b['x'] - len(w) / 2), q, w, c)
        if span(row) < 5:
            continue
        put(row - 1 if big else row, b['name'], white)
        if big:
            put(row, _bb_size(b['bytes']), _px_mix(b['hue'], white, .72))
    if not foot and s['on']:
        foot = [(s['on']['name'], white), ('  ' + _bb_size(s['on']['bytes']), white), ('   click again to pop', _BB_DIM)]
    elif not foot and s['last']:
        foot = [('✔ ', _GL_GREEN), (s['last']['name'] + ' is in the Trash', white), ('   u to undo', _BB_DIM)]
    x = 0
    for w, c in foot or [(_bb_size(s['total'] - s['freed']), white), (' in here', _BB_DIM)]:
        g.say(x, 27, w, c)
        x += len(w)
    if s['freed']:
        g.say(0, 28, _bb_size(s['freed']) + ' back', _BB_DIM)
    return g.lines(bg, color)


def bubbles_read(folder, each=None):
    """Asks du for each thing in the folder, a few at a time."""
    from concurrent.futures import ThreadPoolExecutor
    names, out = [e.name for e in os.scandir(folder) if not e.is_symlink() and e.name != '.Trash'], []

    def one(name):
        p = os.path.join(folder, name)
        m = re.match(rb'\d+', subprocess.run(['du', '-skx', p], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout)
        if m and int(m.group()):
            out.append(dict(name=name, bytes=int(m.group()) * 1024, path=p))
            if each:
                each(out, len(names))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, names))
    return out


def bubbles_sample():
    return [dict(name=n, bytes=g * 1e9) for n, g in (('Movies', 18.4), ('node_modules', 26.2), ('Photos', 14.1), ('Downloads', 11.8), ('.cache', 6.9), ('Music', 5.2), ('Xcode', 9.6), ('Docker', 7.7), ('.npm', 2.4), ('logs', 3.1), ('tmp', 1.2))]


def _bubbles_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('What is taking up your disk, as bubbles.\n\n  cli-kit bubbles              this folder\n  cli-kit bubbles ~/Movies     another one\n  cli-kit bubbles --demo       made-up folders, and nothing is touched\n\nClick a bubble to pick it, and again to pop it. That moves it to the Trash. Press u to put it back.\nArrows and enter work too. o opens it, and q leaves.')
        return 0
    demo, folder = '--demo' in args, os.path.abspath(next((a for a in args if not a.startswith('--')), '.'))
    if not demo and not os.path.isdir(folder):
        print('There is no folder at ' + folder, file=sys.stderr)
        return 1
    if not sys.stdout.isatty():
        for v in sorted(bubbles_sample() if demo else bubbles_read(folder), key=lambda v: -v['bytes']):
            print('{:>9}  {}'.format(_bb_size(v['bytes']), v['name']))
        return 0
    if not _tc_ok('bubbles', 47):
        return 1
    if _tc_size()[1] < 31:
        print('cli-kit bubbles needs a window at least 31 lines tall.', file=sys.stderr)
        return 1
    seen, got, white = [0, 0], [bubbles_sample()] if demo else [], (255, 255, 255)
    if not demo:
        def count(found, n):
            seen[:] = [len(found), n]

        def read():
            try:
                got.append(bubbles_read(folder, count))
            except OSError:
                got.append([])
        threading.Thread(target=read, daemon=True).start()
    s, undo, note, till = None, None, None, 0
    with _TouchStage(30, colors=True) as st:
        o, last = dict(bg=st.base['bg'] if st.base else (40, 40, 40), color=_tc_mode()), time.time()
        while True:
            now = time.time()
            dt, last = min(.05, now - last), now
            if s is None and got:
                if not got[0]:
                    st.last = ['This folder is empty']
                    return 0
                s = bubbles_start(got[0])
            if s is None:
                st.draw([''] * 27 + ['\x1b[2mMeasuring {}{}\x1b[22m'.format(seen[0], ' of {}'.format(seen[1]) if seen[1] else '')])
            else:
                bubbles_step(s, dt)
                note = note if now < till else None
                st.draw(bubbles_lines(s, foot=note, **o))
            for e in st.events(now + 1 / 30):
                k, pop = e.get('k'), False
                if k in ('q', 'esc', 'int'):
                    st.last = bubbles_lines(s, **o) if s else ['']
                    return 0
                if s is None:
                    continue
                if e['t'] == 'down':
                    b = bubbles_at(s, e['x'] + .5, e['y'] + .5)
                    pop = b is not None and b is s['on']
                    if not pop:
                        bubbles_pick(s, b)
                elif k in ('enter', 'space'):
                    pop = True
                elif k == 'u' and undo:
                    b, to = undo
                    why = None
                    if to:
                        if os.path.lexists(b['path']):
                            why = 'There is something new in its place'
                        else:
                            try:
                                os.rename(to, b['path'])
                            except OSError:
                                why = 'It is no longer in the Trash'
                    if not why:
                        s['list'].append(dict(b, x=_BB_W / 2, y=_BB_H / 2, vx=0, vy=0, grow=0))
                        s['freed'], s['last'], undo = s['freed'] - b['bytes'], None, None
                    note, till = [(why or b['name'] + ' is back', white)], time.time() + 2.6
                elif k == 'o' and s['on'] and not demo and sys.platform == 'darwin':
                    subprocess.Popen(['open', '-R', s['on']['path']], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                elif k in ('left', 'right', 'up', 'down') and s['list']:
                    order = sorted(s['list'], key=lambda v: -v['bytes'])
                    i = next((j for j, v in enumerate(order) if v is s['on']), -1)
                    bubbles_pick(s, order[0 if i < 0 else (i + (-1 if k in ('left', 'up') else 1)) % len(order)])
                if pop and s['on']:
                    b, to = s['on'], None
                    if not demo:
                        why = b['name'] + ' stays. It is not safe to pop' if b['name'] in _BB_KEEP else None
                        if not why:
                            try:
                                to = _burn_trash(b['path'])
                            except OSError as err:
                                why = 'It could not be moved: {}'.format(err)[:47]
                        if why:
                            note, till = [(why, white)], time.time() + 2.6
                            continue
                    undo = (b, to)
                    bubbles_pop(s)


# download: six download states

_DL_WHITE, _DL_GREEN, _DL_TAU = (255, 255, 255), (48, 209, 88), math.pi * 2
# a wave, from a film by Daniel Torobekov (Pexels), 24 pixels by 6, and two pairs of letters, 48 dots by 12
_DL_PHOTO = 'acfacf9cf9cf9cf8cf8cf8cf8cf8cf7cf7cf7cf7cf7cf7cf7cf7cf7cf7cf7cf7cf8cf8cfcdfcdfbdfbdfbdfadfacfacfacf9cf8cf8cf8cf8cf8cf8cf8bf8bf7bf7bf7bf7bf6bf7bfbdfacf9ce8be8be8beacfbdf9cfacfadfadfbdfadf9cf9cf9cf8cf8cf8bf7bf7bf7bf6bf7ad7ad69d69d69d59d9beeffeffeffdef8be5ad4ad39c49c49d59d59d59d59d59d48d48d8ad8ad8ad79d79d69c69cabdbcdbbd9bd37a16a16a16a16a16a16a16a16a16a16a16a16a79b79b68b68b68b68b58b47a47a36937a36a37a26a169169169069059059059059058058'
_DL_PHOTO = [tuple(int(c, 16) * 17 for c in _DL_PHOTO[i:i + 3]) for i in range(0, len(_DL_PHOTO), 3)]
_DL_INK = ''.join('{:04b}'.format(int(c, 16)) for c in '0000000000000200007f0c00030000318c0007000031cc000780e0318d80038370338ee00983303f8c6009c07031cc601fc1b031cc6010e33031cc6020e370318e4030f3307e0f80')


def _dl_song():
    out = []
    for i in range(48):
        h = math.sin(i * 12.9898) * 43758.5453
        part = .25 + i * .06 if i < 7 else .66 if i < 20 else .36 if i < 26 else 1 if i < 43 else 1 - (i - 42) * .17
        out.append(max(.08, part * (.55 + .45 * (h - math.floor(h)))))
    return out


_DL_SONG = _dl_song()
# a crystal lying on its side: a point, two rings of six, and a point. Every face is a list of corners
_DL_CORNERS = [(-1, 0, 0)] + [(x, math.cos(i / 6 * _DL_TAU), math.sin(i / 6 * _DL_TAU)) for x in (-.52, .5) for i in range(6)] + [(1, 0, 0)]
_DL_FACES = [f for i in range(6) for f in ((0, 1 + (i + 1) % 6, 1 + i), (1 + i, 1 + (i + 1) % 6, 7 + (i + 1) % 6, 7 + i), (7 + i, 7 + (i + 1) % 6, 13))]


# each one draws in a space 24 pixels by 6, or 48 dots by 12, from line oy down. u is seconds since it finished, or -1
def _dl_photo(s, oy, t, p, u, pic=None):
    # four passes, each one sharper than the last
    pic, sizes, q = pic or _DL_PHOTO, (6, 3, 2, 1), _px_one(p) * 3.6
    step = min(3, math.floor(q))
    far, shine = 1 if p >= 1 else (q - 3) / .6 if step == 3 else q - step, u / 1.1 * 36 - 5 if u >= 0 else -99

    def avg(x, y, n):
        x0, y0 = math.floor(x / n) * n, math.floor(y / n) * n
        v = [pic[j * 24 + i] for j in range(y0, min(6, y0 + n)) for i in range(x0, min(24, x0 + n))]
        return tuple(sum(c[k] for c in v) / len(v) for k in range(3))

    def ink(x, y):
        y += 1
        n = sizes[step]
        old = avg(x, y, sizes[step - 1]) if step else (58, 58, 62)
        c = _px_mix(old, avg(x, y, n), _px_one((far * 1.15 - math.floor(x / n) * n / 24) / .15))
        return _px_mix(c, _DL_WHITE, _px_one(1 - abs(x + (6 - y) * .6 - shine) / 2.5) * .55)
    s.box(0, oy + 1, 24, 5, ink)


def _dl_wave(s, oy, t, p, u, wave=None):
    wave, one, head = wave or _DL_SONG, _px_one, u * 40 if u >= 0 else -1
    for i in range(48):
        f = one((p * 49.5 - i) / 2.5)
        beat = 1 + .22 * math.sin(t * 13 + i * .9) * one(u * 3) * (1 - _up_calm(u)) if u >= 0 else 1
        up = 0 if f <= 0 else 1.35 * f - .35 * f * f * f if f < 1 else 1
        h = max(.5, wave[i] * 4.7 * up * beat)
        k = _px_mix(_px_mix((255, 138, 40), (255, 62, 98), i / 48), _DL_WHITE, one(1 - abs(i - head) / 2) * .9 if u >= 0 else one(1 - (p * 49 - i) / 3) * .7)
        for j in range(12):
            if abs(j - 5.5) < h + .05:
                s.dot(i, oy * 2 + j, k if f > 0 else (92, 92, 96), 1 if f > 0 else 0)


def _dl_video(s, oy, t, p, u):
    # the strip comes off the reel, and the reel gets smaller. Every frame is the sun, a little higher
    wide, r, slide, one, mix, dark = p * 24.4, 3 * math.sqrt(1 - p) + .001, math.floor(_up_flow(u) * 9) if u >= 0 else 0, _px_one, _px_mix, (22, 22, 26)

    def film(x, y):
        x += slide
        n = math.floor(x / 6)
        f = x - n * 6
        if y < 1 or y > 5:
            return (226, 226, 230) if x % 2 < 1 else dark
        if f < 1:
            return dark
        k = n % 6 / 5
        top, near = 3 - _tc_near(k * 2), abs(f - 3.5) < 1.1
        if y > 4:
            return mix(mix((48, 30, 72), (24, 98, 170), k), (255, 220, 130), .5 if near else 0)
        v = one((y - 1) / 3)
        return (255, 232, 120) if near and top < y < top + 2 else mix(mix((62, 34, 104), (250, 116, 66), v), mix((64, 152, 250), (170, 216, 255), v), _px_ease(k))

    def ink(x, y):
        y *= 1.2
        cx = min(wide, 24)
        d = math.hypot(x - cx, y - 3)
        if p < 1 and d < r + .4:
            if d < .8:
                return _DL_WHITE
            return (40, 40, 46) if math.sin((math.atan2(y - 3, x - cx) - p * 16) * 3) > .3 and 1 < d < r - .5 else (172, 176, 188, one(r + .6 - d))
        return film(x, y) if x < cx else None
    s.box(0, oy + 1, 24, 5, ink)


def _dl_model(s, oy, t, p, u):
    now, one, mix, near = t if u < 0 else t - u + _up_flow(u), _px_one, _px_mix, _tc_near
    a, b, big, level = now * 1.42, math.sin(now * .8) * .16, 1 + math.sin(u / .4 * math.pi) * .06 if 0 <= u < .4 else 1, p * 52 - 2
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    turned, seen = [(x, y * ca - z * sa, z * ca + y * sa) for x, y, z in _DL_CORNERS], []
    for x, y, z in turned:
        x, y = x * 21.5, y * 4.4
        seen.append((23.5 + (x * cb - y * sb) * big, 6 + (y * cb + x * sb * .45) * big))
    for f in _DL_FACES:
        q, m = [seen[i] for i in f], [sum(turned[i][k] for i in f) for k in range(3)]
        size = math.hypot(math.hypot(m[0] * 1.1, m[1]), m[2]) or 1
        n, pairs = (m[0] * 1.1 / size, m[1] / size, m[2] / size), [(c, q[(i + 1) % len(q)]) for i, c in enumerate(q)]
        area = sum(c[0] * d[1] - d[0] * c[1] for c, d in pairs)
        if n[2] <= .04 or abs(area) < 1:
            continue
        lit, sign = one(n[0] * -.4 + n[1] * -.6 + n[2] * .66), 1 if area > 0 else -1
        k = mix(mix((8, 70, 92), (44, 214, 196), lit), _DL_WHITE, lit ** 9 * .8)
        for y in range(12):
            for x in range(48):
                if x < level and all(((d[0] - c[0]) * (y - c[1]) - (d[1] - c[1]) * (x - c[0])) * sign >= -.01 for c, d in pairs):
                    s.dot(x, oy * 2 + y, k, 1)
        for c, d in pairs:
            n = math.ceil(math.hypot(d[0] - c[0], d[1] - c[1]))
            for i in range(n + 1):
                x, y = near(c[0] + (d[0] - c[0]) * i / (n or 1)), near(c[1] + (d[1] - c[1]) * i / (n or 1))
                if x >= level and 0 <= y < 12:
                    s.dot(x, oy * 2 + y, (150, 236, 226), 0)


def _dl_font(s, oy, t, p, u):
    edge, shine, blue, one, mix = 99 if u >= 0 else p * 52 - 2, u * 44 - 6 if u >= 0 else -99, (90, 190, 255), _px_one, _px_mix
    for y in range(12):
        for x in range(48):
            if _DL_INK[y * 48 + x] == '1':
                d = edge - x - (y - 6) * .3
                s.dot(x, oy * 2 + y, mix(mix(blue, _DL_WHITE, one(d / 8)), blue, one(1 - abs(x + y * .5 - shine) / 5)) if d > 0 else (78, 78, 82), 1 if d > 0 else 0)


def _dl_vacuum(s, oy, t, p, u):
    # loose files in a puffy bag. The hose takes the air out until they are one tight brick, and then the bag is sealed
    inks, one, mix, q, film = ((255, 92, 88), (255, 205, 66), (72, 160, 255), (48, 209, 88), (186, 130, 255)), _px_one, _px_mix, _px_ease(_px_one(p)), (206, 226, 242)

    def to(a, b):
        return a + (b - a) * q

    def over(a, b, v):
        return one(min(v + .5, b) - max(v - .5, a))
    jolt = math.sin(u / .3 * math.pi) * .35 if 0 <= u < .3 else 0
    pad, w, gap = to(1.3, .8), to(3, 2.1), to(1, 0)
    wide, high = pad * 2 + 5 * w + 4 * gap - jolt, to(2.5, 1.75) + math.sin(t * 2.6) * .12 * (1 - q)
    away, seal, shine = 0 if u < 0 else _px_ease(one((u - .3) / .4)) * 16, 0 if u < 0 else one(u / .12) * one((.6 - u) / .3), -99 if u < 0 else (u - .5) / .5 * 22 - 4
    # the hose, and the air going through it
    for x in range(math.floor(wide), 24):
        far = x - wide - away
        if far < -.7:
            continue
        lip = far < 1
        for y in (2, 3, 4) if lip else (3,):
            s.px(x, oy + y, (126, 132, 146) if lip else (92, 96, 108) if (x + math.floor(away)) % 2 else (112, 116, 130))
        if u < 0 and not lip:
            s.px(x, oy + 3, (214, 238, 255), one(1 - (x - t * 16) % 6 / 2.2) * .9)

    def ink(x, y):
        v, end = y - 3.5, min(x, wide - x)
        h = high * math.sqrt(one((end + .35) / to(2.6, .9)))
        inside = one(h - abs(v) + .5) * over(0, wide, x)
        if inside <= 0:
            return None
        c, a = None, 0
        for n, k in enumerate(inks):
            x0, bob = pad + n * (w + gap) - jolt * .5, math.sin(t * 3.1 + n * 1.9) * .95 * (1 - q)
            m = over(x0, x0 + w, x) * over(-1.5 + bob, 1.5 + bob, v)
            if m > a:
                a, c = m, mix(k, _DL_WHITE, .32) if v - bob < -.6 else mix(k, (0, 0, 0), .16) if v - bob > .6 else k
        rim = one(1.25 - (h - abs(v))) * .5 + (1 - one(end / 1.2)) * .3
        alpha = max(.2 + rim * .75, a) * inside
        out = mix(mix(film, c, a) if c else film, film, a * (rim * .22 + .04))
        out = mix(out, _DL_WHITE, one(1 - abs(x + v * .7 - shine) / 1.8) * .7)
        if seal > 0 and wide - x < 1.4:
            return (*mix(out, (255, 236, 190), seal), max(alpha, seal * inside))
        return (*out, alpha)
    s.box(0, oy, 24, 7, ink)


_DL_DRAW = {'photo': (_dl_photo, 'sea.jpg', '4.2 MB'), 'song': (_dl_wave, 'demo.mp3', '6.8 MB'), 'video': (_dl_video, 'clip.mp4', '38 MB'), 'model': (_dl_model, 'gem.obj', '2.1 MB'),
            'font': (_dl_font, 'serif.ttf', '96 KB'), 'vacuum': (_dl_vacuum, 'site.zip', '12 MB')}
DOWNLOADS, _DL_FULL = list(_DL_DRAW), 4.2


def _dl_put(s, row, kind, t, p, name=None, size=None, end=None, own=None):
    draw, a, b = _DL_DRAW[kind]
    name, size, u = name or a, b if size is None else size, t - end if end is not None and t >= end else -1
    p = 1 if u >= 0 else _px_one(p)
    draw(s, row * 2, t, p, u, *([own] if own and kind in ('photo', 'song') else []))
    right, x = size if u >= 0 else '{}%'.format(math.floor(p * 100)), 32 if u >= 0 else 30
    word = name[:(14 if u >= 0 else 16) - len(right)]
    if u >= 0:
        s.say(30, row + 1, '✔', _DL_GREEN)
    s.say(x, row + 1, word)
    s.say(x + len(word) + 1, row + 1, right, (150, 150, 150))


def download_lines(kind, t, p, name=None, size=None, end=None, own=None, bg=(40, 40, 40), color=True):
    """One download state: 3 lines, 47 wide. kind is one of DOWNLOADS, t is seconds, p is 0 to 1, and end is when it finished.
    own is your own picture for photo (24 by 6 colors in one list), or your own waveform for song (48 numbers from 0 to 1)."""
    s = _Sheet(47, 3)
    _dl_put(s, 0, kind, t, p, name, size, end, own)
    return s.lines(bg, color)


def download_all(t, tall=True, bg=(40, 40, 40), color=True):
    """All six, one under the other, t seconds in. They fill up together, and land together. 29 lines, or 23 if tall is False."""
    v = _px_one(t / _DL_FULL)
    names = [{'vacuum': 'vacuum seal'}.get(k, k) for k in DOWNLOADS]
    return _sheet_stack(names, tall, lambda s, row, n, i: _dl_put(s, row, DOWNLOADS[i], t, v + math.sin(v * _DL_TAU * 2) * .035, None, None, _DL_FULL)).lines(bg, color)


def _download_main(args):
    kind, cmd = args[0] if args else None, args[1:]
    if kind in ('--help', '-h'):
        print('Six download states: {}.\n\n  cli-kit download                              all six\n  cli-kit download song curl -O URL             runs it. The waveform follows the percent it prints'.format(', '.join(DOWNLOADS)))
        return 0
    if not kind:
        tall = _tc_size()[1] > _SHEET_TALL
        return _sheet_run('download', [], _SHEET_TALL if tall else 23, 47, 0, 7.7, lambda t, p, end, ok, bg, color: download_all(t, tall, bg, color))
    if kind not in _DL_DRAW:
        print('No download state called "{}". Try one of these: {}'.format(kind, ', '.join(DOWNLOADS)), file=sys.stderr)
        return 1
    if not cmd:
        return _sheet_run('download', [], 3, 47, 0, 8, lambda t, p, end, ok, bg, color: download_lines(kind, t, t / 5, None, None, 5, None, bg, color))
    name = cmd[-1].split('/')[-1] or cmd[0]
    return _sheet_run('download', cmd, 3, 47, 1.6, None, lambda t, p, end, ok, bg, color: download_lines(kind, t, p, name, '', end if ok else None, None, bg, color))

# chrome: six controls made of liquid metal

_CH_WHITE, _CH_DIM, _CH_GREEN, _CH_INK, _CH_WELL = (255, 255, 255), (150, 150, 150), (48, 209, 88), (18, 20, 26), (26, 26, 30)
_CH_TABS, _CH_TABX, _CH_TABW = ('Day', 'Week', 'Year'), (3.5, 11.5, 20), (3, 3.5, 3.5)
CHROME = ['switch', 'slider', 'button', 'tabs', 'stepper', 'passcode']
# what the metal reflects, from straight up to straight down: a bright sky, a dark horizon, and a pale floor
_CH_SKY = [(-1, (255, 255, 255)), (-.5, (206, 216, 232)), (-.12, (126, 138, 160)), (.06, (30, 34, 46)), (.3, (74, 82, 102)), (.62, (170, 178, 196)), (1, (240, 244, 252))]


def _ch_sky(v):
    v, i = max(-1, min(1, v)), 0
    while i < len(_CH_SKY) - 2 and v > _CH_SKY[i + 1][0]:
        i += 1
    a, b = _CH_SKY[i], _CH_SKY[i + 1]
    return _px_mix(a[1], b[1], _px_one((v - a[0]) / (b[0] - a[0])))


# distances: a ball, a line with round ends, and two shapes that run together like drops do
def _ch_ball(x, y, cx, cy, r):
    return math.hypot(x - cx, y - cy) - r


def _ch_rod(x, y, a, b, c, d, r):
    size = (c - a) ** 2 + (d - b) ** 2 or 1e-9
    p = _px_one(((x - a) * (c - a) + (y - b) * (d - b)) / size)
    return math.hypot(x - a - (c - a) * p, y - b - (d - b) * p) - r


def _ch_join(a, b, k):
    h = max(0, k - abs(a - b)) / k
    return min(a, b) - h * h * k * .25


def _ch_flat(y):
    # a little flatter than it is wide, so it keeps clear of the name above it
    return 3 + (y - 3) * 1.3


def _ch_metal(s, oy, t, shape, thick=2.4, wave=None, pale=None):
    """Paints the metal in a shape. thick is how far in from the edge it curves, wave bends what it reflects, and pale calms it down behind a word."""
    def fn(x, y):
        return shape(x, _ch_flat(y))

    def ink(x, y):
        d, e = fn(x, y), .25
        if d > .5:
            return None
        gx, gy = fn(x + e, y) - fn(x - e, y), fn(x, y + e) - fn(x, y - e)
        g, tip = math.hypot(gx, gy) or 1, _px_one(1 + d / thick)
        v = gy / g * tip + gx / g * tip * .22 + math.sin(x * .33 - t * 1.7 + y * .12) * .17 + (wave(x, y) if wave else 0)
        shine = _px_one(1 - abs((x + (6 - y) * .8 + oy * .45) - (math.fmod(t * 20, 90) - 12)) / 4) ** 2 * .75
        return (*_px_mix(_px_mix(_ch_sky(v), (206, 214, 230), pale(x) if pale and abs(y - 3) < 1.1 else 0), _CH_WHITE, shine), _px_one(.5 - d))
    s.box(0, oy, 24, 6, ink)


def _ch_well(g, oy, fn, c):
    def ink(x, y):
        d = fn(x, _ch_flat(y))
        return None if d > .5 else (*(c(x, y, d) if callable(c) else c), _px_one(.5 - d))
    g.box(0, oy, 24, 6, ink)


def _ch_spring(q, to, k, c, dt):
    q[1] += ((to - q[0]) * k - q[1] * c) * dt
    q[0] += q[1] * dt


def chrome_start(on=False, volume=.3, tab=0, count=1, code=0, tall=True):
    """A set of liquid metal controls, set the way you want them."""
    x, w = _CH_TABX[tab], _CH_TABW[tab]
    return dict(t=0, tall=tall, on=on, volume=volume, tab=tab, count=count, code=code, held=None, saved=0, press=None, a=[1 if on else 0, 0], b=[1 if on else 0, 0], v=[volume, 0], lag=[volume, 0],
                dent=[0, 0], l=[x - w, 0], r=[x + w, 0], n=[[1 if i < count else 0, 0] for i in range(4)], mid=[count, 0], pin=[1 if i < code else 0 for i in range(4)], fuse=1 if code > 3 else 0, beat=None)


def chrome_step(s, dt):
    """Moves the metal along, dt seconds."""
    left = min(dt, .2)
    while left > 1e-6:
        h = min(left, 1 / 120)
        left -= 1 / 120
        s['t'] += h
        go = 1 if s['on'] else 0
        _ch_spring(s['a'], go, 620, 36, h)
        _ch_spring(s['b'], go, 210, 19, h)
        _ch_spring(s['v'], s['volume'], 700, 40, h)
        _ch_spring(s['lag'], s['volume'], 150, 13, h)
        _ch_spring(s['dent'], 1 if s['held'] == 'button' else 0, 520, 19, h)
        x, w = _CH_TABX[s['tab']], _CH_TABW[s['tab']]
        right = x - w > s['l'][0]
        _ch_spring(s['l'], x - w, *((170, 20) if right else (620, 38)), h)
        _ch_spring(s['r'], x + w, *((620, 38) if right else (170, 20)), h)
        for i, q in enumerate(s['n']):
            _ch_spring(q, 1 if i < s['count'] else 0, 130, 15, h)
        _ch_spring(s['mid'], s['count'], 130, 17, h)
        s['pin'] = [_px_one(v + (h / .5 if i < s['code'] else -h / .25)) for i, v in enumerate(s['pin'])]
        s['fuse'] = _px_one(s['fuse'] + (h / .8 if s['code'] > 3 and s['pin'][3] >= 1 else -h / .25))
    return s


def _ch_press(s, k, x):
    if k == 'switch':
        s['on'] = not s['on']
    elif k == 'slider':
        s['volume'] = _px_one((x - 3) / 18)
    elif k == 'button':
        s['press'] = s['t']
        s['saved'] += 1
    elif k == 'tabs':
        s['tab'] = 0 if x < 7.3 else 1 if x < 15.8 else 2
    elif k == 'stepper':
        if x > 17:
            s['count'] = min(4, s['count'] + 1)
        elif x < 5:
            s['count'] = max(1, s['count'] - 1)
    elif k == 'passcode':
        s['code'] = 0 if s['code'] > 3 else s['code'] + 1


def chrome_down(s, x, y):
    """The mouse went down, x and y in characters from the top left. Gives back the name of the control under it, or None."""
    n = 5 if s['tall'] else 4
    r = math.floor(y / n)
    row = y - r * n - (1 if s['tall'] else 0)
    if x < 0 or x >= 24 or y < 0 or r > 5 or row < 0 or row > 2:
        return None
    s['held'] = CHROME[r]
    _ch_press(s, CHROME[r], x)
    return CHROME[r]


def chrome_drag(s, x):
    """The mouse moved while it was down."""
    if s['held'] == 'slider':
        s['volume'] = _px_one((x - 3) / 18)


def chrome_up(s):
    """The mouse was let go."""
    s['held'] = None


# all six at once, on the same beats, over and over
_CH_BEATS = (0, .5, 2, 3.5, 5)
_CH_AUTO = dict(on=(True, False, True, False, True), volume=(.3, .85, .45, 1, .7), tab=(0, 1, 2, 1, 2), count=(1, 2, 3, 4, 3), code=(0, 1, 2, 3, 4))


def chrome_auto(s, t):
    """Plays all six together, an 8 second loop, t seconds in."""
    v = math.fmod(t, 8)
    n = sum(b <= v for b in _CH_BEATS) - 1
    was, beat = _CH_AUTO['volume'][n - 1], math.floor(t / 8) * 5 + n
    if beat != s['beat']:
        s['beat'] = beat
        for k in ('on', 'tab', 'count', 'code'):
            s[k] = _CH_AUTO[k][n]
        s['press'] = s['t'] if n else None
        s['saved'] += 1 if n else 0
    s['held'] = 'button' if n and v - _CH_BEATS[n] < .14 else None
    e = _px_one((v - _CH_BEATS[n]) / 1.1)
    s['volume'] = was + (_CH_AUTO['volume'][n] - was) * e * e * (3 - 2 * e)
    return s


# each one draws in 24 pixels by 6, from line oy down, and gives back its name and what it is set to
def _ch_switch(g, oy, s):
    lit, w, a, b = _px_one(s['a'][0]), abs(s['a'][0] - s['b'][0]), 3 + s['a'][0] * 9, 3 + s['b'][0] * 9
    _ch_well(g, oy, lambda x, y: _ch_rod(x, y, 2.5, 3, 12.5, 3, 2.5), lambda x, y, d: _px_mix(_px_mix(_CH_WELL, _px_mix((24, 120, 56), _CH_GREEN, y / 6), lit), (0, 0, 0), _px_one(1 + d) * .3))
    _ch_metal(g, oy, s['t'], lambda x, y: _ch_join(_ch_ball(x, y, a, 3, 2 - min(.5, w * .9)), _ch_ball(x, y, b, 3, 2 - min(1, w * 1.7)), 4))
    return 'Dark mode', 'On' if s['on'] else 'Off'


def _ch_slider(g, oy, s):
    h, w = 3 + s['v'][0] * 18, max(-5, min(5, (s['v'][0] - s['lag'][0]) * 18))
    _ch_well(g, oy, lambda x, y: _ch_rod(x, y, 1.2, 3, 22.8, 3, .9), (66, 66, 72))
    _ch_metal(g, oy, s['t'], lambda x, y: _ch_join(_ch_rod(x, y, 1.2, 3, h, 3, .95), _ch_join(_ch_ball(x, y, h, 3, 2.1 - abs(w) * .1), _ch_ball(x, y, h - w, 3, 1.4 - abs(w) * .1), 3), 2.6))
    return 'Volume', '{}%'.format(_tc_near(s['volume'] * 100))


def _ch_button(g, oy, s):
    d, u = s['dent'][0], 9 if s['press'] is None else s['t'] - s['press']

    def wave(x, y):
        r = math.hypot(x - 12, (y - 3) * 1.4)
        return math.sin(r * 1.1 - u * 17) * .8 * math.exp(-u * 2.3) * _px_one(u * 18 - r + 2) if u < 1.4 else 0
    _ch_metal(g, oy, s['t'], lambda x, y: _ch_rod(x, y, 2.7 + d * .9, 3, 21.3 - d * .9, 3, 2.5 - d * .5), 2.7, wave, lambda x: _px_one((3.6 - abs(x - 12)) / 1.4) * .85)
    g.say(10, oy // 2 + 1, 'Save', _CH_INK)
    return 'Settings', 'Saved' if u < 9 else 'Not saved'


def _ch_tabs(g, oy, s):
    _ch_well(g, oy, lambda x, y: _ch_rod(x, y, 2.5, 3, 21.5, 3, 2.5), _CH_WELL)
    a, b = s['l'][0], s['r'][0]
    thin, L = 2.45 * max(.45, min(1, 6.4 / max(.1, b - a))), a + 2
    R = max(L + .1, b - 2)
    _ch_metal(g, oy, s['t'], lambda x, y: _ch_rod(x, y, L, 3, R, 3, 2.45 - (2.45 - thin) * math.sin(_px_one((x - L) / (R - L)) * math.pi)), 2.5, None, lambda x: .85 if a + .6 < x < b - .6 else 0)
    for i, n in enumerate(_CH_TABS):
        x = math.floor(_CH_TABX[i] - len(n) / 2 + .5)
        g.say(x, oy // 2 + 1, n, _CH_INK if a < x + 1 and b > x + len(n) - 1 else (190, 190, 196))
    return 'Range', _CH_TABS[s['tab']]


def _ch_stepper(g, oy, s):
    x0 = 12 - (s['mid'][0] - 1) * 2
    on = [(x0 + (i - 1 + max(0, min(1.3, q[0])) if i else 0) * 4, q[0]) for i, q in enumerate(s['n'])]
    on = [(cx, 2.2 * max(0, min(1.12, .35 + v * .65))) for i, (cx, v) in enumerate(on) if v >= .03 or not i]

    def shape(x, y):
        d = 99
        for cx, r in on:
            d = _ch_join(d, _ch_ball(x, y, cx, 3, r), 1.1)
        return d
    _ch_metal(g, oy, s['t'], shape, 2.3)
    g.say(1, oy // 2 + 1, '−', _CH_WHITE if s['count'] > 1 else (96, 96, 100))
    g.say(22, oy // 2 + 1, '+', _CH_WHITE if s['count'] < 4 else (96, 96, 100))
    return 'Guests', str(s['count'])


def _ch_passcode(g, oy, s):
    # a drop lands in each ring. After the fourth they run together into one bar
    X, f, drops = (3, 9, 15, 21), s['fuse'], []
    e = f * f * (3 - 2 * f)
    for i, cx in enumerate(X):
        v = s['pin'][i]
        if v < .5:
            for y in range(12):
                for x in range(10):
                    if abs(math.hypot(x - 4.5, y - 5.5) - 3.9) < .5:
                        g.dot(cx * 2 - 5 + x, oy * 2 + y, (142, 148, 164))
        if v > 0:
            w, z = _px_one(v / .55), _px_one((v - .55) / .45)
            drops.append((cx, -2 + 5 * w * w, 1.5 if v < .55 else 1.5 + .6 * z + math.sin(z * math.pi) * .5))

    def shape(x, y):
        d = 99
        for cx, cy, r in drops:
            d = _ch_join(d, _ch_ball(x, y, cx, cy, r), .6 + e * 4)
        return _ch_join(d, _ch_rod(x, y, 3, 3, 21, 3, 2.5 * e + math.sin(f * math.pi) * .2), 1.5) if f > 0 else d
    if s['pin'][0] > 0:
        _ch_metal(g, oy, s['t'], shape, 2.5, lambda x, y: math.sin(math.hypot(x - 12, y - 3) * 1.1 - f * 12) * .6 * (1 - f) if 0 < f < 1 else 0)
    return 'Passcode', 'Unlocked' if f > .75 else '{} of 4'.format(s['code'])


_CH_DRAW = dict(switch=_ch_switch, slider=_ch_slider, button=_ch_button, tabs=_ch_tabs, stepper=_ch_stepper, passcode=_ch_passcode)


def chrome_lines(s, focus=None, bg=(40, 40, 40), color=True):
    """The controls as they are now: 29 lines, 47 wide, or 23 lines if tall was False. focus is the number of the one to light up."""
    def draw(g, y, n, i):
        k = CHROME[i]
        a, b = _CH_DRAW[k](g, y * 2, s)
        done = (k == 'button' and s['press'] is not None) or (k == 'passcode' and s['fuse'] > .75)
        g.say(30, y + 1, a, _CH_GREEN if focus == i else None)
        g.say(31 + len(a), y + 1, '' if k == 'button' and s['press'] is None else b, _CH_GREEN if done else _CH_DIM)
    return _sheet_stack(CHROME, s['tall'], draw).lines(bg, color)


def _chrome_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('Six controls made of liquid metal. They play until you touch one. Click them, and drag the slider.\n\n  cli-kit chrome\n\nKeys: tab picks a control, space presses it, the arrows change it, and q quits.')
        return 0
    if not _tc_ok('chrome', 47):
        return 1
    if _tc_size()[1] < 24:
        print('cli-kit chrome needs a terminal at least 24 lines tall.', file=sys.stderr)
        return 1
    tall, color = _tc_size()[1] > _SHEET_TALL, _tc_mode()
    with _TouchStage(_SHEET_TALL if tall else 23, colors=True) as st:
        s, bg, focus, code, let = chrome_start(tall=tall), st.base['bg'] if st.base else (40, 40, 40), None, None, None
        auto = last = tick = time.time()
        while code is None:
            now = time.time()
            if auto:
                chrome_auto(s, now - auto)
            if let and now >= let:
                let = chrome_up(s)
            chrome_step(s, now - last)
            last = now
            st.draw(chrome_lines(s, focus, bg, color))
            tick = max(time.time(), tick + 1 / 30)
            for e in st.events(tick):
                if auto and e['t'] in ('down', 'key'):
                    auto = 0
                    chrome_up(s)
                if e['t'] == 'down':
                    focus = None
                    chrome_down(s, e['x'] + .5, e['y'])
                elif e['t'] == 'drag':
                    chrome_drag(s, e['x'] + .5)
                elif e['t'] == 'up':
                    chrome_up(s)
                elif e['t'] == 'key':
                    key, k = e['k'], None if focus is None else CHROME[focus]
                    by = 1 if key in ('right', 'up') else -1
                    if key in ('int', 'q', 'esc'):
                        code = 130 if key == 'int' else 0
                        break
                    if key == '\t':
                        focus = 0 if focus is None else (focus + 1) % 6
                    elif k and key in ('space', 'enter'):
                        if k == 'button':
                            s['held'], let = 'button', time.time() + .12
                        _ch_press(s, k, 3 + s['volume'] * 18 if k == 'slider' else (11, 20, 3)[s['tab']] if k == 'tabs' else 21 if k == 'stepper' else 10)
                    elif k and key in ('left', 'right', 'up', 'down'):
                        if k == 'slider':
                            s['volume'] = _px_one(s['volume'] + by * .05)
                        elif k == 'tabs':
                            s['tab'] = max(0, min(2, s['tab'] + by))
                        elif k == 'stepper':
                            _ch_press(s, k, 21 if by > 0 else 0)
                        elif k == 'switch':
                            s['on'] = by > 0
        st.last = chrome_lines(s, focus, bg, color)
    return code


# action: six action spinners, three rows each

_AC_WIDE, _AC_DONE, _AC_FULL, _AC_TAU = 17, .6, 4.6, math.pi * 2
_AC_WHITE, _AC_RED, _AC_BLUE, _AC_ORANGE, _AC_GREEN, _AC_GOLD = (255, 255, 255), (255, 46, 52), (40, 120, 255), (255, 150, 44), (48, 209, 88), (255, 205, 66)
_AC_INK = {'#': (244, 240, 228), 'r': _AC_RED, 'g': _AC_GREEN, 'k': (24, 22, 26), 'b': (70, 150, 255)}
_AC_REELS = (('.###.', '#k#k#', '#####', '.###.', '.#.#.'), ('..g..', '.ggg.', '.g...', '...g.', '.ggg.'), ('rrrrr', '...rr', '..rr.', '.rr..', '.rr..'), ('.....', '.###.', '##b##', '.###.', '.....'))


def _ac_plot(s, oy, fn):
    """A picture made of dots. A fourth number says which dots win when a character has more than one color."""
    for y in range(12):
        for x in range(_AC_WIDE * 2):
            k = fn(x - 16.5, y - 5.5)
            if k:
                s.dot(x, oy * 2 + y, k, k[3] if len(k) > 3 else 0)


def _ac_halves(s, oy, g):
    for i, c in enumerate(g):
        if c:
            s.px(i % _AC_WIDE, oy + i // _AC_WIDE, c)


def _ac_plane(s, oy, t, u):
    # it flies at the cloud, bounces off, and tumbles. When the upload is done, it goes in
    one, mix, lap, hit, hyp = _px_one, _px_mix, 2, 1.05, math.hypot

    def where(s):
        q = s % lap
        if q < hit:
            p = q / hit
            return -21 + 19 * p * (.6 + .4 * p), _tc_near(2 - math.sin(p * 2.2) * 2.6) + .5, 0
        v = (q - hit) / (lap - hit)
        return -2 - 11 * v, .5 - 5 * v + 15 * v * v, -7 * v
    q, m, home = t % lap, where(t), 0
    bump = one(1 - (q - hit) / .35) if u < 0 and q >= hit else 0
    if u >= 0:
        f, home = where(t - u), _px_ease(one(u / .5))
        m = f[0] + (9 - f[0]) * home, _tc_near(f[1] - .5 + (.5 - f[1]) * home) + .5, f[2] * (1 - home)
    ca, sa, push = math.cos(m[2]), math.sin(m[2]), bump * 1.1 * math.cos(bump * 5)
    sky = mix((196, 202, 216), _AC_RED, bump) if u < 0 else mix((196, 202, 216), _AC_GREEN, one((u - .35) / .2))

    def dot(x, y):
        cx = x - push
        if (5 < cx < 14.4 and 1 < y < 4.8) or hyp(cx - 5, y - 2.4) < 2.5 or hyp(cx - 9, y + 1) < 3.85 or hyp(cx - 13.6, y - 1.5) < 3.4:
            return tuple(sky) + (1,)
        if u >= .5:
            return None
        dx, dy = x - m[0], y - m[1]
        a, b = dx * ca + dy * sa, abs(dy * ca - dx * sa)
        if -4 < a < 4.2 and b < (4.4 - a) * .44:
            return None if a < .6 and b < .55 else _AC_WHITE + (2,)
        return (118, 118, 126) if u < 0 and q < hit and -13 < a < -5 and b < .5 and math.floor(x + t * 30) % 4 < 2 else None
    _ac_plot(s, oy, dot)


def _ac_coin(s, oy, t, u):
    # it turns over and over, and lands on whatever it likes: no, no, yes, no. When the test is done, it lands on yes
    one, lap = _px_one, 2

    def land(n):
        return n * 4 + (1 if n % 4 == 2 else 0)

    def out(v):
        return 1 - (1 - v) * (1 - v)

    def turn(s):
        n = math.floor(s / lap)
        return land(n - 1) + (land(n) - land(n - 1)) * out(one((s - n * lap) / 1.3))
    q = t % lap
    h, here = turn(t), 1 - q / .15 if q < .15 and t > lap else one((q - 1.05) / .2)
    if u >= 0:
        start = turn(t - u)
        h, here = start + (math.ceil((start + 1) / 2) * 2 + 1 - start) * out(one(u / .6)), one((u - .35) / .2)
    yes, c = _tc_near(h) % 2 == 1, math.cos(h * math.pi)
    wide, k = max(.2, abs(c)), _px_mix(_AC_GOLD, _AC_GREEN if yes else _AC_RED, here)

    def dash(a, y, x0, y0, x1, y1):
        p = one(((a - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2))
        return math.hypot(a - x0 - (x1 - x0) * p, y - y0 - (y1 - y0) * p)

    def dot(x, y):
        a = x / wide
        if math.hypot(a, y) > 5.95:
            return None
        if here > .5 and (min(dash(a, y, -2.6, .4, -.8, 2.2), dash(a, y, -.8, 2.2, 2.8, -2)) < .75 if yes else min(dash(a, y, -2.5, -2.5, 2.5, 2.5), dash(a, y, 2.5, -2.5, -2.5, 2.5)) < .5):
            return None
        return _px_mix(k, _AC_WHITE, one(1 - abs(a + y * .7 - c * 9) / 2.4) * .8 * (1 - here))
    _ac_plot(s, oy, dot)


def _ac_hypnosis(s, oy, t, u):
    q = t % 2.6
    split, shut = math.sin(q / .22 * math.pi) if u < 0 and t > 2 and q < .22 else 0, 1 if u < 0 else 1 - _px_ease(_px_one(u / .6))

    def on(x, y):
        return math.sin(math.atan2(y * 1.25, x) + math.hypot(x, y * 1.25) * 1.02 - t * 6.5) > .1

    def dot(x, y):
        if math.hypot(x / 17, y / 6.1) > max(.09, shut):
            return None
        if shut <= .09:
            return _AC_WHITE
        if split > .15:
            a, b = on(x - 2 * split, y), on(x + 2 * split, y)
            return _AC_WHITE if a and b else _AC_RED if a else _AC_BLUE if b else None
        return _AC_WHITE if on(x, y) else None
    _ac_plot(s, oy, dot)


def _ac_slots(s, oy, t, u):
    mix, one, w = _px_mix, _px_one, _AC_WIDE
    n = math.floor(t / 2.4)
    q, g, flash = t - n * 2.4, [None] * (w * 6), one(1 - (u - _AC_DONE) / .5) if u >= _AC_DONE else 0

    def spin(q, end, to):
        if q < end:
            return to - (end - q) * 13
        return to + (math.sin((q - end) / .22 * math.pi) * -.16 if q - end < .22 else 0)

    def ink(v, x):
        r = v % 6
        ch = _AC_REELS[v // 6 % 4][r][x] if r < 5 else '.'
        return None if ch == '.' else _AC_INK[ch]
    for i, stop in enumerate((.8, 1.15, 1.6)):
        if u < 0:
            hit = (n * 3 + 1) % 4
            pos = spin(q, stop, 40 + (hit if i < 2 else hit + 1))
            if q > 2.1:
                pos += ((q - 2.1) / .3) ** 2 * .3
        else:
            pos = spin(u, .2 + i * .18, 40)
        for y in range(6):
            a = math.floor(pos * 6 + y)
            plate = mix(mix((66, 66, 72), (44, 44, 48), abs(y - 2.5) / 2.5), _AC_GOLD, flash * .75)
            for x in range(5):
                g[y * w + i * 6 + x] = mix(ink(a, x) or plate, ink(a + 1, x) or plate, pos * 6 + y - a)
    _ac_halves(s, oy, g)


def _ac_light(x, y, t, u):
    """The siren's light at a pixel: a cone on each side that opens as it goes, one red and one blue."""
    face, far = math.cos(t * 3.9) * (1 if x > 8 else -1), abs(x - 8)
    if u > .4 or far < 2.5:
        return None
    k = abs(face) ** 1.3 * math.exp(-far / 17) * _px_one(1.3 + far * .16 - abs(y - 2) * .62) * .72 * (1 if u < 0 else 1 - u / .4)
    return None if k < .03 else (_AC_RED if face > 0 else _AC_BLUE, k)


def _ac_siren(s, oy, t, u):
    mix, w, g = _px_mix, _AC_WIDE, []
    ok, a = 0 if u < 0 else _px_ease(_px_one(u / .4)), t * 3.9
    front = mix(mix(_AC_BLUE, _AC_RED, .5 + .5 * math.sin(a)), _AC_GREEN, ok)
    for y in range(6):
        for x in range(s.cols):
            c = _ac_light(x, y, t, u)
            if c:
                s.px(x, oy + y, *c)
    for y in range(6):
        for x in range(w):
            dx = x - 8
            if y < 4 and abs(dx) <= (2 if y else 1):
                g.append(mix(front, _AC_WHITE, _px_one(1 - math.hypot(dx - math.cos(a) * 1.6 * (1 - ok), y - 2) / 1.7) * .85))
            elif y > 3 and abs(dx) <= 3:
                g.append((196, 198, 206) if y == 4 else (120, 122, 132))
            else:
                g.append(None)
    _ac_halves(s, oy, g)


def _ac_chair(s, oy, t, u):
    one = _px_one
    turn, go = t * 7 if u < 0 else (t - u) * 7 + 7 * .4 * (1 - (1 - one(u / .6)) ** 2), 1 if u < 0 else 1 - one(u / .6)
    hop, seat = max(0, math.sin(t * 14)) * 1.1 * go, _AC_ORANGE + (2,)

    def dot(x, y):
        r = math.hypot(x / 9.6, y / 6)
        if .83 < r <= 1.01:
            return None if (math.atan2(y / 6, x / 9.6) + turn) % (_AC_TAU / 10) < .17 else (150, 152, 164)
        if y > 4.4 and abs(abs(x) - 10.6 - (y - 4.4) * .6) < 1:
            return 110, 112, 122
        if r > .83:
            return None
        cy = y + hop - .1 + x * .06 * go
        if (-5 < x < -3 and -3.6 < cy < 1.2) or (-3 <= x < 3.4 and -.2 < cy < 1.7) or (1 < x < 3 and -2.4 < cy < -1.2):
            return seat
        return _AC_WHITE + (1,) if (abs(x + .5) < .8 and 1.7 <= cy < 3) or (abs(x + .5) < 3.1 and 3 <= cy < 4) else None
    _ac_plot(s, oy, dot)


_AC_DRAW = dict(plane=_ac_plane, coin=_ac_coin, hypnosis=_ac_hypnosis, slots=_ac_slots, siren=_ac_siren, chair=_ac_chair)
_AC_TEXT = dict(plane=('Retrying the upload', 'Uploaded'), coin=('Running the flaky test', 'It passed'), hypnosis=('Thinking', 'Got it'), slots=('Coding', 'It works'), siren=('Production is down', 'Back up'), chair=('Refactoring', 'Never mind'))
_AC_NAMES = dict(plane='paper plane', coin='coin toss', chair='office chair')
ACTIONS = list(_AC_DRAW)


def _ac_put(s, row, oy, kind, t, text=None, said=None, end=None):
    u = t - end if end is not None and t >= end else -1
    _AC_DRAW[kind](s, row * 2 + oy, t, u)
    if u >= _AC_DONE:
        s.say(22, row + 1, '✔', _AC_GREEN)
        s.say(24, row + 1, _AC_TEXT[kind][1] if said is None else said, _AC_WHITE)
    else:
        s.say(22, row + 1, _AC_TEXT[kind][0] if text is None else text, _AC_WHITE)


def action_lines(kind, t, text=None, said=None, end=None, bg=(40, 40, 40), color=True):
    """One action spinner as three lines, 47 wide, t seconds in. end is when the job was done, and said is what it says then."""
    s = _Sheet(47, 3)
    _ac_put(s, 0, 0, kind, t, text, said, end)
    return s.lines(bg, color)


def action_all(t, tall=True, bg=(40, 40, 40), color=True):
    """All six, one under the other, each with its name on top. They run together, and they are done together."""
    s = _Sheet(47, 30 if tall else 23)
    for i, k in enumerate(ACTIONS):
        if tall:
            s.say(0, i * 5, _AC_NAMES.get(k, k), _AC_WHITE)
        _ac_put(s, i * (5 if tall else 4) + (1 if tall else 0), 1 if tall else 0, k, t, None, None, _AC_FULL)
    return s.lines(bg, color)


def action_spin(kind, text=None, **o):
    """Starts one, and gives back a function that stops it: stop('Back up')."""
    if kind not in _AC_DRAW:
        raise ValueError('No action spinner called "{}". Try one of these: {}'.format(kind, ', '.join(ACTIONS)))
    if not sys.stdout.isatty() or _tc_size()[0] < 47:
        print(text or _AC_TEXT[kind][0])
        return lambda said=None: print(said or _AC_TEXT[kind][1])
    t0, state, st = time.time(), dict(end=None, said=None), _PxStrip(3)
    o = dict(dict(color=_tc_mode()), **o)
    st.__enter__()

    def run():
        while True:
            t = time.time() - t0
            st.draw(action_lines(kind, t, text, state['said'], state['end'], **o))
            if state['end'] is not None and t > state['end'] + 1.6:
                return
            time.sleep(1 / 30)
    th = threading.Thread(target=run, daemon=True)
    th.start()

    def stop(said=None):
        state['said'] = said
        state['end'] = time.time() - t0
        th.join()
        st.__exit__()
    return stop


def _action_main(args):
    kind, cmd = args[0] if args else None, args[1:]
    if kind in ('--help', '-h'):
        print('Six action spinners: {}.\n\n  cli-kit action                      all six\n  cli-kit action slots npm test       runs it, and the reels line up when it is done'.format(', '.join(ACTIONS)))
        return 0
    if not kind:
        tall = _tc_size()[1] > 30
        return _sheet_run('action', [], 30 if tall else 23, 47, 0, 7.4, lambda t, p, end, ok, bg, color: action_all(t, tall, bg, color))
    if kind not in _AC_DRAW:
        print('No action spinner called "{}". Try one of these: {}'.format(kind, ', '.join(ACTIONS)), file=sys.stderr)
        return 1
    if not cmd:
        return _sheet_run('action', [], 3, 47, 0, 7.4, lambda t, p, end, ok, bg, color: action_lines(kind, t, None, None, _AC_FULL, bg, color))
    return _sheet_run('action', cmd, 3, 47, 1.8, None, lambda t, p, end, ok, bg, color: action_lines(kind, t, None, None, end if ok else None, bg, color))


# galaxy: a download that flies you to a galaxy

_GX_WHITE, _GX_DIM, _GX_SKY, _GX_VIOLET, _GX_MB, _GX_OVER = (255, 255, 255), (150, 150, 150), (120, 190, 255), (150, 130, 255), 1e6, 6.3


def _gx_rnd(n):
    v = math.sin(n * 127.1 + 311.7) * 43758.5453
    return v - math.floor(v)


def _gx_size(n):
    if n >= 1e9:
        return '{:.1f} GB'.format(_tc_near(n / 1e8) / 10)
    if n >= 1e8:
        return '{} MB'.format(_tc_near(n / _GX_MB))
    return '{:.1f} MB'.format(_tc_near(n / 1e5) / 10) if n >= _GX_MB else '{} KB'.format(_tc_near(n / 1000))


def galaxy_start():
    """A sky full of stars."""
    return dict(t=0, v=0, go=0)


def galaxy_step(s, dt, speed):
    """Moves through the stars. speed is in bytes a second: a phone signal is a stroll, and 100 MB a second is flat out."""
    to = _px_one(math.log1p(speed / 4e5) / math.log1p(250))
    s['v'] += (to - s['v']) * (1 - math.exp(-dt * (3.4 if to > s['v'] else 6)))
    s['go'] += (.012 + s['v'] ** 2.2 * 1.5) * dt
    s['t'] += dt
    return s


def galaxy_lines(s, name='demo.mov', got=0, size=None, speed=0, lost=False, end=None, bg=(40, 40, 40), color=True):
    """The flight: 21 lines, 43 wide. got and size are bytes, and end is how long ago it finished, or None."""
    g, mix, one, rnd, cx, cy = _Sheet(43, 21), _px_mix, _px_one, _gx_rnd, 42.5, 37.5
    big, fast, t = 0 if end is None else 1 - (1 - one(end / 1.15)) ** 3, s['v'] ** 1.8, s['t']
    for i in range(150):
        z = 1 - ((s['go'] * (.75 + rnd(i) * .5) + rnd(i + 500)) % 1)
        a, off = rnd(i + 900) * math.pi * 2 + i * 2.4, 5 + rnd(i + 77) * 7
        r0, r1 = off / (z + .06), off / (z + .004 + fast * .3 * (1.15 - z) + .06)
        if r1 > 62:
            continue
        ca, sa, n = math.cos(a), math.sin(a), max(1, math.ceil(r0 - r1))
        tint = mix(_GX_SKY if i % 3 else _GX_VIOLET, _GX_WHITE, .25 if i % 5 else 1)
        for j in range(n):
            r, q = r0 - j, 1 - j / n
            x, y = cx + ca * r, cy + sa * r
            if r < 9 or (abs(x - cx) < 15 and abs(y - cy) < 7 and not big) or y > 75:
                continue
            if big and math.hypot((x - cx) * .8, (y - cy) * 1.3) < big * 20 * 1.7:
                continue
            lit = one((r - 7) / 22) * (.35 + .65 * q) * (.55 + .45 * math.sin(t * 2 + i) if fast < .02 else 1)
            if lit > .12:
                g.dot(x, y, mix(bg, mix(tint, _GX_WHITE, q * q * fast), lit))
    if big:
        # you arrive at a galaxy: two arms of stars around a bright middle, turning, faster near the center
        turn, ct, st = (1 - big) * 2.6, math.cos(-.34), math.sin(-.34)

        def glow(x, y):
            dx, dy = (x - 21.25) * 2, (y - 18.75) * 2
            r = math.hypot(dx * ct + dy * st, (dy * ct - dx * st) / .46) / big
            return mix((255, 214, 170), (90, 110, 220), one(r / 16)) + (.42 * (1 - r / 40) ** 2.4,) if r < 40 else None
        g.box(0, 0, 43, 38, glow)
        for i in range(900):
            core, q = i % 10 < 3, rnd(i + 40)
            r = 1 + 8 * q * q if core else 5 + 36 * q ** .8
            arm = rnd(i + 80) * math.pi * 2 if i % 10 == 9 else i % 2 * math.pi + (rnd(i + 80) + rnd(i + 81) - 1) * (3 if core else .62)
            a = arm + math.log(r / 4 + 1) * 2.1 - t * 1.5 / (1 + r * .09) - turn
            u, w = math.cos(a) * r * big, math.sin(a) * r * big * .46
            x, y, far = cx + u * ct - w * st, cy + u * st + w * ct, r / 41
            if y > 75:
                continue
            tint = mix((255, 244, 220), (255, 206, 140), q) if core else (255, 130, 190) if i % 13 == 0 else mix((225, 236, 255), (110, 170, 255) if i % 3 else (180, 140, 255), far)
            g.dot(x, y, mix(bg, tint, (1 if core else 1 - far * .22) * (.82 + .18 * math.sin(t * 2.2 + i * 1.7)) * one(big * 2.5)))
    short = name[:22]
    if not big:
        for y, w, c in ((9, short, None), (10, '{}%'.format(math.floor(min(1, got / size) * 100)) if size else _gx_size(got), _GX_DIM)):
            g.say(_tc_near(21.5 - len(w) / 2), y, w, c)
    if end is not None:
        g.say(0, 20, '✔', (48, 209, 88))
        g.say(2, 20, short)
        w, c = _gx_size(got), _GX_DIM
    else:
        g.say(0, 20, '{} of {}'.format(_gx_size(got), _gx_size(size)) if size else _gx_size(got), _GX_DIM)
        w, c = ('Connection lost', (255, 105, 97)) if lost else (_gx_size(speed) + '/s', None)
    g.say(43 - len(w), 20, w, c)
    return g.lines(bg, color)


def _gx_rate(t):
    # the sample: slow, then fast, then the connection drops for a moment, and then it is back
    if t >= _GX_OVER:
        return 0
    if t < 2.1:
        v = 3 + 4 * t if t < .5 else 5 + 137 * _px_ease((t - .5) / 1.6)
    elif t < 3.05:
        v = 142 + 5 * math.sin(t * 9) if t < 2.9 else 142 * (1 - (t - 2.9) / .15)
    else:
        v = 0 if t < 4.3 else 146 * _px_ease((t - 4.3) / .6) if t < 4.9 else 146 + 5 * math.sin(t * 8)
    return max(0, v) * _GX_MB


_GX_SUM = []


def galaxy_sample(s, t, bg=(40, 40, 40), color=True):
    """A made-up download, t seconds in."""
    if not _GX_SUM:
        _GX_SUM.append(0)
        for i in range(math.ceil(_GX_OVER * 60)):
            _GX_SUM.append(_GX_SUM[-1] + _gx_rate(i / 60) / 60)
    return galaxy_lines(s, 'demo.mov', _GX_SUM[min(len(_GX_SUM) - 1, math.floor(t * 60))], _GX_SUM[-1], _tc_near(_gx_rate(t) / _GX_MB) * _GX_MB, 3.05 < t < 4.3, t - _GX_OVER if t >= _GX_OVER else None, bg, color)


def _gx_fetch(url, fd, st):
    """Downloads into fd. st says how far it is, and it picks up where it left off if the connection drops."""
    import errno
    import ssl
    import urllib.error
    import urllib.request
    tries, same = 0, None
    while tries < 8 and not st['stop']:
        try:
            ask = {'User-Agent': 'cli-kit', 'Accept-Encoding': 'identity'}
            if st['got']:
                ask['Range'] = 'bytes={}-'.format(st['got'])
                if same:
                    ask['If-Range'] = same
            with urllib.request.urlopen(urllib.request.Request(url, headers=ask), timeout=15) as res:
                if st['got'] and res.status != 206:
                    st['got'] = 0
                    os.ftruncate(fd, 0)
                tag, size = res.headers.get('ETag') or '', res.headers.get('Content-Length') or ''
                same = tag if tag.startswith('"') else res.headers.get('Last-Modified')
                if size.isdigit() and int(size) and not res.headers.get('Content-Encoding'):
                    st['size'] = st['got'] + int(size)
                st['lost'] = False
                while not st['stop']:
                    d = res.read1(65536)
                    if not d:
                        break
                    os.lseek(fd, st['got'], os.SEEK_SET)
                    left = memoryview(d)
                    while left:
                        left = left[os.write(fd, left):]
                    st['got'] += len(d)
                    st['seen'].append((time.time(), len(d)))
                    tries = 0
            if st['stop']:
                break
            if st['size'] and st['got'] < st['size']:
                raise OSError('short')
            st['end'] = time.time()
            break
        except urllib.error.HTTPError as e:
            if e.code < 500 or tries >= 7:
                st['bad'] = 'The server said {}{}.'.format(e.code, ' ' + e.reason if e.reason else '')
                break
        except Exception as e:
            if isinstance(getattr(e, 'reason', e), ssl.SSLCertVerificationError):
                st['bad'] = 'Python could not check that the site is who it says it is, so nothing was saved.'
                break
            if getattr(e, 'errno', None) in (errno.EACCES, errno.ENOSPC, errno.EROFS, errno.EIO):
                st['bad'] = str(e)
                break
        st['lost'] = True
        tries += 1
        time.sleep(min(5, .6 * tries))
    st['done'] = True


def _galaxy_main(args):
    from urllib.parse import unquote, urlparse
    if args[:1] and args[0] in ('--help', '-h'):
        print('A download that flies you to a galaxy. The stars go as fast as your connection does.\n\n  cli-kit galaxy https://example.com/demo.mov             saves demo.mov here\n  cli-kit galaxy https://example.com/demo.mov movie.mov   saves it under another name\n  cli-kit galaxy                                          a sample, nothing is downloaded\n\nIf the connection drops, it waits, and picks up where it left off.')
        return 0
    url, to = args[0] if args else None, args[1] if len(args) > 1 else None

    def no(text):
        print(text, file=sys.stderr)
        return 1
    if url:
        try:
            u = urlparse(url)
            fine = u.scheme in ('http', 'https') and bool(u.hostname)
        except ValueError:
            fine = False
        if not fine:
            return no('cli-kit galaxy needs a web address, like https://example.com/demo.mov')
        if not to:
            to = re.sub(r'[\x00-\x1f\x7f\\/]', '', unquote(u.path.rstrip('/').rsplit('/', 1)[-1]))
            to = 'download' if to in ('', '.', '..') else to
        for f in (to, to + '.part'):
            if os.path.exists(f):
                return no('{} is already here. Give it another name: cli-kit galaxy {} name'.format(f, url))
    size = _tc_size()
    tty = sys.stdout.isatty() and size[0] >= 43 and size[1] > 21
    if not url and not tty:
        return no('cli-kit galaxy needs a terminal, at least 43 columns wide and 22 lines tall.')
    bg, color = (_px_window(), _tc_mode()) if tty else (None, None)
    s, st, part = galaxy_start(), dict(got=0, size=None, lost=False, end=None, bad=None, seen=[], stop=False, done=False), None
    if url:
        part = to + '.part'
        try:
            fd = os.open(part, os.O_RDWR | os.O_CREAT | os.O_EXCL | getattr(os, 'O_BINARY', 0), 0o666)
        except OSError as e:
            return no('{} could not be made here: {}'.format(part, e.strerror))
        threading.Thread(target=_gx_fetch, args=(url, fd, st), daemon=True).start()

    def on_int(*_):
        st['stop'] = True

    def saved():
        # it only gets its real name once all of it is here
        if st['end'] and not st['stop']:
            if not os.path.exists(to):
                os.rename(part, to)
                return True
            st['bad'], st['end'] = 'Another {} turned up while it was downloading, so yours is {}.'.format(to, part), None
        elif os.path.exists(part):
            os.remove(part)
        return False
    before, t0, ok = signal.signal(signal.SIGINT, on_int), time.time(), None
    try:
        if tty:
            with _PxStrip(21) as strip:
                last = tick = t0
                while True:
                    now = time.time()
                    if url:
                        seen = st['seen'] = [q for q in st['seen'] if now - q[0] < 1]
                        speed = sum(q[1] for q in seen) / max(.25, min(1, now - t0))
                        if ok is None and (st['done'] or st['stop']):
                            os.close(fd) if st['done'] else None
                            ok = saved()
                        galaxy_step(s, now - last, 0 if ok else speed)
                        strip.draw(galaxy_lines(s, os.path.basename(to), st['got'], st['size'], speed, st['lost'], now - st['end'] if ok else None, bg, color))
                        if ok is False or (ok and (st['stop'] or now - st['end'] > 2.2)):
                            break
                    else:
                        galaxy_step(s, now - last, _gx_rate(now - t0))
                        strip.draw(galaxy_sample(s, now - t0, bg, color))
                        if st['stop'] or now - t0 > _GX_OVER + 2.4:
                            break
                    last, tick = now, max(time.time(), tick + 1 / 30)
                    time.sleep(max(0, tick - time.time()))
        else:
            while not st['done'] and not st['stop']:
                time.sleep(.05)
            ok = saved()
    finally:
        signal.signal(signal.SIGINT, before)
    if st['stop'] and not ok:
        return 130
    if url and not ok:
        return no(st['bad'] or 'The connection did not come back, so nothing was saved.')
    if url and not tty:
        print('Saved {}, {}'.format(to, _gx_size(st['got'])))
    return 0


# glitch: six glitch spinners

_GL_WHITE, _GL_RED, _GL_CYAN, _GL_GOLD, _GL_GREEN, _GL_GRAY = (255, 255, 255), (255, 34, 46), (0, 220, 255), (255, 214, 40), (48, 230, 96), (128, 128, 136)
_GL_AT, _GL_FULL, _GL_DONE = 32, 5.3, .5


def _gl_ease(p):
    return p * p * (3 - 2 * p)


def _gl_seg(x, y, a, b, c, d):
    p = _px_one(((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2 or 1))
    return math.hypot(x - a - (c - a) * p, y - b - (d - b) * p)


# each one gives the color of a dot, from the middle: x is -30 to 30, y is -6 to 6. A fourth number says which color wins in a character
def _gl_eyes(t, u):
    # they read along a line, and jump back
    spot, q, one = (-4, -2, 0, 2, 4), t % 1.7, _px_one
    n = min(4, math.floor(q / .3))
    was = spot[n - 1] if n else 4
    gx = was + (spot[n] - was) * _gl_ease(one((q - n * .3) / .09)) if u < 0 else 0
    wink = 1 - .92 * math.sin(math.pi * one((t % 2.9 - 2.6) / .2)) if u < 0 else 1 - _gl_ease(one(u / .35))

    def eye(x, y):
        s = -1 if x < 0 else 1
        dx = x - s * 15
        if abs(dx) > 13:
            return None
        h = 5.7 * math.sqrt(1 - (dx / 13) ** 2)
        if wink < .12:
            lid = 1 + h * .42
            if abs(y - lid) < .8:
                return _GL_WHITE
            return _GL_WHITE if lid < y < lid + 2.4 and _tc_near(dx) % 5 == 2 else None
        top, low = (-h + one((-s * dx + 4) / 15) * 4) * wink, h * .9 * wink
        return None if y < top or y > low else _GL_WHITE
    return eye, _tc_near(gx / 2) if wink > .5 else None


def _gl_teeth(t, u):
    # the bottom row grinds from side to side
    one, sin, hyp = _px_one, math.sin, math.hypot
    g = 3.4 * sin(t * 6.5) if u < 0 else 3.4 * sin((t - u) * 6.5) * (1 - _gl_ease(one(u / .3)))
    ray, bits = 0 if u < .3 else 5 * sin(math.pi * one((u - .3) / .7)), []
    for i in range(4 if u < 0 else 0):
        a = t * 2.6 + i / 4
        k = math.floor(a)
        m = a - k
        sx = (_el_rnd(k, i) - .5) * 40
        bits.append((sx + (_el_rnd(k, i + 9) - .5) * 26 * m, 1 - 3 * (sx / 29) ** 2 - 9 * m + 15 * m * m))

    def teeth(x, y):
        for px, py in bits:
            if hyp(x - px, y - py) < .9:
                return _GL_GOLD + (4,)
        if ray and ((abs(x + 7) < .6 and abs(y + 2) < ray) or (abs(y + 2) < .6 and abs(x + 7) < ray * 1.6)):
            return _GL_WHITE + (5,)
        v = y - 1 + 3 * (x / 29) ** 2
        if abs(v) > 5.2 * math.sqrt(max(0, 1 - (x / 29.6) ** 2)) or abs(v) < .55:
            return None
        X = x + 3.5 + (g if v > 0 else 0)
        if X % 7 < 1.1:
            return None
        return _GL_GOLD + (3,) if u >= .2 and v < 0 and math.floor(X / 7) == -1 else _GL_WHITE
    return teeth, None


def _gl_fingers(t, u):
    # they drum on the desk, one after another, and the coffee jumps
    one, seg = _px_one, _gl_seg
    if u >= .12:
        pop = 1 + .22 * math.sin(math.pi * one((u - .12) / .25))

        def thumb(x, y):
            x, y = x / pop, (y - 5.5) / pop + 5.5
            if 11.4 < x < 21 and y > -1.4:
                return None if x < 13 else _GL_CYAN + (1,)
            if seg(x, y, 1.5, 1.5, -1.6, -3.8) < 1.9 or seg(x, y, 3.4, 1, .4, -1.4) < 1.6:
                return _GL_WHITE
            for i in range(3):
                if seg(x, y, -5.4 + (1 if i == 2 else 0), .2 + i * 2.5, 3, .2 + i * 2.5) < .95:
                    return _GL_WHITE
            return _GL_WHITE if 3 < x < 11.4 and -1 < y < 6 else None
        return thumb, None
    a, four = 2.1 * t - 4 * (1 - math.exp(-t / 5)), []
    for i in range(4):
        q = (a - i * .12) % 1
        up = _gl_ease(q / .3) if q < .3 else 1 - ((q - .3) / .12) ** 2 if q < .42 else 0
        four.append((-12.5 + i * 8, 5 - up * 5.6, .42 < q < .54))
    jump = 1 if any(f[2] for f in four) else 0

    def fingers(x, y):
        for c, tip, _ in four:
            d, e = abs(x - c), tip - y
            if d < 3 and y > -3.4 and e > 0:
                return None if e < 1.1 and d > 2 else _GL_RED + (5,) if .9 < e < 3 else _GL_WHITE + (3,)
        if abs(x) < 8.6 if y < -4.4 else -13.6 < x < 13.6 if y < -3.4 else y < -1.4 and any(abs(x - f[0]) < 3 for f in four):
            return _GL_WHITE + (2,)
        if seg(x, y, 13, -3.2, 18, -.6) < 1.7 or seg(x, y, 18, -.6, 21.5, 3) < 1.9:
            return _GL_RED + (4,) if seg(x, y, 21, 2.6, 22, 3.6) < 1.1 else _GL_WHITE + (2,)
        Y = y + jump * 1.1
        if -29 < x < -21.5 and -1.6 < Y < 4.9:
            return None if x < -27 and not (abs(Y - 1.6) < 1.9 and not (x > -28 and abs(Y - 1.6) < .9)) else _GL_GOLD + (1,)
        return _GL_GRAY + (0,) if y > 5 else None
    return fingers, None


def _gl_fly(t, u):
    # around and around, and then onto the words, to rub its hands
    one, ease, sin, hyp, seg = _px_one, _gl_ease, math.sin, math.hypot, _gl_seg

    def at(s):
        q = s % 3
        p = 0 if q < 1.9 else ease((q - 1.9) / .2) if q < 2.1 else 1 if q < 2.8 else 1 - ease((q - 2.8) / .2)
        f = (16 * sin(s * 3.1) + 4 * sin(s * 9.7), 3.4 * sin(s * 5.3 + 1) + 1.1 * sin(s * 13), 1.45)
        return [v + ((46, -3.7, 1)[i] - v) * p for i, v in enumerate(f)] + [p]
    m = at(t)
    if u >= 0:
        f, p = at(t - u), ease(one(u / .14))
        m = [f[0] * (1 - p), f[1] * (1 - p), f[2] + (1.45 - f[2]) * p, 0]
    fx, fy, S, down = m
    way = 1 if u >= 0 or at(t + .03)[0] >= fx or down > .9 else -1
    flap, rub = math.floor(t * 24) % 2 and down < .9, sin(t * 34)
    old = [at(t - k * .05) for k in range(2, 9)] if u < 0 and down < .5 else []
    slam = 1 + .5 * (1 - one((u - .14) / .08))

    def fly(x, y):
        if u >= .14:
            a = math.atan2(y, x)
            if hyp(x, y * 1.05) < 3.4 + 2.6 * max(0, sin(a * 7 + 1)) * _el_rnd(math.floor((a + 4) * 3)):
                return _GL_RED + (3,)
            px, py = x / slam, y / slam
            if abs(px) < 11 and abs(py) < 6:
                return _GL_WHITE if abs(px) > 10 or abs(py) > 5 or _tc_near(px - .5) % 3 == 0 or _tc_near(py - .5) % 3 == 0 else None
            return _GL_GOLD + (1,) if 11 <= px < 29.5 and abs(py) < 1.1 else None
        a, b = (x - fx) / S * way, (y - fy) / S
        if hyp(a - 3.4, b) < 1.75:
            return _GL_RED + (3,)
        if (a / 3.6) ** 2 + (b / 1.9) ** 2 < 1:
            return _GL_WHITE + (2,)
        if down > .9:
            if .8 < b < 3 and abs((a + 3) % 2.4 - 1) < .45 and abs(a) < 3:
                return _GL_GRAY + (1,)
            if seg(a, b, 4, 1, 6.6, .4 + rub) < .6 or seg(a, b, 4, 1, 6.6, .4 - rub) < .6:
                return _GL_WHITE + (2,)
        if seg(a, b, -.5, -1.4, -2.5 if flap else -6.4, -5.6 if flap else -2.6) < 1.5:
            return _GL_GRAY + (1,)
        for p in old:
            if hyp(x - p[0], y - p[1]) < .55:
                return _GL_GRAY + (0,)
        return None
    return fly, None


def _gl_wires(t, u):
    # two cut ends jump at each other
    one, sin, hyp, rnd = _px_one, math.sin, math.hypot, _el_rnd
    p, T = 0 if u < 0 else _gl_ease(one(u / .2)), math.floor(t * 12)
    lx, rx = (-8 + 2.2 * sin(t * 7.3)) * (1 - p), (8 + 2.2 * sin(t * 8.9 + 1)) * (1 - p)

    def wave(x, s):
        return (sin(x * .2 * s + t * 9 * s) * 3.1 * (1 - abs(x) / 31) + (1 if s > 0 else -1) * .8) * (1 - p)
    ly, ry, arc, bits = wave(lx, 1), wave(rx, -1), u < 0 and T % 5 != 0, []
    bend = [0 if i in (0, 6) else (rnd(T, i) - .5) * 9 for i in range(7)] + [0]
    for i in range(5 if u < 0 else 0):
        a = t * 1.9 + i / 5
        k = math.floor(a)
        m = a - k
        bits.append(((rnd(k, i) - .5) * 30 * m, -5 * m * rnd(k, i + 5) + 11 * m * m - 1))

    def wires(x, y):
        if u >= .2:
            run = (u - .2) * 90
            if abs(y) < (2.6 if abs(x) < 3 else 1.5):
                return _GL_WHITE + (3,) if abs(abs(x) - run) < 5 else _GL_GREEN + (2,) if abs(x) < run else _GL_RED if x < 0 else _GL_CYAN
            return _GL_GOLD + (1,) if u < .6 and abs(hyp(x, y * 1.6) - run * .5) < .8 and rnd(_tc_near(x), T) < .6 else None
        if arc and lx < x < rx:
            f = (x - lx) / (rx - lx or 1)
            k = math.floor(f * 6)
            if abs(y - (ly + (ry - ly) * f + bend[k] + (bend[k + 1] - bend[k]) * (f * 6 - k))) < 1:
                return _GL_WHITE + (4,)
        for sx, sy in bits:
            if hyp(x - sx, y - sy) < .75:
                return _GL_GOLD + (3,)
        s, end = (1, lx) if x < 0 else (-1, rx)
        d = s * (end - x)
        if d < 0:
            return None
        w = y - wave(x, s)
        if d < 5:
            return _GL_GOLD + (2,) if min(abs(w), abs(w - (5 - d) * .5), abs(w + (5 - d) * .5)) < .55 else None
        return (_GL_RED if x < 0 else _GL_CYAN) if abs(w) < 1.6 else None
    return wires, None


def _gl_call(t, u):
    # it rings, and rings
    one, sin, hyp, q = _px_one, math.sin, math.hypot, t % 1.5
    on = sin(math.pi * one(q / .1) * .5) * one((1 - q) / .08) if u < 0 and q < 1 else 0
    jx, jy, p = sin(t * 41) * 1.5 * on, -abs(sin(t * 27)) * 1.9 * on, 0 if u < 0 else _gl_ease(one(u / .35))
    turn, far = sin(t * 33) * .1 * on - p * .3, 16 + t * 26 % 6
    ca, sa = math.cos(turn), sin(turn)

    def call(x, y):
        X, Y = x - jx - p * 4, y - jy + 2.4 - p * .9
        a, b = X * ca + Y * sa, Y * ca - X * sa
        if (abs(a) < 13 and -2.2 < b < .2) or (abs(abs(a) - 11) < 2.9 and -1.6 < b < 2.8):
            return _GL_WHITE + (2,)
        bx = x - jx * .4
        if y > .6 and abs(bx) < 6.5 + (y - .6) * 1.05:
            return None if 1 < hyp(bx, (y - 3.6) * 1.1) < 2.5 else _GL_RED + (1,)
        r = hyp(x, y * 1.5)
        return _GL_GOLD + (1,) if on > .3 and abs(y) < abs(x) * .27 and 16 < r < 29 and (r - far) % 6 < 1.7 else None
    return call, None


_GL_KINDS = {'eyes': (_gl_eyes, 'Reading it all', 'Read it'), 'teeth': (_gl_teeth, 'Debugging', 'Fixed'), 'fingers': (_gl_fingers, 'Waiting on CI', 'CI passed'), 'fly': (_gl_fly, 'Finding the bug', 'Got it'), 'wires': (_gl_wires, 'Connecting', 'Connected'), 'call': (_gl_call, 'Calling the API', 'It picked up')}
GLITCHES = list(_GL_KINDS)


def _gl_paint(s, row, oy, fn, t, i=0, torn=False, wide=60, iris=(), shaky=1):
    """The shaky pen: 12 dots tall, from fn(x, y). Lines are redrawn 9 times a second, a hair off, and a torn picture slides sideways in strips."""
    T, B, rnd = math.floor(t * 12), math.floor(t * 9), _el_rnd
    for y in range(12):
        off = _tc_near((rnd(T, y // 3 + i * 8) - .5) * 13) if torn else 0
        shake, Y = (rnd(B, y + i * 20) - .5) * .9 * shaky, y - 5.5
        for x in range(wide):
            X = x - 29.5 - off + shake
            k = fn(X, Y)
            if not k and torn:
                k = _GL_RED + (-1,) if fn(X + 3, Y) else _GL_CYAN + (-1,) if fn(X - 3, Y) else None
            if k and (row + ((oy * 2 + y) >> 2), x >> 1) not in iris:
                s.dot(x, (row * 2 + oy) * 2 + y, k, k[3] if len(k) > 3 else 0)


def _gl_put(s, row, oy, kind, t, end=None, text=None, said=None):
    draw, busy, done = _GL_KINDS[kind]
    u, i = t - end if end is not None and t >= end else -1, GLITCHES.index(kind)
    fn, look = draw(t, u)
    iris, torn = set(), u < .16 if u >= 0 else (math.floor(t * 12) + i * 5) % 17 < 2
    # the irises are solid pixels, so they sit on whole characters
    for mid in (7, 22) if look is not None else ():
        for j, line in enumerate(('.rrrr.', 'rrkkrr', 'rrkkrr', '.rrrr.')):
            for k, ch in enumerate(line):
                x, y = mid + (min(1, look) if mid < 15 else max(-1, look)) + k - 2, row * 2 + 2 + j
                if fn(x * 2 + 1 - 30, j * 2 - 3):
                    iris.add((y >> 1, x))
                    if ch == 'r':
                        s.px(x, y, _GL_RED)
    _gl_paint(s, row, oy, fn, t, i, torn, 94 if kind == 'fly' else 60, iris)
    if u >= _GL_DONE:
        s.say(_GL_AT, row + 1, '✔', _GL_GREEN)
        s.say(_GL_AT + 2, row + 1, said or done, _GL_WHITE)
    else:
        s.say(_GL_AT, row + 1, text or busy, _GL_WHITE)


def glitch_lines(kind, t, end=None, text=None, said=None, bg=(40, 40, 40), color=True):
    """One glitch spinner, t seconds in: three lines, 47 wide. kind is one of GLITCHES, and end is when the job was done."""
    s = _Sheet(47, 3)
    _gl_put(s, 0, 0, kind, t, end, text, said)
    return s.lines(bg, color)


def glitch_all(t, bg=(40, 40, 40), color=True, tall=True):
    """All six, one under the other, each with its name on top."""
    s = _Sheet(47, 30 if tall else 23)
    for i, k in enumerate(GLITCHES):
        if tall:
            s.say(0, i * 5, {'wires': 'live wires', 'call': 'missed call'}.get(k, k), _GL_WHITE)
        _gl_put(s, i * 5 + 1 if tall else i * 4, 1 if tall else 0, k, t, _GL_FULL)
    return s.lines(bg, color)


def _glitch_main(args):
    if args[:1] and args[0] in ('--help', '-h'):
        print('Six glitch spinners: {}.\n\n  cli-kit glitch                      all six\n  cli-kit glitch eyes npm test        runs it, and the eyes shut when it is done'.format(', '.join(GLITCHES)))
        return 0
    if not args:
        tall = _tc_size()[1] > 30
        return _sheet_run('glitch', [], 30 if tall else 23, 47, 0, 8, lambda t, p, end, ok, bg, color: glitch_all(t, bg, color, tall))
    kind, cmd = args[0], args[1:]
    if kind not in _GL_KINDS:
        print('No glitch spinner called "{}". Try one of these: {}'.format(kind, ', '.join(GLITCHES)), file=sys.stderr)
        return 1
    return _sheet_run('glitch', cmd, 3, 47, 1.8, 8, lambda t, p, end, ok, bg, color: glitch_lines(kind, t, (end if ok else None) if cmd else _GL_FULL, None, None, bg, color), False)


# animals: six glitch animals

def _an_mix(a, b, p):
    return a + (b - a) * p


def _an_leg(hx, hy, fx, fy, long, bend=1):
    """A leg from hip to foot, with a knee. bend is how far the knee goes, and which way."""
    d = math.hypot(fx - hx, fy - hy) or 1
    h = min(2.6, math.sqrt(max(0, long * long - d * d)) / 2) * bend
    return hx, hy, (hx + fx) / 2 - (fy - hy) / d * h, (hy + fy) / 2 + (fx - hx) / d * h, fx, fy


def _an_on(x, y, l, r):
    return _gl_seg(x, y, l[0], l[1], l[2], l[3]) < r or _gl_seg(x, y, l[2], l[3], l[4], l[5]) < r


# each one gives the color of a dot, from the middle: x is -30 to 30, y is -6 to 6. u is the time since it was done, or -1
def _an_cheetah(t, u):
    # a full gallop: it folds up, and it stretches out
    sin, cos, pi, hyp, seg, one, near, rnd, mix = math.sin, math.cos, math.pi, math.hypot, _gl_seg, _px_one, _tc_near, _el_rnd, _an_mix
    run, a = u < .22, t * 2 * pi * 2.5
    e, stop = cos(a) if run else .1, _gl_ease(one((u - .22) / .3))
    bx = 5 * sin(t * 1.9) + 1 if u < 0 else mix(5 * sin((t - u) * 1.9) + 1, 0, u / .22) if run else 3 * sin(pi * stop) * (1 - stop)
    L, by = 6.6 + 2.3 * e, -.9 - 1.1 * sin(a) if run else -.8
    hip, sh, mid, legs = (bx - L, by + .3), (bx + L, by - .3), (bx, by - .5 + 1.5 * e), []
    for i, off in ((0, 0), (1, .75)):
        f = a - off
        legs.append((_an_leg(sh[0], sh[1] + 1, sh[0] - 1 + 8.6 * cos(f), 5.2 - 4 * max(0, -sin(f)), 9.5, -1) if run else _an_leg(sh[0], sh[1] + 1, sh[0] + (-2.6 if i else .8), 5.2, 6.4, -1), i))
        legs.append((_an_leg(hip[0], hip[1] + 1, hip[0] + 1 - 8.6 * cos(f + .5), 5.2 - 4 * max(0, sin(f + .5)), 9.5, 1) if run else _an_leg(hip[0], hip[1] + 1, hip[0] + (2.4 if i else -1), 5.2, 7, 1), i))
    hx, hy = sh[0] + 4.6, sh[1] - 2.3 + (.5 * sin(a + 1) if run else 0)
    tail = [(hip[0] - 1 - i * (4 if run else 2.6), hip[1] - .6 - i * .3 + (sin(a - i * .9) * 1.3 if run else -i * 1.1 * stop)) for i in range(4)]
    far, still, tape = t * 74, u >= .9, u >= .1

    def cheetah(x, y):
        if hyp(x - hx - .9, y - hy + .4) < .55:
            return None
        if hyp((x - hx) / 1.15, y - hy) < 1.9 or hyp(x - hx - 2.2, y - hy - .6) < 1.15 or hyp(x - hx + 1.1, y - hy + 1.9) < .85:
            return _GL_WHITE + (5,)
        if tape and seg(x, y, sh[0] + 1.6, sh[1] - 2.2, sh[0] + 1.6, sh[1] + 2.4) < .95:
            return _GL_RED + (5,)
        if tape and u < .62:
            k, long, drop = sh[0] - x, min(1, (u - .1) * 6) * 24, one((u - .34) / .28) ** 2
            if 0 < k < long and abs(y - sh[1] + 3.2 + sin(k * .42 - t * 30) * 1.1 - drop * 11) < .7:
                return _GL_RED + (7,)
        d = min(seg(x, y, hip[0], hip[1], mid[0], mid[1]) - .1, seg(x, y, mid[0], mid[1], sh[0], sh[1]))
        if d < 1.9 or seg(x, y, sh[0], sh[1], hx, hy) < 1.2:
            sx, sy = near(x - bx), near(y - by)
            return None if d < 1.3 and (sx + sy * 2) % 5 == 0 and sy % 2 == 0 else _GL_WHITE + (4,)
        for l, i in legs:
            if _an_on(x, y, l, .8 if i else .95):
                return _GL_GRAY + (2,) if i else _GL_WHITE + (3,)
        for i in range(3):
            if seg(x, y, tail[i][0], tail[i][1], tail[i + 1][0], tail[i + 1][1]) < .85:
                return _GL_RED + (3,) if i == 2 else _GL_WHITE + (3,)
        if u < .5:
            for i in range(5 if run else 0):
                v = far * (.9 + i * .13)
                k = math.floor((x + v) / 34)
                if abs(y - (-5.2, -3.2, -.8, 1.8, 3.6)[i]) < .5 and (x + v) % 34 < 5 + 9 * rnd(k, i) and rnd(k, i + 40) < .6:
                    return _GL_GRAY + (0,)
            push = hip[0] + 1 - 6 if run else sh[0] + 3
            for i in range(6):
                l = (t * 3 + i / 6) % 1
                if hyp(x - (push - (1 if run else -.6) * l * 13), y - (5 - 5 * l * rnd(math.floor(t * 3 + i / 6), i))) < .7:
                    return _GL_GOLD + (1,)
        return _GL_GRAY + (0,) if y > 5 and (still or (x + far) % 11 < 8) else None
    return cheetah


def _an_bat(t, u):
    # it flaps about, and comes right at you
    sin, cos, pi, hyp, seg, one, mix = math.sin, math.cos, math.pi, math.hypot, _gl_seg, _px_one, _an_mix
    if u >= .14:
        # it hangs up
        v = u - .14
        sway, wrap = .3 * sin(v * 13) * max(0, 1 - v / .7), _gl_ease(one(v / .3))

        def asleep(x, y):
            if y < -5 and abs(x) < 17:
                return _GL_GRAY + (1,)
            X = x - sway * (y + 5) * 1.5
            if hyp(abs(X) - 1.6, y + 4.5) < .8:
                return _GL_GRAY + (2,)
            if y > 2:
                if hyp(abs(X) - 1.5, y - 3.5) < .55:
                    return None
                return _GL_WHITE + (5,) if hyp(X / 1.75, y - 3.2) < 1.8 or seg(X, y, -2, 4, -2.8, 5.8) < .85 or seg(X, y, 2, 4, 2.8, 5.8) < .85 else None
            w = mix(13, 6, wrap) * (1 - .3 * ((y + 1.5) / 2.7) ** 2 if y < -1.5 else 1 - .45 * ((y + 1.5) / 3.5) ** 2)
            return _GL_GRAY + (4,) if abs(X) < w and y > -4.2 and not (abs(X) < .6 and y > -3) else None
        return asleep
    q = (t + .5) % 2.15
    close = sin(pi * (q - 1.2) / .65) ** 1.4 if 1.2 < q < 1.85 else 0
    S, bx, by = .92 + 1.25 * close, (12 * sin(t * 2.35) + 3 * sin(t * 5.9)) * (1 - close), 1.6 * sin(t * 4.3 + 1) * (1 - close) + .7 * close
    w = t * 2 * pi * 3.4
    up, tip, tilt, jaw = sin(w), sin(w - .9), .16 * cos(t * 2.35) * (1 - close), close > .35
    ca, sa, reach = cos(tilt), sin(tilt), 15.5 - 2.2 * max(0, -up)

    def bat(x, y):
        X, V = (x - bx) / S, (y - by) / S
        a, b = X * ca + V * sa, V * ca - X * sa
        m = abs(a)
        if hyp(m - (1.3 if jaw else 1.1), b + .55) < (.62 if jaw else .5):
            return _GL_RED + (6,) if jaw else None
        if jaw and hyp(a / 1.4, b - 1.15) < .85:
            return _GL_WHITE + (6,) if abs(m - .75) < .32 and b < 1.4 else None
        if (m < 2.7 and -4.4 < b < -1 and abs(m - 1.7) < (b + 4.4) * .42) or hyp(a / 1.12, b * .95) < 2.6:
            return _GL_WHITE + (5,)
        if m < 1.8 or m > reach:
            return None
        f = (m - 1.8) / (reach - 1.8)
        top = -(up * 5 * (f / .45) if f < .45 else mix(up * 5, tip * 4.2 - 1, (f - .45) / .55)) - .6
        if not top < b < top + 5.2 * (1 - f) ** .8 + .7 + .9 * abs(sin(f * pi * 3)):
            return None
        return _GL_WHITE + (4,) if b < top + 1.1 or abs(f * 3 % 1 - .02) < .07 else _GL_GRAY + (3,)
    return bat


def _an_shark(t, u):
    # the fin first, then all of it
    sin, cos, pi, hyp, one, rnd, mix, near, floor = math.sin, math.cos, math.pi, math.hypot, _px_one, _el_rnd, _an_mix, _tc_near, math.floor
    n, q = floor(t / 2.05), t % 2.05
    way, calm = -1 if n % 2 else 1, 1 if u < 0 else 1 - _gl_ease(one(u / .85))
    tw = t if u < 0 else t - u + (u - u * u / 1.7 if u < .85 else .425)

    def sea(x):
        return 3.7 + (.35 + .5 * calm) * sin(x * .33 + tw * 6) + .35 * calm * sin(x * .8 - tw * 9)

    def body(x, y, cx, cy, turn, wide, beat):
        ca, sa = cos(turn), sin(turn)
        a, b = (x - cx) * ca + (y - cy) * sa, (y - cy) * ca - (x - cx) * sa
        v = b - (sin(beat) * .012 * a * a if a < 0 else 0)
        if hyp(a - 7.2, v + 1.2) < .55 or (abs(v) < 1.2 and abs(a - 3) < .5):
            return None
        if wide > .1 and a > 4.5 and v > .2:
            g = .2 + (a - 4.5) * .5 * wide
            return _GL_WHITE + (6,) if (g < v < g + 1.5 and a < 10.4) or (v <= g and v < .9 and a < 10.5 and floor(a) % 2 == 0) else None
        if abs(a) < 13 and abs(v) < 3.1 * math.sqrt(max(0, 1 - (a / (12.5 if a > 0 else 13.5)) ** 2)) * (.72 if a < -6 else 1):
            return _GL_WHITE + (6 if v > .9 and a > -7 else 5,)
        if -3.4 < a < 2 and -2.4 - (2 - a) * .72 < v < -2 and a > -3.4 + (v + 6) * -.25:
            return _GL_WHITE + (5,)
        if .5 < a < 4 and 1.8 < v < 2 + (4 - a) * .9:
            return _GL_GRAY + (5,)
        return _GL_WHITE + (5,) if -16 < a < -11 and abs(abs(v) - (-11 - a) * .95) < 1.15 else None
    if u >= .12:
        v = u - .12
        k = _gl_ease(one(v / .25))
        cx, cy, thrash = mix(-6, -3.4, k), mix(-1.5, 1.1, k) + 1.1 * sin(v * 14) * max(0, 1 - v / .7) ** 2, .22 * sin(v * 30) * max(0, 1 - v / .6)
        fx, fy = cx + 14.5, cy - 1.2 + thrash * 14
        wet = [(cx + 9 + (rnd(i, 3) - .4) * 60 * v, 2 - 30 * v * (.5 + rnd(i, 4) * .5) + 62 * v * v) for i in range(8 if v < .45 else 0)]

        def caught(x, y):
            s = sea(x)
            if y < s:
                c = body(x, y, cx, cy, -.1 + thrash, 0, 0)
                if c:
                    return c
                if hyp((x - fx) / 3.2, (y - fy) / 1.5) < 1 or (fx + 2 < x < fx + 5.4 and abs(y - fy) < (x - fx - 1.8) * .62):
                    return _GL_RED + (4,)
                return _GL_CYAN + (3,) if any(hyp(x - px, y - py) < .75 for px, py in wet) else None
            return _GL_CYAN + (1,) if abs(y - s) < .75 or (y > 5 and (near(x) + 2) % 7 < 3) else None
        return caught
    dive, leap = one((q - .72) / 1.2), .72 < q < 1.92
    cx, cy, turn = mix(-13, 20, dive), 10 - 10.2 * 4 * dive * (1 - dive), -math.atan2(46 * (1 - 2 * dive), 35) * .62 if leap else 0
    wide = sin(pi * one((dive - .18) / .52)) if leap else 0
    fin, hide, fp = mix(-27, 0, one(q / .74)) + 1.6 * sin(q * 13), 6 * one((q - .6) / .2) + 5 * one((.14 - q) / .14), one((q - .6) / 1.15)
    fx, fy, ft = mix(0, 35, fp), 9 - 11.8 * 4 * fp * (1 - fp), -math.atan2(47 * (1 - 2 * fp), 33) * .7
    fc, fs, wet = cos(ft), sin(ft), []
    for at, px in ((.76, -13), (1.62, 14)):
        l = q - at
        if 0 < l < .5:
            wet += [(px + (rnd(i + n * 9, int(at * 50)) - .5) * 46 * l, 3 - (16 + 14 * rnd(i, 5)) * l + 48 * l * l) for i in range(9)]

    def shark(x0, y):
        x, s = x0 * way, sea(x0)
        if y < s:
            if q > .6 and fp < 1:
                a, b = (x - fx) * fc + (y - fy) * fs, (y - fy) * fc - (x - fx) * fs
                if hyp(a / 2.7, b / 1.35) < 1 or (-4.6 < a < -1.8 and abs(b) < (-1.6 - a) * .65):
                    return _GL_RED + (8,)
            if leap:
                c = body(x, y, cx, cy, turn, wide, t * 26)
                if c:
                    return c
            elif y > -3.6 + hide and -5 + (s - y) * .32 < x - fin < 5 - (s - y) * .98:
                return _GL_WHITE + (4,)
            return _GL_CYAN + (3,) if any(hyp(x - qx, y - qy) < .75 for qx, qy in wet) else None
        if abs(y - s) < .75:
            return _GL_WHITE + (1,) if not leap and abs(x - fin) < 7 and x < fin + 3 else _GL_CYAN + (1,)
        return _GL_CYAN + (0,) if y > s + 1 and (near(x0 + tw * 16) + near(y) * 5) % 13 < 3 else None
    return shark


def _an_python(t, u):
    # it goes where its head went, over itself
    sin, pi, hyp, seg, floor = math.sin, math.pi, math.hypot, _gl_seg, math.floor
    if u >= .12:
        v = u - .12
        sit, hy, out = min(1 + .35 * sin(v * 15) * max(0, 1 - v / .6), 1.12), -3.2 + 1.5 * sin(v * 12) * max(0, 1 - v / .7), v < .72 and v % .3 < .15

        def coiled(x, y):
            hx = 7.5
            if hyp(x - hx - 1.2, y - hy + .4) < .55:
                return None
            if hyp((x - hx - .6) / 1.7, y - hy) < 1.75:
                return _GL_WHITE + (7,)
            if out and seg(x, y, hx + 3, hy + .3, hx + 7, hy + .3) < .6:
                return _GL_RED + (6,)
            if y < -1 and seg(x, y, hx - 1, hy, 5, -.6) < 1.4:
                return _GL_WHITE + (6,)
            for i in range(2):
                if hyp((x + 1) / (19, 13)[i], (y - (4 - i * 3.5 * sit)) / 1.75) < 1:
                    return _GL_GOLD + (5,) if (floor((x + 30) / 2) + i * 3) % 6 < 2 else _GL_WHITE + (4,)
            return _GL_WHITE + (3,) if -26 < x < -17 and abs(y - 4.9 + (x + 17) * -.06) < .75 else None
        return coiled
    go, N, long = t * .47 + .028 * sin(t * 6.5), 64, .46

    def at(s):
        a = 2 * pi * s
        return 25 * sin(a), 3.05 * sin(2 * a) + .95 * sin(a * 11)

    def fat(i):
        return (1.35 + .1 * i if i < 5 else 1.75) * (1 - .72 * (i / N - .62) / .38 if i > N * .62 else 1)
    P = [at(go - i / N * long) for i in range(N + 1)]
    (hx, hy), b = P[0], P[2]
    d = hyp(hx - b[0], hy - b[1]) or 1
    ux, uy, out = (hx - b[0]) / d, (hy - b[1]) / d, t % .42 < .24
    # each piece: its number, its two ends, how fat it is, and the box it can be seen in
    S = []
    for i in range(1, N):
        (a0, b0), (a1, b1), r = P[i], P[i + 1], fat(i)
        S.append((i, a0, b0, a1, b1, r, min(a0, a1) - r - .76, max(a0, a1) + r + .76, min(b0, b1) - r - .76, max(b0, b1) + r + .76))

    def python(x, y):
        a, c = (x - hx) * ux + (y - hy) * uy, (y - hy) * ux - (x - hx) * uy
        if hyp(a - .8, abs(c) - 1) < .55:
            return None
        if hyp((a - .2) / 2.9, c / 2.05) < 1:
            return _GL_WHITE + (7,)
        if out and ((2.5 < a < 5 and abs(c) < .6) or (5 <= a < 7 and abs(abs(c) - (a - 5) * .7) < .55)):
            return _GL_RED + (6,)
        halo = hyp((a - .2) / 3.9, c / 3) < 1
        for i, a0, b0, a1, b1, r, x0, x1, y0, y1 in S:
            if halo and i > 9:
                return None
            if x < x0 or x > x1 or y < y0 or y > y1:
                continue
            s = seg(x, y, a0, b0, a1, b1)
            if s < r:
                return _GL_GOLD + (5,) if _tc_near(go * N / long - i) % 10 < 3 else _GL_WHITE + (4,)
            if s < r + .75 and i < N - 6 and not any(seg(x, y, *S[j][1:5]) < S[j][5] for j in range(i, min(N, i + 5) - 1)):
                return None
        return None
    return python


def _an_frog(t, u):
    # it jumps, and it misses, and it jumps again
    sin, cos, pi, hyp, seg, one, ease, mix = math.sin, math.cos, math.pi, math.hypot, _gl_seg, _px_one, _gl_ease, _an_mix
    n, q = math.floor(t / 1.3), t % 1.3
    s, tq, air, squash, tongue, reach, gulp, bug, tilt = 1 if n % 2 else -1, (q - .08) / .3, 0, 0, 0, 19, 0, None, 0
    if u >= .1:
        fx, fy, way, v, reach = -4, 2, 1, u - .1, 17
        tongue = ease(v / .12) if v < .12 else 1 if v < .2 else 1 - ease(one((v - .2) / .14))
        gulp = .28 * sin(pi * one((v - .34) / .3)) if v > .34 else 0
        bug = (23, .6, 1) if v < .12 else (fx + (6 + reach * tongue) * 1.2, .8, 0) if v < .34 else None
    else:
        j = one((q - .56) / .5)
        way, fx, air = -s if q < 1.16 else s, s * mix(18, -18, j), sin(pi * j) if 0 < j < 1 else 0
        fy = 2 - 4.6 * air
        squash = sin(pi * .5 * (q - .42) / .14) if .42 < q < .56 else 1 - one((q - 1.06) / .16) if q > 1.06 else 0
        tongue, m = sin(pi * tq) if 0 < tq < 1 else 0, ease(one((q - .5) / .5))
        dodge = sin(pi * one(tq / 1.6)) if 0 < tq < 1.6 else 0
        bug = (s * mix(-15, 15, m) + 2.4 * sin(t * 17) + s * -5 * dodge, -2.2 + 1.7 * sin(t * 13) - 1.6 * dodge, 1)
        tilt = -.42 * cos(pi * j) if air else 0
    flap, ca, sa, sq = math.floor(t * 24) % 2, cos(tilt), sin(tilt), 1 - .3 * squash
    e, l = 6 + reach * tongue, q - 1.06
    dust = [(fx + g * (8 + l * 40 + i * 3), 4.8 - l * 9 * (i + 1) + l * l * 30) for g in (-1, 1) for i in range(2)] if u < .1 and 0 < l < .24 else []

    def frog(x, y):
        X, V = (x - fx) * way / 1.2, ((y - fy - 3.4) / sq) / 1.2 + 3.4
        a, b = X * ca + V * sa, V * ca - X * sa
        if tongue > .04:
            if (5 < a < e and abs(b + .7 - .5 * sin((a - 5) * .5) * (1 - tongue)) < .75) or hyp(a - e, b + .7) < 1.4:
                return _GL_RED + (7,)
            if 3.6 < a < 7.8 and abs(b + .7) < 1.2:
                return None
        if hyp(a - 2.9, b + 3.5) < 1.9:
            return None if hyp(a - 3.1, b + 3.6) < .8 else _GL_GREEN + (6,)
        if tongue < .04 and a > 2.4 and abs(b + .1 + (a - 2.4) * .1) < .5:
            return None
        if not air:
            th = hyp((a + 4.2) / 1.25, b - 1.4)
            if th < 2.05:
                return _GL_GREEN + (4,)
            if th < 2.9 and a > -5.5 and b < 2.6:
                return None
        if seg(a, b, -3.6, .7, 3.6, -.8) < 2.55 + 2.4 * gulp:
            return _GL_GREEN + (5,)
        if air:
            if min(seg(a, b, -5, 1.6, -9.5, 2.6), seg(a, b, -9.5, 2.6, -13.5, 1.6), seg(a, b, -13.5, 1.6, -16, 3.2)) < .95 or min(seg(a, b, 3, 1, 5.5, 3), seg(a, b, 5.5, 3, 8, 2.6)) < .8:
                return _GL_GREEN + (4,)
        elif hyp((a + 4.6) / 1.35, b - 1.2) < 2.2 or seg(a, b, -7, 3.3, -1.6, 3.3) < .75 or min(seg(a, b, 3, .8, 3.6, 3.2), seg(a, b, 3.6, 3.3, 6.2, 3.3)) < .8:
            return _GL_GREEN + (4,)
        for px, py in dust:
            if hyp(x - px, y - py) < .7:
                return _GL_GOLD + (2,)
        if bug:
            p, r = x - bug[0], y - bug[1]
            if hyp(p, r) < 1.15:
                return _GL_RED + (1,)
            for g in (-1, 1) if bug[2] else ():
                if seg(p, r, 0, -.8, g * (2 if flap else 3.4), -3.2 if flap else -1.6) < .7:
                    return _GL_GRAY + (0,)
        return _GL_GRAY + (0,) if y > 5 and not (abs(x - fx) < 9 and not air) else None
    return frog


def _an_spider(t, u):
    # it darts from one place to the next, and leaves a web
    sin, cos, pi, hyp, seg, one, ease, near, floor, mix = math.sin, math.cos, math.pi, math.hypot, _gl_seg, _px_one, _gl_ease, _tc_near, math.floor, _an_mix

    def at(v):
        k, spot = floor(v / .5), (-17, 9, -4, 18, -11, 4, 16, -8)
        return mix(spot[k % 8], spot[(k + 1) % 8], ease(one(v % .5 / .5 / .62)))
    ex = at(t) if u < 0 else mix(at(t - u), 0, ease(one(u / .3)))
    move, rest = t % .5 / .5 < .62 if u < 0 else u < .3, 0 if u < 0 else ease(one((u - .3) / .3))
    by = (-.2 + .7 * sin(ex * 1.6) if move else .4) * (1 - rest) + (.9 * sin((u - .3) * 28) * (1 - (u - .3) / .45) if .3 < u < .75 else 0) - .2 * rest
    made, legs = one(t % 7 / 5.6) if u < 0 else 1, []
    for d in (-1, 1):
        for i in range(4):
            f = (ex / 8 + i * .5 + (.25 if d > 0 else 0)) % 1
            sw, up = 1 - f * 4 if f < .5 else (f - .5) * 4 - 1, 0 if f < .5 or not move else sin((f - .5) * 2 * pi) * 2.2
            wave = 2.6 + 1.6 * sin(t * 32) if not move and u < 0 and i == 0 else 0
            kx, ky = ex + d * (4.4, 6.8, 9.4, 11.6)[i], max(-5.3, by + (-3.6, -4.6, -4.4, -3)[i] - up * .4)
            legs += [(ex + d * 1.6, by + .2, kx, ky), (kx, ky, ex + d * (5.5, 9.5, 13.5, 17)[i] + sw * 1.9 * (1 - rest), mix(5.2 - up - wave * 2.2, (5.3, 4.2, 5.2, 1.6)[i], rest))]

    def net(x, y):
        X = x / 5
        r, a = hyp(X, y), math.atan2(y, X) / pi * 6
        if r > 6.4:
            return False
        k, i = (a + .5) % 1 - .5, near(a) % 12
        if i < made * 12 and abs(k) * r * .52 < .34 / (1 + .6 * abs(cos(near(a) * pi / 6))):
            return True
        sag, side = r + .55 * (1 - 4 * k * k) * .9, floor(a) % 12
        return any(side < made * 40 - 6 - g * 9 and abs(sag - (2.5, 4.3, 6)[g]) < .3 for g in range(3))

    def spider(x, y):
        a, b = x - ex, y - by
        if abs(a) < .35 + .5 * abs(b + 1.2) and abs(b + 1.2) < 1.7:
            return _GL_RED + (8,)
        if hyp(abs(a) - .9, b - 2.2) < .5:
            return None
        if hyp(a / 1.6, b + 1.2) < 3 or hyp(a / 1.15, b - 1.9) < 1.8:
            return _GL_WHITE + (6,)
        d = min(seg(x, y, *g) for g in legs)
        if d < .72:
            return _GL_WHITE + (5,)
        return _GL_GRAY + (0,) if d >= 1.7 and hyp(a / 1.25, b) >= 4.4 and net(x, y) else None
    return spider


_AN_KINDS = {'cheetah': (_an_cheetah, 'Running tests', 'All passed'), 'bat': (_an_bat, 'Overnight build', 'Built'), 'shark': (_an_shark, 'Searching logs', 'Found it'), 'python': (_an_python, 'Updating Python', 'Updated'), 'frog': (_an_frog, 'Catching errors', 'Caught'), 'spider': (_an_spider, 'Crawling a site', 'Crawled')}
ANIMALS, _AN_STILL, _AN_FULL = list(_AN_KINDS), .95, 6


def _an_put(s, row, oy, kind, t, end=None, text=None, said=None):
    draw, busy, done = _AN_KINDS[kind]
    u, i = t - end if end is not None and t >= end else -1, ANIMALS.index(kind)
    # the picture tears now and then, and once more when it is done. After that it does not move at all
    at = end + _AN_STILL if u > _AN_STILL else t
    _gl_paint(s, row, oy, draw(at, min(u, _AN_STILL)), at, i + 31, u < .14 if u >= 0 else (math.floor(t * 12) + i * 5) % 17 < 2, 60, (), 0 if u >= _AN_STILL else .7)
    if u >= _GL_DONE:
        s.say(_GL_AT, row + 1, '✔', _GL_GREEN)
        s.say(_GL_AT + 2, row + 1, said or done, _GL_WHITE)
    else:
        s.say(_GL_AT, row + 1, text or busy, _GL_WHITE)


def animal_lines(kind, t, end=None, text=None, said=None, bg=(40, 40, 40), color=True):
    """One glitch animal, t seconds in: three lines, 47 wide. kind is one of ANIMALS, and end is when the job was done."""
    s = _Sheet(47, 3)
    _an_put(s, 0, 0, kind, t, end, text, said)
    return s.lines(bg, color)


def animals_all(t, bg=(40, 40, 40), color=True, tall=True):
    """All six, one under the other, each with its name on top."""
    s = _Sheet(47, 30 if tall else 23)
    for i, k in enumerate(ANIMALS):
        if tall:
            s.say(0, i * 5, k, _GL_WHITE)
        _an_put(s, i * 5 + 1 if tall else i * 4, 1 if tall else 0, k, t, _AN_FULL)
    return s.lines(bg, color)


def _animals_main(args):
    if args[:1] and args[0] in ('--help', '-h'):
        print('Six glitch animals: {}.\n\n  cli-kit animals                      all six\n  cli-kit animals cheetah npm test     runs it, and the cheetah stops when it is done'.format(', '.join(ANIMALS)))
        return 0
    if not args:
        tall = _tc_size()[1] > 30
        return _sheet_run('animals', [], 30 if tall else 23, 47, 0, 8.4, lambda t, p, end, ok, bg, color: animals_all(t, bg, color, tall))
    kind, cmd = args[0], args[1:]
    if kind not in _AN_KINDS:
        print('No glitch animal called "{}". Try one of these: {}'.format(kind, ', '.join(ANIMALS)), file=sys.stderr)
        return 1
    return _sheet_run('animals', cmd, 3, 47, 1.8, 8.4, lambda t, p, end, ok, bg, color: animal_lines(kind, t, (end if ok else None) if cmd else _AN_FULL, None, None, bg, color), False)


# critters: twelve more glitch animals

# a picture is a list of shapes, the front one first: a line with a thickness, an oval, or a gear. A color can be a function of the place, and None cuts through
def _ct_line(a, b, c, d, r, ink):
    return 0, a, b, c, d, r, ink, min(a, c) - r, max(a, c) + r, min(b, d) - r, max(b, d) + r


def _ct_oval(x, y, rx, ry, ink, turn=0):
    r = max(abs(rx), abs(ry))
    return 1, x, y, rx or 1e-9, ry or 1e-9, turn, ink, x - r, x + r, y - r, y + r


def _ct_gear(x, y, r, turn, ink):
    return 2, x, y, r, turn, 0, ink, x - r - 1, x + r + 1, y - r - 1, y + r + 1


def _ct_path(pts, r, ink):
    return [_ct_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], r(i) if callable(r) else r, ink) for i in range(len(pts) - 1)]


def _ct_in(s, x, y):
    if x < s[7] or x > s[8] or y < s[9] or y > s[10]:
        return False
    if s[0] == 0:
        return _gl_seg(x, y, s[1], s[2], s[3], s[4]) < s[5]
    X, Y = x - s[1], y - s[2]
    if s[0] == 1:
        c, n = math.cos(s[5]), math.sin(s[5])
        return math.hypot((X * c + Y * n) / s[3], (Y * c - X * n) / s[4]) < 1
    r = math.hypot(X, Y)
    return 1.1 < r < s[3] + (1 if math.cos(6 * (math.atan2(Y, X) - s[4])) > .1 else -.2)


def _ct_show(shapes, back=None):
    top = len(shapes) + 5

    def pic(x, y):
        for i, s in enumerate(shapes):
            if _ct_in(s, x, y):
                c = s[6]
                if callable(c):
                    c = c(x, y)
                return c and (c[0], c[1], c[2], top - i)
        return back(x, y) if back else None
    return pic


def _ct_leg(hx, hy, fx, fy, long, bend, r, ink):
    """A leg from hip to foot, with a knee. bend is which way the knee goes."""
    d = math.hypot(fx - hx, fy - hy) or 1
    h = min(2.8, math.sqrt(max(0, long * long - d * d)) / 2) * bend
    return _ct_path([(hx, hy), ((hx + fx) / 2 - (fy - hy) / d * h, (hy + fy) / 2 + (fx - hx) / d * h), (fx, fy)], r, ink)


def _ct_ground(x, y, far, gap):
    return _GL_GRAY + (0,) if y > 5 and (x + far) % 11 < gap else None


def _ct_dim(c, k):
    return tuple(v * k for v in c)


def _ct_dog(t, u):
    # around and around, after its own tail
    sin, cos, pi, mix, line, oval, white = math.sin, math.cos, math.pi, _an_mix, _ct_line, _ct_oval, _GL_WHITE
    if u >= .1:
        v = u - .1
        hx, hy = 7 + 1.2 * sin(v * 26) * max(0, 1 - v / .75), -2.4
        return _ct_show([oval(hx - .6, hy - .6, .75, .75, None), line(hx + 1.6, hy - 1, hx + 2.7, hy + 1.6, 1, _GL_GOLD), oval(hx, hy, 2.4, 2, white), line(hx, hy + .6, hx - 3.8, hy + .8, 1.1, white)]
                        + _ct_path([(hx - 5, hy + .4), (hx - 8, hy - 1.4), (hx - 11.5, hy - 2.2)], .85, _GL_RED)
                        + _ct_path([(hx - 11.5, hy - 2.2), (-9.5, -4.6), (-12.6, -2.6), (-11.6, .4), (-9, 1.4)], .75, white)
                        + [line(7.6, 1, hx + .8, hy + 1, 1.6, white), line(-8.4, 1.7, 7.4, 1.5, 1.75, white)]
                        + [line(x, 2, x - .3, 5.2, .95, white) for x in (-9, 7.6)] + [line(x, 2, x + .2, 5, .8, _GL_GRAY) for x in (-6, 4.8)], lambda x, y: _ct_ground(x, y, 0, 11))
    n, q = math.floor(t / 1.7), t % 1.7 / 1.7
    d, a, bits = -1 if n % 2 else 1, pi / 2 + 1.55 + 6 * pi * (q * q * 1.18 if q < .85 else mix(.8526, 1, sin((q - .85) / .15 * pi / 2))), []
    cx = 9 * sin(t * 1.85) + 2 * sin(t * 5.1)

    def at(b, up=0):
        return cx + d * 10 * cos(b), -.3 + 1.5 * sin(b) - up, sin(b)

    def ink(z, c=white):
        return _GL_GRAY if z < -.45 and c is white else c
    for i in range(7):
        p, o = at(a - i * .36), at(a - (i + 1) * .36)
        bits.append(((p[2] + o[2]) / 2, line(p[0], p[1], o[0], o[1], 1.9, ink(p[2]))))
    for b, k in ((.1, 0), (.45, 1), (2.1, 1), (2.45, 0)):
        p, f = at(a - b), at(a - b + .38 * sin(t * 30 + k * pi + b))
        bits.append((p[2] - .02, line(p[0], p[1] + 1, f[0], 4.4 + .8 * p[2] - 1.2 * max(0, cos(t * 30 + k * pi + b)), .85, ink(p[2], _GL_GRAY if k else white))))
    h, m, e, e2, eye = at(a + .42, 2.4), at(a + .88, 1.8), at(a + .2, 3.6), at(a + .06, 1.6), at(a + .56, 3)
    bits += [(h[2] + .3, oval(eye[0], eye[1], .6, .6, None)), (h[2] + .2, line(e[0], e[1], e2[0], e2[1], 1.05, _GL_GOLD)), (h[2] + .1, oval(h[0], h[1], 2.5, 2.1, ink(h[2]))), (h[2] + .1, line(h[0], h[1] + .4, m[0], m[1], 1.1, ink(h[2])))]
    wag = .8 * sin(t * 22)
    tail = [at(a - 2.6, .6), at(a - 3.1, 2 + wag * .4), at(a - 3.6, 3 + wag), at(a - 4.15, 3.2 + wag)]
    for i in range(3):
        bits.append((tail[i][2], line(tail[i][0], tail[i][1], tail[i + 1][0], tail[i + 1][1], .95 if i > 1 else .85, _GL_RED if i > 1 else ink(tail[i][2]))))
    bits.sort(key=lambda b: -b[0])
    dust = []
    for i in range(7):
        l, k = (t * 2.6 + i / 7) % 1, math.floor(t * 2.6 + i / 7)
        dust.append(oval(cx + (-1 if _el_rnd(k, i) < .5 else 1) * (11 + 11 * l), 5 - 5 * l * _el_rnd(k, i + 9), .7, .7, _GL_GOLD))
    return _ct_show([b[1] for b in bits] + dust, lambda x, y: _ct_ground(x, y, 0, 11))


def _ct_octopus(t, u):
    # it shoots from place to place, and every arm does its own thing
    sin, cos, pi, mix, ease, one, oval = math.sin, math.cos, math.pi, _an_mix, _gl_ease, _px_one, _ct_oval
    spots, size = (-15, 12, -5, 17, -11, 6), .95
    n, q, wait = math.floor(t / size), t % size, u < 0
    done, was = 0 if wait else ease(one(u / .3)), t if wait else t - u
    wn = math.floor(was / size)
    home, go, here, there = mix(spots[wn % 6], spots[(wn + 1) % 6], ease(one(was % size / .5))), one(q / .5), spots[n % 6], spots[(n + 1) % 6]
    jet, way = sin(pi * go) if wait else 0, 1 if there > here else -1
    cx, hop = mix(here, there, ease(go)) if wait else mix(home, 0, done), 0 if wait else 1.6 * sin(pi * one((u - .2) / .4))
    cy = (.5 * sin(t * 4) if wait else 0) - .3 + .8 * done - hop
    L = [oval(cx - 1.6 + way * jet, cy + .2, .75, 1.05, None), oval(cx + 1.6 + way * jet, cy + .2, .75, 1.05, None), _ct_line(cx, cy, cx + way * 5.5 * jet, mix(cy - 2.2, cy - .3, jet), 3.2 - .3 * jet, _GL_WHITE)]
    for i in range(8):
        k = i - 3.5
        s, m, w, w2 = -1 if k < 0 else 1, abs(k) + .5, sin(t * (5 + i * 1.3) + i * 2), cos(t * (6 + i * .9) + i * 3)
        up, wave = 0 if wait else ease(one((u - .12 - m * .05) / .32)), 0 if wait else sin((u - .4) * 26 + i) * max(0, 1 - u / .9)
        e = ((cx + k * 2.9, cy + 3.6 + w * .8), (cx + k * 4.6 + w2 * 1.2, cy + 3.2 - w * 1.9 - m * .5), (cx + k * 5.5 + w * 1.6, cy + 3 + w2 * 2.6 - m * .7))
        j = ((cx - way * 5, cy + 1.5 + k * .4), (cx - way * (10 + m), cy + 1 + k * .75 + w * .5), (cx - way * (14 + 1.4 * i), cy + .8 + k * 1.05 + w2 * .7))
        h = ((s * m * 3, 3.9), (s * (m * 5.4 + 1.6), 2.4 - m * .2), (s * (m * 5.6 + 2.6) + wave, -4.3))
        p = [(mix(mix(e[g][0], j[g][0], jet), h[g][0], up), min(5, max(-5, mix(mix(e[g][1], j[g][1], jet), h[g][1], up)))) for g in range(3)]
        L.append(oval(p[2][0], p[2][1], 1.25, 1.25, _GL_GREEN if up > .5 else (_GL_RED, _GL_GOLD, _GL_CYAN)[i % 3]))
        L += _ct_path([(cx + k * .75, cy + 2)] + p, lambda g: (1.1, .9, .75)[g], _GL_WHITE if math.floor(abs(k)) % 2 else _GL_GRAY)
    for i in range(6 if u < .4 else 0):
        l = (t * 1.3 + i / 6) % 1
        L.append(oval(cx - way * (8 + 20 * l * _el_rnd(math.floor(t * 1.3 + i / 6), i)), 4 - 9.5 * l, .7, .7, _GL_CYAN))
    return _ct_show(L)


# the t. rex, dot by dot: o is the eye, and w is a tooth
_CT_HEAD = ('..##########..', '.###oo########', '##############', '##############', '#####w.w.w.w..')
_CT_JAW = ('####..........', '############..')
_CT_BODY = ('....................#####', '#................#########', '####...........###########', '.#######################..', '...####################...')


def _ct_at(art, x, y):
    x, y = math.floor(x), math.floor(y)
    c = art[y][x] if 0 <= y < len(art) and 0 <= x < len(art[y]) else '.'
    return '' if c == '.' else c


def _ct_trex(t, u):
    # it stomps up, and roars in your face
    sin, cos, pi, ease, one, floor, green = math.sin, math.cos, math.pi, _gl_ease, _px_one, math.floor, _GL_GREEN
    run, v, q = u < .1, u - .1, (t + .35) % 2.3 / 2.3
    close = ease(one((q - .3) / .24)) * (1 - ease(one((q - .8) / .16))) if run else 0
    S, f = 1 + .75 * close, t * 2 * pi * 1.35
    hit = max(0, 1 - (f / pi + .1) % 1 * 3) if run else 0
    bx, by = 4.5 * sin(t * 2.1) * (1 - close) - 2 - 13 * close if run else -3, (.9 if hit > .5 else 0) * (1 - close) - .5 * abs(sin(f)) if run else 0
    roar = one((close - .35) * 2.2) * (.8 + .2 * sin(t * 44)) if run else 0
    rage, clap = .7 * sin(t * 50) if roar > .3 else 0, abs(sin(v * 3 * pi / .8)) if not run and v < .8 else 0
    gape, up, L = .5 * max(0, sin(f)) * (1 - roar) + 2.3 * roar if run else 0, -.2 * roar, []
    for o, far in ((0, 0), (pi, 1)):
        c, ink, hip = f + o, _GL_GRAY if far else green, -.5 if far else -4
        fx, fy = (hip + 4.6 * cos(c), 5 - 2.8 * max(0, sin(c))) if run else (hip - .5, 5)
        L += [_ct_line(fx, fy, fx + 2.4, fy, .75, ink)] + _ct_leg(hip, 1.4, fx, fy, 5.4, -1, .9 if far else 1.2, ink)
    if run:
        L += _ct_path([(7, 1), (9.6, 2.2 + .8 * sin(f * 2)), (11, 1.4 + .8 * sin(f * 2))], .6, green)
    else:
        for g in (-1, 1):
            y = 2.7 + g * (1.95 - .8 * clap)
            L += [_ct_oval(13, y + g * .1, 1.5, .8, green)] + _ct_path([(6.5, 1.8), (9.4, 2.7 + g * (1.5 - .4 * clap)), (12, y)], .6, green)
    limbs, step, jaw, skin, tooth = _ct_show(L), floor(f / pi + .1), gape > .8, green + (60,), _GL_WHITE + (60,)

    def pic(x, y):
        c, r = x + 16, y + 6
        hx, hy = c - 20 - rage, r - up
        if not run and 5 < hx < 13 and 4 <= hy < 5:
            return skin
        k = _ct_at(_CT_HEAD, hx, hy)
        if k:
            return None if k == 'o' else tooth if k == 'w' and roar > .3 else skin
        if _ct_at(_CT_JAW, hx + gape * .35, hy - 4 - gape):
            return skin
        if jaw and 4 < hx < 10 - gape * .3 and 4 <= hy < 5 + gape:
            return _GL_RED + (58,) if hy > 4.8 else None
        wag = (1.1 * sin(f - (13 - c) * .16) if run else 0) * (13 - c) / 13 if c < 13 else 0
        return green + (40,) if _ct_at(_CT_BODY, c, r - 3 - wag) else limbs(x, y)

    def trex(x, y):
        c = pic((x - bx) / S, (y - by + 6) / S - 6)
        if c:
            return c
        if hit > .05:
            for i in range(7):
                if math.hypot(x - bx - 13 * close + (_el_rnd(step, i) - .5) * 52, y - 5 + 8 * (1 - hit) * _el_rnd(i, 7)) < .75:
                    return _GL_GOLD + (1,)
        return _ct_ground(x, y - (1 if hit > .4 and _tc_near(x) % 5 < 2 else 0), t * 30 if run else 0, 8 if run else 11)
    return trex


def _ct_crab(t, u):
    # sideways, at full speed, and never where it is looking
    sin, cos, pi, mix, ease, one, line, oval, red = math.sin, math.cos, math.pi, _an_mix, _gl_ease, _px_one, _ct_line, _ct_oval, _GL_RED
    spots, size, wait = (-14, 13, -2, 14, -9, 6, -14, 3), .62, u < 0

    def place(v):
        k = math.floor(v / size)
        return mix(spots[k % 8], spots[(k + 1) % 8], ease(one(v % size / size / .74)))
    q, done = t % size / size, 0 if wait else ease(one(u / .3))
    cx, go = place(t) if wait else mix(place(t - u), -3, done), q < .74 if wait else u < .3
    cy = 1 + (.5 * sin(t * 40) if go else 0) - (.9 * sin(pi * one((u - .3) / .25)) if u > .3 else 0)
    lean, lift, L = (1 if place(t + .03) > cx else -1) * sin(pi * one(q / .74)) if wait and go else 0, 0 if wait else ease(one((u - .2) / .35)), []
    for s in (-1, 1):
        ex = cx + s * 2.1 - lean * 1.6
        L += [oval(ex, cy - 4.6, .5, .5, None), oval(ex, cy - 4.5, 1.35, 1.35, _GL_WHITE), line(cx + s * 1.8, cy - 1.5, ex, cy - 3.5, .55, red)]
    L += [line(cx - 1.6, cy + .9, cx + 1.6, cy + .9, .5, None), oval(cx, cy, 6.6, 2.7, red)]
    for s in (-1, 1):
        hold, an = lift if s > 0 else 0, s * .35
        snap = .5 + .5 * sin(t * 19 + s) if wait else .75 if s > 0 else .5 * (1 - one(u / .9)) * (1 + sin(u * 24)) + .12
        bx, by = cx + s * (10.5 + 1.2 * hold), cy - 2 - .9 * hold + (1.1 * sin(t * 9 + s * 2) if wait else 0)
        for o in (-1, 1):
            g = an + o * (.18 + .62 * snap)
            L.append(line(bx + 1.7 * sin(g + o * .5), by - 1 * cos(g), bx + 4.2 * sin(g), by - 3.6 * cos(g), .95, red))
        L += [oval(bx, by, 1.9, 1.7, red)] + _ct_path([(cx + s * 5.4, cy - .2), (cx + s * 8.6, cy + .5), (bx, by)], .85, red)
        if hold > .05:
            L.insert(0, _ct_gear(_tc_near(bx + 4.4 * hold), _tc_near(by - .4 * hold), 3.1 * hold, u * 5, _GL_GOLD))
        for i in range(3):
            f, x = t * 34 + i * 2.1 + s if go else i, cx + s * (6 + i * 2.6)
            L += _ct_path([(cx + s * (4 - i), cy + 1), (x - s * .8, cy + 1.2 - i * .3), (x + 1.4 * cos(f) * (1 - done), 5 - (1.6 * max(0, sin(f)) if go else 0))], .7, _ct_dim(red, .62) if i == 1 else red)
    for i in range(6 if wait and go else 0):
        l = (t * 3 + i / 6) % 1
        L.append(oval(cx - lean * (12 + 12 * l), 5 - 4 * l * _el_rnd(math.floor(t * 3 + i / 6), i), .7, .7, _GL_GOLD))
    return _ct_show(L, lambda x, y: _ct_ground(x, y, 0, 11))


def _ct_ostrich(t, u):
    # flat out, past every warning
    sin, cos, pi, mix, rnd, line, oval, white = math.sin, math.cos, math.pi, _an_mix, _el_rnd, _ct_line, _ct_oval, _GL_WHITE
    run, a, v, far, L = u < .1, t * 2 * pi * 2.7, u - .1, t * 78, []
    bx, by = 5 * sin(t * 1.7) - 4 if run else -5, -.9 - .7 * abs(sin(a)) if run else .1
    down, shake = 0 if run else _gl_ease(_px_one(v / .16)), 0 if run else sin(v * 34) * max(0, 1 - v / .8)
    if run:
        nx, ny = bx + 8.2 + .9 * sin(a * 2), -4.4 + .4 * cos(a * 2)
        L += [oval(nx + .4, ny - .3, .5, .5, None), line(nx + 1.8, ny + .3, nx + 4, ny + .6, .7, _GL_GOLD), oval(nx + .3, ny, 1.75, 1.35, white)] + _ct_path([(bx + 3.8, by - .4), (bx + 6.4, by - .7), (nx - .4, ny + .4)], .8, white)
    else:
        hx = bx + 13.5
        L += [oval(hx, 5.8, 5.2, 1.9 + .5 * down, _GL_GOLD)] + _ct_path([(bx + 4, by - .6), (bx + 8.6, by - 2.6 + 1.2 * down), (hx - 1.4, mix(0, 2, down)), (hx, 5)], .9, white)
        for i in range(8 if v < .55 else 0):
            L.append(oval(hx + (rnd(i, 2) - .5) * 50 * v, 4 - 26 * v * (.5 + rnd(i, 3) * .5) + 56 * v * v, .75, .75, _GL_GOLD))
    L += [line(bx - 1.5, by + .2, bx + 1.8, by + .5, .7, _GL_GRAY), oval(bx, by, 5.4, 2.6, white, -.1 if run else .12)]
    for k in (-.7, 0, .7):
        L.append(line(bx - 4, by - .6, bx - 8 + abs(k) * .6, by - 1.8 + k * 1.9 + (.5 * sin(a * 2 + k) if run else -1.2 + shake * .9), .85, _GL_GRAY))
    for o, r, ink in ((0, .95, white), (pi, .85, _GL_GRAY)):
        f = a + o
        L += _ct_leg(bx + .2, by + 1.8, bx + .4 + 7.4 * cos(f), 5.1 - 3.6 * max(0, -sin(f)), 8, -1, r, ink) if run else _ct_leg(bx + (1.6 if o else -.6), by + 1.8, bx + (2.4 if o else -1.6), 5.1, 4.2, -1, r, ink)
    for i in range(6 if run else 0):
        l = (t * 3 + i / 6) % 1
        L.append(oval(bx - 5 - 15 * l, 5 - 4.5 * l * rnd(math.floor(t * 3 + i / 6), i), .7, .7, _GL_GOLD))
    pic = _ct_show(L)

    def ostrich(x, y):
        c = pic(x, y)
        if c:
            return c
        if run:
            X, Y = (x + far) % 41 - 20, y + 4.8
            if 0 < Y < 8 and abs(X) < Y * .72 + .3:
                return None if abs(X) < .8 and (2.6 < Y < 5 or 6 < Y < 7) else _GL_RED + (1,)
            for i, n in enumerate((-5.2, -2.8, .4, 3.2)):
                if abs(y - n) < .5:
                    z = x + far * (.9 + i * .13)
                    k = math.floor(z / 34)
                    if z % 34 < 5 + 9 * rnd(k, i) and rnd(k, i + 40) < .5:
                        return _GL_GRAY + (0,)
        return _ct_ground(x, y, far if run else 0, 8 if run else 11)
    return ostrich


def _ct_chameleon(t, u):
    # each color goes by, and it catches up a moment later
    sin, cos, pi, one, near, line, oval = math.sin, math.cos, math.pi, _px_one, _tc_near, _ct_line, _ct_oval
    run, inks = u < 0, (_GL_RED, _GL_GOLD, _GL_CYAN, _GL_GREEN)
    T = t if run else t - u + min(u, .4) - min(u, .4) ** 2 / .8
    far, late, gone = T * 27, 13 if run else 13 * (1 - _gl_ease(one(u / .45))), -40 if run else _an_mix(-24, 18, one((u - .45) / .5))
    a, k = T * 2 * pi * 1.9, 1 if run else 1 - one(u / .4)
    cx, by = 5 * sin(T * 1.6) * k - 2, -.2 - .5 * abs(sin(a)) * k

    def tint(p):
        return inks[math.floor(p / 21) % 4]

    def back(x, y, o=0):
        X, Y = near(x + 29.5 + far) + o, near(y + 5.5)
        return _ct_dim(tint(x + far), .62) if (X + (0 if Y % 4 < 2 else 2)) % 4 == 0 and Y % 2 == 0 else None

    def ink(x, y):
        return back(x, y, 2) if x < gone else tint(x + far - late)

    def shade(x, y):
        c = ink(x, y)
        return _ct_dim(c, .6) if c and x >= gone else c
    hx, hy = cx + 8.6, by - 1.5
    ex, ey, look = near(hx + .5), -2, (0, 1, 0, -1)[math.floor(t * 2.6) % 4] if run else 0
    out = sin(pi * one((t % 1.5 - .9) / .34)) if run else sin(pi * one((u - .05) / .3))
    L = [oval(ex + look, ey, 1, 1, None), oval(ex, ey, 2.6, 2.6, _GL_WHITE), oval(ex, ey, 3.7, 4.2, None)]
    if out > .03:
        e = hx + 4 + 14 * out
        L += [oval(e, hy + 1, 1.35, 1.25, _GL_RED), line(hx + 3, hy + 1, e, hy + 1, .65, _GL_RED)]
    L += [line(hx + 1, hy + .9, hx + 4.4, hy + 1.3, 1.35, ink)] + _ct_path([(hx - 5, hy - 3.2), (hx - 3, hy - 1), (hx + 1.6, hy - 1.4)], 1.2, ink)
    L += [line(hx - 3, hy + .6, hx, hy + .6, 2.1, ink), oval(cx + .4, by - .1, 6.6, 2.5, ink), oval(cx - 1, by - 1.6, 4.2, 1.7, ink)]
    C = [(cx - 5.4, by + .2), (cx - 9.5, by - .6)]
    for i in range(15):
        g, r = -.35 - i * .56, 4.3 - i * .24
        C.append((cx - 14.2 + 1.25 * r * cos(g), by + .9 + r * sin(g)))
    L += _ct_path(C, lambda i: 1.1 if i < 2 else .72, ink)
    for x, o, behind in ((4.4, 0, 0), (-3.6, pi, 0), (6.8, pi, 1), (-1.2, 0, 1)):
        f, c = a + o, shade if behind else ink
        fx, fy = cx + x + 2.6 * cos(f) * k, 5 - 2.2 * max(0, -sin(f)) * k
        L += [line(fx - .8, fy, fx + 1.2, fy, .6, c)] + _ct_leg(cx + x, by + 1.4, fx, fy, 4.8, 1 if x > 0 else -1, .8, c)
    pic = _ct_show(L, back)

    def solid(x, y):
        return x >= gone and any(_ct_in(p, x, y) for p in L)

    def chameleon(x, y):
        c = pic(x, y)
        if not c or len(c) > 3:
            return c
        return None if math.hypot(x - ex, y - ey) < 5.4 or solid(x - 2, y) or solid(x + 2, y) or solid(x, y - 1.5) or solid(x, y + 1.5) else c
    return chameleon


_CT_BROWN = (184, 115, 62)


def _ct_monkey(t, u):
    # hand over hand, from branch to branch
    sin, cos, pi, mix, line, oval, path = math.sin, math.cos, math.pi, _an_mix, _ct_line, _ct_oval, _ct_path
    D, L, white, brown, shade = 8.2, [], _GL_WHITE, _CT_BROWN, _ct_dim(_CT_BROWN, .7)
    if u >= .1:
        v = u - .1
        b = 1.1 * sin(v * 24) * max(0, 1 - v / .75)
        y = -1.1 + b * .4
        L += [oval(s * 1.7, y - .5, .6, .9, None) for s in (-1, 1)]
        L += [line(-1.3, y + 2.1, 1.3, y + 2.1, .5, None), oval(-1.6, y - .5, 2, 2, white), oval(1.6, y - .5, 2, 2, white), oval(0, y + 1.8, 3.1, 1.7, white)]
        for s in (-1, 1):
            L += [oval(s * 6.2, y - .2, 1.9, 1.9, brown)] + path([(s * 3.6, 4), (s * 9.4, 3.4), (s * 11.6, -2.6 + b * s)], 1, brown) + [oval(s * 11.7, -3.6 + b * s, 1.3, 1.3, white)]
        L += [oval(0, y, 5.2, 4.3, brown), oval(0, 4.4, 4.4, 1.6, brown)] + path([(4, 4.4), (15, 4.4), (18.4, 2.6), (17.6, .2), (15.6, .8)], .75, brown)
        L += [oval(x, 4.4, 1.6, .9, _GL_GREEN) for x in (-22, -15, 23)]
        return _ct_show(L, lambda x, y: _ct_ground(x, y, 0, 11))
    k = t / .64
    n = math.floor(k)
    q = k - n
    g, C, e = -.908 * cos(pi * q), 4 * sin(t * 1.3), _gl_ease(q)

    def at(m):
        return m * D - (k - .5) * D + C
    px = at(n)
    sx, sy = px + 5.2 * sin(g), -5.2 + 5.2 * cos(g)
    hx, hy = sx + 3.4 * sin(g), sy + 3.4 * cos(g)
    fx, fy, mx, my = mix(px - D, px + D, e), -5.2 + 5.6 * sin(pi * e), sx + 2.4, sy - .5
    L += [oval(mx + 1, my - .4, .55, .7, None), oval(mx + 1.6, my + .4, 1.4, 1.3, white), oval(mx - 2.6, my - .4, 1.1, 1.1, brown), oval(mx, my, 2.7, 2.4, brown), oval(mx, my, 3.5, 3.2, None)]
    L += path([(sx, sy), ((sx + px) / 2 - .6, (sy - 5.2) / 2), (px, -5)], .85, brown) + path([(sx, sy), ((sx + fx) / 2, (sy + fy) / 2 + 1.2), (fx, fy)], .75, shade) + [line(sx, sy + .4, hx, hy, 1.7, brown)]
    L += path([(hx, hy), (hx + 2.6 + g, hy + .3), (hx + 3 + g * 2.4, hy + 1.7)], .8, brown) + path([(hx, hy), (hx + .6 + g, hy + 1.2), (hx - .4 + g * 2.6, hy + 2)], .75, shade)
    L += path([(hx, hy), (hx - 3.4, hy + .6 - g * .6), (hx - 6.4, hy - .6 - g), (hx - 7.4, hy - 3 - g), (hx - 5.6, hy - 3.8 - g)], .65, brown)
    for m in range(n - 5, n + 6):
        x = at(m)
        L += [oval(x + 2.6 - 5 * _el_rnd(m, 3), -4.6, 1.1, .8, _GL_GREEN), line(x - 2.4, -5.6, x + 2.4, -5.6, .7, _GL_GRAY)]
    return _ct_show(L)


def _ct_kangaroo(t, u):
    # one hop, one parcel, straight into the pouch
    sin, cos, pi, mix, line, oval, gold = math.sin, math.cos, math.pi, _an_mix, _ct_line, _ct_oval, _GL_GOLD
    run, v, k, inks, L = u < .1, u - .1, t / .72, (_GL_RED, _GL_CYAN, _GL_GREEN), []
    n = math.floor(k)
    q = k - n
    up = sin(pi * ((q - .14) / .86 if run and q > .14 else 0))
    h, cx = 2.5 * up, -5 + 3 * sin(t * 1.2) if run else -4
    by, a = (.8 * max(0, 1 - q / .14) if run else 1.1 * abs(sin(v * 13)) * max(0, 1 - v / .7)) - h, -.5 + .25 * up if run else -.5

    def box(x, y, ink, r=1.5):
        L.append(line(x - .8, y, x + .8, y, r, ink))

    def at(x, y):
        c, s = cos(a + .5), sin(a + .5)
        return cx + x * c - y * s, by + 1 + x * s + y * c

    def bit(x, y, X, Y, r):
        L.append(line(*(at(x, y) + at(X, Y) + (r, gold))))
    px, py = at(4.2, 1.2)
    flick = .5 * sin(t * 17) if run else 0
    if run:
        p = _px_one((q - .1) / .72)
        if p < 1:
            box(mix(px + 24, px + .8, p), mix(-9, py - .6, p ** .8), inks[n % 3])
        else:
            box(px + .6, py - .6 + (q - .82) * 9, inks[n % 3])
    else:
        f = [_px_one((v - i * .1) / .28) ** 2 for i in range(3)]
        box(px + .8, py - .8, _GL_RED, 1.3)
        box(px + 9.6, mix(-14, 3.7, f[0]), _GL_CYAN, 1.7)
        box(px + 15.6, mix(-14, 3.7, f[1]), _GL_RED, 1.7)
        box(px + 12.6, mix(-14, .4, f[2]), _GL_GREEN, 1.7)
    e, m = at(6.9, -4.6), at(6.4, -4.1)
    L.append(oval(e[0], e[1], .6, .65, None))
    bit(7.4, -3.7, 9, -3.3, .95)
    bit(5.6, -4.8, 4.4, -7 + flick, .7)
    bit(6.6, -5, 6.4, -7.2 - flick, .7)
    L.append(oval(m[0], m[1], 2, 1.5, gold))
    bit(3, -1.4, 5.6, -3.6, 1.25)
    L.append(oval(px, py + .5, 1.9, 1.5, _GL_WHITE))
    bit(3.4, -.8, 6.2, .2 + flick, .6)
    L += [oval(cx + .4, by + 1.2, 4.4, 2.7, gold, a), oval(cx - 1.4, by + 2.4, 3, 2.1, gold)]
    fy, back, w = 5 - h, 5.4 * up, up * 2.6 if run else 0
    L += _ct_path([(cx - 1.6, by + 3.4), (cx - 2.6 - back * .4, fy - .6), (cx + 3 - back * 1.3, fy + .1 + up * .5)], .85, gold)
    L += _ct_path([(cx - 3.4, by + 2.4), (cx - 7, 4 - h * .9), (cx - 11, 4.8 - h * .7 - w * .4), (cx - 14, 4.6 - h * .5 - w)], lambda i: (1.35, 1, .75)[i], gold)
    for i in range(6 if run and q < .4 else 0):
        L.append(oval(cx + (1 if i % 2 else -1) * (3 + q * 20 * (.5 + _el_rnd(n, i))), 5 - 7 * q * (1 - q * 2) * _el_rnd(i, n), .75, .75, _GL_WHITE))
    return _ct_show(L, lambda x, y: _ct_ground(x, y, t * 34 if run else 0, 8 if run else 11))


def _ct_beaver(t, u):
    # log after log, until the dam holds. Sometimes it does not
    sin, cos, pi, mix, one, line, oval, brown = math.sin, math.cos, math.pi, _an_mix, _px_one, _ct_line, _ct_oval, _CT_BROWN
    spots, run, k, L = ((11.5, 3.9), (16, 3.9), (20.5, 3.9), (13.7, .2), (18.2, .2), (15.9, -3.5)), u < .1, (t + 5.1) / .95, []

    def log(x, y):
        L.extend((oval(x, y, .75, .75, None), oval(x, y, 2.05, 1.95, _GL_WHITE)))
    n, f = math.floor(k) % 6, k - math.floor(k)
    q, burst = f if n else one((f - .4) / .6), f / .4 if run and not n and f < .4 else -1
    go = q < .5
    d, bx = (1 if go else -1) if run else 1, (mix(-38, -1, sin(q * pi)) if go else mix(-1, -38, _gl_ease((q - .5) * 2))) if run else -3.5
    a, v = t * 34, u - .1
    slap, by = .9 * sin(t * 20) if run else -3.4 * abs(sin(v * 11)) * max(0, 1 - v / .8), 1.4 - (.6 * abs(sin(a / 2)) if run else 0)
    if run and burst < 0:
        p, (ex, ey) = one((q - .44) / .16), spots[n]
        if p < 1:
            log(mix(bx + 9.4, ex, p), mix(by + .2, ey, p) - 3 * sin(pi * p))
        else:
            log(ex, ey)
    L += [oval(bx + d * 5.4, by - 1.6, .6, .7, None), line(bx + d * 6.9, by + .9, bx + d * 6.9, by + 1.9, .7, _GL_WHITE), oval(bx + d * 2.9, by - 3.6, 1, 1, brown), oval(bx + d * 6.6, by - .3, 1.6, 1.3, brown),
          oval(bx + d * 4.4, by - .9, 3, 2.6, brown), oval(bx + d * 4.4, by - .9, 3.9, 3.4, None), oval(bx - d * 1.4, by + .5, 5, 2.9, brown)]
    L += [line(bx + x, by + 2.6, bx + x + (1.6 * cos(a + o) if run else .6), 5.1, .85, brown) for x, o in ((-3, 0), (3, pi))]
    L += [line(bx - d * 5, by + 2, bx - d * 7, by + 2, .9, _GL_GRAY), oval(bx - d * 9.6, by + 2 + slap * .5, 3.9, 1.35, _GL_GRAY, d * slap * .16)]
    if burst < 0:
        for i in range(n if run else 6):
            log(*spots[i])
    else:
        for i, (x, y) in enumerate(spots):
            log(x - burst * (44 + 9 * _el_rnd(i, 2)), mix(y, 2.4, one(burst * 2)) + sin(burst * 9 + i))
    front, level = 23.4 if burst < 0 else mix(23, -46, burst), mix(4.4, -3.6, n / 6 if run else 1) if burst < 0 else mix(-3, 3.6, one(burst * 1.4))
    pic, flow = _ct_show(L), t * 7 if run else (t - u) * 7 + v * 4

    def beaver(x, y):
        c = pic(x, y)
        if c:
            return c
        return _GL_CYAN + (0,) if x > front + sin(y * 1.4 + t * 9) * .6 and y > level + .7 * sin(x * .8 + flow) else _ct_ground(x, y, 0, 11)
    return beaver


def _ct_cat(t, u):
    # looks right at you, and does it anyway
    sin, pi, mix, ease, one, line, oval, path, rnd, white = math.sin, math.pi, _an_mix, _gl_ease, _px_one, _ct_line, _ct_oval, _ct_path, _el_rnd, _GL_WHITE
    run, v, L, k = u < .1, u - .1, [], (t + .35) / 1.45
    q = k - math.floor(k)

    def page(x, y, a):
        c, n = math.cos(a), sin(a)
        L.extend((line(x - .9 * c + .9 * n, y - .9 * n - .9 * c, x + .9 * c + .9 * n, y + .9 * n - .9 * c, .4, None), line(x - .9 * c - .7 * n, y - .9 * n + .7 * c, x + .9 * c - .7 * n, y + .9 * n + .7 * c, .4, None),
                  line(x + 1.1 * n, y - 1.1 * c, x - 1.1 * n, y + 1.1 * c, 2.1, _GL_CYAN)))

    def tap(p):
        return ease(one((q - p) / .07))
    push, back, fall = 1.5 * tap(.3) + 1.6 * tap(.42) + 4.6 * tap(.56) if run else 0, ease(one((q - .66) / .12)) if run else 1, one((q - .6) / .3)
    fx, lick, hx, hy = 4.6 + push + 7 * fall, 0 if run else max(0, sin(v * 16)) * max(0, 1 - v / .8), -4, -1.5
    for s in (-1, 1):
        L.append(oval(hx + s * 1.6 + (0 if .28 < q < .66 else .5), hy - .1, .65, 1.05, None) if run else line(hx + s * 1.7 - .7, hy - .1, hx + s * 1.7 + .7, hy - .1, .5, None))
    L.append(oval(hx, hy + 1.2, .7, .5, None))
    for s in (-1, 1):
        L += path([(hx + s * 3.1, hy - 1), (hx + s * 2.9, hy - 3.7)], .8, white) + [line(hx + s * 1.8, hy - 1.8, hx + s * 2.8, hy - 3.2, .8, white)]
    L.append(oval(hx, hy, 4, 2.7, white))
    if run:
        px, up = mix(fx - 2.6 - 7 * fall, 0, back), 1.6 * ease(one((q - .18) / .1)) if q < .3 else 1.6 * (1 - back)
        L += path([(-3, 1), ((px - 3) / 2, 1.2 - up * .5), (px, 1.5 - up)], 1, white)
        page(fx, mix(-9, 0, (q / .16) ** 2) if q < .16 else -.1 + 11 * fall * fall, fall * 2.6)
    else:
        L += path([(-3, 1), (-1, 1.6 - lick), (-1.5, 1.4 - 2 * lick)], 1, white)
    w = sin(t * 5) if run else sin(v * 9) * max(0, 1 - v / .84)
    L += [oval(hx, hy + .2, 5, 3.7, None), oval(-9, .2, 5, 2.6, white), line(-5, 1, -5, 2, 1.2, white)] + path([(-13, 1.6), (-16.6, 1.8), (-18.6 - w, 3.4), (-18 - 2 * w, 5.4)], .9, white) + [line(-30, 3, 8.4, 3, .7, _GL_GRAY)]
    if not run:
        page(13, 4.1, 1.3)
        page(18.6, 3.7, -.5)
        page(23.6, 4.2, 1.75)
    else:
        for i in range(7):
            l, a = one((q - .88) / .12) or (1 + q * 3 if q < .2 else 0), pi * (.1 + .8 * rnd(i, 4))
            if 0 < l < 1.6:
                L.append(oval(16.5 + 11 * l * math.cos(a), 5.4 - 7 * l * sin(a) + 5 * l * l, .75, .75, _GL_CYAN))
    return _ct_show(L, lambda x, y: _ct_ground(x, y, 0, 11) if x > 9.4 else None)


def _ct_elephant(t, u):
    # drinks in everything, and fills up
    sin, cos, pi, mix, ease, one, line, oval, rnd, gray = math.sin, math.cos, math.pi, _an_mix, _gl_ease, _px_one, _ct_line, _ct_oval, _el_rnd, _GL_GRAY
    run, v, k, inks, L = u < .1, u - .1, t / 2.4, (_GL_CYAN, _GL_GOLD, _GL_GREEN, _GL_RED), []
    k -= math.floor(k)
    full, cx, a = ease(k) * (1 - ease(one((k - .9) / .1))) if run else 1, -7 + 1.5 * sin(t * 1.4) if run else -7, t * 9
    B, up = -.5 + (.35 * sin(a * 2) if run else -.5 * sin(pi * one(v / .3))), 0 if run else ease(one(v / .3))
    P = ((cx + 8.5, B - .6), (cx + 11.6, mix(B + 1.4, B, up)), (cx + 13.2, mix(3.6, -2.4, up)), (cx + 16.2 + (.7 * sin(t * 13) if run else 0), mix(4.6, -4.9, up)))
    L += [oval(cx + 7.4, B - 1.7, .65, .75, None), line(cx + 8.2, B + 1.6, cx + 11, B + 3, .7, _GL_WHITE)]
    for i in range(3 if run else 0):
        l = 3 * (1 - (t * 1.9 + i / 3) % 1)
        j = min(2, math.floor(l))
        L.append(oval(mix(P[j][0], P[j + 1][0], l - j), mix(P[j][1], P[j + 1][1], l - j), 1.75, 1.5, gray))
    L += _ct_path(P, lambda i: (1.6, 1.25, .95)[i], gray)
    flap = .7 * sin(t * 6) if run else .9 * sin(v * 20) * max(0, 1 - v / .8)
    L += [oval(cx + 3 - flap * .4, B - .5, 2.7 + flap * .5, 3.3, _GL_WHITE), oval(cx + 3 - flap * .4, B - .5, 3.6 + flap * .5, 4.1, None), oval(cx + 6.4, B - 1, 3.6, 3.3, gray), oval(cx - 4, B, 7.2 + 1.7 * full, 3.3 + 1.3 * full, gray)]
    for x, o, far in ((-8.6, 0, 0), (1, pi, 0), (-5.4, pi, 1), (-2, 0, 1)):
        L.append(line(cx + x, B + 2, cx + x + (cos(a + o) if run else 0), 5 - (1.2 * max(0, sin(a + o)) if run else 0), 1.35, _ct_dim(gray, .6) if far else gray))
    L += _ct_path([(cx - 11 - full, B - 1), (cx - 14 - full, B + .6), (cx - 14.6 - full + flap, B + 2.6)], .6, gray)
    for i in range(12):
        if run:
            c = t * 1.5 + i / 12
            n = math.floor(c)
            e = (c - n) * (c - n)
            L.append(oval(mix(31, P[3][0] + 1, e), mix(-5 + 10 * rnd(n, i), 4.6, e), .85, .85, inks[(i + n) % 4]))
        else:
            l = v - .16 - .15 * rnd(i, 8)
            if l > 0:
                L.append(oval(cx + 17 + (rnd(i, 6) - .35) * 32 * min(l, .5), min(-5 - 9 * l + 46 * l * l * (.8 + .4 * rnd(i, 5)), 4.4), .85, .85, inks[i % 4]))
    return _ct_show(L, lambda x, y: _ct_ground(x, y, 0, 11))


def _ct_penguin(t, u):
    # on its belly, with the parcel on its back
    sin, cos, pi, line, oval, rnd, white, cyan, gold, red = math.sin, math.cos, math.pi, _ct_line, _ct_oval, _el_rnd, _GL_WHITE, _GL_CYAN, _GL_GOLD, _GL_RED
    L, far, gap = [], t * 62, 58
    if u >= .1:
        v = u - .1
        y, w = -1.4 * abs(sin(v * 13)) * max(0, 1 - v / .6), 1.4 * sin(v * 24) * max(0, 1 - v / .8)
        L += [oval(-5.4, y - 3.5, .55, .7, None), line(-2, y - 2.6, .4, y - 2.3, .75, gold), oval(-4.4, y - 2.5, 1.5, 1.2, white), oval(-5, y + 1.9, 1.7, 2.9, white), oval(-8, 5, 1.7, .8, gold), oval(-4, 5, 1.7, .8, gold), oval(-6, y - 3, 3.6, 2.9, cyan), oval(-6, y + 1.2, 4.3, 4, cyan)]
        L += _ct_path([(-9.6, y - .4), (-13, y + 1.6)], 1, cyan) + _ct_path([(-2.6, y - .4), (1.4, y - 3.4 + w)], 1, cyan) + [line(9.5, .6, 9.5, 5, .7, white), line(6.4, 1.4, 12.6, 1.4, 1.2, red), line(6.4, 3.9, 12.6, 3.9, 1.3, red)]
        return _ct_show(L, lambda x, y: _ct_ground(x, y, 0, 11))
    cx = -3 + 4 * sin(t * 1.5)
    z = (cx + far) % gap
    jump = _px_one((z - 20) / 30)
    h = 2.6 * sin(pi * jump) if 20 < z < 50 else 0
    tilt, by, wob = -.22 * cos(pi * jump) if h else 0, 2 - h, -.8 if h else .3 * sin(t * 30)

    def at(x, y):
        return cx + x * cos(tilt) - y * sin(tilt), by + x * sin(tilt) + y * cos(tilt)

    def O(x, y, rx, ry, ink):
        p = at(x, y)
        L.append(oval(p[0], p[1], rx, ry, ink, tilt))

    def bar(a, b, c, d, r, ink):
        L.append(line(*(at(a, b) + at(c, d) + (r, ink))))
    O(8.4, -2, .55, .65, None)
    bar(10.4, -1.2, 12.8, -.8, .75, gold)
    O(8.8, -1, 1.7, 1.2, white)
    O(7.6, -1.4, 3, 2.4, cyan)
    bar(-1, -4.6 + wob, -1, -2 + wob, .55, None)
    bar(-3, -3.6 + wob, 1, -3.6 + wob, 1.6, red)
    O(-.4, -.8, 7.4, 1.4, cyan)
    O(1.4, 2.5, 6.4, 1.1, white)
    O(0, .5, 8, 2.5, cyan)
    bar(3, .6, -2.4, -.4 - (1.6 if h else 0) + .5 * sin(t * 18), .9, _ct_dim(cyan, .62))
    bar(-7.4, .8, -10.6, .2 + .8 * sin(t * 24), .8, gold)
    bar(-7, 1.4, -10, 1.8 - .8 * sin(t * 24), .7, gold)
    for i in range(0 if h else 8):
        c = t * 3.4 + i / 8
        l = c - math.floor(c)
        L.append(oval(cx - 8 - 16 * l, 4.8 - 6 * l * (1 - l * .5) * rnd(math.floor(c), i), .75, .75, white))
    pic = _ct_show(L)

    def penguin(x, y):
        c = pic(x, y)
        if c:
            return c
        w = (x + far) % gap - 35
        hill = abs(w) < 8
        if y > (5 - 2.4 * cos(w / 8 * pi / 2) if hill else 5):
            return None if y > 5 and (x + far) % 11 > 8 and abs(w) > 8 else (white if hill else _GL_GRAY) + (0,)
        for i, n in enumerate((-5, -2.6, .6)):
            if abs(y - n) < .5:
                g = x + far * (.9 + i * .1)
                m = math.floor(g / 30)
                if g % 30 < 4 + 8 * rnd(m, i + 3) and rnd(m, i + 60) < .55:
                    return _GL_GRAY + (0,)
        return None
    return penguin


_CT_KINDS = {'dog': (_ct_dog, 'Fixing the loop', 'Loop closed'), 'octopus': (_ct_octopus, 'Running agents', 'All 8 done'), 'trex': (_ct_trex, 'Legacy code', 'Up to date'), 'crab': (_ct_crab, 'Moving to Rust', 'Rewritten'), 'ostrich': (_ct_ostrich, 'Hiding warnings', '0 warnings'), 'chameleon': (_ct_chameleon, 'Matching design', 'Matched'),
             'monkey': (_ct_monkey, 'Switching branches', 'On main'), 'kangaroo': (_ct_kangaroo, 'Installing packages', 'Installed'), 'beaver': (_ct_beaver, 'Building', 'Built'), 'cat': (_ct_cat, 'Deleting files', 'All gone'), 'elephant': (_ct_elephant, 'Loading memory', 'Never forgets'), 'penguin': (_ct_penguin, 'Shipping it', 'Shipped')}
CRITTERS = list(_CT_KINDS)


def _ct_put(s, row, oy, kind, t, end=None, text=None, said=None, over=False):
    draw, busy, done = _CT_KINDS[kind]
    u, i = t - end if end is not None and t >= end else -1, CRITTERS.index(kind)
    # the picture tears now and then, and once more when it is done. After that it does not move at all
    at = end + _AN_STILL if u > _AN_STILL else t
    _gl_paint(s, row, oy, draw(at, min(u, _AN_STILL)), at, i + 51, u < .12 if u >= 0 else (math.floor(t * 12) + i * 5 + 8) % 19 < 2, 60, (), 0 if u >= _AN_STILL or kind == 'chameleon' else .7)
    # what it is doing goes on the right, or on the line above
    c, r = (11, row - 1) if over else (_GL_AT, row + 1)
    if u >= _GL_DONE:
        s.say(c, r, '✔', _GL_GREEN)
        s.say(c + 2, r, said or done, _GL_WHITE)
    else:
        s.say(c, r, text or busy, _GL_WHITE)


def critter_lines(kind, t, end=None, text=None, said=None, bg=(40, 40, 40), color=True):
    """One of twelve more glitch animals, t seconds in: three lines, 51 wide. kind is one of CRITTERS, and end is when the job was done."""
    s = _Sheet(51, 3)
    _ct_put(s, 0, 0, kind, t, end, text, said)
    return s.lines(bg, color)


class _CtHalf:
    """The right half of a sheet, as if it started at 0."""

    def __init__(self, s):
        self.s = s

    def dot(self, x, y, c, over=0):
        self.s.dot(x + 66, y, c, over)

    def say(self, x, y, text, c=None):
        self.s.say(x + 33, y, text, c)


def critters_all(t, bg=(40, 40, 40), color=True, tall=True):
    """All twelve, two side by side, each with its name on top. In a small window (tall=False) it is six, and then the other six."""
    if not tall:
        s, later = _Sheet(51, 23), t >= _CT_TURN
        for i in range(6):
            _ct_put(s, i * 4, 0, CRITTERS[i + 6 * later], t - _CT_TURN * later, _AN_FULL)
        return s.lines(bg, color)
    s = _Sheet(63, 35)
    for i, k in enumerate(CRITTERS):
        p, row = _CtHalf(s) if i > 5 else s, i % 6 * 6
        p.say(0, row, 't. rex' if k == 'trex' else k, _GL_GRAY)
        _ct_put(p, row + 1, 1, k, t, _AN_FULL, over=True)
    return s.lines(bg, color)


_CT_TURN = 8


def _critters_main(args):
    if args[:1] and args[0] in ('--help', '-h'):
        print('Twelve more glitch animals: {}.\n\n  cli-kit critters                  all twelve\n  cli-kit critters dog npm test     runs it, and the dog gets its tail when it is done'.format(', '.join(CRITTERS)))
        return 0
    if not args:
        size = _tc_size()
        tall = size[0] >= 63 and size[1] > 35
        return _sheet_run('critters', [], 35 if tall else 23, 63 if tall else 51, 0, 8.4 if tall else _CT_TURN + 8.4, lambda t, p, end, ok, bg, color: critters_all(t, bg, color, tall))
    kind, cmd = args[0], args[1:]
    if kind not in _CT_KINDS:
        print('No critter called "{}". Try one of these: {}'.format(kind, ', '.join(CRITTERS)), file=sys.stderr)
        return 1
    return _sheet_run('critters', cmd, 3, 51, 1.8, 8.4, lambda t, p, end, ok, bg, color: critter_lines(kind, t, (end if ok else None) if cmd else _AN_FULL, None, None, bg, color), False)


# safari: twelve more glitch animals, the third set

_SF_BROWN, _SF_TAN, _SF_BLUE, _SF_VIOLET, _SF_DARK = (184, 115, 62), (226, 168, 96), (64, 140, 255), (176, 98, 255), (84, 84, 92)
_SF_BUTT = 1.5  # seconds from one hit of the ram to the next


def _sf_part(v, a, b):
    return _gl_ease(_px_one((v - a) / (b - a)))


class _SfPic:
    """A picture is a list of shapes, the front one first. An ink can be a function of the place, None cuts through, and a fourth number moves it forward or back."""

    def __init__(self):
        self.shapes = []

    def at(self, cx, cy, lean=0, way=1, size=1):
        return _SfPen(self.shapes, cx, cy, lean, way, size)

    def fill(self, test, ink):
        self.shapes.append((-99, 99, -99, 99, test, ink))

    def show(self, back=None):
        shapes, top = self.shapes, len(self.shapes) + 5

        def pic(x, y):
            for i, (x0, x1, y0, y1, test, ink) in enumerate(shapes):
                if x0 <= x <= x1 and y0 <= y <= y1 and test(x, y):
                    c = ink(x, y) if callable(ink) else ink
                    return c and (c[0], c[1], c[2], top - i + (c[3] if len(c) > 3 else 0))
            return back(x, y) if back else None
        return pic


class _SfPen:
    """A pen for one animal: where it is, how far it leans, which way it looks (1 or -1, and less while it turns), and how big it is."""

    def __init__(self, shapes, cx, cy, lean, way, size):
        self.shapes, self.cx, self.cy, self.lean, self.way, self.size = shapes, cx, cy, lean, way, size
        self.c, self.n, self.wide = math.cos(lean), math.sin(lean), max(.3, abs(way))

    def to(self, x, y):
        x, y = x * self.size, y * self.size
        return self.cx + x * self.way * self.c - y * self.n, self.cy + x * self.way * self.n + y * self.c

    def oval(self, x, y, rx, ry, ink, turn=0):
        X, Y = self.to(x, y)
        a, A, B = self.lean + turn * (-1 if self.way < 0 else 1), rx * self.size * self.wide or 1e-9, ry * self.size or 1e-9
        k, s, r = math.cos(a), math.sin(a), max(abs(A), abs(B))
        self.shapes.append((X - r, X + r, Y - r, Y + r, lambda u, v: math.hypot(((u - X) * k + (v - Y) * s) / A, ((v - Y) * k - (u - X) * s) / B) < 1, ink))
        return self

    def eye(self, x, y, r=.85):
        X, Y = self.to(x, y)
        h = .5 if r < .7 else 0
        a, b = _tc_near(X - h) + h, _tc_near(Y - h) + h
        self.shapes.append((a - r, a + r, b - r, b + r, lambda u, v: math.hypot(u - a, v - b) < r, None))
        return self

    def line(self, a, b, c, d, r, ink):
        (X, Y), (Z, W), R = self.to(a, b), self.to(c, d), r * self.size
        self.shapes.append((min(X, Z) - R, max(X, Z) + R, min(Y, W) - R, max(Y, W) + R, lambda u, v: _gl_seg(u, v, X, Y, Z, W) < R, ink))
        return self

    def path(self, pts, r, ink):
        for i in range(len(pts) - 1):
            self.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], r[i] if isinstance(r, tuple) else r, ink)
        return self

    def leg(self, hx, hy, fx, fy, long, bend, r, ink):
        d = math.hypot(fx - hx, fy - hy) or 1
        h = min(2.8, math.sqrt(max(0, long * long - d * d)) / 2) * bend
        return self.path(((hx, hy), ((hx + fx) / 2 - (fy - hy) / d * h, (hy + fy) / 2 + (fx - hx) / d * h), (fx, fy)), r, ink)


def _sf_ground(x, y, far=0, gap=11):
    return _GL_GRAY + (0,) if y > 5 and (x + far) % 11 < gap else None


def _sf_wind(x, y, far):
    for i, n in enumerate((-5, -2.6, .6)):
        if abs(y - n) < .5:
            g = x + far * (.9 + i * .1)
            m = math.floor(g / 30)
            if g % 30 < 4 + 8 * _el_rnd(m, i + 3) and _el_rnd(m, i + 60) < .55:
                return _GL_GRAY + (0,)
    return None


def _sf_sea(x, y, level, t):
    d = y - level - .6 * math.sin(x * .35 + t * 5)
    if d <= 0:
        return None
    if d < 1.1:
        return _GL_CYAN + (0,)
    n = _tc_near(y)
    return _ct_dim(_GL_CYAN, .55) + (0,) if (_tc_near(x) + 2 * n) % 4 == 0 and n % 2 == 0 else None


def _sf_owl(t, u):
    # over, down, and its head goes all the way around
    sin, cos, pi, mix, one, near, tan, brown, gold = math.sin, math.cos, math.pi, _an_mix, _px_one, _tc_near, _SF_TAN, _SF_BROWN, _GL_GOLD
    M, k, run, v = _SfPic(), t / 1.5, u < .1, u - .1
    n = math.floor(k)
    q, a, b = k - n, 13 if n % 2 else -13, -13 if n % 2 else 13
    fly, way = one(q / .5) if run else 1, 1 if b > a else -1
    air = sin(pi * fly)
    cx, cy, turn = mix(a, b, _gl_ease(fly)) if run else 0, .6 - 2.2 * air if run else .6, 2 * pi * _sf_part(q, .54, .94) if run else 0
    beat, up = sin(t * 26), min(1, air * 2.5) if run else 0
    A = M.at(cx, cy, .22 * air * way * cos(pi * fly) if run else 0)
    wink, nod = 0 if run else _sf_part(v, .12, .26), 0 if run else .8 * sin(pi * one((v - .1) / .34))
    for s in (-1, 1):
        g = turn + s * .62
        w = cos(g) / cos(.62)
        if w < .15:
            continue
        e = near((cx + 6.6 * sin(g)) / 2) * 2 - cx
        if s > 0 and wink > .5:
            A.line(e - 1.5, -1.5 + nod, e + 1.5, -1.5 + nod, .6, None).oval(e, -2 + nod, 2.1, 2.4, tan)
        else:
            A.eye(e, -2 + nod, .9 + .25 * min(1, w)).oval(e, -2 + nod, 2.1 * min(1, w), 2.4, _GL_WHITE)
    if cos(turn) > 0:
        A.line(near(6 * sin(turn)), .9 + nod, near(6 * sin(turn)), 1.3 + nod, .8, gold)
    for s in (-1, 1):
        A.line(s * 4, -4 + nod, s * 5.6, -6 + nod, .9, brown)
    A.oval(0, -1.8 + nod, 7.6, 3.9, brown).oval(0, -1.8 + nod, 8.4, 4.6, None)
    for s in (-1, 1):
        if up > .1:
            A.path(((s * 4, 1.4), (s * 9, 1 - 2.6 * beat * up), (s * 15, 1.6 - 5 * beat * up)), (1.9, 1.3), tan)
        else:
            A.line(s * 5, 1.4, s * 4.4, 3.4, 1.3, tan)
    A.oval(0, 2.4, 3, 2.2, tan).oval(0, 2, 5.2, 3, brown)
    if up > .3:
        for s in (-1, 1):
            A.line(s * 1.5, 4.6, s * 1.8, 5.4, .6, gold)
    if run and air > .1:
        for i in range(5):
            c = t * 2.2 + i / 5
            l = c - math.floor(c)
            M.at(0, 0).oval(cx - way * (6 + 16 * l), -2 + 7 * l * _el_rnd(math.floor(c), i), .75, .75, tan)
    return M.show(lambda x, y: _GL_GRAY + (0,) if y > 5 and abs(abs(x) - (13 if run else 0)) < 9 else None)


def _sf_ram(t, u):
    # it has decided that the edge of the window should not be there
    sin, cos, pi, mix, part, one, rnd, near = math.sin, math.cos, math.pi, _an_mix, _sf_part, _px_one, _el_rnd, _tc_near
    M, run, v, k, edge, close, back, hit, ink, cyan, gold = _SfPic(), u < .1, u - .1, t / _SF_BUTT, 26, 9, -13, 14.5, (198, 198, 208), _GL_CYAN, _GL_GOLD
    B, n = M.at(0, 0), math.floor(k)
    q = k - n
    off = part(q, .62, .8)
    if run:
        cx = mix(close, back, part(q, 0, .3)) if q < .44 else mix(back, hit, one((q - .44) / .18) ** 2) if q < .62 else mix(hit, close, off)
        low, go = part(q, .32, .44) * (1 - part(q, .66, .8)), 1 if q < .3 else 0 if q < .44 else 2 if q < .62 else .4 * (1 - off)
    else:
        cx = mix(close, hit, (v / .1) ** 2) if v < .1 else mix(hit, 5, part(v, .1, .34))
        low, go = 1 - part(v, .12, .3), 2 if v < .1 else 1 if v < .34 else 0
    a, paw = t * (40 if go > 1 else 22), sin(t * 42) if run and .3 < q < .44 else 0
    chew = sin(v * 30) * one(1 - v / .8) if not run and v > .3 else 0
    by = .5 - (.7 * abs(sin(a / 2)) if go > 1 else 0)
    A = M.at(cx, by, low * .1)

    def P(x, y, X, Y):
        return mix(x, X, low), mix(y, Y, low)
    hx, hy = P(7.4, -2.8, 8.6, -.6)
    nx, ny = P(10, -1.6 + .3 * chew, 9.6, 1.9)
    if not run and v > .16:
        A.line(nx + 1.2, ny + .2, nx + 3.4, ny - .6 + .7 * chew, .95, cyan)
    A.eye(hx + .2, hy - .2, .6).path(((hx - .2, hy - .8), P(6.6, -4.4, 10.4, -2), P(4.2, -5.6, 9, -4), P(2.4, -4.2, 6.4, -4.4)), (1, .85, .7), gold).line(hx, hy, nx, ny, 1.25, ink).oval(hx, hy, 1.9, 1.6, ink)
    A.line(nx - .8, ny + 1, nx - 1.2, ny + 2.8 + .3 * chew, .6, _GL_WHITE).line(4, -.4, hx, hy, 1.5, ink)
    A.oval(.2, 0, 5.8, 2.2, ink).line(-5, -.8, -6.8, -2.6 + .5 * sin(t * 16) * (1 if run else one(1 - v / .8)), .8, ink)
    for x, o, c, front in ((3.8, 0, ink, 1), (-4, pi, ink, 0), (5, pi, _ct_dim(ink, .55), 1), (-2.8, 0, _ct_dim(ink, .55), 0)):
        f, w, digs = a + o, 4.2 if go > 1 else 1.6 * go, front and o == 0
        A.leg(x, 1.2, x + w * cos(f) + (-1.4 * max(0, paw) if digs else 0), 4.7 - by * .4 - (1.8 * max(0, sin(f)) * min(1, go) if go else max(0, -paw) * 1.4 if digs else 0), 4.6, -1 if front else 1, .8, c)
    # the edge, and what flies off it
    since = q - .62 if run else v - .1
    push, broke = (max(0, 1 - since / .14) if since > 0 else 0) * 1.8 * abs(cos(since * 60)), not run and v > .1
    if 0 < since < .34:
        for i in range(8):
            l, g = since * _SF_BUTT / .5 if run else since / .4, pi * (.62 + .76 * rnd(i, n))
            B.oval(edge + 20 * l * cos(g) * rnd(n, i + 4), -1 + 8 * l * sin(g) * .6 + 9 * l * l, .9, .9, cyan if i % 3 else _GL_WHITE)
    if paw:
        for i in range(4):
            c = t * 4 + i / 4
            l = c % 1
            B.oval(cx - 2 - 12 * l, 5 - 3.4 * l * rnd(i, math.floor(c)), .75, .75, gold)
    if go > 1:
        for i in range(4):
            B.line(cx - 9 - i * 2, -3 + i * 2, cx - 14 - i * 3, -3 + i * 2, .45, _GL_GRAY)
    if broke:
        B.oval(19.5, 4.3, 1.4, .9, cyan).oval(23, 4.3, .9, .9, cyan)
    hits, pic = 9 if broke else n + (1 if run and q > .62 else 0), M.show()

    def ram(x, y):
        c = pic(x, y)
        if c:
            return c
        X = x - edge - push * (1 - abs(y + .5) / 7)
        if -.5 < X < 2.5:
            if broke and -3.6 + 1.4 * rnd(near(x), 3) < y < 2.6 - 1.4 * rnd(near(x), 8):
                return None
            return None if not broke and hits > 0 and rnd(near(y + 5.5), near(X) + 7) < .09 * hits else cyan + (1,)
        return _sf_ground(x, y) if X < 0 else None
    return ram


def _sf_hippo(t, u):
    # two eyes on the water, and then the mouth
    sin, cos, pi, mix, part, one, rnd, near, gray, red, green = math.sin, math.cos, math.pi, _an_mix, _sf_part, _px_one, _el_rnd, _tc_near, _GL_GRAY, _GL_RED, _GL_GREEN
    M, run, v, q = _SfPic(), u < .1, u - .1, t / 2 % 1
    rise = part(q, .42, .54) * (1 - part(q, .84, .96)) if run else 1
    wide = rise * (.9 + .1 * sin(t * 34)) if run else 1 if v < .2 else 1 - part(v, .2, .28) if v < .28 else .3 * abs(sin((v - .28) * 15)) * one(1 - (v - .28) / .5)
    cx, burst = mix(-20, 2, part(q, 0, .5)) - 22 * part(q, .86, 1) if run else 0, one(1 - abs(q - .5) / .09) if run else 0
    B, A, uy, ly = M.at(0, 0), M.at(cx, mix(4.6, 0, rise) + (.3 * sin(t * 6) * (1 - rise) if run else 0)), mix(-.6, -4.7, wide), mix(2, 4.9, wide)
    if not run and v < .25:
        X, Y = cx + 7, mix(-9, .4, one(v / .2) ** 2)
        M.fill(lambda x, y: math.hypot(x - X, y - Y) < 2.9, lambda x, y: green if math.hypot(x - X, y - Y) > 1.9 else red + (.5,))
    if not run and .22 <= v < .8:
        for i in range(12):
            l, g = v - .22 - .02 * (i % 3), pi * (.06 + .5 * rnd(i, 4))
            y = 1 - 24 * l * sin(g) + 46 * l * l
            if l > 0 and y < 5.4:
                B.oval(cx + 13 + 30 * l * cos(g), y, .85, .85, red if i % 4 else green)
    A.eye(-5.6, -3.2).oval(-5.6, -3.4, 2.3, 2, gray).oval(-10, -4.6, 1.2, 1.3, _SF_TAN)
    if wide > .4:
        A.line(near(cx + 9) - cx, ly - 1, near(cx + 9) - cx, ly - 4.4 * wide, .95, _GL_WHITE)
    A.eye(11, uy - 1, .75)
    if wide < .4:
        A.line(5, 2, 14, 1.4, .5, None).oval(9.4, .8, 4, 3.3, gray).line(-4, .4, 9, .8, 2.7, gray)
    A.oval(10.4, uy, 2.9, 1.9, gray).line(-5, -2.2, 10, uy, 1.5, gray).oval(9, ly, 2.8, 1.2, gray).line(-5, 3, 9, ly, 1.1, gray)
    if wide > .15:
        top = A.to(0, 0)[1]

        def throat(x, y):
            p = (x - cx + 3) / 14
            return 0 < p < .98 and mix(-.4, uy + 1, p) < y - top < mix(2.2, ly - 1, p)
        M.fill(throat, _ct_dim(red, .85) + (30,))
    A.oval(-7.4, .4, 4.8, 4, gray).oval(-17, 2, 9, 3.4, _ct_dim(gray, .8))
    pic, level = M.show(), mix(2, 4.4, rise)

    def hippo(x, y):
        wave = burst * 4.4 * max(0, 1 - abs(abs(x - cx - 2) - 15) / 5)
        return _sf_sea(x, y, level - wave, t if run else 6 + min(v, .8)) or (None if y > level - wave + .8 else pic(x, y))
    return hippo


def _sf_pufferfish(t, u):
    # small, and then not small, and then gone
    sin, cos, pi, mix, part, one, rnd, gold, fin, white = math.sin, math.cos, math.pi, _an_mix, _sf_part, _px_one, _el_rnd, _GL_GOLD, _ct_dim(_GL_GOLD, .7), _GL_WHITE
    M, q = _SfPic(), t / 3 % 1
    B = M.at(0, 0)

    def fish(x, y, r, way, lean, flap):
        big, A = one((r - 2.2) / 3), M.at(x, y, lean, way)
        rx = r * (1.35 - .2 * big)
        A.eye(rx * (.5 - .2 * big) + .3, -r * .36, .75 + .2 * big).oval(rx + .1, r * .22, .8 + .4 * big, .7 + .5 * big, _GL_RED if big > .4 else gold)
        A.oval(-rx * .1, r * .8, rx * .55, r * .24, white).oval(0, 0, rx, r, gold)
        if big > .2:
            for i in range(14):
                g = i / 14 * 2 * pi + .2
                if abs((g + pi) % (2 * pi) - pi) >= .3:
                    A.line(rx * .9 * cos(g), r * .9 * sin(g), (rx + 2.6 * big) * cos(g), (r + 1.5 * big) * sin(g), .5, gold)
        A.line(-rx + .3, 0, -rx - 2.6, -1.6 - .3 * flap, .7, fin).line(-rx + .3, 0, -rx - 2.6, 1.6 - .3 * flap, .7, fin).line(-rx - 2.4, -1.4, -rx - 2.4, 1.4, .6, fin)

    def path(s):
        p = one((s - .58) / .42)
        return mix(8, -25, _gl_ease(p)) + 20 * sin(p * 4 * pi) * math.sqrt(1 - p), 3.6 * sin(p * 7 * pi) * (1 - p)
    if u >= .05:
        v = u - .05
        fish(mix(-25, 0, part(v, 0, .2)), .9 * sin(v * 11) * one(1 - v / .88), mix(1.7, 4.5, part(v, .02, .2)) + .5 * sin(one((v - .16) / .3) * 2 * pi) * one(1 - v), 1, 0, 0)
        return M.show()
    if q < .36:
        fish(mix(-25, 8, q / .36), .8 * sin(t * 8), 1.7, 1, 0, 3 * sin(t * 30))
        B.line(14, -6, 14, -1.4, .5, _GL_GRAY).path(((14, -1.4), (14, 1.4), (12.6, 2), (11.6, .8)), .6, _GL_RED)
    elif q < .58:
        p = (q - .36) / .22
        fish(8, .2 * sin(t * 40), mix(1.7, 4.5, part(p, 0, .28)) + .25 * sin(t * 40), 1, 0, 2 * sin(t * 30))
        for i in range(6 if p < .5 else 0):
            B.oval(8 + (11 + 22 * p) * cos(i * 1.05 + .5), 5 * sin(i * 1.05 + .5), .8, .8, white)
    else:
        (x, y), (x2, y2), p, T = path(q), path(q + .004), (q - .58) / .42, math.floor(t * 30)
        way = 1 if x2 > x else -1
        fish(x, y, mix(4.3, 1.7, p ** .6), -way, one((y2 - y) * -way * .5 + .5) - .5, 3 * sin(t * 50))
        for i in range(1, 12):
            s = q - i * .011
            if s > .58:
                a, b = path(s)
                B.oval(a + (rnd(i, T) - .5) * 2, b + (rnd(T, i) - .5) * 3, 1 - i * .03, 1 - i * .03, _GL_CYAN if i % 2 else white)
    dots = [(math.floor(t * .5 + i / 4), t * .5 + i / 4, i) for i in range(4)]
    dots = [((rnd(n, i) - .5) * 56, 6 - 12 * (c - n)) for n, c, i in dots]
    return M.show(lambda x, y: _GL_CYAN + (0,) if any(math.hypot(x - a, y - b) < .75 for a, b in dots) else None)


def _sf_pelican(t, u):
    # along the top, straight down, and up with a fish
    sin, pi, mix, part, one, ease, red, gold, white, gray = math.sin, math.pi, _an_mix, _sf_part, _px_one, _gl_ease, _GL_RED, _GL_GOLD, _GL_WHITE, _GL_GRAY
    M, v = _SfPic(), u - .1
    if u >= .1:
        p, up, A, hx, hy = part(v, .1, .62), part(v, 0, .12) * (1 - part(v, .66, .84)), M.at(-3, 0), 3, -3.4
        tx, ty, W = mix(15, 14, up), mix(.6, -5.4, up), ((hx + 7, mix(-.4, -3.4, up)), (hx + 2, -2.4), (hx - .2, -1), (hx - .6, 1.2), (-2, 2.6))
        i = min(3, math.floor(p * 4))
        f = p * 4 - i
        fx, fy = mix(W[i][0], W[i + 1][0], f), mix(W[i][1], W[i + 1][1], f)
        A.eye(hx + .4, hy - .2, .6)
        if p < .98:
            A.oval(fx, fy, 1.9, 1.15, red).line(fx + 1.4, fy, fx + 3, fy - .9, .5, red).line(fx + 1.4, fy, fx + 3, fy + .9, .5, red).oval(fx, fy, 3, 2.1, white)
        A.line(hx + 1.4, hy + .1, tx, ty, .75, gold).path(((hx + 1.6, hy + 1), (hx + 6, mix(-.4, -2.6, up) + 1.1 * (1 - p)), (tx - .6, ty + .6)), .8 + .5 * (1 - p), gold)
        A.oval(hx, hy, 2.1, 1.7, white).path(((hx - .4, hy + .6), (hx + .6, -1), (hx - .8, 1), (-1, 2)), 1.15, white)
        A.line(-10, 2.6, -3, 1.4, 1.1, gray).oval(-4, 2, 6.4 + .5 * p, 2.7 + .4 * p, white).line(-9.6, 1.6, -12.6, 2.6, .9, white).line(-4.6, 4, -4.8, 5.2, .7, gold).line(-2.4, 4, -2.2, 5.2, .7, gold)
        return M.show(_sf_ground)
    q = (t / 2 + .62) % 1
    if q < .4:
        cx, cy, lean = mix(-33, 0, q / .4), -1.4 + .4 * sin(t * 5), 0
    elif q < .52:
        p = (q - .4) / .12
        cx, cy, lean = 7 * p, -1.4 + 6.4 * p * p, 1.15 * ease(one(p * 2))
    elif q < .6:
        p = (q - .52) / .08
        cx, cy, lean = 7 + 4 * p, 5 + 2.5 * sin(pi * p), mix(1.15, -.7, p)
    else:
        p = (q - .6) / .4
        cx, cy, lean = 11 + 24 * p, 5 - 6.4 * ease(one(p * 1.8)), -.6 * (1 - ease(one(p * 1.6)))
    A, B, dive, got = M.at(cx, cy, lean), M.at(0, 0), .4 < q < .6, q > .55
    b = .35 + .5 * sin(t * 9) if q < .4 else sin(t * 24)
    A.eye(6.8, -1, .6)
    if got:
        w = sin(t * 40) * .6
        A.oval(11.4, .9, 2, 1.1, red).line(13, .9, 14.6, -.1 + w, .6, red).line(13, .9, 14.4, 2 + w, .6, red)
    A.line(8, -.6, 14.6, .2, .7, gold).line(8.2, .2, 13, .8, 1.5 if got else .8, gold).oval(6.6, -.8, 1.8, 1.4, white).line(3.4, .2, 6, -.4, 1.1, white)
    if dive:
        A.path(((1, -.6), (-4, -1.8), (-9, -1.4)), (1.3, .9), gray)
    else:
        A.path(((1.4, 0), (-1.4, -3.4 * b), (-5.4, -5 * b)), (1.6, 1.1), lambda x, y: gray if math.hypot(x - cx, y - cy) > 4.6 else white).path(((2, 0), (1, -2.4 * b), (-2, -5 * b)), 1, _ct_dim(gray, .65))
    A.oval(0, .3, 5, 1.5, white).line(-4, .3, -7.4, .5, .9, white)
    for c0, x0 in ((.5, 6), (.6, 11)):
        l = (q - c0) / .16
        for i in range(9 if 0 < l < 1 else 0):
            s = (i - 4) * 1.1
            B.oval(x0 + s * (1 + 3 * l), 4 - (9 - abs(s) * 1.2) * 4 * l * (1 - l) * .8, .85, .85, white)
    pic = M.show()
    return lambda x, y: _sf_sea(x, y, 3.6, t) or (None if y > 4.7 else pic(x, y))


def _sf_unicorn(t, u, low=0):
    # over the clouds, with the rainbow right behind it
    sin, cos, pi, mix, part, one, rnd, near, white, gold = math.sin, math.cos, math.pi, _an_mix, _sf_part, _px_one, _el_rnd, _tc_near, _GL_WHITE, _GL_GOLD
    M, bands, run, v, far, gap = _SfPic(), (_GL_RED, gold, _GL_GREEN, _GL_CYAN, _SF_VIOLET), u < .1, u - .1, t * 60, 54
    cx, a, rear = -3 + 3 * sin(t * 1.5) if run else -2, t * 2 * pi * 2.4, 0 if run else part(v, 0, .22) * (1 - part(v, .5, .68))
    j = one(((cx + far - 2) % gap - 12) / 30)
    jump = run and 0 < j < 1
    h, lean = 1.5 * sin(pi * j) if jump else 0, -.3 * cos(pi * j) if jump else .07 * sin(a) if run else -.36 * rear

    def band(x, y):
        return bands[min(4, max(0, math.floor((y + 6 + 2 * low) / 4) + (0 if low else 1)))]
    A = M.at(cx - 1.5 * rear, 1.1 - h - .4 * abs(sin(a)) if run else 1 - .2 * rear, lean)
    fl, kick, hy = sin(a) * .6 if run else 0, sin(v * 30) * rear, -4.3 + (.4 * sin(a + 1) if run else 0)
    A.line(11.2, hy - .8, 15.4, hy - 2.1, .6, gold).eye(10.8, hy - .2, .6).line(9.9, hy - 1, 9.8, hy - 2.1, .6, white).line(10.6, hy, 14, hy + 1.7, 1.25, white)
    for i, c in enumerate((_GL_RED, gold, _GL_CYAN, _SF_VIOLET)):
        A.line(9.2 - i * 1.3, hy - .7 + i * 1.2, 7.4 - i * 1.5 - (1.2 if run else 0), hy - .6 + i * 1.2 + fl, .8, c)
    A.line(5.6, -.6, 9.8, hy + .2, 1.5, white).oval(4, .1, 3.4, 2.1, white).oval(-4.4, .1, 3.5, 2.2, white).line(-4, 0, 4, .2, 1.7, white)
    A.path(((-7.4, -.8), (-10.4, -.6 + (sin(a - 1) if run else 1)), (-14, .4 + (1.3 * sin(a - 2) if run else 2.4))), (1.1, .9), band if run else _SF_VIOLET)
    for hx, o, c, front in ((5, 0, white, 1), (-5.4, 2.4, white, 0), (6, .8, _ct_dim(white, .5), 1), (-4.4, 3.2, _ct_dim(white, .5), 0)):
        f = a + o
        if jump:
            fx, fy = (hx + 4 + o * .6, 2.4 - cos(pi * j)) if front else (hx - 4.6 - o * .2, 3.4 + .8 * cos(pi * j))
        elif run:
            fx, fy = hx + 4.8 * cos(f), 4.4 - 2.6 * max(0, sin(f))
        else:
            fx, fy = (hx + mix(.2, 4 + kick * (-1 if o else 1), rear), mix(4.2, 2.6 + kick, rear)) if front else (hx + 1.6 * rear + o * .1, 4.2 + .6 * rear)
        A.leg(hx, 1.4, fx, fy, 5.6, -1 if front else 1, .8, c)
    if run:
        tx, ty = A.to(-9, 0)

        def rainbow(x, y):
            d = tx - x
            if d < 0:
                return False
            w = 1.1 * sin(x * .32 + t * 11) + ty * .6 * math.exp(-d / 9)
            return -4.6 + w < y < 4 + w and rnd(near(x + far) >> 1, near(y) + 9) > d / 34 - .25
        M.fill(rainbow, band)
    else:
        z, (sx, sy), l = part(v, .46, .58) * (1 - part(v, .68, .84)), A.to(15.4, hy - 2.1), one((v - .5) / .34)
        s = 5.6 * z
        if z > .05:
            M.at(near(sx), near(sy)).line(-s * 1.5, 0, s * 1.5, 0, .5, white).line(0, -s, 0, s, .5, white).oval(0, 0, 1.5 * z, 1.3 * z, gold)
        for i in range(7 if 0 < l < 1 else 0):
            M.at(0, 0).oval(sx + 17 * l * cos(i * .9), sy + 8 * l * sin(i * .9) + 4 * l * l, .8, .8, bands[i % 5])
    pic = M.show()

    def unicorn(x, y):
        c = pic(x, y)
        if c or not run:
            return c or _sf_ground(x, y)
        w = (x + far) % gap - 29
        if math.hypot((w + 3.4) / 4, (y - 4.4) / 2) < 1 or math.hypot((w - .6) / 4, (y - 3) / 2.6) < 1 or math.hypot((w - 4.6) / 3.4, (y - 4.6) / 1.7) < 1:
            return _GL_GRAY + (1,)
        for i in range(4):
            if abs(y + 4.6 - i * 2.3) < .6 and abs((x + far * (.3 + i * .08) + i * 17) % 62 - 31) < .6:
                return white + (0,)
        return None
    return unicorn


def _sf_alligator(t, u):
    # every ticket that comes near it gets closed
    sin, cos, pi, mix, part, one, rnd, ink, dark, cyan, white = math.sin, math.cos, math.pi, _an_mix, _sf_part, _px_one, _el_rnd, _GL_GREEN, _ct_dim(_GL_GREEN, .58), _GL_CYAN, _GL_WHITE
    M, run, v, step = _SfPic(), u < .1, u - .1, .75
    B, n = M.at(0, 0), math.floor(t / step)
    q, a, mv = t / step - n, t * 30, 1 if run else 0
    cx, by = -3 + 2.5 * sin(t * 2.1) + 3.4 * sin(pi * one((q - .4) / .5)) if run else -2, .3 * sin(a) if run else 0
    if run:
        wide = .12 + .88 * part(q, .06, .5) if q < .62 else 1 - part(q, .62, .7) + .12 * part(q, .74, .96)
    else:
        wide = 1 if v < .12 else 1 - part(v, .12, .18) + (.4 * abs(sin((v - .18) * 13)) * one(1 - (v - .18) / .5) if v > .18 else 0)
    up, lo, A = -.52 * wide, .2 * wide, M.at(cx, by)

    def J(g, d, o, d2, o2):
        c, s = cos(g), sin(g)
        return 3 + d * c - o * s, 1.5 + d * s + o * c, 3 + d2 * c - o2 * s, 1.5 + d2 * s + o2 * c

    def ticket(x, y, g):
        c, s = cos(g), sin(g)

        def test(X, Y):
            return abs((X - x) * c + (Y - y) * s) < 2.6 and abs((Y - y) * c - (X - x) * s) < 1.7
        M.fill(test, lambda X, Y: None if abs((Y - y) * c - (X - x) * s) < .5 and abs((X - x) * c + (Y - y) * s) < 1.4 else cyan + (-12,))
    A.eye(4, -1, .75).oval(3.8, -.9, 1.7, 1.5, ink)
    if wide > .2:
        A.line(*J(up, 11.6, .6, 11.4, 2.2), .55, white).line(*J(lo, 10.6, .6, 10.4, -1), .55, white)
    else:
        for d in (4.5, 6.5, 8.5, 10.5, 12.5):
            A.line(*J(0, d, .3, d, .7), .5, None)
    x, y = J(up, 12.6, -.9, 0, 0)[:2]
    A.oval(x, y, 1.5, 1.2, ink).line(*J(up, 0, -.5, 12.6, -.1), .95, ink).line(*J(lo, 0, 1.3, 12, 1.1), .8, ink)
    if run and q < .66:
        ticket(mix(cx + 42, cx + 11, q / .66), 1 - 2.4 * sin(q * 7), .5 * sin(t * 9))
    elif not run and v < .14:
        ticket(cx + 11, .6, .1)
    since = (q - .66) * step if run else v - .14
    for i in range(7 if 0 < since < .3 else 0):
        l, g = since / .3, pi * (1.1 + .9 * rnd(i, n))
        B.oval(cx + 13 + 12 * l * cos(g) * .9 + 5 * l, 1 + 9 * l * sin(g) + 9 * l * l, .8, .8, cyan)
    if wide > .3:
        ox, oy = A.to(3, 1.5)
        M.fill(lambda x, y: 0 < x - ox < 10 and up < math.atan2(y - oy, x - ox) < lo, _GL_RED + (12,))

    def wag(i):
        return mv * 1.1 * sin(t * 15 - i * 1.1)
    A.line(2, 1.6, -4, 1.4, 2.1, ink).path(((-4, 1.6), (-9, 2.2 + wag(1) * .5), (-14, 2.8 + wag(2)), (-19, 2.4 + wag(3) * 1.5)), (1.9, 1.3, .8), ink)
    for i in range(6):
        A.line(1 - i * 2.8, i * .18, .4 - i * 2.8, -1.3 + i * .34, .5, dark)
    for x, o, c in ((1, 0, ink), (-6, pi, ink), (2.8, pi, dark), (-4.2, 0, dark)):
        A.path(((x, 2.4), (x + 1.2, 3.4), (x + 2.2 * cos(a + o) * mv, 4.9 - by - 1.2 * max(0, sin(a + o)) * mv)), .8, c)
    pic = M.show()
    return lambda x, y: pic(x, y) or _sf_ground(x, y, a if run else 0, 8 if run else 11)


def _sf_armadillo(t, u):
    # a run, a ball, and then both walls
    sin, cos, pi, mix, part, one, rnd, near, hyp, ink, shade, feet = math.sin, math.cos, math.pi, _an_mix, _sf_part, _px_one, _el_rnd, _tc_near, math.hypot, _SF_TAN, _ct_dim(_SF_TAN, .75), _ct_dim(_SF_TAN, .5)
    M, run, q = _SfPic(), u < 0, t / 3 % 1
    B = M.at(0, 0)

    def ball(x, y, g, sx=1):
        c, s = cos(g), sin(g)

        def shell(a, b):
            X, Y = (a - x) / sx, (b - y) * sx
            w = X * c + Y * s
            if hyp(X, Y) > 4.1:
                return ink
            return _GL_WHITE if Y * c - X * s > 2.2 and abs(w) < 2.6 else None if near(w) % 4 == 0 else ink
        M.fill(lambda a, b: hyp((a - x) / sx, (b - y) * sx) < 5, shell)

    def walk(x, y, a, mv, curl, tilt=0):
        A, c, k, s = M.at(x, y, tilt), 1 - curl, cos(tilt), sin(tilt)
        A.eye(8.4 * c, .4, .75).line(7.4 * c, -1.2, 6.8 * c, -3.2, .85, shade).path(((6 * c, .6), (8.8 * c, .4), (12 * c, 1.8)), (1.6, .8), shade)

        def shell(m, n):
            h = (n - y) * k - (m - x) * s
            return h < 1.9 and hyp(((m - x) * k + (n - y) * s) / mix(7.6, 5, curl), (h - 1.9) / mix(5.6, 7, curl)) < 1

        def stripes(m, n):
            w = (m - x) * k + (n - y) * s
            return None if near(w) % 4 == 0 and abs(w) < 6 and n - y > -2.6 else ink
        M.fill(shell, stripes)
        A.path(((-6.6 * c, 1.2), (-10.4 * c, 2), (-14 * c, 1.4 + .6 * sin(a))), (.9, .6), shade)
        for f, o in ((-4, 0), (4, pi), (-2.2, pi), (5.4, 0)):
            A.line(f * c, 1.6, f * c + 1.8 * cos(a + o) * mv, 3.7 - 1.2 * max(0, sin(a + o)) * mv, .85, feet if o else shade)
    if not run:
        o = part(u, .26, .4)
        if not o:
            roll = part(u, 0, .26)
            ball(mix(-20, 0, roll), .8, roll * 5)
        else:
            w = .16 * sin((u - .36) * 19) * one(1 - (u - .36) / .54)
            walk(1.5 * w, 1.3, 0, 0, 1 - o, w)
            for i in range(3 if u > .36 else 0):
                g = (min(u, .9) - .36) * 9 + i * 2.1
                B.oval(9 + 5.4 * cos(g), -4.4 + 1.1 * sin(g), .9, .9, _GL_GOLD)
    elif q < .3:
        walk(mix(-20, 4, q / .3), 1.3, t * 32, 1, part(q, .25, .3))
    elif q > .95:
        walk(-20, 1.3, t * 32, .3, 1 - part(q, .95, 1))
    else:
        end = (q - .3) / .65
        s = end * 180 + 29
        m = s % 100
        x, way = m - 25 if m < 50 else 75 - m, 1 if m < 50 else -1
        edge, X = 25 - abs(x), mix(x, -20, part(end, .9, 1)) if end > .9 else x
        ball(X, .8 - 1.6 * abs(sin(s * .16)) * (1 - part(end, .85, 1)), way * s / 4, .72 + .28 * edge / 2.4 if edge < 2.4 else 1)
        for i in range(6 if edge < 4 else 0):
            B.oval((1 if x > 0 else -1) * (28 - (4 - edge) * 2 * rnd(i, math.floor(s / 50))), -5 + i * 2, .8, .8, _GL_GOLD)
        for i in range(1, 4):
            B.line(X - way * (6 + i * 3), -3 + i * 2, X - way * (8 + i * 5), -3 + i * 2, .5, _GL_GRAY)
    return M.show(lambda x, y: _sf_ground(x, y) or (_GL_GRAY + (0,) if run and abs(x) > 29 else None))


def _sf_dragon(t, u):
    # it burns through everything you give it
    sin, mix, part, one, rnd, near, floor, exp, hyp = math.sin, _an_mix, _sf_part, _px_one, _el_rnd, _tc_near, math.floor, math.exp, math.hypot
    M, run, v, ink, dark, gold, gray = _SfPic(), u < .1, u - .1, _GL_RED, _ct_dim(_GL_RED, .58), _GL_GOLD, _GL_GRAY
    B, n, T = M.at(0, 0), floor(t / 1.5), floor(t * 24)
    q, beat, mv, land = t / 1.5 - n, sin(t * 11) if run else 0, 1 if run else 0, 0 if run else part(v, 0, .14)
    blow = part(q, .34, .46) * (1 - part(q, .84, .94)) if run else part(v, 0, .08) * (1 - part(v, .36, .5))
    rear = part(q, .18, .32) * (1 - part(q, .32, .42)) if run else 0
    A = M.at(-13 + 4 * sin(t * 1.9) - 1.6 * blow if run else mix(-12, -14, land), .9 + 1.1 * sin(t * 2.6) - .8 * beat if run else mix(0, 1.1, land), -.06 * beat)
    hx, hy, jaw, fy = 8.4 - 2.2 * rear + .8 * blow, -2.5 - .8 * rear + .7 * blow, 1.2 * blow, mix(1, 2.2, blow)
    mx, my = A.to(hx + 3.4, hy + .6)
    A.eye(hx + .2, hy - .3, .6).line(hx - .8, hy - .9, hx - 3.6, hy - 2.3, .6, gold + (-12,)).line(hx, hy, hx + 3.2, hy + .1 - .2 * jaw, 1, ink).line(hx, hy + .9, hx + 2.6, hy + 1 + jaw, .65, ink)
    A.oval(hx, hy + .1, 1.9, 1.6, ink).path(((3, 0), (5.4, -.2), (hx - 1, hy + .6)), (1.6, 1.3), ink).line(-2, 1.7, 3, 1.5, .7, gold + (-3,)).oval(0, .3, 4.6, 2, ink)
    A.path(((-3.6, .4), (-7.6, 1.6 + .5 * sin(t * 7) * mv), (-11.4, .8 + 1.1 * sin(t * 7 - 1) * mv), (-14.4, -.8 + 1.5 * sin(t * 7 - 2) * mv)), (1.4, 1, .7), ink).line(-14.4, -1.2, -15.6, -2.4, .9, gold)
    if run:
        A.line(-1.6, 2, -3.6, 3, .8, dark).line(1.8, 2, .2, 3.2, .8, dark)
    else:
        for x, c in ((-2.4, ink), (2.4, ink), (-.8, dark), (3.6, dark)):
            A.path(((x, 1.4), (x + .7, 2.6), (x, 3.9)), .85, c)
    w = beat if run else 1.05
    P = (A.to(1.6, -.8), A.to(-3.6, -1 - 5.2 * w), A.to(-8.4, -.6 - 1.8 * w), A.to(-3.4, .2))
    sides = [(P[i], P[(i + 1) % 4]) for i in range(4)]

    def wing(x, y):
        k = sum((r[0] - p[0]) * (y - p[1]) - (r[1] - p[1]) * (x - p[0]) > 0 for p, r in sides)
        return k in (0, 4)
    M.fill(wing, dark + (14 if run else 0,))
    B.line(P[0][0], P[0][1], P[1][0], P[1][1], .7, dark if run else ink)
    # the fire starts at the mouth, and it leaves from there too
    reach, start = 32 * part(q, .36, .56) if run else 40 * part(v, .02, .16), 32 * part(q, .8, .96) if run else 40 * part(v, .34, .5)
    if blow > .02 or 0 < start < 31:
        def fire(x, y):
            d, k = x - mx, floor(y / 2)
            if d < start + (6 * rnd(k + 9, T) if start else 0) or d > reach - 5 * rnd(k, T):
                return False
            return abs(y - my - fy * (1 - exp(-d / 12))) < (.7 + 4.6 * (1 - exp(-d / 11))) * (.72 + .45 * rnd(floor(d / 2) - T * 2, k)) and rnd(near(x) + T * 7, near(y) + T * 3) < 1.12 - .3 * d / 32

        def heat(x, y):
            d = x - mx
            e = abs(y - my - fy * (1 - exp(-d / 12))) / (.7 + 4.6 * (1 - exp(-d / 11))) + .5 * (rnd(floor(x / 2) + T * 5, floor(y / 4) + T) - .5) + .012 * d
            return _GL_WHITE if e < .22 else gold if e < .55 else (255, 132, 24) if e < .85 else ink
        M.fill(fire, heat)

    def coin(x0, y0):
        M.fill(lambda x, y: hyp(x - x0, y - y0) < 1.9, lambda x, y: None if hyp(x - x0, y - y0) < .8 else gold)
    for i, y in enumerate((1, -2.6, 2.6, -.6, 1.8)):
        x, y = (mix(46, 8, one(q / .5)) if run else 8) + i * 5.4, y + .5 * sin(t * 6 + i * 2)
        l = (q - (.44 + .035 * i + .03)) * 2.2 if run else (v - .1 - i * .02) * 1.9
        if l <= 0:
            coin(x, y)
        elif l < 1:
            for j in (0, 1):
                B.oval(x + (rnd(i, j + n) - .5) * 8 * l, y + 5 * l - 3 * l * rnd(j, i), .8, .8, gray)
    for i in range(0 if run else 3):
        l = one((v - .46 - i * .06) / .3)
        if l > 0:
            B.oval(mx + 2.6 + 3.2 * i * l, my - .4 - (1 + i * 1.1) * l, .9 + .55 * i * l, .8 + .4 * i * l, gray)
    pic = M.show()
    return lambda x, y: pic(x, y) or (_sf_wind(x, y, t * 46) or _sf_ground(x, y, t * 46, 8) if run else _sf_ground(x, y))


def _sf_whale(t, u):
    # it does not fit, so it goes by in parts
    sin, mix, part, one, rnd, near, sqrt, blue, white, cyan, red = math.sin, _an_mix, _sf_part, _px_one, _el_rnd, _tc_near, math.sqrt, _SF_BLUE, _GL_WHITE, _GL_CYAN, _GL_RED
    M, v = _SfPic(), u - .1
    B = M.at(0, 0)
    if u >= .1:
        A, s = M.at(-2, mix(9, 1.6, part(v, 0, .2))), part(v, .18, .34)
        top = mix(-2, -5.3, s)
        if s:
            B.line(1.4, -.8, 1.4, top, 1, cyan)
        A.eye(8, 0).oval(1, 2.6, 5, 1.7, white).oval(2, .4, 11.6, 3.5, blue).path(((-7, .6), (-12, -.6), (-15, -3)), (2, 1.2), blue).line(-15, -3, -18.6, -5, 1, blue).line(-15, -3, -12.4, -5.6, 1, blue)
        if s:
            x, l = 1.4 + sin(v * 30) * .2 * one(1 - v / .84), min(v, .84) * 3 % 1
            B.line(1.4, -2.4, x, top, .9, cyan)
            for d in (-1, 1):
                B.path(((x, top), (1.4 + d * 3.4 * s, top - .1), (1.4 + d * 6 * s, top + 1.9 * s)), .85, cyan).oval(1.4 + d * 7, -3.2 + 4 * l, .8, .9, cyan)
        pic = M.show()
        return lambda x, y: _sf_sea(x, y, 3.6, 6 + min(v, .84)) or (None if y > 4.6 else pic(x, y))
    # hx is the tip of its nose
    hx, sway = mix(-34, 162, t / 3 % 1), .6 * sin(t * 4)
    B.oval(hx - 17, -.6 + sway, .9, 1, white).oval(hx - 17, -.6 + sway, 2, 2.1, None).oval(hx - 17, -.6 + sway, 3, 3, blue)
    M.fill(lambda x, y: hx - 24 < x < hx - 1 and abs(y - 2.4 - sway + (x - hx + 12) ** 2 * .012) < .5, None)
    M.fill(lambda x, y: hx - 66 < x < hx - 6 and any(abs(y - 3.6 - g * 1.5 - sway) < .42 for g in (0, 1, 2)), None)
    B.path(((hx - 38, 1 + sway), (hx - 46, 3.6 + sway + 1.4 * sin(t * 5)), (hx - 53, 4.6 + sway + 2.2 * sin(t * 5))), (2.2, 1.4), _ct_dim(blue, .6))

    def body(x, y):
        d = hx - x
        if d < 0 or d > 112:
            return False
        r = sqrt(1 - ((14 - d) / 14) ** 2) if d < 14 else 1
        top = -6 * r if d < 14 else -7 if d < 66 else mix(-7, -1, (d - 66) / 46)
        low = 1 + 6 * r if d < 14 else 7 if d < 60 else mix(7, 1.2, (d - 60) / 52)
        return top < y - sway < low
    M.fill(body, lambda x, y: white if y - sway > 2.8 and hx - x < 66 or rnd(near(x - hx) >> 1, near(y) + 30) < .035 else blue)
    f = 3 * sin(t * 7)
    for s in (-1, 1):
        B.path(((hx - 110, sway), (hx - 118, s * 2.6 + sway + f * .4), (hx - 127, s * 5 + sway + f * .6)), (1.8, 1.3), blue)
    for i, y in enumerate((-2.4, 2.2, -.2, 3.8, -3.8)):
        x = hx + 8 + i * 5 + 2 * sin(t * 9 + i)
        B.oval(x, y, 1.7, .95, red).line(x - 1.4, y, x - 2.8, y - .8 + .8 * sin(t * 40 + i), .55, red)
    air = []
    for i in range(7):
        c = t * .8 + i / 7
        l = c - math.floor(c)
        air.append(((rnd(math.floor(c), i) - .5) * 58 + 9 * l, 6 - 12 * l))
    return M.show(lambda x, y: cyan + (0,) if any(math.hypot(x - a, y - b) < .8 for a, b in air) else None)


# the hamster from the front, once it sits down, dot by dot: b is an ear, o is an eye, w is a cheek, and p is its nose
_SF_PET = ('bb..........bb', 'bbttttttttttbb', '.tttoottoottt.', '.tttoottoottt.', 'wwwwttppttwwww', 'wwwwttppttwwww', '.wwwttoottwww.', '.wwwttttttwww.', '.tttttttttttt.', '..tt......tt..')
_SF_PET_INK = {'t': _SF_TAN, 'b': _SF_BROWN + (.4,), 'w': _GL_WHITE + (.3,), 'p': _GL_RED + (.6,), 'o': None}


def _sf_hamster(t, u):
    # the wheel came loose a while ago
    sin, cos, pi, mix, one, rnd, floor, white, gray, tan, brown = math.sin, math.cos, math.pi, _an_mix, _px_one, _el_rnd, math.floor, _GL_WHITE, _GL_GRAY, _SF_TAN, _SF_BROWN

    def X(s):
        return 20 * sin(s * 1.9) + 2.5 * sin(s * 5.3)
    M, run = _SfPic(), u < 0
    wx, vel, B = X(t) if run else mix(X(t - u), -8, _sf_part(u, 0, .14)), (X(t + .02) - X(t)) / .02, M.at(0, 0)
    way, g = math.tanh(vel / 5) if run else 1, wx / 5.6

    def pet(x, y, lean, d, mv, size=1):
        A, a = M.at(x, y, lean, d, size), t * 42
        A.eye(2.8, -.6, .75).oval(.2, -2.2, 1, .95, tan).oval(2.5, -.3, 2, 1.7, tan).oval(1.4, 1.2, 1.9, .8, white).oval(-.6, .1, 3.3, 1.9, brown).oval(-4, .2, .7, .6, brown)
        for s, o in ((1.8, 0), (-2, pi)):
            A.line(s, 1.4, s + 1.5 * cos(a + o) * mv, 2.3 - .7 * max(0, sin(a + o)) * mv, .6, white)
    if run:
        an = pi / 2 - (one(vel / 90 + .5) - .5) * .9
        pet(wx + 3 * cos(an), .1 + 2.6 * sin(an), an - pi / 2, (-.3 if way < 0 else .3) if abs(way) < .3 else way, 1)
    elif u < .6:
        p = u / .6
        an = pi / 2 - 4 * pi * (p * (1.35 - .35 * p))
        pet(wx + 2.7 * cos(an), .1 + 2.6 * sin(an), an - pi / 2, 1, .4)
    else:
        p, b = one((u - .6) / .2), one((u - .8) / .12)
        if p >= 1:
            top = -4 - 1.6 * sin(pi * b)

            def dot(m, n):
                r, c = floor(n - top), floor(m - 2)
                k = _SF_PET[r][c] if 0 <= r < 10 and 0 <= c < 14 else '.'
                return '' if k == '.' else k
            M.fill(dot, lambda m, n: _SF_PET_INK[dot(m, n)])
        else:
            pet(mix(wx, 9, p), mix(2.7, 1.9, p) - 5.5 * sin(pi * p) * .8 - .8 * sin(pi * b), 2 * pi * p, 1, 0, 1 + .45 * p)
    M.fill(lambda x, y: 4.8 < math.hypot(x - wx, y) < 5.9, lambda x, y: white if (math.atan2(y, x - wx) - g) * 8 / pi % 2 < .5 else gray)
    M.fill(lambda x, y: math.hypot(x - wx, y) < .9, gray)
    for i in range(3):
        a = g + i * pi / 3
        B.line(wx - 5 * cos(a), -5 * sin(a), wx + 5 * cos(a), 5 * sin(a), .42, _SF_DARK)
    fast, s = one(abs(vel) / 30) if run else 0, 1 if vel > 0 else -1
    for i in range(7 if fast > .3 else 0):
        c = t * 3 + i / 7
        l = c - floor(c)
        B.oval(wx - s * (6 + 15 * l * fast), 5 - 7 * l * (1 - .6 * l) * rnd(floor(c), i), .75, .75, _GL_GOLD)
        if i < 4:
            B.line(wx - s * (8 + 3 * i), -4.4 + i * 2.2, wx - s * (8 + 3 * i + 7 * fast), -4.4 + i * 2.2, .45, gray)
    return M.show(_sf_ground)


def _sf_seal(t, u):
    # across the floor on its belly, and the ball never touches it
    sin, cos, pi, one, part, ink, white = math.sin, math.cos, math.pi, _px_one, _sf_part, (124, 152, 196), _GL_WHITE
    M, run, v, q, fin = _SfPic(), u < .1, u - .1, t / .5 % 1, _ct_dim(ink, .62)

    def look(s):
        return math.tanh(3.4 * cos(s * 1.7)) if run else 1

    def X(s):
        return 11 * sin(s * 1.7) if run else -3
    B, way, cx, flap = M.at(0, 0), look(t), X(t), sin(t * 15) if run else 0
    A, dip = M.at(cx, 0, 0, way), .7 * max(0, 1 - min(q, 1 - q) * 7) if run else .5 * sin(pi * one((v - .1) / .16))
    nx, ny = 10.4 if run else 4.6, .5 + dip * .6
    bx, by = X(t - .03) + look(t - .05) * nx, ny - 2.6 - 3 * (sin(pi * q) if run else 1 - one(v / .12) ** 2)
    M.fill(lambda x, y: math.hypot(x - bx, y - by) < 2.05, _GL_RED)
    hx, hy = nx - 3.2, ny + 1.1
    A.eye(hx + .2, hy - .3, .6).line(hx, hy + .2, nx, ny + .5, .95, ink).oval(hx, hy, 2.7, 2.2, ink)
    if run:
        A.path(((3, 3), (1.4, 4.4), (-1.4 + 1.6 * flap, 5)), .8, fin).path(((hx - .6, hy + .6), (4.2, 2.2), (2, 3)), 1.4, ink).oval(-2.4, 3.3, 6, 2.3, ink).line(-6, 3.9, -10.4, 4.3, 1.2, ink)
    else:
        c = abs(sin((v - .16) / .17 * pi)) * part(v, .14, .2) if v < .84 else 0
        for s in (-1, 1):
            A.path(((2, 3.4), (6, 3 + s * (.5 + .8 * c)), (9.6, 2.6 + s * (.5 + 1.9 * c))), .8, white)
        A.path(((hx - .4, hy + .4), (-.6, 2.4), (-2, 3)), 1.8, ink).oval(-2, 3, 4.2, 2.6, ink).line(-5, 4, -9.6, 4.4, 1.2, ink)
    for s in (-1, 1):
        A.line(-10.4, 4, -13.6, 3.6 + s * 1.3 + .7 * flap, .7, fin)
    for i in range(8 if run and abs(way) > .5 else 0):
        c = t * 3 + i / 8
        l = c - math.floor(c)
        B.oval(cx - (1 if way > 0 else -1) * (11 + 15 * l), 4.8 - 7 * l * (1 - .7 * l) * _el_rnd(math.floor(c), i), .75, .75, _GL_CYAN)
    return M.show(_sf_ground)


_SF_KINDS = {'owl': (_sf_owl, 'Reviewing code', 'Looks good to me'), 'ram': (_sf_ram, 'Pushing to main', 'Pushed'), 'hippo': (_sf_hippo, 'Eating the backlog', 'All eaten'), 'pufferfish': (_sf_pufferfish, 'Unzipping', 'Unzipped'), 'pelican': (_sf_pelican, 'Fetching', 'Fetched'), 'unicorn': (_sf_unicorn, 'Raising a round', 'Raised'),
             'alligator': (_sf_alligator, 'Closing tickets', 'All closed'), 'armadillo': (_sf_armadillo, 'Retrying', 'It worked'), 'dragon': (_sf_dragon, 'Burning tokens', 'All burned'), 'whale': (_sf_whale, 'Starting Docker', 'Docker is up'), 'hamster': (_sf_hamster, 'Running the loop', 'Loop finished'), 'seal': (_sf_seal, 'Juggling tasks', 'All handled')}
SAFARI = list(_SF_KINDS)
_SF_FULL, _SF_TURN = 6, 8


def _sf_put(s, row, oy, kind, t, end=None, text=None, said=None, over=False):
    draw, busy, done = _SF_KINDS[kind]
    u, i = t - end if end is not None and t >= end else -1, SAFARI.index(kind)
    # the picture tears now and then, every time the ram hits the edge, and once more when it is done. After that it does not move at all
    at, v = end + _AN_STILL if u > _AN_STILL else t, min(u, _AN_STILL)
    torn = u < .12 if u >= 0 else (math.floor(t * 12) + i * 5 + 8) % 19 < 2 or (kind == 'ram' and abs(t / _SF_BUTT % 1 - .66) < .04)
    _gl_paint(s, row, oy, draw(at, v, oy) if kind == 'unicorn' else draw(at, v), at, i + 71, torn, 60, (), 0 if u >= _AN_STILL else .7)
    # what it is doing goes on the right, or on the line above
    c, r = (12, row - 1) if over else (_GL_AT, row + 1)
    if u >= _GL_DONE:
        s.say(c, r, '✔', _GL_GREEN)
        s.say(c + 2, r, said or done, _GL_WHITE)
    else:
        s.say(c, r, text or busy, _GL_WHITE)


def safari_lines(kind, t, end=None, text=None, said=None, bg=(40, 40, 40), color=True):
    """One of the third set of glitch animals, t seconds in: three lines, 51 wide. kind is one of SAFARI, and end is when the job was done."""
    s = _Sheet(51, 3)
    _sf_put(s, 0, 0, kind, t, end, text, said)
    return s.lines(bg, color)


def safari_all(t, bg=(40, 40, 40), color=True, tall=True):
    """All twelve, two side by side, each with its name on top. In a small window (tall=False) it is six, and then the other six."""
    if not tall:
        s, later = _Sheet(51, 23), t >= _SF_TURN
        for i in range(6):
            _sf_put(s, i * 4, 0, SAFARI[i + 6 * later], t - _SF_TURN * later, _SF_FULL)
        return s.lines(bg, color)
    s = _Sheet(63, 35)
    for i, k in enumerate(SAFARI):
        p, row = _CtHalf(s) if i > 5 else s, i % 6 * 6
        p.say(0, row, k, _GL_GRAY)
        _sf_put(p, row + 1, 1, k, t, _SF_FULL, over=True)
    return s.lines(bg, color)


def _safari_main(args):
    if args[:1] and args[0] in ('--help', '-h'):
        print('The third set of glitch animals: {}.\n\n  cli-kit safari                  all twelve\n  cli-kit safari owl npm test     runs it, and the owl winks when it is done'.format(', '.join(SAFARI)))
        return 0
    if not args:
        size = _tc_size()
        tall = size[0] >= 63 and size[1] > 35
        return _sheet_run('safari', [], 35 if tall else 23, 63 if tall else 51, 0, 8.4 if tall else _SF_TURN + 8.4, lambda t, p, end, ok, bg, color: safari_all(t, bg, color, tall))
    kind, cmd = args[0], args[1:]
    if kind not in _SF_KINDS:
        print('No animal called "{}" here. Try one of these: {}'.format(kind, ', '.join(SAFARI)), file=sys.stderr)
        return 1
    return _sheet_run('safari', cmd, 3, 51, 1.8, 8.4, lambda t, p, end, ok, bg, color: safari_lines(kind, t, (end if ok else None) if cmd else _SF_FULL, None, None, bg, color), False)


# bones: one skeleton, six agent jobs

def _bn_skull(x, y, jaw=0, look=0, down=0, shut=False):
    """A skull from the front, 14 wide and 12 tall: 1 is bone, 0 is a hole in it, and -1 is outside. jaw is how far it hangs, and shut closes the eyes."""
    odd = math.floor(x + 60) % 2
    if math.hypot(x / 7, (y + 1.5) / 4.4) < 1 or (abs(x) < 4.2 and 0 < y < 3):
        if math.hypot((abs(x - look * .5) - 3) / 1.3, y + .9 - down * .5) < 1.55:
            return 1 if shut and y > -1 else 0
        return 0 if (abs(x - look * .3) < .7 and 1 < y < 2.2) or (y > 2 and odd) else 1
    Y = y - jaw
    if abs(x) < 3.8 and y >= 3 and Y < 5.8:
        if Y < 3.9:
            return 0 if jaw > .5 or odd else 1
        return 0 if Y < 4.6 and odd else 1
    return -1


def _bn_bone(x, y, a, b, c, d, w=.8):
    return _gl_seg(x, y, a, b, c, d) < w or math.hypot(x - a, y - b) < w + .55 or math.hypot(x - c, y - d) < w + .55


def _bn_fat(x, y, a, b, c, d, w=.75, k=1.05):
    """A bone with two knuckles on each end."""
    if _gl_seg(x, y, a, b, c, d) < w:
        return True
    n = math.hypot(c - a, d - b) or 1
    nx, ny = -(d - b) / n * k, (c - a) / n * k
    return any(math.hypot(x - X - nx, y - Y - ny) < 1.1 or math.hypot(x - X + nx, y - Y + ny) < 1.1 for X, Y in ((a, b), (c, d)))


def _bn_head(x, y, cx, cy, **o):
    """The skull's color here, None for a hole in it, or False for outside."""
    k = _bn_skull(x - cx, y - cy, **o)
    return False if k < 0 else _GL_WHITE + (4,) if k else None


# each one gives the color of a dot, from the middle: x is -30 to 30, y is -6 to 6. u is seconds since it was done, or -1
def _bn_thinking(t, u):
    # it taps its skull, until the thought turns into a light
    one, ease, seg, hyp, sin = _px_one, _gl_ease, _gl_seg, math.hypot, math.sin
    on, q = u < 0, t % .62 / .62
    tap = (1 - ease(q / .5) if q < .5 else ((q - .5) / .18) ** 2 if q < .68 else 1) if on else 0
    hit, up, lit = on and q > .68, 0 if on else ease(one(u / .22)), 0 if on else one((u - .08) / .16)
    pop = 1 if on else 1 + .08 * sin(math.pi * one((u - .08) / .3))
    fx, fy, kx, ky = -26.4 + 3.4 * tap - 1 * up, -1.6 - 3.4 * up, -27.6 + 1.6 * tap, 1.6 - up
    look, dots = 1 + 1.4 * sin(t * 1.4) if on else 2, [max(0, sin(t * 6 - i * .9)) for i in range(3)]

    def dot(x, y):
        h = _bn_head(x, y, -14 + (.7 if hit else 0), 0, look=look, down=-1, jaw=.8 * lit)
        if h is not False:
            return h
        if seg(x, y, fx, fy, kx, ky) < .95 or seg(x, y, kx, ky, -26.4, 7) < 1.15 or hyp(x - kx, y - ky) < 1.5:
            return _GL_WHITE + (5,)
        if hyp(x + 4.6, y - 2.8) < 1.1 or hyp(x + .6, y - 1.4) < 1.7:
            return _GL_CYAN + (4,)
        X, Y = (x - 16.5) / pop, (y + .3) / pop
        a = math.atan2(Y / 5.4, X / 12.6)
        r = hyp(X / 12.6, Y / 5.4) / (1 + .055 * math.cos(a * 8))
        if r >= 1.02:
            return None
        if r > (.8 if abs(sin(a)) > .75 else .9):
            return _GL_CYAN + (3,)
        if on:
            return _GL_GOLD + (5,) if any(hyp(X + 6 - i * 6, Y - .9 + 2 * j) < 1.75 for i, j in enumerate(dots)) else None
        if abs(X) < 1.9 and 1.6 < Y < 3.8:
            return _GL_GRAY + (7,)
        if hyp(X / 1.25, Y + 1) < 2.9 * lit:
            return _GL_GOLD + (6,)
        return _GL_GOLD + (5,) if lit == 1 and abs(Y + .8) < .6 and 5.2 < abs(X) < 8.4 else None
    return dot


def _bn_reading(t, u):
    # it turns the pages, and shuts the book
    on, q = u < 0, t % 1.1 / 1.1
    turn = _gl_ease(_px_one((q - .5) / .42)) if on else 0
    wide, tall, n = 12.4 * math.cos(math.pi * turn), 3.4 * math.sin(math.pi * turn), math.floor(t / 1.1)
    shut = 0 if on else _gl_ease(_px_one(u / .28))
    w, look, down = 14 * (1 - shut) + 8 * shut, -1.4 + 4.4 * (q * 2 % 1) if on else 0, 1.6 if on else 0

    def dot(x, y):
        h = _bn_head(x, y, -18, 0, look=look, down=down)
        if h is not False:
            return h
        X = x - 11
        if shut > .55:
            if abs(X) > 9 or abs(y) > 5.4:
                return None
            if X < -6.8:
                return _GL_WHITE + (3,)
            if abs(y) < 2.2 and abs(X - 1) < 4.4:
                return _GL_WHITE + (4,) if _bn_skull((X - 1) * 1.9, y * 2.6) == 1 else None
            return _GL_RED + (3,)
        if any(_bn_bone(x, y, 11 + s * (w - .4), 3.2, 11 + s * (w + 2.4), 6.4, 1) for s in (-1, 1)):
            return _GL_WHITE + (6,)
        if .03 < turn < .97:
            p = X / wide
            if .04 < p < 1 and -2.4 - tall * p < y < 4 - tall * p:
                return _GL_WHITE + (5,)
        if abs(X) > w or y < -3.4 or y > 5:
            return None
        dip = math.exp(-abs(X) / 2.4)
        top, low = -3.2 + dip, 4 + dip * .9
        if y < top or y > low + .9:
            return None
        if abs(X) < .7 or abs(X) > w - 1.2 or y < top + 1 or y > low:
            return _GL_CYAN + (3,)
        row = math.floor(y + 20)
        return _GL_GRAY + (2,) if row % 2 and 2.6 < abs(X) < 11 - 5 * _el_rnd(row, (7 if X > 0 else 3) + n) else None
    return dot


def _bn_writing(t, u):
    # bony fingers on the keys, and then the page comes up
    on, T = u < 0, math.floor(t * 8)
    key = [math.floor(_el_rnd(T, i + 2) * 4) if on and (T + i) % 2 else -1 for i in (0, 1)]
    lift, page = 0 if on else 11 * _gl_ease(_px_one(u / .16)), 0 if on else _gl_ease(_px_one((u - .1) / .3))
    look, down = 1.6 * math.sin(t * 3) + 1 if on else 1.5, 1.4 if on else -.5

    def dot(x, y):
        h = _bn_head(x, y, -20, 0, look=look, down=down)
        if h is not False:
            return h
        if page > .02:
            X, Y = x - 13, y - 11 * (1 - page)
            if y < 2 and abs(X) < 9.4 and Y > -6:
                if abs(X) > 8 or Y < -4.8:
                    return _GL_WHITE + (7,)
                return _GL_GRAY + (6,) if math.floor(Y + 40) % 2 and abs(X) < 6 and not (X > 1 and Y > 0) else None
        Y = y + lift
        for s in (0, 1):
            bx = -1 + s * 16
            for f in range(4):
                fx = bx + f * 4
                if _gl_seg(x, Y, fx + (f - 1.5) * -.5, -2.6, fx, .2 + (1.9 if key[s] == f else 0)) < .75:
                    return _GL_WHITE + (6,)
            if -4.6 < Y < -2.4 and bx - .4 < x < bx + 12.4:
                return _GL_WHITE + (5,)
            if Y <= -4.6 and bx + 3 < x < bx + 9:
                return _GL_WHITE + (4,)
        if 2.8 < y < 5.8 and -4 < x < 30 and (x + 3) % 4 >= 1:
            k = math.floor((x + 3) / 4)
            return (_GL_GOLD if any(v >= 0 and k == v + s * 4 for s, v in enumerate(key)) else _GL_GRAY) + (2,)
        return None
    return dot


def _bn_searching(t, u):
    # it goes over the page with a glass, until it finds the gold
    on, v = u < 0, t if u < 0 else t - u
    x0, y0, go = 13 + 8.5 * math.sin(v * 1.9 - 1.3), -.3 + .5 * math.sin(v * 3.8), 0 if on else _gl_ease(_px_one(u / .22))
    gx, gy, got = x0 + (19 - x0) * go, y0 + (-.3 - y0) * go, u > .2
    big = 1 + .1 * math.sin(math.pi * _px_one((u - .2) / .25)) if got else 1
    look = max(-1, min(3, (gx - 6) / 5))

    def dot(x, y):
        X, Y = (x - gx) / 1.22, y - gy
        r = math.hypot(X, Y) / big
        if 4.75 < r < 5.95:
            return (_GL_GOLD if got else _GL_CYAN) + (8,)
        if r <= 4.75:
            if got:
                return _GL_GOLD + (9,) if math.hypot(X * 1.05, Y) < 3 else None
            return _GL_WHITE + (9,) if abs(Y) < 1.6 and abs(X) < 3.9 and (x * .55 + 40) % 3 > .8 else None
        if _bn_fat(x, y, gx - 6.4, gy + 4.2, gx - 14, 4.9, .95, .9):
            return _GL_WHITE + (7,)
        h = _bn_head(x, y, -20, 0, look=look, down=.6, jaw=1.2 if got else 0)
        if h is not False:
            return h
        if got and 7 < r < 9.4 and abs(math.sin(math.atan2(Y, X) * 3)) < .3:
            return _GL_GOLD + (3,)
        row = math.floor(y + 6)
        return _GL_GRAY + (1,) if -9 < x < 29 and row in (1, 5) and _el_rnd(math.floor((x + 60) / 5), row) > .1 and math.floor(x + 60) % 5 > 0 else None
    return dot


def _bn_waiting(t, u):
    # you have been gone so long that a spider moved in. Then it waves
    one, ease, seg, hyp, sin = _px_one, _gl_ease, _gl_seg, math.hypot, math.sin
    on, cx, cy = u < 0, -29, -7
    web, drop, sy = one(.4 + t / 4) if on else 1, 0 if on else 60 * u * u, -2 + 2 * sin(t * 1.3)
    nod, up = .5 + .5 * sin(t * 1.5) if on else 0, 0 if on else ease(one((u - .3) / .25))
    sway = up * .34 * sin((u - .3) * 9) * (1 - one((u - 1.1) / .5))
    hx0, o = 1.2 * sin(u * 60) if not on and u < .45 else 0, dict(shut=on and t % 2.6 > .5, jaw=.5 * nod if on else .8 * up, look=2 * sin(t) if on else 0)
    ca, sa, ox, oy = math.cos(sway), math.sin(sway), 16, 7 + 8 * (1 - up)

    def dot(x, y):
        h = _bn_head(x, y, hx0, nod, **o)
        if h is not False:
            return _GL_GRAY + (5,) if on and h and x < 1 and web > .8 and abs((hyp(x - cx, y - cy) - 2) % 6) < .7 else h
        Y = y - drop
        if drop < 14:
            r, an = hyp(x - cx, Y - cy), math.atan2(Y - cy, x - cx)
            if r < 30 * web and x < 0:
                if any(abs(an - a) * r < .6 for a in (.1, .38, .72, 1.1, 1.45)) or (r > 5 and (r + 1.3 * abs(sin((an - .1) * 9.4)) - 2) % 6 < .95):
                    return _GL_GRAY + (2,)
            X = x - 19
            e = abs(X)
            if Y < sy - 1.5 and e < .55:
                return _GL_GRAY + (2,)
            if hyp(X / 1.25, Y - sy) < 2.1:
                return _GL_RED + (4,)
            if 1.8 < e < 7:
                for k in (-1, 1):
                    kn, foot = sy + k * .9 - 2.2, sy + k * 1.4 + 2 + .5 * sin(t * 8 + k * 2 + (1 if X > 0 else 0))
                    if abs(Y - (sy + (kn - sy) * (e - 1.8) / 2.4 if e < 4.2 else kn + (foot - kn) * (e - 4.2) / 2.4)) < .7:
                        return _GL_RED + (3,)
        if up > .02:
            a, b = x - ox, y - oy
            hx, hy = a * ca + b * sa, b * ca - a * sa
            if abs(hx) < 1.6 and hy > -4.6:
                return None if abs(hx) < .5 and hy > -3 else _GL_WHITE + (5,)
            if abs(hx) < 3.6 and -7.4 < hy <= -4.6 or any(seg(hx, hy, f * 2, -7, f * 3, -12 + abs(f) * .6) < .72 for f in (-1.5, -.5, .5, 1.5)) or seg(hx, hy, -3, -5.4, -7, -7.6) < .72:
                return _GL_WHITE + (5,)
        return None
    return dot


def _bn_finishing(t, u):
    # it drops the mic, the arm goes with it, and the shades come down
    one, ease, seg, hyp, sin = _px_one, _gl_ease, _gl_seg, math.hypot, math.sin
    on, beat, out = u < 0, abs(sin(t * 7)), 0 if u < 0 else ease(one(u / .2))
    v, w = max(0, u - .36), max(0, u - .92)
    fall, lie = min(44 * v * v, 5.4) - (2 * sin(math.pi * (v - .35) / .4) if .35 < v < .75 else 0), one((v - .2) / .3)
    cool = 0 if on else ease(one((u - 1.15) / .22))

    def m(a, b):
        return a + (b - a) * out
    hx, hy, mx, my = m(1.6, 13), m(4, -3.4), m(-4.2, 16.5), m(1.4, .4) + fall * .82
    bx, by = m(1.6, 16.5) + 6 * lie * (0 if on else 1), (m(4.2, -5.4) if on or out < 1 else -5.4 + 6.2 * lie) + fall * .82
    ex, ey, a = m(10, 2), m(7, 4.4), 1 - one(w / .39)
    tx, ty = ex + (hx - ex), hy * a + 5 * (1 - a)
    arm = (hx, hy, ex, ey) if on or out < 1 else (tx, ty if w else hy, ex, min(5, ey + (.6 if w else 0)))
    o = dict(jaw=1.5 * beat if on else 0 if cool > .9 else .8, look=2 * out, shut=on and beat > .5)

    def dot(x, y):
        if cool > .02:
            X, Y = x + 15, y + 1.2 + 9 * (1 - cool)
            if abs(X) < 6.9 and abs(Y) < 1.5:
                return None if Y > -.5 and abs(X) < 1.1 else _GL_CYAN + (9,)
        if hyp((x - mx) / 1.1, y - my) < 2.7:
            return (_GL_WHITE if hyp(x - mx + .9, y - my + .9) < 1 else _GL_GRAY) + (8,)
        if seg(x, y, mx, my, bx, by) < 1.25:
            return _GL_RED + (7,)
        h = _bn_head(x, y, -15, -.5 * beat if on else 0, **o)
        if h is not False:
            return h
        if _bn_fat(x, y, *arm, .95, .9):
            return _GL_WHITE + (6,)
        if not on:
            if seg(x, y, -8, 6, ex - 2.4, 5.6) < .9:
                return _GL_WHITE + (5,)
            if .34 < v < .62:
                d = abs(x - mx - 2)
                if y > 1.4 and 7 + (v - .34) * 14 < d < 9.5 + (v - .34) * 22 and abs(y - 5.4 + (d - 6) * .45) < .8:
                    return _GL_GOLD + (4,)
            return None
        for i in (0, 1):
            at = t * .7 + i / 2
            p = at % 1
            nx, ny = 6 + p * 19, 1.8 - 1.8 * sin(p * 6 + i * 2)
            if hyp((x - nx) / 1.3, y - ny - 1.2) < 1.75 or (abs(x - nx - 1.9) < .7 and ny - 5 < y < ny + 1.2) or (abs(y - ny + 4.2) < .9 and nx + 1.4 < x < nx + 5):
                return (_GL_GOLD, _GL_CYAN)[(i + math.floor(at)) % 2] + (2,)
        return None
    return dot


_BN_KINDS = {'thinking': (_bn_thinking, 'Thinking', 'Got it'), 'reading': (_bn_reading, 'Reading', 'Read it'), 'writing': (_bn_writing, 'Writing', 'Written'), 'searching': (_bn_searching, 'Searching', 'Found it'), 'waiting': (_bn_waiting, 'Waiting for you', 'You are back'), 'finishing': (_bn_finishing, 'Wrapping up', 'Done')}
BONES, _BN_NAMES, _BN_FULL = list(_BN_KINDS), {'waiting': 'waiting for you', 'finishing': 'wrapping up'}, 5.1


def _bn_put(s, row, oy, kind, t, end=None, text=None, said=None):
    draw, busy, done = _BN_KINDS[kind]
    u, i = t - end if end is not None and t >= end else -1, BONES.index(kind)
    _gl_paint(s, row, oy, draw(t, u), t, i + 68, u < .1 if u >= 0 else (math.floor(t * 12) + i * 5 + 61) % 23 < 2)
    if u >= .75:
        s.say(_GL_AT, row + 1, '✔', _GL_GREEN)
        s.say(_GL_AT + 2, row + 1, said or done, _GL_WHITE)
    else:
        s.say(_GL_AT, row + 1, text or busy, _GL_WHITE)


def bones_lines(kind, t, end=None, text=None, said=None, bg=(40, 40, 40), color=True):
    """The skeleton at one job, t seconds in: three lines, 47 wide. kind is one of BONES, and end is when the job was done."""
    s = _Sheet(47, 3)
    _bn_put(s, 0, 0, kind, t, end, text, said)
    return s.lines(bg, color)


def bones_all(t, bg=(40, 40, 40), color=True, tall=True):
    """All six, one under the other, each with its name on top."""
    s = _Sheet(47, 30 if tall else 23)
    for i, k in enumerate(BONES):
        if tall:
            s.say(0, i * 5, _BN_NAMES.get(k, k), _GL_WHITE)
        _bn_put(s, i * 5 + 1 if tall else i * 4, 1 if tall else 0, k, t, _BN_FULL)
    return s.lines(bg, color)


def _bones_main(args):
    if args[:1] and args[0] in ('--help', '-h'):
        print('One skeleton, six jobs: {}.\n\n  cli-kit bones                       all six\n  cli-kit bones writing npm test      runs it, and the page comes up when it is done'.format(', '.join(BONES)))
        return 0
    if not args:
        tall = _tc_size()[1] > 30
        return _sheet_run('bones', [], 30 if tall else 23, 47, 0, 8, lambda t, p, end, ok, bg, color: bones_all(t, bg, color, tall))
    kind, cmd = args[0], args[1:]
    if kind not in _BN_KINDS:
        print('There is no "{}". Try one of these: {}'.format(kind, ', '.join(BONES)), file=sys.stderr)
        return 1
    return _sheet_run('bones', cmd, 3, 47, 1.8, 8, lambda t, p, end, ok, bg, color: bones_lines(kind, t, (end if ok else None) if cmd else _BN_FULL, None, None, bg, color), False)


# working: what your agent is doing, in the glitch style


def _gl_hand(x, y, up):
    """A hand from the front, middle at 0. up is five amounts, thumb first: 0 is folded, 1 is up."""
    if y > 6:
        return None
    for i in range(4):
        h = up[i + 1]
        top = .4 - h * (5, 6.3, 6.1, 4.6)[i]
        if abs(x + 6.3 - i * 4.2) < 1.5 and top < y < 1.6:
            return _GL_RED + (3,) if h > .5 and y < top + 1.6 else _GL_WHITE
    h = up[0]
    if _gl_seg(x, y, 7.6, 3.8, 8.6 + 3.6 * h, 3.6 - 4 * h) < 1.4:
        return _GL_RED + (3,) if h > .5 and y < .9 - h else _GL_WHITE
    if abs(x) > 7.9 or y < 1.6:
        return None
    for i in range(4):
        if up[i + 1] < .5 and abs(x + 6.3 - i * 4.2) < 1.5 and abs(y - 3.6) < .5:
            return None
    return _GL_WHITE


def _gl_fist(x, y):
    if abs(x) > 8.6 or y < -5.2 or y > 5.2:
        return False
    if y < .6:
        d = abs(x - math.floor((x + 8.6) / 4.3) * 4.3 + 6.45)
        return d < 1.6 and (y > -4 or d < 1)
    if y < 1.6:
        return x > 5
    return y < 4.2 or abs(x) < 7


def _wk_thinking(t, u):
    # the top of the head is open, and static pours out
    one, sin, hyp, rnd, floor = _px_one, math.sin, math.hypot, _el_rnd, math.floor
    wide = .75 + .25 * abs(sin(t * 5)) if u < 0 else 1 - _gl_ease(one(u / .22))
    T, look, a = floor(t * 14), 1.6 * sin(t * 1.9) if u < 0 else 0, -.62 * wide
    ca, sa = math.cos(a), sin(a)

    def dot(x, y):
        X, Y = x + 11, y + .6
        lx, ly = X * ca + Y * sa - 11, Y * ca - X * sa - .6
        if ly < (.6 if wide < .1 else -.6) and hyp(lx / 11.5, (ly - 3.5) / 8.6) < 1:
            return _GL_WHITE + (2,)
        if y > .2 and hyp(x / 11.5, (y - 3.5) / 8.6) < 1:
            if abs(y - 2.7) < 1.3 and abs(abs(x - look) - 4.6) < 1.7:
                return _GL_WHITE if u >= .22 and y > 2.6 else None
            return _GL_WHITE
        if u > .22 and y < 1:
            r = hyp(x, (y - 3.5) * 1.3)
            if 15.5 < r < 15.5 + 9 * one((u - .22) / .15) and abs(sin(math.atan2(y - 3.5, x) * 5)) > .95:
                return _GL_GOLD + (1,)
        if wide > .1:
            d = abs(x)
            low = -2.5 + max(0, d - 11) ** 1.55 * .13
            if low - 4.5 - d * .05 < y < low + 1.5 and d < 30 * wide and rnd(floor(x) * 31 + T, floor(y) + T * 7) < .62 * (1.15 - d / 31):
                return (_GL_WHITE, _GL_CYAN, _GL_RED, _GL_WHITE)[floor(rnd(floor(x / 2), floor(y / 2) + T) * 4)] + (1,)
        return None
    return dot


def _wk_searching(t, u):
    # the light finds eyes, and they are gone
    hit, rnd, floor = 0 if u < 0 else _gl_ease(_px_one(u / .2)), _el_rnd, math.floor
    a, T = .3 * math.sin(t * 2.3) * (1 - hit), floor(t * 10)
    ca, sa = math.cos(a), math.sin(a)
    eyes = [q[:2] for q in ((-7, -3.4, 0), (4, 3.4, 1), (13, -3.6, 2), (24, 2.8, 3), (27, -4, 4)) if (t + q[2] * .7) % 2.1 >= .12]

    def dot(x, y):
        X = x + 27
        b, d = X * ca + y * sa, y * ca - X * sa
        if -4 < b < 7 and abs(d) < 1.7:
            return (_GL_WHITE if 1 < b < 2.4 and d < 0 else _GL_RED) + (3,)
        if 7 <= b < 10.5 and abs(d) < 1.7 + (b - 7) * .5:
            return _GL_WHITE + (3,)
        if hit and 9 < x < 24.6 and abs(y) < 5.8:
            if x - 24 - y > 2.2:
                return None
            if x > 11.4 and ((abs(y + 1.5) < .6 and x < 18) or (abs(y - .5) < .6 and x < 21.6) or (abs(y - 2.5) < .6 and x < 19.6)):
                return None
            return _GL_WHITE + (4,)
        if b >= 10.5 and abs(d) < 2.6 + (b - 10.5) * .13:
            return _GL_GOLD + (1,) if rnd(floor(x), floor(y) + T * 3) < 1.05 - b / 75 else None
        if not hit:
            for ex, ey in eyes:
                if abs(abs(x - ex) - 1.9) < 1.1 and abs(y - ey) < 1.1:
                    return _GL_WHITE + (2,)
        return None
    return dot


def _wk_writing(t, u):
    # it scribbles until the pencil snaps, and then it takes another
    one, sin, ease, seg, rnd = _px_one, math.sin, _gl_ease, _gl_seg, _el_rnd
    q = (t if u < 0 else t - u) % 2.65
    go = one(q / 1.95)
    px = -27 + 40 * (go if u < 0 else ease(one(go + one(u / .2))))
    broke, lift = one((q - 1.95) / .5) if u < 0 else 0, 0 if u < 0 else 9 * ease(one((u - .22) / .25))

    def ink(v):
        return 1.3 + 3 * sin(v * .95) * (.6 + .4 * sin(v * .37 + 1))
    ty, swap = ink(px) - lift - ((1 - broke) * 14 if broke > .55 else 0), u < 0 and .15 < broke < .55
    k = broke / .7
    bx, by, c, s = px + 2 - 13 * k, -1 - 13 * k + 22 * k * k, math.cos(k * 9), sin(k * 9)

    def dot(x, y):
        X, Y = x - px - (sin(broke * 40) * .5 if broke else 0), y - ty
        if not swap:
            d = seg(X, Y, 0, 0, 17, -6.6)
            if d < 1.2 and not (broke and broke < .55 and X < 6):
                return (_GL_WHITE if X < 2 else _GL_RED if X > 14.6 else _GL_GOLD) + (5,)
            if d > 1.9 and (seg(X, Y, 10, -1.6, 12, -1) < 2 or seg(X, Y, 12, -.6, 30, 2.4) < 2.2):
                return _GL_WHITE + (3,)
        if broke and broke < .7:
            A, B = (x - bx) * c + (y - by) * s, (y - by) * c - (x - bx) * s
            if abs(A) < 3.6 and abs(B) < 1.1:
                return (_GL_WHITE if A < -2 else _GL_GOLD) + (4,)
            for i in range(5):
                if math.hypot(x - px - 2 - (rnd(i, 4) - .5) * 24 * k, y + 1 - (rnd(i, 5) - .8) * 12 * k) < .7:
                    return _GL_RED + (4,)
        if u > .2 and abs(y - 5.4) < .7 and -27 < x < -27 + 200 * (u - .2) and x < 14:
            return _GL_RED + (1,)
        return _GL_CYAN + (1,) if -28 < x < px and min(abs(y - ink(x)), abs(y - ink(x + .5)), abs(y - ink(x - .5))) < .75 else None
    return dot


def _wk_running(t, u):
    # the legs go as fast as they can, and get nowhere
    one, sin, cos, seg, floor = _px_one, math.sin, math.cos, _gl_seg, math.floor
    stop = 0 if u < 0 else _gl_ease(one(u / .3))
    w = t * 13 if u < 0 else (t - u) * 13 + 2 * stop
    by, road, legs = -abs(sin(w)) * .9 if u < 0 else 0, t * 46 - (u * 46 * stop if u > 0 else 0), []
    for o in (0, math.pi):
        th = .95 * sin(w + o) * (1 - stop) + (.32 if o else -.32) * stop
        kx, ky, sh = -1 + 6.4 * sin(th), -6 + by + 5.4 * cos(th), th - (.25 + 1.15 * one(cos(w + o) * .5 + .5)) * (1 - stop) - .05 * stop
        legs.append((kx, ky, kx + 6.8 * sin(sh), min(4.3, ky + 5.6 * cos(sh))))
    fx, dust = 34 - 19 * stop, []
    for i in range(4):
        a = t * 2.4 + i / 4
        k = a % 1
        dust.append((-9 - 15 * k, 4.4 - 4 * k * _el_rnd(i, floor(a)), 1.5 * (1 - k)))

    def dot(x, y):
        for kx, ky, ax, ay in legs:
            if seg(x, y, ax, ay, ax + 3, ay + .3) < 1.35:
                return _GL_RED + (4,)
            if min(seg(x, y, -1, -6 + by, kx, ky), seg(x, y, kx, ky, ax, ay)) < 1.35:
                return _GL_WHITE + (3,)
        if abs(x + 1) < 3 and y < -4.6:
            return _GL_WHITE + (3,)
        if u >= 0 and fx - 4.1 < x < fx + 13 and y < 5.4:
            if x < fx - 3:
                return _GL_GRAY + (2,)
            return _GL_WHITE + (1,) if y < 2 and (floor((x - fx + 5) / 4) + floor((y + 6) / 4)) % 2 else None
        if y > 5:
            return _GL_GRAY + (0,) if (x + road) % 9 < 5.5 else None
        if u < 0:
            r = floor((y + 6) / 2)
            if floor(y + 6) % 2 == 0 and (x + t * (38 + 9 * r) + r * 17) % 34 < 7 and abs(x + 1) > 9 and r < 5:
                return _GL_CYAN + (0,)
            for dx, dy, size in dust:
                if math.hypot(x - dx, y - dy) < size:
                    return _GL_GRAY + (1,)
        return None
    return dot


def _wk_asking(t, u):
    # it knocks on the glass, from the inside
    one, sin, floor, q = _px_one, math.sin, math.floor, t % 1.5
    knock = u < 0 and floor(q / .24) < 3
    k = q % .24 / .24 if knock else 1
    hit = math.exp(-k * 4) if knock else 0
    size, up, wave = .82 + .26 * hit, [0 if u < 0 else _gl_ease(one(u / .16))] * 5, 0 if u < 0 else 3 * sin(min(u, 1) * 13) * one(1.05 - u)

    def crack(x, y, s, a, b):
        X = s * x
        return 10 < X < a and abs(y - b * (X - 10) / 14 - 1.1 * sin(floor(X / 3) * 2.3 + s)) < .6

    def dot(x, y):
        if u >= 0:
            h = _gl_hand(x - wave * (6 - y) / 8, y, up)
            if h:
                return h
        elif _gl_fist(x / size, (y - .2) / size):
            return _GL_RED + (3,) if (y - .2) / size < -1.5 and hit > .25 else _GL_WHITE + (2,)
        r = math.hypot(x, y * 1.7)
        if hit > .12 and r > 11 and abs(r - 11 - 15 * k) < 2.6 and abs(sin(math.atan2(y * 1.7, x) * 5)) > .35:
            return _GL_GOLD + (1,)
        if u < 0 and abs(x) > 12 and (crack(x, y, 1, 25, -4) or crack(x, y, 1, 22, 3.6) or crack(x, y, -1, 24, 4) or crack(x, y, -1, 27, -3.2)):
            return _GL_CYAN + (0,)
        if 0 <= u < .5 and abs(r - 9 - u * 44) < 1.4 and abs(x) > 12:
            return _GL_GOLD + (1,)
        return _GL_GRAY + (0,) if abs(x) > 28.6 and abs(y) < 5.8 else None
    return dot


def _wk_done(t, u):
    # it holds the mic, and then it does not
    sin, hyp, floor, pi = math.sin, math.hypot, math.floor, math.pi
    if u < 0:
        my, tilt, off = -1.2 + .5 * sin(t * 6), .12 * sin(t * 4), 0
    else:
        my = -1.2 + 128 * u * u if u < .19 else 3.4 - 3.6 * sin(pi * (u - .19) / .26) if u < .45 else 3.4 - 1.2 * sin(pi * (u - .45) / .17) if u < .62 else 3.4
        tilt, off = .5 * sin(min(1, u / .62) * pi) * (1 if u < .3 else .5), 9 * _gl_ease(_px_one(u / .3))
    ca, sa, f, held = math.cos(tilt), sin(tilt), t * 22 % 5, my + 1.2 if u < 0 else 0

    def dot(x, y):
        X, Y = x * ca + (y - my) * sa, (y - my) * ca - x * sa
        if u < .5:
            hy = y + off - held
            for i in range(4):
                low = 1 if i == 3 else 0
                if abs(x + 7.5 - i * 3.3 - (0 if u < 0 else (i - 1.5) * 1.4)) < 1.3 and -6 < hy < 1.8 - low:
                    return _GL_RED + (5,) if hy > .2 - low else _GL_WHITE + (4,)
        if hyp(X - 12, Y) < 4.4:
            return _GL_WHITE + (2,) if (floor(X + 40) + floor(Y + 40)) % 2 else None
        if 6.4 < X < 8.6 and abs(Y) < 3:
            return _GL_RED + (3,)
        if -17 < X <= 6.4 and abs(Y) < 1.3 + (X + 17) * .045:
            return _GL_GRAY + (2,)
        if u < 0:
            r = hyp(x - 12, y * 1.25 - my)
            if x > 15 and 6 < r < 18 and abs(y) < (x - 11) * .55 and (r - f) % 5 < 1.4:
                return _GL_CYAN + (1,)
        elif .19 < u < .6:
            w = (u - .19) * 70
            if y > 1 and abs(abs(x) - 12 - w * .7) < 1 + (6 - y) * .25 and y > 3 - w * .1:
                return _GL_GOLD + (1,)
        return _GL_GRAY + (0,) if y > 5 and u >= 0 else None
    return dot


_WK_KINDS = {'thinking': (_wk_thinking, 'Planning it', 'Got an idea'), 'searching': (_wk_searching, 'Reading files', 'Found it'), 'writing': (_wk_writing, 'Editing code', 'Code written'), 'running': (_wk_running, 'Running tests', 'Tests passed'), 'asking': (_wk_asking, 'Can I push?', 'You said yes'), 'done': (_wk_done, 'Wrapping up', 'Done')}
WORKING = list(_WK_KINDS)


def _wk_put(s, row, oy, kind, t, end=None, text=None, said=None):
    draw, busy, done = _WK_KINDS[kind]
    u, i = t - end if end is not None and t >= end else -1, WORKING.index(kind)
    _gl_paint(s, row, oy, draw(t, u), t, i + 7, u < .1 if u >= 0 else (math.floor(t * 12) + i * 5 + 3) % 19 < 2)
    if u >= _GL_DONE:
        s.say(_GL_AT, row + 1, '✔', _GL_GREEN)
        s.say(_GL_AT + 2, row + 1, said or done, _GL_WHITE)
    else:
        s.say(_GL_AT, row + 1, text or busy, _GL_WHITE)


def working_lines(kind, t, end=None, text=None, said=None, bg=(40, 40, 40), color=True):
    """What your agent is doing, t seconds in: three lines, 47 wide. kind is one of WORKING, and end is when it was done."""
    s = _Sheet(47, 3)
    _wk_put(s, 0, 0, kind, t, end, text, said)
    return s.lines(bg, color)


def working_all(t, bg=(40, 40, 40), color=True, tall=True):
    """All six, one under the other, each with its name on top."""
    s = _Sheet(47, 30 if tall else 23)
    for i, k in enumerate(WORKING):
        if tall:
            s.say(0, i * 5, 'needs you' if k == 'asking' else k, _GL_WHITE)
        _wk_put(s, i * 5 + 1 if tall else i * 4, 1 if tall else 0, k, t, _GL_FULL)
    return s.lines(bg, color)


def _working_main(args):
    if args[:1] and args[0] in ('--help', '-h'):
        print('What your agent is doing, six ways: {}.\n\n  cli-kit working                           all six\n  cli-kit working searching npm test        runs it, and the light finds the file when it is done'.format(', '.join(WORKING)))
        return 0
    if not args:
        tall = _tc_size()[1] > 30
        return _sheet_run('working', [], 30 if tall else 23, 47, 0, 8, lambda t, p, end, ok, bg, color: working_all(t, bg, color, tall))
    kind, cmd = args[0], args[1:]
    if kind not in _WK_KINDS:
        print('There is no "{}". Try one of these: {}'.format(kind, ', '.join(WORKING)), file=sys.stderr)
        return 1
    return _sheet_run('working', cmd, 3, 47, 1.8, 8, lambda t, p, end, ok, bg, color: working_lines(kind, t, (end if ok else None) if cmd else _GL_FULL, None, None, bg, color), False)


# press: six controls in the glitch style

PRESS = ['switch', 'slider', 'stepper', 'password', 'checkbox', 'button']
_PR_LONG, _PR_SHUT, _PR_DIM = 8, 1.75, (150, 150, 150)


def press_start(on=False, volume=.15, count=1, code=0, ok=False, tall=True):
    """Six glitch controls. volume is 0 to 1, count is 0 to 5, code is how many letters are typed, and ok is the checkbox."""
    return dict(t=0, on=on, volume=volume, count=count, code=code, ok=ok, tall=tall, held=None, open=None, fired=None, side=0, at=[-9] * 6, mark=ok, beat=None, start=None, pushed=0,
                soft=dict(on=int(on), volume=volume, up=[int(i < count) for i in range(5)], zip=code / _PR_LONG, open=0))


def press_step(s, dt):
    """Moves the controls on by dt seconds."""
    s['t'] += dt
    f = s['soft']

    def to(a, b, k):
        return a + (b - a) * (1 - math.exp(-dt * k))
    f['on'], f['volume'], f['zip'] = to(f['on'], int(s['on']), 20), to(f['volume'], s['volume'], 24), to(f['zip'], s['code'] / _PR_LONG, 18)
    f['up'] = [to(v, int(i < s['count']), 24) for i, v in enumerate(f['up'])]
    if s['open'] is not None and s['t'] - (s['open'] + 3 if s['fired'] is None else s['fired']) > _PR_SHUT:
        s['open'] = None
    f['open'] = to(f['open'], int(s['open'] is not None), 16)
    if s['open'] is None and f['open'] < .02:
        s['fired'] = None
    if s['t'] - s['at'][4] > .13:
        s['mark'] = s['ok']
    return s


def _pr_touch(s, k, side=0):
    s['at'][PRESS.index(k)] = s['t']
    if k == 'switch':
        s['on'] = not s['on']
    elif k == 'stepper':
        s['side'], s['count'] = side, max(0, min(5, s['count'] + side))
    elif k == 'checkbox':
        s['ok'] = not s['ok']
    elif k == 'password':
        s['code'] = 0
    elif k == 'button':
        if s['open'] is None:
            s['open'], s['fired'] = s['t'], None
        elif s['fired'] is None:
            s['fired'] = s['t']


def _pr_slide(x):
    return _px_one((x * 2 - 30 + 20) / 46)


def press_down(s, x, y):
    """The mouse went down, x and y in characters from the top left. Gives back the name of the control under it, or None."""
    n, top = (5, 1) if s['tall'] else (4, 0)
    i = math.floor(y / n)
    row = y - i * n
    if not 0 <= i < 6 or x < 0 or x > 30 or row < top or row >= top + 3:
        return None
    k = s['held'] = PRESS[i]
    if k == 'slider':
        s['at'][1], s['volume'] = s['t'], _pr_slide(x)
    elif k == 'stepper':
        side = -1 if x < 9 else 1 if x > 21 else 0
        if side:
            _pr_touch(s, k, side)
    else:
        _pr_touch(s, k)
    return k


def press_drag(s, x):
    """The mouse moved while it was down."""
    if s['held'] == 'slider':
        s['volume'] = _pr_slide(x)


def press_up(s):
    """The mouse was let go."""
    s['held'] = None


def press_type(s, k):
    """Types into the password. It only counts the letters, it does not keep them."""
    was = s['code']
    if k in ('\x7f', '\b'):
        s['code'] = max(0, was - 1)
    elif k == 'space' or len(k) == 1:
        s['code'] = min(_PR_LONG, was + 1)
    if s['code'] != was:
        s['at'][3] = s['t']


def _pr_switch(s):
    # an eye. On is open
    w, sin = s['soft']['on'], math.sin
    look = 3.4 * sin(s['t'] * 1.7) * _px_one(w * 2 - 1)

    def dot(x, y):
        if abs(x) > 17:
            return None
        h = 5.8 * (1 - (x / 17) ** 2) ** .8
        if w < .14:
            lid = .6 + h * .42
            return _GL_WHITE if abs(y - lid) < .85 or (lid < y < lid + 2.6 and math.floor(x + 40) % 5 == 2) else None
        if abs(y) > h * w:
            return None
        r = math.hypot(x - look, y)
        return None if r < 1.7 else _GL_RED + (3,) if r < 4.6 else _GL_WHITE + (1,)
    return dot


def _pr_slider(s):
    # a wire. The more you pull, the tighter and hotter it gets
    v, sin, t = s['soft']['volume'], math.sin, s['t']
    kx = -20 + 46 * v
    L, A, big = kx + 26, 4.4 * (1 - v) ** .8 if v < 1 else 0, 4.6 if s['held'] == 'slider' else 3.9
    c = tuple(_px_mix(_GL_CYAN, _GL_GOLD, v * 2) if v < .5 else _px_mix(_GL_GOLD, _GL_RED, v * 2 - 1))

    def wire(x):
        return A * sin((x + 26) / L * math.pi * 4) * _px_one((kx - x) / 5) + .6 * v ** 3 * sin(t * 70 + x * .12)

    def dot(x, y):
        r = math.hypot(x - kx, y)
        if r < big:
            return None if r < 1.7 else _GL_WHITE + (4,)
        if x < -25.5:
            return _GL_GRAY + (3,) if x > -29 and abs(y) < 4.6 else None
        if x < kx and min(abs(y - wire(x)), abs(y - wire(x + .6)), abs(y - wire(x - .6))) < .85:
            return c + (2,)
        if v > .93 and 5.4 < r < 8 and abs(sin(math.atan2(y, x - kx) * 3 + math.floor(t * 12))) > .8:
            return _GL_GOLD + (1,)
        return None
    return dot


def _pr_stepper(s):
    # it holds up the number
    f, q = s['soft']['up'], s['t'] - s['at'][2]
    up, hop = [f[4], f[0], f[1], f[2], f[3]], math.sin(q / .2 * math.pi) * 1.1 if q < .2 else 0

    def dot(x, y):
        h = _gl_hand(x, y + hop, up)
        if h:
            return h
        for side in (-1, 1):
            X = x - side * 22
            if (abs(X) < 4.4 and abs(y) < 1.1) or (side > 0 and abs(X) < 1.2 and abs(y) < 4):
                return (_GL_GOLD if q < .18 and s['side'] == side else _GL_GRAY) + (2,)
        return None
    return dot


def _pr_password(s):
    # it zips shut as you type
    z, sin, t = s['soft']['zip'], math.sin, s['t']
    zx, bite, seam = -25 + 49 * z, .4 * sin(t * 8) * (1 - z), 2 if s['tall'] else 0  # on one line of characters, so the gold stays inside the lips

    def dot(x, y):
        if abs(x) > 26:
            return None
        edge = math.sqrt(1 - (x / 26) ** 2)
        if z > .02 and (math.hypot(x - zx, y) < 2 or _gl_seg(x, y, zx, 1, zx + 1.4 * sin(t * 9), 4.6) < .95):
            return _GL_WHITE + (5,)
        if x < zx:
            if abs(y) > .6 + 4.6 * edge:
                return None
            if abs(y - seam) < 1.25:
                return _GL_GOLD + (3,) if (math.floor(x + 60) + (1 if y > seam else 0)) % 2 else None
            return _GL_RED + (2,)
        q = _px_one((x - zx) / max(1, 26 - zx))
        h = max(.6 + 4.6 * edge * (1 - q) * z, min(5.7, 6.6 * sin(math.pi * min(1, .14 + q * .86)) ** .55 * (1 - .35 * z)) * min(1, edge * 1.7)) + bite
        if abs(y) > h:
            return None
        if abs(y) > h - 1.35:
            return _GL_RED + (2,)
        if h > 2.6 and (y < -h + 3.4 or y > h - 2.7):
            return None if (x + 60) % 4 < .9 else _GL_WHITE + (3,)
        return None
    return dot


def _pr_checkbox(s):
    # the stamp comes down
    q = s['t'] - s['at'][4]
    go = _gl_ease(q / .12) if q < .12 else 1 if q < .26 else 1 - _gl_ease(_px_one((q - .26) / .26))
    sx, bump = 21 * (1 - go), .8 if .1 < q < .2 else 0

    def dot(x, y):
        X, Y = x - sx, y - bump
        if abs(X) < 8.4 and 1.4 < Y < 5.4:
            return (_GL_RED if Y > 4 else _GL_WHITE) + (4,)
        if abs(X) < 1.5 + _px_one(-2 - Y) * 1.8 and -5.6 < Y <= 1.4:
            return _GL_RED + (4,)
        if go > .02 and abs(X) < 9.4 and Y > .4:
            return None
        if .11 < q < .34:
            w = (q - .11) * 60
            if y > .5 and abs(abs(x) - 11 - w) < 1.6 and abs(y - 3.6) < 2.4 - w * .12:
                return _GL_GOLD + (3,)
        if abs(x) < 9.4 and abs(y) < 5.8:
            if abs(x) > 8 or abs(y) > 4.7:
                return _GL_WHITE + (1,)
            if s['mark'] and min(_gl_seg(x, y, -4.6, -.2, -1.4, 2.6), _gl_seg(x, y, -1.4, 2.6, 4.8, -3)) < 1.25:
                return _GL_RED + (2,)
        return None
    return dot


def _pr_button(s):
    # it is under a cover, so you have to mean it
    c, q = s['soft']['open'], 9 if s['fired'] is None else s['t'] - s['fired']
    down = _gl_ease(q / .1) if q < .1 else 1 if q < .3 else 1 - .45 * _gl_ease(_px_one((q - .3) / .2)) if q < 9 else 0
    a = -1.95 * c
    ca, sa, ry = math.cos(a), math.sin(a), 5.4 - 3 * down

    def dot(x, y):
        X, Y = x + 14, y - 4.2
        lx, ly = X * ca + Y * sa - 14, Y * ca - X * sa
        if ly <= .3:
            e = math.hypot(lx / 14, ly / 9.8)
            if .87 < e < 1.02 or (e <= .87 and c < .4 and abs(lx - ly * .6 - 6) < .7):
                return _GL_CYAN + (3,)
        if y > 4.2:
            return _GL_GRAY + (1,) if abs(x) < 16 else None
        if math.hypot(x / 9.6, (y - 4.2) / ry) < 1:
            return _GL_RED + (2,)
        if q < .55:
            r = math.hypot(x, (y - 3) * 1.4)
            if 11 + q * 14 < r < 15 + q * 40 and abs(math.sin(math.atan2((y - 3) * 1.4, x) * 6)) > .72:
                return _GL_GOLD + (2,)
        return None
    return dot


_PR_DRAW = dict(switch=_pr_switch, slider=_pr_slider, stepper=_pr_stepper, password=_pr_password, checkbox=_pr_checkbox, button=_pr_button)


def _pr_said(s, k):
    if k == 'switch':
        return 'On' if s['on'] else 'Off', None
    if k == 'slider':
        return '{}%'.format(_tc_near(s['soft']['volume'] * 100)), None
    if k == 'stepper':
        return '{} {}'.format(s['count'], 'agent' if s['count'] == 1 else 'agents'), None
    if k == 'password':
        return ('•' * s['code'], None) if s['code'] else ('Password', _PR_DIM)
    if k == 'checkbox':
        return ('Approved', None) if s['mark'] else ('Not yet', _PR_DIM)
    return 'Deploy' if s['open'] is None else 'Press it', None


def press_lines(s, focus=None, bg=(40, 40, 40), color=True):
    """The controls as they are now: 30 lines, 47 wide, or 23 lines if tall was False. focus is the number of the one to light up."""
    n, top = (5, 1) if s['tall'] else (4, 0)
    g, T = _Sheet(47, 30 if s['tall'] else 23), math.floor(s['t'] * 12)
    for i, k in enumerate(PRESS):
        row = i * n + top
        if s['tall']:
            g.say(0, i * n, k, _GL_GOLD if focus == i else _GL_WHITE)
        elif focus == i:
            g.say(31, row, '›', _GL_GOLD)
        _gl_paint(g, row, top, _PR_DRAW[k](s), s['t'], i + 21, s['held'] != k and (T + i * 5 + 9) % 31 < 1, 60, (), .4 if s['held'] == k else 1)
        if k == 'button' and s['fired'] is not None:
            g.say(32, row + 1, '✔', _GL_GREEN)
            g.say(34, row + 1, 'Deployed', _GL_WHITE)
        else:
            w, c = _pr_said(s, k)
            g.say(32, row + 1, w, c or _GL_WHITE)
    return g.lines(bg, color)


# everyone starts together, three times over
_PR_BEATS, _PR_LOOP = (.4, 2.8, 5.2), 8
_PR_PLAN = dict(on=(True, False, True), volume=(.72, .28, 1), count=(3, 1, 5), code=(5, 2, 8), ok=(True, False, True))


def press_auto(s, t):
    """Plays all six by itself, an 8 second loop, t seconds in."""
    v = (t % _PR_LOOP + _PR_LOOP) % _PR_LOOP  # rounds the same way the Node one does
    n = sum(b <= v for b in _PR_BEATS) - 1
    if n < 0:
        return s
    beat, q = math.floor(t / _PR_LOOP) * 3 + n, v - _PR_BEATS[n]
    if beat != s['beat']:
        s['beat'], s['pushed'], s['start'] = beat, 0, dict(volume=s['volume'], count=s['count'], code=s['code'])
        if s['on'] != _PR_PLAN['on'][n]:
            _pr_touch(s, 'switch')
        if s['ok'] != _PR_PLAN['ok'][n]:
            _pr_touch(s, 'checkbox')
    was = s['start']
    s['volume'] = was['volume'] + (_PR_PLAN['volume'][n] - was['volume']) * _gl_ease(_px_one(q / .95))
    s['held'] = 'slider' if q < .95 else None

    def step(key, every):
        to, a = _PR_PLAN[key][n], was[key]
        k = min(abs(to - a), math.floor(q / every) + 1)
        return a + (k if to > a else -k)
    c, w = step('count', .24), step('code', .13)
    if c != s['count']:
        _pr_touch(s, 'stepper', 1 if c > s['count'] else -1)
    if w != s['code']:
        s['code'], s['at'][3] = w, s['t']
    if s['pushed'] < 1:
        s['pushed'] = 1
        if s['open'] is None:
            _pr_touch(s, 'button')
    if s['pushed'] < 2 and q > .5:
        s['pushed'] = 2
        if s['fired'] is None:
            _pr_touch(s, 'button')
    return s


def _pr_key(s, k, key):
    by = 1 if key in ('right', 'up') else -1
    if key in ('space', 'enter'):
        if k not in ('slider', 'password'):
            _pr_touch(s, k, 1)
    elif key in ('left', 'right', 'up', 'down'):
        if k == 'slider':
            s['volume'] = _px_one(s['volume'] + by * .05)
        elif k == 'stepper':
            _pr_touch(s, k, by)
        elif k == 'switch' and s['on'] != (by > 0):
            _pr_touch(s, k)


def _press_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('Six glitch controls. They play until you touch one. Click them, drag the wire, and type to zip the mouth.\n\n  cli-kit press\n\nKeys: tab picks a control, space presses it, the arrows change it, and esc quits.')
        return 0
    if not _tc_ok('press', 47):
        return 1
    if _tc_size()[1] < 24:
        print('cli-kit press needs a terminal at least 24 lines tall.', file=sys.stderr)
        return 1
    tall, color = _tc_size()[1] > 30, _tc_mode()
    with _TouchStage(30 if tall else 23, colors=True) as st:
        s, bg, focus = press_start(tall=tall), st.base['bg'] if st.base else (40, 40, 40), None
        auto = last = tick = time.time()
        while True:
            now = time.time()
            if auto:
                press_auto(s, now - auto)
            press_step(s, now - last)
            last = now
            st.draw(press_lines(s, focus, bg, color))
            tick = max(time.time(), tick + 1 / 30)
            for e in st.events(tick):
                if auto and e['t'] in ('down', 'key'):
                    auto = 0
                    press_up(s)
                if e['t'] == 'down':
                    hit = press_down(s, e['x'] + .5, e['y'])
                    focus = PRESS.index(hit) if hit else None
                elif e['t'] == 'drag':
                    press_drag(s, e['x'] + .5)
                elif e['t'] == 'up':
                    press_up(s)
                elif e['t'] == 'key':
                    key, k = e['k'], None if focus is None else PRESS[focus]
                    if key in ('int', 'esc'):
                        st.last = press_lines(s, focus, bg, color)
                        return 130 if key == 'int' else 0
                    if key == '\t':
                        focus = 0 if focus is None else (focus + 1) % 6
                    elif k == 'password' and key not in ('left', 'right', 'up', 'down', 'enter', 'home', 'end'):
                        press_type(s, key)
                    elif key == 'q':
                        st.last = press_lines(s, focus, bg, color)
                        return 0
                    elif k:
                        _pr_key(s, k, key)


# limits: six gauges for agents, in the glitch style

LIMITS = ['context', 'tokens', 'cost', 'rate', 'left', 'agents']
_LI_NAMES, _LI_WINDOW, _LI_GREY = dict(rate='rate limit', left='time left', agents='agents running'), 5 * 3600, (150, 150, 150)


def _li_context(t, v, u, of, stop):
    # a jar fills with eyes
    many, look, wob = _px_one(v / 100) * 14, 1.05 * math.sin(t * 1.5), .35 * math.sin(t * 30) if v > 85 else 0

    def dot(x, y):
        x -= wob
        n = math.floor((x + 21) / 6)
        row = 0 if y > .15 else 1
        i = row * 7 + (6 - n if row else n)
        if 0 <= n < 7 and i < many:
            drop = (1 - min(1, many - i)) * -4
            ex, ey = x + 21 - n * 6 - 3, y - (-2.3 if row else 2.5) - drop
            if math.hypot(ex / 1.15, ey) < 2.35:
                if (t * .8 + _el_rnd(i, 2) * 5) % 3.4 < .13:
                    return _GL_WHITE + (3,) if abs(ey) < .6 else None
                return None if math.hypot((ex - look) / 1.1, ey) < .95 else _GL_WHITE + (3,)
        if (22 < abs(x) < 23.4 and y > -5) or (y > 5 and abs(x) < 23):
            return _GL_CYAN + (2,)
        return (_GL_RED if v > 85 else _GL_GRAY) + (2,) if y < -5 and abs(x) < 24.5 else None
    return dot


def _li_tokens(t, v, u, of, stop):
    # a mouth eats coins
    T, sin = t * 2.4, math.sin
    most = math.inf if stop is None else math.floor(stop * 2.4) + 3
    fed = math.floor(T) + 1 > most
    q = 0 if fed else T % 1
    wide = .1 if fed else .16 + .62 * abs(sin(q * math.pi))

    def dot(x, y):
        X = x + 17
        r = math.hypot(X / 1.5, y)
        if r < 5.9:
            a = abs(math.atan2(y, X / 1.5))
            if a < wide:
                return _GL_WHITE + (4,) if a > wide - .3 and r > 2.4 and math.floor(x) % 2 else None
            return None if math.hypot(X + .5, y + 3.2) < 1.15 else _GL_RED + (3,)
        for i in range(5):
            if math.floor(T) + i + 1 > most:
                break
            cx = -12 + (i + 1 - T % 1) * 10.4
            d = math.hypot((x - cx) / 1.3, y - .7 * sin(cx * .3))
            if cx > -13 and d < 3:
                return None if 1.1 < d < 1.9 else _GL_GOLD + (2,)
        return _GL_GOLD + (1,) if abs(X + 1) < 12 and 6.6 < r < 8 and not fed and q < .16 and x < -8 and abs(y) > 4 else None
    return dot


def _li_cost(t, v, u, of, stop):
    # a dollar bill burns for every dollar, and the next one is under it
    p, sin, floor, rnd, hyp = math.floor(v * 100 + .5) / 100 % 1, math.sin, math.floor, _el_rnd, math.hypot
    T, at = floor(t * 15), 27 - 55 * p

    def bill(x, y):
        # 1 is the green, 2 is the white in the middle, and the dollar sign is a hole in it
        X, Y = abs(x), abs(y - .5)
        if X > 28 or Y > 4.6:
            return 0
        if hyp(x / 8.6, (y - .5) / 5) < 1:
            c, r = floor(x + 2.5), floor(y + 3)
            return 0 if 0 <= r < 7 and 0 <= c < 5 and (4, 30, 5, 14, 20, 15, 4)[r] >> c & 1 else 2
        return 0 if (25 < X < 26.6 and Y < 3) or (14 < X < 21 and Y < 1) else 1

    def dot(x, y):
        d = x - (at + 1.6 * sin(y * 1.1 + t * 5) + 1.1 * (rnd(floor(y + 9), T) - .5))
        # how far the fire has come, and how high it goes
        lick = 5.4 + 3.4 * rnd(floor(x / 3) + 40, T) * (1 - _px_one(abs(d - 1) / 6))
        if -2.6 < d < 5 and 5.6 - lick * 1.5 * (1 - _px_one(abs(d - .8) / 5.2)) < y < 5.8:
            return (_GL_WHITE if abs(d) < 1.1 else _GL_GOLD if d < 2.4 else _GL_RED) + (5,)
        if 3 < d < 15 and y < 2 and rnd(floor(x / 2), floor(y + t * 9)) < .05:
            return (_GL_GOLD if rnd(floor(x), T) < .5 else _GL_RED) + (4,)
        if d < 0:
            k = bill(x, y)
            return (_GL_WHITE if k == 2 else _GL_GREEN) + (3,) if k else None
        return (58, 104, 74, 1) if abs(x) < 28 and abs(y - .5) < 4.6 and (abs(x) > 26.8 or abs(y - .5) > 3.6) else None
    return dot


def _li_rate(t, v, u, of, stop):
    # a hand squeezes the hose shut
    g, sin, floor = _gl_ease(_px_one((u - .05) / .2)) if u >= 0 else 0, math.sin, math.floor
    sq = 1 - g if u >= 0 else _px_one(v / 100)
    flow, T, up, bulge = 1 - sq, floor(t * 14), -7 * g + (.4 * sin(t * 42) if sq > .93 else 0), 0 if u >= 0 else 2.2 * sq

    def dot(x, y):
        if g < 1 and _gl_fist(x / .92, (y - up * .8 + .2) / .92):
            return _GL_WHITE + (5,)
        if x < 14:
            wide, d = 2.7 + bulge * math.exp(-(((x + 13) / 6) ** 2)) - 2.1 * sq * math.exp(-((x / 6) ** 2)), abs(y - .6)
            if d < wide:
                return _GL_GREEN + (3,) if d > wide - 1.15 else _GL_CYAN + (2,) if flow > .04 and (x - t * 40 * flow) % 7 < 3 else None
            return None
        if x < 16.4:
            return _GL_GOLD + (4,) if abs(y - .6) < 3.9 else None
        d = x - 16
        if flow > .06 and abs(y - .6 - d * d * .018 * (1.4 - flow)) < (.7 + d * .13) * (.35 + 1.4 * flow) and _el_rnd(floor(x - t * 60), floor(y) + 3) < .86:
            return (_GL_WHITE if _el_rnd(floor(x), T + floor(y)) < .25 else _GL_CYAN) + (2,)
        if flow <= .06:
            q = t * 1.3 % 1
            if math.hypot(x - 17.4, y - 2.6 - q * q * 5) < 1:
                return _GL_CYAN + (2,)
        return None
    return dot


def _li_left(t, v, u, of, stop):
    # the fuse burns down, and then there is a new one
    sin, hyp, floor, rnd, one, bx = math.sin, math.hypot, math.floor, _el_rnd, _px_one, 21
    again = _gl_ease(one((u - .55) / .35)) if u >= .55 else 0
    p, T = 1 - again if again else 1 if u >= 0 else 1 - one(v / of), floor(t * 16)

    def wave(x):
        return -1.2 + 2.6 * sin(x * .24 + 1) * one((14 - x) / 6)
    sx = -28 + 41 * p
    sy = wave(sx)

    def dot(x, y):
        if u >= 0 and not again:
            if u < .5:
                r, an, far = hyp((x - 13) / 1.7, y), math.atan2(y, (x - 13) / 1.7), 3 + u * 34
                if u * 30 - 3 < r < far and r < far * (.62 + .5 * rnd(floor((an + math.pi) * 4), 3)):
                    return (_GL_GOLD, _GL_RED, _GL_WHITE)[floor(rnd(floor(x / 2), T) * 3)] + (4,)
            return _GL_GRAY + (1,) if u >= .3 and y > 5 and x > 4 and rnd(floor(x / 2), 5) < .5 else None
        if hyp((x - bx) / 1.2, y - 1.1 - (11 * (1 - again) if again else 0)) < 4.8:
            return _GL_WHITE + (4,) if hyp(x - bx + 2.4, y + .9) < 1.2 else (_GL_RED if not again and p > .8 and floor(t * 8) % 2 else _GL_GRAY) + (3,)
        if (not again or again > .8) and bx - 7.4 < x < bx - 4 and -3.6 < y < 0:
            return _GL_GRAY + (3,)
        if sx < x < bx - 7 and abs(y - wave(x)) < .95:
            return _GL_WHITE + (2,)
        if again:
            return None
        d = hyp(x - sx, y - sy)
        if d < 1.4:
            return _GL_WHITE + (5,)
        if d < 4.6 and abs(sin(math.atan2(y - sy, x - sx) * 4 + T * 1.7)) > .72:
            return (_GL_GOLD if rnd(T, floor(d)) < .5 else _GL_RED) + (4,)
        return _GL_GRAY + (1,) if -29 < x < sx - 2 and y > 4.8 and rnd(floor(x), 9) < .5 else None
    return dot


def _li_agents(t, v, u, of, stop):
    # one more shadow on the wall for each
    n, sin, hyp, all_ = math.ceil(v - 1e-6), math.sin, math.hypot, []
    for i, at in enumerate((0, -12, 12, -22, 22, -6, 6, -17, 17)[:n]):
        rise = (1 - _gl_ease(_px_one(v - (n - 1))) if i == n - 1 else 0) * 11
        all_.append((i, .8 if i > 4 else 1, at + .5 * sin(t * 1.3 + i * 2), rise, .6 if i % 2 else 0, .3 * sin(t * 2 + i)))
    all_.reverse()

    def dot(x, y):
        for i, back, at, rise, low, bob in all_:
            X, Y = (x - at) / back, y - rise - low - bob
            head = hyp(X / 3.1, (Y + 2) / 3.3) < 1
            if not head and not (Y > 1.2 and abs(X) < 5.4 and hyp(X / 5.4, (Y - 5.6) / 4.4) < 1):
                continue
            if head and abs(Y + 2.2) < .75 and abs(abs(X) - 1.35) < .75 and (t + i * 1.3) % 2.7 > .12:
                return None
            return ((84, 84, 92) if i > 4 else (150, 150, 158) if i % 2 else _GL_WHITE) + (1 if i > 4 else 4 if i == 0 else 3,)
        return _GL_GRAY + (0,) if y > 5 else None
    return dot


_LI_DRAW = dict(context=_li_context, tokens=_li_tokens, cost=_li_cost, rate=_li_rate, left=_li_left, agents=_li_agents)


def _li_clock(s):
    s = max(0, math.ceil(s - 1e-6))
    h, m = s // 3600, s // 60 % 60
    return '{}h {:02d}m'.format(h, m) if h else '{}:{:02d}'.format(m, s % 60)


def _li_says(k, v, u):
    if k == 'context':
        return '{}%'.format(_tc_near(v)), 'almost full' if v > 85 else 'full'
    if k == 'tokens':
        return '{:,}'.format(_tc_near(v)), 'tokens'
    if k == 'cost':
        return '${:.2f}'.format(math.floor(v * 100 + .5) / 100), 'so far'
    if k == 'rate':
        return ('0%', 'open again') if u >= 0 else ('{}%'.format(_tc_near(v)), 'limit hit' if v >= 99.5 else 'used')
    if k == 'left':
        return ('Reset', '') if u >= 0 else (_li_clock(v), 'until it resets')
    n = math.floor(v + 1e-6)
    return str(n), 'agent' if n == 1 else 'agents'


def _li_put(s, row, oy, k, t, v, end=None, of=_LI_WINDOW):
    i, u = LIMITS.index(k), t - end if end is not None and t >= end and k in ('rate', 'left') else -1
    _gl_paint(s, row, oy, _LI_DRAW[k](t, v, u, of, end), t, i + 61, u < .1 if u >= 0 else (math.floor(t * 12) + i * 5 + 2) % 25 < 2)
    a, b = _li_says(k, v, u)
    s.say(_GL_AT, row + 1, a, _GL_RED if (k == 'context' and v > 85) or (k == 'rate' and u < 0 and v >= 99.5) else _GL_WHITE)
    s.say(_GL_AT, row + 2, b, _LI_GREY)


def limits_lines(kind, t, value, end=None, of=_LI_WINDOW, bg=(40, 40, 40), color=True):
    """One gauge, t seconds in: three lines, 47 wide. kind is one of LIMITS. value is a percent for context and rate, tokens, dollars, seconds, or how many agents."""
    s = _Sheet(47, 3)
    _li_put(s, 0, 0, kind, t, value, end, of)
    return s.lines(bg, color)


def limits_all(t, bg=(40, 40, 40), color=True, tall=True):
    """All six with made-up numbers, one under the other. The clock is a real one."""
    p, s = _px_one(t / _GL_FULL), _Sheet(47, 30 if tall else 23)

    def step(q):
        return _px_one((p - q) / .06)
    v = dict(context=34 + 58 * p, tokens=84210 + 12690 * p, cost=.84 + 1.27 * p, rate=52 + 48 * _px_one(p / .8), left=_GL_FULL - t, agents=1 + step(.12) + step(.32) + step(.52) + step(.72))
    for i, k in enumerate(('agents', 'tokens', 'left', 'rate', 'cost', 'context')):
        if tall:
            s.say(0, i * 5, _LI_NAMES.get(k, k), _GL_WHITE)
        _li_put(s, i * 5 + 1 if tall else i * 4, 1 if tall else 0, k, t, v[k], _GL_FULL, _GL_FULL + .6)
    return s.lines(bg, color)


def limits_read(data, now=None):
    """The numbers in what Claude Code hands a status line, as a dict: context, tokens, cost, rate, and left."""
    def part(d, k):
        d = d.get(k) if isinstance(d, dict) else None
        return d if isinstance(d, dict) else {}

    def num(d, k):
        v = d.get(k)
        return v if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0 else None
    c, r, out = part(data, 'context_window'), part(part(data, 'rate_limits'), 'five_hour'), {}
    a, b, ends = num(c, 'total_input_tokens'), num(c, 'total_output_tokens'), num(r, 'resets_at')
    out['context'], out['rate'], out['cost'] = num(c, 'used_percentage'), num(r, 'used_percentage'), num(part(data, 'cost'), 'total_cost_usd')
    out['tokens'] = None if a is None and b is None else (a or 0) + (b or 0)
    out['left'] = None if ends is None else max(0, ends - (time.time() if now is None else now))
    return {k: v for k, v in out.items() if v is not None}


def _limits_main(args):
    import json
    if args[:1] in (['--help'], ['-h']):
        print('Six gauges for agents: {}.\n\n  cli-kit limits                  all six, with made-up numbers\n  cli-kit limits context 62       one, with your number: a percent, tokens, dollars, seconds, or agents\n\nIn Claude Code, set "cli-kit limits context" as your status line, and it shows the real number. It works for context, tokens, cost, rate, and left.'.format(', '.join(LIMITS)))
        return 0
    if not args:
        tall = _tc_size()[1] > 30
        return _sheet_run('limits', [], 30 if tall else 23, 47, 0, 8, lambda t, p, end, ok, bg, color: limits_all(t, bg, color, tall))
    kind = args[0]
    if kind not in LIMITS:
        print('There is no "{}". Try one of these: {}'.format(kind, ', '.join(LIMITS)), file=sys.stderr)
        return 1
    if len(args) > 1:
        raw = re.sub(r'[$,%]', '', args[1])
        if not re.fullmatch(r'[0-9]{1,12}(\.[0-9]+)?', raw):
            print('"{}" is not a number.'.format(args[1]), file=sys.stderr)
            return 1
        v = float(raw)
        if not sys.stdout.isatty():
            print('\n'.join(limits_lines(kind, 1, v, color=False)))
            return 0
        left = kind == 'left'
        of = max(v, 1) if left and v < _LI_WINDOW else _LI_WINDOW
        return _sheet_run('limits', [], 3, 47, 0, 6, lambda t, p, end, ok, bg, color: limits_lines(kind, t, max(0, v - t) if left else v, None, of, bg, color))
    if sys.stdin.isatty():
        print('Give it a number, like this: cli-kit limits {} 62'.format(kind), file=sys.stderr)
        return 1
    try:
        v = limits_read(json.loads(sys.stdin.read())).get(kind)
    except ValueError:
        v = None
    if v is None:
        print('{}: not known yet'.format(_LI_NAMES.get(kind, kind)))
        return 0
    # a status line can lose the spaces a line starts with, so those are blank dots instead
    lines = limits_lines(kind, time.time() % 600, v, color=_tc_mode())
    print('\n'.join('\u2800' * (len(l) - len(l.lstrip(' '))) + l.lstrip(' ') for l in lines))
    return 0


# where: which project used the most tokens today

_WH_GREY = (150, 150, 150)
_WH_INKS = (_GL_RED, _GL_CYAN, _GL_GREEN, _GL_WHITE, _GL_GRAY)


def _wh_many(n):
    return '{:.1f}M'.format(math.floor(n / 1e5 + .5) / 10) if n >= 999500 else '{}K'.format(math.floor(n / 1e3 + .5)) if n >= 1e3 else str(math.floor(n + .5))


def _wh_when(v):
    """Seconds since 1970, from a time like 2026-01-31T12:30:00.000Z, or None."""
    import datetime
    try:
        return datetime.datetime.fromisoformat(v.replace('Z', '+00:00')).timestamp()
    except (AttributeError, TypeError, ValueError):
        return None


def _wh_start(f, size, day):
    """The sessions are long, so it finds the start of the day by halving, and reads only from there."""
    def first(at):
        tail, p = b'', at
        while p < size and p < at + (1 << 25):
            f.seek(p)
            d = f.read(1 << 16)
            if not d:
                break
            tail += d
            m = re.search(rb'"timestamp":"([^"]+)"', tail)
            v = _wh_when(m.group(1).decode('latin1')) if m else None
            if v is not None:
                return v
            tail, p = tail[-80:], p + len(d)
        return None
    a, b = 0, size
    while b - a > 1 << 20:
        m = (a + b) // 2
        v = first(m)
        if v is not None and v < day:
            a = m
        else:
            b = m
    return a


def _wh_repo(d, known):
    """The repo a folder is in, or None. A worktree counts as the repo it came from."""
    if d in known:
        return known[d]
    r = None
    try:
        g = os.path.join(d, '.git')
        if os.path.isdir(g):
            r = d
        elif os.path.exists(g):
            with open(g, encoding='utf-8') as f:
                m = re.match(r'gitdir: (.*?)[\\/]\.git[\\/]worktrees[\\/]', f.read())
            r = m.group(1) if m else d
        else:
            up = os.path.dirname(d)
            r = None if up == d else _wh_repo(up, known)
    except (OSError, ValueError):
        r = None
    known[d] = r
    return r


def where_read(day=None, dir=None):
    """What Claude Code used since the start of the day, from the sessions it saves on this computer: [{'name', 'tokens'}], the most first. Nothing is kept but the counts."""
    if day is None:
        n = time.localtime()
        day = time.mktime((n.tm_year, n.tm_mon, n.tm_mday, 0, 0, 0, 0, 0, -1))
    dir = dir or os.path.join(os.environ.get('CLAUDE_CONFIG_DIR') or os.path.join(os.path.expanduser('~'), '.claude'), 'projects')
    seen, names, known = {}, {}, {}

    def take(line, slug):
        if b'"usage"' not in line and (slug in names or b'"cwd"' not in line):
            return
        try:
            d = json.loads(line.decode('utf-8', 'replace'))
        except ValueError:
            return
        if not isinstance(d, dict):
            return
        cwd = d.get('cwd') if isinstance(d.get('cwd'), str) else None
        if slug not in names and cwd and re.sub(r'[^A-Za-z0-9]', '-', cwd) == slug:
            names[slug] = os.path.basename(cwd)
        m = d.get('message')
        u = m.get('usage') if isinstance(m, dict) else None
        if d.get('type') != 'assistant' or not isinstance(u, dict):
            return
        at = _wh_when(d.get('timestamp'))
        if at is None or at < day:
            return
        n, id = sum(u.get(k) or 0 for k in ('input_tokens', 'cache_creation_input_tokens', 'output_tokens')), m.get('id') or d.get('uuid')
        old = seen.get(id)  # one reply is saved on several lines, and can be in two sessions
        if not old or n > old[1]:
            seen[id] = (old[0] if old else (_wh_repo(cwd, known) if cwd else None) or slug, n)

    for top, _, files in os.walk(dir):
        for name in files:
            p = os.path.join(top, name)
            if not name.endswith('.jsonl'):
                continue
            try:
                s = os.stat(p)
            except OSError:
                continue  # it was just removed
            if s.st_mtime < day:
                continue
            slug = os.path.relpath(p, dir).split(os.sep)[0]
            with open(p, 'rb') as f:
                at = _wh_start(f, s.st_size, day)
                f.seek(at)
                if at:
                    f.readline()
                for line in f:
                    take(line, slug)
    total = {}
    for k, n in seen.values():
        total[k] = total.get(k, 0) + n
    out = []
    for k, n in total.items():
        if n > 0:
            name = names.get(k) or (os.path.basename(k) if os.path.isabs(k) else None) or ([v for v in k.split('-') if v] or [k])[-1]
            out.append({'name': re.sub(r'[\x00-\x1f\x7f]', '', name), 'tokens': n})
    return sorted(out, key=lambda v: -v['tokens'])


def _wh_mouth(t, size, fast, ink):
    """A mouth and its coins. size is .45 to 1, and fast is how many it eats a second."""
    q = (t * fast) % 1
    wide, R = .12 + .66 * abs(math.sin(q * math.pi)), 5.8 * size
    cx, gap = -28 + R * 1.5, 9.6 * (.7 + .3 * size)
    lip = cx + R * .7

    def dot(x, y):
        X = x - cx
        r = math.hypot(X / 1.5, y)
        if r < R:
            a = abs(math.atan2(y, X / 1.5))
            if a < wide:
                return _GL_WHITE + (4,) if a > wide - .34 and r > R * .4 and math.floor(x) % 2 else None
            return None if math.hypot(X + .4 * size, y + R * .55) < 1.15 * max(.7, size) else ink + (3,)
        n = math.floor((x - lip) / gap - .5 + q)
        if n < 0:
            return None
        at = lip + (n + 1 - q) * gap
        d, w = math.hypot((x - at) / 1.3, y - .6 * math.sin(at * .3)), 1.5 + 1.4 * size
        return _GL_GOLD + (2,) if at > lip and d < w and not (w > 2.3 and w - 2 < d < w - 1.2) else None
    return dot


def where_lines(t, projects, bg=(40, 40, 40), color=True, tall=True):
    """A mouth for each project, five at most, and the hungriest is the biggest: 27 lines, 47 wide. projects is what where_read gives."""
    top, total, s, T = projects[:5 if tall else 4], sum(v['tokens'] for v in projects), _Sheet(47, 27 if tall else 22), math.floor(t * 12)
    foot = 26 if tall else 21
    for i, v in enumerate(top):
        k, y, part = v['tokens'] / top[0]['tokens'], i * 5, v['tokens'] / total * 100
        s.say(0, y, v['name'][:28], _GL_WHITE)
        _gl_paint(s, y + 1, 1, _wh_mouth(t + i * .37, .45 + .55 * math.sqrt(k), .8 + 2 * k, _WH_INKS[i]), t, i + 91, (T + i * 5 + 3) % 27 < 2)
        s.say(32, y + 2, ('<1' if part < 1 else str(math.floor(part + .5))) + '%', _GL_WHITE)
        s.say(32, y + 3, _wh_many(v['tokens']) + ' tokens', _WH_GREY)
    s.say(0, foot, 'today', _WH_GREY)
    s.say(6, foot, _wh_many(total) + ' tokens', _GL_WHITE)
    return s.lines(bg, color)


def where_sample(t):
    """Made-up projects, for the picture."""
    p = 1 - math.exp(-t / 3)
    return [{'name': n, 'tokens': a + (b - a) * p} for n, a, b in (('cli-kit', 1.9e6, 3.42e6), ('tidy-site', 1.4e6, 1.72e6), ('taxi-game', 6.8e5, 9.1e5), ('personal-site', 3.9e5, 4.4e5), ('notes', 9.1e4, 1.2e5))]


def _where_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('Which project used the most Claude Code tokens today.\n\n  cli-kit where\n\nIt reads the sessions that Claude Code saves on this computer. Nothing is sent anywhere.\nInput, output, and what was written to the cache count. What was read back from the cache does not.')
        return 0
    if args:
        print('cli-kit where takes nothing after it.', file=sys.stderr)
        return 1
    if not sys.stdout.isatty():
        got = where_read()
        print('\n'.join('{}: {} tokens'.format(v['name'], _wh_many(v['tokens'])) for v in got) if got else 'Nothing yet today.')
        return 0
    st, tall = dict(got=None, bad=None), _tc_size()[1] > 27

    def read():
        try:
            st['got'] = where_read()
        except Exception as e:
            st['bad'], st['got'] = e, []

    def draw(t, p, end, ok, bg, color):
        if st['got']:
            return where_lines(t, st['got'], bg, color, tall)
        s = _Sheet(47, 27 if tall else 22)
        s.say(0, 0, "Counting today's tokens" if st['got'] is None else 'Could not read the sessions.' if st['bad'] else 'Nothing yet today.', _GL_WHITE)
        if st['got'] is None:
            _gl_paint(s, 1, 1, _wh_mouth(t, .7, 2.4, _GL_RED), t, 91)
        return s.lines(bg, color)
    threading.Thread(target=read, daemon=True).start()
    code = _sheet_run('where', [], 27 if tall else 22, 47, 0, 8, draw)
    if st['bad']:
        print('Could not read the sessions: {}'.format(st['bad']), file=sys.stderr)
        return 1
    return code


# running: the coding agents running in your terminals right now

_RU_NAMES = {'claude': 'Claude Code', 'codex': 'Codex', 'grok': 'Grok Build', 'opencode': 'OpenCode', 'gemini': 'Gemini CLI', 'agy': 'Antigravity', 'antigravity': 'Antigravity', 'aider': 'Aider', 'amp': 'Amp'}
_RU_TINT = {'Claude Code': (232, 125, 88), 'Codex': (48, 209, 88), 'Grok Build': (255, 255, 255), 'OpenCode': (255, 69, 58), 'Gemini CLI': (80, 214, 240), 'Antigravity': (86, 146, 255), 'Aider': (150, 222, 84), 'Amp': (255, 204, 64)}
_RU_AT = (0, -12, 12, -22, 22, -6, 6, -17, 17)
_RU_GREY = (150, 150, 150)


def _ru_list(comm, args=''):
    """From two lists of what is running: number, parent, how long, and program, and then number and the whole command."""
    full, every = {}, {}
    for l in args.split('\n'):
        m = re.match(r'\s*([0-9]+)\s+(.*)$', l)
        if m:
            full[m.group(1)] = m.group(2)
    for l in comm.split('\n'):
        m = re.match(r'\s*([0-9]+)\s+([0-9]+)\s+(?:([0-9]+)-)?(?:([0-9]+):)?([0-9]+):([0-9]+)\s+(.*?)\s*$', l)
        if not m:
            continue
        n = m.group(7).split('/')[-1]
        if re.match(r'(node|bun|deno|python[0-9.]*|Python)$', n):
            w = next((v for v in full.get(m.group(1), '').split()[1:] if v[0] != '-'), None)
            n = re.sub(r'\.(js|mjs|cjs|py)$', '', w.split('/')[-1]) if w else n
        d, h, mi, s = (int(m.group(k) or 0) for k in (3, 4, 5, 6))
        every[m.group(1)] = {'id': m.group(1), 'up': m.group(2), 'seconds': d * 86400 + h * 3600 + mi * 60 + s, 'kind': n if n in _RU_NAMES else None}

    def own(a):  # a helper that an agent started is not one more agent
        p, i = every.get(a['up']), 0
        while p and i < 40:
            if p['kind'] == a['kind']:
                return False
            p, i = every.get(p['up']), i + 1
        return True
    got = [a for a in sorted(every.values(), key=lambda a: int(a['id'])) if a['kind'] and own(a)]
    return sorted(({'id': a['id'], 'name': _RU_NAMES[a['kind']], 'seconds': a['seconds']} for a in got), key=lambda a: -a['seconds'])


def running_read():
    """Who is running on this computer, the longest first: [{'id', 'name', 'seconds'}], or None if it cannot tell."""
    def ps(what):
        try:
            r = subprocess.run(['ps', '-axo', what], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        except OSError:
            return None
        return None if r.returncode else r.stdout.decode('utf-8', 'replace')
    a = ps('pid=,ppid=,etime=,comm=')
    return None if a is None else _ru_list(a, ps('pid=,args=') or '')


def _ru_ago(v):
    v = math.floor(v)
    h, m = v // 3600, v // 60
    return '{}h {:02d}m'.format(h, m % 60) if h else '{}m {:02d}s'.format(m, v % 60) if m else '{}s'.format(v)


def running_step(state, agents, dt):
    """Moves the faces up and down as agents come and go. Each one keeps its own place. state starts as {}."""
    slots, here = state.setdefault('slots', []), {a['id'] for a in agents}
    for a in agents:
        if not any(v and v['id'] == a['id'] for v in slots):
            i = next((i for i, v in enumerate(slots) if not v), len(slots))
            slots[i:i + 1] = [{'id': a['id'], 'name': a['name'], 'up': 0}]
    for i, v in enumerate(slots):
        if v:
            v['up'] = _px_one(v['up'] + (dt / .4 if v['id'] in here else -dt / .3))
            if not v['up'] and v['id'] not in here:
                slots[i] = None
    return state


def _ru_big(s, fn, t, torn, seed):
    """The faces, 20 dots tall across the whole width. A torn picture slides sideways in strips."""
    T, K = math.floor(t * 14), 60 / 94
    for j in range(20):
        cut = _tc_near((_el_rnd(j // 4 + seed, T) - .5) * 20) if torn else 0

        def at(q):
            return None if q < 0 or q >= 94 else fn((q + .5) * K - 30, (j - 9.5) * K)
        for i in range(94):
            c = at(i - cut)
            if c:
                s.dot(i, j, c, c[3])
            elif torn:
                if at(i - cut - 3):
                    s.dot(i, j, _GL_CYAN, 0)
                elif at(i - cut + 3):
                    s.dot(i, j, _GL_RED, 0)


def running_lines(t, agents, state, bg=(40, 40, 40), color=True, tall=True):
    """A face for each agent, in its own color, and how long it has been going: 26 lines, 47 wide. agents is what running_read gives, and state is what running_step moves."""
    s, n, slots = _Sheet(47, 25 if tall else 16), len(agents), state.get('slots') or []

    def draw(x, y):
        for i in range(len(_RU_AT) - 1, -1, -1):
            up = slots[i]['up'] if i < len(slots) and slots[i] else 0
            if up < .02:
                continue
            back = .8 if i > 4 else 1
            X = (x - _RU_AT[i] - .5 * math.sin(t * 1.3 + i * 2)) / back
            Y = y - 11 * (1 - _gl_ease(up)) - (.6 if i % 2 else 0) - .3 * math.sin(t * 2 + i)
            head = math.hypot(X / 3.1, (Y + 2) / 3.3) < 1
            if not head and not (Y > 1.2 and abs(X) < 5.4 and math.hypot(X / 5.4, (Y - 5.6) / 4.4) < 1):
                continue
            if head and abs(Y + 2.2) < .75 and abs(abs(X) - 1.35) < .75 and (t + i * 1.3) % 2.7 > .12:
                return None
            c, far = _RU_TINT.get(slots[i]['name'], _GL_WHITE), .84 if i > 4 else .9 if i % 2 else 1
            return c[0] * far, c[1] * far, c[2] * far, 1 if i > 4 else 4 if i == 0 else 3
        return _GL_GRAY + (0,) if y > 5.4 else None
    _ru_big(s, draw, t, math.floor(t * 12) % 31 < 1, 3)
    s.say(0, 6, '{} {} running'.format(n, 'agent' if n == 1 else 'agents'), _GL_WHITE)
    room, gap = 8, 2 if tall else 1
    more = n - room + 1 if n > room else 0
    for i, a in enumerate(agents[:room - 1 if more else room]):
        s.say(0, 8 + i * gap, a['name'], _RU_TINT.get(a['name'], _GL_WHITE))
        s.say(32, 8 + i * gap, _ru_ago(a['seconds']), _RU_GREY)
    if more:
        s.say(0, 8 + (room - 1) * gap, 'and {} more'.format(more), _RU_GREY)
    return [''] + s.lines(bg, color)


def running_sample(t):
    """Made-up agents, for the picture. The clocks are real ones."""
    out = []
    for id, (name, was, start, to) in enumerate((('Claude Code', 4331, -9, 9), ('Codex', 1583, -9, 5.2), ('Antigravity', 492, -9, 9), ('Grok Build', 0, .9, 9), ('Claude Code', 0, 2.2, 9), ('OpenCode', 0, 3.6, 9))):
        if start <= t < to:
            out.append({'id': id, 'name': name, 'seconds': was + t if start < 0 else t - start})
    return out


def _running_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('The coding agents running in your terminals right now, and how long each has been going.\n\n  cli-kit running\n\nIt knows {}.\nIt looks at the list of programs on this computer. Nothing is sent anywhere. Ctrl-C ends it.'.format(', '.join(dict.fromkeys(_RU_NAMES.values()))))
        return 0
    if args:
        print('cli-kit running takes nothing after it.', file=sys.stderr)
        return 1
    st, state, tall = dict(list=running_read(), read=0, next=2, was=0), {}, _tc_size()[1] > 26
    if st['list'] is None:
        print('It could not see what is running here. This needs macOS or Linux.', file=sys.stderr)
        return 1
    if not sys.stdout.isatty():
        print('\n'.join('{}: {}'.format(a['name'], _ru_ago(a['seconds'])) for a in st['list']) or '0 agents')
        return 0

    def look(at):
        got = running_read()
        if got is not None:
            st['list'], st['read'] = got, at

    def draw(t, p, end, ok, bg, color):
        if t > st['next']:
            st['next'] = t + 2
            threading.Thread(target=look, args=(t,), daemon=True).start()
        agents, read = st['list'], st['read']
        running_step(state, agents, t - st['was'])
        st['was'] = t
        return running_lines(t, [dict(a, seconds=a['seconds'] + max(0, t - read)) for a in agents], state, bg, color, tall)
    return _sheet_run('running', [], 26 if tall else 17, 47, 0, math.inf, draw)


# xray: the coding agents running on this computer, under an X-ray. A heart slows down as the session limit runs out, and stops at zero

_XR_SCAN = 1.5
_XR_PULSE = ((0, 0), (1.4, -4.8), (3.2, 3.4), (4.6, 0))
_xr_last = {}


def _xr_load(text, ids):
    """Adds up an agent and all it started, from a list of number, parent, and percent."""
    kids, own, out = {}, {}, []
    for l in text.split('\n'):
        m = re.match(r'\s*([0-9]+)\s+([0-9]+)\s+([0-9.,]+)', l)
        if m:
            own[m.group(1)] = float(m.group(3).replace(',', '.'))
            kids.setdefault(m.group(2), []).append(m.group(1))
    for id in ids:
        total, go, seen = 0, [id], set()
        while go:
            k = go.pop()
            if k not in seen:
                seen.add(k)
                total += own.get(k, 0)
                go += kids.get(k, [])
        out.append(total)
    return out


def _xr_work(folder='/proc', now=None):
    """On Linux ps only gives the average since a program started, so there it compares two looks at how much work each one has done, in hundredths of a second."""
    now, work, lines = time.time() if now is None else now, {}, []
    for id in os.listdir(folder):
        if not re.match(r'[0-9]+$', id):
            continue
        try:
            with open('{}/{}/stat'.format(folder, id), encoding='utf-8', errors='replace') as f:
                l = f.read()
        except OSError:
            continue
        v = l[l.rfind(')') + 2:].split(' ')
        work[id] = int(v[11]) + int(v[12])
        was = _xr_last['work'].get(id) if _xr_last and now > _xr_last['now'] else None
        lines.append('{} {} {:.1f}'.format(id, v[1], 0 if was is None else max(0, work[id] - was) / (now - _xr_last['now'])))
    _xr_last.update(now=now, work=work)
    return '\n'.join(lines)


def _xr_limits_file():
    return os.path.join(os.environ.get('XDG_CACHE_HOME') or os.path.join(os.path.expanduser('~'), '.cache'), 'cli-kit', 'limits.json')


def _xr_keep(d):
    """Claude Code tells only its status line how much of the session limit is used, so the last word is kept here for cli-kit xray: a percent and a time, nothing else."""
    import json
    try:
        w, id = d['rate_limits']['five_hour'], str((d.get('model') or {}).get('id') or '')
        used, at = w['used_percentage'], w['resets_at']
        if 'claude' not in id.lower() or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in (used, at)):
            return
        file, text = _xr_limits_file(), json.dumps({'Claude Code': {'used': used, 'resets_at': at}}, separators=(',', ':'))
        try:
            with open(file, encoding='utf-8') as f:
                if f.read() == text:
                    return
        except OSError:
            pass
        os.makedirs(os.path.dirname(file), exist_ok=True)
        part = '{}.{}'.format(file, os.getpid())
        with open(part, 'w', encoding='utf-8') as f:
            f.write(text)
        os.replace(part, file)
    except (KeyError, TypeError, AttributeError, OSError):
        pass


def _xr_left(used, at, now):
    if isinstance(used, bool) or not isinstance(used, (int, float)) or not at or not at > 0:
        return {}
    return {'left': 100, 'resets': None} if at <= now else {'left': 100 * _px_one(1 - used / 100), 'resets': at - now}


def _xr_limit(name, now=None):
    """The session limit as each agent last said it: {'left', 'resets'}, or {}. Once it has reset, all of it is back."""
    import json
    now = time.time() if now is None else now
    try:
        if name == 'Claude Code':
            with open(_xr_limits_file(), encoding='utf-8') as f:
                v = json.load(f)[name]
            return _xr_left(v['used'], v['resets_at'], now)
        if name == 'Codex':  # the newest session, from its end
            d = os.path.join(os.environ.get('CODEX_HOME') or os.path.join(os.path.expanduser('~'), '.codex'), 'sessions')
            for _ in range(3):
                d = os.path.join(d, max(v for v in os.listdir(d) if v.isdigit()))
            file = max((os.path.join(d, v) for v in os.listdir(d) if v.endswith('.jsonl')), key=os.path.getmtime)
            with open(file, 'rb') as f:
                f.seek(max(0, os.path.getsize(file) - (1 << 20)))
                text = f.read().decode('utf-8', 'replace')
            for l in reversed(text.split('\n')):
                if '"rate_limits"' not in l:
                    continue
                try:
                    e = json.loads(l)
                except ValueError:
                    continue
                r = (e.get('payload') or {}).get('rate_limits') or {}
                w = next((v for v in (r.get('primary'), r.get('secondary')) if v and v.get('window_minutes', 9999) <= 300), None)
                if w:
                    at = w.get('resets_at')
                    if not at:
                        import datetime
                        at = datetime.datetime.fromisoformat(e['timestamp'].replace('Z', '+00:00')).timestamp() + w['resets_in_seconds']
                    return _xr_left(w['used_percent'], at, now)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass  # it has not said yet
    return {}


def xray_read():
    """Who is running on this computer: [{'id', 'name', 'seconds', 'cpu', 'left', 'resets'}], or None if it cannot tell. left is the percent of the session limit that is left, or None when the agent does not say, and resets is seconds from now."""
    agents = running_read()
    if agents is None:
        return None
    try:
        out = _xr_work() if sys.platform.startswith('linux') else subprocess.run(['ps', '-axo', 'pid=,ppid=,pcpu='], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout.decode('utf-8', 'replace')
    except (OSError, ValueError, IndexError):
        out = ''
    return [dict(dict(a, cpu=c, left=None, resets=None), **_xr_limit(a['name'])) for a, c in map(lambda a, c: (a, c), agents, _xr_load(out, [a['id'] for a in agents]))]


def _xr_rate(a):  # beats a minute
    if a.get('left') is None:
        return 48 + 100 * _px_one(a.get('cpu', 0) / 100) ** .6
    return 34 + 60 * _px_one(a['left'] / 100) ** .6 if a['left'] > 0 else 0


def xray_start():
    return {'t': 0, 'who': {}}


def xray_step(s, agents, dt):
    """Beats every heart. dt is in seconds."""
    s['t'] += dt
    who = s['who']
    for a in agents:
        r = _xr_rate(a)
        if a['id'] not in who:
            who[a['id']] = {'born': s['t'], 'beat': _el_rnd(len(who), 5), 'rate': r or 34, 'gone': 0 if r else 9}
        w = who[a['id']]
        w['low'] = a.get('left') is not None and a['left'] < 15
        if r:
            w['gone'] = 0
            w['rate'] += (r - w['rate']) * (1 - math.exp(-dt * 4))
            w['beat'] += dt * w['rate'] / 60
        else:
            w['gone'] += dt
    here = {a['id'] for a in agents}
    for id in [k for k in who if k not in here]:
        del who[id]
    return s


def _xr_pulse(d):
    for i in range(1, 4):
        (a, b), (c, e) = _XR_PULSE[i - 1], _XR_PULSE[i]
        if d < c:
            return b + (e - b) * (d - a) / (c - a)
    return 0


def _xr_body(t, w, ink):
    """A skull, a rib cage with the heart in it, and the heartbeat. The scan goes along once, and shows the bones where it has been."""
    age, dead, p = t - w['born'], w['gone'] > 0, w['beat'] % 1
    scan, gap = -30 + 62 * _px_one(age / _XR_SCAN), max(6, 12 * 60 / w['rate'])
    kick = 0 if dead else math.sin(p / .2 * math.pi) if p < .2 else .5 * math.sin((p - .28) / .18 * math.pi) if .28 < p < .46 else 0
    size = .86 + .3 * kick

    def at(x):  # a heart that has stopped leaves a flat line
        d = 29 - x - w['gone'] * 12
        return 0 if dead and d < 0 else _xr_pulse((w['beat'] - d / gap) % 1 * gap)

    def fn(x, y):
        if age < _XR_SCAN + .1 and abs(x - scan) < .8:
            return _GL_CYAN + (9,)
        if x > scan:
            flesh = math.hypot((x + 21) / 8, y / 5.9) < 1 or (-15 < x < -10 and abs(y) < 2.4) or (-11 <= x < 11 and abs(y) < 5.8 - 1.4 * _px_one((x - 2) / 9))
            return ink + (2,) if flesh else None
        k = _bn_skull(x + 21, y, jaw=.9 * kick if w['low'] else 0, shut=dead)
        if k >= 0:
            return ink + (4,) if k else None
        hx, hy = x / size, (y + .4) / size
        if math.hypot(abs(hx) - 1.9, hy + .9) < 2.3 if hy < 0 else abs(hx) < 4.1 - hy * .98 and hy < 4.4:
            return _RU_GREY + (8,) if dead else _GL_RED + (8,)
        if abs(x) < 6 and abs(y) < 5:
            return ink + (3,) if abs(x) < 1.1 and abs(y) > 4.9 else None
        if abs(y) < .9 and -13.5 < x < 13:
            return ink + (3,)
        for cx, h in ((-10.5, 4.4), (-7, 5.4), (6.4, 5.2), (10, 4)):
            if abs(y) < h and abs(x - cx - 1.6 * (y / h) ** 2) < 1:
                return ink + (3,)
        if 14.5 < x < 29.5:
            a, b = at(x - .5), at(x + .5)
            if min(a, b) - .6 < y < max(a, b) + .6:
                return _GL_RED + (5,)
        return None
    return fn


def xray_lines(s, agents, bg=(40, 40, 40), color=True, tall=True):
    """The agents under an X-ray, five at most: 27 lines, 47 wide. agents is what xray_read gives, and s is what xray_step moves. With tall=False, four in 22 lines."""
    most, foot, T = 5 if tall else 4, 26 if tall else 21, math.floor(s['t'] * 12)
    g, n = _Sheet(47, foot + 1), len(agents)
    for i, a in enumerate(agents[:most]):
        w = s['who'].get(a['id'])
        if not w:
            continue
        y, ink, left = i * 5, _RU_TINT.get(a['name'], _GL_WHITE), a.get('left')
        g.say(0, y, a['name'], ink)
        _gl_paint(g, y + 1, 1, _xr_body(s['t'], w, ink), s['t'], i + 131, s['t'] - w['born'] > _XR_SCAN and (T + i * 5 + 3) % 33 < 1, shaky=.5)
        if left is None:
            g.say(32, y + 2, _ru_ago(a['seconds']), _RU_GREY)
            continue
        left = math.ceil(left - 1e-9)
        g.say(32, y + 2, '{}% left'.format(left), _GL_RED if left <= 20 else _GL_WHITE)
        if a.get('resets') is not None:
            g.say(32, y + 3, 'resets ' + _ru_ago(a['resets']), _RU_GREY)
    g.say(0, foot, '{} {} running'.format(n, 'agent' if n == 1 else 'agents'), _GL_WHITE)
    if n > most:
        g.say(18, foot, 'and {} not shown'.format(n - most), _RU_GREY)
    return g.lines(bg, color)


def xray_sample(t):
    """Made-up agents, for the picture. The clocks are real ones."""
    return [{'id': id, 'name': name, 'seconds': 60 + t, 'cpu': 0, 'left': a if t < at else b, 'resets': resets - t} for id, (name, resets, a, b, at) in enumerate((('Claude Code', 10032, 62, 61, 4.6), ('Codex', 15741, 88, 88, 9), ('Antigravity', 3927, 34, 33, 5.4), ('Grok Build', 2304, 9, 8, 2.4), ('OpenCode', 727, 1, 0, 3.2)))]


def _xray_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('The coding agents running on this computer, under an X-ray. A heart slows down as the session limit runs out, and stops at zero.\n\n  cli-kit xray\n\nCodex saves its limit. For Claude Code, turn on the status line: cli-kit statusline --setup\nThe others do not say theirs, so you see how long they have been going, and the heart beats faster while they work.\n\nIt works on macOS and Linux. Ctrl-C stops it.')
        return 0
    st, s, tall = dict(list=xray_read(), read=0, next=2, was=0), xray_start(), _tc_size()[1] > 27
    if st['list'] is None:
        print('It could not see what is running here. This needs macOS or Linux.', file=sys.stderr)
        return 1
    if not sys.stdout.isatty():
        print('\n'.join('{}: {}{}'.format(a['name'], '' if a['left'] is None else '{}% left, '.format(math.ceil(a['left'] - 1e-9)), _ru_ago(a['seconds'])) for a in st['list']) or '0 agents')
        return 0

    def look(at):
        got = xray_read()
        if got is not None:
            st['list'], st['read'] = got, at

    def draw(t, p, end, ok, bg, color):
        if t > st['next']:
            st['next'] = t + 2
            threading.Thread(target=look, args=(t,), daemon=True).start()
        agents, gone = st['list'], max(0, t - st['read'])
        xray_step(s, agents, t - st['was'])
        st['was'] = t
        return xray_lines(s, [dict(a, seconds=a['seconds'] + gone, resets=None if a['resets'] is None else max(0, a['resets'] - gone)) for a in agents], bg, color, tall)
    return _sheet_run('xray', [], 27 if tall else 22, 47, 0, math.inf, draw)


# stars: the files your agent opens, as stars. A line follows it from one to the next, and the ones it changes turn gold

_ST_ROWS, _ST_MOVE, _ST_GOLD, _ST_ICE, _ST_BACK = 26, .34, (255, 206, 74), (150, 214, 255), (40, 40, 40)


def _st_mix(a, b, p):
    return a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p


def stars_start():
    return dict(t=0, stars=[], by={}, path=[], queue=[], at=None, reads=0, edits=0, n=0, move=None, edit=False, end=None)


def _st_short(name):
    s = re.split(r'[\\/]', name)[-1]
    return s[:15] + '…' if len(s) > 16 else s


def _st_spot(s, label):
    # a place with room for its name, not too close and not too far from the last one
    w, stars, hyp, best = len(label), s['stars'], math.hypot, None
    last = stars[-1] if stars else None
    for k in (2, 1):
        for i in range(90):
            x, y = 1 + math.floor(_el_rnd(s['n'] * 91 + i, 11) * (42 - w)), 1 + math.floor(_el_rnd(s['n'] * 91 + i, 12) * (_ST_ROWS - 2))
            if not all(abs(o['row'] - y) >= k or x > o['col'] + 4 + len(o['label']) or x + 4 + w < o['col'] for o in stars):
                continue
            d = hyp(x - last['col'], (y - last['row']) * 2) if last else 0
            near = min([99] + [hyp(x - o['col'], (y - o['row']) * 2) for o in stars])
            score = min(near, 14) - abs(d - 19) * .55
            if not best or score > best[2]:
                best = x, y, score
        if best:
            return best
    return None


# two files with the same name get the folder that tells them apart. The rest stay short
def _st_up(n, j):
    b = re.split(r'[\\/]', n)
    return b[-1 - j] if j < len(b) else '.' if j == len(b) else ''


def _st_folder(name, group):
    up = _st_up
    pick = 0
    for j in range(1, len(re.split(r'[\\/]', name)) + 1):
        same = sum(1 for n in group if n != name and up(n, j) == up(name, j))
        if not same:
            return up(name, j), j
        if not pick and same < len(group) - 1:
            pick = j
    return up(name, pick or 1), pick or 1


def _st_titled(name, group, room=22):
    f, j = _st_folder(name, group)
    end = ('/…/' if j > 1 else '/') + _st_short(name)
    r = room - len(end)
    if len(f) <= r:
        return f + end
    if r < 3:
        return None
    same = any(n != name and _st_up(n, j) != f and _st_up(n, j).startswith(f[:r - 1]) for n in group)
    return ('…' + f[1 - r:] if same else f[:r - 1] + '…') + end  # if they start the same, the end is what tells them apart


def _st_clear(s, o, x, w):
    return x >= 1 and x + 4 + w <= 47 and all(v is o or v['row'] != o['row'] or ((v['col'] > o['col']) == (v['col'] > x) and (x > v['col'] + 4 + len(v['label']) or x + 4 + w < v['col'])) for v in s['stars'])


def _st_rename(s, o, group):
    # a longer name has to fit: where it is, or a little to the side, or shorter, or somewhere else
    full = _st_titled(o['name'], group)
    w = len(full)

    def to(label, col, row):
        o['old'], o['label'] = o['label'], label
        if (col, row) != (o['col'], o['row']):
            o.update(was=(o['col'], o['row']), moved=s['t'], col=col, row=row)
    if full == o['label']:
        return
    if _st_clear(s, o, o['col'], w):
        return to(full, o['col'], o['row'])
    for d in range(1, 46):
        for x in (o['col'] - d, o['col'] + d):
            if _st_clear(s, o, x, w):
                return to(full, x, o['row'])
    for r in range(w - 1, 4, -1):
        label = _st_titled(o['name'], group, r)
        if label and _st_clear(s, o, o['col'], len(label)):
            return to(label, o['col'], o['row'])
    at = _st_spot(dict(stars=[v for v in s['stars'] if v is not o], n=s['n'] + 50), full)
    if at:
        to(full, at[0], at[1])


def stars_touch(s, name, edit=False):
    """The agent opened a file, or changed it."""
    s['queue'].append((name, edit))
    del s['queue'][:-12]
    return s


def _st_land(s, name, edit):
    o, was = s['by'].get(name), s['at']
    if not o:
        last = re.split(r'[\\/]', name)[-1]
        twins = [v for v in s['stars'] if re.split(r'[\\/]', v['name'])[-1] == last]
        group = [name] + [v['name'] for v in twins]
        for v in twins:
            _st_rename(s, v, group)
        label = twins and _st_titled(name, group) or _st_short(name)
        at = _st_spot(s, label)
        while not at and s['stars']:  # the sky is full, so the oldest one goes
            old = s['stars'].pop(0)
            s['by'].pop(old['name'], None)
            s['path'] = [v for v in s['path'] if v[0] is not old and v[1] is not old]
            at = _st_spot(s, label)
        if not at:
            return
        o = dict(name=name, label=label, col=at[0], row=at[1], born=s['t'] + (_ST_MOVE if was else 0), gold=None, id=s['n'], moved=None)
        s['n'] += 1
        s['stars'].append(o)
        s['by'][name] = o
        s['reads'] += 1
    if edit and o['gold'] is None:
        o['gold'] = s['t'] + _ST_MOVE
        s['edits'] += 1
    moved = was is not None and was is not o
    o['hit'] = s['t'] + (_ST_MOVE if moved else 0)
    if moved:
        s['path'].append((was, o, s['t']))
        del s['path'][:-60]
    s['at'], s['edit'], s['move'] = o, edit, s['t']


def stars_step(s, dt):
    s['t'] += dt
    if s['queue'] and (s['move'] is None or s['t'] - s['move'] > _ST_MOVE + .04):
        _st_land(s, *s['queue'].pop(0))
    return s


def stars_lines(s, done=False, bg=(40, 40, 40), color=True, note=None):
    """The sky: 30 lines, 47 wide. s is what stars_step moves. done is True once the agent has finished."""
    g, now, floor, hyp, one, mix, rnd = _Sheet(47, 30), s['t'], math.floor, math.hypot, _px_one, _st_mix, _el_rnd
    white, dim, low = (255, 255, 255), (150, 150, 150), _ST_ROWS * 4
    if not done:
        s['end'] = None
    elif s['end'] is None:
        s['end'] = now
    u = now - s['end'] if done else -1

    def dot(x, y, c, k):
        if 0 <= y < low:
            g.dot(x, y, c, k)

    def slid(o):
        return 1 if o['moved'] is None else _gl_ease(one((now - o['moved']) / _ST_MOVE))

    def mid(o):
        q, x, y = slid(o), o['col'] * 2 + 1, o['row'] * 4 + 1.5
        if q >= 1:
            return x, y
        a, b = o['was'][0] * 2 + 1, o['was'][1] * 4 + 1.5
        return a + (x - a) * q, b + (y - b) * q
    for i in range(46):
        k = .3 + .5 * rnd(i, floor(now * 1.3 + rnd(i, 5) * 9))
        dot(rnd(i, 1) * 94, rnd(i, 2) * _ST_ROWS * 4, (70 * k + 40, 76 * k + 40, 96 * k + 40), -1)
    for i, (a, b, at) in enumerate(s['path']):
        (ax, ay), (bx, by) = mid(a), mid(b)
        n, q, age = max(1, math.ceil(hyp(bx - ax, by - ay))), _gl_ease(one((now - at) / _ST_MOVE)), len(s['path']) - 1 - i
        c = mix((84, 110, 150), (255, 246, 214), .75 * one(1 - abs(u * 26 - i * 1.0) / 5)) if u >= 0 else mix((58, 74, 102), _ST_ICE, one(1 - (now - at) / 1.6) * .8)
        for k in range(floor(n * q) + 1):
            if not (age > 6 and u < 0 and k % 3 == 2):
                dot(ax + (bx - ax) * k / n, ay + (by - ay) * k / n, c, 0)
        if q < 1:
            x, y = ax + (bx - ax) * q, ay + (by - ay) * q
            for v in (-1.5, -.5, .5, 1.5):
                for w in (-1.5, -.5, .5, 1.5):
                    if hyp(v, w) < 1.7:
                        dot(x + w, y + v, white, 6)
    for o in s['stars']:
        q = now - o['born']
        if q < 0:
            continue
        (x, y), gold, hit = mid(o), o['gold'] is not None and now >= o['gold'], one(1 - (now - o['hit']) / .9)
        on = o is s['at'] and now >= o['hit'] and u < 0
        c = mix(_ST_GOLD, white, hit * .6) if gold else mix(_ST_ICE, white, .3 + hit * .7)
        r, ray = (2.3 if gold else 1.35) + 1.2 * hit * one(q / .1), 4 + .7 * math.sin(now * 3 + o['id']) if gold else 3 if on else 0
        for v in range(-5, 6):
            for w in range(-5, 6):
                d = hyp(w, v)
                if d <= r or (ray and (w == 0 or v == 0) and d < ray):
                    dot(x + w, y + v, c, 5 if gold else 4)
        ring = now - o['hit']
        if 0 <= ring < .45:
            for a in range(40):
                dot(x + math.cos(a / 20 * math.pi) * (3 + ring * 22), y + math.sin(a / 20 * math.pi) * (3 + ring * 22), mix(c, _ST_BACK, ring / .45), 1)
        if u >= 0:
            ink = _ST_GOLD if gold else (190, 194, 204)
        else:
            ink = white if on else mix(_ST_GOLD, _ST_BACK, .3) if gold else mix((150, 156, 170), _ST_BACK, one((now - o['hit']) / 5) * .35)
        if slid(o) >= 1:
            g.say(o['col'] + 4, o['row'], o['label'], ink)
        else:
            g.say(floor(x / 2) + 4, floor(y / 4), o['old'], ink)
    tail = '{} {}, {} changed'.format(s['reads'], 'file' if s['reads'] == 1 else 'files', s['edits'])
    if done:
        g.say(0, 28, '✔', (48, 230, 96))
        g.say(2, 28, 'Done', white)
    elif note or not s['at']:
        g.say(0, 28, (note or 'Waiting for your agent')[:26], dim)
    else:
        g.say(0, 28, 'Editing' if s['edit'] else 'Reading', _ST_GOLD if s['edit'] else _ST_ICE)
        g.say(8, 28, s['at']['label'] if 8 + len(s['at']['label']) < 46 - len(tail) else _st_short(s['at']['name']), white)
    g.say(47 - len(tail), 28, tail, dim)
    return g.lines(bg, color)


class stars_read:
    """Follows Claude Code in a folder. It writes down what it does as it goes, and this reads only the names of the files. next() gives the ones it has touched since, as (name, edit), or None if it has not worked there. over is True once it has finished."""

    def __init__(self, cwd=None):
        self.cwd = cwd or os.getcwd()
        self.dir = os.path.join(os.environ.get('CLAUDE_CONFIG_DIR') or os.path.join(os.path.expanduser('~'), '.claude'), 'projects', re.sub(r'[^a-zA-Z0-9]', '-', self.cwd))
        self.file, self.pos, self.rest, self.over = None, 0, b'', False

    def _parse(self, text):
        out = []
        for line in text.split(b'\n'):
            if b'"isSidechain":false' in line:
                if b'"type":"assistant"' in line:
                    self.over = b'"stop_reason":"end_turn"' in line
                elif b'"type":"user"' in line:
                    self.over = False
            if b'"tool_use"' not in line or b'_path"' not in line:
                continue
            try:
                d = json.loads(line.decode('utf-8', 'replace'))
            except ValueError:
                continue
            m = d.get('message') if isinstance(d, dict) else None
            c = m.get('content') if isinstance(m, dict) else None
            for b in c if isinstance(c, list) else ():
                if isinstance(b, dict) and b.get('type') == 'tool_use' and b.get('name') in ('Read', 'Edit', 'MultiEdit', 'Write', 'NotebookEdit') and isinstance(b.get('input'), dict):
                    n = b['input'].get('file_path') or b['input'].get('notebook_path')
                    if isinstance(n, str):
                        try:
                            n = os.path.relpath(n, self.cwd)
                        except ValueError:  # on another drive
                            pass
                        out.append((n, b['name'] != 'Read'))
        return out

    def next(self):
        try:
            p = max((os.path.join(self.dir, f) for f in os.listdir(self.dir) if f.endswith('.jsonl')), key=os.path.getmtime, default=None)
        except OSError:
            p = None
        if not p:
            return None
        size, first = os.path.getsize(p), p != self.file
        if first:
            self.file, self.pos, self.rest = p, max(0, size - (4 << 20)), b''
        if size < self.pos:
            self.pos, self.rest = 0, b''
        if size == self.pos:
            return []
        with open(p, 'rb') as f:
            f.seek(self.pos)
            b = f.read(min(size - self.pos, 8 << 20))
        self.pos += len(b)
        text, cut, rest = (self.rest + b).rpartition(b'\n')
        self.rest = rest
        got = self._parse(text) if cut else []
        return got[-10:] if first else got


def stars_sample():
    """A made-up agent: [(seconds, name, edit)]."""
    names = 'README.md package.json app/page.tsx app/layout.tsx cart/Cart.tsx cart/price.ts *cart/price.ts cart/price.test.ts checkout/Pay.tsx *checkout/Pay.tsx lib/stripe.ts lib/tax.ts *lib/tax.ts cart/price.ts db/orders.ts db/schema.ts *db/orders.ts api/refund.ts *api/refund.ts cart/Cart.tsx *cart/Cart.tsx cart/price.test.ts *cart/price.test.ts'
    return [(-1.45 + i * .385, n.replace('*', ''), n[0] == '*') for i, n in enumerate(names.split())]


def _stars_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('The files your agent opens, as stars. The ones it changes turn gold.\n\n  cli-kit stars            follows Claude Code in this folder. Run it in a second window\n  cli-kit stars --demo     a made-up one\n\nIt reads only the names of the files, from the log Claude Code keeps on this computer. Nothing is sent anywhere. Ctrl-C stops it.')
        return 0
    s, st = stars_start(), dict(was=0, next=1)

    def step(t):
        stars_step(s, min(.1, t - st['was']))
        st['was'] = t
    if '--demo' in args:
        todo = stars_sample()

        def play(t, p, end, ok, bg, color):
            while todo and todo[0][0] + 1.45 <= t:
                stars_touch(s, *todo.pop(0)[1:])
            step(t)
            return stars_lines(s, t > 9.2, bg, color)
        return _sheet_run('stars', [], 30, 47, 0, 11, play)
    feed = stars_read()
    got = feed.next()
    if got is None:
        print('Claude Code has not worked in this folder yet. To see it anyway:  cli-kit stars --demo', file=sys.stderr)
        return 1
    if not sys.stdout.isatty():
        for name, edit in got:
            print('{}  {}'.format('changed' if edit else 'read   ', name))
        return 0
    for v in got:
        stars_touch(s, *v)

    def draw(t, p, end, ok, bg, color):
        if t > st['next']:
            st['next'] = t + .5
            try:
                for v in feed.next() or ():
                    stars_touch(s, *v)
            except OSError:
                pass  # it is being written, so look again
        step(t)
        return stars_lines(s, feed.over and not s['queue'] and t > 1 and (s['move'] is None or s['t'] - s['move'] > .6), bg, color)
    return _sheet_run('stars', [], 30, 47, 0, math.inf, draw)


# crowd: your tests as a crowd in a dark room. When one fails, they all turn and look at it

_CR_SEATS = [(r, (7.75 if r % 2 else 15.6) + c * 15.7, 13 + r * 19.6, .86 + .035 * r) for r in range(5) for c in range(6 if r % 2 else 5)]
_CR_MID = next(i for i, s in enumerate(_CR_SEATS) if s[0] == 2 and abs(s[1] - 47) < 1)
_CR_ORDER = []  # who sits where, in the order they come in. The middle one is for the first test that fails
_CR_STOP = re.compile(r'\s*(?:. )?(?:failing tests:?|Failed Tests\b.*|Summary of all failing tests|failures:|[0-9]+ (?:passing|failing)\b.*|=+ (?:FAILURES|ERRORS|short test summary info) =+)$', re.I)


def crowd_lines(t, tests, end=None, bg=(40, 40, 40), color=True, note=None):
    """Your tests as a crowd: 30 lines, 47 wide. tests is a list of {'name', 'ok', 'at'}, and at is when it came in, in seconds. end is when they were all done."""
    if not _CR_ORDER:
        _CR_ORDER[:] = sorted((i for i in range(len(_CR_SEATS)) if i != _CR_MID), key=lambda i: _el_rnd(i, 77))
    g, b9, t12, full, high = _Sheet(47, 30), math.floor(t * 9), math.floor(t * 12), len(_CR_ORDER), 106
    good, bad = [v for v in tests if v['ok'] and v['at'] <= t], [v for v in tests if not v['ok'] and v['at'] <= t]
    first = bad[0] if bad else None
    since = t - first['at'] if first else -1
    u = t - end if end is not None and t >= end else -1
    party, look, sits = u >= 0 and not bad and bool(good), _CR_SEATS[_CR_MID], {}
    for i, v in enumerate(good[-full:]):
        sits[_CR_ORDER[(len(good) - full + i) % full if len(good) > full else i]] = v
    for i, v in enumerate(bad[1:9]):
        sits[_CR_ORDER[full - 1 - i]] = v
    if first:
        sits[_CR_MID] = first
    elif len(good) > full:
        sits[_CR_MID] = good[0]
    # people in front cover the ones behind them. Each dot is a color and whether it is part of an eye, or None
    grid, hyp = [None] * (94 * high), math.hypot
    for i, (r, sx, sy, sk) in enumerate(_CR_SEATS):
        v = sits.get(i)
        if not v:
            continue
        q, red = t - v['at'], not v['ok']
        k, rise = sk * (1.12 if red else 1), (1 - _gl_ease(_px_one(q / .22))) * 20
        turn = 0 if since < 0 or i == _CR_MID else _gl_ease(_px_one((since - .12 - .22 * _el_rnd(i, 4)) / .16))
        hop = 3.4 * abs(math.sin(u * 7 + _el_rnd(i, 9) * 3)) * _px_one(1.4 - u) if party else 0
        cx, cy, dx, dy = sx + (0 if red else .9 * math.sin(t * 1.1 + i * 2)), sy + rise - hop, look[1] - sx, look[2] - sy
        far = hyp(dx, dy) or 1
        idle, shade, w = math.floor(t * .9 + _el_rnd(i, 3) * 7), 50 + r * 11, 255 if red else 158 + r * 24
        gx, gy = (1 - turn) * (_el_rnd(i, idle) - .5) * 2 + turn * dx / far * 1.55, turn * dy / far * 1.45
        skin, glow = ((168, 8, 26) if red else (shade, shade, shade + 8), 0), ((w, w, w), 1)
        shut = q > .4 and not turn and not red and (t + _el_rnd(i, 6) * 4) % 3.1 < .12
        lean, wide, mid = turn * dx / far * 2.2, 3.1 if red else 2.75, gx * .4
        for y in range(max(0, math.floor(cy - 11)), min(high, math.ceil(cy + 15))):
            j, Y = (_el_rnd(b9, y + i) - .5) * .7, (y - cy) / k
            for x in range(max(0, math.floor(cx - 13)), min(94, math.ceil(cx + 14))):
                X = (x - cx - lean + j) / k
                head = hyp(X / 7.4, Y / 9.2) < 1
                if not head and not (Y > 7 and hyp((x - cx + j) / k / 10.6, (Y - 17) / 9.4) < 1):
                    continue
                c = skin
                if head:
                    ex, ey = X - mid - (3.35 if X - mid > 0 else -3.35), Y + .8 - gy * .3
                    e = hyp(ex, ey)
                    if e < wide + .9:
                        c = glow if (abs(ey) < .7 and e < wide if shut else e < wide and hyp(ex - gx, ey - gy) > 1.25) else None
                    elif party and abs(X) < 4 and 3.6 - X * X * .1 < Y < 5.8 - X * X * .16:
                        c = glow
                    elif red and hyp(X / 2.2, (Y - 5.4) / 1.9) < 1:
                        c = None
                grid[y * 94 + x] = c
    # a character has one color, so an eye keeps its character to itself
    off = [_tc_near((_el_rnd(t12, n) - .5) * 26) if .05 <= since < .3 else 0 for n in range(18)]
    for cy in range(27):
        for cx in range(47):
            d = []
            for y in range(cy * 4, min(high, cy * 4 + 4)):
                for x in (cx * 2, cx * 2 + 1):
                    X = x - off[y // 6]
                    c = grid[y * 94 + X] if 0 <= X < 94 else None
                    if c:
                        d.append((x, y, c))
            eye = any(v[2][1] for v in d)
            for x, y, c in d:
                if not eye or c[1]:
                    g.dot(x, y, c[0])
    if first and .06 < since < .5:
        for a in range(80):
            if a % 8 < 5:
                an, r = a / 80 * math.pi * 2, 12 + since * 90
                g.dot(look[1] + r * math.cos(an), look[2] + r * math.sin(an), _GL_RED, 60)

    def say(y, parts):
        x = 0
        for w, c in parts:
            g.say(x, y, w, c)
            x += len(w)
    for y in (27, 28):
        g.say(0, y, '\u00a0' * 47)
    say(27, [('✔ ' if party and u > .2 else '', _GL_GREEN), ('{} passed'.format(len(good)), _GL_WHITE)] + ([('   ' + note[:34], (150, 150, 150))] if not tests and note else []))
    if first:
        say(28, [('✖ ', _GL_RED), ('{} failed'.format(len(bad)), _GL_RED), ('  ' + first['name'][:33 - len(str(len(bad)))], _GL_WHITE)])
    return [l.replace('\u00a0', ' ') for l in g.lines(bg, color)]


def crowd_read(text):
    """The tests in what a command printed: [{'name', 'ok'}]. It reads jest, vitest, mocha, node, pytest, go, cargo, and TAP."""
    out, files, yes = [], [], 0

    def add(ok, name, to=out):
        name = re.sub(r'\s*[(\[]?[0-9]+(?:\.[0-9]+)?\s?m?s[)\]]?\s*$', '', name or 'a test')
        to.append({'ok': ok, 'name': re.sub(r'\s+', ' ', name).strip() or 'a test'})
    for l in re.split(r'[\r\n]+', re.sub(r'\x1b\[[0-9;?]*[ -/]*[@-~]', '', str(text))):
        l = l.rstrip()
        if _CR_STOP.match(l) or re.match(r'⎯+ Failed Tests', l):
            break
        m = re.match(r'\s*(ok|not ok) [0-9]+(?:\s*-)?\s*(.*)$', l)
        if m:
            if not re.search(r'# (?:SKIP|TODO)', m.group(2), re.I):
                add(m.group(1) == 'ok', re.sub(r'\s*#.*$', '', m.group(2)))
            continue
        m = re.match(r'\s*([✓✔√✕✖✗×])\s+(.+)$', l)
        if m:
            add(m.group(1) in '✓✔√', m.group(2))
            continue
        m = re.match(r'\s*--- (PASS|FAIL): (\S+)', l)
        if m:
            add(m.group(1) == 'PASS', m.group(2))
            continue
        m = re.match(r'test (.+) \.\.\. (ok|FAILED)$', l)
        if m:
            add(m.group(2) == 'ok', m.group(1))
            continue
        m = re.match(r'(\S+::.+?) (PASSED|FAILED|ERROR)\b', l)
        if m:
            add(m.group(2) == 'PASSED', m.group(1).split('::')[-1])
            continue
        m = re.match(r'(\S+\.py) ([.FEsxX]+)(?:\s+\[\s*[0-9]+%\])?$', l)
        if m:
            for c in m.group(2):
                if c in '.FE':
                    add(c == '.', m.group(1))
            continue
        m = re.match(r'\s{2,}([0-9]+)\) (.+)$', l)
        if m and int(m.group(1)) == yes + 1:
            yes += 1
            add(False, m.group(2))
            continue
        m = re.match(r'(PASS|FAIL)\s+(\S+\.\S+)', l)
        if m:
            add(m.group(1) == 'PASS', m.group(2), files)
    return out or files


_CR_SAMPLE = [{'ok': True, 'name': 'a test', 'at': -.5 + 4.7 * (i / 26) ** .8} for i in range(26)] + [{'ok': False, 'name': 'logs in with the wrong password', 'at': 4.7}]


def crowd_sample(t, bg=(40, 40, 40), color=True):
    """A made-up run: 26 pass, and then one does not."""
    return crowd_lines(t, _CR_SAMPLE, None, bg, color)


def _crowd_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('Every test that passes is another face in a dark room. When one fails, they all look at it.\n\n  cli-kit crowd               a made-up run\n  cli-kit crowd npm test      your real tests, from jest, vitest, mocha, node, pytest, go, cargo, or TAP')
        return 0
    if not args:
        return _sheet_run('crowd', [], 30, 47, 0, 7.5, lambda t, p, end, ok, bg, color: crowd_sample(t, bg, color))
    tests, seen, st = [], {}, dict(text=None)

    def draw(t, p, end, ok, bg, color):
        text = seen.get('text', '')
        if text is not st['text']:
            st['text'] = text
            fresh = crowd_read(text)[len(tests):]
            tests.extend(dict(v, at=t + min(i * .03, .6 * i / len(fresh))) for i, v in enumerate(fresh))
        if end is not None and not ok and all(v['ok'] for v in tests):
            tests.append({'ok': False, 'name': 'the command stopped', 'at': t})
        return crowd_lines(t, tests, end, bg, color, 'waiting for the first test')
    return _sheet_run('crowd', args, 30, 47, 2.6, 0, draw, seen=seen)


# git: commit, push, pull, merge, stash, and revert, in the glitch style. Each one runs the real git command

_GT_WOOD = (214, 150, 84)


# each one gives the color of a dot, from the middle: x is -30 to 30, y is -6 to 6. u is seconds since it was done, or -1, and bad is what went wrong
def _gt_commit(t, u, bad):
    # a fist stamps the changes one after another, and each one joins the line
    one, ease, seg, floor = _px_one, _gl_ease, _gl_seg, math.floor
    e = t if u < 0 else t - u
    n, q = floor(e), t % 1 if u < 0 else 0
    slid = ease(one(q / .34)) if u < 0 else 1 - (1 - ease(one(e % 1 / .34))) * (1 - one(u / .08))
    hit = q - .5 if u < 0 else u - .16  # seconds since it landed
    up = 0 if hit < -.14 else ((hit + .14) / .14) ** 2 if hit < 0 else 1 - ease(one((hit - .16) / .26))
    low, hop = -6.4 + 12 * up, -1.7 * math.exp(-hit * 9) * abs(math.cos(hit * 16)) if hit > 0 else 0

    def dot(x, y):
        if low - 3.6 < y < low and abs(x) < 10.4:
            return _GL_RED + (8,)
        if up > .02 and _gl_fist(x / .8, (y - low + 8.2) / .62):
            return _GL_WHITE + (7,)
        at = x / 21 + n - 1 + slid
        k = floor(at + .5)
        X = (at - k) * 21
        Y = y - .4 - (0 if k == n else hop) - (70 * u * u if u >= 0 and k > n else 0)
        done = k < n or (k == n and hit >= 0)
        if abs(X) > 9:
            return _GL_GOLD + (1,) if k + (.5 if X > 0 else -.5) < n and abs(Y) < .6 else None
        if abs(Y) > 5.2:
            return None
        if abs(X) > 7.9 or abs(Y) > 4.1:
            return ((_GL_RED if bad and k == n else _GL_GREEN) if done else _GL_WHITE) + (3,)
        if done and bad and k == n:
            return _GL_RED + (4,) if abs(X) < 3.4 and abs(abs(X) - abs(Y) * 1.6) < .9 else None
        if done:
            return _GL_GREEN + (4,) if min(seg(X, Y, -3.4, .2, -1, 2), seg(X, Y, -1, 2, 3.8, -2)) < 1.05 else None
        if (abs(Y + 1.2) < .55 and -5.4 < X < 4) or (abs(Y - .9) < .55 and -5.4 < X < 5.4 - 5 * _el_rnd(k, 3)):
            return _GL_GRAY + (2,)
        return None
    return dot


def _gt_push(t, u, bad):
    # two hands shove a block off the edge
    one, sin, floor = _px_one, math.sin, math.floor
    heave = sin(t * 7) if u < 0 else 0
    bx = -4 + 11 * (1 - math.exp(-t / 3)) + 1.2 * heave if u < 0 else 7 + 12 * _gl_ease(one(u / .16))
    v = 0 if u < .14 else u - .14
    by, tip, hx = 60 * v * v, v * 7, min(bx, 13) - 6.2
    ct, st, sink = math.cos(tip), sin(tip), u - .3 if u > .3 else -1

    def dot(x, y):
        X0, Y0 = x - bx - v * 14, y - .1 - by
        X, Y = X0 * ct + Y0 * st, Y0 * ct - X0 * st
        if abs(X) < 5.6 and abs(Y) < 4.2:
            return _GL_CYAN + (3,) if abs(X) > 4.4 or abs(Y) > 3.1 or abs(abs(X) - abs(Y) * 1.3) < .8 else None
        for ay, s in ((-2.2, 1), (2.2, -1)):
            e = hx - 1 + (0 if s > 0 else -1.4 * abs(heave))
            if e - 2.6 < x < e and abs(y - ay) < 2:
                return _GL_WHITE + (4,)
            if x <= e - 2.6 and abs(y - ay - .4 * sin(x * .3 + t * 20) * (.5 if u < 0 else 0)) < 1.05:
                return (_GL_RED if x < e - 13 else _GL_WHITE) + (3,)
        if y > 4.4 and x < 15:
            return _GL_GRAY + (1,) if y < 5.4 or (x + floor(y) * 2) % 5 < 2 else None
        if 0 < sink < .5 and y > 6 - 9 * sin(one(sink / .5) * math.pi) * (1 - abs(x - 23) / 9) and abs(abs(x - 23) - sink * 34 * .22) < 1.4:
            return _GL_GOLD + (2,)
        return _GL_GRAY + (1,) if u < 0 and bx - 5 < x < bx + 9 and abs(y - 3.9) < .5 and _el_rnd(floor(t * 14), floor(x)) < .25 else None
    return dot


def _gt_pull(t, u, bad):
    # a rope drags a crate in from the dark
    one, ease, sin, floor, pi = _px_one, _gl_ease, math.sin, math.floor, math.pi
    tug = t % .8 / .8
    if u < 0:
        cx = 24 - 14 * (1 - math.exp(-t / 3.4)) - 2.4 * ease(one(tug / .35)) + 2.4 * ease(one((tug - .5) / .5))
    else:
        cx = 24 - 14 * (1 - math.exp(-(t - u) / 3.4)) - 14 * ease(one(u / .24))
    hx, tight, T = -22 + (2 * sin(tug * pi * 2) if u < 0 else 0), .5 + .5 * math.cos(tug * pi * 2) if u < 0 else one(u * 5) * 2.4, floor(t * 12)

    def dot(x, y):
        if _gl_fist((x - hx) / .8, (y + .4) / .8):
            return _GL_WHITE + (4,)
        if cx - 7.4 < x < cx + 7.4 and -5.2 < y < 4.6:
            a, b = x - cx, y + .3
            return _GT_WOOD + (3,) if abs(a) > 6 or abs(b) > 3.6 or abs(a * .62 - b) < .9 or abs(a * .62 + b) < .9 else None
        if hx + 5 < x < cx - 7:
            if u >= .2:
                if 0 < y < 4.6:
                    return _GL_GOLD + (2,) if abs(y - 3.4 - .7 * sin(x * 1.1)) < .8 else None
            else:
                k = (x - hx - 5) / max(1, cx - hx - 12)
                if abs(y + .4 - 3.2 * tight * sin(k * pi) * .8) < 1.05:
                    return None if floor(x + y * 1.4 - hx) % 4 == 0 else _GL_GOLD + (2,)
        if 4.6 < y < 5.7:
            return _GL_GRAY + (1,)
        return _GL_GRAY + (0,) if u < 0 and x > 14 and _el_rnd(floor(x) + T * 3, floor(y)) < (x - 14) / 60 else None
    return dot


def _gt_merge(t, u, bad):
    # two halves of a face slam together. If there is a conflict, they do not line up
    one, hyp, floor = _px_one, math.hypot, math.floor
    q = t % 1.15 / 1.15
    if u < 0:
        gap = 1.6 + 15 * (_gl_ease(q / .55) if q < .55 else 1 - ((q - .55) / .17) ** 2 if q < .72 else 0)
    else:
        gap = 12 * (1 - (u / .09) ** 2) if u < .09 else 1.4 if bad else 0
    off = 2.1 if bad else .9 * (1 - one(gap / 8)) if u < 0 else 0
    hit, happy = (q - .72) * 1.15 if u < 0 else u - .09, u >= .2 and not bad

    def dot(x, y):
        side = -1 if x < 0 else 1
        X, Y = x - side * gap, y + side * off
        if 0 <= hit < .3 and abs(x) < 4 + hit * 30 and abs(abs(y) - 2 - hit * 14) < 1.1 and abs(x) > hit * 18 and floor(x) % 3:
            return _GL_GOLD + (5,)
        if X * side < 0 or hyp(X / 13, Y / 5.7) > 1:
            return None
        ink = _GL_WHITE if side < 0 else _GL_RED if bad and u >= 0 else _GL_CYAN
        if hyp((abs(X) - 5.2) / 2.5, (Y + 1.3) / 1.4) < 1:  # the eyes shut when it is happy
            return ink + (3,) if (abs(Y + 1.7) < .55 if happy else hyp(abs(X) - 5.2, Y + 1.3) < .8) else None
        if abs(X) < 7 and abs(Y - (3.4 - (X / 7) ** 2 * 1.9 if happy else 2.7)) < .95:
            return ink + (2,) if not happy and floor(X + 30) % 3 == 0 else None
        return ink + (2,)
    return dot


def _gt_stash(t, u, bad):
    # everything goes under the rug
    one, ease, sin, floor, rnd = _px_one, _gl_ease, math.sin, math.floor, _el_rnd
    q, T = t % 1.05 / 1.05, floor(t / 1.05)
    stroke = ease(q / .55) if q < .55 else 1 - ease((q - .55) / .45)
    bx, full = -25 + 21 * stroke if u < 0 else -4 - 20 * ease(one((u - .1) / .3)), 1 - math.exp(-t / 2.6) if u < 0 else 1
    lift = 2.4 * (sin(one(q / .62) * math.pi) if q < .62 else 0) if u < 0 else 2.4 * (1 - one(u / .12))
    lump = 2 + 4.4 * full * (1 if u < 0 else 1 - .15 * sin(one(u / .3) * math.pi))
    bits = []
    for i in range(6 if u < 0 else 0):
        home = -19 + i * 3.4 + 2 * rnd(i, T)
        gx = max(home, bx + 4.6 + i * .7) if q < .55 else home
        if gx < 6 and not (q > .55 and home < bx + 3):
            bits.append((gx, 4.4 - (2.2 * rnd(i, T + 9) if gx > home else 0), (_GL_CYAN, _GL_WHITE, _GL_RED)[i % 3]))

    def dot(x, y):
        top = 4.2 - lump * math.exp(-(((x - 15) / 6.5) ** 2)) - lift * one((8 - x) / 8)
        if 1 < x < 28 and top < y < top + 2.3:
            return (_GL_GOLD if floor(x) % 6 < 2 else _GL_RED) + (3,)
        if 28 <= x < 30 and 3.8 < y < 6 and floor(y * 2) % 2:
            return _GL_GOLD + (2,)
        if 1 < x < 28 and top + 2.3 <= y < 5.6 and rnd(floor(x), floor(y)) < .5:
            return _GL_GRAY + (1,)
        X = x - bx
        if .8 < y < 5.4 and abs(X) < 1.6 + (y - .8) * .75:
            return _GL_RED + (5,) if y < 2.2 else _GL_GOLD + (5,) if floor(X + 40) % 2 else None
        if _gl_seg(x, y, bx, .6, bx - 5, -6) < .95:
            return _GT_WOOD + (5,)
        for gx, gy, ink in bits:
            if math.hypot(x - gx, y - gy) < 1.15:
                return ink + (4,)
        return _GL_GRAY + (0,) if y > 5 else None
    return dot


_GT_CUT = ((-5, -4.4), (0, -5), (5, -4.2), (-3.4, -1.6), (3.2, -2), (0, .6), (0, 3), (-3.6, 5.2), (3.6, 5.2))


def _gt_revert(t, u, bad):
    # a smashed glass flies back together
    one, sin, hyp, rnd = _px_one, math.sin, math.hypot, _el_rnd
    e = .4 + .24 * sin(t * 2.2) if u < 0 else .4 * (1 - _gl_ease(u / .24)) if u < .24 else 0
    bits = []
    for i, (a, b) in enumerate(_GT_CUT):
        s, r = e * (1.4 + rnd(i, 3)), e * (rnd(i, 5) - .5) * 5
        bits.append((a * 2.7 * s, (b + 1.4) * .5 * s - e * 1.2 * (rnd(i, 8) - .3), math.cos(r), sin(r), a, b))

    def wide(Y):
        return 8.4 * math.sqrt(one(1 - ((Y + 5.6) / 6.8) ** 2)) + .5 if Y < 1 else .95 if Y < 4.2 else 5.4

    def near(x, y):
        return min(range(9), key=lambda i: hyp(x - _GT_CUT[i][0], (y - _GT_CUT[i][1]) * 1.2))

    def dot(x, y):
        for i, (bx, by, c, s, a, b) in enumerate(bits):
            X0, Y0 = x - bx - a, y - by - b
            X, Y = X0 * c + Y0 * s + a, Y0 * c - X0 * s + b
            if Y < -5.8 or Y > 5.8 or abs(X) > wide(Y) or (e > 0 and near(X, Y) != i):
                continue
            if Y < .4 and abs(X) < wide(Y) - 1.5:
                if Y > -3 + .4 * sin(X + t * 6):
                    return _GL_RED + (3,)
                if e == 0:
                    return None
                if Y > -4:
                    continue
            return _GL_WHITE + (4,)
        if .24 <= u < .6 and abs(hyp(x / 1.6, y) - 6 - (u - .24) * 40) < 1.2 and abs(sin(math.atan2(y * 1.6, x) * 6)) > .5:
            return _GL_GOLD + (2,)
        if e > .1:
            for i in range(12):
                if hyp(x - (rnd(i, 1) - .5) * 62 * e, y - (rnd(i, 2) - .5) * 13 * e) < .75:
                    return _GL_CYAN + (1,)
        return None
    return dot


_GT_KINDS = {'commit': (_gt_commit, 'Committing', 'Committed'), 'push': (_gt_push, 'Pushing', 'Pushed'), 'pull': (_gt_pull, 'Pulling', 'Pulled'), 'merge': (_gt_merge, 'Merging', 'Merged'), 'stash': (_gt_stash, 'Stashing', 'Stashed'), 'revert': (_gt_revert, 'Reverting', 'Reverted')}
GITS = list(_GT_KINDS)


def _gt_put(s, row, oy, kind, t, end=None, bad=False, text=None, said=None):
    draw, busy, done = _GT_KINDS[kind]
    u, i = t - end if end is not None and t >= end else -1, GITS.index(kind)
    _gl_paint(s, row, oy, draw(t, u, bad), t, i + 38, u < .1 if u >= 0 else (math.floor(t * 12) + i * 5 + 31) % 23 < 2)
    if u >= _GL_DONE:
        s.say(_GL_AT, row + 1, '✖' if bad else '✔', _GL_RED if bad else _GL_GREEN)
        s.say(_GL_AT + 2, row + 1, bad or said or done, _GL_WHITE)
    else:
        s.say(_GL_AT, row + 1, text or busy, _GL_WHITE)


def git_lines(kind, t, end=None, bad=False, text=None, said=None, bg=(40, 40, 40), color=True):
    """One of six git commands, t seconds in: three lines, 47 wide. kind is one of GITS, end is when it was done, and bad is what went wrong."""
    s = _Sheet(47, 3)
    _gt_put(s, 0, 0, kind, t, end, bad, text, said)
    return s.lines(bg, color)


def git_all(t, bg=(40, 40, 40), color=True, tall=True):
    """All six, one under the other, each with its name on top."""
    s = _Sheet(47, 30 if tall else 23)
    for i, k in enumerate(GITS):
        if tall:
            s.say(0, i * 5, k, _GL_WHITE)
        _gt_put(s, i * 5 + 1 if tall else i * 4, 1 if tall else 0, k, t, _GL_FULL)
    return s.lines(bg, color)


def _git_main(args):
    if args[:1] and args[0] in ('--help', '-h'):
        print('Git, six ways: {}. Each one runs the real git command.\n\n  cli-kit git                           all six, without touching anything\n  cli-kit git commit -m "fix login"     runs git commit -m "fix login"\n  cli-kit git push                      runs git push'.format(', '.join(GITS)))
        return 0
    if not args:
        tall = _tc_size()[1] > 30
        return _sheet_run('git', [], 30 if tall else 23, 47, 0, 8, lambda t, p, end, ok, bg, color: git_all(t, bg, color, tall))
    kind, seen = args[0], {}
    if kind not in _GT_KINDS:
        print('There is no "{}" here. Try one of these: {}'.format(kind, ', '.join(GITS)), file=sys.stderr)
        return 1
    # a commit without a message opens your editor, and that needs the whole window
    if kind == 'commit' and not any(re.match(r'-[a-zA-Z]*[mFC]|--(message|file|reuse-message|no-edit|fixup|dry-run|help)', a) for a in args):
        try:
            code = subprocess.call(['git'] + args)
        except OSError:
            print('cli-kit git could not find git.', file=sys.stderr)
            return 127
        return 1 if code < 0 else code

    def draw(t, p, end, ok, bg, color):
        bad = False
        if end is not None and not ok:
            last = (seen.get('text') or '').strip().split('\n')[-1]
            bad = 'Conflict' if kind == 'merge' and 'conflict' in last.lower() else 'Did not work'
        return git_lines(kind, t, end, bad, None, None, bg, color)
    return _sheet_run('git', ['git'] + args, 3, 47, 1.7, 0, draw, seen=seen)


# elevator: opens on the wrong floor until your command is done

_EL_LAP, _EL_GO, _EL_OVER, _EL_WHITE, _EL_RED, _EL_GOLD, _EL_INK = 2.2, 1.64, 5.9, (255, 255, 255), (255, 34, 46), (255, 214, 40), (14, 12, 18)
_EL_LIT = ((255, 130, 40), (60, 190, 220), (80, 170, 230))


def _el_rnd(a, b=0):
    h = (a * 374761393 + b * 668265263) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return (h ^ (h >> 16)) / 4294967296


# what is behind the doors. x is 0 to 33, y is 0 to 32, and q is seconds since they started to open
def _el_fire(x, y, q, t):
    sin = math.sin
    h = 13 + 7 * sin(x * .42 + t * 3.1) * sin(x * .19 - t * 2.3) + 5 * sin(x * .95 - t * 7) + 3 * sin(x * 1.7 + t * 11)
    v = (y - (28 - h * 1.35)) / 20
    for i in range(9):
        a = t * .9 + i / 9
        k = math.floor(a)
        m = a - k
        if math.hypot(x - _el_rnd(k, i) * 33 - 2 * sin(m * 9), y - 26 + m * 30) < .7:
            return _EL_GOLD
    if v < 0:
        return (120, 8, 20) if v > -.18 else (34, 4, 12)
    return _EL_RED if v < .2 else (255, 122, 20) if v < .48 else _EL_GOLD if v < .8 else (255, 250, 220)


def _el_sea(x, y, q, t):
    sin, hyp, dark = math.sin, math.hypot, (16, 44, 70)
    fx, fy = 3 + q * 8.5, 13 + sin(t * 3)
    dx, dy = x - fx, y - fy
    glow = hyp(x - (fx + 13 + sin(t * 4)), y - (fy - 8 + sin(t * 5)))
    if glow < 1.6:
        return 255, 255, 230
    if -1 < dx < 13 and abs(dy + 8 - .02 * (dx - 13) ** 2) < .6 and dy < -3:
        return 20, 60, 90
    if hyp(dx - 3.5, dy + 3.2) < 1.9:
        return _EL_INK if hyp(dx - 4.1, dy + 3.2) < .9 else _EL_WHITE
    if hyp(dx / 10.5, dy / 7.6) < 1:
        if dx > 2 and abs(dy - 1.5) < (dx - 2) * .52:
            return _EL_WHITE if abs(dy - 1.5) - (dx - 2) * .52 > -2.4 + 2.2 * abs(((x - fx) % 2.4) / 1.2 - 1) else (150, 10, 34)
        return dark
    if -14 < dx < -7 and abs(dy) < (-dx - 7) * .8:
        return dark
    for i in range(6):
        m = (t * .5 + i / 6) % 1
        if abs(hyp(x - 3 - i * 5.5 - sin(m * 12), y - 33 + m * 36) - 1.1) < .5:
            return 150, 226, 255
    deep = _px_mix((10, 120, 170), (4, 24, 62), _px_one(math.floor(y / 5) / 6))
    return _px_mix((190, 240, 200), deep, math.floor(glow) / 7) if glow < 7 else deep


def _el_desk(x, y, q, t):
    y += 2.5
    hyp, far, turned = math.hypot, abs(x - 16.5), q > .8
    if turned and hyp((x - 16.5) / 4.6, (y - 13.5) / 5.6) < 1:
        if (abs(far - 1.9) < 1.05 and abs(y - 13) < 1.4) or (far < 1.6 and abs(y - 17) < .6):
            return _EL_INK
        return 240, 236, 224
    if hyp((x - 16.5) / 6, (y - 13) / 7) < 1:
        return (120, 10, 22) if not turned and far < .6 else (226, 30, 44)
    if y > 17 and hyp((x - 16.5) / 10.5, (y - 30) / 12.5) < 1:
        return 196, 22, 36
    if 24 < y < 26:
        return 92, 70, 60
    if y >= 26:
        return 20, 18, 30
    if 4 < x < 29 and 4 < y < 21:
        if x < 5 or x > 28 or y < 5 or y > 20:
            return 60, 64, 80
        return (70, 220, 255) if math.floor(y + t * 7) % 2 == 0 and x < 7 + _el_rnd(math.floor((y + t * 7) / 2)) * 20 else (16, 46, 78)
    return 26, 24, 44


def _el_home(x, y, q, t):
    sin, hyp = math.sin, math.hypot
    r, hill = hyp(x - 16.5, y - 13), 22 + 2.4 * sin(x * .24 + .6)
    if y > hill + 4 + sin(x * .5) * .8:
        return 38, 150, 74
    if y > hill:
        return 74, 196, 96
    if r < 5.6:
        return 255, 236, 130
    if r < 9.5 and abs(sin(math.atan2(y - 13, x - 16.5) * 5 + t * .7)) > .72:
        return 255, 220, 90
    for cx, cy in ((5 + q * .8, 7), (27 + q * .8, 5)):
        if hyp((x - cx) / 4.4, (y - cy) / 1.7) < 1 or hyp((x - cx - 1) / 2, (y - cy + 1.3) / 1.7) < 1:
            return _EL_WHITE
    return 96, 190, 255


_EL_FLOORS = ((9, _el_fire), (3, _el_sea), (5, _el_desk))


def elevator_lines(t, end=None, note='Working', said='Done', bg=(40, 40, 40), color=True):
    """An elevator, t seconds in: 21 lines, 43 wide. end is when the command was done, and the doors that open after that are the right ones."""
    s, one, mix, floor, hyp = _Sheet(43, 21), _px_one, _px_mix, math.floor, math.hypot
    last = float('inf') if end is None else math.ceil((end + _EL_LAP - _EL_GO) / _EL_LAP)  # if it is not moving yet, the next stop is yours
    home = last * _EL_LAP
    there, tick = t >= home, floor(t * 12)
    n = 0 if there else floor(t / _EL_LAP)
    q, (name, scene) = t - home if there else t - n * _EL_LAP, (1, _el_home) if there else _EL_FLOORS[n % 3]
    v = one((q - .08) / .36) - 1
    wide = max(0, one(1 + 2.2 * v ** 3 + 1.2 * v ** 2)) * (1 if there else 1 - _px_ease(one((q - 1.4) / .24)))
    going, half, mid = not there and q > _EL_GO, 16.5, 21.5
    after = 1 if n + 1 >= last else _EL_FLOORS[(n + 1) % 3][0]
    up = after > name
    shake = _tc_near(math.sin(t * 60) * .8) if going else 0
    torn, lit = not there and ((wide > 0 and q < .24) or name == 5 and .75 < q < .9), (255, 236, 170) if there else _EL_LIT[n % 3]

    def dot(x, y):
        x += shake
        # you, from behind, waiting
        head, body = hyp((x - mid) / 4.3, (y - 28.5 - .25 * math.sin(t * 2.4)) / 4.6), hyp((x - mid) / 9.6, (y - 40) / 8.6) if y > 30 else 9
        if min(head, body) < 1:
            return mix((150, 14, 28) if head < 1 else (112, 10, 22), lit, .75 if one((min(head, body) - .72) / .2) * wide > .5 else 0)
        if 5 < x < 38 and y > 6:
            d = abs(x - mid)
            e = d - wide * half
            if e < 0:
                off = _tc_near((_el_rnd(tick, floor(y / 3)) - .5) * 12) if torn else 0
                k = scene(one((x - 5 - off) / 33) * 33, y - 6, q, t)
                return mix(k, _EL_RED, .6) if torn and _el_rnd(tick, floor(y / 3) + 60) < .3 else k
            c = (206, 210, 220) if e < 1 else mix((150, 154, 166), (92, 96, 108), floor(one(e / half) * 5) / 5)
            return mix(c, _EL_WHITE, .12) if floor(x) % 7 == 3 else c
        if 3.4 < x < 39.6 and y > 4.4:
            return 34, 34, 40
        if 16 < x < 27 and .9 < y < 4.1:
            return _EL_INK
        c = (58, 58, 66) if floor(y) % 9 == 8 else (70, 70, 80)
        if 40 < x < 42 and 20 < y < 25:
            return c if 22 < y < 23 else _EL_GOLD if going and (y < 22) == up else (120, 120, 130)
        return mix(c, lit, wide * one(1 - abs(x - mid) / 40) * .22)
    s.box(0, 0, 43, 38, dot)
    # it counts the floors on the way
    ink = (48, 209, 88) if there else _EL_RED
    s.say(21, 1, str(_tc_near(name + (after - name) * one((q - _EL_GO) / (_EL_LAP - _EL_GO))) if going else name), ink)
    if going or there:
        s.say(19, 1, '✔' if there else '▲' if up else '▼', ink)
    here = there and q > .3
    if here:
        s.say(0, 20, '✔', (48, 209, 88))
    s.say(2 if here else 0, 20, said if here else note, _EL_WHITE)
    word = 'Your floor' if here else 'Wrong floor' if wide > .3 and not there else ''
    s.say(43 - len(word), 20, word, _EL_WHITE if here else _EL_RED)
    return s.lines(bg, color)


def _elevator_main(args):
    if args[:1] in (['--help'], ['-h']):
        print('An elevator that opens on the wrong floor until your command is done.\n\n  cli-kit elevator npm install      runs it\n  cli-kit elevator                  a sample')
        return 0
    if not args:
        return _sheet_run('elevator', [], 21, 43, 0, 8.6, lambda t, p, end, ok, bg, color: elevator_lines(t, _EL_OVER, 'Installing', 'Installed', bg, color))
    return _sheet_run('elevator', args, 21, 43, _EL_LAP * 2 + .3, None, lambda t, p, end, ok, bg, color: elevator_lines(t, end if ok else None, ' '.join(args)[:28], 'Done', bg, color), False)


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
    if args[:1] in (['charts'], ['chart']):
        return _charts(args[1:])
    if args[:1] == ['push']:
        return _push(args[1:])
    if args[:1] == ['monitor']:
        return _monitor(args[1:])
    if args[:1] in (['christmas'], ['xmas']):
        if args[1:2] and not args[1].startswith('-'):
            return _xmas(args[1:])
        return _christmas(args[1:])
    if args[:1] == ['pick']:
        return _pick(args[1:])
    if args[:1] == ['steps']:
        return _steps(args[1:])
    if args[:1] == ['ask']:
        return _ask(args[1:])
    if args[:1] == ['make']:
        return _make(args[1:])
    if args[:1] == ['agents']:
        return _agents(args[1:])
    if args[:1] == ['receipt']:
        return _receipt(args[1:])
    if args[:1] == ['think']:
        return _think(args[1:])
    if args[:1] in (['waterfall'], ['falls']):
        return _waterfall(args[1:])
    if args[:1] == ['board']:
        return _board(args[1:])
    if args[:1] == ['parallel']:
        return _parallel(args[1:])
    if args[:1] in (['aquarium'], ['fish']):
        return _aquarium(args[1:])
    if args[:1] == ['play']:
        return _play(args[1:])
    if args[:1] == ['breakout']:
        return _breakout(args[1:])
    if args[:1] == ['snake']:
        return _snake(args[1:])
    if args[:1] == ['controls']:
        return _controls(args[1:])
    if args[:1] == ['loaders']:
        return _loaders(args[1:])
    if args[:1] == ['live']:
        return _live_watch(args[1:])
    if args[:1] == ['lamp']:
        return _lamp_main(args[1:])
    if args[:1] == ['toast']:
        return _toast_main(args[1:])
    if args[:1] == ['unzip']:
        return _unzip_main(args[1:])
    if args[:1] == ['upload']:
        return _upload_main(args[1:])
    if args[:1] == ['galaxy']:
        return _galaxy_main(args[1:])
    if args[:1] == ['git']:
        return _git_main(args[1:])
    if args[:1] == ['xray']:
        return _xray_main(args[1:])
    if args[:1] == ['stars']:
        return _stars_main(args[1:])
    if args[:1] == ['crowd']:
        return _crowd_main(args[1:])
    if args[:1] == ['running']:
        return _running_main(args[1:])
    if args[:1] == ['where']:
        return _where_main(args[1:])
    if args[:1] == ['limits']:
        return _limits_main(args[1:])
    if args[:1] == ['press']:
        return _press_main(args[1:])
    if args[:1] == ['working']:
        return _working_main(args[1:])
    if args[:1] == ['bones']:
        return _bones_main(args[1:])
    if args[:1] == ['safari']:
        return _safari_main(args[1:])
    if args[:1] == ['critters']:
        return _critters_main(args[1:])
    if args[:1] == ['animals']:
        return _animals_main(args[1:])
    if args[:1] == ['glitch']:
        return _glitch_main(args[1:])
    if args[:1] == ['elevator']:
        return _elevator_main(args[1:])
    if args[:1] == ['action']:
        return _action_main(args[1:])
    if args[:1] == ['chrome']:
        return _chrome_main(args[1:])
    if args[:1] == ['download']:
        return _download_main(args[1:])
    if args[:1] == ['space']:
        return _space_main(args[1:])
    if args[:1] == ['planets']:
        return _planets_main(args[1:])
    if args[:1] == ['illusion']:
        return _illusion_main(args[1:])
    if args[:1] == ['win']:
        return _win_main(args[1:])
    if args[:1] == ['bubbles']:
        return _bubbles_main(args[1:])
    if args[:1] == ['fail']:
        return _fail_main(args[1:])
    if args[:1] == ['pair']:
        return _pair(args[1:])
    if args[:1] == ['toss']:
        return _toss(args[1:])
    if args[:1] == ['sunset']:
        return _sunset(args[1:])
    if args[:1] == ['globe']:
        return _globe(args[1:])
    if args[:1] == ['snow']:
        return _snow(args[1:])
    if args[:1] == ['cursor']:
        return _cursor(args[1:])
    if args[:1] == ['trail']:
        return _trail(args[1:])
    if args[:1] == ['heat']:
        return _heat(args[1:])
    if args[:1] == ['typo']:
        return _typo(args[1:])
    if args[:1] == ['burn']:
        return _burn(args[1:])
    if args[:1] == ['statusline']:
        return _statusline(args[1:])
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
    if not args or args[0] in ('bars', 'spinners', 'tqdm', 'toys', 'zoo', 'blood'):
        _watch(list(SPINNERS if args[:1] == ['spinners'] else TQDM if args[:1] == ['tqdm'] else TOYS if args[:1] == ['toys'] else ZOO if args[:1] == ['zoo'] else BLOOD if args[:1] == ['blood'] else BARS))
        return 0
    if args[0] not in _ALL and args[0] not in SPINNERS and args[0] not in TOYS:
        print('Nothing called "{}".\nLoading states: {}\nAnimals: {}\nTwo lines tall: {}\nSpinners: {}'.format(args[0], ', '.join(n for n in _ALL if n not in ZOO and n not in BLOOD), ', '.join(ZOO), ', '.join(TOYS), ', '.join(SPINNERS)))
        return 1
    _watch([args[0]])
    return 0


if __name__ == '__main__':
    sys.exit(main())
