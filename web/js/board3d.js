// The board as a real table in the place where the game is played.
import * as THREE from '../vendor/three.js';
import { faceCanvas, backCanvas, gridFor, spot, burst, deckOf } from './faces.js';
import { settings, calm } from './store.js';
import { Actor, glb } from './actors.js';
import { sleep } from './board2d.js';

const TABLE = { kindergarten: ['#f3c65b', 0.45], garden: ['#a8794a', 0.7], livingroom: ['#6b3f22', 0.35], cafe: ['#efe7dc', 0.15], beach: ['#d8b57c', 0.75], club: ['#241a3a', 0.12], lounge: ['#3b2018', 0.2] };
const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2), back = (x) => 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2;
const GAP = 1.13, TH = 0.07, FOV = 40, TOP = 0.8; // TOP: below the bar with the players

export function can3D() {
  try { const c = document.createElement('canvas'); return !!c.getContext('webgl2'); } catch { return false; }
}

function roundRect(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  return s;
}
function flat(w, h, r) { // a rounded sheet with 0..1 texture coordinates
  const g = new THREE.ShapeGeometry(roundRect(w, h, r), 6), p = g.attributes.position, u = g.attributes.uv;
  for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / w + 0.5, p.getY(i) / h + 0.5);
  return g;
}

function wood(color, rough) { // table top: grain or marble, painted once
  const c = document.createElement('canvas'); c.width = 1024; c.height = 1024; const g = c.getContext('2d'), base = new THREE.Color(color);
  g.fillStyle = color; g.fillRect(0, 0, 1024, 1024);
  const marble = rough < 0.18;
  for (let i = 0; i < (marble ? 26 : 520); i++) {
    const k = base.clone().multiplyScalar(marble ? 0.8 : 0.72 + Math.random() * 0.5); g.strokeStyle = `#${k.getHexString()}`; g.globalAlpha = marble ? 0.35 : 0.24; g.lineWidth = marble ? 1 + Math.random() * 5 : 0.6 + Math.random() * 3;
    const y = Math.random() * 1024; g.beginPath(); g.moveTo(-20, y);
    for (let x = 0; x <= 1060; x += 40) g.lineTo(x, y + (marble ? Math.sin(x / 130 + i) * 60 + Math.random() * 40 + (x - 500) * ((i % 5) - 2) * 0.3 : Math.sin(x / 210 + i * 0.05) * 9 + Math.random() * 2));
    g.stroke();
  }
  if (!marble) { g.globalAlpha = 0.45; g.strokeStyle = `#${base.clone().multiplyScalar(0.45).getHexString()}`; g.lineWidth = 3; for (let y = 0; y <= 1024; y += 171) { g.beginPath(); g.moveTo(0, y); g.lineTo(1024, y); g.stroke(); } }
  return c;
}

const TEX = new THREE.TextureLoader();

