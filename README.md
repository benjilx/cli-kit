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

| Name | Preview | Code |
| :-- | :-- | :-- |
| smooth | <img src="previews/bars/smooth.gif" width="365" alt="smooth loading state"> | `bar('smooth', progress)` |
| fade | <img src="previews/bars/fade.gif" width="365" alt="fade loading state"> | `bar('fade', progress)` |
| water | <img src="previews/bars/water.gif" width="365" alt="water loading state"> | `bar('water', progress)` |
| bricks | <img src="previews/bars/bricks.gif" width="365" alt="bricks loading state"> | `bar('bricks', progress)` |
| snake | <img src="previews/bars/snake.gif" width="365" alt="snake loading state"> | `bar('snake', progress)` |
| train | <img src="previews/bars/train.gif" width="365" alt="train loading state"> | `bar('train', progress)` |
| domino | <img src="previews/bars/domino.gif" width="365" alt="domino loading state"> | `bar('domino', progress)` |
| zip | <img src="previews/bars/zip.gif" width="365" alt="zip loading state"> | `bar('zip', progress)` |
| mow | <img src="previews/bars/mow.gif" width="365" alt="mow loading state"> | `bar('mow', progress)` |
| lights | <img src="previews/bars/lights.gif" width="365" alt="lights loading state"> | `bar('lights', progress)` |
| fuse | <img src="previews/bars/fuse.gif" width="365" alt="fuse loading state"> | `bar('fuse', progress)` |
| almost | <img src="previews/bars/almost.gif" width="365" alt="almost loading state"> | `bar('almost', progress)` |
| pacman | <img src="previews/bars/pacman.gif" width="365" alt="pacman loading state"> | `bar('pacman', progress)` |
| classic | <img src="previews/bars/classic.gif" width="365" alt="classic loading state"> | `bar('classic', progress)` |
| pong | <img src="previews/bars/pong.gif" width="365" alt="pong loading state"> | `bar('pong', progress)` |
| decode | <img src="previews/bars/decode.gif" width="365" alt="decode loading state"> | `bar('decode', progress)` |
| fish | <img src="previews/bars/fish.gif" width="365" alt="fish loading state"> | `bar('fish', progress)` |
| hearts | <img src="previews/bars/hearts.gif" width="365" alt="hearts loading state"> | `bar('hearts', progress)` |
| barcode | <img src="previews/bars/barcode.gif" width="365" alt="barcode loading state"> | `bar('barcode', progress)` |
| battery | <img src="previews/bars/battery.gif" width="365" alt="battery loading state"> | `bar('battery', progress)` |
| disco | <img src="previews/bars/disco.gif" width="365" alt="disco loading state"> | `bar('disco', progress)` |
| bowling | <img src="previews/bars/bowling.gif" width="365" alt="bowling loading state"> | `bar('bowling', progress)` |
| popcorn | <img src="previews/bars/popcorn.gif" width="365" alt="popcorn loading state"> | `bar('popcorn', progress)` |
| volume | <img src="previews/bars/volume.gif" width="365" alt="volume loading state"> | `bar('volume', progress)` |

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

| Name | Preview | Code |
| :-- | :-- | :-- |
| Thinking | <img src="previews/spinners/thinking.gif" width="270" alt="Thinking spinner"> | `spin('thinking')` |
| Searching | <img src="previews/spinners/searching.gif" width="270" alt="Searching spinner"> | `spin('searching')` |
| Reading | <img src="previews/spinners/reading.gif" width="270" alt="Reading spinner"> | `spin('reading')` |
| Writing | <img src="previews/spinners/writing.gif" width="270" alt="Writing spinner"> | `spin('writing')` |
| Installing | <img src="previews/spinners/installing.gif" width="270" alt="Installing spinner"> | `spin('installing')` |
| Compiling | <img src="previews/spinners/compiling.gif" width="270" alt="Compiling spinner"> | `spin('compiling')` |
| Running tests | <img src="previews/spinners/runningTests.gif" width="270" alt="Running tests spinner"> | `spin('runningTests')` |
| Retrying | <img src="previews/spinners/retrying.gif" width="270" alt="Retrying spinner"> | `spin('retrying')` |
| Thinking deeper | <img src="previews/spinners/thinkingDeeper.gif" width="270" alt="Thinking deeper spinner"> | `spin('thinkingDeeper')` |
| Waiting for you | <img src="previews/spinners/waitingForYou.gif" width="270" alt="Waiting for you spinner"> | `spin('waitingForYou')` |
| Deploying | <img src="previews/spinners/deploying.gif" width="270" alt="Deploying spinner"> | `spin('deploying')` |
| Planning | <img src="previews/spinners/planning.gif" width="270" alt="Planning spinner"> | `spin('planning')` |
| Random selection | <img src="previews/spinners/randomSelection.gif" width="270" alt="Random selection spinner"> | `spin('randomSelection')` |
| Streaming | <img src="previews/spinners/streaming.gif" width="270" alt="Streaming spinner"> | `spin('streaming')` |
| Spinning up | <img src="previews/spinners/spinningUp.gif" width="270" alt="Spinning up spinner"> | `spin('spinningUp')` |
| Undoing | <img src="previews/spinners/undoing.gif" width="270" alt="Undoing spinner"> | `spin('undoing')` |
| Handing off | <img src="previews/spinners/handingOff.gif" width="270" alt="Handing off spinner"> | `spin('handingOff')` |
| Compacting | <img src="previews/spinners/compacting.gif" width="270" alt="Compacting spinner"> | `spin('compacting')` |
| Reviewing | <img src="previews/spinners/reviewing.gif" width="270" alt="Reviewing spinner"> | `spin('reviewing')` |
| Connecting | <img src="previews/spinners/connecting.gif" width="270" alt="Connecting spinner"> | `spin('connecting')` |
| Finding the bug | <img src="previews/spinners/findingTheBug.gif" width="270" alt="Finding the bug spinner"> | `spin('findingTheBug')` |
| Rate limited | <img src="previews/spinners/rateLimited.gif" width="270" alt="Rate limited spinner"> | `spin('rateLimited')` |
| Done | <img src="previews/spinners/done.gif" width="270" alt="Done spinner"> | `spin('done')` |

## License

MIT. Free to use, change, and share.

Made by Benji, [@benjix](https://x.com/benjix) on X.
