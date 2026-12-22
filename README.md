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

## Use a loading state

Copy `bars.js` into your project.

```js
const { bar } = require('./bars.js');

process.stdout.write('\r' + bar('hearts', done / total));
```

`bar(name, progress, width)` takes progress from 0 to 1. The width is 26 characters unless you pass another one. Use 20 or more. `almost` and `decode` spell out a sentence, so they look best at 26.

Names: `smooth`, `fade`, `water`, `bricks`, `snake`, `train`, `domino`, `zip`, `mow`, `lights`, `fuse`, `almost`, `pacman`, `classic`, `pong`, `decode`, `fish`, `hearts`, `barcode`, `battery`, `disco`, `bowling`, `popcorn`, and `volume`.

## Use a spinner

Copy `spinners.js` and `spinners.json` into your project.

```js
const { spin } = require('./spinners.js');

const stop = spin('searching', 'the docs');
// when the work is done
stop('Found it');
```

Names: `thinking`, `searching`, `reading`, `writing`, `installing`, `compiling`, `runningTests`, `retrying`, `thinkingDeeper`, `waitingForYou`, `deploying`, `planning`, `randomSelection`, `streaming`, `spinningUp`, `undoing`, `handingOff`, `compacting`, `reviewing`, `connecting`, `findingTheBug`, `rateLimited`, and `done`.

Not using Node? `spinners.json` has every frame and its speed in milliseconds, so it works in any language.

## License

MIT. Free to use, change, and share.

Made by Benji, [@benjix](https://x.com/benjix) on X.
