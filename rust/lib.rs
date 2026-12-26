// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
//! UI and UX assets for the terminal, made only of typed characters: 34 loading states, 12 tqdm bars, 34 agent spinners, and download waves. No dependencies.
//!
//! ```no_run
//! use cli_kit::{bar, spin, track};
//!
//! // a bar around a loop
//! for file in track(vec!["a", "b", "c"], "hearts") { /* work */ }
//!
//! // a spinner while something runs
//! let s = spin("searching", "the docs");
//! s.stop("Found it");
//!
//! // one of the ten that are two lines tall
//! for file in track(vec!["a", "b", "c"], "reindeer") { /* work */ }
//!
//! // only the text, to print yourself
//! eprint!("\r{}", bar("battery", 0.4));
//! ```
//!
//! Watch them all: `cargo run --example watch`

mod toys;
pub use toys::{toy, toy_with, TOYS};
mod waves;
pub use waves::{wave_pieces, waves, waves_with};
use std::io::{IsTerminal, Write};
use std::sync::mpsc::{channel, RecvTimeoutError, Sender};
use std::thread::JoinHandle;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

/// How a piece of a bar is drawn.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Tone {
    Bright,
    Dim,
    Red,
}
use Tone::{Bright as B, Dim as D};

/// A bar as pieces of text, each with its tone.
pub type Pieces = Vec<(String, Tone)>;

/// The 24 loading states.
pub const BARS: [&str; 24] = [
    "smooth", "fade", "water", "bricks", "snake", "train", "domino", "zip", "mow", "lights", "fuse", "almost",
    "pacman", "classic", "pong", "decode", "fish", "hearts", "barcode", "battery", "disco", "bowling", "popcorn", "volume",
];

/// Twelve more that are plain tqdm strings: the first character is empty, the last one is full,
/// and the ones between are the steps of the leading edge.
pub const TQDM: [(&str, &str); 12] = [
    ("eighths", " ▏▎▍▌▋▊▉█"), ("arrow", " >="), ("pies", "○◔◑◕●"), ("shade", " ░▒▓█"), ("tiles", "▱▰"), ("bubbles", " .oO@"),
    ("braille", " ⠁⠃⠇⡇⣇⣧⣷⣿"), ("lines", "-=≡"), ("stars", "☆★"), ("rise", " ▁▂▃▄▅▆▇█"), ("dots", "·•●"), ("sticks", "_/|"),
];

/// One agent spinner: what it says, how long each frame stays (in milliseconds), and its frames.
#[derive(Debug)]
pub struct Spinner {
    pub name: &'static str,
    pub verb: &'static str,
    pub interval: u64,
    pub frames: &'static [&'static str],
}
include!("spinners.rs");

/// Bars are this wide unless you pass another width.
pub const WIDTH: usize = 26;

const LEFT: &str = " ▏▎▍▌▋▊▉";
const UP: &str = "▁▂▃▄▅▆▇█";
const NOISE: &str = "#%&$?!/<>*+=";
const PI: f64 = std::f64::consts::PI;

fn rep(s: &str, n: i64) -> String {
    if n > 0 { s.repeat(n as usize) } else { String::new() }
}
fn at(s: &str, i: i64) -> char {
    s.chars().nth(i.max(0) as usize).unwrap_or(' ')
}
// characters from a to the end, the way JavaScript's slice counts
fn from(s: &str, a: i64) -> String {
    let n = s.chars().count() as i64;
    s.chars().skip((if a < 0 { (n + a).max(0) } else { a }) as usize).collect()
}
fn cut(s: &str, w: i64) -> String {
    s.chars().take(w.max(0) as usize).collect()
}
fn pad(s: &str, w: i64, with: char) -> String {
    let mut s = s.to_string();
    for _ in s.chars().count() as i64..w {
        s.push(with);
    }
    s
}
fn len(s: &str) -> i64 {
    s.chars().count() as i64
}
fn round(x: f64) -> i64 {
    (x + 0.5).floor() as i64
}
fn floor(x: f64) -> i64 {
    x.floor() as i64
}
// the same input always gives the same number from 0 to 1, so nothing flickers
fn hash(a: f64, b: f64) -> f64 {
    let s = (a * 127.1 + b * 311.7).sin() * 43758.5453;
    s - s.floor()
}
fn s(text: impl Into<String>, tone: Tone) -> (String, Tone) {
    (text.into(), tone)
}

