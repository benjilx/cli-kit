// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license. https://github.com/benjilx/cli-kit
// CLI kit inside Plop. In your plopfile:
//   import cliKit from 'cli-kit/plop';
//   export default async function (plop) { const { track, spin } = await cliKit(plop, { spinner: 'writing' }); ... }
const fs = require('fs'), path = require('path');
const { createRequire } = require('module');
const { pathToFileURL } = require('url');
const { track: bars } = require('./bars.js');
const { spinners } = require('./spinners.js');

// finds the spinner of the Plop that is running right now, whether it was installed globally or in the project
async function findSpinner(plop) {
  const tries = [
    () => createRequire(fs.realpathSync(process.argv[1])).resolve('../src/plop.js'),
    () => createRequire(path.join(plop.getPlopfilePath(), 'plopfile.js')).resolve('plop'),
  ];
  for (const find of tries) {
    try {
      const m = await import(pathToFileURL(find()).href), s = m.progressSpinner || (m.default && m.default.progressSpinner);
      if (s) return s;
    } catch {}
  }
  throw new Error("CLI kit couldn't find Plop's spinner. It works with Plop 3 and 4.");
}

module.exports = async function cliKit(plop, { spinner = 'writing', text } = {}) {
  const live = await findSpinner(plop);
  const moving = process.stdout.isTTY && process.stderr.isTTY && !('CI' in process.env) && process.env.TERM !== 'dumb' && !process.argv.includes('--no-progress');

  // changes the spinner Plop shows, from here on
  function spin(name, detail = '') {
    if (!spinners[name]) throw new Error(`No spinner called "${name}". Try one of these: ${Object.keys(spinners).join(', ')}`);
    if (!moving) return;
    const { verb, interval, frames } = spinners[name], says = ` ${detail ? `${verb} ${detail}` : verb}`;
    if (live.update) live.update({ frames, interval, text: says, color: 'reset' });            // Plop 4
    else { live.spinner = { frames, interval }; live.text = says; live.color = 'reset'; }       // Plop 3
  }

  // loops over items inside an action and draws a bar in place of the spinner
  async function* track(items, name, width) {
    if (!moving) { yield* items; return; }
    const quit = () => { process.stderr.write('\n\x1b[?25h'); process.exit(130); };
    live.stop();
    process.on('SIGINT', quit);
    try { yield* bars(items, name, width); } finally { process.removeListener('SIGINT', quit); }
  }

  spin(spinner);
  if (text && moving) { if (live.update) live.update({ text: ` ${text}` }); else live.text = ` ${text}`; }
  return { spin, track };
};
