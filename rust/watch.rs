// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Watch them:  cargo run --example watch            the 24 loading states
//              cargo run --example watch tqdm       the 12 tqdm bars
//              cargo run --example watch toys       the 10 that are two lines tall
//              cargo run --example watch spinners   the 23 agent spinners
//              cargo run --example watch hearts     just one
//              cargo run --example watch waves      a download that fills the window with water
//              cargo run --example watch demo       track and spin in a real loop
// Press Ctrl-C to stop.
use cli_kit::{bar_with, frame, spin, spinner, toy_with, track, waves_with, BARS, SPINNERS, TOYS, TQDM};
use std::io::{IsTerminal, Write};
use std::time::{Duration, Instant};

// the timing used in the videos: seconds for one run, and how far along it is at the start
const RUN: [(&str, f64, f64); 36] = [
    ("smooth", 12., 0.50), ("fade", 4., 0.30), ("water", 12., 0.44), ("bricks", 12., 0.36), ("snake", 6., 0.52), ("train", 6., 0.60),
    ("domino", 4., 0.42), ("zip", 6., 0.30), ("mow", 6., 0.24), ("lights", 12., 0.62), ("fuse", 12., 0.46), ("almost", 12., 0.56),
    ("pacman", 12., 0.42), ("classic", 12., 0.30), ("pong", 12., 0.36), ("decode", 6., 0.40), ("fish", 12., 0.52), ("hearts", 6., 0.48),
    ("barcode", 6., 0.42), ("battery", 6., 0.56), ("disco", 12., 0.60), ("bowling", 4., 0.34), ("popcorn", 6., 0.30), ("volume", 4., 0.50),
    ("eighths", 12., 0.52), ("arrow", 6., 0.30), ("pies", 12., 0.62), ("shade", 4., 0.44), ("tiles", 12., 0.36), ("bubbles", 6., 0.56),
    ("braille", 12., 0.24), ("lines", 4., 0.70), ("stars", 12., 0.48), ("rise", 6., 0.40), ("dots", 12., 0.66), ("sticks", 4., 0.20),
];

fn row(name: &str, t: f64) -> String {
    // nine seconds to load, then a second and a half at rest, as in the video
    if TOYS.contains(&name) {
        let u = t % 10.5;
        let p = (u / 9.0).min(1.0);
        let [top, bottom] = toy_with(name, p, (t * 30.0) as i64, (u - 9.0).clamp(0.0, 1.0), std::io::stdout().is_terminal()).unwrap();
        return format!("{:<11} {}\n{:<11} {} {:>4}", "", top, name, bottom, format!("{}%", (p * 100.0 + 1e-9) as i64));
    }
    if let Some(&(_, secs, off)) = RUN.iter().find(|r| r.0 == name) {
        let u = (t / secs + off) % 1.0;
        let p = (u / 0.86).min(1.0);
        return format!("{:<8} {} {:>4}", name, bar_with(name, p, 26, (t * 30.0) as i64, ((u - 0.86) / 0.14).max(0.0), true), format!("{}%", (p * 100.0 + 1e-9) as i64));
    }
    let sp = spinner(name).unwrap();
    format!("{}{}{:<18}\x1b[2m{}\x1b[22m", frame(name, (t * 1000.0) as u64), " ".repeat(6usize.saturating_sub(sp.frames[0].chars().count())), sp.verb, name)
}

// the download in the video: 840 MB in nine seconds, then the water settles
fn water() {
    let mut out = std::io::stdout();
    let frame = |t: f64, color: bool| -> Vec<String> {
        let u = (t / 9.0).clamp(0.0, 1.0);
        let p = if t >= 9.0 { 1.0 } else { 0.08 + 0.92 * (u + 0.035 * (u * std::f64::consts::PI * 4.0).sin()) };
        let (word, size) = (if p < 1.0 { "downloading" } else { "downloaded" }, format!("{} of 840 MB", (840.0 * p + 1e-6) as i64));
        let gap = " ".repeat(43 - word.len() - size.len());
        let head = match (color, p < 1.0) {
            (false, _) => format!("{}{}{}", word, gap, size),
            (true, true) => format!("\x1b[2m{}\x1b[22m{}{}", word, gap, size),
            (true, false) => format!("\x1b[2m{}\x1b[22m{}\x1b[32m{}\x1b[39m", word, gap, size),
        };
        let mut lines = vec![head, String::new()];
        lines.extend(waves_with(p, (t * 30.0 + 0.5) as i64, ((t - 9.0) / 1.3).clamp(0.0, 1.0), 43, 21, color));
        lines
    };
    if !out.is_terminal() {
        println!("{}", frame(4.5, false).join("\n"));
        return;
    }
    let t0 = Instant::now();
    let _ = write!(out, "\x1b[?25l");
    loop {
        let t = t0.elapsed().as_secs_f64().min(10.4);
        let text = frame(t, true).iter().map(|l| format!("\r\x1b[2K{}", l)).collect::<Vec<_>>().join("\n");
        let _ = write!(out, "{}{}", text, if t < 10.4 { "\x1b[22A\r" } else { "\n\x1b[?25h" });
        let _ = out.flush();
        if t >= 10.4 {
            return;
        }
        std::thread::sleep(Duration::from_millis(33));
    }
}

fn demo() {
    let s = spin("searching", "the docs");
    std::thread::sleep(Duration::from_millis(1500));
    s.stop("Found it");
    for _ in track(0..60, "hearts") {
        std::thread::sleep(Duration::from_millis(30));
    }
    for _ in track(0..60, "reindeer") {
        std::thread::sleep(Duration::from_millis(30));
    }
    for _ in track(0..60, "stars") {
        std::thread::sleep(Duration::from_millis(30));
    }
}

fn main() {
    let pick = std::env::args().nth(1).unwrap_or_default();
    let names: Vec<&str> = match pick.as_str() {
        "demo" => return demo(),
        "waves" => return water(),
        "" | "bars" => BARS.to_vec(),
        "tqdm" => TQDM.iter().map(|t| t.0).collect(),
        "toys" => TOYS.to_vec(),
        "spinners" => SPINNERS.iter().map(|s| s.name).collect(),
        one => match RUN.iter().map(|r| r.0).chain(SPINNERS.iter().map(|s| s.name)).chain(TOYS).find(|n| *n == one) {
            Some(n) => vec![n],
            None => {
                println!("Nothing called \"{}\".\nLoading states: {}\nTwo lines tall: {}\nSpinners: {}", one, cli_kit::names().join(", "), TOYS.join(", "), SPINNERS.iter().map(|s| s.name).collect::<Vec<_>>().join(", "));
                std::process::exit(1)
            }
        },
    };
    let mut out = std::io::stdout();
    if !out.is_terminal() {
        println!("{}", names.iter().map(|n| row(n, if TOYS.contains(n) { 4.0 } else { 0.0 })).collect::<Vec<_>>().join("\n"));
        return;
    }
    let (t0, mut up) = (Instant::now(), 0);
    loop {
        let t = t0.elapsed().as_secs_f64();
        let lines: Vec<String> = names.iter().flat_map(|n| row(n, t).split('\n').map(String::from).collect::<Vec<_>>()).collect();
        let head = if up > 0 { format!("\x1b[{}A\r", up) } else { "\n".to_string() };
        let _ = write!(out, "{}{}\x1b[J", head, lines.iter().map(|l| format!("{}\x1b[K\n", l)).collect::<String>());
        let _ = out.flush();
        up = lines.len();
        std::thread::sleep(Duration::from_millis(33));
    }
}
