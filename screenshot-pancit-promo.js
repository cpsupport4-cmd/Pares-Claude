const puppeteer = require('puppeteer');
const path = require('path');

const htmlFile = path.resolve(__dirname, 'output/free-pancit-promo/index.html');
const outFile = path.resolve(__dirname, 'output/free-pancit-promo/free-pancit-promo.png');

(async () => {
  console.log('Launching headless browser...');
  const browser = await puppeteer.launch({ headless: true });
  const page = await browser.newPage();

  await page.setViewport({ width: 1080, height: 1350, deviceScaleFactor: 2 });
  await page.goto(`file:///${htmlFile}`, { waitUntil: 'networkidle0' });
  await new Promise(r => setTimeout(r, 1500));

  await page.screenshot({
    path: outFile,
    clip: { x: 0, y: 0, width: 1080, height: 1350 },
  });

  await browser.close();
  console.log(`Poster saved to: ${outFile}`);
})();
