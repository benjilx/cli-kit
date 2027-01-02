#!/usr/bin/env node
// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// npx github:benjilx/cli-kit            the loading states
// npx github:benjilx/cli-kit spinners   the agent spinners
// npx github:benjilx/cli-kit tqdm       the twelve tqdm bars
// npx github:benjilx/cli-kit toys       the ten that are two lines tall
// npx github:benjilx/cli-kit hearts     just one
// npx github:benjilx/cli-kit add limits  copies one piece into your project, with only the files it needs
// cli-kit run installing -- npm install   a spinner while a command runs
// cli-kit bar hearts 40                   one bar at 40%, for shell scripts
// cli-kit breakout npm test             play breakout while it runs: every test file it names is a brick, and the arrow keys move the paddle
// cli-kit snake npm install             play snake while it runs: every package it installs is food, and the arrow keys steer
// cli-kit controls                       ten controls drawn as text: color slider, range, button, stepper, chips, dropdown, picker wheel, switch, search, dial
// cli-kit controls wheel                 try one with real keys: wheel, toggle, search, dial, stepper, or range
// cli-kit subway                         the git history of this project as a subway map
// cli-kit print                          twelve ways to print one line
// cli-kit print decode "shipping it"      one of them, with your own words
// cli-kit waves                          a download that fills the window with water
// cli-kit monitor [host]                 ping, but it's a heart monitor
// cli-kit blood                          six loading states in blood red
// cli-kit loaders                        eighteen loaders made of blocks, dots, lines, and color: shine, comet, liquid, dominoes, cells, roller, typewriter, tide, thread, and more
// cli-kit live                           eight spinners that show what the job is doing: radar, breath, morse, orbit, metronome, dice, pulse, lock
// cli-kit push                           git push, but it's a rocket launch
// cli-kit charts                         six live charts
// seq 1 20 | cli-kit charts line          a chart of your own numbers: line, columns, candles, heat, bars, ring
// cli-kit weather [city]                 the weather outside, in the window
// cli-kit christmas                      a Christmas tree: the lights twinkle and it snows
// cli-kit christmas --log                the same tree with your last seven commits beside it
// cli-kit christmas loaders              twelve Christmas loaders in color: tree, cane, globe, deer, and more
// cli-kit christmas gift -- npm install  one of them while a command runs
// git branch | cli-kit pick              choose one from any list with the arrow keys
// cli-kit steps "npm install" "npm test"   run commands as a checklist; only a failure shows its output
// cli-kit allow git push origin main     a permission card: Allow once, Always allow, or No
// cli-kit ask "Which one?" "A" "B"        a question card: pick a choice, or type something else
// cli-kit statusline --setup             a status line for Claude Code, Grok Build, and the Antigravity CLI
// cli-kit agents                         a subagent tree: an agent and the agents it started, live
// cli-kit receipt                        an agent receipt: what a run took, printed as a paper receipt
// cli-kit think                          an agent's thinking streams in, then folds into one line
// cli-kit parallel "npm test" "npm run lint"   runs every command at once, with a row for each (with no commands: a sample of several progress bars at once)
// cli-kit waterfall "npm ci" "npm test"     runs the commands one after another, drawn as water falling from step to step (cli-kit falls is the same; with no commands: a sample)
// cli-kit board "npm test" "npm run lint"      runs every command at once on a split-flap departure board (with no commands: a sample)
// cli-kit aquarium npm test              fish swim while a slow command runs, and scatter when it ends (cli-kit fish is the same)
// cli-kit play npm run build             a small game while a slow command runs: every warning it prints is a word to jump over
// cli-kit pair                          multiplayer terminal: someone on your Wi-Fi joins your command line with their own caret and name tag. Only you can run the line
// cli-kit lamp                          dark mode on a pull cord: drag it down and let go, and the whole window goes light or dark
// cli-kit toast npm test                a toaster for slow commands: it pops when they are done, golden if it worked, burnt if it failed
// cli-kit unzip photos.zip              unzip, quite literally: pull the zip down and the files are behind it
// cli-kit upload rocket scp app.js me@example.com:   six upload states: rocket, tube, truck, bottle, airship, cannon. Your file leaves when it is done
// cli-kit elevator npm install          an elevator that opens on the wrong floor until the command is done
// cli-kit galaxy URL                    a download that flies you to a galaxy, as fast as your connection
// cli-kit working searching npm test    one of six glitch agents: thinking, searching, writing, running, asking, done
// cli-kit animals cheetah npm test      one of six glitch animals: cheetah, bat, shark, python, frog, spider. They run around until the command is done
// cli-kit critters dog npm test         one of twelve more glitch animals: dog, octopus, trex, crab, ostrich, chameleon, monkey, kangaroo, beaver, cat, elephant, penguin
// cli-kit safari owl npm test           and twelve more: owl, ram, hippo, pufferfish, pelican, unicorn, alligator, armadillo, dragon, whale, hamster, seal
// cli-kit tools go build               ten loaders tied to dev tools, and the command picks its own: Go, pandas, RabbitMQ, MySQL, OpenClaw, Android, DuckDB, Ghostty, Capy, Ollama
// cli-kit creatures zombie npm test    one of six glitch creatures: zombie, yeti, mummy, cyclops, monster, devil
// cli-kit tools gopher --say "Compiling" --done "Shipped" make build     your own words, with any of the animals, creatures, or glitch spinners
// cli-kit bones writing npm test        a skeleton for each agent state: thinking, reading, writing, searching, waiting, finishing. It works until the command is done
// cli-kit glitch eyes npm test          one of six glitch spinners, until the command is done
// cli-kit action slots npm test         six action spinners: plane, coin, hypnosis, slots, siren, chair. The reels line up when the command is done
// cli-kit git commit -m "fix login"    git in the glitch style: commit, push, pull, merge, stash, revert. It runs the real command
// cli-kit limits context 62             one of six glitch gauges for agents: context, tokens, cost, rate, left, agents. It can be your Claude Code status line
// cli-kit where                         which project used the most Claude Code tokens today, counted from the sessions on this computer
// cli-kit running                       the coding agents running on this computer right now: a face for each, in its own color, and how long it has been going
// cli-kit xray                          the coding agents running here, under an X-ray. A heart slows down as the session limit runs out
// cli-kit stars                         the files Claude Code opens in this folder, as stars. The ones it changes turn gold
// cli-kit tabs "npm run dev" "npm test"   tabs for the commands you keep open. Each one shows if it is running, done, failed, or waiting on you
// cli-kit crowd npm test                your tests as a crowd in a dark room. When one fails, they all turn and look at it
// cli-kit press                         six glitch controls: a switch, a slider, a stepper, a password, a checkbox, and a button. Click them, drag the wire, and type to zip the mouth
// cli-kit chrome                        six controls made of liquid metal: a switch, a slider, a button, tabs, a stepper, and a passcode. Click them, and drag the slider
// cli-kit download song curl -O URL     six download states: photo, song, video, model, font, vacuum. The picture fills in as the file does
// cli-kit fail melt npm test            six error states: crack, fuse, melt, snap, sink, burn. If the command fails, so does the bar
// cli-kit win champagne npm test       six ways to finish: bullseye, champagne, finish, jackpot, summit, fireworks. It only pays off if the command worked
// cli-kit space eclipse npm test       six loaders from space: moon, eclipse, saturn, blackhole, comet, landing. Each one is a real progress bar
// cli-kit planets earth npm test       six more, from our solar system: sun, earth, mars, jupiter, saturn, pluto. Each one is a real progress bar
// cli-kit illusion spiral npm test     six optical illusions: bulge, spiral, tunnel, moire, waves, hidden. Each one is a real progress bar
// cli-kit bubbles [folder]            what is taking up your disk. Pop one, and it goes to the Trash
// cli-kit toss notes-old.txt           delete a file by crumpling it into a paper ball and shooting it at a bin: a make moves it to the Trash, a miss leaves it
// cli-kit sunset                        the window's background follows the sun: warm at golden hour, dusk after sunset, cool at night
// cli-kit globe example.com             a globe turns while the request is out, then stops on the city the reply came from
// cli-kit snow cal                      it snows in the terminal, and the snow settles on top of what the command printed. Any key stops it
// cli-kit cursor npm run build          the cursor is the loader: it rounds into a ring while the command runs, then lands as a check
// cli-kit trail                          your day in the terminal as a map: every folder you worked in is a stop, pick one and jump back
// eval "$(cli-kit heat)"                  thermal typing for zsh: each letter takes a color from how fast you type, and cools
// eval "$(cli-kit typo)"                  autocorrect for zsh: a bubble shows the fix above a mistyped word, space takes it
// cli-kit burn node_modules              rm -rf with a fuse, made safe: it asks, burns, then moves the folder to the Trash; --undo puts it back
// cli-kit make                           draw your own spinner frame by frame, and get the code back
// cli-kit meter                          a usage meter for agents: how much of the plan is used, in big digits
// cli-kit meter --cost                   the same meter in dollars
// your-log | cli-kit compact "summary"    presses the lines you piped in into one
// eval "$(cli-kit pet --shell)"           a small pet on your prompt
// cli-kit border                         the edge of the window is the progress bar, percent in the title
// cli-kit border --fail                  the same install failing: the edge turns red where it stopped
// cli-kit cat                            a cat; then cli-kit cat touch, more, sleep 3, meow
const { BARS, TQDM, ZOO, BLOOD, bar } = require('./bars.js');
const known = n => BARS[n] || TQDM[n] || ZOO[n] || BLOOD[n], names = [...Object.keys(BARS), ...Object.keys(TQDM)].join(', ');
const { spinners, spin } = require('./spinners.js');
const { TOYS } = require('./toys.js');
const { spawn } = require('child_process');

