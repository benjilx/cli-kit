// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
export type LoadingState = 'smooth' | 'fade' | 'water' | 'bricks' | 'snake' | 'train' | 'domino' | 'zip' | 'mow' | 'lights' | 'fuse' | 'almost' | 'pacman' | 'classic' | 'pong' | 'decode' | 'fish' | 'hearts' | 'barcode' | 'battery' | 'disco' | 'bowling' | 'popcorn' | 'volume';
export type Spinner = 'thinking' | 'searching' | 'reading' | 'writing' | 'installing' | 'compiling' | 'runningTests' | 'retrying' | 'thinkingDeeper' | 'waitingForYou' | 'deploying' | 'planning' | 'randomSelection' | 'streaming' | 'spinningUp' | 'undoing' | 'handingOff' | 'compacting' | 'reviewing' | 'connecting' | 'findingTheBug' | 'rateLimited' | 'done';

/** Ten that are two lines tall, drawn in braille dots: four for the holidays and six desk toys. */
export type Toy = 'jinglebells' | 'hourglass' | 'toytrain' | 'pendulum' | 'fidget' | 'snowfall' | 'slinky' | 'reindeer' | 'candycane' | 'sleigh';

/** Twelve bars that are plain tqdm strings: tqdm(items, ascii=TQDM.stars). */
export type TqdmBar = 'eighths' | 'arrow' | 'pies' | 'shade' | 'tiles' | 'bubbles' | 'braille' | 'lines' | 'stars' | 'rise' | 'dots' | 'sticks';

/** One bar as text. progress goes from 0 to 1, and width is 26 unless you pass another one. */
export function bar(name: LoadingState | TqdmBar, progress: number, width?: number, tick?: number, after?: number): string;
/** Loops over items and draws a bar while it goes. */
/** One of the two-line ones as two lines of text. progress goes from 0 to 1. Pass color false for plain characters. */
export function toy(name: Toy, progress: number, tick?: number, after?: number, color?: boolean): [string, string];
export function track<T>(items: Iterable<T>, name?: LoadingState | TqdmBar | Toy, width?: number): AsyncGenerator<T, void, void>;
/** Starts a spinner and gives back a function that stops it. */
export function spin(name: Spinner, detail?: string): (said?: string, mark?: string) => void;
/** The frame a spinner shows after ms milliseconds. */
export function frame(name: Spinner, ms: number): string;
export const spinners: Record<Spinner, { verb: string; interval: number; frames: string[] }>;
export const TQDM: Record<TqdmBar, string>;
export const TOYS: Record<Toy, (strip: unknown, p: number, f: number, h: number) => void>;
export const BARS: Record<LoadingState, (p: number, w: number, f: number, h: number) => [string, 0 | 1 | 'red'][]>;
