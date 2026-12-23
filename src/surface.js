// One shader for everything: baked light, studio reflections, real brushed metal, yellow lithography light.
import * as THREE from 'three';

function streakTexture() {
  const n = 256, d = new Uint8Array(n * n * 4);
  let s = 7;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let y = 0; y < n; y++) {
    // each row is one long scratch whose depth drifts slowly along its length
    const a = rnd(), b = rnd(), ph = rnd() * 6.283, ph2 = rnd() * 6.283, w = 1 + Math.floor(rnd() * 3);
    for (let x = 0; x < n; x++) {
      const t = (x / n) * 6.2832, i = (y * n + x) * 4;
      const h = 0.5 + (a - 0.5) * (0.75 + 0.35 * Math.sin(t * w + ph)) + (b - 0.5) * 0.25 * Math.sin(t * (w + 4) + ph2);
      d[i] = 255 * Math.min(1, Math.max(0, h)); d[i + 1] = 255 * rnd(); d[i + 2] = 0; d[i + 3] = 255;
    }
  }
  const t = new THREE.DataTexture(d, n, n, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 8; t.needsUpdate = true;
  return t;
}

export const shared = {
  tStreak: { value: null }, uFilm: { value: new THREE.Color('#a9b4c4') }, uPattern: { value: 0 }, uGlow: { value: 1 }, uFade: { value: 1 }, uMelt: { value: 1.27 }, uAxis: { value: new THREE.Vector2(4.75, 2.05) }, uRing: { value: 0.01 },
};

