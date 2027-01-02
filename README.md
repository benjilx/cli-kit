<p align="center"><img src="previews/banner.webp" width="100%" alt="cli-kit: 300+ UI and UX assets for the terminal. Loaders, spinners, agent states, controls, and games. Try it with npx github:benjilx/cli-kit bones"></p>

<p align="center">
  <a href="#try-it">Try it</a> ·
  <a href="#whats-inside">What's inside</a> ·
  <a href="#use-it-in-your-project">Use it in your project</a> ·
  <a href="#agents">Agents</a> ·
  <a href="#spinners">Spinners</a> ·
  <a href="#controls">Controls</a>
</p>

300+ UI and UX assets for the terminal: agent states, progress bars, spinners, loaders, visual effects, minigames, and more. Put one around a command you already run, or copy one piece into your own project. It works in Python (with or without tqdm), Node, Rust, Plop, and shell scripts, though the newer pieces are in Python and Node only.

Made by Benji, [@benjix](https://x.com/benjix) on X.

<table>
<tr><td width="50%" align="center"><a href="#glitch-spinners"><img src="previews/glitch.gif" width="100%" alt="Six glitch spinners: two eyes read, teeth grind, fingers drum, a fly buzzes, two live wires spark, and a phone rings"></a><br><sub>Glitch spinners</sub></td><td width="50%" align="center"><a href="#galaxy-download"><img src="previews/galaxy-tall.gif" width="100%" alt="A download in a terminal, drawn as a flight through the stars. The stars stretch into lines as it speeds up, drift while the connection is lost, and end at a turning galaxy"></a><br><sub>CLI galaxy</sub></td></tr>
</table>

## Try it

With [Node](https://nodejs.org), and nothing to install:

```bash
npx github:benjilx/cli-kit bones
```

Put a command after it, and it runs until the command is done:

```bash
npx github:benjilx/cli-kit bones writing npm test
```

### Take just one piece

Every piece can be downloaded on its own. This copies one into a folder named `cli-kit`, with only the files it needs:

```bash
npx github:benjilx/cli-kit add limits
node cli-kit/limits.js
```

- **`npx github:benjilx/cli-kit add`** lists every piece. The name of one bar, toy, or spinner works too, such as `hearts` or `thinking`, and it comes in the file with the others like it.
- **To pick the folder,** put it at the end: `add limits src/ui`. It never writes over a file you changed.
- **In Python,** `cli_kit.py` is one file with everything in it, so that is the only one to copy.

### Watch them

```bash
git clone https://github.com/benjilx/cli-kit
cd cli-kit
python3 cli_kit.py
```

`python3 cli_kit.py spinners` shows the spinners, `python3 cli_kit.py tqdm` shows the tqdm bars, `python3 cli_kit.py zoo` shows the animals, `python3 cli_kit.py toys` shows the two-line ones, and `python3 cli_kit.py hearts` shows just one. Got Node instead? Use `node bars.js`, `node toys.js`, and `node spinners.js`. Got Rust? Use `cargo run --example watch`. Press Ctrl-C to stop.

## What's inside

| For | Pieces |
| :-- | :-- |
| **[Agents](#agents)** | [Skeleton agents](#skeleton-agents), [Glitch agents](#glitch-agents), [Agents running](#agents-running), [Agent X-ray](#agent-x-ray), [Agent star map](#agent-star-map), [Glitch usage](#glitch-usage), [Project usage](#project-usage), [Usage meter](#a-usage-meter-for-agents), [Permission card](#a-permission-card-for-agents), [Question card](#a-question-card-for-agents), [Status line](#a-status-line-for-agents), [A subagent tree](#a-subagent-tree), [An agent receipt](#an-agent-receipt), [Thinking that folds](#thinking-that-folds), [Compacting, quite literally](#compacting-quite-literally) |
| **[Spinners](#spinners)** | [34 agent spinners](#34-agent-spinners), [Glitch spinners](#glitch-spinners), [Glitch animals](#glitch-animals), [Twelve more glitch animals](#twelve-more-glitch-animals), [Glitch safari](#glitch-safari), [Dev tool loaders](#dev-tool-loaders), [Glitch creatures](#glitch-creatures), [Action spinners](#action-spinners), [Eight that show the job](#eight-spinners-that-show-what-the-job-is-doing), [The cursor is the loader](#the-cursor-is-the-loader), [Make your own spinner](#make-your-own-spinner) |
| **[Loaders and progress bars](#loaders-and-progress-bars)** | [24 loading states](#24-loading-states), [10 animals](#10-animals), [10 that are two lines tall](#10-that-are-two-lines-tall), [12 tqdm bars](#12-tqdm-bars), [Twelve of blocks, dots, and lines](#twelve-loaders-made-of-blocks-dots-lines-and-color), [Six more loaders](#six-more-loaders), [Six loaders in blood red](#six-loaders-in-blood-red), [Space loaders](#space-loaders), [Planets](#planets), [Optical illusions](#optical-illusions), [12 Christmas loaders](#12-christmas-loaders), [Elevator loader](#elevator-loader), [The window is the progress bar](#the-window-is-the-progress-bar) |
| **[Uploads, downloads, and errors](#uploads-downloads-and-errors)** | [Upload states](#upload-states), [Download states](#download-states), [Error states](#error-states), [Success states](#success-states), [Download waves](#download-waves), [Galaxy download](#galaxy-download), [Unzip, quite literally](#unzip-quite-literally) |
| **[Controls](#controls)** | [Glitch controls](#glitch-controls), [Liquid metal controls](#liquid-metal-controls), [Controls for the terminal](#controls-for-the-terminal), [Four more controls](#four-more-controls-and-two-that-got-better), [Pick one from a list](#pick-one-from-a-list), [Dark mode on a pull cord](#dark-mode-on-a-pull-cord) |
| **[Commands you already use](#commands-you-already-use)** | [Glitch git](#glitch-git), [Git log as a subway map](#git-log-as-a-subway-map), [git push as a rocket launch](#git-push-as-a-rocket-launch), [ping as a heart monitor](#ping-as-a-heart-monitor), [cat, quite literally](#cat-quite-literally), [rm -rf, with a fuse](#rm--rf-with-a-fuse), [Disk bubbles](#disk-bubbles), [Toss it in the bin](#toss-it-in-the-bin), [A globe for network requests](#a-globe-for-network-requests), [Autocorrect for the command line](#autocorrect-for-the-command-line) |
| **[Slow commands](#slow-commands)** | [Terminal tabs](#terminal-tabs), [A crowd for your tests](#a-crowd-for-your-tests), [A toaster for slow commands](#a-toaster-for-slow-commands), [Commands as a checklist](#commands-as-a-checklist), [Parallel bars](#parallel-bars), [A waterfall](#a-waterfall), [A departure board](#a-departure-board), [An aquarium for slow commands](#an-aquarium-for-slow-commands) |
| **[Text and charts](#text-and-charts)** | [12 ways to print a line](#12-ways-to-print-a-line), [Thermal typing](#thermal-typing), [Charts](#charts) |
| **[Games and fun](#games-and-fun)** | [Play snake while the install runs](#play-snake-while-the-install-runs), [Play breakout while your tests run](#play-breakout-while-your-tests-run), [A game while it builds](#a-game-while-it-builds), [Multiplayer terminal](#multiplayer-terminal), [A pet on your prompt](#a-pet-on-your-prompt), [The weather, in the window](#the-weather-in-the-window), [It's snowing in the terminal](#its-snowing-in-the-terminal), [Sunset terminal](#sunset-terminal), [Your day in the terminal, as a map](#your-day-in-the-terminal-as-a-map), [A Christmas tree](#a-christmas-tree) |

## Use it in your project

### Python

Copy `cli_kit.py` into your project, or install it:

```bash
python3 -m pip install git+https://github.com/benjilx/cli-kit
```

If that says the environment is externally managed, make one first with `python3 -m venv .venv && source .venv/bin/activate`, or copy the file.

**With tqdm.** It takes everything tqdm takes, plus a `style`:

```python
from cli_kit import tqdm

for x in tqdm(items, style='hearts'):
    work(x)
```

**12 bars that are plain tqdm.** These don't need this kit at all. Each one is a string that tqdm already accepts, so you can copy it from the [list](#12-tqdm-bars):

```python
from tqdm import tqdm

for x in tqdm(items, ascii='☆★'):
    work(x)
```

Or use the name, and mix them with everything else here:

```python
from cli_kit import tqdm, TQDM

for x in tqdm(items, style='stars'):
    work(x)

TQDM['stars']   # '☆★'
```

**Without tqdm:**

```python
from cli_kit import track

for x in track(items, 'popcorn'):
    work(x)
```

**A spinner while something runs:**

```python
from cli_kit import spin

with spin('searching', 'the docs', done='Found it'):
    search()
```

**Only the text,** to print yourself:

```python
from cli_kit import bar

print('\r' + bar('battery', done / total), end='', flush=True)
```

### Node

```bash
npm install benjilx/cli-kit
```

```js
import { track, spin, bar } from 'cli-kit';
// or: const { track, spin, bar } = require('cli-kit');

// a bar around a loop
for await (const file of track(files, 'hearts')) await upload(file);

// a spinner while something runs
const stop = spin('searching', 'the docs');
await search();
stop('Found it');

// only the text, to print yourself
process.stdout.write('\r' + bar('battery', done / total));
```

It isn't on the npm or PyPI sites, so use the install lines above exactly as they are.

### Rust

```bash
cargo add --git https://github.com/benjilx/cli-kit
```

```rust
use cli_kit::{bar, spin, track};

// a bar around a loop
for file in track(files, "hearts") {
    upload(file);
}

// a spinner while something runs
let s = spin("searching", "the docs");
search();
s.stop("Found it");

// only the text, to print yourself
eprint!("\r{}", bar("battery", done as f64 / total as f64));
```

It has no dependencies, and every bar draws the same characters as the Python and Node versions. `s.fail("Not found")` ends a spinner with a cross, and `track(files, "hearts").width(40)` makes a wider bar. To watch them all, clone the repo and run `cargo run --example watch`.

Already using indicatif? Hand it the frames: `cli_kit::spinner("searching").unwrap().frames` goes into `tick_strings`, and `.interval` is the speed in milliseconds.

### Plop

For [Plop](https://plopjs.com) 3 and 4. In the project with your plopfile:

```bash
npm install --save-dev plop benjilx/cli-kit
```

```js
// plopfile.mjs
import cliKit from 'cli-kit/plop';

export default async function (plop) {
  const { track, spin } = await cliKit(plop, { spinner: 'writing' });

  plop.setGenerator('component', {
    prompts: [{ type: 'input', name: 'name', message: 'Component name?' }],
    actions: [
      { type: 'add', path: 'src/{{name}}.js', template: 'export const {{name}} = () => null;\n' },

      // a loading state during a slow step
      async () => {
        for await (const file of track(files, 'hearts')) await copy(file);
        return 'files copied';
      },

      // a different spinner from here on
      async () => {
        spin('installing', 'packages');
        await install();
        return 'packages installed';
      },
    ],
  });
}
```

`files`, `copy`, and `install` stand for your own. Plop writes most files instantly, so you'll see the spinner on steps that take a moment. In a CI run, or with `--no-progress`, nothing animates.

### Terminal and shell scripts

After either install, put a spinner around any command. It shows the command's output at the end, and passes on whether it worked:

```bash
cli-kit run installing -- brew install ffmpeg
```

With npm, write `npx cli-kit` instead of `cli-kit`. With nothing installed, `python3 cli_kit.py` works the same way.

A bar in a shell script:

```bash
for i in $(seq 0 5 100); do
  printf '\r%s %s%%' "$(cli-kit bar hearts $i)" "$i"
  sleep 0.1
done
echo
```

### Anything else

`spinners.json` has every frame and its speed in milliseconds, so the spinners work in any language.

### Good to know

- Bars are 26 characters wide unless you pass a width. Use 20 or more. `almost` and `decode` spell out a sentence, so they look best at 26.
- The two-line ones are 22 characters wide and drawn in braille dots, which Terminal, iTerm, VS Code, and Windows Terminal all show. Two of them, the candy cane and the reindeer, use red.
- In a log file or a CI run, `track`, `spin`, and `cli-kit run` don't animate, so your logs stay clean. tqdm still prints its progress, as it always does.
- Python 3.8 or newer. Rust 1.70 or newer. Tested with Python 3.9, Node 26, and Rust 1.100.

## Agents

What your agent is doing, what it costs, and what it needs from you.

### Skeleton agents

A skeleton for each thing your agent does: `thinking`, `reading`, `writing`, `searching`, `waiting`, and `finishing`. It taps its skull until a light comes on, bony fingers type a page, a glass goes over the text until it finds gold, a spider moves in while it waits for you, and it drops the mic at the end.

```bash
cli-kit bones
cli-kit bones writing npm test
```

<p align="center"><img src="previews/bones.gif" width="480" alt="Six agent states in a terminal, one under the other, each with its name on top. A skeleton taps its skull, reads a book, types, looks for something with a magnifying glass, waits under a cobweb next to a red spider, and sings into a microphone, until all six are done and it puts on sunglasses"></p>

- **Put a name and then any command.** When it is done, the light comes on, the book shuts, the page comes up, or the mic drops.
- **If it fails,** the skeleton is gone at once, you see everything the command printed, and the exit code is the command's own.
- **See all six** with `cli-kit bones`.

In code, `bonesLines('waiting', seconds, { text: 'Can I push?', said: 'You said yes', end })` gives the three lines to draw. In Python it is `bones_lines`.

### Glitch agents

Six ways to show what your agent is doing: `thinking`, `searching`, `writing`, `running`, `asking`, and `done`. Static pours out of an open head, a flashlight looks for the file, and a fist knocks on the glass when it needs you.

```bash
cli-kit working searching npm test
```

<p align="center"><img src="previews/working.gif" width="480" alt="Six agent states in a terminal, one under the other, each with its name on top. A head pours out static, a flashlight sweeps the dark, a hand writes until the pencil snaps, legs run, a fist knocks on the glass, and a hand holds a microphone, until all six are done and the microphone drops"></p>

- **Put a name and then any command.** When it is done, the light finds the file, the runner reaches the flag, or the mic drops.
- **If it fails,** you see everything it printed, and the exit code is the command's own.
- **See all six** with `cli-kit working`.

In code, `workingLines('asking', seconds, { text: 'Can I push?', said: 'You said yes', end })` gives the three lines to draw. In Python it is `working_lines`.

### Agents running

Who is running right now. Each coding agent gets a face in its own color that pops up when it starts and ducks when it is done, and a clock for how long it has been going.

```bash
cli-kit running
```

<p align="center"><img src="previews/running.gif" width="480" alt="A terminal running cli-kit running: three faces made of dots look over a line, green, orange, and blue, and more pop up as agents start. Under them it says how many agents are running, and lists each one in its own color with how long it has been going"></p>

- **It knows** Claude Code, Codex, Grok Build, OpenCode, Gemini CLI, Antigravity, Aider, and Amp.
- **It looks at the list of programs on your computer** every two seconds. Nothing is sent anywhere.
- **A helper that an agent started** does not count as one more agent.
- **In a script,** it prints one line for each agent.
- It works on macOS and Linux.

In code, `runningRead()` gives the list, `runningStep(state, list, dt)` moves the faces, and `runningLines(seconds, list, state)` gives the lines to draw. In Python they are `running_read`, `running_step`, and `running_lines`.

### Agent X-ray

The coding agents running on this computer, under an X-ray. A heart slows down as the session limit runs out, and stops at zero.

```bash
cli-kit xray
```

<p align="center"><img src="previews/xray.gif" width="480" alt="Five skeletons in a terminal, one for each coding agent, each in its own color with a red heart beating in its ribs. A blue line scans across and shows the bones. Beside each one is how much of its session limit is left and when it resets. The last one runs out, and its heart stops"></p>

- **Codex** saves its limit on this computer, so it just works.
- **Claude Code** tells only its status line, so turn that on once: `cli-kit statusline --setup`. The last percent and reset time are kept in `~/.cache/cli-kit/limits.json`, and nothing else.
- **Every other agent** does not say its limit. You see how long it has been going, and its heart beats faster while it works. The numbers in the picture are samples.
- **Nothing is sent anywhere.** It works on macOS and Linux.

In code, `xrayRead()` says who is running and how much each has left, `xrayStep(state, agents, seconds)` beats the hearts, and `xrayLines(state, agents)` gives the lines to draw. In Python they are `xray_read`, `xray_step`, and `xray_lines`.

### Agent star map

The files your agent opens, as stars. A line follows it from one to the next, and the ones it changes turn gold.

```bash
cli-kit stars
```

<p align="center"><img src="previews/stars.gif" width="480" alt="A star map in a terminal. A line moves from file to file as an agent reads them, each file is a small blue star with its name beside it, and the ones it changes turn gold. At the bottom it counts the files, and at the end it says done"></p>

- **Run it in a second window,** in the folder Claude Code is working in. It starts with the last ten files and follows along from there.
- **Two files with the same name** show their folder, like `cart/index.ts` and `auth/index.ts`. The rest stay short.
- **No agent running?** `cli-kit stars --demo` plays a made-up one.
- **It reads only the names of the files,** from the log Claude Code keeps on your computer. Nothing is sent anywhere.
- It needs a window 47 wide and 31 high, and it follows Claude Code only.
- The `stars` progress bar is still here, under [12 tqdm bars](#12-tqdm-bars). To watch it, run `cli-kit tqdm`.

In code, `starsTouch(state, { name, edit })` adds a file, `starsStep(state, seconds)` moves the map, and `starsLines(state)` gives the 30 lines to draw, so it works with any agent. In Python they are `stars_touch`, `stars_step`, and `stars_lines`.

### Glitch usage

Six gauges for agents: `context`, `tokens`, `cost`, `rate`, `left`, and `agents`. A jar fills with eyes, a mouth eats coins, a bill burns for every dollar, a hand squeezes a hose shut, a fuse burns down, and there is one more shadow on the wall for each agent.

```bash
cli-kit limits
cli-kit limits context 62
```

<p align="center"><img src="previews/limits.gif" width="480" alt="Six gauges in a terminal, one under the other, each with its name on top. More figures join a row, a mouth eats coins, a fuse burns down to a bomb, a hand squeezes a hose until the limit resets, a dollar bill burns, and a jar fills with eyes"></p>

To see your real numbers in Claude Code, make one your status line, in `~/.claude/settings.json`:

```json
"statusLine": { "type": "command", "command": "cli-kit limits context", "refreshInterval": 1 }
```

- **It works for `context`, `tokens`, `cost`, `rate`, and `left`.** The last two are your five-hour limit and when it resets. If Claude Code has not sent a number yet, it says so.
- **`agents` needs a number from you,** because Claude Code does not send one.
- **With no number,** `cli-kit limits` shows all six with made-up ones.

In code, `limitsLines('context', seconds, 62)` gives the three lines to draw. In Python it is `limits_lines`.

### Project usage

Where your Claude Code tokens went today. Each project is a mouth eating coins, and the hungriest is the biggest.

```bash
cli-kit where
```

<p align="center"><img src="previews/where.gif" width="480" alt="Five projects in a terminal, one under the other, each with its name on top. Next to each is a mouth eating gold coins, its share of the day in percent, and its tokens. The day's total is at the bottom"></p>

- **It counts from the sessions Claude Code saves on your computer.** Nothing is sent anywhere.
- **What counts** is input, output, and what was written to the cache. What was read back from the cache does not.
- **A git worktree** counts as the repo it came from.
- **In a script,** it prints one line for each project.

In code, `whereRead()` gives the list and `whereLines(seconds, list)` gives the lines to draw. In Python they are `where_read` and `where_lines`.

### A usage meter for agents

How much of your plan the agent has used, in big digits, the way a taxi shows the fare. It is green, turns yellow past 50%, and red past 80%. The time until the plan resets sits under it, and each step shows what it added. It can show dollars too.

<p align="center"><img src="previews/meter.gif" width="420" alt="A terminal where an agent fixes a login bug: a box titled USAGE METER counts from 47% to 54% in big digits and turns from green to yellow, with resets in 2 h 13 m under it, and four steps listed below with the percent each one added"></p>

```sh
cli-kit meter
cli-kit meter --cost
python3 cli_kit.py meter
node meter.js
```

Under your own agent, in Node:

```js
const { meterStart } = require('cli-kit');
const m = meterStart({ percent: 47, resets: 8043 });
m.step('Read auth.js');
m.add({ percent: 1 });
m.stop();
```

And in Python:

```python
from cli_kit import Meter
m = Meter(percent=47, resets=8043)
m.step('Read auth.js')
m.add(percent=1)
m.stop()
```

You start it with the percent of the plan used so far and the seconds until it resets, and that time counts down by the real clock. `step` begins a step and finishes the one before it. `add` counts what was just used, and it also goes on the step that is running. `stop` gives the totals back.

For dollars, start it with nothing and add costs: `meterStart()` then `m.add({ tokens: 680, cost: 0.02 })` in Node, `Meter()` then `m.add(tokens=680, cost=0.02)` in Python. `cli-kit meter --cost` shows that one.

You pass the numbers in: it does not know anyone's plan or any model's prices, so your agent tool has to tell it.

For the picture alone, `meter({ percent: 54, resets: 8036, seconds: 6 })` in Node and `meter(percent=54, resets=8036, seconds=6)` in Python give the lines back, and `cost` in place of `percent` gives the dollar one. `title` changes the words on the box.

### A permission card for agents

The agent wants to do something, and you choose: Allow once, Always allow, or No.

<p align="center"><img src="previews/allow.gif" width="420" alt="A terminal where an agent asks to run git push origin main in a bordered card with three choices; the arrow moves to Always allow, and the card folds into one line"></p>

```sh
cli-kit allow git push origin main
cli-kit allow --who claude --what "delete a file" notes.txt
python3 cli_kit.py allow git push origin main
```

```
╭─ Permission ──────────────────────────╮
│ agent wants to run a command          │
│                                       │
│   git push origin main                │
│                                       │
│ ❯ Allow once                          │
│   Always allow                        │
│   No                                  │
╰───────────────────────────────────────╯
```

Up and down move, Enter chooses, and `y`, `a`, and `n` choose straight away. Esc is a no, and so is having no terminal to ask in. It prints `once`, `always`, or `no`, and the exit code is 0 for a yes and 1 for a no. When you answer, the card folds into one line.

In code it is `await allowRun({ who: 'agent', what: 'run a command', detail: 'git push origin main' })` in Node and `allow_run('agent', 'run a command', 'git push origin main')` in Python. Remembering an "always" is yours to do: this only asks.

### A question card for agents

For when the agent's ask is not a yes or a no. It asks, you pick one of its choices, or you type something else.

<p align="center"><img src="previews/ask.gif" width="420" alt="A terminal where an agent asks which sign-in to add in a bordered card with two choices and a last row, Something else; the arrow moves to the last row, magic link by email is typed, and the card folds into one line"></p>

```sh
cli-kit ask "Which sign-in should I add?" "Email and password" "Google"
python3 cli_kit.py ask "Which sign-in should I add?" "Email and password" "Google"
```

```
╭─ Question ────────────────────────────╮
│ Which sign-in should I add?           │
│                                       │
│   Email and password                  │
│   Google                              │
│ ❯ magic link█                         │
╰───────────────────────────────────────╯
```

Up and down move and Enter chooses. The last row is always "Something else": move onto it and type your own answer. Esc leaves with nothing. It prints the answer, and when you answer, the card folds into one line. With no choices at all, it is a plain box to type in.

In code it is `await askRun({ question, options: ['Email and password', 'Google'] })` in Node and `ask_run(question, ['Email and password', 'Google'])` in Python: both give the answer back, or nothing if you left.

### A status line for agents

One line under your agent's prompt: a spinner, the model, how much of your plan is used and when it resets, and how full the context is. The meter is green, yellow past 50%, and red past 80%.

<p align="center"><img src="previews/statusline.gif" width="420" alt="A terminal running an agent with the cli-kit status line under the prompt: a spinner, the model name, a red meter at 81% of the plan, and context at 33%"></p>

```sh
cli-kit statusline --setup
cli-kit statusline --demo
python3 cli_kit.py statusline --setup
```

`--setup` prints the few lines to add to each agent's settings. For Claude Code it is this, in `~/.claude/settings.json`:

```json
"statusLine": { "type": "command", "command": "cli-kit statusline", "refreshInterval": 1 }
```

It works where the agent runs a command for its status line and hands it JSON: Claude Code, Grok Build, and the Antigravity CLI. It shows only what the agent sends, so with no plan numbers there is no meter and the cost shows in its place. In a narrow window the least needed parts drop off first. Pick another spinner by name: `cli-kit statusline streaming`.

Good to know: the spinner moves one step each time the agent asks for the line again, which is once a second at best. It is checked in a running Claude Code, Grok Build, and Antigravity CLI. Grok Build sends no plan numbers, so there the line is the model and the context. Codex takes a status line only through its experimental provider, OpenCode through a plugin, and T3 Code not at all, so they are not here yet.

In code, `statusline(data)` gives the line back, in Node (`const { statusline } = require('cli-kit')`) and in Python (`from cli_kit import statusline`).

### A subagent tree

<p align="center"><img src="previews/agents.gif" width="420" alt="A terminal running cli-kit agents: a tree titled Fix the checkout bug, where explore, fix, tests with its two children, and review each have a spinner, what they are doing, and a timer, and turn into green checks as they finish."></p>

An agent and the agents it started, as a live tree. Each one has its own spinner, what it is doing, and its time.

```sh
cli-kit agents
python3 cli_kit.py agents
```

```
◉ Fix the checkout bug                 5s
├─ ✔ explore     found the bug         2s
├─ ✔ fix         1 file changed        2s
├─ ◎ tests       running 12 tests      1s
│  ├─ ● unit     running               0s
│  └─ ◌ browser  running               0s
└─ · review      waiting
```

In code, keep a tree on the screen and change it as the work moves:

```js
const { agentsLive } = require('cli-kit');
const tree = agentsLive({ title: 'Fix the checkout bug' });
tree.set([{ name: 'explore', state: 'run', detail: 'reading cart.js', seconds: 2 }]);
tree.stop();
```

```python
from cli_kit import agents_live
with agents_live('Fix the checkout bug') as tree:
    tree.set([{'name': 'explore', 'state': 'run', 'detail': 'reading cart.js', 'seconds': 2}])
```

An agent is a name, a state (`run`, `done`, `fail`, or `wait`), a detail, its seconds, and `children`, a list of the same. For the lines alone, `agents({ title, agents, seconds, ms })` gives them back in Node, and `agents(title, agents, seconds)` in Python.

### An agent receipt

<p align="center"><img src="previews/receipt.gif" width="420" alt="A terminal running cli-kit receipt: a white paper receipt prints line by line with the time, tool calls, files, and tests of an agent's run, then the tokens with their prices, a total of $0.42, a barcode, and a torn edge."></p>

What a run took, printed as a paper receipt: the time, tool calls, files, and tests, then what the tokens cost, added up into a total.

```sh
cli-kit receipt
cli-kit receipt '{"title":"Fix the checkout bug","seconds":134,"cost":0.42}'
cat run.json | cli-kit receipt -
python3 cli_kit.py receipt
```

```
         AGENT RECEIPT
     Dec 26, 2026  3:18 PM

  Fix the checkout bug
  Fable 5.2
  ----------------------------
  Time                  2m 14s
  Tool calls                31
  Tests passed        12 of 12
  ----------------------------
  Tokens in    84,210    $0.25
  Tokens out    6,932    $0.17
  ----------------------------
  TOTAL                  $0.42
```

In a terminal it prints line by line, as dark text on white paper with a torn edge under it. Press Control-C while it prints and it cuts the paper there. Every field is optional, and a row is left off when its number is missing: `title`, `model`, `date`, `seconds`, `turns`, `tools`, `files`, `added`, `removed`, `tests` (passed and total), `tokensIn`, `tokensOut`, `costIn`, `costOut`, `cost`, and `items`, a list of your own rows. The total is `cost`, or the two token prices added up.

In code, `receipt(run)` gives the lines back, in Node (`const { receipt } = require('cli-kit')`) and in Python (`from cli_kit import receipt`). The keys are the same in both, so one JSON file works in either.

### Thinking that folds

<p align="center"><img src="previews/think.gif" width="420" alt="A terminal running cli-kit think: an agent's thinking streams in as dim text, four lines at a time, under a spinner and a timer, then folds into one line, Thought for 5s."></p>

An agent's thinking streams in as dim text, a few lines at a time, then folds into one line.

```sh
cli-kit think
cat notes.txt | cli-kit think -
python3 cli_kit.py think
```

```
◉ Thinking  4s
│ order is placed. The tests expect tax
│ once, at checkout. So the fix is to
│ take it out of cart.js and keep the one
│ in
```

```
▶ Thought for 5s
```

In code, write the text as it arrives, and it folds when you are done:

```js
const { thinkLive } = require('cli-kit');
const thinking = thinkLive();
thinking.write('The total is too high at checkout. ');
await thinking.done();
```

```python
from cli_kit import think_live
with think_live() as thinking:
    thinking.write('The total is too high at checkout. ')
```

For the lines alone, `think({ text, shown, seconds, fold })` gives them back in Node, and `think(text, shown, seconds, fold)` in Python. `shown` is how many characters have arrived, and `fold` goes from 0, open, to 1, the one line.

### Compacting, quite literally

When an agent compacts its context, the lines of the session are pressed into one, and the context bar drops with the press.

<p align="center"><img src="previews/compact.gif" width="420" alt="A terminal where twelve lines of an agent session are pressed between two plates into one line, Login fixed, 12 tests pass, while a context bar drops from 92% to 8%"></p>

```sh
cli-kit compact
your-log | cli-kit compact "Login fixed, 12 tests pass"
your-log | cli-kit compact "Login fixed, 12 tests pass" --from 92 --to 8
python3 cli_kit.py compact
```

It presses the lines you pipe in into the one line you give it. The summary is yours to write, or your model's: this only draws the press. `--from` and `--to` are how full the context is before and after.

In code it is `await compactRun({ lines, summary, from: 0.92, to: 0.08 })` in Node and `compact_run(lines, summary, start=0.92, end=0.08)` in Python. For the picture alone, `compact({ lines, summary, progress: 0.5 })` and `compact(lines, summary, progress=0.5)` give the lines back, with progress from 0 to 1.

## Spinners

For when you do not know how long it will take.

### 34 agent spinners

<p align="center">
<img src="previews/spinners-1.gif" width="49%" alt="Agent spinners: thinking, searching, reading, writing, installing, compiling, running tests, retrying, thinking deeper, waiting for you, deploying, and done">
<img src="previews/spinners-2.gif" width="49%" alt="Agent spinners: planning, random selection, streaming, spinning up, undoing, handing off, compacting, reviewing, connecting, finding the bug, rate limited, and done">
<img src="previews/spinners-3.gif" width="49%" alt="Eleven more agent spinners: delegating, calling tools, asking to run, clicking, remembering, fixing conflicts, sleeping, spending, going in circles, double-checking, and listening">
</p>

| Preview | Code |
| :-- | :-- |
| <img src="previews/spinners/thinking.gif" width="237" alt="Thinking spinner"> | `spin('thinking')` |
| <img src="previews/spinners/searching.gif" width="237" alt="Searching spinner"> | `spin('searching')` |
| <img src="previews/spinners/reading.gif" width="237" alt="Reading spinner"> | `spin('reading')` |
| <img src="previews/spinners/writing.gif" width="237" alt="Writing spinner"> | `spin('writing')` |
| <img src="previews/spinners/installing.gif" width="237" alt="Installing spinner"> | `spin('installing')` |
| <img src="previews/spinners/compiling.gif" width="237" alt="Compiling spinner"> | `spin('compiling')` |
| <img src="previews/spinners/runningTests.gif" width="237" alt="Running tests spinner"> | `spin('runningTests')` |
| <img src="previews/spinners/retrying.gif" width="237" alt="Retrying spinner"> | `spin('retrying')` |
| <img src="previews/spinners/thinkingDeeper.gif" width="237" alt="Thinking deeper spinner"> | `spin('thinkingDeeper')` |
| <img src="previews/spinners/waitingForYou.gif" width="237" alt="Waiting for you spinner"> | `spin('waitingForYou')` |
| <img src="previews/spinners/deploying.gif" width="237" alt="Deploying spinner"> | `spin('deploying')` |
| <img src="previews/spinners/planning.gif" width="237" alt="Planning spinner"> | `spin('planning')` |
| <img src="previews/spinners/randomSelection.gif" width="237" alt="Random selection spinner"> | `spin('randomSelection')` |
| <img src="previews/spinners/streaming.gif" width="237" alt="Streaming spinner"> | `spin('streaming')` |
| <img src="previews/spinners/spinningUp.gif" width="237" alt="Spinning up spinner"> | `spin('spinningUp')` |
| <img src="previews/spinners/undoing.gif" width="237" alt="Undoing spinner"> | `spin('undoing')` |
| <img src="previews/spinners/handingOff.gif" width="237" alt="Handing off spinner"> | `spin('handingOff')` |
| <img src="previews/spinners/compacting.gif" width="237" alt="Compacting spinner"> | `spin('compacting')` |
| <img src="previews/spinners/reviewing.gif" width="237" alt="Reviewing spinner"> | `spin('reviewing')` |
| <img src="previews/spinners/connecting.gif" width="237" alt="Connecting spinner"> | `spin('connecting')` |
| <img src="previews/spinners/findingTheBug.gif" width="237" alt="Finding the bug spinner"> | `spin('findingTheBug')` |
| <img src="previews/spinners/rateLimited.gif" width="237" alt="Rate limited spinner"> | `spin('rateLimited')` |
| <img src="previews/spinners/delegating.gif" width="237" alt="Delegating spinner"> | `spin('delegating')` |
| <img src="previews/spinners/callingTools.gif" width="237" alt="Calling tools spinner"> | `spin('callingTools')` |
| <img src="previews/spinners/askingToRun.gif" width="237" alt="Asking to run spinner"> | `spin('askingToRun')` |
| <img src="previews/spinners/clicking.gif" width="237" alt="Clicking spinner"> | `spin('clicking')` |
| <img src="previews/spinners/remembering.gif" width="237" alt="Remembering spinner"> | `spin('remembering')` |
| <img src="previews/spinners/fixingConflicts.gif" width="237" alt="Fixing conflicts spinner"> | `spin('fixingConflicts')` |
| <img src="previews/spinners/sleeping.gif" width="237" alt="Sleeping spinner"> | `spin('sleeping')` |
| <img src="previews/spinners/spending.gif" width="237" alt="Spending spinner"> | `spin('spending')` |
| <img src="previews/spinners/goingInCircles.gif" width="237" alt="Going in circles spinner"> | `spin('goingInCircles')` |
| <img src="previews/spinners/doubleChecking.gif" width="237" alt="Double-checking spinner"> | `spin('doubleChecking')` |
| <img src="previews/spinners/listening.gif" width="237" alt="Listening spinner"> | `spin('listening')` |
| <img src="previews/spinners/done.gif" width="237" alt="Done spinner"> | `spin('done')` |

### Glitch spinners

Six spinners that twitch and tear: `eyes`, `teeth`, `fingers`, `fly`, `wires`, and `call`. The eyes read your code, the fingers drum on the desk until the coffee jumps, and the phone keeps ringing until the job is done.

```bash
cli-kit glitch eyes npm test
```

<p align="center"><img src="previews/glitch.gif" width="480" alt="Six glitch spinners in a terminal, one under the other, each with its name on top. Two eyes read, teeth grind, a hand drums its fingers next to a coffee cup, a fly buzzes around, two live wires spark, and a phone rings, until all six are done"></p>

- **Put a name and then any command.** When it is done, the eyes shut, one tooth turns gold, the hand gives a thumbs up, the fly gets swatted, the wires connect, or someone picks up.
- **If it fails,** you see everything it printed, and the exit code is the command's own.
- **See all six** with `cli-kit glitch`.

In code, `glitchLines('eyes', seconds, { end, text, said })` gives the three lines to draw. In Python it is `glitch_lines`.

### Glitch animals

Six animals that run around while you wait: `cheetah`, `bat`, `shark`, `python`, `frog`, and `spider`. The cheetah breaks the tape, the bat hangs up its wings, the shark gets its fish, the python coils up, the frog finally catches the fly, and the spider sits down in its web.

```bash
cli-kit animals
cli-kit animals cheetah npm test
```

<p align="center"><img src="previews/animals.gif" width="480" alt="Six glitch animals in a terminal, one under the other, each with its name on top. A cheetah gallops, a bat flaps, a shark leaps after a fish, a python slithers over itself, a frog jumps after a fly, and a spider spins a web"></p>

- **It runs your command,** and the animal stops when the command is done. You get the command's own exit code back.
- **If it fails,** the animal is gone at once and you see what the command printed.
- **See all six** with `cli-kit animals`.

In code, `animalLines('cheetah', seconds, { end, text, said })` gives the three lines to draw. In Python it is `animal_lines`.

### Twelve more glitch animals

Twelve more that run around while you wait: `dog`, `octopus`, `trex`, `crab`, `ostrich`, `chameleon`, `monkey`, `kangaroo`, `beaver`, `cat`, `elephant`, and `penguin`. The dog chases its own tail and gets it, the T. rex roars in your face, the ostrich puts its head in the sand, the kangaroo catches parcels in its pouch, the beaver builds a dam, the cat pushes your files off a shelf, and the penguin slides by with a box on its back.

```bash
cli-kit critters
cli-kit critters kangaroo npm install
```

<p align="center"><img src="previews/critters.gif" width="560" alt="Twelve more glitch animals in a terminal, two side by side, each with its name and what it is doing on top. A dog chases its tail, a T. rex stomps up and roars, a crab runs sideways, a monkey swings from branch to branch, a kangaroo catches parcels in its pouch, a beaver builds a dam, a cat pushes files off a shelf, and a penguin slides on its belly"></p>

- **It runs your command,** and the animal stops when the command is done. You get the command's own exit code back.
- **If it fails,** the animal is gone at once and you see what the command printed.
- **All twelve at once** need a window 63 wide and 36 high. In a smaller one you see six, and then the other six.

In code, `critterLines('dog', seconds, { end, text, said })` gives the three lines to draw. In Python it is `critter_lines`.

### Glitch safari

And twelve more: `owl`, `ram`, `hippo`, `pufferfish`, `pelican`, `unicorn`, `alligator`, `armadillo`, `dragon`, `whale`, `hamster`, and `seal`. The owl turns its head all the way around, the ram runs into the edge of the window until it breaks, the alligator snaps up every ticket, the dragon burns your tokens, the whale is too big for the window, and the hamster's wheel has come loose.

```bash
cli-kit safari
cli-kit safari dragon npm test
```

<p align="center"><img src="previews/safari.gif" width="560" alt="Twelve glitch animals in a terminal, two side by side, each with its name and what it is doing on top. An owl turns its head, a ram hits a wall, a hippo comes up with its mouth open, a pelican dives for a fish, a unicorn runs with a rainbow behind it, an alligator snaps at tickets, a dragon breathes fire, a whale swims by in parts, and a seal balances a ball"></p>

- **It runs your command,** and the animal stops when the command is done. You get the command's own exit code back.
- **If it fails,** the animal is gone at once and you see what the command printed.
- **All twelve at once** need a window 63 wide and 36 high. In a smaller one you see six, and then the other six.

In code, `safariLines('owl', seconds, { end, text, said })` gives the three lines to draw. In Python it is `safari_lines`.

### Dev tool loaders

Ten loaders tied to the tools you use. Put `cli-kit tools` in front of a command, and the right one shows up: the gopher for Go, the robot for Android, the llama for Ollama.

```bash
cli-kit tools go build
cli-kit tools ./gradlew assembleDebug
cli-kit tools ollama pull llama3
```

<p align="center"><img src="previews/tools.gif" width="560" alt="Ten loaders in a terminal, two side by side, each with the tool it goes with. A gopher digs, a panda chops bamboo, a rabbit delivers letters, a dolphin jumps, a lobster swims backward, a green robot runs after its own head, a duck dives for a fish, a ghost comes and goes, a capybara sits in a hot spring with an orange on its head, and a llama spits"></p>

| Loader | Shows up for |
| --- | --- |
| `gopher` | `go` |
| `panda` | `python` or `python3`, when the script imports pandas |
| `rabbit` | `rabbitmqctl`, `rabbitmqadmin` |
| `dolphin` | `mysql -e`, `mysqldump` |
| `lobster` | `openclaw agent` |
| `robot` | `gradle`, `./gradlew`, `adb` |
| `duck` | `duckdb -c` |
| `ghost` | `ghostty` |
| `capybara` | `capy` |
| `llama` | `ollama` |

- **The words match the command.** `go test` says "Testing in Go" and then "Tests passed".
- **You still get the output.** What the command printed is shown when the loader is done, and you get the command's own exit code back.
- **If you type into it,** like `mysql` or `ollama run llama3`, it opens as usual with no loader.
- **Any of them, around any command:** `cli-kit tools gopher npm test`.
- **Your own words:** `cli-kit tools gopher --say "Compiling" --done "Shipped" make build`. `--say` and `--done` also work with `creatures`, `animals`, `critters`, `safari`, `glitch`, `working`, and `bones`.

In code, `toolLines('gopher', seconds, { end, text, said })` gives the three lines to draw, and `toolFor(['go', 'build'])` says which one goes with a command. In Python they are `tool_lines` and `tool_for`.

### Glitch creatures

Six creatures with a job to do: `zombie`, `yeti`, `mummy`, `cyclops`, `monster`, and `devil`. The zombies are processes that will not stop, the yeti freezes your versions, and the devil starts your daemon.

```bash
cli-kit creatures
cli-kit creatures zombie npm test
```

<p align="center"><img src="previews/creatures.gif" width="480" alt="Six glitch creatures in a terminal, one under the other, each with its name on top. Zombies climb out of the ground, a yeti throws snowballs, a mummy comes undone, a cyclops eats blocks, a monster smashes bugs with a club, and a devil laughs over the flames"></p>

- **It runs your command,** and the creature stops when the command is done. You get the command's own exit code back.
- **If it fails,** the creature is gone at once and you see what the command printed.

In code, `creatureLines('zombie', seconds, { end, text, said })` gives the three lines to draw. In Python it is `creature_lines`.

### Action spinners

Six spinners with something going on: `plane`, `coin`, `hypnosis`, `slots`, `siren`, and `chair`. A paper plane bounces off a cloud, and the reels just miss until the job is done.

```bash
cli-kit action slots npm test
```

<p align="center"><img src="previews/action.gif" width="560" alt="Six action spinners in a terminal, one under the other, each with its name on top. A paper plane bounces off a cloud, a coin flips, a spiral turns, three reels spin, a siren sweeps red and blue light, and an office chair runs in a wheel, until all six are done"></p>

- **Put a name and then any command.** The spinner runs until the command is done, and then the plane goes in, the coin lands on yes, or the reels line up.
- **If it fails,** you see everything it printed, and the exit code is the command's own.
- **Use your own words in code.** `const stop = actionSpin('siren', 'Production is down')` starts one, and `stop('Back up')` ends it. In Python it is `action_spin`.

### Eight spinners that show what the job is doing

Each one reacts to something real: what was found, how busy it is, how many jobs are running, or which step it's on.

```bash
cli-kit live
```

<p align="center"><img src="previews/live.gif" width="560" alt="Six spinners in one terminal window, each on its own job. A green radar sweeps and leaves a dot for each TODO it finds. A blue dot grows and shrinks like a breath while waiting for a server. A light blinks the step name in Morse code. Moons circle a planet, one per package being built. A metronome arm swings faster as requests per second rise. A die tumbles while files are formatted and lands on four. Each line ends in a green check mark."></p>

- **`radar`**: a sweep that leaves a fading dot for each thing found. Call `found()` when your code finds one.
- **`breath`**: one dot that grows and shrinks at a calm breath's pace.
- **`morse`**: blinks the name of the current step in real Morse code.
- **`orbit`**: one moon per job running at once.
- **`metronome`**: swings faster the busier the job is.
- **`dice`**: tumbles while it works and lands on the number of things done. Give `count` for several dice.
- **`pulse`**: a heartbeat line that stays flat while nothing answers, and beats each time something does. Call `found()` for each answer.
- **`lock`**: a combination lock with one dial per step. Each dial clicks into place when its step is done.

<p align="center"><img src="previews/live-more.gif" width="560" alt="Three spinners in one terminal window. A heartbeat line beats green each time a server answers. Three lock dials spin and click into place one at a time as test, build, and publish finish. Three dice tumble while files are formatted, then stop one after another. Each line ends on a green check."></p>

```js
const { liveSpin } = require('cli-kit');
const radar = liveSpin('radar', 'src/');
radar.found();                     // each time your code finds something
radar.stop('7 TODOs in 4 files');
```

`live(name, t, options)` gives one frame as text, if you draw it yourself. In Python: `with live_spin('radar', 'src/') as s:`.

### The cursor is the loader

Press Enter and the cursor itself becomes the loader: the block shrinks to a dot, rounds into a ring that turns while the command runs, and lands as a check.

```bash
cli-kit cursor npm run build
```

<p align="center"><img src="previews/cursor.gif" width="560" alt="A terminal where cli-kit cursor npm run build is run. The block cursor on the next line shrinks to a dot, becomes a small ring, half filled, that turns while two lines of build output print above it, and lands as a green check with done in 3s."></p>

- **The command's output prints as usual**, above the ring, and its exit code is passed on. A failure lands as a red `✘ failed after 2s, exit 1`.
- **One character wide.** It sits where the cursor was, so nothing on the screen moves.
- `cli-kit cursor` alone plays a three second sample. In Node and Python, `cursor(seconds)` gives the character to show.

### Make your own spinner

Draw the frames in the terminal and get the spinner back as JSON.

<p align="center"><img src="previews/make.gif" width="420" alt="A terminal running cli-kit make: the up arrow browses characters on each frame, so a dot becomes a square, a triangle, and a diamond as it moves, then Enter prints the spinner as JSON"></p>

```sh
cli-kit make
cli-kit make > mine.json
python3 cli_kit.py make
```

The arrows move along a frame, up and down browse 51 characters (dots, circles, squares, triangles, diamonds, stars, arrows, blocks, and lines), and any key you type lands in the cell. Every cell of every frame can hold a different one, so one spinner can mix shapes. Tab goes to the next frame, Ctrl-N adds one, Ctrl-X removes one, Ctrl-F and Ctrl-S make it faster and slower, and Enter prints it:

```json
{
  "interval": 80,
  "frames": ["●   ", " ■  ", "  ▲ ", "   ◆"]
}
```

Then use it like any other. In Node, `spin({ verb: 'Brewing', interval: 80, frames })`, and in Python, `spin({'verb': 'Brewing', 'interval': 80, 'frames': frames})`.

## Loaders and progress bars

For when you do.

### 24 loading states

<p align="center">
<img src="previews/bars-1.gif" width="49%" alt="Twelve loading states: smooth, fade, water, bricks, snake, train, domino, zip, mow, lights, fuse, and almost">
<img src="previews/bars-2.gif" width="49%" alt="Twelve loading states: pacman, classic, pong, decode, fish, hearts, barcode, battery, disco, bowling, popcorn, and volume">
</p>

Use the name anywhere above.

| Preview | Code |
| :-- | :-- |
| <img src="previews/bars/smooth.gif" width="320" alt="smooth loading state"> | `bar('smooth', progress)` |
| <img src="previews/bars/fade.gif" width="320" alt="fade loading state"> | `bar('fade', progress)` |
| <img src="previews/bars/water.gif" width="320" alt="water loading state"> | `bar('water', progress)` |
| <img src="previews/bars/bricks.gif" width="320" alt="bricks loading state"> | `bar('bricks', progress)` |
| <img src="previews/bars/snake.gif" width="320" alt="snake loading state"> | `bar('snake', progress)` |
| <img src="previews/bars/train.gif" width="320" alt="train loading state"> | `bar('train', progress)` |
| <img src="previews/bars/domino.gif" width="320" alt="domino loading state"> | `bar('domino', progress)` |
| <img src="previews/bars/zip.gif" width="320" alt="zip loading state"> | `bar('zip', progress)` |
| <img src="previews/bars/mow.gif" width="320" alt="mow loading state"> | `bar('mow', progress)` |
| <img src="previews/bars/lights.gif" width="320" alt="lights loading state"> | `bar('lights', progress)` |
| <img src="previews/bars/fuse.gif" width="320" alt="fuse loading state"> | `bar('fuse', progress)` |
| <img src="previews/bars/almost.gif" width="320" alt="almost loading state"> | `bar('almost', progress)` |
| <img src="previews/bars/pacman.gif" width="320" alt="pacman loading state"> | `bar('pacman', progress)` |
| <img src="previews/bars/classic.gif" width="320" alt="classic loading state"> | `bar('classic', progress)` |
| <img src="previews/bars/pong.gif" width="320" alt="pong loading state"> | `bar('pong', progress)` |
| <img src="previews/bars/decode.gif" width="320" alt="decode loading state"> | `bar('decode', progress)` |
| <img src="previews/bars/fish.gif" width="320" alt="fish loading state"> | `bar('fish', progress)` |
| <img src="previews/bars/hearts.gif" width="320" alt="hearts loading state"> | `bar('hearts', progress)` |
| <img src="previews/bars/barcode.gif" width="320" alt="barcode loading state"> | `bar('barcode', progress)` |
| <img src="previews/bars/battery.gif" width="320" alt="battery loading state"> | `bar('battery', progress)` |
| <img src="previews/bars/disco.gif" width="320" alt="disco loading state"> | `bar('disco', progress)` |
| <img src="previews/bars/bowling.gif" width="320" alt="bowling loading state"> | `bar('bowling', progress)` |
| <img src="previews/bars/popcorn.gif" width="320" alt="popcorn loading state"> | `bar('popcorn', progress)` |
| <img src="previews/bars/volume.gif" width="320" alt="volume loading state"> | `bar('volume', progress)` |

### 10 animals

Ten loading states that are animals, one line each, made only of typed characters.

<p align="center"><img src="previews/zoo.gif" width="480" alt="Ten animal loading states in a terminal: a bunny eating a row of carrots, an inchworm, a frog on lily pads, a lizard catching a fly, a spider, ducklings, a snail, a bat, a mouse and cheese, and a crab"></p>

```
cli-kit zoo
cli-kit frog
python3 cli_kit.py zoo
node bars.js zoo
```

They work everywhere the other loading states do: `bar('frog', done / total)` and `track(items, 'ducks')`, in Python and Node.

| Name | What it does |
| --- | --- |
| `bunny` | Hops along a row of carrots and eats every one |
| `worm` | An inchworm bunches up, then stretches |
| `frog` | Hops from lily pad to lily pad, and leaves its jumps behind it |
| `lizard` | Its tongue reaches for a fly, and it changes color on the way |
| `spider` | Crawls across and spins the thread behind it |
| `ducks` | Five ducklings swim in behind their mother, one at a time |
| `snail` | Takes its time, and leaves a trail |
| `bat` | Flaps across the night, and the stars come out behind it |
| `mouse` | Follows the crumbs to the cheese, and eats it |
| `crab` | Walks sideways, and waves when it gets there |

Good to know: five of them use color (green, yellow, blue, and red). They are not in the Rust version yet.

### 10 that are two lines tall

<p align="center">
<img src="previews/toys.gif" width="560" alt="Ten loading states that are two lines tall: jingle bells, sleigh, toy train, trees, candy cane, snowfall, slinky, reindeer, fidget, and presents">
</p>

Eight for the holidays and two desk toys. Each one is two lines of braille dots, 22 characters wide. Give the name to `track` in Python, Node, or Rust, and it draws both lines and keeps them in place:

```python
from cli_kit import track

for x in track(items, 'reindeer'):
    work(x)
```

To print one yourself, `toy` gives you the two lines as text. Print them, then move the cursor up one line before the next frame:

```python
from cli_kit import toy

top, bottom = toy('sleigh', done / total)
print(top + '\n' + bottom, end='\x1b[1A\r', flush=True)
```

In Node it is `const [top, bottom] = toy('sleigh', done / total)`, and in Rust it is `let [top, bottom] = toy("sleigh", done as f64 / total as f64);`. They don't go inside tqdm, which draws one line.

| Preview | Code |
| :-- | :-- |
| <img src="previews/toys/jinglebells.gif" width="320" alt="jinglebells loading state"> | `track(items, 'jinglebells')` |
| <img src="previews/toys/sleigh.gif" width="320" alt="sleigh loading state"> | `track(items, 'sleigh')` |
| <img src="previews/toys/toytrain.gif" width="320" alt="toytrain loading state"> | `track(items, 'toytrain')` |
| <img src="previews/toys/trees.gif" width="320" alt="trees loading state"> | `track(items, 'trees')` |
| <img src="previews/toys/candycane.gif" width="320" alt="candycane loading state"> | `track(items, 'candycane')` |
| <img src="previews/toys/snowfall.gif" width="320" alt="snowfall loading state"> | `track(items, 'snowfall')` |
| <img src="previews/toys/slinky.gif" width="320" alt="slinky loading state"> | `track(items, 'slinky')` |
| <img src="previews/toys/reindeer.gif" width="320" alt="reindeer loading state"> | `track(items, 'reindeer')` |
| <img src="previews/toys/fidget.gif" width="320" alt="fidget loading state"> | `track(items, 'fidget')` |
| <img src="previews/toys/presents.gif" width="320" alt="presents loading state"> | `track(items, 'presents')` |

### 12 tqdm bars

<p align="center">
<img src="previews/tqdm.gif" width="560" alt="Twelve tqdm bars: eighths, arrow, pies, shade, tiles, bubbles, braille, lines, stars, rise, dots, and sticks">
</p>

Copy the string into tqdm's own `ascii`, or use the name anywhere above, such as `tqdm(items, style='stars')`, `track(items, 'stars')`, and `bar('stars', progress)`. In each string the first character is empty, the last one is full, and the ones between are the steps of the leading edge, which is tqdm's own rule.

| Preview | Name | In tqdm |
| :-- | :-- | :-- |
| <img src="previews/tqdm/eighths.gif" width="320" alt="eighths tqdm bar"> | `eighths` | `ascii=' ▏▎▍▌▋▊▉█'` |
| <img src="previews/tqdm/arrow.gif" width="320" alt="arrow tqdm bar"> | `arrow` | `ascii=' >='` |
| <img src="previews/tqdm/pies.gif" width="320" alt="pies tqdm bar"> | `pies` | `ascii='○◔◑◕●'` |
| <img src="previews/tqdm/shade.gif" width="320" alt="shade tqdm bar"> | `shade` | `ascii=' ░▒▓█'` |
| <img src="previews/tqdm/tiles.gif" width="320" alt="tiles tqdm bar"> | `tiles` | `ascii='▱▰'` |
| <img src="previews/tqdm/bubbles.gif" width="320" alt="bubbles tqdm bar"> | `bubbles` | `ascii=' .oO@'` |
| <img src="previews/tqdm/braille.gif" width="320" alt="braille tqdm bar"> | `braille` | `ascii=' ⠁⠃⠇⡇⣇⣧⣷⣿'` |
| <img src="previews/tqdm/lines.gif" width="320" alt="lines tqdm bar"> | `lines` | `ascii='-=≡'` |
| <img src="previews/tqdm/stars.gif" width="320" alt="stars tqdm bar"> | `stars` | `ascii='☆★'` |
| <img src="previews/tqdm/rise.gif" width="320" alt="rise tqdm bar"> | `rise` | `ascii=' ▁▂▃▄▅▆▇█'` |
| <img src="previews/tqdm/dots.gif" width="320" alt="dots tqdm bar"> | `dots` | `ascii='·•●'` |
| <img src="previews/tqdm/sticks.gif" width="320" alt="sticks tqdm bar"> | `sticks` | `ascii='_/\|'` |

### Twelve loaders made of blocks, dots, lines, and color

None of them is drawn with letters. Blocks move in eighths of a character, and dots sit where braille dots sit.

| Name | What it is |
|---|---|
| `shine` | A color bar, and a band of light that sweeps across it |
| `comet` | A ring of dots with a comet going round it |
| `shimmer` | Words with a light passing through the letters |
| `liquid` | A tube that fills, and the front sloshes |
| `sand` | Grains fall in and pile up into the bar |
| `scanner` | A light runs back and forth over a line that fills |
| `wave` | One thin wave in dots, calm ahead and moving behind |
| `dots` | Five dots that swell and shrink, one after the other |
| `ring` | A circle that draws itself, and turns green when it closes |
| `aurora` | Bands of green and violet drift across the bar |
| `helix` | Two strands of dots, and the twist travels along |
| `equalizer` | Thin bars that bounce, and settle one by one |

```sh
cli-kit loaders
cli-kit loaders liquid
python3 cli_kit.py loaders
```

```js
const { loader } = require('cli-kit');
process.stdout.write('\r' + loader('shine', done / total));                 // a line of text, 26 characters wide
loader('shimmer', 0, { text: 'Thinking' });                                  // comet, shimmer, dots, and ring take your words
loader('liquid', 0.4, { width: 40, color: 256 });                            // 256 for older terminals, false for no color
```

```python
from cli_kit import loader
print('\r' + loader('sand', done / total), end='')
```

The parts that move by themselves follow the clock, so call it again a few times a second. They are not in the Rust version yet.

### Six more loaders

Dominoes, battery cells, a paint roller, a typewriter, a tide, and a thread.

```bash
cli-kit loaders
```

<p align="center"><img src="previews/loaders-new.gif" width="560" alt="Six loaders running together in one terminal window. A row of dominoes falls as 12 tests pass. Five battery cells charge one at a time. A paint roller sweeps back and forth and leaves a wider purple strip each pass. A typewriter carriage crosses and returns as Type check, Compile, Bundle, and Minify get check marks. Water rises in dots with the percent floating on top. An orange thread weaves through Run tests, Build, Tag, and Publish."></p>

- **`dominoes`**: one per task. Each tips into the next. Pass `failed` and that one stays standing, in red, with the rest untouched.
- **`cells`**: chunky cells that charge one at a time, with a flash as each tops off.
- **`roller`**: a roller sweeps back and forth and each pass leaves the painted strip wider.
- **`typewriter`**: the carriage crosses once per step, returns, and leaves a finished line above.
- **`tide`**: water fills a block from the bottom, and the percent floats on the surface.
- **`thread`**: one line weaves through each step's name as it finishes, and ties the whole list together at the end.

```js
const { loader, loaderLines } = require('cli-kit');
loader('dominoes', 0.5, { tasks: 12 });                                   // one line
loaderLines('thread', 0.5, { steps: ['Run tests', 'Build', 'Publish'] }); // a list of lines, always the same count
```

The first three are one line, through `loader`. The last three are a few lines tall, through `loaderLines`. In Python they are `loader` and `loader_lines`.

### Six loaders in blood red

A pulse, a drip, a blood bag, a row of stitches, a vein, and a rack of vials. One line each, in one color. They go with [bpm](bpm), the heart monitor written in Blood.

<p align="center"><img src="previews/blood.gif" width="420" alt="A terminal running cli-kit blood: six red loading states, a pulse, a drip, a donor bag, stitches, a vein, and vials, each with its percent"></p>

```sh
cli-kit blood
cli-kit bar vials 60
cli-kit run drip -- npm install
python3 cli_kit.py blood
```

The names are `pulse`, `drip`, `donor`, `stitch`, `vein`, and `vials`. They work by name wherever a bar does: `bar('vein', 0.4)`, `track(items, style='drip')`, and `tqdm(items, style='pulse')`. They are not in the Rust version yet.

### Space loaders

Six loaders from space: `moon`, `eclipse`, `saturn`, `blackhole`, `comet`, and `landing`. Each one is a real progress bar.

```bash
cli-kit space eclipse npm test
```

<p align="center"><img src="previews/space.gif" width="560" alt="Six progress bars in a terminal, one under the other, each with its name beside it. The moon goes from new to full, another moon slides over the sun, Saturn's rings are drawn in one turn, a black hole pulls in the light, a comet grows a tail, and a rocket comes in to land. At 100 percent the moon glows, only the light around the sun is left, and the rocket stands on its legs"></p>

- **Put a name and then any command.** The bar follows the percent the command prints, and estimates if there is none.
- **If it works,** the eclipse is complete, the rings close, or the rocket lands.
- **If it fails,** it says so. You see everything it printed, and the exit code is the command's own.
- **`cli-kit space` on its own** plays all six until you press Control-C. That needs a window 47 wide and 31 high. In a shorter one you see the first four.

In code, `spaceLines('comet', seconds, { p, end })` gives the four lines to draw. In Python it is `space_lines`.

### Planets

Six more loaders from our solar system: `sun`, `earth`, `mars`, `jupiter`, `saturn`, and `pluto`. Each one is a real progress bar.

```bash
cli-kit planets earth npm test
```

<p align="center"><img src="previews/planets.gif" width="560" alt="Six progress bars in a terminal, one under the other, each with its name beside it. The sun's light reaches both sides, morning goes around Earth, dust comes together into Mars, four moons come out of Jupiter, Saturn's rings are drawn in one turn, and a probe flies past Pluto and shows its heart"></p>

- **Put a name and then any command.** The bar follows the percent the command prints, and estimates if there is none.
- **If it works,** all of Earth is in daylight, Jupiter has its four moons, or Saturn's rings close.
- **If it fails,** it says so. You see everything it printed, and the exit code is the command's own.
- **`cli-kit planets` on its own** plays all six until you press Control-C. That needs a window 47 wide and 31 high. In a shorter one you see the first four.

In code, `planetsLines('mars', seconds, { p, end })` gives the four lines to draw. In Python it is `planets_lines`.

### Optical illusions

Six loaders that play tricks on you: `bulge`, `spiral`, `tunnel`, `moire`, `waves`, and `hidden`. Each one is a real progress bar.

```bash
cli-kit illusion spiral npm test
```

<p align="center"><img src="previews/illusion.gif" width="560" alt="Six progress bars in a terminal, one under the other, each with its name beside it. A ball rolls under a checkerboard, a spiral turns and fills with color, a light grows at the end of a tunnel, two sets of rings slide together into one, a wave runs along flat lines, and a ball made of dots can only be seen while it moves"></p>

- **Put a name and then any command.** The bar follows the percent the command prints, and estimates if there is none.
- **Pause `hidden` and there is nothing there.** The ball is made of the same dots as the background, so you only see it while it moves. It turns green when the command is done.
- **If it fails,** it says so. You see everything it printed, and the exit code is the command's own.
- **`cli-kit illusion` on its own** plays all six until you press Control-C. That needs a window 47 wide and 31 high. In a shorter one you see the first four.

In code, `illusionsLines('tunnel', seconds, { p, end })` gives the four lines to draw. In Python it is `illusions_lines`.

### 12 Christmas loaders

A tree, a candy cane, a snow globe, a reindeer, a wreath, a snowman, a stocking, a snowflake, a cookie, a chimney, a gift, and a fire. Each one is drawn in color with half blocks, 17 characters wide and 9 lines tall, and loops every 6 seconds.

<p align="center"><img src="previews/xmas.gif" width="420" alt="A terminal running cli-kit xmas loaders: four pixel-art Christmas loaders at a time, a tree, a candy cane, a snow globe, and a reindeer, then a wreath, a snowman, a stocking, and a snowflake, then a cookie, a chimney, a gift, and a fire"></p>

```sh
cli-kit christmas loaders
cli-kit christmas loaders --list
cli-kit christmas gift
cli-kit christmas gift -- npm install
python3 cli_kit.py christmas loaders
```

`loaders` shows as many as fit your window and turns the page every 4 seconds, and `--list` puts them one under the other with the name beside each. A name shows that one alone, and with `--` and a command it plays until the command is done, then prints what the command said and passes on its exit code.

The names are `tree`, `cane`, `globe`, `deer`, `wreath`, `snowman`, `stocking`, `flake`, `cookie`, `chimney`, `gift`, and `fire`.

In Node:

```js
const { xmasStart } = require('cli-kit');
const loader = xmasStart('gift');
await work();
loader.stop();
```

In Python:

```python
from cli_kit import xmas_loading
with xmas_loading('gift'):
    work()
```

For the picture alone, `xmas('gift', seconds)` gives the 9 lines back in both. They use full color where the terminal has it, 256 colors where it does not, and plain blocks when `NO_COLOR` is set.

### Elevator loader

An elevator that opens on the wrong floor while your command runs: a fire, the deep sea, and you at your own desk. When the command is done, the doors open on your floor.

```bash
cli-kit elevator npm install
```

<p align="center"><img src="previews/elevator.gif" width="480" alt="An elevator in a terminal, seen from inside, with someone in a red hoodie waiting. The doors open on a fire, then on a fish with big teeth, then on the same person at a desk, turning around. When the install is done, they open on a sunny day"></p>

- **Put any command after it.** If it fails, the elevator leaves at once, you see everything the command printed, and the exit code is the command's own.
- **It needs 22 lines.** In a smaller window the command just runs as usual.

In code, `elevatorLines(seconds, { end })` gives the 21 lines to draw. In Python it is `elevator_lines`.

### The window is the progress bar

The bar runs around the edge of the window, clockwise from the top left, and the percent sits in the window's title. The title shows on the tab and in the window list too, so you can see how far along it is while you are somewhere else.

<p align="center"><img src="previews/border.gif" width="560" alt="npm install in a terminal window: a green line runs around the edge of the window as it loads, and the title of the window counts up to 100%"></p>

```
cli-kit border
cli-kit border --fail
python3 cli_kit.py border
node border.js
```

Around your own loop it is `track(items, 'border', title='npm install')` in Python and `track(items, 'border', { title: 'npm install' })` in Node. It takes the whole window while it runs, and gives back what was there when it ends, so print your own last line after the loop.

When a step fails, the edge turns red where it stopped, the error shows in the window, and the title says failed. Run `cli-kit border --fail` to see it. For your own steps it is `border_each(packages, install, title='npm install')` in Python and `await borderEach(packages, install, { title: 'npm install' })` in Node: when `install` raises an error, the window goes red for a moment and then the error is passed on to you.

The title works with every bar, not only this one: `track(items, 'hearts', title='npm install')` in Python, `track(items, 'hearts', { title: 'npm install' })` in Node. On its own it is `title('npm install — 56%')`, and `title()` gives the old title back.

For the picture alone, `border(done / total)` gives the lines back, and you choose the size and what goes inside: `border(0.4, width=60, height=12, lines=['npm install'])` in Python, `border(0.4, { width: 60, height: 12, lines: ['npm install'] })` in Node. Add `failed=True` or `failed: true` for the red one.

Good to know: the border is made of box characters, light for what is left and heavy for what is done. Because it takes the whole window, it hides the log of the command, so it suits an installer or a setup screen more than a build you may need to read. In a log file or a CI run, nothing is drawn and the title is left alone. It is not in the Rust version yet.

## Uploads, downloads, and errors

A picture for each part of moving a file.

### Upload states

Six ways to watch a file go up: `rocket`, `tube`, `truck`, `bottle`, `airship`, and `cannon`. Each one fills up with the upload, and leaves when it is done.

```bash
cli-kit upload rocket scp app.js me@example.com:
```

<p align="center"><img src="previews/upload.gif" width="560" alt="Six upload states in a terminal, one under the other, each with its name on top. A rocket fuels up and launches, a capsule is sucked down a tube, a truck is loaded and drives off, a bottle is carried away by a wave, an airship fills and floats off, and a cannon fires the last file."></p>

- **Put a name and then any command.** It follows the percent the command prints, and estimates if there is none.
- **If it fails, nothing leaves.** You see everything it printed, and the exit code is the command's own.
- **`cli-kit upload` alone** plays all six. In a window under 30 lines tall, the names sit beside them.

In code, `uploadLines('rocket', seconds, progress)` gives the three lines to draw. In Python it is `upload_lines`.

### Download states

Six ways to watch a file come down: `photo`, `song`, `video`, `model`, `font`, and `vacuum`. A photo gets sharper, a waveform plays in, and a zip gets vacuum sealed.

```bash
cli-kit download song curl -# -O https://example.com/demo.mp3
```

<p align="center"><img src="previews/download.gif" width="560" alt="Six download states in a terminal, one under the other, each with its name on top. A photo of a wave gets sharper, a waveform fills in, film comes off a reel, a wireframe crystal turns solid, letters are inked in, and loose files are vacuum sealed"></p>

- **Put a name and then any command.** It follows the percent the command prints, and estimates if there is none.
- **If it fails,** you see everything it printed, and the exit code is the command's own.
- **The pictures are samples.** In code, give `photo` your own 24 by 6 colors and `song` your own 48 levels.

In code, `downloadLines('song', seconds, progress)` gives the three lines to draw. In Python it is `download_lines`.

### Error states

One progress bar, and six ways to lose it: `crack`, `fuse`, `melt`, `snap`, `sink`, and `burn`.

```bash
cli-kit fail melt npm test
```

<p align="center"><img src="previews/fail.gif" width="560" alt="Six progress bars in a terminal, one under the other, each with its name on top. One cracks and shatters, a spark runs along one and it blows, one gets hot and drips, one bends until it snaps in two, one sinks under water, and one burns down like a match. Each says what went wrong and how far it got"></p>

- **Put a name and then any command.** The bar follows the percent the command prints, and estimates if there is none.
- **If it fails, so does the bar.** Then you see everything it printed, and the exit code is the command's own.
- **If it works,** the bar fills up and nothing breaks.

In code, `failLines('melt', seconds, progress, { end })` gives the four lines to draw. In Python it is `fail_lines`.

### Success states

Six ways to finish: `bullseye`, `champagne`, `finish`, `jackpot`, `summit`, and `fireworks`. Each one is a progress bar, and it only pays off if the job worked.

```bash
cli-kit win champagne npm test
```

<p align="center"><img src="previews/win.gif" width="560" alt="Six progress bars in a terminal, one under the other, each with its name beside it. An arrow flies to a target, a champagne bottle shakes, someone runs to a finish line, three reels stop on sevens, a climber goes up a mountain, and a fuse burns toward fireworks. At 100 percent the arrow hits, the cork pops, the tape breaks, the coins fall, the flag goes in, and the fireworks go off"></p>

- **Put a name and then any command.** The bar follows the percent the command prints, and estimates if there is none.
- **If it works,** the cork pops, the flag goes in, or the fireworks go off.
- **If it fails, nothing pays off.** You see everything it printed, and the exit code is the command's own.
- **`cli-kit win` on its own** plays all six until you press Control-C. That needs a window 47 wide and 31 high. In a shorter one you see the first four.

In code, `winLines('champagne', seconds, { p, end })` gives the four lines to draw. In Python it is `win_lines`.

### Download waves

A download that fills the window with water. The level is the progress, the stream pours in while it loads, and the surface settles at 100%.

<p align="center"><img src="previews/waves.gif" width="560" alt="A download drawn as water filling a terminal window, with a stream pouring in, bubbles rising, and the percent riding above the surface"></p>

```
cli-kit waves
python3 cli_kit.py waves
node waves.js
cargo run --example watch waves
```

Around your own loop it is `track(items, 'waves')`, in Python, Node, and Rust, eight lines tall. For the picture alone, `waves(done / total)` gives the lines back, and you choose the width and height: `waves(0.4, width=60, height=12)` in Python, `waves(0.4, { width: 60, height: 12 })` in Node, and `waves_with(0.4, tick, 0.0, 60, 12, true)` in Rust.

Good to know: it is drawn in braille dots in two blues, and each character has one color. The percent sits on a line of its own, one line above the water.

### Galaxy download

A download that flies you to a galaxy. The stars go as fast as your connection does, and when the file is here, you arrive.

```bash
cli-kit galaxy https://example.com/demo.mov
```

<p align="center"><img src="previews/galaxy.gif" width="480" alt="A download in a terminal, drawn as a flight through the stars. The stars stretch into lines as it speeds up, drift while the connection is lost, speed up again, and end at a turning galaxy"></p>

- **It really downloads.** The file lands in the folder you are in. Add a name after the address to save it as something else.
- **If the connection drops,** you drift, and it picks up where it left off if the server allows it.
- **It never writes over a file.** If the name is taken, it says so and stops.
- **Try it with nothing to download:** `cli-kit galaxy` plays a sample.

In code, `galaxyStart()` gives you the stars, `galaxyStep(stars, seconds, speed)` moves them, and `galaxyLines(stars, { name, got, size, speed })` gives the 21 lines to draw. In Python they are `galaxy_start`, `galaxy_step`, and `galaxy_lines`.

### Unzip, quite literally

The window is zipped shut, and the files are behind it. Pull the zip down with the mouse to take them out.

```bash
cli-kit unzip photos.zip
```

<p align="center"><img src="previews/unzip.gif" width="560" alt="A terminal window covered in blue denim with orange stitching and a brass zipper down the middle. The zip is pulled down, back up a little, and then all the way. The two sides fall away and show a list of 12 files with their sizes."></p>

- **Pull with the mouse**, or press space. You can zip it back up, too.
- **Nothing is written over.** The files go in a new folder named after the zip, and if there is one already, the new one gets a number.
- **Press `q` before the bottom** and nothing is taken out.
- **`cli-kit unzip` alone** is a sample to try it on.

## Controls

Click them, drag them, or use the keys.

### Glitch controls

A switch, a slider, a stepper, a password, a checkbox, and a button. The switch is an eye, the slider is a wire, the stepper is a hand, and the password is a mouth that zips shut while you type.

```bash
cli-kit press
```

<p align="center"><img src="previews/press.gif" width="480" alt="Six controls in a terminal, one under the other, each with its name on top. An eye opens, a wire is pulled tight, a hand holds up more fingers, a mouth zips shut, a stamp comes down on a checkbox, and a cover flips open so a red button can be pressed"></p>

- **They play until you touch one.** Then they are yours. Click them, and drag the wire.
- **The button has a cover.** The first click opens it, and the second one presses the button. Wait too long, and it shuts.
- **Keys work too.** Tab picks a control, space presses it, the arrows change it, and `esc` quits.
- **The password only counts letters.** It does not keep what you type.

In code, start with `pressStart()`, pass it what the mouse does with `pressDown`, `pressDrag`, and `pressUp`, call `pressStep(state, seconds)`, and draw `pressLines(state)`. In Python they are `press_start`, `press_down`, and so on.

### Liquid metal controls

A switch, a slider, a button, tabs, a stepper, and a passcode, all made of liquid metal. They stretch, split, and run back together.

```bash
cli-kit chrome
```

<p align="center"><img src="previews/chrome.gif" width="560" alt="Six liquid metal controls in a terminal, one under the other, each with its name on top. A switch, a slider, a Save button, tabs, a stepper, and a passcode all move at the same time, and the metal stretches and runs back together"></p>

- **They play until you touch one.** Then they are yours. Click them, and drag the slider.
- **Keys work too.** Tab picks a control, space presses it, the arrows change it, and `q` quits.

In code, `chromeStart()` makes a set, `chromeDown`, `chromeDrag`, and `chromeUp` take the mouse, `chromeStep` moves the metal along, and `chromeLines` gives the lines to draw. In Python they are `chrome_start`, `chrome_down`, and so on.

### Controls for the terminal

A color slider, a range with two knobs, a button, a stepper, chips, and a dropdown, drawn as text. Each one takes what it should show and gives back text. They draw, and your code decides what the keys do.

```sh
cli-kit controls
python3 cli_kit.py controls
```

```js
const { controls } = require('cli-kit');
controls.color(0.4);                                        // a rainbow strip, a knob, a swatch, and the hex code
controls.range(20, 80, { prefix: '$' });                    // two knobs, and the part between them lit
controls.button('Save', { tone: 'blue', pressed: false });  // tone is blue, green, or grey
controls.stepper(3, { plus: true });                        // plus or minus lights that key
controls.chips(['bug', 'docs', 'design'], ['bug']);         // the picked ones fill with color
controls.dropdown(['Local', 'Staging'], { value: 1, open: true, highlight: 0 });   // lines: the box, then the list
```

```python
from cli_kit import control_color, control_range, control_button, control_stepper, control_chips, control_dropdown
print(control_range(20, 80, prefix='$'))
```

Every one takes `color`: true for full color, 256 for older terminals, false for none. They are not in the Rust version yet.

### Four more controls, and two that got better

A picker wheel, a switch, a search box that narrows as you type, and a dial. The stepper's digits now roll, and the range has an active knob that Tab switches.

```bash
cli-kit controls wheel
```

<p align="center"><img src="previews/controls-new.gif" width="560" alt="Six controls in one terminal window. A picker wheel scrolls through server regions with the middle row bright. A dial labeled Volume turns up to 80 and back to 60. A Wi-Fi switch flips on, off, and on. A stepper counts guests from 8 up to 11 and back to 9 with rolling digits. A price range moves one knob, then the other. A search box narrows a list of branches as fix/t is typed, until one is left."></p>

- **`controls.wheel`**: a list that scrolls like a drum. The middle row is the pick, and the rows around it dim.
- **`controls.toggle`**: a switch whose knob slides across with a small overshoot.
- **`controls.search`**: rows that no longer match fade and close up, so the list never jumps.
- **`controls.dial`**: a round knob with a tick for each step.
- **`controls.stepper`** with `rows: 3`: digits that change roll like an odometer.
- **`controls.range`** with `active`: one knob is the live one, and Tab switches it.

`cli-kit controls wheel` (or `toggle`, `search`, `dial`, `stepper`, `range`) lets you try one with real keys. The controls still only draw. The motion lives in small functions that take a state and give back the next one, like `wheelStep(state, key, dt)`, so you can test it without a terminal.

### Pick one from a list

Pipe in any list, choose with the arrow keys, and your choice comes out the other end.

<p align="center"><img src="previews/pick.gif" width="420" alt="A terminal running cli-kit pick: a list of eight branches, the arrow moves down, typing fea filters it to two, and the chosen branch is printed"></p>

```sh
cli-kit pick
git branch --format='%(refname:short)' | cli-kit pick "Which branch"
git checkout "$(git branch --format='%(refname:short)' | cli-kit pick)"
ls | python3 cli_kit.py pick
```

Up and down move, typing filters the list, Enter chooses, and Esc leaves with nothing. The list is drawn on the terminal itself, so only your choice goes down the pipe, and it is gone from the screen when you choose.

In code it is `await pickRun(items, { title: 'Which branch' })` in Node and `pick_run(items, title='Which branch')` in Python: both give the item back, or nothing if you left. For the picture alone, `pick({ items, at: 2, query: 'fix' })` and `pick(items, at=2, query='fix')` give the lines back.

### Dark mode on a pull cord

A lamp hangs in the window. Drag its cord down and let go, and the whole window goes light, or dark.

```bash
cli-kit lamp
```

<p align="center"><img src="previews/lamp.gif" width="560" alt="A dark terminal window with a lamp made of dots and a cord hanging from it. The cord is pulled down and let go. The bulb turns yellow, the whole window turns light, and the cord swings until it settles. A second pull turns the window dark again."></p>

- **Pull with the mouse**, or press space. `q` leaves the window in the mode it is in.
- **`cli-kit lamp off`** puts your own colors back.
- It changes this window only, not the rest of your computer. It needs a terminal that lets a program read and set its colors. Where it cannot, it says so and changes nothing.

## Commands you already use

The same commands, with something to watch.

### Glitch git

Six git commands: `commit`, `push`, `pull`, `merge`, `stash`, and `revert`. A fist stamps your changes, two hands shove a block off the edge, a rope drags a crate in, two halves of a face slam together, a broom sweeps everything under the rug, and a smashed glass flies back together.

```bash
cli-kit git
cli-kit git commit -m "fix login"
```

<p align="center"><img src="previews/git.gif" width="480" alt="Six git commands in a terminal, one under the other, each with its name on top. A fist stamps pages, two hands push a block off a ledge, a hand pulls a crate with a rope, two halves of a face meet, a broom sweeps under a rug, and a broken glass comes back together"></p>

- **It runs the real git command,** with everything you add after it, and gives back git's own exit code.
- **If it fails,** it says so and prints what git said. A merge conflict leaves the face crooked.
- **A commit without a message** opens your editor, the same as always.
- **With no command,** `cli-kit git` shows all six and touches nothing.

In code, `gitLines('commit', seconds, { end, bad })` gives the three lines to draw. In Python it is `git_lines`.

### Git log as a subway map

Branches are lines, commits are stations, and merges are transfers. Run it inside any git project:

<p align="center"><img src="previews/subway.gif" width="560" alt="The git history of a project drawn as a subway map: a yellow main line, and a red and a blue branch that leave it and join it again"></p>

```
cli-kit subway        the newest commits, as many as fit the window
cli-kit subway 30     the newest 30
python3 cli_kit.py subway
node subway.js
```

It reads the history with `git log` and changes nothing. The newest commit is on top, as in `git log`. Each branch keeps one color, merge commits are the ringed stations, and the names at the bottom come from the branch names and merge messages. Piped into a file it has no colors.

In your own code it gives the lines back: `subway(12)` in Python (`from cli_kit import subway`) and in Node (`const { subway } = require('cli-kit')`).

Good to know: it draws up to 8 branches side by side. With more than that it shows git's own `git log --graph` and says so. In a narrow window it drops the short code on the right first, then shortens the text, so nothing runs past the edge.

### git push as a rocket launch

It runs the real `git push` and draws it as a launch. The engines light when git starts talking, the rocket lifts off when the push lands, and git's last lines arrive once it is out of sight.

<p align="center"><img src="previews/push.gif" width="420" alt="A terminal running cli-kit push: git's own lines at the top, and under them a small rocket on a pad that lights its engines, lifts off through the stars, and leaves the window as the push finishes"></p>

```
cli-kit push
cli-kit push origin main
cli-kit push --demo
python3 cli_kit.py push
node push.js
```

Anything after `push` goes to `git push` as it is. `--demo` plays the launch from the video and needs no git and no network.

For the picture alone, `push(t, liftoff)` gives the 16 lines back, in Python (`from cli_kit import push`) and in Node (`const { push } = require('cli-kit')`). `t` is the seconds since the engines lit, and `liftoff` is the second it leaves the pad, or `None` or `null` while it is still waiting.

Good to know: if the push fails, the engines go out, the rocket stays on the pad, and you get git's own message and exit code. If everything is already up to date, nothing launches. Piped into a file, or in a window under 44 characters wide, it is the plain `git push`. It is not in the Rust version.

### ping as a heart monitor

It runs the real `ping` and draws it as a heart monitor. Every reply is a beat, the big number is the latest reply time, and a ping that gets no reply is a flat red line.

<p align="center"><img src="previews/monitor.gif" width="420" alt="A terminal running cli-kit monitor: a green heartbeat trace sweeps across the window, one beat per ping reply, with the reply time in big numbers, and a lost ping drawn as a flat red line"></p>

```
cli-kit monitor
cli-kit monitor github.com
cli-kit monitor 1.1.1.1 10
cli-kit monitor --demo
python3 cli_kit.py monitor
node monitor.js
```

With no name it pings 1.1.1.1. It keeps going until you press Ctrl-C, or give it a number and it stops after that many pings. `--demo` plays the ten replies from the video and needs no network.

For the picture alone, `monitor(beats, t)` gives the 20 lines back, in Python (`from cli_kit import monitor`) and in Node (`const { monitor } = require('cli-kit')`). `beats` is the reply times in ms, oldest first, with `None` or `null` for a lost one, and `t` is the seconds since the first.

Good to know: the trace runs about a second behind the pings, because ping only says a reply is lost a second later. The lines at the bottom are short versions of what ping prints. It needs a window at least 43 wide and 21 tall. It is not in the Rust version yet.

There is also a version written in [Blood](https://github.com/anomalyco/blood), all in red: [bpm, the big ping monitor](bpm).

### cat, quite literally

A cat for the terminal, and the commands that mean what they say. `touch` pets it, `more` makes more, `sleep 3` is three seconds asleep, and `echo` makes it meow.

<p align="center"><img src="previews/cat.gif" width="420" alt="A terminal where touch cat pets a cat, more cat adds two kittens, sleep 3 puts it to sleep, cat prints it, and echo cat makes it meow"></p>

```
cli-kit cat
cli-kit cat touch
cli-kit cat more
cli-kit cat sleep 3
cli-kit cat meow
python3 cli_kit.py cat touch
node cat.js meow
```

To type them the short way, as in the video, run this in your shell. It lasts until you close the window:

```bash
eval "$(cli-kit cat --shell)"
```

Now `cat`, `touch cat`, `more cat`, `sleep 3`, and `echo cat` show the cat. Anything else you type goes to the real commands, so `cat notes.txt`, `touch notes.txt`, and `echo hello` work as always.

In your own code it gives the lines back: `cat('touch')` in Python (`from cli_kit import cat`) and in Node (`const { cat } = require('cli-kit')`).

Good to know: while the short way is on, `touch cat` pets the cat and does not make a file called cat. The hearts are pink. Piped into a file there is no color and no motion. It is not in the Rust version yet.

### rm -rf, with a fuse

<p align="center"><img src="previews/burn.gif" width="560" alt="A terminal running cli-kit burn --yes node_modules: the folder's contents are listed with their sizes, a fuse burns back along every line from the bottom up while a counter of megabytes burned climbs, it goes off, and the last line says node_modules is in the Trash, 531 MB, put it back with cli-kit burn --undo."></p>

`cli-kit burn node_modules` lights a fuse that burns back along every line of the folder, and then it goes. It is safe: the folder is moved to the Trash, never deleted, and `cli-kit burn --undo` puts it back where it was.

```sh
cli-kit burn node_modules
cli-kit burn --yes dist
cli-kit burn --undo
cli-kit burn --demo
python3 cli_kit.py burn node_modules
```

```
node_modules/
├─ next ───────────────────────── 142 MB
├─ swc ─────────────────────────── 96 MB
├─ typescript ──────────────────── 68 MB
├─ sharp ───────────────────────── 52 MB
├─ date-fns ────────────────────── 38 MB
├─ tailwindcss ─────────────────── 31 MB
├─ esbuild ─────────────────────── 29 MB
├─ zod ─────────────────────────── 14 MB
├─ eslint ──────────────────────── 11 MB
          · · ·           ·   ·
     .        ..    . .          .


28 MB burned
```

What keeps it safe:

- Nothing is deleted. The folder is moved to the Trash in one step, and only after the fuse has burned all the way.
- Control-C at any moment before that puts the fuse out, and nothing has been touched.
- It only takes things inside the folder you are in. Never that folder itself, never your home folder, never a link, never `.git`, and never a folder that is a project of its own. It will not run from your home folder or the top of the disk.
- It shows the size and asks first. In a script, where nobody can answer, it stops unless you add `--yes`.

`--demo` plays the fuse on a made-up folder and touches nothing. It works on macOS and Linux, not on Windows yet. In code, `burnCheck('dist')` in Node and `burn_check('dist')` in Python say whether a folder would be taken and why not, and `burn({ rows, t })` or `burn(rows, name, t)` give the picture.

### Disk bubbles

What is taking up your disk, as a bubble map. The bigger the folder, the bigger the bubble. Pop one, and it goes to the Trash.

```bash
cli-kit bubbles
cli-kit bubbles ~/Downloads
cli-kit bubbles --demo
```

<p align="center"><img src="previews/bubbles.gif" width="480" alt="A terminal full of colored bubbles, each one a folder with its name, and its size on the bigger ones. The pointer clicks node_modules, 26.2 GB, and clicks again. It pops, the other bubbles drift in to fill the space, and the last line says node_modules is in the Trash"></p>

- **Click a bubble to pick it, and click again to pop it.** The arrows and Enter work too.
- **Nothing is deleted for good.** A pop moves the folder to the Trash, and `u` puts the last one back.
- **Some things stay put,** whatever you click: `Library`, `Desktop`, `Documents`, `.git`, `.ssh`, and other folders your computer or your work needs.
- **`o` shows the folder in Finder** on a Mac, and `q` leaves.
- **`--demo` uses made-up folders** and touches nothing.

It shows the eleven biggest, and needs a window 47 wide and 31 high. Piped into a file, it prints a plain list of sizes. It works on macOS and Linux, in Node and in Python: `python3 cli_kit.py bubbles`.

### Toss it in the bin

Delete a file by crumpling it into a paper ball and shooting it at a bin. Make the shot and it goes to the Trash. Miss and it stays where it is.

```bash
cli-kit toss draft-v1.md
```

<p align="center"><img src="previews/toss.gif" width="560" alt="A terminal where cli-kit toss draft-v1.md is run. A sheet of paper drawn in dots crumples into a ball. A power bar sweeps under it with a green part. The first shot stops short of the green, hits the rim of a bin, and bounces out. The second stops in the green, arcs across the window, and drops into the bin. The last line reads: draft-v1.md is in the Trash."></p>

- **Space shoots.** The power bar sweeps back and forth, and the green part is the power that goes in. Stop it there and the ball drops into the bin.
- **A miss changes nothing.** Short, too long, or off the rim, the file stays where it is. Shoot again, or press `q` to keep it.
- **Nothing is deleted for good.** A make moves the file to the Trash in one step, and `cli-kit toss --undo` puts the last one back.
- The bin stands in a new spot each time, and makes in a row are counted. It works on folders too, and it leaves links, `.git`, and anything that holds your home folder alone.

In code, the pieces are plain functions that only make text: `tossShot(power, bin)` gives the ball's path and how it ends, `tossZone(bin)` the powers that go in, and `tossFrame({ name, phase, power, path })` the whole screen for one moment. In Python they are `toss_shot`, `toss_zone`, and `toss_frame`.

### A globe for network requests

A small globe of dots turns while the request is out, then stops on the city the reply came from.

```bash
cli-kit globe example.com
```

<p align="center"><img src="previews/globe.gif" width="560" alt="A terminal where cli-kit globe is run. A globe made of braille dots turns next to the words GET registry.npmjs.org and connecting. It stops with North America facing front and an orange dot on the east coast, and the lines Manhattan, NY, USA and a green check with 200 OK in 184ms appear."></p>

- **The place reads like `Manhattan, NY, USA`**, or `Frankfurt, Germany` outside the US and Canada.
- **It comes from the reply's own headers.** Cloudflare, CloudFront, Fastly, Vercel, and Fly each name the place that answered. Nothing is sent anywhere else to look it up, and a site that does not say gets a globe with no dot.
- **The status and the time** land on the last line: `✔ 200 OK in 184ms`, or a red `✘ 503 Service Unavailable in 1.3s`. The exit code is 0 for a good reply.
- `cli-kit globe` alone asks the npm registry. In Node and Python, `globe(lon, lat)` gives the globe as lines of text, facing anywhere on Earth.

### Autocorrect for the command line

Type `gti` and a small bubble shows `git` above it, the way a phone does. Space takes the fix. Backspace right after puts back what you typed, and that word is left alone for the rest of the line. Enter never changes anything, so what runs is always what you see.

```sh
eval "$(cli-kit typo)"                          # on, in this window
echo 'eval "$(cli-kit typo)"' >> ~/.zshrc       # on, in every new window
typo-off                                        # off
```

It fixes three things:

- **The command.** `gti` to `git`, `claer` to `clear`, `pyton3` to `python3`. Two swapped letters can become any command you have. Any other slip only becomes one of about thirty well-known commands, so a name it does not know is never turned into something else that happens to be one letter away.
- **The word after `git`, `npm`, `pnpm`, `yarn`, `brew`, `cargo`, and `docker`.** `git stauts` to `git status`, `npm isntall` to `npm install`.
- **A file or folder, for commands that open things** such as `cd`, `ls`, `cat`, `open`, and `code`. `cd Dekstop` to `cd Desktop`. Commands that make new things, such as `mkdir`, are left alone.

It waits while a word could still be the start of a longer one, and it never touches a word that is already right. It is zsh only, which is what Terminal on a Mac runs. With a prompt that takes more than one line, the fix shows under the line instead of above it.

## Slow commands

For one that takes a while, or several at once.

### Terminal tabs

Terminal tabs that tell you when you're needed. Each one runs a command, and its icon shows if it is running, done, failed, or waiting on you.

```bash
cli-kit tabs "npm run dev" "npm test" "npm run deploy"
```

<p align="center"><img src="previews/tabs.gif" width="560" alt="Five tabs in a terminal: dev, tests, agent, deploy, and db. Each has an icon that spins while its command runs and turns into a green check when it is done. All five open side by side, and the agent's card turns orange because it is asking: Push this to main? One click opens it, it is answered with y, and carries on"></p>

- **`1` to `9`, the arrows, or a click** opens a tab. `o` shows all of them at once.
- **When a command asks you something,** its icon turns gold, and its card turns orange. Press `y` or `n`, or press `i` to type a longer answer.
- **`t` starts a new tab,** `r` runs a command again, `x` closes a tab, and `q` leaves and stops them all.
- **Name a tab** by putting the name first: `cli-kit tabs api="node server.js"`.
- **It is for commands that print lines.** One that takes over the whole window, such as `vim` or `top`, needs a window of its own.
- It needs a window 50 wide and 18 high.

In code, `tabsNew([{ name, cmd }])` makes the tabs, `push(i, line)` adds a line to one, `set(i, 'ask')` changes its icon, and `draw(seconds).lines()` gives the lines to draw. In Python it is `Tabs([(name, cmd)])`, with the same `push`, `set`, and `draw`.

### A crowd for your tests

Every test that passes is another face in a dark room. When one fails, they all turn and look at it.

```bash
cli-kit crowd npm test
```

<p align="center"><img src="previews/crowd.gif" width="480" alt="A terminal where faces made of gray dots fill five rows, one for each test that passes. Then one test fails, a red face comes up in the middle, and everyone turns to look at it. Under them it says 26 passed, 1 failed, logs in with the wrong password"></p>

- **It reads** jest, vitest, mocha, node, pytest, go, cargo, and TAP.
- **If a test fails,** you get its name, and then everything your command printed. The exit code stays the same, so it works in a script.
- **If they all pass,** the crowd jumps.
- **In a small window,** your command runs as usual, without the crowd.
- `cli-kit crowd` on its own shows a made-up run.

In code, `crowdRead(text)` gives the tests in what a command printed, and `crowdLines(seconds, tests)` gives the lines to draw. In Python they are `crowd_read` and `crowd_lines`.

### A toaster for slow commands

The bread browns while the command runs, and pops when it is done: golden if it worked, burnt if it failed.

```bash
cli-kit toast npm test
```

<p align="center"><img src="previews/toast.gif" width="560" alt="A terminal with a chrome toaster in it. A slice of bread glows behind the window while npm test runs, then pops up burnt and smoking next to the words npm test failed. A new slice drops in, and this one pops up golden, with a green check mark and 42 passed."></p>

- **Put it in front of any command.** The time and the last line it printed sit under the toaster.
- **If it failed, you see everything it printed** after the pop, and the exit code is the command's own.
- **`cli-kit toast` alone** plays a sample.

### Commands as a checklist

Runs your commands in order. Each one gets a tick and its time, and you only see the output of the one that failed.

<p align="center"><img src="previews/steps.gif" width="420" alt="A terminal running cli-kit steps with three commands: npm install gets a green tick and its time, npm test gets a red cross and its output is shown, and npm run build never starts"></p>

```sh
cli-kit steps "npm install" "npm test" "npm run build"
python3 cli_kit.py steps "npm install" "npm test" "npm run build"
```

```
✔ npm install     2.4s
✖ npm test        1.6s
· npm run build
Stopped at step 2 of 3
```

It stops at the first command that fails, prints what that command said, and passes on its exit code, so it works in scripts. In a log file or a CI run it prints one plain line for each step.

In code a step is a command, or a name and a function: `await stepsRun(['npm install', ['Check types', checkTypes]])` in Node and `steps_run(['npm install', ('Check types', check_types)])` in Python. For the picture alone, `steps({ items: [{ name: 'npm test', state: 'run', seconds: 0.8 }] })` gives the lines back; a state is `todo`, `run`, `done`, or `fail`.

### Parallel bars

<p align="center"><img src="previews/parallel.gif" width="420" alt="A terminal running cli-kit parallel: four commands run at once, npm test, npm run lint, npm run build, and npm run types, each on its own row with a sliding block and a timer, turning green with its own time as it ends, over a line that counts how many are done."></p>

Run several commands at once, with a row for each. A block slides back and forth while one is busy, and its row turns green with its time when it ends, or red if it fails.

```sh
cli-kit parallel "npm test" "npm run lint" "npm run build"
cli-kit parallel --show "npm test" "npm run lint"
python3 cli_kit.py parallel "pytest" "ruff check ."
```

```
◎ npm test                  ████       4s
✔ npm run lint   ████████████████    2.4s
◌ npm run build         ████           4s
✔ npm run types  ████████████████    3.4s

2 of 4 done  4s
```

When they have all ended, you get what the failed ones printed, each under its own name, and the exit code is the first one that failed. Add `--show` to get what every command printed. A shell command can't say how far along it is, so its row shows time and not a percent.

In your own code the work knows its progress, so the bars fill. With no commands, `cli-kit parallel` plays a sample of that:

```
✔ lint        ███████████████████    2.4s
◉ unit tests  █████████████▏          69%
✔ types       ███████████████████    3.4s
✔ format      ███████████████████    1.6s
◎ build       ███████▉                41%
○ docs        █████████▌              50%

3 of 6 done  4s
```

In code, add a bar for each task, and move each one as its work goes on:

```js
const { parallelLive } = require('cli-kit');
const bars = parallelLive();
const lint = bars.add('lint'), build = bars.add('build');
build.set(0.4);
lint.done();
build.fail('no network');
bars.stop();
```

```python
from cli_kit import parallel_live
with parallel_live() as bars:
    lint, build = bars.add('lint'), bars.add('build')
    build.set(0.4)
    lint.done()
```

A bar that is done turns green and shows how long it took. One that fails turns red where it stopped. For the lines alone, `parallel({ tasks, seconds })` gives them back in Node, and `parallel(tasks, seconds)` in Python. To run commands from code, it is `await parallelRun(['npm test', 'npm run lint'])` in Node and `parallel_run(['pytest', 'ruff check .'])` in Python.

### A waterfall

<p align="center"><img src="previews/waterfall.gif" width="420" alt="A terminal running cli-kit falls with three commands: npm ci, npm run build, and npm test. Each is a blue river as long as the time it took. When one ends, the water falls two rows down to the next, and at the end it lands in a pool across the bottom."></p>

Run commands one after another, drawn as water. Each step is a river as long as the time it took. When it ends, the water falls to the next step, so the long river is the slow step. When every step has passed, it lands in a pool.

```sh
cli-kit waterfall "npm ci" "npm run build" "npm test"
cli-kit falls --show "npm ci" "npm test"
python3 cli_kit.py waterfall "pip install -r requirements.txt" "pytest"
```

```
✔ npm ci        ▂▃▄▃▂                1.8s
                   ▓▒
                   ██
✔ npm run build     ▆▁▂▃▄▃▂▁▂        2.6s
                           ▓▒
                           ██
◉ npm test                  ▆▃▄▃       1s



2 of 3 done  5s
```

It stops at the first step that fails. That river turns red, the steps after it stay dim, you get what the failed step printed, and its exit code is passed on. Add `--show` to get what every step printed. `cli-kit falls` is the same command, shorter to type.

For the lines alone, `waterfall({ steps, now })` gives them back in Node, and `waterfall(steps, now)` in Python. A step is its name, when it started and ended in seconds, and its state. `waterfallRun` and `waterfall_run` run commands from code.

### A departure board

<p align="center"><img src="previews/board.gif" width="420" alt="A terminal running cli-kit board with four commands: pytest, ruff check, mypy, and docker build. Each is a row on a split-flap board, its letters flipping through the alphabet until they land, with RUNNING in yellow turning to DONE in green and a clock for each."></p>

Run several commands at once on a split-flap board, like the ones in train stations. Each letter flips through the alphabet until it lands. A row says RUNNING in yellow with its own clock, then flips to DONE in green or FAILED in red.

```sh
cli-kit board "npm test" "npm run lint" "npm run build"
cli-kit board --show "npm test" "npm run lint"
python3 cli_kit.py board "pytest" "ruff check ." "mypy ."
```

```
TASK                      STATUS    TIME
PYTEST                    RUNNING   0:04
RUFF CHECK .              DONE      0:01
MYPY .                    DONE      0:03
DOCKER BUILD .            RUNNING   0:04
```

When they have all ended, you get what the failed ones printed, each under its own name, and the exit code is the first one that failed. Add `--show` to get what every command printed.

Anything that prints lines can drive the board, too. A line like `api: building` sets that row's status, and the row is added the first time its name shows up:

```sh
./deploy.sh | cli-kit board -
```

DONE, OK, PASSED, and READY are green. FAILED and ERROR are red. WAITING and QUEUED are dim. Any other word is yellow, and its clock runs until the row turns green or red.

In code, a row flips when you set it:

```js
const b = require('cli-kit').boardLive();
b.set('api', 'building');
b.set('api', 'done');
await b.stop();
```

```python
from cli_kit import board_live

with board_live() as b:
    b.set('api', 'building')
    b.set('api', 'done')
```

For the lines alone, `board({ rows })` gives them back in Node, and `board(rows)` in Python. `boardFlap(from, to, t, width)` is one field, t seconds into its change.

### An aquarium for slow commands

<p align="center"><img src="previews/aquarium.gif" width="420" alt="A terminal running cli-kit fish make: fish, a shark, and a turtle swim across the window for nine seconds, then scatter, and the build's output is printed."></p>

Put `cli-kit aquarium` in front of a slow command. Fish, a shark, and a turtle swim across the window while it runs, and scatter when it ends. Then you get the command's output.

```sh
cli-kit aquarium npm test
cli-kit fish make
cli-kit aquarium
python3 cli_kit.py aquarium npm test
```

```
~  ~~~ ~ ~~ ~  ~~~ ~ ~~ ~  ~~~ ~ ~~ ~  ~~
        ><>
                  <°)))><
               °                /|
                           ><(_____°>o
       <><
    o      ><(((°>            (
      )                      ><>   )
      (       o(:::)=         (    (
▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁

npm test  12s
```

The command's own exit code is passed on, so it still works in scripts. Its output is held until the fish have left, so use it for commands that don't ask you questions. With no command it is only the fish, until you press a key. `cli-kit fish` is a shorter name for the same thing.

In code, `await aquariumRun(['npm', 'test'])` in Node and `aquarium_run(['npm', 'test'])` in Python give back the exit code, the seconds, and the output. For the picture alone, `aquarium({ t })` gives the 10 lines back in Node, and `aquarium(t)` in Python.

## Text and charts

### 12 ways to print a line

Typewriter, flip, decode, slide, unfold, squeeze, wave, fade, highlight, shuffle, glitch, and rain. Each one prints your text with a small effect, then leaves the plain text on the line.

<p align="center"><img src="previews/print.gif" width="560" alt="Twelve ways to print hello, world, each one on its own line"></p>

```
cli-kit print
cli-kit print decode "shipping it"
python3 cli_kit.py print flip "hello, world"
node print.js
```

In your own code it is one call. Python:

```python
from cli_kit import reveal
reveal('hello, world', 'decode')
```

Node:

```js
const { reveal } = require('cli-kit');
await reveal('hello, world', 'decode');
```

For the text alone, `effect('decode', 'hello, world', seconds)` gives the line at that moment, in both.

Good to know: every effect uses whole characters only. Gray comes from the 256 colors, highlight is the terminal's own inverse, and glitch uses red and cyan. In a log file or a CI run, `reveal` prints the plain text once. It is not in the Rust version yet.

### Thermal typing

Each letter you type heats up with how fast you are typing, like a thermal camera: blue when slow, then purple, red, orange, and yellow when fast. The cell behind it is tinted the same way, so a fast word glows like a heat map, then cools back to normal in about three seconds.

```bash
eval "$(cli-kit heat)"
```

<p align="center"><img src="previews/heat.gif" width="560" alt="A terminal with thermal typing on: git add typed slowly gets a faint purple tint behind it, then touch notes.md typed fast lights up with a bright yellow band behind the letters that cools through orange, red, and purple back to plain text."></p>

- **Only the color changes.** What you type, and what runs, stay exactly the same, and the line that runs is left in its normal color.
- **Pasted text stays cool**, and so do lines brought back from history. Only real typing heats up.
- **The tint fades into your own background.** It asks the terminal for its background color once, so it works on dark and light themes. Turn the tint off with `CLI_KIT_HEAT_GLOW=0`.
- **zsh 5.9 or newer**, which is what macOS ships. Full color where the terminal has it, and five steps of color where it doesn't.
- Keep it on with `echo 'eval "$(cli-kit heat)"' >> ~/.zshrc`. Turn it off with `heat-off`.

### Charts

Six charts: a line, columns, candles, a heat map, bars, and a ring. With no numbers it plays the six from the video. With your own, it draws them.

<p align="center"><img src="previews/charts.gif" width="420" alt="A terminal running cli-kit charts: a line of dots, columns, candles, a heat map, bars for the days of the week, and a ring, all six moving"></p>

```
cli-kit charts
seq 1 20 | cli-kit charts line
cli-kit charts columns 3 9 4 7
cli-kit charts bars "mon 6" "tue 9" "wed 4"
cli-kit charts ring 65%
python3 cli_kit.py charts
node charts.js
```

Numbers can be typed after the name or piped in. For `candles`, `heat`, and `bars`, each line you pipe in is one candle (open, high, low, close), one row, or one bar (a name, then a number).

In your code it is `chart(kind, data)`, in Python and in Node, and it gives the lines back:

```python
from cli_kit import chart
print('\n'.join(chart('line', [3, 9, 4, 7], width=40, height=5)))
```

```js
const { chart } = require('cli-kit');
console.log(chart('bars', [['mon', 6], ['tue', 9]], { width: 40 }).join('\n'));
```

Good to know: `low` and `high` set the bottom and the top of a chart, which keeps a live one from jumping as the numbers change. Without them they come from your numbers. It is not in the Rust version.

## Games and fun

### Play snake while the install runs

Put `cli-kit snake` in front of an install. Every package that comes in is food, and the arrow keys steer the snake.

```bash
cli-kit snake npm install
```

<p align="center"><img src="previews/snake.gif" width="560" alt="A terminal running cli-kit snake npm install: a green snake moves around a dotted board and eats a small colored square for each package, named in the line above, growing as it goes. At the end the last line says npm install done, ate 10 of 10 packages."></p>

When the install ends, the board clears and leaves one line, then everything the command printed, with its exit code passed on:

```
✔ npm install  done in 9s  ·  ate 10 of 10 packages
```

- **Keys:** the arrow keys, or W, A, S, and D. The edges wrap around.
- **You can't break the install.** Running into yourself only costs your length. Control-C stops the command and puts the window back.
- **Real names:** with npm, it asks npm to say which packages it fetches, and those extra lines are not shown afterward. With pip and cargo, it reads the names from what they print. With any other command, each line printed is a food.
- **No keyboard:** in a script, a pipe, or with `--auto`, the snake plays itself.
- `cli-kit snake` alone plays a sample. The same command works in the Python package.

In code: `snakeRun(['npm', 'install'])` in Node and `snake_run(['npm', 'install'])` in Python. To draw the board yourself, use `snakeStart`, `snakeStep`, and `snake`.

### Play breakout while your tests run

Put `cli-kit breakout` in front of your tests. Every test file the run names becomes a brick, and the arrow keys move the paddle.

```bash
cli-kit breakout npm test
```

<p align="center"><img src="previews/breakout.gif" width="560" alt="A terminal running cli-kit breakout npm test: rows of colored bricks named auth, cart, pay, user, and more, a white ball, and a paddle at the bottom. The ball breaks the bricks one by one while a counter climbs. At the end the last line says npm test done, broke 12 of 12 tests."></p>

When the tests end, the board clears and leaves one line, then everything the tests printed, with their exit code passed on:

```
✔ npm test  done in 17s  ·  broke 12 of 12 tests
```

- **Keys:** left and right arrows, or A and D. Where the ball lands on the paddle sets its angle.
- **You can't break the tests.** A missed ball comes back on the paddle. A failed run still fails with the same exit code. Control-C stops it and puts the window back.
- **Real names:** it reads test file names from Vitest, Jest, pytest, Go, and cargo. With any other command, each line printed is a brick.
- **No keyboard:** in a script, a pipe, or with `--auto`, the paddle plays itself.
- `cli-kit breakout` alone plays a sample. The same command works in the Python package.

In code: `breakoutRun(['npm', 'test'])` in Node and `breakout_run(['npm', 'test'])` in Python. To draw the board yourself, use `breakoutStart`, `breakoutAdd`, `breakoutStep`, and `breakout`.

### A game while it builds

<p align="center"><img src="previews/play.gif" width="560" alt="A terminal running cli-kit play: a stick figure runs along the bottom of the window and jumps over the words any, TODO, null, warn, unused, and peer as the build prints its warnings. It trips on eslint, falls flat, gets up, and the streak starts again. At the flag the last line says jumped 6 of 7 warnings."></p>

Put `cli-kit play` in front of a slow command. A runner crosses the window, and every warning the command prints comes at it as a word to jump over. Errors come in red. Space or the up arrow jumps. Hit a word and the runner falls flat, gets up a second later, and your streak goes back to zero. When the command ends, the runner reaches the flag, and you get the command's output. Clear every warning and it is a clean run: the runner jumps for joy at the flag.

```sh
cli-kit play npm run build
cli-kit play --auto make
cli-kit play
python3 cli_kit.py play npm run build
```

```
warn page.tsx: eslint react-hooks/exhausti
jumped 2 of 4   streak 2                3s
      .-~-.
       o                                .-
      /|/                  .--.
      / >

         TODO                 eslint
──────────────────────────────────────────
    ., .,,   .      ,  ,  .            .
```

The top line is the last thing the command printed, and the clock beside the score is real time: a build never says how far along it is, so there is no percent. The command's own exit code is passed on, so it still works in scripts. Its output is held until the game ends, so use it for commands that don't ask you questions. `--auto` lets the runner jump by itself. With no command it plays a sample build of twelve seconds, and nothing is run. Control-C stops the command.

In code, `await playRun(['npm', 'run', 'build'])` in Node and `play_run(['npm', 'run', 'build'])` in Python give back the exit code, the seconds, the output, how many warnings were jumped, the best streak, and whether it was a clean run. For the picture alone, `play({ t, obstacles, jumps })` gives the 10 lines back in Node, and `play(t, obstacles, jumps)` in Python.

### Multiplayer terminal

Someone on your Wi-Fi joins your command line. They get their own colored caret and a name tag, and can type and fix the line with you. Only you can run it.

```bash
cli-kit pair
```

<p align="center"><img src="previews/pair.gif" width="560" alt="A terminal where cli-kit pair is run. It prints invite copied and a join command, then Alex joined with a purple dot. Ben types npm run biuld. A purple tag reading Alex appears above the line, a purple caret moves into the typo and fixes it to build, and Ben presses Enter. The build runs and a new prompt appears."></p>

- **`cli-kit pair` prints a join command and copies it.** Send it to the other person. They paste it into their own terminal, and their caret shows up in your line.
- **Everyone types in the same line.** Each person has a color, and a name tag sits above their caret while they type. `--as Alex` sets the name.
- **It edits like your own shell.** Arrows and word jumps, up and down for earlier lines, and Tab to finish commands and file names, for the host and for guests. Up to four guests can join.
- **Only the host's Enter runs the line**, on the host's machine. A guest's keys can only edit the text. A guest's Enter asks: the host sees "Alex asks to run it" and decides.
- **What you run gets a real terminal.** Colors stay, progress bars redraw in place, and a command that asks a question gets its answer from the host's keyboard. Guests see the output.
- **It needs the same network and a code.** It only listens while it runs, a joiner needs the four-letter code, and five wrong codes close the invite. Nothing leaves your network and nothing is encrypted, so use it on a network you trust.

Good to know: `cd` works and is kept. Full-screen programs like `vim` or `top` work for the host, but a guest only sees a rough copy. Tab leaves out names that would need quotes. Ctrl-C stops a running command, and Ctrl-D on an empty line ends the session. Node and Python can join each other.

In code, the shared line is plain functions that only make text: `pairKey(state, id, key)` gives the line after one key from one person, `pairView(state, me, { prompt, names })` gives the tag row, the line, and where your cursor goes, and `pairFill(start, names)` gives what Tab adds. In Python they are `pair_key`, `pair_view`, and `pair_fill`.

### A pet on your prompt

<p align="center"><img src="previews/pet.gif" width="420" alt="A terminal with a small face at the right end of the prompt: it jumps when npm test passes, winces when a cd fails, and falls asleep after five idle seconds"></p>

A small pet sits at the end of your prompt. It jumps when a command works, winces when one fails, blinks, yawns, and falls asleep after five idle seconds. It gets a little bigger after 3 days in a row, and again after 7.

```sh
eval "$(cli-kit pet --shell)"
```

```
~ % npm test                    (o.o)
~ %                           \(^o^)/
~ % cd projcts
~ %                             (>.<)
~ %                          (-.-) zZ
```

That line lasts until you close the window. Put it in your `~/.zshrc` to keep the pet. In zsh it sits at the right end of the prompt and moves on its own; in bash it sits at the start and changes with each command. `cli-kit pet` shows the pet and its days in a row.

For the face alone: `pet(mood='good', since=0)` in Python, and `pet({ mood: 'good', since: 0 })` in Node.

### The weather, in the window

<p align="center"><img src="previews/weather.gif" width="420" alt="A terminal running cli-kit weather: drizzle falls over a small skyline at night, the windows are lit, and puddles spread on the street, with New York and 58°F at the top"></p>

It looks up the real forecast and plays it in your terminal: rain falls and puddles spread, snow piles up, the sun shines, and at night the windows light up.

```sh
cli-kit weather
cli-kit weather tokyo
cli-kit weather --demo snow
python3 cli_kit.py weather
node weather.js
```

With no name it uses the city your clock is set to. When two places share a name, add the state or the country: `cli-kit weather paris, texas` or `cli-kit weather portland me`. The forecast is from [open-meteo.com](https://open-meteo.com), which needs no account, and only the place name is sent. `--demo` needs no network and takes `clear`, `cloudy`, `fog`, `drizzle`, `rain`, `snow`, or `storm`. Press Ctrl-C to stop.

For the picture alone, `weather(kind, t)` gives the 18 lines back, in Python (`from cli_kit import weather`) and in Node (`const { weather } = require('cli-kit')`).

### It's snowing in the terminal

Run a command with `snow` in front and it snows on the output. The flakes fall around the text and settle on top of the letters.

```bash
cli-kit snow cal
```

<p align="center"><img src="previews/snow.gif" width="560" alt="A terminal showing the December 2026 calendar. Snowflakes fall down the window, and small white caps of snow build up on top of the letters and along the bottom edge."></p>

- **Any key stops it**, and the command's output is left behind as usual, with its exit code passed on.
- **Pipe text in** with `git log | cli-kit snow`, or run `cli-kit snow` alone for only snow, settling along the bottom.
- `--seconds 10` stops it by itself. In Node and Python, `snowStart`, `snowStep`, and `snowDraw` give each frame as lines of text.

### Sunset terminal

The window's background follows the sun where you are: warm through golden hour, purple at dusk, deep blue at night, and your own color by day.

```bash
eval "$(cli-kit sunset init)"
```

<p align="center"><img src="previews/sunset.gif" width="560" alt="A terminal where cli-kit sunset is run. It prints sunrise 7:19 AM and sunset 4:35 PM, with a strip of the day's colors. A marker moves along the strip while a clock runs through the day, and the whole window turns from deep blue to its usual dark gray, to warm amber at golden hour, to purple at dusk, and back to deep blue at night."></p>

- **Add that line to `~/.zshrc`** and the background keeps in step, checked once a minute at the prompt. `sunset-off` gives you your own background back.
- **`cli-kit sunset` shows today's times** and plays the last 24 hours through in eight seconds, slowing down around sunrise and sunset, and ending on the color for now.
- **The times are worked out on your machine** from the date and the city of your time zone. Nothing is looked up online. For the exact place, say it once: `cli-kit sunset --at 40.75,-74`.
- It works over a light background too, and in any terminal that lets a program set its background, Terminal on the Mac included.

### Your day in the terminal, as a map

Every folder you worked in today is a stop on a line, with the time you got there and how many commands you ran. Pick a stop and you are back in that folder.

```bash
trail
```

<p align="center"><img src="previews/trail.gif" width="560" alt="A terminal showing today as a vertical line of five stops, each with a time, a folder, and a count of commands. The highlight moves up two stops to acme-site, showing its last three commands, then Enter prints a green check and back in acme-site."></p>

- **Set it up once.** Add `eval "$(cli-kit trail init)"` to `~/.zshrc` and open a new window. See a sample day first with `cli-kit trail --demo`.
- **Up and down pick a stop, Enter takes you there.** The stop under the highlight shows the last three commands you ran in it. `q` closes the map.
- **It stays on your machine.** The line in `~/.zshrc` notes the time, the folder, and the command in `~/.cli-kit-trail`, and nothing leaves it. `cli-kit trail clear` deletes the notes.
- Needs zsh. The map itself is plain text from `trail()` in Node and Python, so it can go anywhere.

### A Christmas tree

A tree made of the characters `git log --graph` draws with. The lights twinkle and it snows.

<p align="center"><img src="previews/christmas.gif" width="420" alt="A terminal running cli-kit christmas: a Christmas tree drawn with slashes and bars in the middle of the window, with a yellow star, colored lights that twinkle, and snow falling"></p>

```sh
cli-kit christmas
cli-kit christmas --log
python3 cli_kit.py christmas
node christmas.js
```

`--log` hangs your last seven commits beside the tree, newest at the top, when you run it inside a git project. Press Ctrl-C to stop.

For the picture alone, `christmas(seconds)` gives the 15 lines back, in Python (`from cli_kit import christmas`) and in Node (`const { christmas } = require('cli-kit')`).

## License

MIT, © 2026 Ben Gordon. Free to use, change, and share. Keep the license and the copyright line with any copy.

Made by Benji, [@benjix](https://x.com/benjix) on X.
