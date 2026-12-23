// Everything on screen is a pure function of the scroll position, so scrolling back reverses it exactly.
import { FILM, ROUNDS, ORDER, HEIGHT } from './content.js';
import * as THREE from 'three';
import { fit, boxPoints, eye } from './fit.js';
import { MoverTable, smooth } from './assembly.js';

const V = (a) => new THREE.Vector3(...a), lerp = THREE.MathUtils.lerp, span = (t, a, b) => smooth((t - a) / (b - a));
export const FOV = 28;

// viewing angles: [azimuth, elevation] desktop / phone. Front-row machines are seen from the aisle side (azimuth near 180).
const VIEW = {
  s01: [-14, 24], s02: [24, 14], s03: [-20, 27], s04: [20, 22], s05: [-16, 28], s06: [14, 33],
  s07: [164, 34], s08: [134, 40], s09: [162, 34], s10: [150, 36],
};
// what the wafer does inside each station: points visited, and the shape in which it leaves
const WORK = {
  s01: { stops: ['work'], from: 'sand', to: 'chunks' }, s02: { stops: ['work'], from: 'chunks', to: 'crystal' },
  s03: { stops: ['work', 'polish'], from: 'crystal', to: 'wafer' }, s04: { stops: ['work'], tilt: 1, inside: [-0.62, 0, 0] },
  s05: { stops: ['work'], spin: 6 }, s06: { stops: ['work'] }, s07: { stops: ['develop', 'work'] }, s08: { stops: ['work', 'anneal'], tilt: -1 },
  s09: { stops: ['work', 'polish'] }, s10: { stops: ['probe', 'work', 'bond', 'press'], from: 'wafer', to: 'chip' },
};
export { ORDER };
// a camera move starts late in one section and ends early in the next
const LEAVE = { hero: 0.38 }, ARRIVE = { loop: 0.14, end: 0.5 }, leave = (id) => LEAVE[id] ?? 0.84, arrive = (id) => ARRIVE[id] ?? 0.10;

export class Journey {
  constructor(man) {
    this.man = man; this.st = Object.fromEntries(man.stations.map((s) => [s.id, s]));
    const r = man.rail, y = r.y + 0.14, b = r.back, f = r.front, R = r.right, L = r.left;
    const P = (x, z) => new THREE.Vector3(x, y, z);
    const round = (pts, rad) => { // polyline with rounded corners
      const c = new THREE.CurvePath();
      let cur = pts[0];
      for (let i = 1; i < pts.length - 1; i++) {
        const d1 = pts[i - 1].clone().sub(pts[i]).normalize(), d2 = pts[i + 1].clone().sub(pts[i]).normalize();
        const p1 = pts[i].clone().addScaledVector(d1, rad), p2 = pts[i].clone().addScaledVector(d2, rad);
        c.add(new THREE.LineCurve3(cur, p1)); c.add(new THREE.QuadraticBezierCurve3(p1, pts[i], p2)); cur = p2;
      }
      c.add(new THREE.LineCurve3(cur, pts[pts.length - 1])); return c;
    };
    this.main = round([P(1, b), P(R, b), P(R, f), P(1, f)], 0.42);
    this.loop = round([P(9.95, b), P(R, b), P(R, f), P(L, f), P(L, b), P(9.95, b)], 0.25);
    this.main.arcLengthDivisions = this.loop.arcLengthDivisions = 400;
    this.dock = {};
    for (const s of man.stations) this.dock[s.id] = this.nearest(this.main, new THREE.Vector3(s.points.dock[0], y, s.points.dock[2] > 4.4 ? f : b));
    this.dockLoop = { s04: 0, s09: this.nearest(this.loop, P(this.st.s09.points.dock[0], f)) };
  }
  nearest(c, p) { let best = 0, bd = 1e9; for (let i = 0; i <= 2000; i++) { const d = c.getPointAt(i / 2000).distanceTo(p); if (d < bd) { bd = d; best = i / 2000; } } return best; }

