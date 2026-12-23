import * as THREE from 'three';
import man from './manifest.json';
import { loadParts, joinGeometry, MoverTable } from './assembly.js';
import { surface, shared, studio } from './surface.js';
import { Journey, ORDER, FOV } from './journey.js';
import { ROUNDS } from './content.js';
import { Station2 } from './station2.js';
import { stationPixels, partPositions, openedFrame } from './probe.js';

const isClear = (m) => man.materials[m].alpha < 1;

const partEntry = (parts, sid, p, table) => { const mesh = parts.get(`${sid}/${p.name}`); if (!mesh) throw new Error(`missing part ${sid}/${p.name}`); return { mesh, mat: p.mat, mover: table.index(p.mover) }; };
const joined = (name, list, table, light, clear, lit = true) => {
  if (!list.length) return null;
  const m = new THREE.Mesh(joinGeometry(list, man.materials), surface({ light, movers: table, transparent: clear, lit }));
  m.name = name; m.renderOrder = clear ? 2 : 0; return m;
};
const boxesOf = (parts, sid, list) => {
  const out = {};
  for (const p of list) if (p.mover) { const mesh = parts.get(`${sid}/${p.name}`); mesh.geometry.computeBoundingBox(); (out[p.mover] ||= new THREE.Box3()).union(mesh.geometry.boundingBox.clone().applyMatrix4(mesh.matrixWorld)); }
  return out;
};
export { partEntry, joined, boxesOf, isClear };

export class Scene {
  constructor(canvas, page) { this.canvas = canvas; this.page = page; this.p = 0; this.target = 0; this.frames = []; this.ready = false; this.man = man; }

