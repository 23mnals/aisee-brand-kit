// Rasterize the official SVG directly at 12×, without enlarging a PNG.
const sharp = require('/Users/ccbakala/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const fs = require('node:fs');
(async () => {
  const bytes = await sharp(fs.readFileSync(0), {density:864}).png().toBuffer();
  process.stdout.write(bytes);
})().catch(error => { console.error(error); process.exit(1); });
