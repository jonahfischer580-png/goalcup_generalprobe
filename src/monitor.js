// The monitor below the hall: feeds buttons and time to the emulated processor and shows the picture it leaves in memory.
import { CPU, compile } from './cpu.js';

const W = 320, H = 200, BITS = { ArrowUp: 1, KeyW: 1, ArrowDown: 2, KeyS: 2, ArrowLeft: 4, ArrowRight: 8, Space: 16, ControlLeft: 16, Enter: 32, NumpadEnter: 32, KeyA: 64, KeyD: 128 };
const PAD = { up: 1, down: 2, left: 4, right: 8, fire: 16 }, PHASE = ['title', 'play', 'win', 'lose'];
const FULL = { perFrame: 2.2, fps: 35 }; // estimate for a full level, reasons in REPORT.md

export function buildMonitor(root) {
  root.innerHTML = `<div class="room">
    <div class="say"><h2>And does it run?</h2>
      <p>This is mooD, a small shooter made for this page. It runs on a chip that exists only as a simulation: a RISC-V processor that works through the game’s machine code one instruction at a time.</p></div>
    <div class="play"><div class="desk" id="play"><div class="monitor">
      <div class="glass"><canvas id="screen" width="${W}" height="${H}" tabindex="0" aria-label="mooD, a one-room shooter. Press Enter to start."></canvas></div>
      <div class="chin"><b>mooD</b><i></i></div></div><div class="neck"></div><div class="foot"></div></div>
    <div id="pad" aria-label="Game controls">
      <div class="cross"><button data-k="up" aria-label="Forward"></button><button data-k="left" aria-label="Turn left"></button><button data-k="right" aria-label="Turn right"></button><button data-k="down" aria-label="Back"></button></div>
      <button data-k="fire">Fire</button></div></div>
    <p class="keys"><kbd>Enter</kbd> start <kbd>↑</kbd><kbd>↓</kbd><kbd>←</kbd><kbd>→</kbd> move and turn <kbd>A</kbd><kbd>D</kbd> sidestep <kbd>Space</kbd> fire <kbd>Esc</kbd> let go of the keys</p>
    <dl class="facts">
      <div><dt>Processor</dt><dd>RISC-V, 32 bit</dd><dd class="sub">512 KB of memory, no operating system</dd></div>
      <div><dt>Right now</dt><dd><span id="fps">0</span> pictures per second</dd><dd class="sub"><span id="mips">0</span> million instructions per second</dd></div>
      <div><dt>A full level would need</dt><dd>about ${Math.round(FULL.perFrame * FULL.fps / 10) * 10} million per second</dd><dd class="sub">at ${FULL.fps} pictures, with some 2 MB of memory (estimate)</dd></div>
    </dl></div>`;
  const $ = (id) => document.getElementById(id), canvas = $('screen'), ctx = canvas.getContext('2d', { alpha: false }), img = ctx.createImageData(W, H), px = new Uint32Array(img.data.buffer);
  let cpu, h, visible = false, halted = false, free = false, held = 0, latch = 0, latchAge = 0, clock = 0, last = 0, size = 0, raf = 0, busy = 0;
  const touch = new Map(), log = []; // [time, instructions] of the last pictures
  const phase = () => PHASE[h[h[5] >> 2]];

  const show = () => { const pal = h[4] >> 2, s = h[3], u = cpu.u8, w = cpu.i32; for (let i = 0; i < W * H; i++) px[i] = w[pal + u[s + i]]; ctx.putImageData(img, 0, 0); };
  const rate = () => { if (log.length < 2) return { fps: 0, mips: 0 }; const [a, b] = [log[0], log.at(-1)], t = (b[0] - a[0]) / 1000; return { fps: +((log.length - 1) / t).toFixed(1), mips: +((b[1] - a[1]) / t / 1e6).toFixed(1) }; };
  let shown = 0;
  const tick = (now) => {
    raf = visible && !document.hidden ? requestAnimationFrame(tick) : 0;
    if (halted || cpu.trap) return;
    if (now - last < 15) return; // screens faster than 60 Hz
    clock += Math.min(now - last, 120); last = now; cpu.time = clock | 0;
    let k = held | latch; for (const b of touch.values()) k |= b; cpu.keys = k;
    if (latch && ++latchAge > 3) latch = 0;
    const t0 = performance.now(); let done = false;
    while (!(done = cpu.run(200000)) && !cpu.trap && performance.now() - t0 < 40);
    busy += performance.now() - t0;
    if (cpu.trap) { console.error('mooD stopped: ' + cpu.trap); return; }
    if (done) { show(); api.ready = true; log.push([now, cpu.count]); while (log.length > 90) log.shift(); }
    if (now - shown > 500) { shown = now; const r = rate(); $('fps').textContent = Math.round(r.fps); $('mips').textContent = Math.round(r.mips); }
  };
  const wake = () => { if (cpu && visible && !raf && !document.hidden) { last = performance.now(); log.length = 0; raf = requestAnimationFrame(tick); } };
  const press = (b) => { latch |= b; latchAge = 0; };

  // keys belong to the game only while it is on screen; Escape gives them back to the page
  const onKey = (e, down) => {
    const b = BITS[e.code]; if (!cpu) return;
    if (!down) { if (b) held &= ~b; return; }
    if (e.code === 'Escape') { free = true; held = 0; canvas.blur(); return; }
    if (!b || !visible || e.metaKey || e.altKey || (e.ctrlKey && e.code !== 'ControlLeft')) return;
    const on = document.activeElement, elsewhere = on && on !== document.body && on !== canvas;
    if (elsewhere && (b === 32 || b === 16)) return;
    if (b === 32) free = false;
    if (free || (phase() !== 'play' && b !== 32 && on !== canvas)) return;
    e.preventDefault(); held |= b; press(b);
  };
  addEventListener('keydown', (e) => onKey(e, true)); addEventListener('keyup', (e) => onKey(e, false));
  addEventListener('blur', () => { held = 0; touch.clear(); }); document.addEventListener('visibilitychange', wake);
  const drop = (e) => { touch.delete(e.pointerId); for (const b of root.querySelectorAll(`[data-p="${e.pointerId}"]`)) delete b.dataset.p; };
  addEventListener('pointerup', drop); addEventListener('pointercancel', drop);
  $('pad').addEventListener('pointerdown', (e) => { const b = e.target.closest('[data-k]'); if (!b) return; e.preventDefault(); b.dataset.p = e.pointerId; const bit = PAD[b.dataset.k]; touch.set(e.pointerId, bit); press(bit); });
  $('pad').addEventListener('contextmenu', (e) => e.preventDefault());
  $('pad').addEventListener('click', (e) => { const b = e.target.closest('[data-k]'); if (b && e.detail === 0) press(PAD[b.dataset.k]); }); // keyboard on the buttons
  canvas.addEventListener('pointerdown', (e) => { if (!cpu) return; free = false; if (phase() === 'play') { if (e.pointerType === 'mouse') { touch.set(e.pointerId, 16); press(16); } } else press(32); });

  new IntersectionObserver(([e]) => { visible = e.intersectionRatio > 0.35; if (!visible) held = 0; wake(); }, { threshold: [0, 0.35, 0.7] }).observe(canvas);

  const api = { ready: false, focus: () => { free = false; canvas.focus({ preventScroll: true }); }, halt: (v) => { halted = v; last = performance.now(); log.length = 0; },
    read() { const s = h[5] >> 2, F = 65536, n = 8; return { phase: phase(), x: h[s + 1] / F, y: h[s + 2] / F, angle: h[s + 3] / 1024 * 2 * Math.PI, hp: h[s + 4], left: h[s + 5], foes: Array.from({ length: n }, (_, i) => { const f = s + 6 + i * 8; return { x: h[f] / F, y: h[f + 1] / F, hp: h[f + 2], seen: !!h[f + 3] }; }) }; },
    cpu: () => ({ instructions: cpu.count, frames: cpu.frames, binary: size, ...rate(), limit: busy ? Math.round(cpu.count / busy / 1000) : 0, perFrame: log.length > 1 ? Math.round((log.at(-1)[1] - log[0][1]) / (log.length - 1)) : 0 }) };
  window.__mood = api; // used by tools/accept.mjs, reads the emulated memory only

  // fetched when the visitor comes near
  const near = new IntersectionObserver(async ([e]) => {
    if (!e.isIntersecting) return; near.disconnect();
    try {
const [chip, game] = await Promise.all(['cpu.wasm', 'mood.bin'].map(async (f) => { const r = await fetch('game/' + f); if (!r.ok) throw new Error(r.status); return new Uint8Array(await r.arrayBuffer()); }));
      size = game.length; cpu = new CPU(await compile(chip), game); h = cpu.i32; wake();
    } catch (err) { console.warn('game not loaded', err.message); ctx.fillStyle = '#fff'; ctx.font = '12px sans-serif'; ctx.fillText('The game could not be loaded.', 80, 100); }
  }, { rootMargin: '150% 0px' });
  near.observe(root);
  return api;
}
