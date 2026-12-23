import { chromium } from 'playwright'; import { preview } from 'vite';
const srv = await preview({ preview: { port: 0 }, logLevel: 'silent' }), url = srv.resolvedUrls.local[0];
const b = await chromium.launch();
for (const [n, w, h, t] of [['tab', 768, 1024, 1], ['land', 844, 390, 1], ['lap', 1280, 640, 0], ['big', 2200, 1200, 0]]) {
  const pg = await (await b.newContext({ viewport: { width: w, height: h }, hasTouch: !!t, isMobile: !!t })).newPage(); pg.on('console', (m) => m.type() === 'error' && console.log(m.text()));
  await pg.goto(url); await pg.waitForFunction(() => window.__stm?.ready); await pg.evaluate(() => { __stm.instant = true; });
  for (const p of [0, 2.5, 8.45, 'play']) {
    if (p === 'play') { await pg.evaluate(() => document.getElementById('play').scrollIntoView()); await pg.waitForFunction(() => __mood.ready); await pg.waitForTimeout(500); }
    else { await pg.evaluate((p) => scrollTo(0, __stm.scrollFor(p)), p); await pg.waitForTimeout(200); await pg.waitForFunction(() => __stm.settled, null, { timeout: 60000 }); await pg.waitForTimeout(100); }
    await pg.screenshot({ path: `shots/z_${n}_${p}.png` });
  } await pg.close(); }
await b.close(); process.exit(0);
