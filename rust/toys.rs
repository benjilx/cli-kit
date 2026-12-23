// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Ten loading states that are two lines tall, drawn in braille dots: eight for the holidays and two desk toys.
// Every toy sets dots on a strip 44 dots wide and 8 tall (22 characters by 2).
// A dot is bright, dim, red, yellow, green, or blue. A character has one color, as in a real terminal.
use std::f64::consts::PI;

/// The ten two-line loading states.
pub const TOYS: [&str; 10] = ["jinglebells", "sleigh", "toytrain", "trees", "candycane", "snowfall", "slinky", "reindeer", "fidget", "presents"];

const TAU: f64 = PI * 2.0;
const BRIGHT: usize = 0;
const DIM: usize = 1;
const RED: usize = 2;
#[allow(dead_code)]
const YELLOW: usize = 3;
#[allow(dead_code)]
const GREEN: usize = 4;
const BLUE: usize = 5;
const BIT: [[u8; 4]; 2] = [[1, 2, 4, 64], [8, 16, 32, 128]];
const FIVE: [f64; 5] = [6.0, 14.0, 22.0, 30.0, 38.0];
const DEER: [&str; 6] = [".....#.#.", "......#..", "......##.", "#.....#..", ".######..", ".######.."];
const LEGS: [[&str; 2]; 3] = [[".#....#..", ".#....#.."], [".#....#..", "#......#."], [".#....#..", "..#..#..."]];
const SLEIGH: [&str; 8] = ["##...........", ".##..........", ".##.......##.", ".###.....##..", ".##########..", "..########...", "...#....#...#", ".###########."];
// a toy train, 37 dots long: three cars and the engine
const TRAIN: [&str; 7] = ["...........................####....#.", "...........................####....#.", "...........................####....#.", "#######..#######..#######..####.#####", "#######..#######..#######..##########", "#####################################", "##...##..##...##..##...##...##.##.##."];
// the candy cane, one character at a time from the straight end to the tip of the hook: (where, which dots)
const CANE: [(usize, u8); 25] = [(23, 246), (24, 246), (25, 246), (26, 246), (27, 246), (28, 246), (29, 246), (30, 246), (31, 246), (32, 246), (33, 246), (34, 246), (35, 246), (36, 246), (37, 246), (38, 246), (39, 246), (40, 246), (41, 246), (42, 126), (43, 15), (21, 198), (20, 183), (19, 126), (18, 240)];

fn rnd(x: f64) -> i64 {
    (x + 0.5).floor() as i64
}
fn clamp(x: f64) -> f64 {
    x.max(0.0).min(1.0)
}
fn ease(x: f64) -> f64 {
    let x = clamp(x);
    x * x * (3.0 - 2.0 * x)
}

struct Strip {
    b: [[u8; 44]; 6],
}

impl Strip {
    fn set(&mut self, l: usize, x: f64, y: f64) {
        let (x, y) = (rnd(x), rnd(y));
        if x >= 0 && y >= 0 && x < 44 && y < 8 {
            self.b[l][((y >> 2) * 22 + (x >> 1)) as usize] |= BIT[(x & 1) as usize][(y & 3) as usize];
        }
    }
    fn line(&mut self, l: usize, x0: f64, y0: f64, x1: f64, y1: f64) {
        let n = (x1 - x0).abs().max((y1 - y0).abs()).ceil().max(1.0) as i64;
        for i in 0..=n {
            self.set(l, x0 + (x1 - x0) * i as f64 / n as f64, y0 + (y1 - y0) * i as f64 / n as f64);
        }
    }
    fn fill(&mut self, l: usize, cx: f64, cy: f64, r: f64) {
        for y in (cy - r).floor() as i64..=(cy + r).ceil() as i64 {
            for x in (cx - r).floor() as i64..=(cx + r).ceil() as i64 {
                let (dx, dy) = (x as f64 - cx, y as f64 - cy);
                if dx * dx + dy * dy <= r * r + 0.3 {
                    self.set(l, x as f64, y as f64);
                }
            }
        }
    }
    fn art(&mut self, l: usize, x: i64, rows: &[&str]) {
        for (y, s) in rows.iter().enumerate() {
            for (i, ch) in s.chars().enumerate() {
                if ch == '#' {
                    self.set(l, (x + i as i64) as f64, y as f64);
                }
            }
        }
    }
}

