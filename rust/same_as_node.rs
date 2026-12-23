// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// Draws 61,632 frames, every bar at four widths, and checks them against the same frames from the Node version (bars.js).
// CLI_KIT_FRAMES=frames.txt cargo test   also writes the frames to a file, to compare line by line.
// The ten two-line ones are checked the same way against toys.js: 4,220 frames.
use cli_kit::{bar_with, frame, names, spinner, toy_with, SPINNERS, TOYS};

const NODE: u64 = 0x8c163975287ae250;

#[test]
fn bars_match_node() {
    let mut lines = Vec::new();
    for n in names() {
        for w in [20, 21, 26, 31] {
            for i in 0..=100 {
                for f in [0, 7, 33, 90] {
                    lines.push(bar_with(n, i as f64 / 100.0, w, f, 0.0, true));
                }
            }
            for h in [0.05, 0.16, 0.2, 0.32, 0.4, 0.47, 0.6, 0.9] {
                for f in [0, 5, 12] {
                    lines.push(bar_with(n, 1.0, w, f, h, true));
                }
            }
        }
    }
    let text = lines.join("\n");
    if let Ok(path) = std::env::var("CLI_KIT_FRAMES") {
        std::fs::write(path, &text).unwrap();
    }
    let mut hash: u64 = 0xcbf29ce484222325;
    for b in text.bytes() {
        hash = (hash ^ b as u64).wrapping_mul(0x100000001b3);
    }
    assert_eq!(lines.len(), 61632);
    assert_eq!(hash, NODE, "a bar draws differently from bars.js");
}

const NODE_TOYS: u64 = 0x67fafdf01ce32f87;

#[test]
fn toys_match_node() {
    let mut lines = Vec::new();
    for n in TOYS {
        for i in 0..=100 {
            for f in [0, 7, 33, 90] {
                lines.push(toy_with(n, i as f64 / 100.0, f, 0.0, true).unwrap().join("\n"));
            }
        }
        for h in [0.05, 0.2, 0.4, 0.6, 0.9, 1.0] {
            for f in [0, 5, 12] {
                lines.push(toy_with(n, 1.0, f, h, true).unwrap().join("\n"));
            }
        }
    }
    let text = lines.join("\n");
    if let Ok(path) = std::env::var("CLI_KIT_TOY_FRAMES") {
        std::fs::write(path, &text).unwrap();
    }
    let mut hash: u64 = 0xcbf29ce484222325;
    for b in text.bytes() {
        hash = (hash ^ b as u64).wrapping_mul(0x100000001b3);
    }
    assert_eq!(lines.len(), 4220);
    assert_eq!(hash, NODE_TOYS, "a toy draws differently from toys.js");
}

#[test]
fn toys_are_22_wide() {
    for n in TOYS {
        for row in toy_with(n, 0.37, 11, 0.0, false).unwrap() {
            assert_eq!(row.chars().count(), 22, "{}", n);
        }
    }
    assert!(toy_with("nope", 0.5, 0, 0.0, true).is_none());
}

#[test]
fn spinners_are_all_here() {
    assert_eq!(SPINNERS.len(), 23);
    assert_eq!(frame("searching", 250), "··●·");
    assert_eq!(spinner("done").unwrap().frames, ["✔"]);
    assert!(spinner("nope").is_none());
}

#[test]
fn plain_text_has_the_width_you_asked_for() {
    for n in names() {
        for w in [20, 26, 40] {
            assert_eq!(bar_with(n, 0.37, w, 11, 0.0, false).chars().count(), w, "{} at {}", n, w);
        }
    }
}
