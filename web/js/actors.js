// The characters: sprite strips for the flat view, rigged models for the 3D view.
import * as THREE from '../vendor/three.js';

const R = Math.PI / 180, S = (x, k = 1, p = 0) => Math.sin(2 * Math.PI * (x * k + p)), UP = (x, k = 1) => Math.abs(Math.sin(Math.PI * x * k));

// The same moods as art/render_actors.py, t runs 0..1.
function mood(name, m, t) {
  const sl = name === 'dennis' ? 0.38 : 0, blink = (at = 0.7) => Math.max(sl, 1 - Math.min(1, Math.abs(t - at) * 16));
  switch (m) {
    case 'think': return { blink: blink(0.2), gaze: [16 * S(t), -20], brow: 0.7, frown: 0.25, mouth: t > 0.3 && t < 0.7 ? 'oh' : 'smile', head: [-6, 9 + 3 * S(t), 10 * S(t, 1, 0.1)], arx: -62 + 5 * S(t, 2), ar: -14, extra: 12 * S(t) };
    case 'happy': return { blink: 0.1 + sl, mouth: 'open', brow: 1, bob: 0.26 * UP(t, 2), squash: 0.06 * S(t, 2, 0.25), head: [-7, 6 * S(t), 0], al: 95 + 22 * S(t, 2), ar: 95 - 22 * S(t, 2), extra: 16 * S(t, 2), ears: 10 * S(t, 2) };
    case 'sad': return { blink: Math.max(0.42, blink(0.5)), mouth: 'sad', brow: -0.4, frown: -1, gaze: [5 * S(t), 18], head: [15 + 2 * S(t), 0, 9 * S(t)], body: [5, 0, 0], squash: 0.035, al: -3, ar: -3, extra: 3 * S(t) };
    case 'gasp': return { blink: 0, mouth: 'oh', brow: 1.5, gaze: [4 * S(t, 3), 0], head: [-10, 2 * S(t, 3), 0], body: [-4, 0, 0], bob: 0.03 * UP(t, 3), al: 46 + 5 * S(t, 3), ar: 46 - 5 * S(t, 3), alx: -40, arx: -40, extra: 20 * S(t), ears: 16 };
    case 'talk': return { blink: blink(0.9), mouth: ['open', 'smile', 'oh', 'open', 'smile'][Math.floor(t * 10) % 5], brow: 0.3 + 0.4 * S(t), head: [3 * S(t, 2), 4 * S(t), 5 * S(t, 1, 0.3)], ar: 34 + 16 * S(t, 2), arx: -34, al: 8 * S(t), extra: 8 * S(t) };
    default: return { blink: blink(), bob: 0.02 * S(t), squash: 0.012 * S(t), head: [1.5 * S(t), 0, 4 * S(t, 1, 0.1)], gaze: [12 * S(t, 1, 0.2), 0], al: 4 * S(t), ar: 4 * S(t, 1, 0.3), extra: 7 * S(t) };
  }
}
const LOOP = { idle: 3.4, think: 2.8, happy: 1, sad: 3, gasp: 1.4, talk: 1.5 };
const NUM = ['blink', 'brow', 'frown', 'bob', 'squash', 'al', 'ar', 'alx', 'arx', 'extra', 'ears'], VEC = ['gaze', 'head', 'body'];

const loader = new THREE.GLTFLoader(), files = new Map();
export function glb(url) {
  if (!files.has(url)) files.set(url, loader.loadAsync(url).then((g) => g.scene).catch((e) => { files.delete(url); throw e; }));
  return files.get(url);
}

/** Fur: the mesh again, a little larger every time, with ever thinner hairs. */
function fur(mesh, len, root, tip, layers) {
  mesh.geometry.computeBoundingSphere();
  const scale = new THREE.Vector3(); mesh.updateWorldMatrix(true, false); mesh.matrixWorld.decompose(new THREE.Vector3(), new THREE.Quaternion(), scale);
  const base = mesh.material = new THREE.MeshStandardMaterial({ color: root, roughness: 0.95, vertexColors: false });
  const uni = { uLen: { value: len / scale.x }, uCell: { value: 78 * scale.x }, uRoot: { value: new THREE.Color(root) }, uTip: { value: new THREE.Color(tip) } };
  for (let k = 1; k <= layers; k++) {
    const m = new THREE.MeshStandardMaterial({ roughness: 0.95 }); const h = { value: k / layers };
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, uni, { uH: h });
      s.vertexShader = 'uniform float uLen,uH; varying vec3 vHair;\n' + s.vertexShader.replace('#include <begin_vertex>', 'vHair=position; vec3 transformed=position+normalize(normal+vec3(0.,-.55*uH,.0))*uLen*uH;');
      s.fragmentShader = 'uniform float uH,uCell; uniform vec3 uRoot,uTip; varying vec3 vHair;\nfloat hash(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}\n' + s.fragmentShader.replace('#include <color_fragment>', 'vec3 q=vHair*uCell; vec3 id=floor(q); float r=hash(id); float d=length(fract(q)-.5); if(uH>.35+.65*r||d>.78*(1.-uH*.82)) discard; diffuseColor.rgb=mix(uRoot,uTip,uH)*(.55+.45*uH)*(.86+.28*r);');
    };
    m.customProgramCacheKey = () => 'fur';
    const s = new THREE.Mesh(mesh.geometry, m); s.castShadow = false; s.receiveShadow = true; s.position.copy(mesh.position); s.quaternion.copy(mesh.quaternion); s.scale.copy(mesh.scale);
    mesh.parent.add(s);
  }
  return base;
}

