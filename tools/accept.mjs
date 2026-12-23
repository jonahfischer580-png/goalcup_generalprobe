// Acceptance run. Every line printed is measured on the built page (dist/). Exit code 0 only if all checks pass.
// Limits are fixed since before phase B and must not be weakened.
import * as pw from 'playwright';
import { preview } from 'vite';
import { spawnSync } from 'node:child_process';
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';

if (!process.env.DISPLAY && existsSync('/usr/bin/xvfb-run')) { // Firefox needs a display for WebGL
  const r = spawnSync('xvfb-run', ['-a', '-s', '-screen 0 1440x900x24', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit' });
  process.exit(r.status ?? 1);
}
const LIMIT = { desktop: { tri: 500_000, calls: 400 }, phone: { tri: 160_000, calls: 60 } };
const only = process.argv[2]; // e.g. "chromium" for a quick look; a partial run never counts as accepted
let failed = 0, n = 0;
const check = (ok, name, detail = '') => { n++; if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  ' + detail : ''}`); };
const head = (t) => console.log(`\n== ${t}`);

// ---------- files
const glb = (f) => { const b = readFileSync(f), len = b.readUInt32LE(12); return JSON.parse(b.subarray(20, 20 + len)); };
const man = JSON.parse(readFileSync('src/manifest.json'));
head('Files');
const hall = glb('dist/models/hall.glb'), names = hall.nodes.filter((x) => x.mesh !== undefined).map((x) => x.name);
check(man.stations.length === 10, 'ten stations in the hall model', man.stations.map((s) => s.title).join(' | '));
for (const s of man.stations) { const c = new Set(names.filter((x) => x.startsWith(s.id + '/'))).size; check(c >= 8 && c <= 25, `${s.id} parts in GLB 8..25`, `${c}`); }
const s2 = existsSync('dist/models/station2.glb') ? glb('dist/models/station2.glb') : { nodes: [] };
const s2n = new Set(s2.nodes.filter((x) => x.mesh !== undefined).map((x) => x.name)).size;
check(s2n >= 80, 'station 2 in detail: 80+ parts in GLB', `${s2n}`);
for (const f of ['hall', 'station2']) check(existsSync(`dist/models/${f}.glb`) && (glb(`dist/models/${f}.glb`).extensionsRequired || []).some((e) => /meshopt/i.test(e)), `${f}.glb is meshopt-compressed`, existsSync(`dist/models/${f}.glb`) ? `${(statSync(`dist/models/${f}.glb`).size / 1024).toFixed(0)} KB` : 'missing');
const stepParts = (f) => (readFileSync(f, 'latin1').match(/NEXT_ASSEMBLY_USAGE_OCCURRENCE/g) || []).length;
const steps = existsSync('step') ? readdirSync('step').filter((f) => f.endsWith('.step')) : [];
for (const s of man.stations) check(steps.includes(`${s.id}.step`) && stepParts(`step/${s.id}.step`) === s.parts.length, `${s.id}.step holds the same parts`, steps.includes(`${s.id}.step`) ? `${stepParts(`step/${s.id}.step`)}` : 'missing');
check(steps.includes('s02_detail.step') && stepParts('step/s02_detail.step') === s2n && s2n >= 80, 's02_detail.step holds the same parts', steps.includes('s02_detail.step') ? `${stepParts('step/s02_detail.step')}` : 'missing');

// ---------- browsers
const srv = await preview({ preview: { port: 0 }, logLevel: 'silent' }), url = srv.resolvedUrls.local[0];
const launch = { chromium: {}, firefox: { firefoxUserPrefs: { 'webgl.force-enabled': true } }, webkit: {} };
const go = async (pg, p) => {
  await pg.evaluate((p) => scrollTo(0, window.__stm.scrollFor(p)), p);
  await pg.waitForTimeout(60);
  await pg.waitForFunction(() => window.__stm.settled, null, { timeout: 90000, polling: 50 });
  return pg.evaluate(() => ({ ...window.__stm.stats, s2: window.__stm.station2.state }));
};
const drift = (a, b) => { let d = 0; for (const k in a) { if (!b[k]) return Infinity; for (let i = 0; i < a[k].length; i++) d = Math.max(d, Math.abs(a[k][i] - b[k][i])); } return d; };

async function run(name, mode) {
  head(`${name}, ${mode}`);
  const b = await pw[name].launch(launch[name]);
  const opt = mode === 'phone' ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, hasTouch: true, ...(name === 'firefox' ? {} : { isMobile: true }) } : { viewport: { width: 1440, height: 900 } };
  const ctx = await b.newContext(opt), pg = await ctx.newPage(), errors = [];
  pg.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); }); pg.on('pageerror', (e) => errors.push(String(e.stack || e)));
  pg.on('requestfailed', (r) => { if (!/ERR_ABORTED|NS_BINDING_ABORTED|cancel/i.test(r.failure()?.errorText || '')) errors.push('request failed ' + r.url()); });
  pg.on('response', (r) => { if (r.status() >= 400) errors.push(r.status() + ' ' + r.url()); });
  await pg.goto(url); await pg.waitForFunction(() => window.__stm?.ready, null, { timeout: 120000 });
  await pg.evaluate(() => { window.__stm.instant = true; }); // software rendering: skip the easing frames, the state is a pure function of the scroll position
  const full = name === 'chromium', L = LIMIT[mode];

  const first = await go(pg, 0);
  const counts = await pg.evaluate(() => window.__stm.partCount);
  check(Object.keys(counts).length === 10 && Object.values(counts).every((c) => c >= 8 && c <= 25), 'ten stations drawn, 8..25 parts each', Object.values(counts).join(' '));
  const px = await pg.evaluate(() => window.__stm.stationPixels());
  const minPx = mode === 'phone' ? 300 : 2500;
  check(px.length === 10 && px.every((s) => s.pixels >= minPx && s.share >= 0.5), `all 10 visible at the start (each >= ${minPx} px and half unhidden)`, px.map((s) => `${s.id.slice(1)}:${s.pixels}px/${Math.round(s.share * 100)}%`).join(' '));
  const tags = await pg.evaluate(() => { const r = [...document.querySelectorAll('#tags span')].map((e) => e.getBoundingClientRect()); const t = document.querySelector('.hero h1').getBoundingClientRect();
    return { n: r.length, inside: r.every((q) => q.left >= 0 && q.right <= innerWidth && q.top >= 0 && q.bottom <= innerHeight), title: r.some((q) => q.left < t.right && q.right > t.left && q.top < t.bottom && q.bottom > t.top) }; });
  check(tags.n === 10 && tags.inside && !tags.title, 'all 10 labels on screen and clear of the title');

  // the journey itself, in steps of a thousandth of a section: nothing that can be seen may jump. Speeds are per 100 px of scrolling (one notch of a wheel)
  const jump = await pg.evaluate(() => { const J = window.__stm.journey, secs = [...document.querySelectorAll('.sec')].map((e) => e.offsetHeight / 1000), top = { wafer: [0, 0], camera: [0, 0], turn: [0, 0] }; let a = null;
    for (let i = 0; i < 13000; i++) { const o = J.at(i / 1000), k = 100 / secs[Math.floor(i / 1000)], put = (n, v) => { if (v * k > top[n][0]) top[n] = [v * k, i / 1000]; };
      if (a) { if (Math.max(o.item.scale, a.item.scale) >= 0.02) put('wafer', o.item.pos.distanceTo(a.item.pos)); put('camera', o.pose.pos.distanceTo(a.pose.pos)); put('turn', Math.abs(o.pose.az - a.pose.az)); } a = o; } return top; });
  check(jump.wafer[0] < 10 && jump.camera[0] < 8 && jump.turn[0] < 35, 'wafer and camera move without jumps', Object.entries(jump).map(([n, [v, at]]) => `${n} ${v.toFixed(1)} at ${at}`).join(', ') + ' (m, m, degrees per 100 px of scrolling)');

  // scroll through everything and back
  const start = await pg.evaluate(() => window.__stm.partPositions()), startPose = await pg.evaluate(() => window.__stm.camera.position.toArray());
  let worst = { tri: 0, calls: 0, at: 0 }, near = null, mid = {};
  const stepBy = full ? 0.125 : 0.5, stops = []; for (let p = 0; p <= 12.95; p += stepBy) stops.push(+p.toFixed(3));
  for (const p of stops) {
    const s = await go(pg, p);
    if (s.triangles > worst.tri) worst = { ...worst, tri: s.triangles, at: p }; worst.calls = Math.max(worst.calls, s.calls);
    if (p === 2.5) near = s;
    if (p % 1 === 0.5) mid[p] = await pg.evaluate(() => [...window.__stm.camera.position.toArray(), ...Object.values(window.__stm.partPositions()).flat()]);
  }
  check(worst.tri < L.tri && worst.calls < L.calls, `every view under ${L.tri / 1000}k triangles and ${L.calls} draw calls`, `worst ${worst.tri} triangles (at ${worst.at}), ${worst.calls} calls, ${stops.length} views`);
  const far = await go(pg, 12.9);
  check(near?.s2 === 'ready' && near.geometries > first.geometries && far.s2 === 'empty' && far.geometries === first.geometries && far.textures === first.textures,
    'station 2 detail loaded near, freed far', `geometries ${first.geometries} -> ${near?.geometries} -> ${far.geometries}, textures ${first.textures} -> ${near?.textures} -> ${far.textures}, state ${near?.s2} -> ${far.s2}`);
  let rev = 0;
  for (const p of stops.filter((p) => p % 1 === 0.5).reverse()) { await go(pg, p); const v = await pg.evaluate(() => [...window.__stm.camera.position.toArray(), ...Object.values(window.__stm.partPositions()).flat()]); const w = mid[p]; rev = w.length === v.length ? Math.max(rev, ...v.map((x, i) => Math.abs(x - w[i]))) : Infinity; }
  const back = await go(pg, 0), end = await pg.evaluate(() => window.__stm.partPositions()), endPose = await pg.evaluate(() => window.__stm.camera.position.toArray());
  const d = drift(start, end), cam = Math.max(...startPose.map((x, i) => Math.abs(x - endPose[i]) * 1000));
  check(d <= 0.1 && cam <= 0.1 && Object.keys(start).length >= 18, 'parts return within 0.1 mm after the full scroll and back', `${Object.keys(start).length} moving groups, max ${d.toFixed(6)} mm, camera ${cam.toFixed(6)} mm`);
  check(rev <= 0.1, 'scrolling back passes the same states', `max ${rev.toFixed(6)}`);
  check(back.s2 === 'empty' && back.geometries === first.geometries && back.textures === first.textures, 'memory after coming back equals the start', `geometries ${back.geometries}, textures ${back.textures}`);

  // opened parts: in frame, centred, clear of text
  const bad = [], seen = [];
  for (let i = 1; i <= 10; i++) {
    const id = 's' + String(i).padStart(2, '0'), sec = i === 10 ? 11 : i;
    await go(pg, sec + 0.5);
    const f = await pg.evaluate((id) => window.__stm.openedFrame(id), id), [x0, y0, x1, y1] = f.box, [w, h] = f.screen;
    const free = mode === 'phone' ? [0, f.bar, w, f.card[1]] : [f.card[2], f.bar, w, h];
    const cx = ((x0 + x1) / 2 - (free[0] + free[2]) / 2) / (free[2] - free[0]), cy = ((y0 + y1) / 2 - (free[1] + free[3]) / 2) / (free[3] - free[1]);
    const ok = f.moved > 50 && x0 >= free[0] && x1 <= free[2] && y0 >= free[1] && y1 <= free[3] && Math.abs(cx) <= 0.2 && Math.abs(cy) <= 0.2;
    seen.push(`${id}:${f.box.join(',')}`); if (!ok) bad.push(`${id} ${JSON.stringify(f)} centre ${cx.toFixed(2)},${cy.toFixed(2)}`);
  }
  check(!bad.length, 'opened parts of all stations in frame, centred, clear of text', bad.join(' ; ') || seen.join(' '));

  // frame rate only means something on a GPU
  const gpu = await pg.evaluate(() => { const g = window.__stm.renderer.getContext(), e = g.getExtension('WEBGL_debug_renderer_info'); return String(e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER)); });
  const soft = /swiftshader|llvmpipe|software|softpipe/i.test(gpu) || !existsSync('/dev/dri');
  const fps = await pg.evaluate(async () => { const s = window.__stm; s.instant = false; s.frames.length = 0; const a = s.scrollFor(3), z = s.scrollFor(6), t0 = performance.now(); await new Promise((r) => { const f = () => { const k = (performance.now() - t0) / 3000; scrollTo(0, a + (z - a) * Math.min(1, k)); k < 1 ? requestAnimationFrame(f) : r(); }; f(); }); const q = s.frames; return q.length > 2 ? (q.length - 1) * 1000 / (q.at(-1) - q[0]) : 0; });
  if (soft) console.log(`INFO  no GPU here (${gpu}); software rendering reaches ${fps.toFixed(1)} fps, the 50 fps rule cannot be tested`);
  else check(fps >= 50, '50+ fps while scrolling', `${fps.toFixed(1)} fps on ${gpu}`);

  // mooD: the game must be a program on the emulated CPU
  await pg.evaluate(() => { const m = document.getElementById('mood'); scrollTo(0, m.offsetTop); });
  await pg.waitForFunction(() => window.__mood?.ready, null, { timeout: 60000 });
  const state = () => pg.evaluate(() => window.__mood.read());
  const key = (code, down) => pg.evaluate(([c, d]) => window.dispatchEvent(new KeyboardEvent(d ? 'keydown' : 'keyup', { code: c, bubbles: true })), [code, down]);
  const begin = async () => { await pg.evaluate(() => window.__mood.focus()); await pg.keyboard.press('Enter'); await pg.waitForFunction(() => window.__mood.read().phase === 'play', null, { timeout: 30000 }); };
  const c0 = await pg.evaluate(() => window.__mood.cpu()); await pg.waitForTimeout(1200); const c1 = await pg.evaluate(() => window.__mood.cpu());
  check(c1.instructions > c0.instructions + 1e5 && c1.frames > c0.frames && c1.binary > 1000, 'the game runs as RISC-V code on the emulated CPU', `binary ${c1.binary} bytes, ${((c1.instructions - c0.instructions) / 1e6).toFixed(1)} M instructions for ${c1.frames - c0.frames} frames`);
  await pg.evaluate(() => window.__mood.halt(true)); const h0 = await pg.evaluate(() => window.__mood.cpu()); await pg.waitForTimeout(700); const h1 = await pg.evaluate(() => window.__mood.cpu()); await pg.evaluate(() => window.__mood.halt(false));
  check(h1.frames === h0.frames && h1.instructions === h0.instructions, 'stopping the CPU stops the game');
  await begin();
  if (mode === 'phone') {
    const s0 = await state(); const btn = pg.locator('#pad [data-k="up"]'); await btn.scrollIntoViewIfNeeded(); const bb = await btn.boundingBox();
    await pg.evaluate(([x, y]) => { const el = document.elementFromPoint(x, y); el.dispatchEvent(new PointerEvent('pointerdown', { pointerId: 7, pointerType: 'touch', bubbles: true, clientX: x, clientY: y })); }, [bb.x + bb.width / 2, bb.y + bb.height / 2]);
    await pg.waitForTimeout(700); const s1 = await state();
    await pg.evaluate(() => window.dispatchEvent(new PointerEvent('pointerup', { pointerId: 7, pointerType: 'touch', bubbles: true })));
    check(Math.hypot(s1.x - s0.x, s1.y - s0.y) > 0.1, 'touch control moves the player', `${Math.hypot(s1.x - s0.x, s1.y - s0.y).toFixed(2)} tiles`);
  }
  // the player: reads positions from emulated memory, answers with ordinary key events
  const won = await pg.evaluate(async () => {
    const held = {}, set = (c, d) => { if (!!held[c] !== d) { held[c] = d; window.dispatchEvent(new KeyboardEvent(d ? 'keydown' : 'keyup', { code: c, bubbles: true })); } };
    const t0 = performance.now(); let s, shots = 0;
    while (performance.now() - t0 < 150000) {
      s = window.__mood.read(); if (s.phase !== 'play') break;
      const foes = s.foes.filter((e) => e.hp > 0).sort((a, b) => Math.hypot(a.x - s.x, a.y - s.y) - Math.hypot(b.x - s.x, b.y - s.y)), e = foes.find((q) => q.seen) || foes[0];
      if (e) {
        let a = Math.atan2(e.y - s.y, e.x - s.x) - s.angle; a = Math.atan2(Math.sin(a), Math.cos(a)); const dist = Math.hypot(e.x - s.x, e.y - s.y);
        set('ArrowRight', a > 0.05); set('ArrowLeft', a < -0.05); set('Space', Math.abs(a) < 0.12 && !!e.seen); if (held.Space) shots++;
        set('ArrowUp', Math.abs(a) < 0.5 && (!e.seen || dist > 5)); set('ArrowDown', !!e.seen && dist < 2.5);
      }
      await new Promise((r) => setTimeout(r, 16));
    }
    ['ArrowRight', 'ArrowLeft', 'ArrowUp', 'ArrowDown', 'Space'].forEach((c) => set(c, false));
    return { phase: s.phase, seconds: +((performance.now() - t0) / 1000).toFixed(1), hp: s.hp, foes: s.foes.length };
  });
  check(won.phase === 'win', 'automated player wins the mooD room', JSON.stringify(won));
  if (full) {
    await begin(); await pg.waitForFunction(() => window.__mood.read().phase !== 'play', null, { timeout: 180000 }).catch(() => {});
    check((await state()).phase === 'lose', 'standing still loses');
  }
  const perf = await pg.evaluate(() => window.__mood.cpu());
  console.log(`INFO  mooD ${perf.fps} fps, ${perf.mips} MIPS used, ${perf.perFrame} instructions per frame`);
  check(errors.length === 0, 'no console errors', errors.slice(0, 5).join(' | ').slice(0, 1500));
  await b.close();
}
const plan = [['chromium', 'desktop'], ['chromium', 'phone'], ['firefox', 'desktop'], ['webkit', 'desktop'], ['webkit', 'phone']];
for (const [b, m] of plan) if (!only || only === b || only === `${b}-${m}`) try { await run(b, m); } catch (e) { check(false, `${b} ${m} run finished`, String(e.message).slice(0, 600)); }
await srv.close();
console.log(`\n${n - failed} of ${n} checks passed${only ? ' (partial run, does not count)' : ''}`);
process.exit(failed || only ? 1 : 0);