// p = 0 to 1, f = a tick that goes up 30 times a second, h = 0 to 1 after it reaches 100%
fn draw(c: &mut Strip, name: &str, p: f64, f: i64, h: f64) -> bool {
    let t = f as f64 / 30.0;
    match name {
        // five bells on strings, and the end ones swing
        "jinglebells" => {
            let th = 0.7 * (1.0 - ease(h)) * (t * TAU / 1.2).sin();
            c.line(DIM, 10.0, 0.0, 34.0, 0.0);
            for (i, x) in [14.0, 18.0, 22.0, 26.0, 30.0].into_iter().enumerate() {
                let a = if (i == 0 && th < 0.0) || (i == 4 && th > 0.0) { th } else { 0.0 };
                let (bx, by) = (x + 5.5 * a.sin(), 5.5 * a.cos());
                c.line(DIM, x, 1.0, bx, by - 2.0);
                c.fill(BRIGHT, bx, by, 1.5);
            }
        }
        // three cars and an engine pull in, with smoke over the cars
        "toytrain" => {
            let x = rnd(-27.0 + 34.0 * p);
            for i in (0..44).step_by(2) {
                if i < x - 1 || i > x + 37 {
                    c.set(DIM, i as f64, 7.0);
                }
            }
            c.art(BRIGHT, x, &TRAIN);
            for k in 0..3 {
                let px = x + 24 - 7 * k - f.div_euclid(5) % 7;
                if k as f64 >= 3.0 * h && px >= 0 {
                    c.set(BRIGHT, px as f64, 0.0);
                    if k < 2 {
                        c.set(BRIGHT, (px + 1) as f64, 0.0);
                    }
                }
            }
        }
        // five fidget spinners that slow to a stop
        "fidget" => {
            let a0 = -PI / 2.0 - 40.5 + if p < 1.0 { 81.0 * (p - p * p / 2.0) } else { 40.5 };
            for (i, cx) in FIVE.into_iter().enumerate() {
                for k in 0..3 {
                    let a = if i % 2 == 1 { -1.0 } else { 1.0 } * a0 + k as f64 * TAU / 3.0;
                    c.fill(BRIGHT, cx + 2.9 * a.cos(), 3.5 + 2.9 * a.sin(), 0.8);
                }
                c.set(BRIGHT, cx, 3.0);
                c.set(BRIGHT, cx, 4.0);
            }
        }
        // flakes fall, and the snow on the ground builds up from the left
        "snowfall" => {
            let w = rnd(p * 44.0);
            let top = |x: i64| 8 - rnd(3.6 + 1.3 * (x as f64 * 0.45).sin() + 0.5 * (x as f64 * 1.3 + 1.0).sin()).min(w - x);
            for x in 0..w {
                for y in top(x)..8 {
                    c.set(BRIGHT, x as f64, y as f64);
                }
            }
            for i in 0..16i64 {
                let x = (i * 7 + 3) % 44 + rnd((t * 1.3 + i as f64).sin());
                let y = ((t * (3 + i % 3) as f64 + i as f64 * 2.7) % 10.0).floor() as i64 - 1;
                if (y as f64) < 9.0 * h - 1.0 || x < 0 || x > 43 || (x < w && y >= top(x) - 1) {
                    continue;
                }
                c.set(BRIGHT, x as f64, y as f64);
            }
        }
        // a wave runs down the coil until it settles
        "slinky" => {
            let r = 1.0 - ease(h);
            for i in 0..=600 {
                let s = i as f64 / 600.0;
                c.set(BRIGHT, 1.5 + s * 41.0 + 2.4 * r * (TAU * (s * 2.5 - t / 1.2)).sin() * (PI * s).sin(), 3.5 + 3.4 * (TAU * 10.0 * s).sin());
            }
        }
        // four trot in, a quarter each, and the one in front has a red nose
        "reindeer" => {
            for k in 0..4 {
                let back = ((k + 1) as f64 / 4.0 - p).max(0.0) * 136.0;
                let x = rnd((34 - 11 * k) as f64 - back);
                if x < -8 {
                    continue;
                }
                let pose = if back > 0.0 { 1 + ((back / 3.0).floor() as usize & 1) } else { 0 };
                let mut rows = DEER.to_vec();
                rows.extend(LEGS[pose]);
                c.art(BRIGHT, x, &rows);
                c.set(if k == 0 && back <= 0.0 { RED } else { BRIGHT }, (x + 8) as f64, 2.0);
            }
        }
        // stripes fill in from the straight end, and the hook comes last
        "candycane" => {
            let n = rnd(p * CANE.len() as f64) as usize;
            let turn = if p < 1.0 { f.div_euclid(10) } else { 0 };
            for (i, (at, dots)) in CANE.into_iter().enumerate() {
                let l = if i >= n { DIM } else if (i as i64 + turn).rem_euclid(2) == 1 { RED } else { BRIGHT };
                c.b[l][at] |= dots;
            }
        }
        // glides across and leaves a track
        "sleigh" => {
            let x = rnd(31.0 * ease(p));
            for i in (0..x).step_by(2) {
                c.set(DIM, i as f64, 7.0);
            }
            c.art(BRIGHT, x, &SLEIGH);
        }
        // five boxes drop in one at a time, and each gets a bow
        "presents" => {
            for (k, cx) in FIVE.into_iter().enumerate() {
                let q = clamp(p * 5.0 - k as f64);
                if q == 0.0 {
                    for dx in [-3.0, -1.0, 1.0, 3.0] {
                        c.set(DIM, cx + dx, 7.0);
                    }
                    continue;
                }
                let off = -(rnd((1.0 - q / 0.7).max(0.0) * 5.0) as f64);
                for x in -3..=3 {
                    c.set(BRIGHT, cx + x as f64, 3.0 + off);
                    if x != 0 {
                        for y in 4..8 {
                            c.set(BRIGHT, cx + x as f64, y as f64 + off);
                        }
                    }
                }
                if q >= 1.0 {
                    c.set(BRIGHT, cx - 1.0, 1.0);
                    c.set(BRIGHT, cx + 1.0, 1.0);
                    c.set(BRIGHT, cx, 2.0);
                }
            }
        }
        // five trees grow one at a time, and each gets its star when it is done
        "trees" => {
            for (k, cx) in FIVE.into_iter().enumerate() {
                let q = clamp(p * 5.0 - k as f64);
                if q == 0.0 {
                    for dx in [-3.0, -1.0, 1.0, 3.0] {
                        c.set(DIM, cx + dx, 7.0);
                    }
                    continue;
                }
                let n = rnd(q * 7.0).max(1);
                for (j, w) in [1i64, 3, 5, 3, 5, 7, 1].into_iter().enumerate() {
                    if j as i64 >= 7 - n {
                        for x in 0..w {
                            c.set(BRIGHT, cx - (w >> 1) as f64 + x as f64, (j + 1) as f64);
                        }
                    }
                }
                if q >= 1.0 {
                    c.set(BRIGHT, cx, 0.0);
                }
            }
        }
        _ => return false,
    }
    true
}