export class Board3D {
  constructor(host, { onPick, onFocus, chip, bubble }) {
    Object.assign(this, { host, onPick, onFocus, chip, bubble }); this.cards = []; this.anims = new Set(); this.actors = new Map(); this.f = -1; this.stopped = false;
    const q = settings.quality === 'auto' ? (matchMedia('(pointer: coarse)').matches || (navigator.hardwareConcurrency || 4) < 4 ? 'medium' : 'high') : settings.quality; this.q = q;
    const r = (this.r = new THREE.WebGLRenderer({ antialias: q !== 'low', powerPreference: 'high-performance' }));
    r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1; r.shadowMap.enabled = q !== 'low'; r.shadowMap.type = THREE.PCFShadowMap;
    this.dpr = Math.min(devicePixelRatio, { low: 1, medium: 1.5, high: 2 }[q]); r.setPixelRatio(this.dpr);
    host.append(r.domElement); r.domElement.className = 'view3d'; r.domElement.setAttribute('aria-hidden', 'true');
    this.scene = new THREE.Scene(); this.scene.background = new THREE.Color('#2a2338');
    this.cam = new THREE.PerspectiveCamera(FOV, 1, 0.1, 200); this.look = new THREE.Vector3(); this.eye = new THREE.Vector3(); this.par = new THREE.Vector2(); this.parTo = new THREE.Vector2();
    this.sun = new THREE.DirectionalLight('#fff1dd', 2.1); this.sun.position.set(-5, 11, 5); this.sun.castShadow = true; const sh = this.sun.shadow; sh.mapSize.set(q === 'high' ? 2048 : 1024, q === 'high' ? 2048 : 1024); sh.bias = -0.0006; sh.normalBias = 0.02; sh.radius = 5;
    this.scene.add(this.sun, this.sun.target, new THREE.HemisphereLight('#ffffff', '#6a5a70', 0.55));
    this.table = new THREE.Group(); this.scene.add(this.table);
    this.sheet = flat(0.94, 0.94, 0.09); this.body = new THREE.ExtrudeGeometry(roundRect(0.94, 0.94, 0.1), { depth: TH - 0.03, bevelThickness: 0.014, bevelSize: 0.025, bevelSegments: 3, curveSegments: 6 }); this.body.translate(0, 0, -(TH - 0.03) / 2);
    this.edge = new THREE.MeshStandardMaterial({ color: '#fbf6ea', roughness: 0.55 });
    this.glow = new THREE.Mesh(flat(1.12, 1.12, 0.17), new THREE.MeshBasicMaterial({ color: '#ffe14d', transparent: true, opacity: 0.95, toneMapped: false })); this.glow.rotation.x = -Math.PI / 2; this.glow.visible = false; this.scene.add(this.glow);
    this.ray = new THREE.Raycaster(); this.ptr = new THREE.Vector2();
    this.h = {
      pointermove: (e) => { this.aim(e); this.parTo.set(this.ptr.x, this.ptr.y); if (e.pointerType === 'mouse') { const i = this.hit(); r.domElement.style.cursor = i >= 0 && this.cards[i].s === 0 ? 'pointer' : ''; if (i >= 0) onFocus(i, true); } },
      pointerdown: (e) => { if (e.button) return; this.aim(e); const i = this.hit(); if (i >= 0) { onFocus(i, true); onPick(i); } },
    };
    for (const [k, f] of Object.entries(this.h)) r.domElement.addEventListener(k, f);
    this.ro = new ResizeObserver(() => this.layout()); this.ro.observe(host);
    this.clock = performance.now(); this.slow = 0; this.loop = this.loop.bind(this); requestAnimationFrame(this.loop);
  }

  aim(e) { const b = this.r.domElement.getBoundingClientRect(); this.ptr.set(((e.clientX - b.left) / b.width) * 2 - 1, 1 - ((e.clientY - b.top) / b.height) * 2); }
  hit() { this.ray.setFromCamera(this.ptr, this.cam); const h = this.ray.intersectObjects(this.cards.filter((c) => c.s < 2).map((c) => c.hit), false)[0]; return h ? h.object.userData.i : -1; }

  place(name) {
    if (this.at === name) return; this.at = name;
    const url = `assets/scenes/${name}-360.webp`;
    TEX.load(url, (tx) => {
      if (this.stopped || this.at !== name) { tx.dispose(); return; }
      tx.mapping = THREE.EquirectangularReflectionMapping; tx.colorSpace = THREE.SRGBColorSpace;
      const pm = new THREE.PMREMGenerator(this.r), env = pm.fromEquirectangular(tx).texture; pm.dispose();
      this.env?.dispose(); this.bg?.dispose(); this.env = env; this.bg = tx; this.scene.background = tx; this.scene.environment = env; this.scene.environmentIntensity = name === 'club' || name === 'lounge' ? 1.25 : 0.75;
      this.scene.backgroundBlurriness = 0.02;
    });
    this.sun.intensity = { club: 0.9, lounge: 1.1, livingroom: 1.7 }[name] ?? 2.3; this.sun.color.set({ club: '#d9c4ff', lounge: '#ffd9a8', livingroom: '#ffe3bd' }[name] || '#fff4e2');
  }

