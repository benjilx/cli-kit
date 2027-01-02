// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
export type LoadingState = 'smooth' | 'fade' | 'water' | 'bricks' | 'snake' | 'train' | 'domino' | 'zip' | 'mow' | 'lights' | 'fuse' | 'almost' | 'pacman' | 'classic' | 'pong' | 'decode' | 'fish' | 'hearts' | 'barcode' | 'battery' | 'disco' | 'bowling' | 'popcorn' | 'volume';
export type Spinner = 'thinking' | 'searching' | 'reading' | 'writing' | 'installing' | 'compiling' | 'runningTests' | 'retrying' | 'thinkingDeeper' | 'waitingForYou' | 'deploying' | 'planning' | 'randomSelection' | 'streaming' | 'spinningUp' | 'undoing' | 'handingOff' | 'compacting' | 'reviewing' | 'connecting' | 'findingTheBug' | 'rateLimited' | 'delegating' | 'callingTools' | 'askingToRun' | 'clicking' | 'remembering' | 'fixingConflicts' | 'sleeping' | 'spending' | 'goingInCircles' | 'doubleChecking' | 'listening' | 'done';

/** Ten that are two lines tall, drawn in braille dots: eight for the holidays and two desk toys. */
export type Animal = 'bunny' | 'worm' | 'frog' | 'lizard' | 'spider' | 'ducks' | 'snail' | 'bat' | 'mouse' | 'crab';
/** Six loading states in blood red. */
export type BloodBar = 'pulse' | 'drip' | 'donor' | 'stitch' | 'vein' | 'vials';
export type Toy = 'jinglebells' | 'sleigh' | 'toytrain' | 'trees' | 'candycane' | 'snowfall' | 'slinky' | 'reindeer' | 'fidget' | 'presents'

/** Twelve bars that are plain tqdm strings: tqdm(items, ascii=TQDM.stars). */
export type TqdmBar = 'eighths' | 'arrow' | 'pies' | 'shade' | 'tiles' | 'bubbles' | 'braille' | 'lines' | 'stars' | 'rise' | 'dots' | 'sticks';

