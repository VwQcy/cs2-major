// Open a majors.im event in headless Chromium and save a screenshot of the Swiss view,
// so each round's matchups and the projected 3-0 / 3-1 / 3-2 / eliminated boxes can be read.
//
// Usage:  NODE_PATH=$(npm root -g) node majors_view.js /2026/singapore S2 out.png
//   stage tab: S1, S2, S3 or Champ (optional; majors.im opens the current stage by default)
//         NODE_PATH=$(npm root -g) node majors_view.js /2026/singapore --logos logos.json
//   writes {team code: logo URL} for every team logo the page shows (stages S1-S3), for cs2_icons.py
//
// On the page, clicking a team in an unplayed match sets it as the winner and majors.im
// recalculates the next rounds. Use that to walk through the possibilities round by round.
const { chromium } = require('playwright');

(async () => {
  const [path = '/2026/singapore', stage = '', out = 'majors.png'] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1400, height: 1100 } });
  await page.goto('https://majors.im' + path, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(5000);
  if (stage === '--logos') {
    const logos = {};
    for (const st of ['S1', 'S2', 'S3']) {
      const tab = page.getByRole('button', { name: st, exact: true });
      if (await tab.count()) { await tab.first().click(); await page.waitForTimeout(2500); }
      const found = await page.evaluate(() => Array.from(document.images)
        .filter((i) => /\/team-logos\/|\/events\/cs2\/major\//.test(i.currentSrc))
        .map((i) => [i.alt, i.currentSrc]));
      found.forEach(([code, url]) => { if (code) logos[code] = url; });
    }
    require('fs').writeFileSync(out, JSON.stringify(logos, null, 1));
    console.log('saved', out, Object.keys(logos).length, 'team logos');
    await browser.close();
    return;
  }
  if (stage) {
    const tab = page.getByRole('button', { name: stage, exact: true });
    if (await tab.count()) {
      await tab.first().click();
      await page.waitForTimeout(2000);
    } else {
      console.error('stage tab not found:', stage);
    }
  }
  await page.screenshot({ path: out, fullPage: true });
  console.log('saved', out, '-', await page.title());
  await browser.close();
})().catch((e) => { console.error('ERR', e.message); process.exit(1); });
