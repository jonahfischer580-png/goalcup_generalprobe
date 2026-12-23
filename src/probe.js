// Honest measurements used by the acceptance run. They read the live scene, not constants.
import * as THREE from 'three';
import { boxPoints } from './fit.js';

// visible pixels of each station: draws every station in its own flat colour and counts
export function stationPixels(sc) {
  const [w, h] = sc.size, r = sc.renderer, rt = new THREE.WebGLRenderTarget(w, h), buf = new Uint8Array(w * h * 4);
  const ids = sc.man.stations.map((s) => s.id), swapped = [], mats = [];
  const flat = (v) => { const m = new THREE.MeshBasicMaterial({ toneMapped: false, fog: false }); m.color.setRGB(v / 255, 0, 0, THREE.LinearSRGBColorSpace); mats.push(m); return m; };
  const hide = [];
  sc.scene.traverse((o) => {
    if (!o.isMesh) return;
    const i = ids.indexOf(o.name);
    if (o.name.endsWith('_clear') || (i < 0 && o.name !== 'hall')) { if (o.visible) { o.visible = false; hide.push(o); } return; }
    swapped.push([o, o.material]); o.material = flat(i < 0 ? 0 : (i + 1) * 20);
  });
  const bg = sc.scene.background; sc.scene.background = null;
  const count = () => {
    r.setRenderTarget(rt); r.setClearColor(0, 1); r.clear(); r.render(sc.scene, sc.camera); r.readRenderTargetPixels(rt, 0, 0, w, h, buf);
    const n = new Array(ids.length + 1).fill(0);
    for (let k = 0; k < buf.length; k += 4) n[Math.round(buf[k] / 20)]++;
    return n.slice(1);
  };
  const seen = count(), alone = ids.map((id, i) => {
    swapped.forEach(([o]) => { o.visible = o.name === id; });
    const c = count()[i]; swapped.forEach(([o]) => { o.visible = true; }); return c;
  });
  swapped.forEach(([o, m]) => { o.material = m; }); hide.forEach((o) => { o.visible = true; }); mats.forEach((m) => m.dispose());
  r.setRenderTarget(null); sc.scene.background = bg; rt.dispose(); sc.dirty = true;
  return ids.map((id, i) => ({ id, pixels: seen[i], share: alone[i] ? seen[i] / alone[i] : 0 }));
}

// world positions (mm) of the corners of every moving part, read back from the matrices the GPU gets
export function partPositions(sc) {
  const out = {}, m = new THREE.Matrix4();
  const put = (key, table, boxes) => table.names.forEach((n, i) => {
    if (!n || !boxes[n]) return;
    m.fromArray(table.data, i * 16);
    out[`${key}/${n}`] = boxPoints(boxes[n]).flatMap((p) => p.applyMatrix4(m).toArray().map((x) => x * 1000));
  });
  for (const s of sc.man.stations) put(s.id, sc.tables[s.id], s.moverBoxes);
  if (sc.station2.table) put('station2', sc.station2.table, sc.station2.boxes);
  return out;
}

// screen box (px) of the opened parts of a station as drawn right now, and the free area
export function openedFrame(sc, id) {
  const detail = id === 's02' && sc.station2.table, table = detail ? sc.station2.table : sc.tables[id];
  const boxes = detail ? sc.station2.boxes : sc.man.stations.find((s) => s.id === id).moverBoxes, [w, h] = sc.size, m = new THREE.Matrix4();
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, moved = 0;
  for (const [n, b] of Object.entries(boxes)) {
    if (detail && !sc.station2.frame.includes(n)) continue; // the cable and the drive below the table move but do not open
    const k = table.index(n); m.fromArray(table.data, k * 16);
    const pts = boxPoints(b).map((p) => { const q = p.clone().applyMatrix4(m); moved = Math.max(moved, q.distanceTo(p) * 1000); return q.project(sc.camera); });
    for (const p of pts) { const x = (p.x + 1) / 2 * w, y = (1 - p.y) / 2 * h; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  }
  const c = document.querySelector(`#${id} .card`).getBoundingClientRect(), bar = document.getElementById('bar').getBoundingClientRect();
  return { box: [x0, y0, x1, y1].map(Math.round), card: [c.left, c.top, c.right, c.bottom].map(Math.round), bar: Math.round(bar.bottom), screen: [w, h], moved: Math.round(moved) };
}
