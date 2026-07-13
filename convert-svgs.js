const puppeteer = require('puppeteer');
const path = require('path');

const BRAND = path.resolve('assets/Original Pares Clark Brand Kit');
const OUT   = path.resolve('output/independence-day-2025');

async function svgToPng(svgPath, outPath, width, height) {
  const browser = await puppeteer.launch({ headless: true });
  const page    = await browser.newPage();
  await page.setViewport({ width, height, deviceScaleFactor: 1 });
  await page.goto(`file:///${svgPath}`, { waitUntil: 'networkidle0' });
  await page.screenshot({ path: outPath, clip: { x: 0, y: 0, width, height } });
  await browser.close();
  console.log(`Saved: ${outPath}`);
}

(async () => {
  // Bubong: native 1080×1350, we want just the top 215px of the awning
  await svgToPng(`${BRAND}\\Bubong.svg`,          `${OUT}\\bubong.png`,  1080, 1350);
  // Logo: native 1920×1080
  await svgToPng(`${BRAND}\\Pares-circle-logo.svg`, `${OUT}\\logo.png`, 1920, 1080);
  console.log('Done.');
})();