// p = 0 to 1, w = width in characters, f = a tick that goes up 30 times a second, h = 0 to 1 after it reaches 100%
fn draw(name: &str, p: f64, w: i64, f: i64, h: f64) -> Option<Pieces> {
    let wf = w as f64;
    let ff = f as f64;
    Some(match name {
        // eighths of a block, so it never jumps a whole character
        "smooth" => {
            let n = round(p * wf * 8.0);
            let (full, part) = (n >> 3, n & 7);
            let mut a = rep("█", full);
            if part > 0 {
                a.push(at(LEFT, part));
            }
            vec![s(a, B), s(rep("·", w - full - (part > 0) as i64), D)]
        }
        // a soft front edge
        "fade" => {
            let x = p * (wf + 3.0);
            let (mut a, mut n) = (String::new(), 0);
            for i in 0..w {
                let d = x - i as f64;
                a.push(if d >= 4.0 || p >= 1.0 { '█' } else if d >= 3.0 { '▓' } else if d >= 2.0 { '▒' } else if d >= 1.0 { '░' } else { break });
                n += 1;
            }
            vec![s(a, B), s(rep("·", w - n), D)]
        }
        // fills from the bottom, and settles as it gets there
        "water" => {
            let a = 1.7 * (p * 5.0).min(1.0) * ((1.0 - p) * 4.0).min(1.0);
            let mut out = String::new();
            for i in 0..w {
                let i = i as f64;
                let v = p * 7.0 + 1.0 + a * (i * 0.62 - ff * PI * 2.0 / 40.0).sin() + a * 0.5 * (i * 0.29 + ff * PI * 2.0 / 60.0).sin();
                out.push(at(UP, (round(v) - 1).clamp(0, 7)));
            }
            vec![s(out, B)]
        }
        // bricks slide in from the right and stack up
        "bricks" => {
            let n = w / 2;
            let q = p * n as f64;
            let k = n.min(floor(q));
            let r = q - k as f64;
            let start = 2 * n - 2;
            let m = (r * 1.25).min(1.0);
            let to = round(start as f64 + (2 * k - start) as f64 * (m * m));
            let mut a = rep("█▌", k);
            if k < n {
                a += &rep(" ", to - 2 * k);
                a += "█▌";
            }
            vec![s(pad(&cut(&a, w), w, ' '), B)]
        }
        // eats its way across and gets longer
        "snake" => {
            let x = (w - 1).min(floor(p * wf));
            let a: String = (0..x).map(|i| if (i + f / 9) % 2 != 0 { '~' } else { '-' }).collect();
            let food: String = (x + 1..w).map(|i| if i % 3 == 2 { '•' } else { ' ' }).collect();
            vec![s(a + "@", B), s(food, D)]
        }
        // one more carriage every few percent
        "train" => {
            let x = round(p * wf);
            let t = rep(if (f / 9) % 2 != 0 { "[oo]-" } else { "[••]-" }, 12) + "[##>";
            vec![s(from(&t, len(&t) - x), B), s(rep("─", w - x), D)]
        }
        // each one knocks over the next
        "domino" => {
            let x = floor(p * (wf + 2.0));
            let d = (x - 2).max(0);
            let l = w.min(x) - d;
            vec![s(rep("▁", d) + &rep("/", l), B), s(rep("|", w - d - l), D)]
        }
        // teeth meet behind the slider
        "zip" => {
            let x = floor(p * wf);
            vec![s(rep("╪", x) + if x < w { "◆" } else { "" }, B), s(rep(":", w - x - 1), D)]
        }
        // cuts the grass
        "mow" => {
            let x = floor(p * wf);
            let body = from("\\o=o", (4 - x).max(0));
            let n = x - len(&body);
            let mut a = rep(".", (n - 1).max(0));
            if n > 0 {
                a.push(if p < 1.0 && (f >> 2) % 2 != 0 { '\'' } else { '.' });
            }
            a += if p >= 1.0 { "...." } else { &body };
            vec![s(a, B), s(rep("\"", w - x), D)]
        }
        // a string of lights that twinkles once they're all on
        "lights" => {
            let n = w / 2;
            let on = floor(p * n as f64 + 1e-9);
            let mut out = Vec::new();
            for i in 0..n {
                out.push(s("─", D));
                let tw = h > 0.0 && (i + (f >> 2)) % 3 == 0;
                out.push(if i < on { s(if tw { "○" } else { "●" }, B) } else { s("○", D) });
            }
            if w % 2 != 0 {
                out.push(s(" ", D));
            }
            out
        }
        // burns down to the end
        "fuse" => {
            if p >= 1.0 {
                let m = if h < 0.18 { "*" } else if h < 0.34 { "* *" } else if h < 0.5 { "*  ·  *" } else { "*  · boom ·  *" };
                let a = floor((w - len(m)) as f64 / 2.0);
                vec![s(rep(" ", a) + m + &rep(" ", w - a - len(m)), B)]
            } else {
                let x = floor(p * (wf - 1.0));
                vec![s(rep(" ", x), B), s(at("*+x+", (f >> 1) % 4).to_string(), B), s(rep("─", w - x - 2), D), s("●", B)]
            }
        }
        // types what every progress bar means
        "almost" => {
            let x = round(p * wf);
            let a = cut(&pad("i said i was almost there.", w, ' '), x);
            if x < w { vec![s(a + "█", B), s(rep("·", w - x - 1), D)] } else { vec![s(a, B)] }
        }
        // eats the dots
        "pacman" => {
            let x = (w - 1).min(floor(p * wf));
            let r: String = (x + 1..w).map(|i| if i % 3 == 1 { '•' } else { ' ' }).collect();
            if p >= 1.0 {
                vec![s(rep("-", w - 1), D), s("C", B)]
            } else {
                vec![s(rep("-", x), D), s(if (f >> 2) % 2 != 0 { "C" } else { "c" }, B), s(r, B)]
            }
        }
        // the one everybody knows
        "classic" => {
            let x = round(p * (wf - 2.0));
            vec![s("[".to_string() + &rep("#", x), B), s(rep("-", w - 2 - x), D), s("]", B)]
        }
        // the ball gets less and less room
        "pong" => {
            let x = floor(p * (wf - 1.0));
            let room = w - 1 - x;
            if room < 1 {
                return Some(vec![s(rep("█", w - 1) + "|", B)]);
            }
            let span = (room - 1).max(1) as f64;
            let q = (ff * 0.55) % (2.0 * span);
            let b = (room - 1).min(round(if q < span { q } else { 2.0 * span - q }));
            vec![s(rep("█", x) + &rep(" ", b) + "o" + &rep(" ", room - 1 - b) + "|", B)]
        }
        // noise turns into words
        "decode" => {
            let m = cut(&pad("worth every second of it..", w, '.'), w);
            let x = floor(p * wf);
            let b: String = (x..w).map(|i| at(NOISE, floor(hash(i as f64, (f >> 1) as f64) * 12.0))).collect();
            vec![s(cut(&m, x), B), s(b, D)]
        }
        // swims across
        "fish" => {
            let m = if (f >> 3) % 2 != 0 { "><(((º>" } else { ">-(((º>" };
            let x = round(p * wf);
            let body = from(m, (7 - x).max(0));
            let n = x - len(&body);
            let (mut a, mut b) = (String::new(), String::new());
            for i in 0..w {
                let c = if (i + (f >> 2)) % 6 < 3 { '~' } else { '-' };
                if i < n {
                    a.push(c)
                } else if i >= x {
                    b.push(c)
                }
            }
            vec![s(a, D), s(body, B), s(b, D)]
        }
        // lives in a video game
        "hearts" => {
            let all = w / 2;
            let n = floor(p * all as f64 + 1e-6);
            vec![s(rep("♥ ", n), B), s(rep("♡ ", all - n) + &rep(" ", w % 2), D)]
        }
        // prints, then gets scanned
        "barcode" => {
            let x = floor(p * wf);
            let scan = if h > 0.1 && h < 0.75 { floor((h - 0.1) / 0.65 * wf) } else { -1 };
            let code = "▌▏█▌▎▌▏██▌▏▎█▌▌▏█▎▌██▏▌▎█▌";
            (0..w).map(|i| if i == scan { s("│", Tone::Red) } else if i < x { s(at(code, i % 26).to_string(), B) } else { s("·", D) }).collect()
        }
        // the cell that is charging blinks
        "battery" => {
            let cells = floor((wf - 2.0) / 3.0);
            let n = floor(p * cells as f64 + 1e-6);
            let mut a = vec![s("[", B)];
            for i in 0..cells {
                let on = i < n || (i == n && (f >> 3) % 2 != 0);
                a.push(if on { s("██", B) } else { s("░░", D) });
                if i < cells - 1 {
                    a.push(s(" ", D));
                }
            }
            a.push(s("]▪", B));
            a.push(s(rep(" ", w - cells * 3 - 2), D));
            a
        }
        // dances until it is done
        "disco" => {
            let x = round(p * wf);
            let a: String = (0..x)
                .map(|i| {
                    let i = i as f64;
                    let v = ((ff * PI * 2.0 / 20.0 + i * 1.9).sin() + (ff * PI * 2.0 / 30.0 + i * 0.8).sin() + 2.0) / 4.0;
                    at(UP, floor(v * 8.0).min(7))
                })
                .collect();
            vec![s(a, B), s(rep("▁", w - x), D)]
        }
        // a strike every time
        "bowling" => {
            let lane = w - 5;
            if p >= 1.0 {
                let pins = if h < 0.15 { "\\/i\\/" } else if h < 0.3 { "_\\_/_" } else { "_____" };
                let a = floor((wf - 9.0) / 2.0);
                if h < 0.45 { vec![s(rep("_", lane), D), s(pins, B)] } else { vec![s(rep("_", a), D), s(" strike! ", B), s(rep("_", w - 9 - a), D)] }
            } else {
                let x = (lane - 1).min(floor(p * lane as f64));
                vec![s(rep("_", x), D), s("●", B), s(rep("_", lane - x - 1), D), s("iiiii", B)]
            }
        }
        // kernels pop in no particular order
        "popcorn" => {
            let n = floor(p * wf + 1e-6);
            let mut order: Vec<i64> = (0..w).collect();
            order.sort_by(|a, b| hash(*a as f64, 4.0).partial_cmp(&hash(*b as f64, 4.0)).unwrap());
            (0..w)
                .map(|i| {
                    let r = order.iter().position(|&o| o == i).unwrap() as i64;
                    if r >= n { s(".", D) } else { s(if p < 1.0 && r == n - 1 { "*" } else if hash(i as f64, 9.0) > 0.5 { "O" } else { "o" }, B) }
                })
                .collect()
        }
        // louder and louder
        "volume" => {
            let x = round(p * wf);
            let all: String = (0..w).map(|i| at(UP, floor(i as f64 / wf * 8.0).min(7))).collect();
            vec![s(cut(&all, x), B), s(from(&all, x), D)]
        }
        // tqdm's own rule for drawing a bar from a string (Bar.__format__ in tqdm/std.py)
        _ => {
            let set: Vec<char> = tqdm_chars(name)?.chars().collect();
            let ns = set.len() as i64 - 1;
            let v = floor(p * wf * ns as f64);
            let (full, part) = (v / ns, v % ns);
            let last = set[ns as usize].to_string();
            if full >= w {
                return Some(vec![s(rep(&last, w), B)]);
            }
            let mut a = rep(&last, full);
            if part > 0 {
                a.push(set[part as usize]);
            }
            vec![s(a, B), s(rep(&set[0].to_string(), w - full - (part > 0) as i64), D)]
        }
    })
}