export class Actor {
  constructor(name, quality = 'medium') { this.name = name; this.q = quality; this.group = new THREE.Group(); this.mood = 'idle'; this.t = Math.random(); this.cur = null; this.nodes = {}; }

  async load() {
    const scene = (await glb(`assets/actors/${this.name}.glb`)).clone(true);
    const furs = [];
    scene.traverse((o) => {
      if (o.isMesh) { o.castShadow = true; if (o.material.name.startsWith('fur|')) furs.push(o); }
      if (/^(Body|Head|Arm[LR]|Eye[LR]|Lid[LR]|Brow[LR]|Extra|Ear[LR]|Fin[LR]|Mouth_\w+)$/.test(o.name)) this.nodes[o.name] = { o, p: o.position.clone(), r: new THREE.Euler().setFromQuaternion(o.quaternion, 'YZX'), s: o.scale.clone() };
    });
    this.group.add(scene);
    for (const o of furs) { const [, l, a, b] = o.material.name.split('|'); fur(o, +l, a, b, { low: 5, medium: 10, high: 18 }[this.q] || 9); }
    const box = new THREE.Box3().setFromObject(scene); this.height = box.max.y - box.min.y;
    return this;
  }

  set(m, seconds) { if (this.mood !== m) { this.mood = m; this.t = 0; } clearTimeout(this.timer); if (seconds) this.timer = setTimeout(() => this.set(this.rest || 'idle'), seconds * 1000); }

  put(name, dp, dr) {
    const n = this.nodes[name]; if (!n) return;
    if (dp) n.o.position.set(n.p.x + dp[0], n.p.y + dp[2], n.p.z - dp[1]);
    if (dr) { E.set(n.r.x + dr[0] * R, n.r.y + dr[2] * R, n.r.z - dr[1] * R, 'YZX'); n.o.quaternion.setFromEuler(E); }
  }

  tick(dt) {
    this.t = (this.t + dt / LOOP[this.mood]) % 1;
    const g = mood(this.name, this.mood, this.t), c = this.cur || (this.cur = Object.fromEntries([...NUM.map((k) => [k, 0]), ...VEC.map((k) => [k, [0, 0, 0]])]));
    const e = 1 - Math.exp(-dt * 14);
    for (const k of NUM) c[k] += ((g[k] || 0) - c[k]) * e;
    for (const k of VEC) for (let i = 0; i < 3; i++) c[k][i] += ((g[k]?.[i] || 0) - c[k][i]) * e;
    this.put('Body', [0, 0, c.bob], c.body);
    if (this.nodes.Body) { const b = this.nodes.Body; b.o.scale.set(b.s.x * (1 + c.squash * 0.5), b.s.y * (1 - c.squash), b.s.z * (1 + c.squash * 0.5)); }
    this.put('Head', null, c.head);
    for (const [s, k] of [['L', -1], ['R', 1]]) {
      this.put('Eye' + s, null, [c.gaze[1], 0, c.gaze[0]]); this.put('Lid' + s, null, [100 * c.blink, 0, 0]);
      this.put('Brow' + s, [0, 0, 0.06 * c.brow], [0, k * -22 * c.frown, 0]); this.put('Ear' + s, null, [0, 0, -k * c.ears]); this.put('Fin' + s, null, [0, k * c.ears, 0]);
    }
    this.put('ArmL', null, [c.alx, c.al, 0]); this.put('ArmR', null, [c.arx, -c.ar, 0]); this.put('Extra', null, [0, c.extra, c.extra * 0.6]);
    const mouth = g.mouth || 'smile';
    for (const m of ['smile', 'open', 'sad', 'oh']) { const n = this.nodes['Mouth_' + m]; if (n) n.o.visible = m === mouth; }
  }
}
const E = new THREE.Euler();
