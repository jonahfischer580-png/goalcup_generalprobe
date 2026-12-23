// Joins all CAD parts of one assembly into a single mesh. Each vertex carries its surface data and a
// mover number; a small float texture holds one matrix per mover. One draw call, any part can still move.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
export const loadParts = async (url) => {
  const gltf = await loader.loadAsync(url);
  const parts = new Map();
  gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse((o) => { if (o.isMesh) parts.set(o.userData.name || o.name, o); });
  return parts;
};

const _c = new THREE.Color();
export function joinGeometry(entries, materials) {
  // entries: {mesh, mat, mover}
  let nv = 0, ni = 0;
  for (const e of entries) { nv += e.mesh.geometry.attributes.position.count; ni += e.mesh.geometry.index.count; }
  const P = new Float32Array(nv * 3), N = new Int8Array(nv * 4), U = new Uint16Array(nv * 2), C = new Uint8Array(nv * 4), S = new Uint8Array(nv * 4);
  const I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
  const v = new THREE.Vector3(), nm = new THREE.Matrix3(), lin = (x) => Math.round(255 * Math.min(1, Math.sqrt(x)));
  let a = 0, b = 0;
  for (const { mesh, mat, mover } of entries) {
    const g = mesh.geometry, p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv, m = materials[mat];
    nm.getNormalMatrix(mesh.matrixWorld);
    _c.set(m.color);
    for (let i = 0; i < p.count; i++) {
      const k = a + i;
      v.fromBufferAttribute(p, i).applyMatrix4(mesh.matrixWorld); P.set([v.x, v.y, v.z], k * 3);
      v.fromBufferAttribute(n, i).applyMatrix3(nm).normalize(); N.set([Math.round(v.x * 127), Math.round(v.y * 127), Math.round(v.z * 127), 0], k * 4);
      if (u) { U[k * 2] = Math.round(u.getX(i) * 65535); U[k * 2 + 1] = Math.round(u.getY(i) * 65535); }
      C.set([lin(_c.r), lin(_c.g), lin(_c.b), Math.round(m.glow * 255)], k * 4);
      S.set([Math.round(m.metal * 255), Math.round(m.rough * 255), m.finish, mover], k * 4);
    }
    const ix = g.index;
    for (let i = 0; i < ix.count; i++) I[b + i] = ix.getX(i) + a;
    a += p.count; b += ix.count;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true));
  g.setAttribute('uv', new THREE.BufferAttribute(U, 2, true));
  g.setAttribute('aCol', new THREE.BufferAttribute(C, 4, true));
  g.setAttribute('aSurf', new THREE.BufferAttribute(S, 4, false));
  g.setIndex(new THREE.BufferAttribute(I, 1));
  return g;
}

const smooth = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
export class MoverTable {
  constructor(defs) {
    this.names = ['', ...Object.keys(defs)];
    this.defs = this.names.map((n) => defs[n] || null);
    this.mats = this.names.map(() => new THREE.Matrix4());
    this.data = new Float32Array(this.names.length * 16);
    this.tex = new THREE.DataTexture(this.data, 4, this.names.length, THREE.RGBAFormat, THREE.FloatType);
    this.upload();
  }
  index(name) { return name ? this.names.indexOf(name) : 0; }
  // opening 0..1, a pure function: the same value always gives the same matrix
  open(o) {
    this.defs.forEach((d, i) => { if (d) this.mats[i].copy(MoverTable.matrix(d, o)); });
    this.upload();
  }
  static matrix(d, o) {
    const k = smooth((o - d.t[0]) / (d.t[1] - d.t[0])), m = new THREE.Matrix4();
    if (k === 0) return m;
    if (d.turn) {
      const p = new THREE.Vector3(...d.pivot), ax = new THREE.Vector3(...d.turn[0]).normalize();
      m.makeTranslation(p).multiply(new THREE.Matrix4().makeRotationAxis(ax, THREE.MathUtils.degToRad(d.turn[1]) * k)).multiply(new THREE.Matrix4().makeTranslation(p.clone().negate()));
    }
    if (d.slide) m.premultiply(new THREE.Matrix4().makeTranslation(d.slide[0] * k, d.slide[1] * k, d.slide[2] * k));
    return m;
  }
  upload() { this.mats.forEach((m, i) => m.toArray(this.data, i * 16)); this.tex.needsUpdate = true; }
  dispose() { this.tex.dispose(); }
}
export { smooth };