fn tick() -> i64 {
    (SystemTime::now().duration_since(UNIX_EPOCH).map(|d| d.as_secs_f64()).unwrap_or(0.0) * 30.0) as i64
}

fn unknown(name: &str, spinner: bool) -> ! {
    if spinner {
        panic!("No spinner called \"{}\". Try one of these: {}", name, SPINNERS.iter().map(|s| s.name).collect::<Vec<_>>().join(", "))
    }
    panic!("No loading state called \"{}\". Try one of these: {}", name, names().join(", "))
}

/// Every bar name: the 24 loading states, then the 12 tqdm bars.
pub fn names() -> Vec<&'static str> {
    BARS.iter().copied().chain(TQDM.iter().map(|t| t.0)).collect()
}

/// The string behind one of the 12 tqdm bars, such as `"☆★"` for `"stars"`.
pub fn tqdm_chars(name: &str) -> Option<&'static str> {
    TQDM.iter().find(|t| t.0 == name).map(|t| t.1)
}

/// One bar as pieces of text with their tones, for drawing it your own way. `None` if there is no bar with that name.
/// `tick` goes up 30 times a second, and `after` runs from 0 to 1 once the bar has reached 100%.
pub fn pieces(name: &str, progress: f64, width: usize, tick: i64, after: f64) -> Option<Pieces> {
    draw(name, progress.clamp(0.0, 1.0), width as i64, tick, after)
}

