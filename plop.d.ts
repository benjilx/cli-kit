// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
import type { LoadingState, Spinner } from './index';

declare function cliKit(plop: { getPlopfilePath(): string }, options?: { spinner?: Spinner; text?: string }): Promise<{
  /** Changes the spinner Plop shows, from here on. */
  spin(name: Spinner, detail?: string): void;
  /** Loops over items inside an action and draws a bar in place of the spinner. */
  track<T>(items: Iterable<T>, name?: LoadingState, width?: number): AsyncGenerator<T, void, void>;
}>;
export = cliKit;
