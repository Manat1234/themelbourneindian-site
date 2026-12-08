// Usage: node card.js spec.json [spec2.json ...]
// spec: {photo: "/abs/path.jpg", out: "/abs/out.jpg", tag, kicker, headline (may hold <em>), para (may hold <b>), credit, pos?: "50% 30%", photoHeight?: 740}
// Prints a JSON line per card with fit info. Exits 2 if any card's text does not fit.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(__dirname, 'card.html'));
  let bad = 0;
  for (const f of process.argv.slice(2)) {
    const s = JSON.parse(fs.readFileSync(f, 'utf8'));
    if (!fs.existsSync(s.photo)) { console.log(JSON.stringify({ spec: f, error: 'photo missing' })); bad++; continue; }
    await p.reload();
    const info = await p.evaluate(s => window.fill(s), { ...s, photo: 'file://' + s.photo });
    await p.screenshot({ path: s.out, type: 'jpeg', quality: 90 });
    if (!info.fits) bad++;
    console.log(JSON.stringify({ spec: f, out: s.out, ...info }));
  }
  await b.close();
  process.exit(bad ? 2 : 0);
})();