const [name, a, b, ...more] = process.argv.slice(2);
if (name === 'bar') {
  if (!known(a) || isNaN(parseFloat(b))) { console.log(`Like this:  cli-kit bar hearts 40\nLoading states: ${names}`); process.exit(1); }
  console.log(bar(a, parseFloat(b) / 100, Number(more[0]) || 26));
  process.exit(0);
}
if (name === 'print') return void require('./print.js').main([a, b, ...more].filter(x => x !== undefined)).then(code => process.exit(code || 0));
if (name === 'waves') return void require('./waves.js').main();
if (name === 'border') return void require('./border.js').main([a, b, ...more].filter(x => x !== undefined)).then(code => process.exit(code || 0));
if ((name === 'christmas' || name === 'xmas') && a && a[0] !== '-') return void require('./xmas.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'christmas' || name === 'xmas') return void require('./christmas.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'breakout') return void require('./breakout.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'snake') return void require('./snake.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'controls') return void require('./controls.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'loaders') return void require('./loaders.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'live') return void require('./live.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'lamp') return void require('./lamp.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'toast') return void require('./toast.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'unzip') return void require('./unzip.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'upload') return void require('./upload.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'fail') return void require('./fail.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'win') return void require('./win.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'space') return void require('./space.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'planets') return void require('./planets.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'illusion') return void require('./illusion.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'bubbles') return void require('./bubbles.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'download') return void require('./download.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'chrome') return void require('./chrome.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'action') return void require('./action.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  // any of these takes your own words: cli-kit animals shark --say "Reading logs" --done "Got it" npm test
  if (['tools', 'creatures', 'animals', 'critters', 'safari', 'glitch', 'working', 'bones'].includes(name)) { let args; try { args = require('./sheet.js').sheetWords(process.argv.slice(3)); } catch (e) { console.error(e.message); process.exit(1); } return void require(`./${name}.js`).main(args).then(code => process.exit(code || 0)); }
  if (name === 'press') return void require('./press.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'xray') return void require('./xray.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'tabs') return void require('./tabs.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'stars') return void require('./stars.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'crowd') return void require('./crowd.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'running') return void require('./running.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'where') return void require('./where.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'limits') return void require('./limits.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'git') return void require('./git.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'add') return void require('./add.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'galaxy') return void require('./galaxy.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'elevator') return void require('./elevator.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
  if (name === 'pair') return void require('./pair.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'toss') return void require('./toss.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'sunset') return void require('./sunset.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'globe') return void require('./globe.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'snow') return void require('./snow.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'cursor') return void require('./cursor.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'trail') return void require('./trail.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'heat') return void require('./heat.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'typo') return void require('./typo.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'burn') return void require('./burn.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'play') return void require('./play.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'pick') return void require('./pick.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'steps') return void require('./steps.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'ask') return void require('./ask.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'statusline') process.exit(require('./statusline.js').main(process.argv.slice(3)) || 0);
if (name === 'agents') return void require('./agents.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'receipt') return void require('./receipt.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'think') return void require('./think.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'waterfall' || name === 'falls') return void require('./waterfall.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'board') return void require('./board.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'parallel') return void require('./parallel.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'aquarium' || name === 'fish') return void require('./aquarium.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'make') return void require('./make.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'allow') return void require('./allow.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'meter') return void require('./meter.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'compact') return void require('./compact.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'weather') return void require('./weather.js').main([a, b, ...more].filter(x => x !== undefined)).then(code => process.exit(code || 0));
if (name === 'pet') return void process.exit(require('./pet.js').main([a, b, ...more].filter(x => x !== undefined)) || 0);
if (name === 'charts' || name === 'chart') return void require('./charts.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'push') return void require('./push.js').main(process.argv.slice(3)).then(code => process.exit(code || 0));
if (name === 'monitor') return void require('./monitor.js').main([a, b, ...more].filter(x => x !== undefined)).then(code => process.exit(code || 0));
if (name === 'cat') return void require('./cat.js').main([a, b, ...more].filter(x => x !== undefined)).then(code => process.exit(code || 0));
if (name === 'subway') return void require('./subway.js').main([a].filter(Boolean)).then(code => process.exit(code));
if (name === 'run') {
  const command = b === '--' ? more : [b, ...more].filter(x => x !== undefined);
  if (!spinners[a] || !command.length) { console.log(`Like this:  cli-kit run installing -- npm install\nSpinners: ${Object.keys(spinners).join(', ')}`); process.exit(1); }
  const stop = spin(a, command.join(' ')), said = [];
  const child = spawn(command[0], command.slice(1), { stdio: ['ignore', 'pipe', 'pipe'], shell: process.platform === 'win32' });
  child.stdout.on('data', d => said.push(d)); child.stderr.on('data', d => said.push(d));
  let ended = false;
  const end = (text, mark, code) => { if (ended) return; ended = true; stop(text, mark); process.stdout.write(Buffer.concat(said), () => process.exit(code)); };
  process.on('SIGINT', () => { child.kill('SIGINT'); end('Stopped', '✘', 130); });
  child.on('error', e => end(e.message, '✘', 127));
  child.on('close', code => (code === 0 ? end('Done', '✔', 0) : end('Failed', '✘', code || 1)));
  return;
}
const all = !name || name === 'bars' || name === 'spinners' || name === 'toys';
if (name === 'zoo' || name === 'blood') { process.on('SIGINT', () => {}); return void spawn(process.execPath, [require('path').join(__dirname, 'bars.js'), name], { stdio: 'inherit' }).on('exit', code => process.exit(code || 0)); }
if (!all && name !== 'tqdm' && !known(name) && !spinners[name] && !TOYS[name]) {
  console.log(`Nothing called "${name}".\nLoading states: ${names}\nAnimals: ${Object.keys(ZOO).join(', ')}\nBlood red: ${Object.keys(BLOOD).join(', ')}\nTwo lines tall: ${Object.keys(TOYS).join(', ')}\nSpinners: ${Object.keys(spinners).join(', ')}`);
  process.exit(1);
}
const file = name === 'spinners' || spinners[name] ? 'spinners.js' : name === 'toys' || TOYS[name] ? 'toys.js' : 'bars.js';
process.on('SIGINT', () => {}); // the player cleans up after itself
spawn(process.execPath, [require('path').join(__dirname, file), ...(all ? [] : [name])], { stdio: 'inherit' }).on('exit', code => process.exit(code || 0));
