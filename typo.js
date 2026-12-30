// Copyright (c) 2026 Ben Gordon (Benji, @benjix). MIT license.
// cli-kit typo: autocorrect for the command line, the way a phone does it. zsh only.
// The work is done by typo.zsh, which zsh loads. This file hands it over and says how to turn it on.
(function () {
  'use strict';
  const fs = require('fs'), path = require('path');
  const HOW = [
    'Autocorrect for zsh. A bubble shows the fix above a mistyped word, and space takes it.',
    'Backspace right after puts back what you typed. Enter never changes the line.',
    '',
    'Turn it on in this window:   eval "$(cli-kit typo)"',
    'Keep it on:                  echo \'eval "$(cli-kit typo)"\' >> ~/.zshrc',
    'Turn it off:                 typo-off',
  ].join('\n');
  // the zsh code, as text
  function typo() { return fs.readFileSync(path.join(__dirname, 'typo.zsh'), 'utf8'); }
  async function main(args) {
    args = args || [];
    if (args.includes('--help') || args.includes('-h') || (process.stdout.isTTY && !args.includes('--shell'))) { console.log(HOW); return 0; }
    process.stdout.write(typo());
    return 0;
  }
  module.exports = { typo, main };
  if (require.main === module) main(process.argv.slice(2)).then(code => process.exit(code || 0));
})();