export function surface({ light, movers, transparent = false, lit = true }) {
  shared.tStreak.value ||= streakTexture();
  const m = new THREE.MeshStandardMaterial({ transparent, depthWrite: !transparent, side: THREE.FrontSide, opacity: transparent ? 0.3 : 1 });
  const u = { ...shared, tLight: { value: light }, tMovers: { value: movers.tex }, uLit: { value: lit ? 1 : 0 } };
  m.userData.uniforms = u;
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute vec4 aCol; attribute vec4 aSurf; uniform highp sampler2D tMovers; uniform float uMelt;
        varying vec4 vCol; varying vec3 vSurf; varying vec3 vLP; varying vec3 vLN; varying vec2 vLUv; varying vec3 vWP;`)
      .replace('#include <beginnormal_vertex>', `
        int mi = int(aSurf.w + 0.5);
        mat4 MV = mat4(texelFetch(tMovers, ivec2(0, mi), 0), texelFetch(tMovers, ivec2(1, mi), 0), texelFetch(tMovers, ivec2(2, mi), 0), texelFetch(tMovers, ivec2(3, mi), 0));
        vec3 objectNormal = mat3(MV) * normal;`)
      .replace('#include <begin_vertex>', `vec3 transformed = (MV * vec4(position, 1.0)).xyz;
        if (aSurf.z == 6.0) transformed.y = max(transformed.y, uMelt - 0.004);
        if (aSurf.z == 7.0) transformed.y = min(transformed.y, uMelt);
        if (aSurf.z == 9.0) transformed.y = min(transformed.y, 3.9); // the cable winds up inside the pull head
        vCol = vec4(aCol.rgb * aCol.rgb, aCol.a); vSurf = vec3(aSurf.x / 255.0, aSurf.y / 255.0, aSurf.z); vLP = position; vLN = normal; vLUv = uv; vWP = transformed;`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec4 vCol; varying vec3 vSurf; varying vec3 vLP; varying vec3 vLN; varying vec2 vLUv; varying vec3 vWP;
        uniform sampler2D tLight, tStreak; uniform vec3 uFilm; uniform vec2 uAxis; uniform float uMelt, uRing, uPattern, uGlow, uLit, uFade;`)
      .replace('#include <map_fragment>', `
        float fin = floor(vSurf.z + 0.5);
        vec3 al = abs(normalize(vLN));
        bool flat_ = al.y > 0.7;
        vec2 bc = flat_ ? vec2(vLP.x, vLP.z) : vec2(al.x > al.z ? vLP.z : vLP.x, vLP.y);
        float fine = texture2D(tStreak, bc * vec2(1.6, 6.4)).r, broad = texture2D(tStreak, bc * vec2(0.5, 1.5) + 0.37).r;
        float streak = (fine * 0.6 + broad * 0.4) - 0.5;
        diffuseColor.rgb = vCol.rgb;
        if (fin == 1.0) diffuseColor.rgb *= 1.0 + streak * 0.20;
        if (fin == 2.0) diffuseColor.rgb *= 0.985 + 0.03 * texture2D(tStreak, vLP.xy * 9.0 + vLP.z * 7.0).g;
        if (fin == 5.0) { // raised-floor tiles, 0.6 m
          vec2 f = abs(fract(vLP.xz / 0.6 + 0.5) - 0.5) * 0.6, w = fwidth(vLP.xz) * 0.75 + 0.002;
          float seam = 1.0 - min(smoothstep(vec2(0.001), w, f).x, smoothstep(vec2(0.001), w, f).y);
          diffuseColor.rgb *= 1.0 - 0.32 * seam * min(1.0, 0.004 / max(w.x, w.y) + 0.35) * step(0.7, al.y);
        }
        bool hot = fin == 0.0 && vCol.a > 0.4 && vCol.r > 4.0 * vCol.b;
        if (fin == 8.0 || hot) diffuseColor.rgb = vec3(0.03);
        if (fin == 3.0) diffuseColor.rgb = vec3(0.01);
        float wGrid = 0.0;
        if (fin == 4.0) {
          vec2 c = vLP.xz / 0.0115; vec2 g = abs(fract(c) - 0.5); vec2 id = floor(c) + 0.5;
          float inside = step(length(id) * 0.0115, 0.066);
          float aa = fwidth(c.x) + 0.02;
          wGrid = inside * (1.0 - smoothstep(0.44 - aa, 0.44 + aa, max(g.x, g.y)));
          float cell = fract(sin(dot(floor(c * 4.0), vec2(12.9, 78.2))) * 43758.5);
          diffuseColor.rgb = mix(uFilm, uFilm * mix(0.9, 0.55 + 0.75 * cell, clamp(1.0 - fwidth(c.x) * 4.0, 0.0, 1.0)), wGrid * uPattern);
        }
        diffuseColor.a = ${transparent ? 'vCol.a > 0.0 ? 1.0 : (vCol.b < 0.3 ? 0.42 : vCol.r > 0.85 ? 0.11 : 0.20)' : '1.0'};`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor = clamp(vSurf.y + (fin == 1.0 ? streak * 0.22 : 0.0), 0.05, 1.0);`)
      .replace('#include <metalnessmap_fragment>', `float metalnessFactor = vSurf.x;`)
      .replace('#include <normal_fragment_maps>', `
        if (fin == 1.0) {
          vec3 along = flat_ ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), vLN) + vec3(1e-4));
          vec3 T = normalize((viewMatrix * vec4(along, 0.0)).xyz), V = normalize(vViewPosition);
          vec3 across = normalize(cross(normal, T));
          vec3 bent = normalize(cross(cross(T, V), T));
          normal = normalize(mix(normal, bent, 0.30) + across * streak * 0.15);
        }
        if (fin == 4.0) normal = normalize(normal + (viewMatrix * vec4(dFdx(wGrid) + 0.02 * sin(floor(vLP.x / 0.0115)), 0.0, 0.02 * sin(floor(vLP.z / 0.0115) * 2.0), 0.0)).xyz * uPattern);`)
      .replace('#include <emissivemap_fragment>', `
        totalEmissiveRadiance = vCol.rgb * vCol.a * uGlow * (0.42 + 0.8 * pow(abs(dot(normal, normalize(vViewPosition))), 1.6));
        float core = pow(abs(dot(normal, normalize(vViewPosition))), 3.0);
        if (hot) totalEmissiveRadiance = mix(vec3(0.46, 0.030, 0.004), vec3(1.0, 0.31, 0.045), smoothstep(0.05, 0.95, core)) * mix(0.8, 1.1, vCol.a) * uGlow; // dark red at the rim, yellower where one looks straight at it
        if (fin == 6.0) totalEmissiveRadiance = vec3(1.0, 0.20, 0.02) * 1.3 * exp(-max(0.0, vWP.y - uMelt) * 9.0);
        if (fin == 7.0) { // liquid silicon: bright rim where the crystal grows, slow swirl
          vec2 q = vWP.xz - uAxis; float r = length(q), a = atan(q.y, q.x);
          float sw = texture2D(tStreak, vec2(a * 0.16 + r * 1.4, r * 0.9)).r;
          totalEmissiveRadiance = mix(vec3(1.0, 0.17, 0.012), vec3(1.0, 0.46, 0.10), 0.35 * sw + 0.75 * exp(-pow((r - uRing) * 70.0, 2.0))) * 1.05;
        }
        if (fin == 8.0) { float mid = 1.0 - pow(clamp(abs(vWP.y - 1.22) / 0.19, 0.0, 1.0), 2.0); totalEmissiveRadiance = mix(vec3(0.34, 0.022, 0.004), vec3(1.0, 0.24, 0.03), mid) * (0.30 + 0.75 * core); }
        if (fin == 3.0) { // operator screen: a title bar, a running curve, a few levels, no text
          vec2 s = vCol.rg; float id = floor(sqrt(vCol.b) * 255.0 + 0.5), px = max(fwidth(s.x), fwidth(s.y)) + 0.004;
          vec3 bg = vec3(0.012, 0.040, 0.050), hi = vec3(0.16, 0.72, 0.76), warm = vec3(1.0, 0.30, 0.04);
          vec3 c = bg + vec3(0.02, 0.09, 0.10) * step(0.87, s.y);
          c = mix(c, hi, step(0.05, s.x) * step(s.x, 0.20 + 0.16 * fract(id * 0.37)) * step(0.915, s.y) * step(s.y, 0.955));
          c = mix(c, id > 100.0 && id < 130.0 ? warm : hi, 1.0 - smoothstep(0.018, 0.018 + px, length((s - vec2(0.93, 0.935)) * vec2(1.0, 0.72))));
          vec2 g = (s - vec2(0.06, 0.40)) / vec2(0.88, 0.40); // plot
          if (g.x > 0.0 && g.x < 1.0 && g.y > 0.0 && g.y < 1.0) {
            vec2 gr = abs(fract(g * vec2(6.0, 4.0)) - 0.5); c += vec3(0.02, 0.07, 0.08) * step(0.47 - px * 2.0, max(gr.x, gr.y));
            float w = 0.5 + 0.24 * sin(g.x * (5.0 + mod(id, 5.0) * 2.0) + id) + 0.10 * sin(g.x * 23.0 + id * 1.7), ramp = smoothstep(0.05, 0.4, g.x) * 0.72 + 0.06 * sin(g.x * 40.0) * step(0.4, g.x) + 0.1;
            float y = mod(id, 3.0) < 1.0 ? ramp : w;
            c = mix(c, hi * 0.35, step(g.y, y) * 0.35);
            c = mix(c, hi, 1.0 - smoothstep(0.022, 0.022 + px * 2.5, abs(g.y - y)));
          }
          float row = floor((0.33 - s.y) / 0.095), ry = fract((0.33 - s.y) / 0.095);
          if (row >= 0.0 && row < 3.0 && s.x > 0.06 && s.x < 0.94) { float len = 0.25 + 0.6 * fract(sin(row * 7.7 + id) * 91.7), x = (s.x - 0.06) / 0.88;
            c = mix(c, x < len ? (row == mod(id, 3.0) ? warm : hi * 0.8) : vec3(0.02, 0.10, 0.11), step(0.28, ry) * step(ry, 0.78)); }
          totalEmissiveRadiance = c;
        }`)
      .replace('#include <aomap_fragment>', `
        float Lb = 0.92;
        if (uLit > 0.5) { float q = texture2D(tLight, vLUv).r; Lb = pow(q * q * 1.5, 0.9); }
        vec3 tint = vec3(1.0);
        float litho = smoothstep(11.02, 11.14, vLP.x) * (1.0 - smoothstep(3.02, 3.9, vLP.z)) * uLit * uFade;
        tint = mix(tint, vec3(1.12, 0.80, 0.30), litho * 0.80);
        reflectedLight.indirectDiffuse = material.diffuseColor * Lb * tint * 1.06 * (1.0 - 0.8 * vCol.a);
        float so = smoothstep(0.0, 0.55, Lb);
        reflectedLight.indirectSpecular *= mix(0.16, 1.0, so) * mix(vec3(1.0), tint, 0.85);`);
  };
  m.customProgramCacheKey = () => 'surface' + transparent;
  return m;
}

// Studio for reflections: bright ceiling with long soft boxes, darker horizon so metal gets contrast
export function studio(renderer) {
  const sc = new THREE.Scene(), add = (w, h, x, y, z, v, rx = Math.PI / 2, ry = 0) => {
    const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(v, v, v * 1.02), side: THREE.DoubleSide }));
    q.position.set(x, y, z); q.rotation.set(rx, ry, 0); sc.add(q);
  };
  const dome = new THREE.Mesh(new THREE.SphereGeometry(20, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 p; void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'varying vec3 p; void main(){ float y=p.y; vec3 up=mix(vec3(.26,.29,.32),vec3(.80,.83,.86),smoothstep(.0,.8,y)); vec3 dn=mix(vec3(.16,.18,.20),vec3(.48,.48,.46),smoothstep(0.,.7,-y)); vec3 c=y>0.?up:dn; c*=1.-.45*exp(-pow((y-.02)*7.,2.)); gl_FragColor=vec4(c,1.);}' }));
  sc.add(dome);
  for (const x of [-7, 0, 7]) add(1.7, 16, x, 9, 0, 3.4);
  add(12, 5, 0, 5, 14, 1.9, 0); add(5, 8, -14, 4, 0, 2.6, 0, Math.PI / 2); add(3, 8, 14, 3, 4, 1.4, 0, Math.PI / 2);
  const pm = new THREE.PMREMGenerator(renderer), rt = pm.fromScene(sc, 0.015);
  pm.dispose(); sc.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); });
  return rt.texture;
}
