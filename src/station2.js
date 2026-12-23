// The detailed crystal puller. Loaded only when the journey is near station 2, freed afterwards.
import * as THREE from 'three';
import info from './station2.json';
import { loadParts, MoverTable, smooth } from './assembly.js';
import { partEntry, joined, boxesOf, isClear } from './scene.js';
import { shared } from './surface.js';

const NEAR = [1.45, 3.35]; // section numbers between which the detail may live
export const FRAME = ['door_l', 'door_r', 'crystal', 'crucible'];

export class Station2 {
  constructor(scene) { this.scene = scene; this.state = 'empty'; this.job = 0; this.frame = FRAME; this.info = info; }
  get busy() { return this.state === 'loading'; }

  update(p, st) {
    const near = p > NEAR[0] && p < NEAR[1];
    if (near && this.state === 'empty') this.load();
    if (!near && this.state !== 'empty') this.free();
    for (const m of this.scene.stationMesh.s02) m.visible = this.state !== 'ready';
    if (this.state === 'ready') this.pose(st);
  }

  async load() {
    const job = ++this.job, s = this.scene; this.state = 'loading';
    try {
      const [parts, light] = await Promise.all([loadParts('models/station2.glb'), s.light(`models/station2_light${s.sfx}.webp`)]);
      if (job !== this.job) { parts.forEach((m) => m.geometry.dispose()); light.dispose(); return; }
      const t = this.table = new MoverTable(info.movers), pick = (clear) => info.parts.filter((q) => isClear(q.mat) === clear).map((q) => partEntry(parts, 's02', q, t));
      this.light = light; this.partCount = info.parts.length;
      this.boxes = info.moverBoxes = boxesOf(parts, 's02', info.parts);
      this.meshes = [joined('station2', pick(false), t, light, false), joined('station2_clear', pick(true), t, light, true)];
      parts.forEach((m) => m.geometry.dispose());
      for (const m of this.meshes) { m.frustumCulled = false; s.scene.add(m); }
      s.journey.setDetail({ ...info, moverBoxes: this.boxes, frame: FRAME });
      this.state = 'ready';
    } catch (e) { if (job !== this.job) return; this.state = 'failed'; console.warn('station 2 detail not loaded', e.message); }
    s.dirty = true;
  }

  // growth: the crystal rises, the crucible follows so that the melt surface stays where it is
  pose(st) {
    const t = this.table, g = info.growth, on = st.id === 's02', grow = on ? st.grow : 0, lift = on ? st.lift : 0, [cx, cz] = [info.points.melt[0], info.points.melt[2]];
    t.open(on ? st.open.s02 : 0);
    const up = grow * g.grown + lift * 0.98, rise = g.rise * grow * (1 - lift);
    const set = (n, y, turn = 0, k = 1) => { const m = t.mats[t.index(n)]; m.makeTranslation(cx, y, cz).multiply(new THREE.Matrix4().makeRotationY(turn)).multiply(new THREE.Matrix4().makeScale(k, k, k)).multiply(new THREE.Matrix4().makeTranslation(-cx, 0, -cz)); };
    set('crystal', up, grow * 14, on && st.gone ? 0 : 1); set('cable', up); set('crucible', rise); set('drive', rise, -grow * 9);
    t.upload();
    // radius at the melt line, for the bright rim
    const s = grow * g.grown * 1000, r = s < 60 ? 5 : s < 130 ? 5 + 70 * smooth((s - 60) / 70) : s < 550 ? 75 : 75 - 69 * smooth((s - 550) / 60);
    shared.uMelt.value = g.level; shared.uRing.value = lift > 0 ? 0 : r / 1000;
  }

  free() {
    this.job++; this.state = 'empty';
    if (this.meshes) { for (const m of this.meshes) { this.scene.scene.remove(m); m.geometry.dispose(); m.material.dispose(); } this.table.dispose(); this.light.image?.close?.(); this.light.dispose(); }
    this.meshes = this.table = this.light = this.boxes = null;
  }
}
