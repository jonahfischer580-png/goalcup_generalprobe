// Exact camera placement: the smallest distance at which all points fall inside a screen rectangle.
import * as THREE from 'three';
export const boxPoints = (b) => [0, 1, 2, 3, 4, 5, 6, 7].map((i) => new THREE.Vector3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z));

// rect in normalized device coordinates {x0,x1,y0,y1}; az/el in degrees, az 0 looks towards -z
export function fit(points, az, el, rect, fov, aspect) {
  const a = THREE.MathUtils.degToRad(az), e = THREE.MathUtils.degToRad(el);
  const back = new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e));
  const right = new THREE.Vector3(Math.cos(a), 0, -Math.sin(a)), up = new THREE.Vector3().crossVectors(back, right);
  const ty = Math.tan(THREE.MathUtils.degToRad(fov / 2)), tx = ty * aspect;
  const axis = (dir, r0, r1) => {
    let A = -Infinity, B = Infinity;
    for (const p of points) { const s = p.dot(dir), z = p.dot(back); A = Math.max(A, s + r1 * z); B = Math.min(B, s + r0 * z); }
    return { A, B, r0, r1, cz: (A - B) / (r1 - r0) };
  };
  const X = axis(right, rect.x0 * tx, rect.x1 * tx), Y = axis(up, rect.y0 * ty, rect.y1 * ty), cz = Math.max(X.cz, Y.cz);
  const c = (q) => ((q.A - q.r1 * cz) + (q.B - q.r0 * cz)) / 2;
  const pos = right.multiplyScalar(c(X)).addScaledVector(up, c(Y)).addScaledVector(back, cz);
  // the point the camera turns around when it travels to the next view: middle of the subject, straight ahead
  const mean = points.reduce((s, p) => s + p.dot(back), 0) / points.length, dist = cz - mean;
  return { target: pos.clone().addScaledVector(back, -dist), dist, az, el };
}

export const eye = (v) => { const a = THREE.MathUtils.degToRad(v.az), e = THREE.MathUtils.degToRad(v.el); return new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(v.dist).add(v.target); };