/** One bar as text. progress goes from 0 to 1, and width is 26 unless you pass another one. */
export function bar(name: LoadingState | TqdmBar | Animal | BloodBar, progress: number, width?: number, tick?: number, after?: number): string;
/** Loops over items and draws a bar while it goes. */
/** One of the two-line ones as two lines of text. progress goes from 0 to 1. Pass color false for plain characters. */
export function toy(name: Toy, progress: number, tick?: number, after?: number, color?: boolean): [string, string];
export function track<T>(items: Iterable<T>, name?: LoadingState | TqdmBar | Animal | BloodBar | Toy | 'waves' | 'border', width?: number, options?: { title?: string }): AsyncGenerator<T, void, void>;
export function track<T>(items: Iterable<T>, name: LoadingState | TqdmBar | Animal | BloodBar | Toy | 'waves' | 'border', options: { title?: string }): AsyncGenerator<T, void, void>;
/** The edge of the window is the progress bar: `height` lines of text, each `width` characters. progress goes from 0 to 1, and it runs clockwise from the top left. Your lines sit inside. */
export function border(progress: number, options?: { width?: number; height?: number; lines?: string[]; color?: boolean; failed?: boolean }): string[];
/** The border bar around your own steps. When a step throws, the edge turns red where it stopped, holds for a moment, and the error is thrown on. */
export function borderEach<T>(items: Iterable<T>, fn: (item: T) => unknown, options?: { title?: string; hold?: number }): Promise<void>;
/** Puts text in the title of the terminal window or tab. With no text it gives the old title back. */
export function title(text?: string, out?: NodeJS.WriteStream): void;
/** Starts a spinner and gives back a function that stops it. */
/** A spinner of your own: the shape `cli-kit make` gives back, and the one ora and cli-spinners use. */
export interface OwnSpinner { verb?: string; interval?: number; frames: string[] }
export function spin(name: Spinner | OwnSpinner, detail?: string): (said?: string, mark?: string) => void;
/** The frame a spinner shows after ms milliseconds. */
export function frame(name: Spinner | OwnSpinner, ms: number): string;
export const spinners: Record<Spinner, { verb: string; interval: number; frames: string[] }>;
/** The newest commits of a git project as a subway map: lines to print, or null when more than 8 branches run side by side. Throws outside a git project. */
export function subway(count?: number, options?: { cwd?: string; color?: boolean; width?: number }): string[] | null;
/** A download that fills the window with water: `height` lines of text, each `width` characters. progress goes from 0 to 1. */
export function waves(progress: number, options?: { tick?: number; after?: number; width?: number; height?: number; color?: boolean }): string[];
/** ping, but it's a heart monitor: 20 lines of text. beats = reply times in ms, oldest first, null for a lost one; t = seconds on the monitor's clock. */
export function monitor(beats: Array<number | null>, t: number, options?: { host?: string; first?: number; color?: boolean }): string[];
/** git push, but it's a rocket launch: 16 lines of text. t = seconds since the engines lit (below 0: engines off); liftoff = the second it leaves the pad, or null while it waits. */
export function push(t: number, liftoff?: number | null, options?: { color?: boolean }): string[];
/** The names of the six charts. */
export const CHARTS: Array<'line' | 'columns' | 'candles' | 'heat' | 'bars' | 'ring'>;
/** A chart in typed characters: `height` lines of text. low and high are the bottom and the top; leave them out and they come from your numbers. */
export function chart(kind: 'line' | 'columns', data: number[], options?: ChartOptions): string[];
/** Candles: one [open, high, low, close] each. */
export function chart(kind: 'candles', data: Array<[number, number, number, number]>, options?: ChartOptions): string[];
/** A heat map: one list of numbers per row. */
export function chart(kind: 'heat', data: number[][], options?: ChartOptions): string[];
/** Bars that lie down: one [name, number] per line. */
export function chart(kind: 'bars', data: Array<[string, number]>, options?: ChartOptions): string[];
/** A ring, filled from 0 to 1. */
export function chart(kind: 'ring', data: number, options?: ChartOptions): string[];
export interface ChartOptions { width?: number; height?: number; low?: number; high?: number; color?: boolean }
/** Pick one, as a picture: the list with the chosen row marked. */
export function pick(state?: { items?: string[]; at?: number; query?: string; title?: string; height?: number; width?: number; color?: boolean }): string[];
/** Shows the list on the terminal and waits. Gives back the chosen item, or null if you left. */
export function pickRun(items: Iterable<string>, options?: { title?: string; height?: number }): Promise<string | null>;
/** Steps, as a picture: a checklist with a tick and a time for each step. state is 'todo', 'run', 'done', or 'fail'. */
export function steps(state?: { items?: Array<{ name: string; state?: 'todo' | 'run' | 'done' | 'fail'; seconds?: number }>; tick?: number; width?: number; color?: boolean }): string[];
/** Runs the steps in order: a shell command, or [name, function]. Stops at the first that fails and prints what it said. */
export function stepsRun(steps: Iterable<string | [string, () => unknown]>, options?: { out?: NodeJS.WriteStream }): Promise<{ ok: boolean; code: number; failed: string | null; seconds: number }>;
/** A permission card for agents, as a picture. at is the chosen row: 0 Allow once, 1 Always allow, 2 No. */
export function allow(state?: { who?: string; what?: string; detail?: string; at?: number; width?: number; color?: boolean }): string[];
/** Shows the card on the terminal and waits for the answer. */
export function allowRun(ask?: { who?: string; what?: string; detail?: string }): Promise<'once' | 'always' | 'no'>;
/** A question card for agents, as a picture. at is the chosen row; the row after the last option is "Something else", and text is what was typed there. */
export function ask(state?: { question?: string; options?: string[]; at?: number; text?: string; width?: number; color?: boolean }): string[];
/** Shows the card on the terminal and waits. Gives back the answer, or null if you left. */
export function askRun(ask?: { question?: string; options?: Iterable<string> }): Promise<string | null>;
/** The names of the twelve Christmas loaders. */
export const XMAS: string[];
/** One Christmas loader as 9 lines, 17 characters wide; it loops every 6 seconds. color is true for full color, 256 for older terminals, false for none. */
export function xmas(name: string, seconds?: number, options?: { color?: boolean | 256 }): string[];
/** A page of the loaders side by side with their names under them. */
export function xmasGrid(seconds?: number, options?: { width?: number; height?: number; color?: boolean | 256 }): string[];
/** The same loaders as a list, one under the other, with the name beside each. */
export function xmasList(seconds?: number, options?: { height?: number; color?: boolean | 256 }): string[];
/** Plays one loader on the terminal until you call stop(). */
export function xmasStart(name?: string, options?: { out?: NodeJS.WriteStream }): { stop(): void };
/** A Christmas tree: 15 lines of text. t = seconds, it loops every 8. With commits ([hash, message] pairs, newest first, up to seven) they hang beside it. */
export function christmas(t?: number, options?: { commits?: Array<[string, string]>; width?: number; color?: boolean }): string[];
/** A usage meter for agents in big digits: with percent it shows how much of a plan is used (resets = seconds until it resets), with cost it shows dollars. */
export function meter(state?: { cost?: number; percent?: number; resets?: number | string; tokens?: number; seconds?: number; steps?: Array<{ name: string; cost?: number; percent?: number; done?: boolean }>; title?: string; tick?: number; color?: boolean }): string[];
/** A live usage meter that redraws itself. step() begins a step, add() counts tokens and dollars, stop() ends it and gives the totals. */
export function meterStart(options?: { title?: string; out?: NodeJS.WriteStream; percent?: number; resets?: number | string }): { step(name: string): void; add(spent?: { tokens?: number; cost?: number; percent?: number }): void; stop(): { cost: number; tokens: number; percent?: number; seconds: number } };
/** Compacting, quite literally: lines.length + 3 lines of text. progress goes from 0 to 1; from and to are how full the context is. */
export function compact(state?: { lines?: string[]; summary?: string; progress?: number; from?: number; to?: number; width?: number; color?: boolean }): string[];
/** Plays the press in place, then leaves the bar and the summary on the screen. */
export function compactRun(options?: { lines?: string[]; summary?: string; from?: number; to?: number; out?: NodeJS.WriteStream }): Promise<void>;
/** The weather as a picture: 18 lines of text, 43 wide. t = seconds since it started. */
export function weather(kind: 'clear' | 'cloudy' | 'fog' | 'drizzle' | 'rain' | 'snow' | 'storm', t: number, options?: { city?: string; temp?: string; night?: boolean; color?: boolean }): string[];
/** The prompt pet's face. mood = how the last command went, since = seconds since it finished, idle = seconds since you typed, clock = whole seconds, days = days in a row. */
export function pet(state?: { mood?: 'ok' | 'good' | 'bad'; since?: number; idle?: number; clock?: number; days?: number }): { face: string; tone: '' | 'good' | 'bad' | 'asleep' };
export type TextEffect = 'typewriter' | 'flip' | 'decode' | 'slide' | 'unfold' | 'squeeze' | 'wave' | 'fade' | 'highlight' | 'shuffle' | 'glitch' | 'rain';
/** The names of the twelve text effects. */
export const EFFECTS: TextEffect[];
/** The line at `seconds` into the effect, as text ready to print. Once the effect has finished it is the plain text. */
export function effect(name: TextEffect, text: string, seconds: number, options?: { tick?: number; color?: boolean }): string;
/** Prints the text with an effect, and leaves the plain text on the line when it has finished. */
export function reveal(text: string, name?: TextEffect, options?: { out?: NodeJS.WriteStream }): Promise<void>;
export type CatPose = 'sit' | 'touch' | 'more' | 'sleep' | 'meow';
/** The poses the cat knows. */
export const POSES: CatPose[];
/** The cat as lines of text. `seconds` is how far into the pose it is; leave it out for the pose once it has settled. */
export function cat(pose?: CatPose, seconds?: number, options?: { color?: boolean; sleep?: number }): string[];
export const TQDM: Record<TqdmBar, string>;
export const TOYS: Record<Toy, (strip: unknown, p: number, f: number, h: number) => void>;
export const BARS: Record<LoadingState, (p: number, w: number, f: number, h: number) => [string, 0 | 1 | 'red'][]>;
export const ZOO: Record<Animal, (p: number, w: number, f: number, h: number) => [string, 0 | 1 | 'red' | 'green' | 'yellow' | 'blue'][]>;
export const BLOOD: Record<BloodBar, (p: number, w: number, f: number, h: number) => [string, 0 | 1 | 'red'][]>;

/** What the card for drawing a spinner shows: the frames, which frame and which cell you are on, the speed, and the word beside it. */
export interface MakeState { frames?: string[]; at?: number; cell?: number; interval?: number; verb?: string; ms?: number; width?: number; color?: boolean }
/** The card for drawing a spinner, as lines of text. */
export function make(state?: MakeState): string[];
/** One key press changes the drawing. */
export function makePress<T extends MakeState>(state: T, key: string): T;
/** Shows the card and waits while you draw. Gives back the spinner, or null if you left or there is nobody to ask. */
export function makeRun(options?: { verb?: string; width?: number; frames?: string[] }): Promise<Required<OwnSpinner> | null>;

/** What an agent hands its status line command. Claude Code, Grok Build, and the Antigravity CLI each send their own fields; all are optional. */
export type StatusData = Record<string, unknown>;
/** The status line as text: a spinner, the model, how much of the plan is used and when it resets, and how full the context is. */
export function statusline(data: StatusData, options?: { now?: number; spinner?: Spinner; width?: number; color?: boolean }): string;
/** What the agent sent, whichever agent it was. plan and context are percents used, resets is seconds from now, cost is dollars. */
export function statuslineRead(data: StatusData, now?: number): { model: string | null; plan: number | null; resets: number | null; context: number | null; cost: number | null; width: number | null };

