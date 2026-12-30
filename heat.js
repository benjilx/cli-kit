// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license.
// cli-kit heat: thermal typing. Each letter takes a color from how fast you type, and cools back to normal. zsh only.
// The work is done by heat.zsh, which zsh loads. This file hands it over and says how to turn it on.
(function () {
  'use strict';
  const fs = require('fs'), path = require('path');
  const HOW = [
    'Thermal typing for zsh. Each letter takes a color from how fast you type, like a thermal camera:',
    'blue when slow, then purple, red, orange, and yellow when fast. It cools back to normal in about three seconds.',
    'Only the color changes. What you type, and what runs, stay the same.',
    '',
    'Turn it on in this window:   eval "$(cli-kit heat)"',
    'Keep it on:                  echo \'eval "$(cli-kit heat)"\' >> ~/.zshrc',
    'Turn it off:                 heat-off',
  ].join('\n');
  // the zsh code, as text
  function heat() { return fs.readFileSync(path.join(__dirname, 'heat.zsh'), 'utf8'); }
  async function main(args) {
    args = args || [];
    if (args.includes('--help') || args.includes('-h') || (process.stdout.isTTY && !args.includes('--shell'))) { console.log(HOW); return 0; }
    process.stdout.write(heat());
    return 0;
  }
  module.exports = { heat, main };
  if (require.main === module) main(process.argv.slice(2)).then(code => process.exit(code || 0));
})();
