# CLI kit

24 loading states and 23 agent spinners, made only of typed characters. Nothing to install besides [Node](https://nodejs.org).

<p>
<img src="previews/bars-1.gif" width="49%" alt="Twelve loading states: smooth, fade, water, bricks, snake, train, domino, zip, mow, lights, fuse, and almost">
<img src="previews/bars-2.gif" width="49%" alt="Twelve loading states: pacman, classic, pong, decode, fish, hearts, barcode, battery, disco, bowling, popcorn, and volume">
</p>
<p>
<img src="previews/spinners-1.gif" width="49%" alt="Agent spinners: thinking, searching, reading, writing, installing, compiling, running tests, retrying, thinking deeper, waiting for you, deploying, and done">
<img src="previews/spinners-2.gif" width="49%" alt="Agent spinners: planning, random selection, streaming, spinning up, undoing, handing off, compacting, reviewing, connecting, finding the bug, rate limited, and done">
</p>

## Watch them

```bash
git clone https://github.com/benjilx/cli-kit
cd cli-kit
node bars.js
node spinners.js
```

Add a name to watch just one:

```bash
node bars.js hearts
node spinners.js searching
```

A small window shows twelve at a time. Make it bigger to see them all.

Or browse them one by one here: [24 loading states](#all-24) and [23 agent spinners](#all-23).

## Use a loading state

Copy `bars.js` into your project.

```js
const { bar } = require('./bars.js');

process.stdout.write('\r' + bar('hearts', done / total));
```

`bar(name, progress, width)` takes progress from 0 to 1. The width is 26 characters unless you pass another one. Use 20 or more. `almost` and `decode` spell out a sentence, so they look best at 26.

### All 24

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

## Use a spinner

Copy `spinners.js` and `spinners.json` into your project.

```js
const { spin } = require('./spinners.js');

const stop = spin('searching', 'the docs');
// when the work is done
stop('Found it');
```

Not using Node? `spinners.json` has every frame and its speed in milliseconds, so it works in any language.

### All 23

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
| <img src="previews/spinners/done.gif" width="237" alt="Done spinner"> | `spin('done')` |

## License

MIT. Free to use, change, and share.

Made by Benji, [@benjix](https://x.com/benjix) on X.