  // bounding box of the parts that open, over the whole motion, plus the working points
  openBox(sid, manOver) {
    const s = manOver || this.st[sid], box = new THREE.Box3();
    for (const p of s.points ? Object.entries(s.points) : []) if (p[0] !== 'dock' && p[0] !== 'exit') box.expandByPoint(V(p[1]).addScalar(0.16)).expandByPoint(V(p[1]).addScalar(-0.16));
    for (const [n, b] of Object.entries(s.moverBoxes || {})) if (!s.frame || s.frame.includes(n)) for (const o of [0, 0.5, 1]) {
      const m = MoverTable.matrix(s.movers[n], o);
      for (const c of boxPoints(b)) box.expandByPoint(c.applyMatrix4(m));
    }
    return box;
  }

  layout(w, h, cardRect, hero) {
    const phone = w <= h, short = !phone && h <= 520; this.phone = phone; this.short = short; this.aspect = w / h; // the same rules as in style.css
    const hdr = 1 - 2 * (document.getElementById('bar').offsetHeight / h);
    this.safe = phone ? { x0: -0.92, x1: 0.92, y0: 1 - 2 * (cardRect.top - 10) / h, y1: hdr } : { x0: -1 + 2 * (cardRect.right + 24) / w, x1: 0.95, y0: -0.90, y1: hdr };
    const full = phone ? { x0: -0.93, x1: 0.93, y0: 1 - 2 * (hero.bottom - 12) / h, y1: 1 - 2 * (hero.top + 44) / h } : short ? { x0: -1 + 420 / w, x1: 0.96, y0: -0.92, y1: hdr - 40 / h } : { x0: -0.95, x1: 0.95, y0: -0.88, y1: 1 - 2 * (hero.top + 34) / h };
    const hall = new THREE.Box3(V([0, 0, 0]), V([this.man.hall[0], 2.3, this.man.hall[1]])), hp = boxPoints(hall);
    this.pose = { hero: fit(hp, phone ? 90 : 0, phone ? 60 : 50, full, FOV, this.aspect) };
    this.pose.end = fit(hp, phone ? 90 : 0, phone ? 62 : 52, this.safe, FOV, this.aspect);
    this.closeup = {};
    for (const s of this.man.stations) {
      const [az, el0] = VIEW[s.id], el = phone ? el0 + 6 : el0;
      const box = new THREE.Box3(V(s.min), V(s.max));
      this.pose[s.id] = fit(boxPoints(box), az, el, this.safe, FOV, this.aspect);
      const ob = this.openBox(s.id);
      this.closeup[s.id] = fit(boxPoints(ob), az * 1 + (s.id === 's02' ? -14 : 0), el, this.safe, FOV, this.aspect);
    }
    if (this.detail) this.setDetail(this.detail);
    const lb = new THREE.Box3(V([8.6, 0.6, 3.1]), V([15.0, 1.4, 5.7]));
    this.pose.loop = fit(boxPoints(lb), phone ? 90 : 0, phone ? 66 : 58, this.safe, FOV, this.aspect);
  }
  setDetail(d) { // the opened puller is framed from its real parts
    this.detail = d; if (!this.pose) return;
    const [az, el] = VIEW.s02;
    this.closeup.s02 = fit(boxPoints(this.openBox('s02', d)), az - 24, this.phone ? el + 4 : el, this.safe, FOV, this.aspect);
  }

  blend(a, b, k, lift = 0) {
    const bump = lift * Math.sin(Math.PI * k), v = { az: lerp(a.az, b.az, k), el: lerp(a.el, b.el, k) + 8 * bump, dist: Math.exp(lerp(Math.log(a.dist), Math.log(b.dist), k)) * (1 + 0.18 * bump), target: a.target.clone().lerp(b.target, k) };
    v.pos = eye(v); return v;
  }

