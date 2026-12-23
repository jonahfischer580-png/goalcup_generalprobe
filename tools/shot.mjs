// node tools/shot.mjs desktop|phone p1 p2 ...   screenshots at scroll positions (section number + fraction) into shots/
import { chromium, devices } from 'playwright';
import { preview } from 'vite';
import { mkdirSync } from 'node:fs';
const [mode, ...ps] = process.argv.slice(2);
mkdirSync('shots', { recursive: true });
const srv = await preview({ preview: { port: 0 }, logLevel: 'silent' }), url = srv.resolvedUrls.local[0];
const b = await chromium.launch(), ctx = await b.newContext(mode === 'phone' ? { ...devices['iPhone 13'], deviceScaleFactor: 2 } : { viewport: { width: 1440, height: 900 } });
const pg = await ctx.newPage();
pg.on('console', (m) => ['error', 'warning'].includes(m.type()) && console.log(m.type(), m.text().slice(0, 900)));
pg.on('pageerror', (e) => console.log('PAGEERROR', e.stack));
await pg.goto(url); await pg.waitForFunction(() => window.__stm?.ready, null, { timeout: 60000 }).catch((e) => console.log(e.message));
for (const p of ps) {
  if (p === 'mood') await pg.evaluate(() => document.getElementById('mood').scrollIntoView());
  else if (p === 'play') { await pg.evaluate(() => { document.getElementById('play').scrollIntoView(); }); await pg.waitForFunction(() => window.__mood.ready); await pg.waitForTimeout(400); await pg.evaluate(() => window.__mood.focus()); await pg.keyboard.press('Enter'); }
  else if (p === 'foot') await pg.evaluate(() => scrollTo(0, document.body.scrollHeight));
  else { await pg.evaluate((p) => scrollTo(0, __stm.scrollFor(p)), +p); await pg.waitForTimeout(150); await pg.waitForFunction(() => __stm.settled, null, { timeout: 60000 }).catch(() => console.log('not settled', p)); }
  await pg.waitForTimeout(p === 'mood' || p === 'play' || p === 'foot' ? 2500 : 100);
  await pg.screenshot({ path: `shots/${mode}_${p}.png` });
  console.log(p, JSON.stringify(await pg.evaluate(() => __stm.stats)));
}
await b.close(); await srv.close(); process.exit(0);