  async start() {
    const small = Math.min(innerWidth, innerHeight) < 600;
    this.renderer = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: true, powerPreference: 'high-performance' });
    const r = this.renderer;
    r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.0; r.info.autoReset = false;
    this.scene = new THREE.Scene(); this.scene.background = new THREE.Color('#dfe3e4');
    this.scene.environment = studio(r); this.scene.environmentIntensity = 0.9;
    this.camera = new THREE.PerspectiveCamera(FOV, 1, 0.1, 80);
    this.journey = new Journey(man);
    const sfx = this.sfx = small ? '_s' : '';
    const [parts, hl, fl] = await Promise.all([loadParts('models/hall.glb'), this.light(`models/hall_light${sfx}.webp`), this.light(`models/floor_light${sfx}.webp`)]);
    this.build(parts, hl, fl);
    this.station2 = new Station2(this);
    this.resize();
    addEventListener('resize', () => this.resize());
    addEventListener('scroll', () => this.read(), { passive: true });
    document.fonts?.ready.then(() => this.resize());
    this.ready = true; this.page.load.classList.add('done');
    this.read(); this.p = this.target; this.dirty = true;
    requestAnimationFrame((t) => this.tick(t));
  }

  async light(url) {
    const t = await new THREE.TextureLoader().loadAsync(url);
    t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; return t;
  }

  build(parts, hallLight, floorLight) {
    const g = new THREE.Group(); this.scene.add(g); this.stationMesh = {}; this.tables = {}; this.partCount = {};
    const entry = (sid, p, table) => partEntry(parts, sid, p, table);
    const add = (...a) => { const m = joined(...a); if (m) g.add(m); return m; };
    for (const s of man.stations) {
      const t = this.tables[s.id] = new MoverTable(s.movers);
      const solid = s.parts.filter((p) => !isClear(p.mat)).map((p) => entry(s.id, p, t)), clear = s.parts.filter((p) => isClear(p.mat)).map((p) => entry(s.id, p, t));
      this.partCount[s.id] = solid.length + clear.length;
      this.stationMesh[s.id] = [add(s.id, solid, t, hallLight, false), add(s.id + '_clear', clear, t, hallLight, true)].filter(Boolean);
      for (const m of this.stationMesh[s.id]) { m.geometry.computeBoundingSphere(); m.geometry.boundingSphere.radius += 1.2; }
      // boxes of the moving parts, for framing and for the checks
      s.moverBoxes = boxesOf(parts, s.id, s.parts);
    }
    const none = new MoverTable({}), b = man.building.parts;
    add('hall', b.filter((p) => !isClear(p.mat)).map((p) => entry('hall', p, none)), none, floorLight, false);
    add('hall_clear', b.filter((p) => isClear(p.mat)).map((p) => entry('hall', p, none)), none, floorLight, true);
    this.tables.item = new MoverTable(man.traveller.movers);
    const item = add('item', man.traveller.parts.map((p) => entry('item', p, this.tables.item)), this.tables.item, hallLight, false, false); item.frustumCulled = false;
    parts.forEach((m) => m.geometry.dispose());
    // soft contact shadow of the whole plinth on the page background
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(26, 18), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { half_: { value: new THREE.Vector2(man.hall[0] / 2, man.hall[1] / 2) } },
      vertexShader: 'varying vec2 q; void main(){ q=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: 'varying vec2 q; uniform vec2 half_; void main(){ vec2 d=abs(q-vec2(.35,-.25))-half_; float o=length(max(d,0.)); float a=.22*exp(-o*1.9)*smoothstep(3.2,.4,o); gl_FragColor=vec4(.10,.13,.15,a); }' }));
    sh.rotation.x = -Math.PI / 2; sh.position.set(man.hall[0] / 2, -0.17, man.hall[1] / 2); sh.renderOrder = -1; g.add(sh);
  }

  resize() {
    const w = innerWidth, h = this.canvas.parentElement.clientHeight, phone = w < 760;
    this.renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h; this.camera.updateProjectionMatrix();
    // the tallest card decides the free area, so the picture does not jump between stations
    let top = h, right = 0;
    for (const [id, c] of Object.entries(this.page.cards)) if (c && id !== 'end') { top = Math.min(top, h - c.offsetHeight); right = Math.max(right, c.offsetLeft + c.offsetWidth); }
    this.size = [w, h];
    const h1 = document.querySelector('.hero h1'), lead = document.querySelector('.hero .lead');
    this.journey.layout(w, h, { top, right }, { top: h1.offsetTop + h1.offsetHeight, bottom: lead.offsetTop });
    this.read(); this.dirty = true;
  }

  read() { // scroll position -> section number + fraction
    const y = scrollY + 0.5, s = this.page.sections, base = s[0].offsetParent ? document.getElementById('journey').offsetTop : 0;
    let i = s.length - 1;
    while (i > 0 && y < s[i].offsetTop + base) i--;
    const last = i === s.length - 1, hgt = s[i].offsetHeight - (last ? innerHeight : 0);
    this.target = i + Math.min(last ? 1 : 0.999999, Math.max(0, (y - base - s[i].offsetTop) / hgt));
    if (scrollY <= 0) this.target = 0;
  }
  scrollFor(p) { const s = this.page.sections, i = Math.min(s.length - 1, Math.floor(p)); return s[i].offsetTop + (p - i) * (s[i].offsetHeight - (i === s.length - 1 ? innerHeight : 0)); }
  get settled() { this.read(); return this.ready && !this.dirty && Math.abs(this.p - this.target) < 1e-4 && !this.station2.busy; }

  tick(now) {
    requestAnimationFrame((t) => this.tick(t));
    const dt = Math.min(0.1, (now - (this.last || now)) / 1000); this.last = now;
    const d = this.target - this.p;
    if (Math.abs(d) > 1e-4) { this.p += this.instant || Math.abs(d) > 2.5 || matchMedia('(prefers-reduced-motion: reduce)').matches ? d : d * (1 - Math.exp(-dt * 9)); this.dirty = true; }
    else if (this.p !== this.target) { this.p = this.target; this.dirty = true; }
    const visible = scrollY < document.getElementById('mood').offsetTop;
    if (visible !== this.shown) { this.shown = visible; this.renderer.domElement.style.visibility = visible ? '' : 'hidden'; }
    if (this.dirty && visible) { this.dirty = false; this.render(); this.frames.push(now); if (this.frames.length > 240) this.frames.shift(); }
  }

  apply(st) {
    for (const s of man.stations) this.tables[s.id].open(st.open[s.id] || 0);
    const T = this.tables.item, zero = new THREE.Matrix4().makeScale(0, 0, 0);
    T.names.forEach((n, i) => { if (i) T.mats[i].copy(zero); });
    if (st.shuttle) T.mats[T.index('shuttle')].makeTranslation(st.shuttle);
    const it = st.item;
    if (it.kind !== 'none' && it.scale > 0) T.mats[T.index(it.kind)].compose(it.pos, it.quat, new THREE.Vector3(it.scale, it.scale, it.scale));
    T.upload();
    shared.uFilm.value.set(st.film[0]); shared.uPattern.value = st.film[1];
  }

  render() {
    const st = this.state = this.journey.at(this.p), c = this.camera, { pos, az, el } = st.pose, r = this.renderer;
    this.apply(st);
    this.station2.update(this.p, st);
    c.position.copy(pos); c.rotation.set(-THREE.MathUtils.degToRad(el), THREE.MathUtils.degToRad(az), 0, 'YXZ'); c.updateMatrixWorld();
    r.info.reset(); r.render(this.scene, c);
    this.stats = { triangles: r.info.render.triangles, calls: r.info.render.calls, geometries: r.info.memory.geometries, textures: r.info.memory.textures };
    this.overlay(st);
  }

  // measurements for tools/accept.mjs
  stationPixels() { return stationPixels(this); }
  partPositions() { return partPositions(this); }
  openedFrame(id) { return openedFrame(this, id); }

  overlay(st) {
    const P = this.page, [w, h] = this.size;
    for (const id of P.ids) if (P.cards[id]) { const o = id === 'end' ? st.end || 0 : st.id === id ? st.card : 0; const s = P.cards[id].style; s.opacity = o; s.visibility = o > 0.01 ? 'visible' : 'hidden'; }
    P.hero.style.opacity = st.hero ?? 0; P.hero.style.visibility = (st.hero ?? 0) > 0.01 ? 'visible' : 'hidden';
    const show = Math.max(st.id === 'hero' ? 1 - Math.min(1, Math.max(0, (st.t - 0.36) / 0.12)) : 0, st.end || 0), v = new THREE.Vector3();
    man.stations.forEach((s, i) => {
      const e = P.tags[i], front = s.placement[2] === 180;
      e.style.opacity = show; e.style.visibility = show > 0.01 ? 'visible' : 'hidden';
      if (show <= 0.01) return;
      if (this.journey.phone) v.set((s.min[0] + s.max[0]) / 2, 0, front ? man.hall[1] - 0.42 : 0.42); else v.set((s.min[0] + s.max[0]) / 2, front ? 0.1 : Math.min(s.max[1], 3), front ? s.max[2] + 0.45 : s.min[2]);
      v.project(this.camera);
      e.style.transform = `translate(${((v.x + 1) / 2) * w}px, ${((1 - v.y) / 2) * h}px) translate(-50%, ${front || this.journey.phone ? '-50%' : '-100%'})`;
    });
    if (st.shuttle) { const k = P.mapScale; P.dot.setAttribute('cx', st.shuttle.x * k); P.dot.setAttribute('cy', 6 + (26 * (st.shuttle.z - man.rail.back)) / (man.rail.front - man.rail.back)); }
    if (st.round) P.round.textContent = `${st.round} of ${ROUNDS}`;
  }
}
