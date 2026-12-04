// Renders promo.html frame by frame to PNGs, then encode with ffmpeg (see make.sh)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [,, outDir, fpsArg, only, contact, from, to] = process.argv;
  const fps = +fpsArg || 30;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  const url = 'file://' + path.resolve(__dirname, 'promo.html') + '?render=1' + (contact ? '&contact=' + encodeURIComponent(contact) : '');
  await page.goto(url);
  await page.evaluate(() => document.fonts.ready);
  const dur = await page.evaluate(() => window.DURATION);
  const times = only && only !== 'all' ? only.split(',').map(Number) : Array.from({ length: Math.round(dur * fps) }, (_, i) => i / fps);
  for (let i = +(from || 0); i < Math.min(times.length, +(to || Infinity)); i++) {
    await page.evaluate(t => renderAt(t), times[i]);
    const name = only && only !== 'all' ? `t_${times[i]}.png` : `f_${String(i).padStart(5, '0')}.png`;
    await page.screenshot({ path: path.join(outDir, name) });
    if (i % 150 === 0) console.log('frame', i, '/', times.length);
  }
  await browser.close();
})();
