// Walk a Swiss stage on majors.im branch by branch: click winners, then screenshot the next rounds.
//
// Usage:  NODE_PATH=$(npm root -g) node majors_click.js <majors.im path> <stage tab> out.png [r1:]code [r2:code] ...
// Example: NODE_PATH=$(npm root -g) node majors_click.js /2026/singapore S3 branch.png navi nemi
//   sets NAVI and Nemiga as round-1 winners in Stage 3 (other matches keep majors.im's default: the higher
//   Valve rank wins) and saves the view; the second column then shows the round-2 pairings of that branch.
// Team codes are the majors.im codes in major.json. A logo is picked by its column (round 1 = leftmost visible
// column after opening the stage tab), because the same logo also appears in other stages and rounds.
const { chromium } = require('playwright');
(async () => {
  const [path = '/2026/singapore', stage = 'S3', out = 'branch.png', ...codes] = process.argv.slice(2);
  const b = await chromium.launch();
  const page = await b.newPage({ viewport: { width: 1400, height: 1100 } });
  await page.goto('https://majors.im' + path, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(5000);
  const tab = page.getByRole('button', { name: stage, exact: true });
  await tab.first().click(); await page.waitForTimeout(2500);
  for (const c of codes) {
    const [r, code] = c.includes(':') ? c.split(':') : ['r1', c];
    const want = { r1: 0, r2: 1, r3: 2, r4: 3, r5: 4 }[r];
    const loc = page.locator(`img[alt="${code}"]`);
    const n = await loc.count();
    const boxes = [];
    for (let i = 0; i < n; i++) {
      const bb = await loc.nth(i).boundingBox();
      if (bb && bb.width > 0 && bb.x > 240 && bb.x < 1400) boxes.push([bb.x, i]);
    }
    boxes.sort((a, z) => a[0] - z[0]);
    // group by column (x within 60px)
    const cols = [];
    for (const [x, i] of boxes) { if (!cols.length || x - cols[cols.length - 1][0] > 60) cols.push([x, i]); }
    if (cols.length <= want) { console.error('column not found for', c, boxes); continue; }
    await loc.nth(cols[want][1]).click({ force: true });
    await page.waitForTimeout(500);
  }
  await page.waitForTimeout(1200);
  await page.screenshot({ path: out, fullPage: false });
  console.log('saved', out);
  await b.close();
})().catch((e) => { console.error('ERR', e.message); process.exit(1); });
