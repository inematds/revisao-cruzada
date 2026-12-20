// Fotografa cada HTML de telas/html/ em PNG 1920x1080. Uso: node telas/foto.js <pasta_html> <pasta_png>
// Precisa do Playwright com Chromium (npm i -g playwright && npx playwright install chromium; NODE_PATH=$(npm root -g)).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const args = process.argv.slice(-2);
  const [dirHtml, dirPng] = args;
  const nomes = fs.readdirSync(dirHtml).filter(n => n.endsWith('.html')).sort();
  const nav = await chromium.launch();
  const pag = await nav.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  for (const n of nomes) {
    await pag.goto('file://' + path.resolve(dirHtml, n));
    await pag.evaluate(() => document.fonts.ready);
    const png = path.join(dirPng, n.replace(/\.html$/, '.png'));
    await pag.screenshot({ path: png, clip: { x: 0, y: 0, width: 1920, height: 1080 } });
    console.log(png);
  }
  await nav.close();
})();