/** The fuse as lines of text. rows are what is inside the folder, t is seconds since the fuse was lit (below zero: not lit yet). It only draws: nothing is touched. */
export function burn(state?: { rows?: { name: string; bytes: number }[]; name?: string; t?: number; color?: boolean }): string[];
/** Play snake while the install runs: the board. */
export interface SnakeState { w: number; h: number; body: [number, number][]; dir: number; food: { x: number; y: number; name: string; n: number } | null; eaten: number; crashes: number }
/** A new board. */
export function snakeStart(width?: number, height?: number, seed?: number): SnakeState;
/** One move. name is the food waiting to come in, if any. steer is 0 right, 1 down, 2 left, 3 up: the edges wrap, and running into itself costs its length. Leave steer out and it finds its own way. Gives back true when it ate. */
export function snakeStep(state: SnakeState, name?: string, steer?: 0 | 1 | 2 | 3): boolean;
/** The board as lines of text, with a line of words on top. */
export function snake(state: SnakeState, opts?: { label?: string; right?: string; hint?: string; color?: boolean }): string[];
/** Runs a command with the snake on the screen until it ends. Everything the command installs is its food, and the arrow keys steer. auto makes the snake play itself. */
export function snakeRun(cmd: string | string[], opts?: { out?: NodeJS.WriteStream; show?: NodeJS.WriteStream; input?: NodeJS.ReadStream; auto?: boolean }): Promise<{ code: number; seconds: number; output: string; eaten: number; seen: number }>;
/** Play breakout while your tests run: the board. */
export interface BreakoutState { w: number; h: number; bricks: (string | null)[]; paddle: number; x: number; y: number; broke: number; misses: number }
/** A new board. */
export function breakoutStart(): BreakoutState;
/** A new brick with this name. Gives back false when the wall is full. */
export function breakoutAdd(state: BreakoutState, name: string): boolean;
/** One tick. move is -1 left, 1 right, 0 stay. Leave it out and the paddle plays itself. Gives back how many bricks broke. */
export function breakoutStep(state: BreakoutState, move?: number): number;
/** The board as lines of text, with a line of words on top. */
export function breakout(state: BreakoutState, opts?: { label?: string; right?: string; hint?: string; color?: boolean }): string[];
/** Runs a command with breakout on the screen until it ends. Every test file the command names is a brick, and the arrow keys move the paddle. auto makes the paddle play itself. */
export function breakoutRun(cmd: string | string[], opts?: { out?: NodeJS.WriteStream; show?: NodeJS.WriteStream; input?: NodeJS.ReadStream; auto?: boolean }): Promise<{ code: number; seconds: number; output: string; broke: number; seen: number }>;
/** Ten controls drawn as text. Each takes what it should show and gives back text; your code decides what the keys do. color is true for full color, 256 for older terminals, false for none. */
export const controls: {
  /** A picker wheel as lines. pos may sit between two items (2.4), so it can be animated. */
  wheel(options: string[], pos?: number, opts?: { rows?: number; width?: number; wrap?: boolean; color?: boolean | 256 }): string[];
  /** A switch as one line. k is where the knob is, 0 to 1. */
  toggle(on: boolean, opts?: { label?: string; k?: number; color?: boolean | 256 }): string;
  /** A search box and its list as lines. fade says how far each row that no longer matches has faded, 0 to 1. */
  search(query: string, items: string[], opts?: { fade?: Record<string, number>; rows?: number; width?: number; caret?: boolean; mark?: string; color?: boolean | 256 }): string[];
  /** A round knob as lines, with a tick for each step. value may be a fraction. */
  dial(value: number, opts?: { min?: number; max?: number; step?: number; label?: string; color?: boolean | 256 }): string[];
  /** A rainbow strip, a knob, a swatch, and the hex code. v is 0 to 1. */
  color(v?: number, options?: { width?: number; color?: boolean | 256 }): string;
  /** Two knobs, and the part between them lit. */
  range(lo?: number, hi?: number, options?: { min?: number; max?: number; width?: number; prefix?: string; color?: boolean | 256 }): string;
  button(text?: string, options?: { tone?: 'blue' | 'green' | 'grey'; pressed?: boolean; color?: boolean | 256 }): string;
  /** minus or plus lights that key. */
  stepper(n?: number, options?: { minus?: boolean; plus?: boolean; color?: boolean | 256 }): string;
  /** A row of tags. The picked ones fill with color. */
  chips(items?: string[], picked?: string[], options?: { color?: boolean | 256 }): string;
  /** Lines: the box, then the list when it is open. */
  dropdown(options?: string[], state?: { value?: number; open?: boolean; highlight?: number; width?: number; color?: boolean | 256 }): string[];
};
/** All six controls at one moment of the 8-second sample loop, as lines of text. */
export function controlsFrame(t?: number, color?: boolean | 256): string[];
/** The moving parts of the controls, as plain functions: give the state and a key or a slice of time, get the next state. */
export function wheelStep(state: { pos: number; to: number; v: number; n?: number; wrap?: boolean }, key?: string | null, dt?: number): { pos: number; to: number; v: number };
export function toggleStep(state: { on: boolean; k: number; v: number }, dt?: number): { on: boolean; k: number; v: number };
export function searchKey(state: { query: string; items: string[]; fade: Record<string, number> }, key: string): { query: string; items: string[]; fade: Record<string, number> };
export function searchStep(state: { query: string; items: string[]; fade: Record<string, number> }, dt?: number): { query: string; items: string[]; fade: Record<string, number> };
export function dialStep(state: Record<string, number>, key?: string | null, dt?: number): Record<string, number>;
export function stepperStep(state: Record<string, number>, key?: string | null, dt?: number): Record<string, number>;
export function rangeKey(state: { lo: number; hi: number; active: 'lo' | 'hi'; min?: number; max?: number; step?: number }, key: string): { lo: number; hi: number; active: 'lo' | 'hi' };
export function rangeStep(state: Record<string, unknown>, dt?: number): Record<string, unknown>;
/** Eighteen loaders built from blocks, dots, lines, and color. One line of text. t is seconds, for the parts that move by themselves; h is 0 to 1, how long it has been finished; text is the words for comet, shimmer, dots, and ring. */
export function loader(name: 'shine' | 'comet' | 'shimmer' | 'liquid' | 'sand' | 'scanner' | 'wave' | 'dots' | 'ring' | 'aurora' | 'helix' | 'equalizer' | 'dominoes' | 'cells' | 'roller', progress?: number, options?: { width?: number; t?: number; h?: number; text?: string; tasks?: number; failed?: number; cells?: number; color?: boolean | 256 }): string;
/** The tall loaders, as lines: typewriter and thread take steps (a list of names), tide takes rows. The number of lines stays the same from start to finish. */
export function loaderLines(name: 'typewriter' | 'tide' | 'thread', progress?: number, options?: { steps?: string[]; width?: number; rows?: number; t?: number; color?: boolean | 256 }): string[];
export const LINE_LOADERS: Record<string, unknown>;
/** Eight spinners that show what the job is doing. pulse takes beats (the times something answered), lock takes steps, done (how many dials have clicked), and code, and dice takes count with value as a list for several dice. One line of text for time t, in seconds. radar takes found (the times it found something), morse takes text, orbit takes jobs, metronome takes rate (0 to 1) or phase, dice takes value and done. */
export function live(name: 'radar' | 'breath' | 'morse' | 'orbit' | 'metronome' | 'dice' | 'pulse' | 'lock', t?: number, options?: { found?: number[]; text?: string; jobs?: number; rate?: number; phase?: number; value?: number | number[]; done?: number; count?: number; beats?: number[]; steps?: number; code?: string; color?: boolean | 256 }): string;
/** The same, as lines: the radar is two rows tall here. */
export function liveLines(name: string, t?: number, options?: Record<string, unknown>): string[];
/** Starts one on the terminal. set() feeds it while it runs, found() marks a find on the radar, stop() ends it with a last line. */
export function liveSpin(name: string, detail?: string, options?: Record<string, unknown>): { set(options: Record<string, unknown>): void; found(): void; stop(said?: string, mark?: string): void };
/** The on and off units of a text in Morse code. */
export function morseUnits(text: string): number[];
/** Moves the metronome's phase on by dt seconds at a rate, so its speed can change without a jump. */
export function beat(phase: number, rate: number, dt: number): number;
export const LIVE: string[];
export const MORSE: Record<string, string>;
export const LOADERS: Record<string, unknown>;
export type TouchEvent = { t: 'down' | 'drag' | 'move' | 'up' | 'wheel'; x: number; y: number; by?: number } | { t: 'key'; k: string };
/** What the terminal sent, as mouse and key events. rest is a piece still waiting for its other half. */
export function touchParse(text: string): { events: TouchEvent[]; rest: string };
/** A strip of the window to draw in, with the mouse and the keys. */
export function touchStage(options?: { rows?: number; alt?: boolean; colors?: boolean; out?: NodeJS.WriteStream; input?: NodeJS.ReadStream }): Promise<{ rows: number; cols: number; base: { bg: number[]; fg: number[] } | null; draw(lines: string[]): void; on(fn: (event: TouchEvent) => void): void; close(lines?: string[]): void }>;
export type Lamp = { cols: number; rows: number; on: boolean; glow: number; held: boolean; armed: boolean; pts: number[][] };
/** A lamp with its cord hanging still. */
export function lampStart(options?: { cols?: number; rows?: number }): Lamp;
/** Moves the lamp on by a sixtieth of a second. hand is [x, y] in dots while the cord is held. */
export function lampStep(lamp: Lamp, hand?: [number, number] | null): Lamp;
/** Is this character on the pull at the end of the cord? */
export function lampNear(lamp: Lamp, x: number, y: number): boolean;
/** The lamp as lines of braille dots. */
export function lampLines(lamp: Lamp, options?: { color?: boolean }): string[];
/** The window's colors at this moment, between two pairs of colors. */
export function lampColors(lamp: Lamp, from: { bg: number[]; fg: number[] }, to: { bg: number[]; fg: number[] }): { bg: number[]; fg: number[] };
export type Picture = { w: number; h: number; d: (number[] | null)[]; paint(x0: number, y0: number, x1: number, y1: number, fn: (x: number, y: number) => number[] | null): void };
/** A picture with two pixels in every character, one above the other. */
export function pixels(cols: number, rows: number): Picture;
/** The picture as lines of text. Edges blend into bg. */
export function pixelLines(picture: Picture, options?: { color?: boolean | 256; bg?: number[]; text?: string[]; over?: (x: number, row: number, cover: number) => [string, string] | null }): string[];
/** The toaster, t seconds in. end is when the command ended, and out is how long ago the toast was taken out. */
export function toastLines(t: number, options?: { end?: number | null; ok?: boolean; out?: number; cols?: number; bg?: number[]; color?: boolean | 256 }): string[];
/** The sample, s seconds in, or null when it is over. */
export function toastSample(s: number, options?: { cols?: number; bg?: number[]; color?: boolean | 256 }): string[] | null;
/** The zipper. pull and open are 0 to 1: how far down it is, and how far the sides have fallen away. text is what is behind it. */
export function zipLines(pull: number, options?: { open?: number; cols?: number; rows?: number; text?: string[]; bg?: number[]; color?: boolean | 256 }): string[];
/** The files behind the zipper, as lines of text. Each file is [name, size in bytes]. */
export function zipList(files: [string, number][], cols?: number, rows?: number): string[];
/** Is this character on the zip's tab? */
export function zipNear(pull: number, x: number, y: number, options?: { cols?: number; rows?: number }): boolean;
/** The files in the sample. */
export function zipSample(): [string, number][];
/** An elevator, t seconds in: 21 lines, 43 wide. end is when the job was done, and the doors that open after that are the right ones. */
export function elevatorLines(t: number, options?: { end?: number | null; note?: string; said?: string; bg?: number[]; color?: boolean | 256 }): string[];
/** Where you are among the stars. */
export interface Galaxy { t: number; v: number; go: number }
/** A sky full of stars. */
export function galaxyStart(): Galaxy;
/** Moves through the stars. speed is in bytes a second. */
export function galaxyStep(s: Galaxy, seconds: number, speed: number): Galaxy;
/** The flight: 21 lines, 43 wide. got and size are bytes, and end is how long ago it finished, or null. */
export function galaxyLines(s: Galaxy, options?: { name?: string; got?: number; size?: number | null; speed?: number; lost?: boolean; end?: number | null; bg?: number[]; color?: boolean | 256 }): string[];
/** The six jobs of the skeleton: thinking, reading, writing, searching, waiting, and finishing. */
export const BONES: string[];
/** The skeleton at one job, t seconds in: three lines, 47 wide. end is when the job was done. */
export function bonesLines(kind: string, t: number, options?: { end?: number | null; text?: string; said?: string; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, one under the other. */
export function bonesAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** The six glitch animals: cheetah, bat, shark, python, frog, and spider. */
export const ANIMALS: string[];
/** One animal, t seconds in: three lines, 47 wide. end is when the job was done. */
export function animalLines(kind: string, t: number, options?: { end?: number | null; text?: string; said?: string; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, one under the other. */
export function animalsAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** Twelve more glitch animals: dog, octopus, trex, crab, ostrich, chameleon, monkey, kangaroo, beaver, cat, elephant, and penguin. */
export const CRITTERS: string[];
/** One of the twelve, t seconds in: three lines, 51 wide. end is when the job was done. */
export function critterLines(kind: string, t: number, options?: { end?: number | null; text?: string; said?: string; bg?: number[]; color?: boolean | 256 }): string[];
/** All twelve, two side by side, each with its name on top. tall: false is for a small window: six, and then the other six. */
export function crittersAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** The third set of glitch animals: owl, ram, hippo, pufferfish, pelican, unicorn, alligator, armadillo, dragon, whale, hamster, and seal. */
export const SAFARI: string[];
/** One of the third set, t seconds in: three lines, 51 wide. end is when the job was done. */
export function safariLines(kind: string, t: number, options?: { end?: number | null; text?: string; said?: string; bg?: number[]; color?: boolean | 256 }): string[];
/** All twelve, two side by side, each with its name on top. tall: false is for a small window: six, and then the other six. */
export function safariAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** The ten tool animals: gopher, panda, rabbit, dolphin, lobster, robot, duck, ghost, capybara, and llama. */
export const TOOLS: string[];
/** Which tool animal goes with a command: [kind, text, said]. Only [kind] if it says its usual words, null if you type into that command, and undefined if there is none. */
export function toolFor(command: string[]): string[] | null | undefined;
/** One tool animal, t seconds in: three lines, 51 wide. end is when the job was done, and text and said are your own words. */
export function toolLines(kind: string, t: number, options?: { end?: number | null; text?: string; said?: string; bg?: number[]; color?: boolean | 256 }): string[];
/** All ten, two side by side. tall: false is for a small window. */
export function toolsAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** The six glitch creatures: zombie, yeti, mummy, cyclops, monster, and devil. */
export const CREATURES: string[];
/** One glitch creature, t seconds in: three lines, 51 wide. end is when the job was done, and text and said are your own words. */
export function creatureLines(kind: string, t: number, options?: { end?: number | null; text?: string; said?: string; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, one under the other. tall: false leaves out the names. */
export function creaturesAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** The six git commands: commit, push, pull, merge, stash, and revert. */
export const GITS: string[];
/** One git command, t seconds in: three lines, 47 wide. end is when it was done, and bad is what went wrong, such as 'Conflict'. */
export function gitLines(kind: string, t: number, options?: { end?: number | null; bad?: string | false; text?: string; said?: string; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, one under the other. */
export function gitAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** The names of the six glitch gauges: context, tokens, cost, rate, left, and agents. */
export const LIMITS: string[];
/** One gauge, t seconds in: three lines, 47 wide. value is a percent for context and rate, tokens, dollars, seconds, or how many agents. */
export function limitsLines(kind: string, t: number, value: number, options?: { end?: number | null; of?: number; bg?: number[]; color?: boolean | 256 }): string[];
/** All six with made-up numbers, one under the other. */
export function limitsAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** The numbers in what Claude Code hands a status line. */
export function limitsRead(data: any, now?: number): { context?: number; tokens?: number; cost?: number; rate?: number; left?: number };
/** The coding agents running on this computer, the longest first, or null if it cannot tell. */
export function runningRead(): Promise<{ id: string; name: string; seconds: number }[] | null>;
/** Moves the faces up and down as agents come and go. dt is the seconds since the last step, and state starts as {}. */
export function runningStep<T extends object>(state: T, agents: { id: string | number; name: string; seconds: number }[], dt: number): T;
/** A face for each agent, and how long it has been going: 26 lines, 47 wide. state is what runningStep moves. */
export function runningLines(t: number, agents: { id: string | number; name: string; seconds: number }[], state: object, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** An agent under an X-ray. left is the percent of its session limit that is left, or null when it does not say, and resets is seconds from now. cpu is a percent. */
export interface XrayAgent { id: string | number; name: string; seconds: number; cpu: number; left: number | null; resets: number | null; }
export interface XrayState { t: number; who: Record<string, unknown>; }
/** Who is running on this computer, the longest first, or null if it cannot tell. */
export function xrayRead(): Promise<XrayAgent[] | null>;
export function xrayStart(): XrayState;
/** Beats every heart. dt is in seconds. */
export function xrayStep(state: XrayState, agents: XrayAgent[], dt: number): XrayState;
/** Five agents at most: 27 lines, 47 wide. With tall: false, four in 22 lines. */
export function xrayLines(state: XrayState, agents: XrayAgent[], options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** A file the agent opened. edit is true when it changed it. */
export interface StarsFile { name: string; edit?: boolean; }
export interface StarsState { t: number; reads: number; edits: number; }
/** Follows Claude Code in a folder. next() gives the files it has touched since, or null if it has not worked there. over is true once it has finished. */
export function starsRead(cwd?: string): { readonly over: boolean; next(): StarsFile[] | null };
export function starsStart(): StarsState;
/** The agent opened a file, or changed it. */
export function starsTouch(state: StarsState, file: StarsFile): StarsState;
/** Moves the star map. dt is seconds. */
export function starsStep(state: StarsState, dt: number): StarsState;
/** The star map: 30 lines, 47 wide. done is true once the agent has finished. */
export function starsLines(state: StarsState, options?: { done?: boolean; note?: string | null; bg?: number[]; color?: boolean | 256 }): string[];
/** A tab. state is run, ok, bad, or ask, which means it is waiting on you. */
export interface Tab { name: string; cmd: string; state?: 'run' | 'ok' | 'bad' | 'ask'; }
/** Tabs to draw in your own tool. i is which tab, from 0. */
export interface Tabs {
  /** Adds a line a command printed. Colors are kept, and a percent in it moves the tab's progress bar. */
  push(i: number, line: string): void;
  set(i: number, state: 'run' | 'ok' | 'bad' | 'ask'): void;
  open(i: number): void;
  /** Shows every tab at once, or goes back to one. */
  all(on?: boolean): void;
  add(tab: Tab): void;
  drop(i: number): void;
  /** Moves everything. dt is seconds. */
  step(dt: number): void;
  /** t is seconds. lines() gives the lines to print. */
  draw(t: number): { lines(options?: { color?: boolean | 256 }): string[] };
}
export function tabsNew(list: Tab[], options?: { cols?: number; rows?: number }): Tabs;
/** The tests in what a command printed, from jest, vitest, mocha, node, pytest, go, cargo, or TAP. */
export function crowdRead(text: string): { name: string; ok: boolean }[];
/** Your tests as a crowd: 30 lines, 47 wide. at is when a test came in, in seconds, and end is when they were all done. */
export function crowdLines(t: number, tests: { name: string; ok: boolean; at: number }[], options?: { end?: number | null; note?: string | null; bg?: number[]; color?: boolean | 256 }): string[];
/** What Claude Code used in each project since the start of the day, from the sessions it saves on this computer. The most first. */
export function whereRead(options?: { day?: number; dir?: string }): Promise<{ name: string; tokens: number }[]>;
/** A mouth for each project, five at most, and the hungriest is the biggest: 27 lines, 47 wide. */
export function whereLines(t: number, projects: { name: string; tokens: number }[], options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** The names of the six glitch controls. */
export const PRESS: string[];
/** Six glitch controls. volume is 0 to 1, count is 0 to 5, code is how many letters are typed, and ok is the checkbox. */
export function pressStart(options?: { on?: boolean; volume?: number; count?: number; code?: number; ok?: boolean; tall?: boolean }): any;
/** Moves the controls on by some seconds. */
export function pressStep(state: any, seconds: number): any;
/** The mouse went down, x and y in characters from the top left. Gives back the name of the control under it, or null. */
export function pressDown(state: any, x: number, y: number): string | null;
/** The mouse moved while it was down. */
export function pressDrag(state: any, x: number): void;
/** The mouse was let go. */
export function pressUp(state: any): void;
/** Types into the password. It only counts the letters, it does not keep them. */
export function pressType(state: any, key: string): void;
/** Plays all six by itself, t seconds in. */
export function pressAuto(state: any, t: number): any;
/** The controls as they are now: 30 lines, 47 wide, or 23 lines if tall was false. */
export function pressLines(state: any, options?: { focus?: number | null; bg?: number[]; color?: boolean | 256 }): string[];
/** What an agent can be doing: thinking, searching, writing, running, asking, or done. */
export const WORKING: string[];
/** One glitch agent, t seconds in: three lines, 47 wide. end is when it was done. */
export function workingLines(kind: string, t: number, options?: { end?: number | null; text?: string; said?: string; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, one under the other, each with its name on top. */
export function workingAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** The names of the six glitch spinners. */
export const GLITCHES: string[];
/** One glitch spinner, t seconds in: three lines, 47 wide. end is when the job was done. */
export function glitchLines(kind: string, t: number, options?: { end?: number | null; text?: string; said?: string; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, one under the other, each with its name on top. */
export function glitchAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** The names of the six action spinners. */
export const ACTIONS: string[];
/** One action spinner: 3 lines, 47 wide. t is seconds, end is when the job was done, and said is what it says then. */
export function actionLines(kind: string, t: number, options?: { text?: string; said?: string; end?: number | null; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, one under the other, t seconds in. 30 lines, or 23 if tall is false. */
export function actionAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** Starts one, and gives back a function that stops it: stop('Back up'). */
export function actionSpin(kind: string, text?: string, options?: { bg?: number[]; color?: boolean | 256 }): (said?: string) => Promise<void>;
/** Six liquid metal controls: what each one is set to, and how the metal is moving. */
export interface Chrome { on: boolean; volume: number; tab: number; count: number; code: number; held: string | null; tall: boolean; [key: string]: unknown }
/** A set of liquid metal controls, set the way you want them. volume is 0 to 1, tab is 0 to 2, count is 1 to 4, and code is 0 to 4. */
export function chromeStart(options?: { on?: boolean; volume?: number; tab?: number; count?: number; code?: number; tall?: boolean }): Chrome;
/** Moves the metal along, in seconds. */
export function chromeStep(s: Chrome, seconds: number): Chrome;
/** The mouse went down, in characters from the top left. Gives back the name of the control under it, or null. */
export function chromeDown(s: Chrome, x: number, y: number): string | null;
/** The mouse moved while it was down. */
export function chromeDrag(s: Chrome, x: number): void;
/** The mouse was let go. */
export function chromeUp(s: Chrome): void;
/** Plays all six together, an 8 second loop. */
export function chromeAuto(s: Chrome, seconds: number): Chrome;
/** The controls as they are now: 29 lines, 47 wide, or 23 if tall is false. focus is the number of the one to light up. */
export function chromeLines(s: Chrome, options?: { focus?: number | null; bg?: number[]; color?: boolean | 256 }): string[];
/** The names of the six download states. */
export const DOWNLOADS: string[];
/** One download state: 3 lines, 47 wide. t is seconds, p is 0 to 1, and end is when it finished. pic is your own picture for photo (24 by 6 colors in one list), and wave is your own waveform for song (48 numbers from 0 to 1). */
export function downloadLines(kind: string, t: number, p: number, options?: { name?: string; size?: string; end?: number | null; pic?: number[][]; wave?: number[]; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, one under the other, t seconds in. 29 lines, or 23 if tall is false. */
export function downloadAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** The names of the six error states. */
export const FAILS: string[];
/** One error state: 4 lines, 47 wide. t is seconds, p is 0 to 1, and end is when it failed. If ok is true, it finished instead. */
export function failLines(kind: string, t: number, p: number, options?: { text?: string; said?: string; end?: number | null; ok?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, one under the other, t seconds in. 29 lines, or 23 if tall is false. */
export function failAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** The six success states: bullseye, champagne, finish, jackpot, summit, and fireworks. */
export const WINS: string[];
/** One success state at t seconds: 4 lines, 47 wide. p is 0 to 1, end is when the job was done, and ok is false if it failed. */
export function winLines(kind: string, t: number, options?: { p?: number; end?: number | null; ok?: boolean; known?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, 29 lines. */
export function winAll(t: number, options?: { bg?: number[]; color?: boolean | 256 }): string[];
/** The six space loaders: moon, eclipse, saturn, blackhole, comet, and landing. */
export const SPACE: string[];
/** One space loader at t seconds: 4 lines, 47 wide. p is 0 to 1, end is when the job was done, and ok is false if it failed. */
export function spaceLines(kind: string, t: number, options?: { p?: number; end?: number | null; ok?: boolean; known?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, 29 lines. */
export function spaceAll(t: number, options?: { bg?: number[]; color?: boolean | 256 }): string[];
/** The six planet loaders: sun, earth, mars, jupiter, saturn, and pluto. */
export const PLANETS: string[];
/** One planet at t seconds: 4 lines, 47 wide. p is 0 to 1, end is when the job was done, and ok is false if it failed. */
export function planetsLines(kind: string, t: number, options?: { p?: number; end?: number | null; ok?: boolean; known?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, 29 lines. */
export function planetsAll(t: number, options?: { bg?: number[]; color?: boolean | 256 }): string[];
/** The six optical illusions: bulge, spiral, tunnel, moire, waves, and hidden. */
export const ILLUSIONS: string[];
/** One illusion at t seconds: 4 lines, 47 wide. p is 0 to 1, end is when the job was done, and ok is false if it failed. */
export function illusionsLines(kind: string, t: number, options?: { p?: number; end?: number | null; ok?: boolean; known?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, 29 lines. */
export function illusionsAll(t: number, options?: { bg?: number[]; color?: boolean | 256 }): string[];
/** A folder as a bubble. */
export interface DiskBubble { name: string; bytes: number; path?: string; x: number; y: number; r: number; }
export interface BubblesState { list: DiskBubble[]; on: DiskBubble | null; total: number; freed: number; }
/** The biggest eleven items as bubbles, sized by their bytes. */
export function bubblesStart(items: { name: string; bytes: number; path?: string }[]): BubblesState;
/** Moves them on by dt seconds. */
export function bubblesStep(state: BubblesState, dt: number): BubblesState;
/** 30 lines, 47 wide. */
export function bubblesLines(state: BubblesState, options?: { bg?: number[]; color?: boolean | 256 }): string[];
/** The bubble at a character, or null. */
export function bubblesAt(state: BubblesState, x: number, y: number): DiskBubble | null;
export function bubblesPick(state: BubblesState, bubble: DiskBubble | null): BubblesState;
/** Pops the picked bubble on screen. It does not touch the disk. */
export function bubblesPop(state: BubblesState): DiskBubble | null;
/** Measures everything in a folder. */
export function bubblesRead(dir: string, each?: (found: { name: string; bytes: number; path: string }[], all: number) => void): Promise<{ name: string; bytes: number; path: string }[]>;
/** The names of the six upload states. */
export const UPLOADS: string[];
/** One upload state: 3 lines, 47 wide. t is seconds, p is 0 to 1, and end is when it finished. */
export function uploadLines(kind: string, t: number, p: number, options?: { name?: string; end?: number | null; bg?: number[]; color?: boolean | 256 }): string[];
/** All six, one under the other, t seconds in. 29 lines, or 23 if tall is false. */
export function uploadAll(t: number, options?: { tall?: boolean; bg?: number[]; color?: boolean | 256 }): string[];
/** Sunrise and sunset for a date and a place, in minutes after midnight UTC. */
export function sunTimes(year: number, month: number, day: number, lat: number, lon: number): { rise: number; set: number };
/** The phase and the background color for a minute of the day, given sunrise and sunset on the same clock and your own background. */
export function sunsetTint(minute: number, rise: number, set: number, base?: [number, number, number]): { name: 'night' | 'sunrise' | 'day' | 'golden hour' | 'dusk'; rgb: [number, number, number] };
/** The whole day as a strip of colored cells. */
export function sunsetStrip(rise: number, set: number, base?: [number, number, number], width?: number): string;
/** The minutes to show when the last 24 hours are played through in this many steps. It lingers around sunrise, and longer around sunset. */
export function sunsetPlay(now: number, rise: number, set: number, steps?: number): number[];
/** A shared command line: its text, each person's caret, and who has typed on it. Ids are seats as text: the host is '0'. */
export interface PairState { text: string; at: Record<string, number>; seen: string[] }
/** The shared line after one key from one person: a letter, or 'left', 'right', 'home', 'end', 'back', 'del', 'wleft', 'wright', 'wback', 'kill', 'clear'. */
export function pairKey(state: PairState, id: string, key: string): PairState;
/** What a burst of typing means, as a list of keys: letters, moves, 'up', 'down', 'tab', 'enter', 'int' (ctrl-C), 'quit' (ctrl-D). */
export function pairKeys(chunk: string): string[];
/** The row of name tags, the line itself, and the column for your own cursor. */
export function pairView(state: PairState, me: string, opts?: { prompt?: string; names?: Record<string, string>; color?: boolean; width?: number }): { tags: string; line: string; col: number };
/** What Tab adds: the rest of the one name that starts that way, or as far as they all agree. Names of folders end in a slash. */
export function pairFill(start: string, names: string[]): string;
/** The join command the host sends. */
export function pairInvite(address: string, port: number, code: string): string;
/** Output from the other machine with everything but text, color, and moves within the line taken out. */
export function pairClean(text: string): string;
/** Hosts a shared command line until you close it. Guests edit the line and can ask you to run it; only your Enter runs it, on this machine. */
export function pairHost(opts?: { on?: string; copy?: boolean; name?: string }): Promise<number>;
/** Joins a shared command line on another machine. */
export function pairJoin(address: string, port: number | string, code: string, opts?: { name?: string }): Promise<number>;
/** One shot of the paper ball: where it goes, and how it ends. */
export interface TossShot { path: [number, number][]; result: 'in' | 'rim' | 'short' | 'long' }
/** The bin, the floor, and the sheet or the ball, as lines of text drawn in braille dots. crumple runs from 0 (a flat sheet) to 1 (a ball in the hand). */
export function tossScene(opts?: { cols?: number; rows?: number; bin?: number; crumple?: number | null; ball?: [number, number] | null; spin?: number; color?: boolean }): string[];
/** Where the ball goes for a power from 0 to 1. */
export function tossShot(power: number, bin?: number, cols?: number, rows?: number): TossShot;
/** The powers that go in, as [from, to]. */
export function tossZone(bin?: number, cols?: number, rows?: number): [number, number];
/** The power bar. A cell is marked only when stopping the bar on it is a sure make. */
export function tossBar(power: number, zone?: [number, number], opts?: { width?: number; color?: boolean }): string;
/** The whole screen for one moment: the name, the picture, the power bar, and what to press. */
export function tossFrame(opts?: { name?: string; size?: string; cols?: number; rows?: number; bin?: number; zone?: [number, number] | null; phase?: 'sheet' | 'crumple' | 'aim' | 'fly' | 'missed' | 'made' | 'kept'; tick?: number; power?: number; path?: [number, number][]; result?: string; streak?: number; color?: boolean }): string[];
/** Is it safe to take this? It only reads. */
export function tossCheck(target: string, cwd?: string): { ok: boolean; why: string; path: string | null };
/** Plays one file in the terminal. Resolves true when it went to the Trash. */
export function tossRun(target: string, opts?: { ui?: NodeJS.WriteStream; input?: NodeJS.ReadStream }): Promise<boolean>;
/** A place a reply came from, read from its headers. */
export interface GlobePlace { code: string; city: string; region: string; country: string; name: string; lat: number; lon: number; via?: string }
/** The globe as lines of braille dots, facing this longitude and latitude: size characters wide and half as many tall. mark puts a dot on a place. */
export function globe(lon?: number, lat?: number, opts?: { size?: number; mark?: { lat: number; lon: number } | null; color?: boolean }): string[];
/** Where a reply came from, read from its own headers (Cloudflare, CloudFront, Fastly, Vercel, Fly), or null when it does not say. */
export function globeWhere(headers: Record<string, string>): GlobePlace | null;
/** The line the globe ends on: "✔ 200 OK in 300ms". */
export function globeDone(status: number, seconds: number, opts?: { color?: boolean }): string;
/** Asks a site with the globe turning, then stops on the city the reply came from. */
export function globeRun(url: string, opts?: { ui?: NodeJS.WriteStream; size?: number }): Promise<{ status: number; seconds: number; where: GlobePlace | null }>;
/** A screen of text with snow on it. Make one with snowStart, move it on a tenth of a second with snowStep, and print snowDraw. */
export interface SnowState { w: number; h: number; rows: string[][]; flakes: { x: number; y: number; v: number; k: number }[]; caps: Record<number, number>; seed: number; tick: number }
/** A screen of text, this wide and tall, with no snow yet. */
export function snowStart(lines?: string[], width?: number, height?: number, seed?: number): SnowState;
/** A tenth of a second later: new flakes, each one a little lower, some settled on top of the letters. */
export function snowStep(state: SnowState): SnowState;
/** Swaps the text under the snow, for output that is still arriving. */
export function snowText(state: SnowState, lines: string[]): SnowState;
/** The screen as lines of text. */
export function snowDraw(state: SnowState, opts?: { color?: boolean }): string[];
/** Runs a command, or reads piped text, and lets it snow on the output until a key is pressed. Gives back the command's exit code. */
export function snowRun(cmd?: string[] | null, opts?: { seconds?: number; out?: NodeJS.WriteStream }): Promise<number>;
/** The cursor as a loader: the one character to show, this many seconds after Enter. A block, shrinking to a dot, then a ring that turns. */
export function cursor(seconds: number): string;
/** The line the cursor lands on: "✔ done in 3s", or "✘ failed after 3s, exit 1". */
export function cursorDone(code: number, seconds: number, opts?: { color?: boolean }): string;
/** Runs a command with the cursor as its loader. Its output prints as usual. */
export function cursorRun(cmd: string | string[], opts?: { ui?: NodeJS.WriteStream; out?: NodeJS.WriteStream; err?: NodeJS.WriteStream }): Promise<{ code: number; seconds: number }>;
/** One command noted by cli-kit trail: when, in which folder, and what was run. */
export interface TrailEntry { t: number; dir: string; cmd: string }
/** One stop on the trail: commands in a row in the same folder. */
export interface TrailStop { t: number; dir: string; count: number; cmds: string[] }
/** The notes file as entries. since is the earliest time to keep, in seconds. */
export function trailRead(text: string, since?: number): TrailEntry[];
/** Commands in a row in the same folder become one stop. */
export function trailStops(entries: TrailEntry[]): TrailStop[];
/** Your day in the terminal as a map, as lines of text. selected is the stop under the cursor, or -1 for none. */
export function trail(stops: TrailStop[], opts?: { selected?: number; home?: string; color?: boolean; width?: number; clock?: (t: number) => string; max?: number }): string[];
/** The zsh code for cli-kit heat, thermal typing, as text. Load it with: eval "$(cli-kit heat)" */
export function heat(): string;
/** The zsh code for cli-kit typo, autocorrect for the command line, as text. Load it with: eval "$(cli-kit typo)" */
export function typo(): string;
/** Is it safe for cli-kit burn to take this? It only reads. Refuses anything outside the folder you are in, that folder itself, links, .git, a folder with its own .git, and your home folder. */
export function burnCheck(target: string, cwd?: string): { ok: boolean; why: string; path: string | null };
/** The game as lines of text, t seconds in: 10 lines, 42 wide. obstacles are the words on the track (x in track columns), jumps are the times the runner jumped, flag is the track column of the flag once the command has ended, hit is seconds since the runner last fell (it is down for one second), streak is jumps in a row, clean means it ended with every warning jumped, and hop is how high it is while it celebrates. */
export function play(state?: { t?: number; obstacles?: { x: number; word: string; tone?: 'yellow' | 'red'; hit?: boolean }[]; jumps?: number[]; flag?: number | null; width?: number; step?: string; jumped?: number; warnings?: number; hit?: number; ended?: boolean; streak?: number; clean?: boolean; hop?: number; color?: boolean }): string[];
/** Runs the command with the game on the screen: every warning it prints is a word to jump over (space or the up arrow). Its output is printed after, and its exit code is passed on. */
export function playRun(cmd: string | string[], options?: { out?: NodeJS.WriteStream; show?: NodeJS.WriteStream; input?: NodeJS.ReadStream; auto?: boolean }): Promise<{ code: number; seconds: number; output: string; jumped: number; warnings: number; streak: number; clean: boolean }>;
/** An aquarium as lines of text, t seconds in: 10 lines, 41 wide, with fish, a shark, and a turtle. gone is seconds since the fish were told to leave, or null while they stay. */
export function aquarium(state?: { t?: number; gone?: number | null; width?: number; color?: boolean }): string[];
/** Runs the command with fish on the screen until it ends, then prints what it printed. */
export function aquariumRun(cmd: string | string[], options?: { out?: NodeJS.WriteStream; show?: NodeJS.WriteStream }): Promise<{ code: number; seconds: number; output: string }>;

/** Thinking as lines of text: a spinner and the last few lines of dim text. shown is how many characters have arrived, and fold goes from 0, open, to 1, the one line "Thought for 6s". */
export function think(state?: { text?: string; shown?: number | null; seconds?: number; fold?: number; lines?: number; ms?: number; width?: number; color?: boolean }): string[];
/** The sample t seconds in. */
export function thinkDemo(t: number, width?: number): { text: string; shown: number; seconds: number; fold: number; end: number; width: number };
/** How many characters the text has once it is wrapped: what shown counts up to. */
export function thinkSize(text: string, width?: number): number;
/** Thinking that stays on the screen while it arrives: write(text) adds to it, done() folds it into one line. */
export function thinkLive(options?: { out?: NodeJS.WriteStream; lines?: number; width?: number }): { write(text: string): void; done(): Promise<void> };

/** What an agent run took. Every field is optional, and a row is left off when its number is missing. */
export interface ReceiptRun { title?: string; model?: string; date?: string; seconds?: number; turns?: number; tools?: number; files?: number; added?: number; removed?: number; tests?: [number, number]; tokensIn?: number; tokensOut?: number; costIn?: number; costOut?: number; cost?: number; items?: [string, string | number][]; color?: boolean }
/** An agent receipt as lines of text: what a run took, printed as a paper receipt. */
export function receipt(run?: ReceiptRun): string[];

/** One agent in a subagent tree. state is 'run' (the default), 'done', 'fail', or 'wait'. */
export interface TreeAgent { name: string; state?: 'run' | 'done' | 'fail' | 'wait'; detail?: string; seconds?: number; children?: TreeAgent[] }
/** A subagent tree as lines of text: an agent and the agents it started, each with its spinner, what it is doing, and its time. ms moves the spinners. */
export function agents(state?: { title?: string; agents?: TreeAgent[]; seconds?: number | null; state?: 'run' | 'done' | 'fail' | null; ms?: number; width?: number; column?: number; color?: boolean }): string[];
/** A sample run, t seconds in. */
export function agentsDemo(t: number): { title: string; seconds: number; column: number; agents: TreeAgent[] };
/** A tree that stays on the screen and redraws as you change it. */
export function agentsLive(options?: { title?: string; out?: NodeJS.WriteStream; width?: number }): { set(agents: TreeAgent[]): void; stop(): void };

/** One bar. state is 'run' when left out, and 'busy' is for work that can't say how far along it is. done is how far along it is, from 0 to 1. note is the words at the end of the row. */
export interface ParallelTask { name: string; state?: 'run' | 'busy' | 'done' | 'fail' | 'wait'; done?: number; note?: string }
/** Several progress bars at once, as lines of text. With seconds, a last line counts how many are done. */
export function parallel(state?: { tasks?: ParallelTask[]; seconds?: number | null; ms?: number; width?: number; color?: boolean }): string[];
/** The sample t seconds in: what to hand to parallel(). */
export function parallelDemo(t: number): { tasks: ParallelTask[]; seconds: number; ms: number };
/** Bars that stay on the screen and redraw as you change them. */
export function parallelLive(options?: { out?: NodeJS.WriteStream; width?: number }): { add(name: string): { set(done: number): void; done(note?: string): void; fail(note?: string): void }; stop(): void };
/** Runs every command at once, with a row for each. The output of the ones that fail is printed after, or of all of them with always: true. */
export function parallelRun(cmds: string[], options?: { out?: NodeJS.WriteStream; show?: NodeJS.WriteStream; always?: boolean; width?: number }): Promise<{ code: number; results: { cmd: string; code: number; seconds: number; output: string }[] }>;

/** One row of the departure board. tone colors the status: left out, it follows the word (DONE is green, FAILED is red, WAITING is dim, anything else is yellow). */
export interface BoardRow { name: string; status?: string; time?: string; tone?: 'yellow' | 'green' | 'red' | 0 | 1 }
/** A split-flap departure board, as lines of text. */
export function board(options?: { rows?: BoardRow[]; width?: number; color?: boolean }): string[];
/** What a field shows t seconds after it started changing from one word to another: each flap steps through the alphabet until it lands. */
export function boardFlap(from: string, to: string, t: number, width: number): string;
/** How long the longest change of a field this wide can take, in seconds. */
export function boardSettle(width: number): number;
/** The sample board at time t. */
export function boardDemo(t: number, width?: number): { rows: BoardRow[]; width: number };
/** A live board: set(name, status) adds a row or flips it to its new status. stop() waits for the last flaps to land. */
export function boardLive(options?: { out?: NodeJS.WriteStream; width?: number }): { set(name: string, status: string, options?: { time?: string | null; tone?: BoardRow['tone'] }): void; stop(): Promise<void> };
/** Runs every command at once, one row each. The output of the ones that fail is printed after, or of all of them with always: true. */
export function boardRun(cmds: string[], options?: { out?: NodeJS.WriteStream; show?: NodeJS.WriteStream; always?: boolean; width?: number }): Promise<{ code: number; results: { cmd: string; code: number; seconds: number; output: string }[] }>;
/** Reads a line like "api: building" as a row's name and its status, or null when it is not one. */
export function boardLine(line: string): [string, string] | null;

/** One step of the waterfall. start and end are seconds since the first step began, and end is left out while it runs. note is the words at the end of its row. */
export interface WaterfallStep { name: string; start?: number; end?: number; state?: 'run' | 'done' | 'fail' | 'wait'; note?: string }
/** Steps that run one after another, drawn as water: each is a river as long as the time it took, and the water falls from one to the next. */
export function waterfall(state?: { steps?: WaterfallStep[]; now?: number; width?: number; color?: boolean }): string[];
/** The sample waterfall at time t. */
export function waterfallDemo(t: number): { steps: WaterfallStep[]; now: number };
/** How long the pool at the bottom takes to fill once the last step is done, in seconds. */
export function waterfallSettle(width?: number): number;
/** Runs the commands one after another, and stops at the first one that fails. */
export function waterfallRun(cmds: string[], options?: { out?: NodeJS.WriteStream; show?: NodeJS.WriteStream; always?: boolean; width?: number }): Promise<{ code: number; results: { cmd: string; code: number | null; seconds: number; output: string }[] }>;