  deal(n, scene) {
    this.place(scene); this.n = n; this.cards.forEach((c) => { this.scene.remove(c.g); c.face?.dispose(); }); this.cards = []; this.glow.visible = false;
    this.paintBack();
    for (let i = 0; i < n; i++) {
      const g = new THREE.Group(), turn = new THREE.Group(), body = new THREE.Mesh(this.body, this.edge), front = new THREE.MeshStandardMaterial({ roughness: 0.42, color: '#fff' }), f = new THREE.Mesh(this.sheet, front), b = new THREE.Mesh(this.sheet, this.backMat);
      body.castShadow = true; body.receiveShadow = true; f.position.z = -TH / 2 - 0.001; f.rotation.y = Math.PI; b.position.z = TH / 2 + 0.001; b.receiveShadow = f.receiveShadow = true;
      turn.add(body, f, b); turn.rotation.x = -Math.PI / 2; g.add(turn);
      const hit = new THREE.Mesh(HIT, HITM); hit.userData.i = i; g.add(hit);
      this.scene.add(g); this.cards.push({ g, turn, front, hit, s: 0, flip: 0, lift: 0, liftTo: 0, wob: Math.random() * 0.04 - 0.02 });
    }
    this.layout();
    if (!calm()) this.cards.forEach((c, i) => { const to = c.g.position.clone(), d = i * Math.min(35, 900 / n); c.g.position.set(0, 5, 9); this.run(420, (x) => { c.g.position.lerpVectors(FROM, to, ease(x)); c.g.position.y += Math.sin(x * Math.PI) * 1.2; c.turn.rotation.z = (1 - x) * 3 + c.wob; }, d); });
  }

  paintBack() { this.backTex?.dispose(); this.backTex = new THREE.CanvasTexture(backCanvas()); this.backTex.colorSpace = THREE.SRGBColorSpace; this.backTex.anisotropy = 8; this.backMat ??= new THREE.MeshStandardMaterial({ roughness: 0.38 }); this.backMat.map = this.backTex; this.backMat.needsUpdate = true; }
  repaint() { this.paintBack(); }

  layout() {
    const w = this.host.clientWidth, h = this.host.clientHeight; if (!w || !h) return;
    this.r.setSize(w, h); this.cam.aspect = w / h; const wide = w / h > 1.1;
    if (this.n) {
      const cast = this.actors.size, g = (this.grid = gridFor(this.n, w * 0.94, h * (wide ? 1.12 : 0.95), 0.13)), W = g.c * GAP, H = g.r * GAP;
      this.cards.forEach((c, i) => { const p = spot(i, this.n, g); c.g.position.set((p.x - (g.c - 1) / 2) * GAP, TH / 2, (p.y - (g.r - 1) / 2) * GAP); c.turn.rotation.z = c.wob; });
      this.buildTable(W + 0.9, H + 0.9);
      // The camera backs away until everything fits between the bars.
      const rad = Math.PI / 180, tilt = (wide ? 46 : 58) * rad, top = cast ? (wide ? 0.6 : 0.5) : TOP, pts = [], v = new THREE.Vector3(), dir = new THREE.Vector3(0, Math.sin(tilt), Math.cos(tilt));
      for (const x of [-W / 2, W / 2]) for (const z of [-H / 2, H / 2]) pts.push([x, z]);
      let lo = 2, hi = 90, off = 0;
      const fits = (d) => { // with the best shift up or down for this distance
        let a = 0, b = 0, x = 0;
        for (let k = 0; k < 5; k++) {
          this.look.set(0, 0, off); this.eye.copy(dir).multiplyScalar(d).add(this.look); this.cam.position.copy(this.eye); this.cam.lookAt(this.look); this.cam.updateProjectionMatrix(); this.cam.updateMatrixWorld();
          a = 9; b = -9; x = 0; for (const [px, pz] of pts) { v.set(px, 0, pz).project(this.cam); a = Math.min(a, v.y); b = Math.max(b, v.y); x = Math.max(x, Math.abs(v.x)); }
          off += (((top - 0.9) / 2 - (a + b) / 2) * d * Math.tan((FOV * rad) / 2)) / Math.sin(tilt);
        }
        return x < (cast && w / h > 1.5 ? 0.76 : 0.95) && b - a < top + 0.9;
      };
      for (let k = 0; k < 16; k++) { const d = (lo + hi) / 2; if (fits(d)) hi = d; else lo = d; }
      fits(hi);
      // Tilt the panorama so that the place is seen above the table, not just its floor.
      this.scene.backgroundRotation.x = -(tilt - 0.62 * (FOV / 2) * rad);
      const s = this.sun.shadow.camera, R = Math.max(W, H) * 0.75 + 2.5; s.left = s.bottom = -R; s.right = s.top = R; s.near = 1; s.far = 40; s.updateProjectionMatrix();
      this.glow.material.color.set('#ffe14d'); this.seatActors(W, H, wide);
    }
    this.cam.updateProjectionMatrix();
  }