/// One bar as text, 26 characters wide. `progress` goes from 0 to 1.
///
/// Panics if there is no bar with that name.
pub fn bar(name: &str, progress: f64) -> String {
    bar_with(name, progress, WIDTH, tick(), 0.0, true)
}

/// One bar as text, with everything chosen by you. Pass `color: false` for plain characters.
///
/// Panics if there is no bar with that name.
pub fn bar_with(name: &str, progress: f64, width: usize, tick: i64, after: f64, color: bool) -> String {
    let all = pieces(name, progress, width, tick, after).unwrap_or_else(|| unknown(name, false));
    let mut out = String::new();
    for (text, tone) in all {
        if text.is_empty() {
            continue;
        }
        match (color, tone) {
            (true, Tone::Red) => out += &format!("\x1b[31m{}\x1b[39m", text),
            (true, Tone::Dim) => out += &format!("\x1b[2m{}\x1b[22m", text),
            _ => out += &text,
        }
    }
    out
}

/// One spinner by name.
pub fn spinner(name: &str) -> Option<&'static Spinner> {
    SPINNERS.iter().find(|s| s.name == name)
}

/// The frame a spinner shows after `ms` milliseconds.
///
/// Panics if there is no spinner with that name.
pub fn frame(name: &str, ms: u64) -> &'static str {
    let sp = spinner(name).unwrap_or_else(|| unknown(name, true));
    sp.frames[(ms / sp.interval) as usize % sp.frames.len()]
}