/// One of the two-line loading states as two lines of text, with everything chosen by you.
/// `tick` goes up 30 times a second, and `after` runs from 0 to 1 once it has reached 100%.
/// Pass `color: false` for plain characters. `None` if there is no toy with that name.
pub fn toy_with(name: &str, progress: f64, tick: i64, after: f64, color: bool) -> Option<[String; 2]> {
    let mut c = Strip { b: [[0; 44]; 6] };
    if !draw(&mut c, name, clamp(progress), tick, after) {
        return None;
    }
    let mut rows = [String::new(), String::new()];
    for (row, out) in rows.iter_mut().enumerate() {
        let mut run: (String, usize) = (String::new(), BRIGHT);
        let end = |run: &mut (String, usize), out: &mut String| {
            if run.0.is_empty() {
                return;
            }
            match (color, run.1) {
                (false, _) | (_, BRIGHT) => *out += &run.0,
                (_, DIM) => *out += &format!("\x1b[2m{}\x1b[22m", run.0),
                (_, l) => *out += &format!("\x1b[{}m{}\x1b[39m", [31, 33, 32, 34][l - 2], run.0),
            }
            run.0.clear();
        };
        for i in 0..22 {
            let at = row * 22 + i;
            let (mut dots, mut tone) = (0u8, BRIGHT);
            for l in RED..=BLUE {
                if dots == 0 && c.b[l][at] != 0 {
                    dots = c.b[l][at];
                    tone = l;
                }
            }
            if dots == 0 {
                dots = c.b[BRIGHT][at] | c.b[DIM][at];
                tone = if c.b[BRIGHT][at] != 0 || dots == 0 { BRIGHT } else { DIM };
            }
            if tone != run.1 {
                end(&mut run, out);
                run.1 = tone;
            }
            run.0.push(if dots != 0 { char::from_u32(0x2800 + dots as u32).unwrap() } else { ' ' });
        }
        end(&mut run, out);
    }
    Some(rows)
}

/// One of the two-line loading states as two lines of text: `let [top, bottom] = toy("sleigh", 0.4);`
///
/// Panics if there is no toy with that name.
pub fn toy(name: &str, progress: f64) -> [String; 2] {
    toy_with(name, progress, crate::tick(), 0.0, true).unwrap_or_else(|| panic!("No toy called \"{}\". Try one of these: {}", name, TOYS.join(", ")))
}