  // camera between section i and the next; x: 1 at the border, below in this section, above in the next
  move(i, x) {
    const a = ORDER[i], b = ORDER[i + 1], A = this.pose[a], B = this.pose[b], r = HEIGHT[b] / HEIGHT[a];
    const lift = a === 'hero' || a === 's09' || a === 'loop' ? 0 : b === 'end' ? 0.6 : Math.abs(B.az - A.az) > 60 ? 1 : 0.25;
    return this.blend(A, B, span(x > 1 ? 1 + (x - 1) * r : x, leave(a), 1 + arrive(b) * r), lift);
  }

  // p: section number + fraction
  at(p) {
    const n = ORDER.length, i = Math.min(n - 1, Math.max(0, Math.floor(p))), t = Math.min(1, Math.max(0, p - i)), id = ORDER[i], next = ORDER[i + 1];
    const out = { id, t, open: {}, item: { kind: 'none', pos: new THREE.Vector3(), quat: new THREE.Quaternion(), scale: 1 }, shuttle: null, film: ['#a9b4c4', 0], round: 0, card: 0, mask: 0 };
    const go = span(t, 0.84, 1);
    if (id === 'hero') {
      out.pose = this.pose.hero; out.hero = 1 - span(t, 0.12, 0.36);
      out.shuttle = this.main.getPointAt(this.dock.s01); Object.assign(out.item, { kind: 'sand', pos: out.shuttle.clone() });
    } else if (id === 'end') {
      out.pose = this.pose.end; out.end = span(t, 0.45, 0.65);
      const u = lerp(this.dock.s10, 1, 0.55);
      out.shuttle = this.main.getPointAt(u); Object.assign(out.item, { kind: 'chip', pos: out.shuttle.clone() }); out.film = FILM.s10;
    } else if (id === 'loop') {
      const q = span(t, 0.84, 1);
      out.pose = this.pose.loop;
      // 10 more rounds: from station 9 through the link back to 4 and around
      const x = smooth((t - 0.14) / 0.68), laps = ROUNDS - 1, u0 = this.dockLoop.s09, u = u0 + x * laps;
      const pos = this.loop.getPointAt(((u % 1) + 1) % 1);
      out.shuttle = q > 0 ? this.main.getPointAt(lerp(this.dock.s09, this.dock.s10, q)) : pos;
      if (q > 0 && q < 1) out.shuttle.lerp(pos, 1 - Math.min(1, q * 12));
      Object.assign(out.item, { kind: 'wafer', pos: out.shuttle.clone() });
      out.round = Math.min(ROUNDS, 1 + Math.floor(x * laps + 1e-6)); out.card = Math.min(span(t, 0.08, 0.16), 1 - span(t, 0.82, 0.88));
      const cyc = ['s04', 's05', 's06', 's07', 's08', 's09'], fi = ((u % 1) + 1) % 1; out.film = [this.mix(cyc, fi), 1];
    } else {
      const w = WORK[id], s = this.st[id];
      const o = id === 's02' ? Math.min(span(t, 0.16, 0.34), 1 - span(t, 0.68, 0.84)) : Math.min(span(t, 0.14, 0.31), 1 - span(t, 0.71, 0.85));
      if (id === 's02') { out.grow = span(t, 0.41, 0.62); out.lift = span(t, 0.625, 0.69); out.gone = t > 0.72; }
      out.open[id] = o;
      const near = id === 's02' ? Math.min(span(t, 0.10, 0.30), 1 - span(t, 0.70, 0.84)) : Math.min(span(t, 0.10, 0.30), 1 - span(t, 0.71, 0.84));
      const A = this.pose[id], B = this.closeup[id];
      out.pose = this.blend(A, B, near);
      out.card = Math.min(span(t, 0.01, 0.10), 1 - span(t, 0.80, 0.88));
      const dockP = this.main.getPointAt(this.dock[id]);
      const nextDock = next === 'loop' ? this.dock.s09 : next === 'end' ? lerp(this.dock.s10, 1, 0.55) : this.dock[next];
      out.shuttle = go > 0 ? this.main.getPointAt(lerp(this.dock[id], nextDock, go)) : dockP.clone();
      const kindIn = w.from || 'wafer', kindOut = w.to || 'wafer', swap = !!w.to, stops = w.stops.map((k) => V(s.points[k]));
      const flat = new THREE.Quaternion(), up = w.tilt ? new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), (w.tilt * Math.PI) / 2) : flat;
      // t 0.30..0.37 in, 0.37..0.66 at work (shared by all stops), 0.66..0.72 out; the crystal puller has its own times
      const it = out.item, arc = (a, b, k, h) => a.clone().lerp(b, k).add(new THREE.Vector3(0, h * Math.sin(Math.PI * k), 0));
      const s2 = id === 's02', t0 = s2 ? 0.43 : 0.37, t1 = s2 ? 0.61 : 0.66, a = s2 ? span(t, 0.33, 0.43) : span(t, 0.29, 0.37), z = s2 ? span(t, 0.70, 0.81) : span(t, 0.66, 0.73);
      if (a < 1) { it.pos = arc(dockP, stops[0], a, 0.22); it.quat = flat.clone().slerp(up, a); it.kind = kindIn; if (swap && id !== 's10') it.scale = 1 - span(a, 0.8, 1); }
      else if (z > 0) {
        const last = s2 ? V(s.points.exit) : stops[stops.length - 1];
        it.pos = arc(last, dockP, z, 0.22); it.quat = (w.stops.length > 1 ? flat : up).clone().slerp(flat, z); it.kind = kindOut; if (swap && id !== 's10' && id !== 's03') it.scale = span(z, 0, 0.25);
      } else {
        const k = Math.min(1, Math.max(0, (t - t0) / (t1 - t0))), m = stops.length;
        if (m === 1) {
          it.pos = stops[0].clone(); it.quat = up.clone(); it.kind = kindIn;
          if (w.inside) it.pos.add(V(w.inside).multiplyScalar(Math.sin(Math.PI * k)));
          if (w.spin) it.quat.setFromAxisAngle(new THREE.Vector3(0, 1, 0), k * k * (3 - 2 * k) * w.spin * 2 * Math.PI);
          if (id === 's06') { const st = Math.floor(k * 9); it.pos.add(new THREE.Vector3(0, 0, 0)); out.mask = st; }
          if (swap) it.scale = 0;
        } else {
          const x = k * (m - 1) , j = Math.min(m - 2, Math.floor(x)), y = span(x - j, 0.38, 0.62);
          it.pos = arc(stops[j], stops[j + 1], y, 0.26); it.quat = (j === 0 ? up : flat).clone().slerp(flat, y);
          it.kind = swap ? (id === 's03' ? (y > 0.02 ? 'wafer' : 'none') : j + y > 1.5 ? 'chip' : 'wafer') : 'wafer';
        }
      }
      it.pos ||= dockP.clone();
      const fa = FILM[ORDER[i - 1]] || FILM.s03, fb = FILM[id] || FILM.s03, fk = span(t, 0.42, 0.62);
      out.film = ['#' + new THREE.Color(fa[0]).lerp(new THREE.Color(fb[0]), fk).getHexString(), lerp(fa[1], fb[1], fk)];
      if (go > 0) it.pos = out.shuttle.clone();
    }
    if (next && t > leave(id)) out.pose = this.move(i, t); else if (i && t < arrive(id)) out.pose = this.move(i - 1, 1 + t);
    out.pose.pos ||= eye(out.pose);
    return out;
  }
  mix(c, f) { const x = f * c.length, j = Math.floor(x); return '#' + new THREE.Color(FILM[c[j % c.length]][0]).lerp(new THREE.Color(FILM[c[(j + 1) % c.length]][0]), x - j).getHexString(); }
}