// Ctrl-C during a bar or a spinner gives the cursor back before the program ends.
#[cfg(unix)]
mod ctrl_c {
    use std::sync::atomic::{AtomicUsize, Ordering};
    extern "C" {
        fn signal(sig: i32, handler: usize) -> usize;
        fn write(fd: i32, buf: *const std::ffi::c_void, n: usize) -> isize;
        fn _exit(code: i32) -> !;
    }
    static USERS: AtomicUsize = AtomicUsize::new(0);
    extern "C" fn quit(_: i32) {
        let text = b"\n\x1b[?25h";
        unsafe {
            write(2, text.as_ptr() as *const std::ffi::c_void, text.len());
            _exit(130)
        }
    }
    pub fn watch() {
        if USERS.fetch_add(1, Ordering::SeqCst) == 0 {
            // only when the program has no Ctrl-C handler of its own
            unsafe {
                let before = signal(2, quit as extern "C" fn(i32) as usize);
                if before != 0 {
                    signal(2, before);
                }
            }
        }
    }
    pub fn done() {
        if USERS.fetch_sub(1, Ordering::SeqCst) == 1 {
            unsafe {
                let now = signal(2, 0);
                if now != quit as extern "C" fn(i32) as usize {
                    signal(2, now);
                }
            }
        }
    }
}
#[cfg(not(unix))]
mod ctrl_c {
    pub fn watch() {}
    pub fn done() {}
}

/// A running spinner. Stop it with [`Spin::stop`] or [`Spin::fail`]; if you just let it go, it says "Done".
pub struct Spin {
    stop: Option<Sender<()>>,
    thread: Option<JoinHandle<()>>,
    ended: bool,
}

/// Starts a spinner on stderr: `let s = spin("searching", "the docs"); ...; s.stop("Found it");`
///
/// In a log file or a CI run it prints one plain line and doesn't animate.
/// Panics if there is no spinner with that name.
pub fn spin(name: &str, detail: &str) -> Spin {
    let sp = spinner(name).unwrap_or_else(|| unknown(name, true));
    let mut out = std::io::stderr();
    if !out.is_terminal() {
        let _ = writeln!(out, "{}", format!("{} {}", sp.verb, detail).trim_end());
        return Spin { stop: None, thread: None, ended: false };
    }
    ctrl_c::watch();
    let _ = write!(out, "\x1b[?25l");
    let (tx, rx) = channel::<()>();
    let detail = detail.to_string();
    let thread = std::thread::spawn(move || {
        let mut out = std::io::stderr();
        let mut i = 0;
        loop {
            let _ = write!(out, "\r\x1b[2K{}  {} \x1b[2m{}\x1b[22m", sp.frames[i % sp.frames.len()], sp.verb, detail);
            let _ = out.flush();
            i += 1;
            match rx.recv_timeout(Duration::from_millis(sp.interval)) {
                Err(RecvTimeoutError::Timeout) => {}
                _ => break,
            }
        }
    });
    Spin { stop: Some(tx), thread: Some(thread), ended: false }
}

