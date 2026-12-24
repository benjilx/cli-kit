// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// A download that fills the window with water, drawn in braille dots: the level is the progress.
// A character has one color, as in a real terminal: the waterline is light blue and the water under it is a darker blue.
use std::f64::consts::PI;

const BIT: [[u8; 4]; 2] = [[1, 2, 4, 64], [8, 16, 32, 128]];
// seven bubbles: how fast each one rises, where in its trip it starts, how far across it sits, and how big it is
const SPEED: [f64; 7] = [16.0, 21.0, 14.0, 23.0, 18.0, 20.0, 15.0];
const START: [f64; 7] = [0.1, 0.55, 0.8, 0.3, 0.65, 0.2, 0.9];
const PLACE: [f64; 7] = [0.12, 0.31, 0.47, 0.58, 0.72, 0.86, 0.95];
const SIZE: [f64; 7] = [1.6, 2.1, 1.4, 2.2, 1.8, 1.5, 2.0];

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

/// The picture as rows of (text, tone): tone 2 is the waterline, 1 is the water, 0 is plain text.
pub fn wave_pieces(progress: f64, tick: i64, after: f64, width: usize, height: usize) -> Vec<Vec<(String, u8)>> {
    let (p, t) = (clamp(progress), tick as f64 / 30.0);
    let (w, h) = (width as i64, height as i64);
    let (dw, dy) = (w * 2, h * 4);
    let xs = rnd(dw as f64 * 0.14);
    let calm = if p < 1.0 { 1.0 } else { 1.0 - ease(after) };
    let lvl = dy as f64 - p * (dy as f64 - 7.0);
    let mut top = vec![0u8; width * height];
    let mut body = vec![0u8; width * height];
    let put = |b: &mut Vec<u8>, x: f64, y: f64| {
        let (x, y) = (rnd(x), rnd(y));
        if x >= 0 && y >= 0 && x < dw && y < dy {
            b[((y >> 2) * w + (x >> 1)) as usize] |= BIT[(x & 1) as usize][(y & 3) as usize];
        }
    };
    let surf = |x: f64| {
        let d = (x - xs as f64).abs();
        lvl + calm * (1.5 * (x * 0.16 + t * 2.6).sin() + (x * 0.07 - t * 1.7).sin() + 2.4 * (-d / 9.0).exp() * (t * 10.0 - d * 0.7).sin())
    };
    let mut bubbles: Vec<(f64, f64, f64)> = Vec::new();
    for k in 0..7 {
        let y = dy as f64 + 4.0 - ((t * SPEED[k] + START[k] * dy as f64) % (dy as f64 + 8.0));
        let x = 5.0 + PLACE[k] * (dw as f64 - 10.0) + 1.5 * (t * 3.0 + k as f64).sin();
        if y > surf(x) + 5.0 {
            bubbles.push((x, y, SIZE[k]));
        }
    }
    for x in 0..dw {
        let ys = rnd(surf(x as f64));
        put(&mut top, x as f64, ys as f64);
        put(&mut top, x as f64, (ys + 1) as f64);
        for y in (ys + 3).max(0)..dy {
            let (fx, fy) = (x as f64, y as f64);
            if (x + y) % 2 == 0 && !bubbles.iter().any(|&(bx, by, br)| (fx - bx) * (fx - bx) + (fy - by) * (fy - by) <= br * br + 1.0) {
                put(&mut body, fx, fy);
            }
        }
    }
    for &(x, y, r) in &bubbles {
        let n = (r * 8.0).ceil() as i64;
        for i in 0..n {
            let a = i as f64 / n as f64 * 2.0 * PI;
            put(&mut top, x + r * a.cos(), y + r * a.sin());
        }
    }
    // the stream that pours in while it loads
    if p < 1.0 {
        let mut y = 0i64;
        while (y as f64) < surf(xs as f64) {
            put(&mut top, (xs + if (y + tick) % 7 == 0 { 1 } else { 0 }) as f64, y as f64);
            put(&mut top, (xs + 1) as f64, y as f64);
            y += 1;
        }
    }
    // the percent rides one line above the water
    let label: Vec<char> = format!("{}%", (p * 100.0 + 1e-9).floor() as i64).chars().collect();
    let lr = (((lvl - 3.0) / 4.0).floor() as i64 - 1).max(0);
    let lc = (rnd(w as f64 * 0.65) - 1).min(w - label.len() as i64).max(0);
    let mut rows = Vec::with_capacity(height);
    for r in 0..h {
        let mut out: Vec<(String, u8)> = Vec::new();
        let mut add = |ch: char, tone: u8| match out.last_mut() {
            Some(last) if last.1 == tone => last.0.push(ch),
            _ => out.push((ch.to_string(), tone)),
        };
        for c in 0..w {
            if r == lr && c >= lc && c < lc + label.len() as i64 {
                add(label[(c - lc) as usize], 0);
                continue;
            }
            let at = (r * w + c) as usize;
            let dots = top[at] | body[at];
            let ch = if dots > 0 { char::from_u32(0x2800 + dots as u32).unwrap() } else { ' ' };
            add(ch, if top[at] > 0 { 2 } else if dots > 0 { 1 } else { 0 });
        }
        rows.push(out);
    }
    rows
}

/// The water with everything chosen: `height` lines of text, each `width` characters.
///
/// `tick` goes up 30 times a second, and `after` runs from 0 to 1 once it has reached 100% (the water settles).
pub fn waves_with(progress: f64, tick: i64, after: f64, width: usize, height: usize, color: bool) -> Vec<String> {
    wave_pieces(progress, tick, after, width, height)
        .into_iter()
        .map(|row| {
            let line: String = row
                .into_iter()
                .map(|(s, tone)| match (color, tone) {
                    (true, 1) => format!("\x1b[38;5;68m{}\x1b[39m", s),
                    (true, 2) => format!("\x1b[38;5;153m{}\x1b[39m", s),
                    _ => s,
                })
                .collect();
            line.trim_end_matches(' ').to_string()
        })
        .collect()
}

/// A download that fills the window with water: 21 lines, 43 characters wide. `progress` goes from 0 to 1.
///
/// ```
/// let lines = cli_kit::waves(0.4);
/// assert_eq!(lines.len(), 21);
/// ```
pub fn waves(progress: f64) -> Vec<String> {
    waves_with(progress, crate::tick(), 0.0, 43, 21, true)
}