  buildTable(w, h) {
    const [color, rough] = TABLE[this.at] || TABLE.cafe, key = color + w.toFixed(1) + h.toFixed(1); if (this.tkey === key) return; this.tkey = key;
    this.table.children.forEach((m) => { m.geometry.dispose(); m.material.map?.dispose(); m.material.dispose(); }); this.table.clear();
    const g = new THREE.ExtrudeGeometry(roundRect(w, h, 0.55), { depth: 0.16, bevelThickness: 0.06, bevelSize: 0.07, bevelSegments: 5, curveSegments: 16 }); g.rotateX(-Math.PI / 2); g.translate(0, -0.22, 0);
    const p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / 9 + 0.5, p.getZ(i) / 9 + 0.5);
    const tx = new THREE.CanvasTexture(wood(color, rough)); tx.colorSpace = THREE.SRGBColorSpace; tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.anisotropy = 8;
    const m = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ map: tx, roughness: rough, clearcoat: rough < 0.5 ? 0.6 : 0.1, clearcoatRoughness: 0.2, side: THREE.DoubleSide })); m.receiveShadow = true; m.castShadow = true;
    const rim = new THREE.Mesh(new THREE.ExtrudeGeometry(roundRect(w + 0.02, h + 0.02, 0.56), { depth: 0.09, bevelThickness: 0.04, bevelSize: 0.12, bevelSegments: 6, curveSegments: 16 }), new THREE.MeshPhysicalMaterial({ color: new THREE.Color(color).multiplyScalar(0.55), roughness: 0.35, clearcoat: 0.5 })); rim.rotation.x = -Math.PI / 2; rim.position.y = -0.36; rim.receiveShadow = true;
    this.table.add(m, rim);
  }

  /** Who stands behind the table. */
  async cast(names) {
    for (const [n, a] of this.actors) if (!names.includes(n)) { this.scene.remove(a.group); this.actors.delete(n); }
    await Promise.all(names.filter((n) => !this.actors.has(n)).map(async (n) => {
      const a = new Actor(n, this.q); this.actors.set(n, a);
      try { await a.load(); } catch { this.actors.delete(n); return; }
      if (this.stopped) return;
      this.scene.add(a.group); a.ready = true; this.layout();
    }));
    this.layout();
  }
  seatActors(W, H, wide) {
    const list = [...this.actors.values()].filter((a) => a.ready), n = list.length;
    // Everybody reaches from behind the table up to the bar.
    const v = new THREE.Vector3(), z = -H / 2 - 0.75; let lo = 0.2, hi = this.eye.y * 1.2; const top = wide ? TOP - 0.03 : 0.7;
    for (let k = 0; k < 18; k++) { const s = (lo + hi) / 2; v.set(0, s * 0.66, z - s * 0.26).project(this.cam); if (v.y < top) lo = s; else hi = s; }
    const half = Math.abs(v.set(0, 0, z).applyMatrix4(this.cam.matrixWorldInverse).z) * Math.tan((FOV * Math.PI) / 360) * this.cam.aspect, tall = Math.min(lo, (half * 1.5) / Math.max(1, n));
    // On wide screens there is more room beside the table, left and right in turn.
    if (wide && n) {
      const zs = n > 2 ? H * 0.28 : H * 0.12, edge = W / 2 + 0.55, dep = Math.abs(v.set(0, 0, zs).applyMatrix4(this.cam.matrixWorldInverse).z) * Math.tan((FOV * Math.PI) / 360), free = dep * this.cam.aspect * 0.97 - edge, big = Math.min(free * 1.95, dep * 1.25);
      if (big > tall) {
        list.forEach((a, i) => {
          const s = i % 2 ? 1 : -1, back = i > 1, size = back ? big * 0.8 : big, z1 = back ? -H * 0.42 : zs, x = s * (edge + Math.max(free / 2, size * 0.27));
          a.group.scale.setScalar(size / (a.height || 3)); a.group.position.set(x, -size * 0.3, z1); a.group.rotation.set(-0.3, -s * 0.38, 0);
        });
        return;
      }
    }
    list.forEach((a, i) => {
      const sp = Math.min((half * 1.6) / Math.max(1, n), tall * 1.7), x = n === 1 ? (wide ? -half * 0.45 : 0) : (i - (n - 1) / 2) * sp;
      a.group.scale.setScalar(tall / (a.height || 3)); a.group.position.set(x, -tall * 0.34, z - tall * 0.26); a.group.rotation.set(-0.18, Math.atan2(-x, 9), 0);
    });
  }
  mood(name, m, sec) { this.actors.get(name)?.set?.(m, sec); }
  rest(name, m) { const a = this.actors.get(name); if (a) { a.rest = m; if (a.mood === 'idle' || a.mood === 'think') a.set(m); } }

  run(ms, fn, delay = 0) { return new Promise((done) => { this.anims.add({ t: -delay, ms, fn, done }); }); }
  pos(i) { const p = this.cards[i].g.position; return { x: p.x, y: p.z }; }
  screen(i) { return this.toScreen(this.cards[i].g.position); }
  toScreen(p) { const v = p.clone().project(this.cam), b = this.r.domElement.getBoundingClientRect(); return { x: b.left + ((v.x + 1) / 2) * b.width, y: b.top + ((1 - v.y) / 2) * b.height }; }

  async show(i, f) {
    const c = this.cards[i]; if (!c || c.s === 1) return; c.s = 1; c.f = f;
    if (f.pic && !f.word) glb(`assets/models/${f.pic}.glb`).catch(() => {});
    const cv = await faceCanvas(f, 512, true); if (c.s !== 1 || c.f !== f || this.stopped) return;
    c.face?.dispose(); c.face = new THREE.CanvasTexture(cv); c.face.colorSpace = THREE.SRGBColorSpace; c.face.anisotropy = 8; c.front.map = c.face; c.front.needsUpdate = true;
    await this.flip(c, 1);
  }
  flip(c, to) {
    const from = c.flip; c.flip = to; const tk = (c.tk = {});
    return this.run(calm() ? 80 : 400, (x) => { if (c.tk !== tk) return; const k = from + (to - from) * ease(x); c.turn.rotation.y = k * Math.PI; c.hop = Math.sin(x * Math.PI) * 0.75; });
  }
  hide(i) { const c = this.cards[i]; if (!c || c.s !== 1) return; c.s = 0; c.f = null; this.flip(c, 0); }
  gone(i) { const c = this.cards[i]; if (!c || c.s === 2) return; c.s = 2; this.run(260, (x) => { c.g.scale.setScalar(Math.max(0.001, 1 - x)); if (x === 1) c.g.visible = false; }); }
  shake(cards) { for (const i of cards) { const c = this.cards[i]; this.run(450, (x) => { c.turn.rotation.z = c.wob + Math.sin(x * 25) * 0.14 * (1 - x); }); } }
  hint(cards) { for (const i of cards) { const c = this.cards[i]; this.run(2400, (x) => { c.extra = x === 1 ? 0 : Math.abs(Math.sin(x * Math.PI * 4)) * 0.45; }); const p = this.screen(i); burst(p.x, p.y, { n: 8, shape: 'star', colors: ['#ffe14d', '#fff'], speed: 160 }); } }

  /** The thing on the cards becomes real, turns around once and leaves. */
  async match(cards, pic, seat) {
    const ps = cards.map((i) => this.cards[i].g.position.clone()), mid = ps.reduce((a, p) => a.add(p), new THREE.Vector3()).multiplyScalar(1 / ps.length), d = deckOf(pic), to = this.chip(seat);
    let m = null; try { m = (await glb(`assets/models/${pic}.glb`)).clone(true); } catch { /* the picture will do */ }
    if (this.stopped) return;
    ps.forEach((p) => { const s = this.toScreen(p); burst(s.x, s.y, { n: 12, colors: [d.light, d.dark, '#ffd23f', '#fff'], speed: 260, size: 7 }); });
    if (!m || calm()) { cards.forEach((i) => this.gone(i)); return sleep(300); }
    const box = new THREE.Box3().setFromObject(m), size = box.getSize(new THREE.Vector3()), S = this.eye.distanceTo(mid) * 0.17, g = new THREE.Group(); m.position.sub(box.getCenter(new THREE.Vector3())); g.add(m);
    m.traverse((o) => { if (o.isMesh) { o.castShadow = true; if (o.material.name.startsWith('fur|')) o.material = new THREE.MeshStandardMaterial({ color: o.material.name.split('|')[3], roughness: 0.95 }); } });
    this.scene.add(g); const k = S / Math.max(size.x, size.y, size.z), up = mid.clone().lerp(this.eye, 0.2); up.y = Math.max(up.y, S * 0.7);
    const end = new THREE.Vector3(((to.x - this.r.domElement.getBoundingClientRect().left) / this.r.domElement.clientWidth) * 2 - 1, 1 - ((to.y - this.r.domElement.getBoundingClientRect().top) / this.r.domElement.clientHeight) * 2, 0.5).unproject(this.cam).sub(this.cam.position).normalize().multiplyScalar(this.eye.length() * 0.6).add(this.cam.position);
    cards.forEach((i, n) => { const c = this.cards[i], a = ps[n].clone(); c.s = 2; this.run(330, (x) => { c.g.position.lerpVectors(a, mid, ease(x)); c.g.position.y += Math.sin(x * 1.57) * 0.5; c.g.scale.setScalar(Math.max(0.001, 1 - x * x)); if (x === 1) c.g.visible = false; }); });
    g.scale.setScalar(0.001);
    await this.run(560, (x) => { g.position.lerpVectors(mid, up, ease(x)); g.scale.setScalar(Math.max(0.001, k * back(x))); g.rotation.set(0.25, x * 2.6 - 2.9, 0); }, 180);
    const s = this.toScreen(up); burst(s.x, s.y, { n: 18, shape: 'star', colors: ['#ffd23f', '#fff', d.dark], speed: 420 });
    await this.run(620, (x) => { g.rotation.y = -0.3 + x * 0.7; g.position.y = up.y + Math.sin(x * 6) * 0.04; });
    await this.run(420, (x) => { g.position.lerpVectors(up, end, x * x); g.scale.setScalar(Math.max(0.001, k * (1 - x * 0.9))); g.rotation.y += 0.25; });
    this.scene.remove(g); burst(to.x, to.y, { n: 8, speed: 160, size: 6, shape: 'star', colors: ['#ffd23f', '#fff'] });
  }

  async swap(pairs) {
    await Promise.all(pairs.map(([a, b]) => {
      const p = this.cards[a], q = this.cards[b], A = p.g.position.clone(), B = q.g.position.clone(), n = new THREE.Vector3(-(B.z - A.z), 0, B.x - A.x).normalize().multiplyScalar(0.7);
      return this.run(calm() ? 300 : 900, (x) => { const k = ease(x), s = Math.sin(x * Math.PI); p.g.position.lerpVectors(A, B, k).addScaledVector(n, s); q.g.position.lerpVectors(B, A, k).addScaledVector(n, -s); p.g.position.y += s * 1.1; q.g.position.y += s * 0.6; if (x === 1) { p.g.position.copy(A); q.g.position.copy(B); } });
    }));
  }

  focus(i) { this.f = i; }

  loop(now) {
    if (this.stopped) return; requestAnimationFrame(this.loop);
    const raw = (now - this.clock) / 1000, dt = Math.min(0.05, raw); this.clock = now;
    for (const a of this.anims) { a.t += Math.min(raw, 0.25) * 1000; if (a.t < 0) continue; const x = Math.min(1, a.t / a.ms); a.fn(x); if (x === 1) { this.anims.delete(a); a.done(); } }
    const e = 1 - Math.exp(-dt * 14);
    this.cards.forEach((c, i) => { const to = i === this.f && c.s < 2 ? 0.09 : 0; c.lift += (to - c.lift) * e; c.turn.position.y = c.lift + (c.hop || 0) + (c.extra || 0); });
    const f = this.cards[this.f]; this.glow.visible = !!f && f.s < 2; if (f) { this.glow.position.set(f.g.position.x, 0.012, f.g.position.z); this.glow.material.opacity = 0.7 + 0.3 * Math.sin(now / 180); }
    for (const [n, a] of this.actors) if (a.ready) { a.tick(dt); if (this.bubble) this.bubble(n, this.toScreen(V.copy(a.group.position).setY(a.group.position.y + a.height * a.group.scale.y * 0.98))); }
    if (!calm()) this.par.lerp(this.parTo, 1 - Math.exp(-dt * 3));
    const d = this.eye.length(); this.cam.position.set(this.eye.x + this.par.x * d * 0.045, this.eye.y + this.par.y * d * 0.02, this.eye.z); this.cam.lookAt(this.look);
    this.r.render(this.scene, this.cam);
    // Too slow? Fewer pixels, and as a last resort no shadows.
    if (settings.quality === 'auto' && !document.hidden) { this.slow = raw > 0.034 ? this.slow + 1 : Math.max(0, this.slow - 0.5); if (this.slow > 60) { this.slow = -60; if (this.dpr > 0.8) { this.dpr = Math.max(0.7, this.dpr * 0.75); this.r.setPixelRatio(this.dpr); } else if (this.sun.castShadow) this.sun.castShadow = false; } }
  }

  destroy() {
    this.stopped = true; this.ro.disconnect(); this.anims.forEach((a) => a.done()); this.anims.clear();
    // Also the shared models: that frees this renderer's copy, the next one uploads its own.
    this.scene.traverse((o) => { if (!o.geometry) return; o.geometry.dispose(); for (const m of [o.material].flat()) { for (const v of Object.values(m)) if (v?.isTexture) v.dispose(); m.dispose(); } }); this.cards.forEach((c) => { c.face?.dispose(); c.front.dispose(); });
    this.env?.dispose(); this.bg?.dispose(); this.backTex?.dispose(); this.backMat?.dispose(); this.sheet.dispose(); this.body.dispose(); this.r.dispose(); this.r.domElement.remove();
    this.r.forceContextLoss();
  }
}
const HIT = new THREE.BoxGeometry(1.05, 0.2, 1.05), HITM = new THREE.MeshBasicMaterial({ visible: false }), FROM = new THREE.Vector3(0, 5, 9), V = new THREE.Vector3();