impl Spin {
    fn end(&mut self, said: &str, mark: &str) {
        if self.ended {
            return;
        }
        self.ended = true;
        let mut out = std::io::stderr();
        match self.stop.take() {
            Some(tx) => {
                let _ = tx.send(());
                if let Some(t) = self.thread.take() {
                    let _ = t.join();
                }
                let _ = write!(out, "\r\x1b[2K{}  {}\n\x1b[?25h", mark, said);
                ctrl_c::done();
            }
            None => {
                let _ = writeln!(out, "{}", said);
            }
        }
        let _ = out.flush();
    }

    /// Stops the spinner and leaves a check mark with your words.
    pub fn stop(mut self, said: &str) {
        self.end(said, "✔");
    }

    /// Stops the spinner and leaves a cross with your words.
    pub fn fail(mut self, said: &str) {
        self.end(said, "✘");
    }
}

impl Drop for Spin {
    fn drop(&mut self) {
        self.end("Done", "✔");
    }
}

/// An iterator that draws a bar on stderr while it goes. Made by [`track`].
pub struct Track<I> {
    items: I,
    name: String,
    width: usize,
    total: usize,
    n: usize,
    last: Option<Instant>,
    live: bool,
    ended: bool,
}

/// Loops over items and draws a bar while it goes: `for x in track(items, "hearts") { ... }`
///
/// In a log file or a CI run it draws nothing. Panics if there is no bar with that name.
pub fn track<I>(items: I, name: &str) -> Track<I::IntoIter>
where
    I: IntoIterator,
    I::IntoIter: ExactSizeIterator,
{
    if name != "waves" && !TOYS.contains(&name) && draw(name, 0.0, WIDTH as i64, 0, 0.0).is_none() {
        unknown(name, false)
    }
    let items = items.into_iter();
    let total = items.len();
    Track { items, name: name.to_string(), width: WIDTH, total, n: 0, last: None, live: std::io::stderr().is_terminal(), ended: false }
}

impl<I> Track<I> {
    /// Another width than 26.
    pub fn width(mut self, width: usize) -> Self {
        self.width = width;
        self
    }

    fn show(&mut self) {
        let p = if self.total > 0 { (self.n as f64 / self.total as f64).min(1.0) } else { 1.0 };
        let mut out = std::io::stderr();
        let pct = format!("{}%", (p * 100.0 + 1e-9) as i64);
        if self.name == "waves" {
            // the water, eight lines tall
            let lines: Vec<String> = waves_with(p, tick(), if p >= 1.0 { 1.0 } else { 0.0 }, self.width, 8, true).iter().map(|l| format!("\r\x1b[2K{}", l)).collect();
            let _ = write!(out, "{}\x1b[7A\r", lines.join("\n"));
        } else if let Some([top, bottom]) = toy_with(&self.name, p, tick(), if p >= 1.0 { 1.0 } else { 0.0 }, true) {
            let _ = write!(out, "\r\x1b[2K{}\n\x1b[2K{} {:>4}\x1b[1A\r", top, bottom, pct);
        } else {
            let _ = write!(out, "\r\x1b[2K{} {:>4}", bar_with(&self.name, p, self.width, tick(), 0.0, true), pct);
        }
        let _ = out.flush();
        self.last = Some(Instant::now());
    }

    fn end(&mut self) {
        if self.live && !self.ended && self.last.is_some() {
            self.show();
            let mut out = std::io::stderr();
            let _ = write!(out, "{}\x1b[?25h", if self.name == "waves" { "\n\n\n\n\n\n\n\n" } else if TOYS.contains(&self.name.as_str()) { "\n\n" } else { "\n" });
            let _ = out.flush();
            ctrl_c::done();
        }
        self.ended = true;
    }
}

impl<I: Iterator> Iterator for Track<I> {
    type Item = I::Item;

    fn next(&mut self) -> Option<I::Item> {
        if self.live && !self.ended {
            match self.last {
                None => {
                    ctrl_c::watch();
                    let _ = write!(std::io::stderr(), "\x1b[?25l");
                    self.show();
                }
                Some(t) => {
                    // the item handed out last time is finished now
                    self.n += 1;
                    if t.elapsed() > Duration::from_millis(33) {
                        self.show();
                    }
                }
            }
        }
        let item = self.items.next();
        if item.is_none() {
            self.end();
        }
        item
    }

    fn size_hint(&self) -> (usize, Option<usize>) {
        self.items.size_hint()
    }
}

impl<I> Drop for Track<I> {
    fn drop(&mut self) {
        self.end();
    }
}
