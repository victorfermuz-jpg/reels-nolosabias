import * as THREE from 'three';
import { scene, rnd, makeChar, pose, makeHouse, houses, tower, buildTown, props, chars, signMesh } from './world.js';

const W = window.VW || 1080, H = window.VH || 1920;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, logarithmicDepthBuffer: true });
renderer.setSize(W, H); renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.NoToneMapping;
const out = document.createElement('canvas'); out.width = W; out.height = H; const ctx = out.getContext('2d');
document.body.appendChild(out);
const camera = new THREE.PerspectiveCamera(50, W / H, 0.3, 30000);

// ---------- luces y cielo ----------
const hemi = new THREE.HemisphereLight('#dff1ff', '#7cc45a', 1.1); scene.add(hemi);
const sun = new THREE.DirectionalLight('#fff4e0', 2.2); sun.castShadow = true; scene.add(sun); scene.add(sun.target);
sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.05;
const sky = {};
function grad(a, b, stars = 0) {
  const c = document.createElement('canvas'); c.width = 16; c.height = 512; const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, a); gr.addColorStop(1, b); g.fillStyle = gr; g.fillRect(0, 0, 16, 512);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
sky.day = [grad('#3d97f2', '#bfe6ff'), '#bfe6ff'];
sky.morning = [grad('#ff8f6b', '#ffe2a8'), '#ffe2a8'];
sky.evening = [grad('#5b6cf0', '#ffb27a'), '#ffb27a'];
sky.night = [grad('#060d2e', '#22386e'), '#22386e'];
sky.space = [grad('#010208', '#0a1238'), '#0a1238'];
const LIGHT = {
  day: ['#dff1ff', '#7cc45a', 1.15, '#fff4e0', 2.3],
  morning: ['#ffe0c8', '#8cbf5a', 1.0, '#ffb784', 2.3],
  evening: ['#e6d4ff', '#8cbf5a', 1.35, '#ffb07a', 2.0],
  night: ['#4a5c9a', '#1d2a40', 0.55, '#9db0ff', 0.55],
  space: ['#9fb0ff', '#202040', 0.9, '#ffffff', 2.2],
};
function setSky(name, fog = [140, 650]) {
  scene.background = sky[name][0];
  const L = LIGHT[name]; hemi.color.set(L[0]); hemi.groundColor.set(L[1]); hemi.intensity = L[2]; sun.color.set(L[3]); sun.intensity = L[4];
  scene.fog = fog ? new THREE.Fog(sky[name][1], fog[0], fog[1]) : null;
  props.stars.visible = name === 'night' || name === 'space';
}


// ---------- agua: cielo, luz y niebla de pecera ----------
sky.water = [grad('#0b4f86', '#62c9e0'), '#46aecf'];
sky.waterAm = [grad('#2a6fa0', '#ffd9a0'), '#8fc3c8'];
sky.waterEve = [grad('#1b2f6e', '#e79a7a'), '#6a7fa6'];
sky.cls = [grad('#f6e7c1', '#f6e7c1'), '#f6e7c1'];
LIGHT.water = ['#d4f4ff', '#4f9a7a', 1.25, '#eafcff', 2.0];
LIGHT.waterAm = ['#ffe6c8', '#5f9a7a', 1.15, '#ffd2a0', 2.1];
LIGHT.waterEve = ['#c8c0ff', '#4a6a7a', 1.0, '#ffa27a', 1.5];
LIGHT.cls = ['#fff6e8', '#c79a62', 1.3, '#fff4e0', 1.8];
const WFOG = [70, 430];
const water = (k = 'water', fog = WFOG) => { setSky(k, fog); props.stars.visible = false; rays.visible = k !== 'cls'; };

// ---------- pueblo ----------
const fh = 4.2;
const HN = {}, HS = {};
const north = [[-48, 2, '#f4d58d'], [-36, 2, '#a8d8ea'], [-24, 2, '#e8f4f8'], [-12, 2, '#c7e9b0'], [0, 2, '#f7a1c4'], [12, 2, '#9ec5ff'], [24, 2, '#ffe07a'], [36, 3, '#ffb3a7'], [48, 2, '#d3b8ff'], [-60, 3, '#ffd1a1']];
const roofs = ['#c94b4b', '#3d6fb6', '#2f8a5a', '#8a4fb3', '#d9822b'];
for (const [x, f, c] of north) HN[x] = makeHouse({ x, z: -13, floors: f, wall: c, fh, w: 8, d: 7, roof: roofs[Math.abs(x / 12) % 5 | 0] });
const south = [[-54, 3], [-42, 3], [-30, 3], [-18, 2], [-6, 3], [6, 3], [18, 4], [30, 3], [42, 2], [54, 3]];
const scol = ['#ffcf9e', '#b5e3d8', '#f6b8c8', '#d8e2a5', '#c6c1ff', '#ffe39a', '#a9d4ff', '#f7c0a0', '#cfe8b0', '#e7c6ff'];
south.forEach(([x, f], i) => { HS[x] = makeHouse({ x, z: 13, rot: Math.PI, floors: f, wall: scol[i], fh, w: 8, d: 7, roof: roofs[(i + 2) % 5] }); });
buildTown();
props.tooth.visible = false; props.dentSign.visible = false; props.clouds.visible = false;
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
const bx = (w, h, d, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = true; b.receiveShadow = true; return b; };
const add = (o, x, y, z) => { o.position.set(x, y, z); scene.add(o); return o; };
const cv = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
// panadería (casa norte x=-24)
const bakery = signMesh('PANADERÍA', '#ffffff', '#b5522b', 6.4, 1.3); add(bakery, -24, 6.6, -9.4);
// ---------- la pecera ----------
const X0 = -110, X1 = 190, Z0 = -120, Z1 = 120, TOP = 175;
const glassT = cv(512, 512, g => { g.fillStyle = 'rgba(200,240,255,0.10)'; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = 'rgba(255,255,255,0.28)'; g.lineWidth = 10; for (const o of [60, 140, 330]) { g.beginPath(); g.moveTo(o, 0); g.lineTo(o + 160, 512); g.stroke(); }
  g.lineWidth = 4; for (const o of [100, 380]) { g.beginPath(); g.moveTo(o, 0); g.lineTo(o + 160, 512); g.stroke(); } });
glassT.wrapS = glassT.wrapT = THREE.RepeatWrapping;
const glassM = new THREE.MeshBasicMaterial({ map: glassT, transparent: true, side: THREE.DoubleSide, depthWrite: false, fog: false });
const lidT = glassT.clone(); lidT.repeat.set(3, 2); lidT.needsUpdate = true;
const lidM = new THREE.MeshBasicMaterial({ map: lidT, transparent: true, side: THREE.DoubleSide, depthWrite: false, fog: false, opacity: 0.6 });
const tank = new THREE.Group(); scene.add(tank);
{ const cx = (X0 + X1) / 2, cz = (Z0 + Z1) / 2, w = X1 - X0, d = Z1 - Z0;
  const lid = new THREE.Mesh(new THREE.PlaneGeometry(w, d), lidM); lid.rotation.x = -Math.PI / 2; lid.position.set(cx, TOP, cz); tank.add(lid);
  for (const [x, z, ry, len] of [[cx, Z0, 0, w], [cx, Z1, 0, w], [X0, cz, Math.PI / 2, d], [X1, cz, Math.PI / 2, d]]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(len, TOP), glassM); p.position.set(x, TOP / 2, z); p.rotation.y = ry; tank.add(p); }
  const fm = new THREE.MeshBasicMaterial({ color: '#15161c', fog: false });
  for (const [x, z] of [[X0, Z0], [X1, Z0], [X0, Z1], [X1, Z1]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(3, TOP, 3), fm); b.position.set(x, TOP / 2, z); tank.add(b); }
  for (const [x, z, sx, sz] of [[cx, Z0, w, 3], [cx, Z1, w, 3], [X0, cz, 3, d], [X1, cz, 3, d]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(sx, 3, sz), fm); b.position.set(x, TOP, z); tank.add(b); }
  // grava de colores
  const pc = ['#ff7a7a', '#ffd166', '#7ad1ff', '#b48cff', '#7ae08a', '#ffffff'];
  for (let i = 0; i < 260; i++) { const x = X0 + 5 + rnd() * (w - 10), z = Z0 + 5 + rnd() * (d - 10); if (Math.abs(z) < 22 && x > -70 && x < 105) continue;
    const s = 0.6 + rnd() * 1.4; const p = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), mat(pc[i % 6], { flatShading: true })); p.position.set(x, s * 0.4, z); p.receiveShadow = true; scene.add(p); } }
// rayos de luz
const rays = new THREE.Group(); scene.add(rays);
{ const rm = new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.07, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false });
  for (let i = 0; i < 12; i++) { const r = new THREE.Mesh(new THREE.PlaneGeometry(6 + rnd() * 10, 260), rm); r.position.set(-80 + rnd() * 240, 90, -70 + rnd() * 140); r.rotation.set(0, rnd() * 3, 0.35); rays.add(r); } }
// algas
const weeds = [];
{ const wm = [mat('#2fa35a'), mat('#4fc46a'), mat('#1f8a5a')];
  const spots = []; for (let i = 0; i < 46; i++) { const x = -95 + rnd() * 270, z = (rnd() < 0.5 ? -1 : 1) * (34 + rnd() * 70); spots.push([x, z]); }
  spots.push([-62, -20], [-64, 19], [66, -16], [62, 20], [100, 26], [-30, 30], [10, -32]);
  for (const [x, z] of spots) { const n = 6 + (rnd() * 6 | 0); let parent = new THREE.Group(); parent.position.set(x, 0, z); scene.add(parent); const root = parent; const segs = [];
    for (let k = 0; k < n; k++) { const s = new THREE.Group(); s.position.y = k ? 2.6 : 0; const b = bx(0.9, 2.7, 0.4, wm[k % 3]); b.position.y = 1.3; s.add(b); parent.add(s); segs.push(s); parent = s; }
    weeds.push({ segs, ph: rnd() * 6 }); } }
const waveWeeds = t => weeds.forEach(w => w.segs.forEach((s, k) => { s.rotation.z = Math.sin(t * 1.6 + w.ph + k * 0.6) * 0.12; s.rotation.x = Math.cos(t * 1.2 + w.ph) * 0.05; }));
// burbujas (sprites)
const bubT = cv(128, 128, g => { g.strokeStyle = 'rgba(255,255,255,0.9)'; g.lineWidth = 7; g.beginPath(); g.arc(64, 64, 54, 0, 7); g.stroke();
  g.fillStyle = 'rgba(220,250,255,0.25)'; g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(44, 40, 14, 9, -0.7, 0, 7); g.fill(); });
const bubM = new THREE.SpriteMaterial({ map: bubT, transparent: true, depthWrite: false });
const amb = []; for (let i = 0; i < 70; i++) { const s = new THREE.Sprite(bubM); scene.add(s); amb.push({ s, x: -90 + rnd() * 260, z: -60 + rnd() * 120, sp: 3 + rnd() * 5, ph: rnd() * 200, sz: 0.5 + rnd() * 1.4 }); }
const ambient = t => amb.forEach(b => { const y = (b.ph + t * b.sp) % 150; b.s.position.set(b.x + Math.sin(t + b.ph) * 1.2, y, b.z); b.s.scale.setScalar(b.sz); b.s.visible = true; });
// sombra de mano gigante
const handT = cv(512, 512, g => { g.fillStyle = '#000'; g.beginPath(); g.ellipse(256, 330, 140, 150, 0, 0, 7); g.fill();
  for (const [x, y, w, h, a] of [[130, 150, 56, 170, -0.35], [205, 95, 58, 200, -0.1], [280, 90, 58, 205, 0.06], [350, 125, 54, 175, 0.25], [430, 300, 52, 150, 1.0]]) { g.save(); g.translate(x, y + h / 2); g.rotate(a); g.beginPath(); g.ellipse(0, 0, w / 2, h / 2 + 20, 0, 0, 7); g.fill(); g.restore(); } });
const shM = new THREE.MeshBasicMaterial({ map: handT, transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false, fog: false });
const handSky = new THREE.Mesh(new THREE.PlaneGeometry(130, 130), shM); handSky.rotation.x = -Math.PI / 2; scene.add(handSky);
const shG = new THREE.MeshBasicMaterial({ map: handT, transparent: true, opacity: 0.5, depthWrite: false });
const handGround = new THREE.Mesh(new THREE.PlaneGeometry(130, 130), shG); handGround.rotation.x = -Math.PI / 2; scene.add(handGround);
const handAt = (x, z) => { handSky.visible = handGround.visible = true; handSky.position.set(x, TOP + 1, z); handGround.position.set(x + 8, 0.45, z + 6); handSky.rotation.z = handGround.rotation.z = 0.3; };
// ---------- peces ----------
function mkFish(col, fin, L, stripe = null) {
  const g = new THREE.Group(); scene.add(g); const f = { g, L };
  const b = bx(0.34 * L, 0.46 * L, 0.72 * L, mat(col)); g.add(b);
  const hd = bx(0.3 * L, 0.38 * L, 0.18 * L, mat(col)); hd.position.z = 0.42 * L; g.add(hd);
  const mouth = bx(0.12 * L, 0.06 * L, 0.03 * L, mat('#7a2a2a')); mouth.position.set(0, -0.07 * L, 0.515 * L); g.add(mouth);
  if (stripe) for (const z of [-0.15, 0.12]) { const s = bx(0.345 * L, 0.465 * L, 0.07 * L, mat(stripe)); s.position.z = z * L; g.add(s); }
  for (const sx of [-1, 1]) { const e = bx(0.03 * L, 0.11 * L, 0.11 * L, mat('#ffffff')); e.position.set(sx * 0.155 * L, 0.06 * L, 0.38 * L); g.add(e);
    const p = bx(0.035 * L, 0.06 * L, 0.06 * L, mat('#111')); p.position.set(sx * 0.165 * L, 0.06 * L, 0.4 * L); g.add(p);
    const sf = bx(0.22 * L, 0.03 * L, 0.14 * L, mat(fin)); sf.position.set(sx * 0.25 * L, -0.12 * L, 0.12 * L); sf.rotation.z = sx * 0.4; g.add(sf); }
  const top = bx(0.05 * L, 0.2 * L, 0.34 * L, mat(fin)); top.position.set(0, 0.31 * L, -0.05 * L); top.rotation.x = -0.25; g.add(top);
  const tail = new THREE.Group(); tail.position.z = -0.36 * L; g.add(tail);
  for (const s of [-1, 1]) { const t = bx(0.05 * L, 0.32 * L, 0.2 * L, mat(fin)); t.position.set(0, s * 0.12 * L, -0.12 * L); t.rotation.x = s * 0.6; tail.add(t); }
  f.tail = tail; return f;
}
const fishAt = (f, x, y, z, ry, t, sp = 1) => { f.g.visible = true; f.g.position.set(x, y + Math.sin(t * 1.7) * 0.25 * sp, z); f.g.rotation.set(0, ry, Math.sin(t * 2.2) * 0.03); f.tail.rotation.y = Math.sin(t * 7 * sp) * 0.45; };
const busF = mkFish('#ff8a2a', '#ffd23f', 14);
const F2 = mkFish('#3d8be0', '#9fd6ff', 11, '#ffffff');
const F3 = mkFish('#ffd23f', '#ff5a5a', 9, '#222222');
const F4 = mkFish('#c86ad8', '#ffb3f0', 16);
const FISH = [busF, F2, F3, F4];
// autobús: número 7 y asiento
for (const sx of [-1, 1]) { const s = signMesh('7', '#ffffff', '#2f6fd6', 2.2, 2.2, 128, 128); s.position.set(sx * 2.42, 0.6, 0.5); s.rotation.y = sx * Math.PI / 2; busF.g.add(s); }
{ const seat = bx(2.6, 0.4, 7, mat('#2f6fd6')); seat.position.set(0, 3.35, -0.6); busF.g.add(seat); }
const busStop = new THREE.Group(); { const p = bx(0.25, 4, 0.25, mat('#555')); p.position.y = 2; busStop.add(p); const s = signMesh('PARADA 7', '#2f6fd6', '#ffffff', 3.4, 1.1); s.position.y = 4.4; busStop.add(s); } add(busStop, -4, 0.3, 6.4);
// ---------- copos de comida ----------
const flakeC = ['#ff8a3a', '#ffcf3a', '#e8463a', '#7ac74f', '#ffb27a'];
const FL = [];
for (let i = 0; i < 70; i++) { const m = bx(1.7 + rnd() * 0.6, 0.14, 2.4 + rnd() * 0.5, mat(flakeC[i % 5], { flatShading: true })); scene.add(m); FL.push({ m, a: rnd() * 2 - 1, b: rnd() * 2 - 1, dl: rnd(), r0: rnd() * 6, sp: 0.8 + rnd() * 0.5 }); }
function flakes(t, t0, cx, cz, R, n = 40, dur = 2.4, y0 = 60, k0 = 0) {
  for (let i = 0; i < n; i++) { const f = FL[(i + k0) % FL.length]; const p = (t - t0 - f.dl * 1.4) / (dur * f.sp);
    const y = p < 0 ? y0 + 20 : Math.max(0.35 + (i % 4) * 0.15, y0 * (1 - p));
    f.m.visible = true; f.m.position.set(cx + f.a * R + Math.sin(t * 2 + f.r0) * 0.8 * (y > 1), y, cz + f.b * R);
    f.m.rotation.set(y > 1 ? Math.sin(t * 3 + f.r0) * 0.5 : 0, f.r0, y > 1 ? Math.cos(t * 2.4 + f.r0) * 0.4 : 0); } }
// pala del panadero
const shovel = new THREE.Group(); { const st = bx(0.18, 3.0, 0.18, mat('#8a5a3a')); st.position.y = -1.0; shovel.add(st); const bl = bx(1.3, 0.1, 1.2, mat('#9aa0a8', { metalness: 0.4 })); bl.position.set(0, -2.55, 0.3); shovel.add(bl);
  const fk = bx(1.1, 0.12, 1.2, mat('#ffcf3a')); fk.position.set(0, -2.45, 0.3); shovel.add(fk); shovel.fk = fk; }
const pile = new THREE.Group(); for (let i = 0; i < 9; i++) { const m = bx(1.8, 0.14, 2.4, mat(flakeC[i % 5])); m.position.set(Math.sin(i * 2.3) * 0.4, 0.1 + i * 0.16, Math.cos(i * 1.7) * 0.4); m.rotation.y = i * 0.7; pile.add(m); } scene.add(pile);
// burbuja del estornudo
const bubbleM = new THREE.MeshStandardMaterial({ color: '#dff7ff', transparent: true, opacity: 0.38, roughness: 0.05, metalness: 0.3, depthWrite: false });
const mkBubble = r => { const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), bubbleM));
  const h = new THREE.Mesh(new THREE.SphereGeometry(r * 0.18, 8, 6), new THREE.MeshBasicMaterial({ color: '#ffffff' })); h.position.set(-r * 0.45, r * 0.5, r * 0.6); g.add(h); scene.add(g); return g; };
const sneezeB = mkBubble(1);
// racimo de burbujas atado a la mochila
const cluster = new THREE.Group();
{ const sm = mat('#ffffff'); for (let i = 0; i < 16; i++) { const a = i * 2.4, r = 0.8 + (i % 3) * 0.7; const b = mkBubble(0.85 + (i % 4) * 0.12); scene.remove(b); b.position.set(Math.cos(a) * r, 9 + Math.sin(i * 1.3) * 1.3, -1.4 + Math.sin(a) * r * 0.7); cluster.add(b); }
  for (let i = 0; i < 6; i++) { const a = i * 1.05; const tx = Math.cos(a) * 1.1, tz = -1.4 + Math.sin(a) * 0.7; const d = new THREE.Vector3(tx, 4.8, tz + 0.2); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, d.length(), 4), sm);
    c.position.set(tx / 2, 4.0 + 2.4, -1.2 + (tz + 1.2) / 2); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); cluster.add(c); } }
// ---------- ojo gigante (al otro lado del cristal) ----------
const SKIN2 = '#f1c79c';
const eye = new THREE.Group(); scene.add(eye);
{ const sk = new THREE.Mesh(new THREE.PlaneGeometry(150, 90), new THREE.MeshStandardMaterial({ color: SKIN2, roughness: 0.8 })); sk.position.z = -4; eye.add(sk);
  const scl = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), mat('#ffffff', { roughness: 0.3 })); scl.scale.set(22, 13, 5); eye.add(scl);
  const iris = new THREE.Mesh(new THREE.CircleGeometry(9, 32), mat('#5a8a3a', { roughness: 0.4 })); iris.position.z = 5.05; eye.add(iris);
  const pup = new THREE.Mesh(new THREE.CircleGeometry(4.6, 32), mat('#0a0a0a', { roughness: 0.2 })); pup.position.z = 5.1; eye.add(pup);
  const hl = new THREE.Mesh(new THREE.CircleGeometry(1.8, 16), new THREE.MeshBasicMaterial({ color: '#ffffff' })); hl.position.set(-3, 3, 5.2); eye.add(hl);
  const lidMm = mat(SKIN2, { roughness: 0.8 }); eye.up_ = bx(50, 30, 12, lidMm); eye.add(eye.up_); eye.dn_ = bx(50, 30, 12, lidMm); eye.add(eye.dn_);
  const lash = bx(48, 1.6, 12.4, mat('#2a1a10')); eye.up_.add(lash); lash.position.y = -15;
  const brow = bx(40, 4, 3, mat('#3a2412')); brow.position.set(0, 26, -2); eye.add(brow);
  eye.traverse(m => { if (m.isMesh) { m.castShadow = false; m.material = new THREE.MeshBasicMaterial({ color: m.material.color, map: m.material.map || null, fog: false }); } }); }
const eyeOpen = k => { eye.visible = true; eye.up_.position.set(0, 15 + 14 * k, 3); eye.dn_.position.set(0, -15 - 13 * k, 3); };
// ---------- personajes ----------
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
kid.body.add(cluster);
const baker = makeChar({ shirt: '#ffffff', pants: '#3a3a5a', hair: 'bun', hairColor: '#ffffff', mustache: true, old: true, scale: 0.78 });
baker.handR.add(shovel); shovel.rotation.x = Math.PI / 2 - 0.3;
const nb = makeChar({ shirt: '#e86fa0', pants: '#3a3a5a', hair: 'long', hairColor: '#6b3f22', lashes: true, scale: 0.72 });
const mayor = makeChar({ shirt: '#6a3a9a', pants: '#222', hair: 'tophat', mustache: true, sash: true, coat: '#3a1f5a', scale: 0.82 });
const r1 = makeChar({ shirt: '#3ecf6a', pants: '#2f4f8f', hair: 'short', hairColor: '#e0b23a', scale: 0.55 });
const r2 = makeChar({ shirt: '#ff5a5a', pants: '#333', hair: 'bun', hairColor: '#2b1a10', lashes: true, scale: 0.55 });
const GIANT = { shirt: '#e8303a', pants: '#2f4f8f', hair: 'cap', capColor: '#2f6fd6', skin: SKIN2 };
const giant = makeChar({ ...GIANT, scale: 42 }); giant.g.traverse(m => { if (m.isMesh) { m.castShadow = false; if (m.material !== giant.faceMat) { const c = m.material.color.clone().multiplyScalar(0.92); m.material = new THREE.MeshBasicMaterial({ color: c, map: m.material.map || null, fog: false }); } } }); giant.faceMat.fog = false;
const boy = makeChar({ ...GIANT, scale: 0.8 });
const mate1 = makeChar({ shirt: '#ffd23f', pants: '#333', hair: 'long', hairColor: '#2b1a10', lashes: true, scale: 0.72 });
const mate2 = makeChar({ shirt: '#3ecf6a', pants: '#2f4f8f', hair: 'short', hairColor: '#111', scale: 0.74 });
const teacher = makeChar({ shirt: '#8a4fb3', pants: '#333', hair: 'bun', hairColor: '#6b3f22', lashes: true, scale: 0.84 });
const vill = [makeChar({ shirt: '#4fb3ff', pants: '#333', hair: 'short', hairColor: '#111', scale: 0.74 }), makeChar({ shirt: '#ff9f1c', pants: '#2f4f8f', hair: 'cap', capColor: '#e8303a', scale: 0.7 }),
  makeChar({ shirt: '#3ecf6a', pants: '#444', hair: 'long', hairColor: '#e0b23a', lashes: true, scale: 0.72 }), makeChar({ shirt: '#ffffff', pants: '#3a3a5a', hair: 'short', hairColor: '#888', mustache: true, old: true, scale: 0.76 })];
// gigante tumbado boca abajo encima del cristal, con la cabeza sobre (x,z)
const HEADY = 4.66;
function giantOver(t, x, z, ps = 'idle', face = 'happy', lift = 24) { const s = giant.g.scale.y;
  put(giant, x, TOP + lift, z - HEADY * s, 0, ps, face, t); giant.g.rotation.set(Math.PI / 2, 0, 0); }
// ---------- aula (fuera de la pecera) ----------
const CX = -3000;
const can = new THREE.Group(); { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.8, 16), mat('#ff8a2a')); can.add(c); const l = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.35, 16), mat('#ffffff')); can.add(l); } can.position.set(0, -0.4, 0.2);
boy.handR.add(can);
const paper = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.8), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, map: cv(256, 320, g => { g.fillStyle = '#fff'; g.fillRect(0, 0, 256, 320);
  g.fillStyle = '#9aa'; for (let y = 40; y < 300; y += 26) g.fillRect(24, y, 150, 6); g.strokeStyle = '#e8303a'; g.lineWidth = 10; g.beginPath(); g.arc(196, 236, 50, 0, 7); g.stroke();
  g.fillStyle = '#e8303a'; g.font = '900 64px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('10', 196, 240); }) }));
paper.position.set(0, -0.5, 0.7); teacher.handR.add(paper);
const miniFl = [];
const CL = {};
{ const r = new THREE.Group(); r.position.set(CX, 0, 0); scene.add(r);
  const m = (o, x, y, z) => { o.position.set(x, y, z); o.receiveShadow = true; r.add(o); return o; };
  m(new THREE.Mesh(new THREE.BoxGeometry(24, 0.1, 22), mat('#c79a62')), 0, 0, -4);
  m(new THREE.Mesh(new THREE.BoxGeometry(24, 9, 0.4), mat('#f6e7c1')), 0, 4.5, -14);
  for (const s of [-1, 1]) m(new THREE.Mesh(new THREE.BoxGeometry(0.4, 9, 22), mat('#f6e7c1')), s * 12, 4.5, -4);
  const bt = cv(512, 256, g => { g.fillStyle = '#2f5a3a'; g.fillRect(0, 0, 512, 256); g.strokeStyle = '#8a5a2a'; g.lineWidth = 16; g.strokeRect(0, 0, 512, 256);
    g.fillStyle = '#ffffff'; g.font = '900 46px Montserrat'; g.textAlign = 'center'; g.fillText('PROYECTO DE', 256, 95); g.fillText('CIENCIAS', 256, 150); g.font = '900 34px Montserrat'; g.fillText('"MI PUEBLO"', 256, 205); });
  m(new THREE.Mesh(new THREE.PlaneGeometry(9, 4.5), new THREE.MeshStandardMaterial({ map: bt })), 0, 5.0, -13.75);
  // mesa
  const tb = bx(6, 0.3, 3.4, mat('#d9a35a')); m(tb, 0, 2.2, -4); for (const [x, z] of [[-2.7, -5.4], [2.7, -5.4], [-2.7, -2.6], [2.7, -2.6]]) m(bx(0.2, 2.2, 0.2, mat('#555')), x, 1.1, z);
  // pecera pequeña
  const AW = 4.2, AH = 2.6, AD = 2.4, AY = 2.35, AZ = -4; CL.aq = [CX, AY, AZ, AW, AH, AD];
  const wat = new THREE.Mesh(new THREE.BoxGeometry(AW - 0.1, AH - 0.3, AD - 0.1), new THREE.MeshStandardMaterial({ color: '#3fa6d9', transparent: true, opacity: 0.35, roughness: 0.1, depthWrite: false })); m(wat, 0, AY + (AH - 0.3) / 2, AZ);
  const gl = new THREE.Mesh(new THREE.BoxGeometry(AW, AH, AD), new THREE.MeshStandardMaterial({ color: '#e8fbff', transparent: true, opacity: 0.12, roughness: 0.05, depthWrite: false })); m(gl, 0, AY + AH / 2, AZ);
  const fr = mat('#15161c'); for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) m(bx(0.08, AH, 0.08, fr), x * AW / 2, AY + AH / 2, AZ + z * AD / 2);
  for (const z of [-1, 1]) { m(bx(AW, 0.08, 0.08, fr), 0, AY + AH, AZ + z * AD / 2); m(bx(AW, 0.1, 0.08, fr), 0, AY + 0.05, AZ + z * AD / 2); }
  for (const x of [-1, 1]) { m(bx(0.08, 0.08, AD, fr), x * AW / 2, AY + AH, AZ); }
  m(bx(AW - 0.1, 0.12, AD - 0.1, mat('#d8cfc0')), 0, AY + 0.06, AZ);
  const hc = ['#f4d58d', '#a8d8ea', '#f7a1c4', '#9ec5ff', '#ffe07a', '#ffb3a7', '#c7e9b0'];
  for (let i = 0; i < 7; i++) for (const s of [-1, 1]) { const h = bx(0.28, 0.28 + (i % 3) * 0.08, 0.26, mat(hc[(i + (s > 0 ? 3 : 0)) % 7])); m(h, -1.5 + i * 0.42, AY + 0.26, AZ + s * 0.45);
    const rf = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.16, 4), mat(roofs[i % 5])); rf.rotation.y = Math.PI / 4; m(rf, -1.5 + i * 0.42, AY + 0.48 + (i % 3) * 0.04, AZ + s * 0.45); }
  m(bx(0.4, 1.5, 0.4, mat('#7b4fb3')), 1.5, AY + 0.85, AZ - 0.7);
  for (let i = 0; i < 8; i++) m(bx(0.08, 0.6 + (i % 3) * 0.3, 0.05, mat('#2fa35a')), -1.9 + i * 0.55, AY + 0.45, AZ + (i % 2 ? 0.95 : -0.95));
  CL.fish = []; for (const [c, x, y] of [['#ff8a2a', -0.8, 1.4], ['#3d8be0', 0.7, 1.9], ['#c86ad8', 1.2, 1.2]]) { const f = bx(0.18, 0.14, 0.3, mat(c)); m(f, x, AY + y, AZ); CL.fish.push(f); }
  const lab = signMesh('MI PUEBLO', '#ffffff', '#2f6fd6', 1.9, 0.45); m(lab, 0, AY + 0.35, AZ + AD / 2 + 0.03);
  for (let i = 0; i < 24; i++) { const f = bx(0.12, 0.02, 0.16, mat(flakeC[i % 5])); r.add(f); miniFl.push({ f, a: rnd() * 2 - 1, b: rnd() * 2 - 1, dl: rnd() }); }
  CL.r = r; }
const miniFlakes = (t, t0) => miniFl.forEach(o => { const p = clamp((t - t0 - o.dl * 0.8) / 1.4); o.f.visible = t > t0 + o.dl * 0.8 - 0.3; const [, AY, AZ, , AH] = CL.aq;
  const y0 = AY + AH + 0.6, y = p <= 0 ? y0 - (t - t0 - o.dl * 0.8 + 0.3) * 0.5 : y0 - p * (AH + 0.4); o.f.position.set(0.9 + o.a * 0.6, Math.max(AY + 0.15, Math.min(y0, y)), AZ + o.b * 0.6); o.f.rotation.set(Math.sin(t * 4 + o.a * 9) * 0.6, o.b * 3, 0); });
// ---------- tiempos ----------
const T = window.TIMING;
const norm = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-zñ0-9]/g, '');
function WT(line, pre, nth = 1) {
  let n = 0; for (const w of T.words) if (w.line === line && norm(w.text).startsWith(norm(pre))) { n++; if (n === nth) return w.start; }
  throw new Error('no word ' + line + ' ' + pre);
}
const LS = i => T.lines[i].start, LE = i => T.lines[i].end;
export const DUR = T.dur + 0.9;

// ---------- ayudas ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const Ez = { io: x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, out: x => 1 - Math.pow(1 - x, 3), lin: x => x,
  back: x => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); } };
const V = (x, y, z) => new THREE.Vector3(x, y, z);
let shake = 0, fx = {};
function cam(lt, d, p0, p1, t0, t1, fov = 50, ease = Ez.io) {
  const k = ease(clamp(lt / d)); const p = p0.clone().lerp(p1, k), t = t0.clone().lerp(t1, k);
  if (shake) { p.x += Math.sin(lt * 53) * shake; p.y += Math.sin(lt * 61 + 1) * shake; t.x += Math.sin(lt * 47 + 2) * shake; }
  camera.position.copy(p); camera.fov = fov; camera.updateProjectionMatrix(); camera.lookAt(t);
  sun.target.position.copy(t); sun.position.copy(t).add(V(40, 80, 30));
  const s = Math.min(200, Math.max(25, p.distanceTo(t) * 0.9)); const sc = sun.shadow.camera; sc.left = -s; sc.right = s; sc.top = s; sc.bottom = -s; sc.far = 400; sc.updateProjectionMatrix();
}
function put(ch, x, y, z, ry, ps, face, t, k) {
  ch.g.visible = true; ch.g.position.set(x, y, z); ch.g.rotation.set(0, ry, 0); pose(ch, ps, t, k);
  let f = face; const i = chars.indexOf(ch);
  if ((f === 'happy' || f === 'determined' || f === 'smug') && ((t * 0.37 + i * 0.13) % 1) < 0.04) f = 'blink';
  ch.setFace(f);
}
const facing = (x, z, tx, tz) => Math.atan2(tx - x, tz - z);
const S = [];
const shot = (s, f) => S.push({ s, f });
const badge = (txt, col, t0) => { fx.badge = { txt, col, t0 }; };
function faceCam(lt, d, ch, x, y, z, ry, d0, d1, side = 0, fov = 45, dy = 0) {
  const hy = y + 4.75 * ch.g.scale.y + dy; const dx = Math.sin(ry), dz = Math.cos(ry); const sx = Math.cos(ry), sz = -Math.sin(ry);
  cam(lt, d, V(x + dx * d0 + sx * side, hy + 0.1, z + dz * d0 + sz * side), V(x + dx * d1 + sx * side, hy, z + dz * d1 + sz * side), V(x, hy, z), V(x, hy, z), fov);
}
const SW = 5.5; // acera
const classroom = () => { water('cls', [60, 200]); };

// 0 · un pez enorme pasa por encima de la calle (gancho)
shot(0, (lt, d, t) => { water(); const x = -16 + lt * 9; fishAt(F4, x, 12, 0, Math.PI / 2, t); put(kid, -6, 0.3, SW, 2.6, 'lookUp', 'shock', t);
  cam(lt, d, V(-2, 1.6, 12), V(-2.5, 2.0, 11), V(-6, 9, -2), V(-5, 11, -2), 55); });
// 1 · vista aérea: el pueblo bajo el agua
shot(WT(0, 'dentro') - 0.05, (lt, d, t) => { water(); fishAt(F2, 30 - lt * 8, 40, -6, -Math.PI / 2, t); fishAt(F3, -20 + lt * 6, 30, 12, Math.PI / 2, t);
  cam(lt, d, V(0, 70, 60), V(0, 64, 52), V(0, 0, -5), V(0, 0, -5), 50); });
// 2 · ¡una pecera gigante! (esquina del cristal)
shot(WT(0, 'pecera') - 0.15, (lt, d, t) => { water(); badge('UNA PECERA GIGANTE', '#ffd23f', WT(0, 'pecera')); fishAt(F4, -60 + lt * 6, 60, 40, Math.PI / 2 + 0.3, t);
  cam(lt, d, V(X0 + 6, 150, Z1 - 6), V(X0 + 9, 140, Z1 - 9), V(10, 20, -10), V(15, 20, -10), 55); });
// 3 · el cielo es de cristal
shot(LS(1), (lt, d, t) => { water(); badge('CIELO DE CRISTAL', '#ffffff', WT(1, 'cristal')); fishAt(F2, 10 + lt * 7, 90, -10, Math.PI / 2, t);
  cam(lt, d, V(0, 2, 6), V(0, 2, 6), V(0, 60, -20), V(6, 70, -40), 60); });
// 4 · cada mañana a las ocho
shot(WT(1, 'cada') - 0.1, (lt, d, t) => { water('waterAm'); badge('8:00', '#ffd23f', WT(1, 'ocho')); vill.forEach((v, i) => put(v, -14 + i * 3.2, 0.3, -SW + (i % 2) * 0.6, 0.3 - i * 0.2, 'lookUp', 'meh', t + i));
  cam(lt, d, V(-9, 2.4, 6), V(-9.5, 2.6, 4.5), V(-9, 3.4, -6), V(-9, 4.2, -6), 50); });
// 5 · llueve comida del techo
shot(WT(1, 'llueve') - 0.15, (lt, d, t) => { water('waterAm'); flakes(t, WT(1, 'llueve') - 0.4, -10, 0, 14, 50, 2.2, 45); fx.boom = WT(1, 'comida'); badge('¡COMIDA!', '#ffd23f', WT(1, 'comida'));
  vill.forEach((v, i) => put(v, -14 + i * 3.2, 0.3, -SW + (i % 2) * 0.6, 0.3 - i * 0.2, 'armsUp', 'shock', t + i));
  cam(lt, d, V(-10, 2.0, 12), V(-10, 3.0, 11), V(-10, 14, -4), V(-10, 8, -4), 52); });
// 6 · copos del tamaño de una puerta
shot(LS(2), (lt, d, t) => { water('waterAm'); const tl = WT(2, 'puerta') - 0.35; const y = Math.max(0, 18 * (1 - clamp((t - tl + 0.9) / 0.9)));
  const f = FL[0]; f.m.visible = true; f.m.position.set(-42 + 2.6, 1.35 + y, 13 - 4.2); f.m.rotation.set(Math.PI / 2, 0, 0.05 + y * 0.03); fx.pop = tl;
  badge('TAMAÑO PUERTA', '#ffd23f', WT(2, 'puerta')); put(kid, -42 + 4.6, 0.3, 8.6, -0.9, 'idle', t > tl ? 'shock' : 'meh', t);
  cam(lt, d, V(-38.5, 3.0, 1.5), V(-38.8, 2.8, 2.5), V(-41, 2.2, 9.5), V(-41, 2.0, 9.5), 50); });
// 7 · el panadero ya no hornea
const BKX = -24, BKZ = -8.2;
shot(WT(2, 'panadero') - 0.1, (lt, d, t) => { water('water'); put(baker, BKX + 1.5, 0.3, BKZ + 1.2, 0, 'chest', 'smug', t); shovel.visible = false;
  badge('NO HORNEA', '#ffffff', WT(2, 'hornea')); cam(lt, d, V(BKX + 6, 3.0, BKZ + 10), V(BKX + 5, 3.4, BKZ + 9), V(BKX + 0.8, 4.0, BKZ), V(BKX + 0.8, 4.4, BKZ), 50); });
// 8 · los recoge con una pala
shot(WT(2, 'recoge') - 0.1, (lt, d, t) => { water('water'); const sw = Math.sin(t * 5); put(baker, BKX + 2, 0.3, BKZ + 3, Math.PI / 2 + 0.3, 'hold', 'happy', t); shovel.visible = true; baker.armR.rotation.x = -1.0 + sw * 0.25; baker.armL.rotation.x = -1.0 + sw * 0.25;
  pile.visible = true; pile.position.set(BKX - 1.5, 0.3, BKZ + 2.2); for (let i = 0; i < 8; i++) { const f = FL[i]; f.m.visible = true; f.m.position.set(BKX + 5 + (i % 4) * 2.1, 0.3 + (i > 3) * 0.2, BKZ + 3 + (i % 2 ? 1.5 : -1)); f.m.rotation.set(0, i, 0); }
  fx.pop = WT(2, 'pala'); badge('PALA', '#ffd23f', WT(2, 'pala')); cam(lt, d, V(BKX + 9, 3.4, BKZ + 13), V(BKX + 8, 3.4, BKZ + 12.3), V(BKX + 3.5, 2.6, BKZ + 3), V(BKX + 3.5, 2.6, BKZ + 3), 50); });
// 9 · los peces son como autobuses
shot(LS(3), (lt, d, t) => { water(); const x = -26 + lt * 9; fishAt(busF, x, 4.2, 1.5, Math.PI / 2, t); put(r1, 5, 0.3, SW + 0.8, Math.PI, 'wave', 'happy', t); put(r2, 7.2, 0.3, SW + 0.7, Math.PI, 'idle', 'happy', t);
  badge('AUTOBUSES', '#ffd23f', WT(3, 'autobuses')); cam(lt, d, V(10, 3.0, 8.2), V(9.5, 3.2, 8.0), V(x, 4.5, 1), V(x + 1.5, 4.5, 1), 50); });
// 10 · el de la línea siete te lleva al cole
shot(WT(3, 'el') - 0.05, (lt, d, t) => { water(); const x = 2 + lt * 7; fishAt(busF, x, 4.2, 1.5, Math.PI / 2, t); busF.g.add(kid.g); busF.g.add(r1.g); busF.g.add(r2.g);
  [[kid, 1.2, 'wave', 'happy'], [r1, -1.6, 'cheer', 'happy'], [r2, -3.8, 'idle', 'happy']].forEach(([c, z, ps, f], i) => { put(c, 0, 3.4, z, 0, ps, f, t + i); c.legL.rotation.x = -1.4; c.legR.rotation.x = -1.4; });
  badge('LÍNEA 7', '#ffd23f', WT(3, 'linea')); cam(lt, d, V(x + 9, 7.5, 9), V(x + 9.5, 7.5, 8), V(x, 6.5, 1.5), V(x + 1, 6.5, 1.5), 50); });
// 11 · y si estornudas...
const NBX = 18, NBZ = SW + 0.8;
shot(LS(4), (lt, d, t) => { water(); const ts = WT(4, 'estornudas') + 0.25; put(nb, NBX, 0.3, NBZ, -0.3, 'idle', t < ts ? 'meh' : 'shout', t); if (t > ts) { nb.headG.rotation.x = 0.35; nb.body.rotation.x = 0.12; }
  shake = t > ts && t < ts + 0.3 ? 0.03 : 0; fx.pop = ts; faceCam(lt, d, nb, NBX, 0.3, NBZ, -0.3, 4.8, 4.2, 0.2, 46, -0.5); });
// 12 · te sale una burbuja
shot(WT(4, 'te') - 0.05, (lt, d, t) => { water(); put(nb, NBX, 0.3, NBZ, -0.3, 'shrug', 'shock', t); const k = Ez.back(clamp(lt / 0.5)); sneezeB.visible = true; sneezeB.scale.setScalar(0.2 + 0.9 * k);
  const hy = 0.3 + 4.4 * 0.72; sneezeB.position.set(NBX + Math.sin(-0.3) * 1.6, hy + 0.4 + lt * 0.6, NBZ + Math.cos(-0.3) * 1.6); badge('¡BURBUJA!', '#ffd23f', WT(4, 'burbuja'));
  cam(lt, d, V(NBX - 3.2, 3.4, NBZ - 6.5), V(NBX - 2.6, 3.6, NBZ - 5.8), V(NBX - 0.3, 3.4, NBZ + 0.5), V(NBX - 0.3, 3.8, NBZ + 0.5), 48); });
// 13 · que sube hasta el cielo
shot(WT(4, 'que') - 0.05, (lt, d, t) => { water(); put(nb, NBX, 0.3, NBZ, -0.3, 'lookUp', 'shock', t); const y = 5 + lt * lt * 22; sneezeB.visible = true; sneezeB.scale.setScalar(1.8); sneezeB.position.set(NBX - 0.5, y, NBZ + 1.5);
  cam(lt, d, V(NBX + 1.5, 1.2, NBZ + 7), V(NBX + 1.5, 1.5, NBZ + 7), V(NBX - 0.5, 5, NBZ + 1.5), V(NBX - 0.5, Math.max(5, y), NBZ + 1.5), 58, Ez.lin); });
// 14 · pero cada tarde una sombra enorme
shot(LS(5), (lt, d, t) => { water('waterEve'); const hx = -50 + lt * 30; handAt(hx, -25); hemi.intensity *= 0.85;
  badge('CADA TARDE', '#ffffff', WT(5, 'cada')); cam(lt, d, V(5, 1.5, 9), V(5, 1.6, 9), V(-10, 60, -30), V(-5, 70, -35), 62); });
// 15 · pasa por encima del pueblo (aéreo)
shot(WT(5, 'sombra') - 0.1, (lt, d, t) => { water('waterEve'); const hx = -40 + lt * 26; handAt(hx, -6); badge('UNA SOMBRA', '#ffd23f', WT(5, 'sombra'));
  vill.forEach((v, i) => put(v, -10 + i * 6, 0.3, (i % 2 ? SW : -SW), i * 1.3, 'lookUp', 'scared', t)); fx.boom = WT(5, 'enorme');
  cam(lt, d, V(10, 62, 55), V(8, 58, 50), V(0, 0, -4), V(2, 0, -4), 50); });
// 16 · son nubes
const MX = 76, MZ = -18;
shot(LS(6) - 0.1, (lt, d, t) => { water('waterEve'); put(mayor, MX, 0.3, MZ, 0.2, 'hips', 'smug', t); badge('"SON NUBES"', '#ffffff', WT(6, 'nubes'));
  faceCam(lt, d, mayor, MX, 0.3, MZ, 0.2, 4.0, 3.3, 0.3, 46, -0.4); });
// 17 · al otro lado no hay nada
shot(WT(6, 'al') - 0.1, (lt, d, t) => { water('waterEve'); put(mayor, MX, 0.3, MZ, 0.5, 'point', 'angry', t); mayor.armR.rotation.x = -2.6;
  put(kid, MX + 4, 0.3, MZ + 5, facing(MX + 4, MZ + 5, MX, MZ), 'idle', 'meh', t); badge('NO HAY NADA', '#ffd23f', WT(6, 'nada'));
  cam(lt, d, V(MX + 8.5, 2.2, MZ + 12), V(MX + 7.5, 2.4, MZ + 11), V(MX + 1.2, 4.2, MZ + 1), V(MX + 1.5, 4.6, MZ + 1), 50); });
// 18 · eso dice el alcalde (el niño no se lo cree)
shot(LS(7), (lt, d, t) => { water('waterEve'); const kx = MX + 4, kz = MZ + 5, ry = facing(kx, kz, MX, MZ) + 0.6; put(kid, kx, 0.3, kz, ry, 'idle', 'smug', t); kid.headG.rotation.y = -0.5;
  faceCam(lt, d, kid, kx, 0.3, kz, ry, 3.0, 2.5, -0.3, 46, -0.3); });
// 19 · así que até cien burbujas a mi mochila
const KX = 60, KZ = -2;
shot(WT(7, 'asi') - 0.1, (lt, d, t) => { water(); put(kid, KX, 0.3, KZ, 0.5, 'idle', 'determined', t); cluster.visible = true; const k = Ez.back(clamp((t - WT(7, 'cien') + 0.2) / 0.5)); cluster.scale.setScalar(Math.max(0.05, k));
  badge('100 BURBUJAS', '#ffd23f', WT(7, 'cien')); fx.pop = WT(7, 'cien'); cam(lt, d, V(KX + 2, 4.5, KZ - 9), V(KX + 1.4, 5.5, KZ - 8.2), V(KX, 4.0, KZ), V(KX, 4.8, KZ), 50); });
// 20 · y subí
shot(WT(7, 'subi') - 0.25, (lt, d, t) => { water(); const y = 0.3 + Math.max(0, lt - 0.15) * Math.max(0, lt - 0.15) * 5; put(kid, KX, y, KZ, 0.5, 'hang', 'shock', t); cluster.visible = true;
  cam(lt, d, V(KX + 5, 1.5, KZ + 7), V(KX + 5, 2.5, KZ + 7), V(KX, 3, KZ), V(KX, 3 + y, KZ), 50); });
// 21 · más alto que la alcaldía
shot(LS(8), (lt, d, t) => { water(); const y = 128 + lt * 9; put(kid, KX + 14, y, -16, 0.2, 'hang', 'happy', t); cluster.visible = true; badge('MÁS ALTO QUE LA ALCALDÍA', '#ffd23f', WT(8, 'alcaldia'));
  cam(lt, d, V(KX + 24, y - 4, 10), V(KX + 23, y - 1, 9), V(KX + 16, y + 1, -20), V(KX + 16, y + 3, -20), 55); });
// 22 · más alto que los peces
shot(WT(8, 'mas', 2) - 0.1, (lt, d, t) => { water(); const y = 150 + lt * 5; put(kid, KX + 14, y, -16, 0.2, 'hang', 'happy', t); cluster.visible = true; fishAt(F4, KX + 30 - lt * 10, 130, -14, -Math.PI / 2, t); fishAt(F2, KX + 4 + lt * 6, 124, -24, Math.PI / 2, t);
  badge('MÁS ALTO QUE LOS PECES', '#ffd23f', WT(8, 'peces')); cam(lt, d, V(KX + 18, y + 12, -6), V(KX + 18, y + 13, -7), V(KX + 14, 126, -16), V(KX + 14, 128, -16), 55); });
// 23 · hasta tocar el cristal
const GX = KX + 14, GZ = -16;
shot(WT(8, 'hasta') - 0.1, (lt, d, t) => { water(); const k = Ez.out(clamp(lt / 0.8)); const y = TOP - 6.2 - (1 - k) * 4; put(kid, GX, y, GZ, 0.2, 'armsUp', 'shock', t); cluster.visible = true;
  cluster.position.set(0, -2.2, -0.6); fx.ding = WT(8, 'cristal'); badge('EL CRISTAL', '#ffffff', WT(8, 'cristal'));
  cam(lt, d, V(GX + 6, TOP - 9, GZ + 9), V(GX + 5, TOP - 8.5, GZ + 8), V(GX, TOP - 3, GZ), V(GX, TOP - 2, GZ), 52); });
// 24 · estaba frío
shot(LS(9), (lt, d, t) => { water(); put(kid, GX, TOP - 6.2, GZ, 0.2, 'armsUp', 'scared', t); cluster.visible = true; cluster.position.set(0, -2.2, -0.6); badge('FRÍO', '#9fe8ff', WT(9, 'frio'));
  cam(lt, d, V(GX + 2.5, TOP - 2.5, GZ + 5), V(GX + 2.2, TOP - 2.3, GZ + 4.4), V(GX, TOP - 1.8, GZ), V(GX, TOP - 1.6, GZ), 50); });
// 25 · al otro lado se abrió un ojo
const eyeUp = (t, k) => { eye.position.set(GX, TOP + 6, GZ - 4); eye.rotation.set(Math.PI / 2, 0, 0); eyeOpen(k); };
shot(WT(9, 'entonces') - 0.1, (lt, d, t) => { water(); put(kid, GX, TOP - 6.2, GZ, 0.2, 'armsUp', t > WT(9, 'ojo') ? 'scared' : 'meh', t); cluster.visible = true; cluster.position.set(0, -2.2, -0.6);
  const to = WT(9, 'abrio') - 0.1; eyeUp(t, Ez.out(clamp((t - to) / 0.5))); badge('UN OJO', '#ffd23f', WT(9, 'ojo'));
  cam(lt, d, V(GX + 10, TOP - 22, GZ + 26), V(GX + 11, TOP - 24, GZ + 29), V(GX, TOP, GZ - 4), V(GX, TOP + 1, GZ - 4), 60); });
shot(WT(9, 'gigante') - 0.1, (lt, d, t) => { water(); put(kid, GX, TOP - 6.2, GZ, 0.2, 'armsUp', 'scared', t); cluster.visible = true; cluster.position.set(0, -2.2, -0.6); eyeUp(t, 1);
  eye.children[2].position.x = eye.children[3].position.x = Math.sin(t * 3) * 3; fx.boom = WT(9, 'gigante'); shake = lt < 0.5 ? 0.08 : 0; badge('¡GIGANTE!', '#ffd23f', WT(9, 'gigante'));
  cam(lt, d, V(GX + 3, TOP - 40, GZ + 30), V(GX + 3, TOP - 46, GZ + 34), V(GX, TOP + 6, GZ - 4), V(GX, TOP + 6, GZ - 4), 60); });
// 26 · detrás del ojo había una cara
shot(LS(10), (lt, d, t) => { water(); put(kid, GX, TOP - 6.2, GZ, 0.2, 'armsUp', 'scared', t); cluster.visible = true; cluster.position.set(0, -2.2, -0.6); giantOver(t, GX, GZ - 30, 'idle', 'happy', 34);
  badge('UNA CARA', '#ffffff', WT(10, 'cara')); cam(lt, d, V(GX + 20, TOP - 120, GZ + 50), V(GX + 24, TOP - 130, GZ + 60), V(GX, TOP + 10, GZ - 40), V(GX, TOP + 10, GZ - 40), 60); });
// 27 · con gorra
shot(WT(10, 'con') - 0.1, (lt, d, t) => { water(); giantOver(t, GX, GZ - 30, 'idle', 'happy', 34); badge('CON GORRA', '#ffd23f', WT(10, 'gorra'));
  cam(lt, d, V(GX + 30, TOP - 70, GZ + 40), V(GX + 26, TOP - 66, GZ + 36), V(GX, TOP + 20, GZ - 15), V(GX, TOP + 20, GZ - 15), 55); });
// 28 · era un niño
shot(WT(10, 'era') - 0.1, (lt, d, t) => { water(); giantOver(t, GX, GZ - 30, 'idle', 'grin', 34); kid.g.visible = false; badge('¡UN NIÑO!', '#ffd23f', WT(10, 'nino')); fx.ding = WT(10, 'nino');
  cam(lt, d, V(GX + 22, TOP - 95, GZ - 10), V(GX + 20, TOP - 85, GZ - 14), V(GX, TOP + 10, GZ - 30), V(GX, TOP + 10, GZ - 30), 55); });
// 29 · ¡mirad, se mueve! (en el aula)
const [, AY, AZ] = CL.aq || [0, 2.35, -4];
shot(LS(11) - 0.1, (lt, d, t) => { classroom(); put(boy, CX + 0.6, 0, AZ + 3.0, Math.PI - 0.1, 'point', 'grin', t); boy.armR.rotation.x = -1.9; can.visible = false;
  put(mate1, CX - 3.2, 0, AZ + 2.4, Math.PI * 0.75, 'idle', 'shock', t); put(mate2, CX + 3.6, 0, AZ + 2.0, -Math.PI * 0.7, 'idle', 'happy', t);
  cam(lt, d, V(CX - 0.4, 3.4, AZ - 3.2), V(CX - 0.2, 3.5, AZ - 2.9), V(CX + 0.6, 3.6, AZ + 3), V(CX + 0.6, 3.7, AZ + 3), 55); });
// 30 · ¡este es mi pueblo!
shot(WT(11, 'este') - 0.1, (lt, d, t) => { classroom(); put(boy, CX + 0.6, 0, AZ + 3.0, Math.PI, 'cheer', 'grin', t); can.visible = false; put(mate1, CX - 3.2, 0, AZ + 2.4, Math.PI * 0.75, 'idle', 'happy', t); put(mate2, CX + 3.6, 0, AZ + 2.0, -Math.PI * 0.7, 'wave', 'happy', t);
  badge('"¡MI PUEBLO!"', '#ffd23f', WT(11, 'pueblo')); cam(lt, d, V(CX + 2.5, 4.5, AZ + 10), V(CX + 2, 4.3, AZ + 9), V(CX, 3, AZ), V(CX, 3, AZ), 50); });
// 31 · vivíamos en su clase
shot(LS(12), (lt, d, t) => { classroom(); put(boy, CX + 0.6, 0, AZ + 3.0, Math.PI, 'idle', 'happy', t); can.visible = false; put(mate1, CX - 3.2, 0, AZ + 2.4, Math.PI * 0.75, 'idle', 'happy', t); put(mate2, CX + 3.6, 0, AZ + 2.0, -Math.PI * 0.7, 'idle', 'happy', t);
  put(teacher, CX - 5.5, 0, -10, 0.4, 'point', 'happy', t); badge('EN SU CLASE', '#ffd23f', WT(12, 'clase'));
  cam(lt, d, V(CX + 4, 7.5, 12), V(CX + 3, 7.0, 10.5), V(CX, 2.5, -5), V(CX, 2.5, -5), 50); });
// 32 · éramos su trabajo del cole
shot(WT(12, 'eramos') - 0.1, (lt, d, t) => { classroom(); badge('TRABAJO DEL COLE', '#ffd23f', WT(12, 'trabajo')); CL.fish.forEach((f, i) => f.position.x = Math.sin(t * 0.8 + i * 2) * 1.5);
  cam(lt, d, V(CX - 0.8, AY + 1.3, AZ + 4.2), V(CX - 0.4, AY + 1.2, AZ + 3.6), V(CX, AY + 0.9, AZ), V(CX, AY + 0.8, AZ), 50); });
// 33 · y la comida de cada mañana era él
shot(WT(12, 'y') - 0.05, (lt, d, t) => { classroom(); put(boy, CX + 1.6, 0, AZ + 2.4, Math.PI + 0.3, 'idle', 'happy', t); can.visible = true; boy.armR.rotation.x = -1.6; boy.armR.rotation.z = -0.25 + Math.sin(t * 10) * 0.08; can.rotation.x = 2.2;
  miniFlakes(t, WT(12, 'comida') - 0.2); badge('ERA ÉL', '#ffd23f', WT(12, 'el'));
  cam(lt, d, V(CX - 1.5, AY + 1.6, AZ + 3.2), V(CX - 1.2, AY + 1.8, AZ + 2.8), V(CX + 0.9, AY + 1.8, AZ), V(CX + 0.9, AY + 2.2, AZ), 52); });
// 34 · ese día sacó un diez
shot(LS(13), (lt, d, t) => { classroom(); put(teacher, CX - 1.5, 0, AZ + 3.8, Math.PI / 2 + 0.3, 'pointFwd', 'happy', t); paper.visible = true; put(boy, CX + 1.4, 0, AZ + 4.2, -Math.PI / 2 + 0.2, 'cheer', 'grin', t); can.visible = false;
  fx.stamp = WT(13, 'diez'); fx.stampTxt = '10'; cam(lt, d, V(CX, 3.6, AZ + 12), V(CX, 3.7, AZ + 10.5), V(CX, 3.4, AZ + 4), V(CX, 3.5, AZ + 4), 50); });
// 35 · y para celebrarlo
shot(WT(13, 'y') - 0.05, (lt, d, t) => { classroom(); put(boy, CX + 1.2, 0, AZ + 2.4, Math.PI + 0.2, 'idle', 'grin', t); can.visible = true; boy.armR.rotation.x = -1.7; boy.armR.rotation.z = Math.sin(t * 14) * 0.15; can.rotation.x = 2.4;
  miniFlakes(t, LS(13) + 1); faceCam(lt, d, boy, CX + 1.2, 0, AZ + 2.4, Math.PI + 0.2, 3.5, 3.0, 0.6, 50, -0.3); });
// 36 · nos echó doble ración
shot(WT(13, 'doble') - 0.25, (lt, d, t) => { water('water'); flakes(t, WT(13, 'doble') - 1.0, 0, 0, 18, 70, 2.0, 50); badge('¡DOBLE RACIÓN!', '#ffd23f', WT(13, 'doble')); fx.boom = WT(13, 'racion');
  vill.forEach((v, i) => put(v, -8 + i * 4, 0.3, (i % 2 ? SW : -SW) * 0.8, i * 1.4, 'cheer', 'happy', t + i)); put(baker, 10, 0.3, -3, 0.4, 'armsUp', 'shock', t); shovel.visible = true;
  cam(lt, d, V(-13, 3.5, 2), V(-12, 4.5, 1.5), V(4, 7, 0), V(4, 9, 0), 58); });
// 37 · ahora, cuando saludo al cielo
shot(LS(14), (lt, d, t) => { water(); put(kid, 80, 0.3, 14, Math.PI, 'wave', 'happy', t); badge('SALUDO AL CIELO', '#ffffff', WT(14, 'saludo'));
  cam(lt, d, V(82, 1.5, 22), V(81.5, 1.8, 21), V(79, 6, 8), V(79, 8, 6), 55); });
// 38 · el cielo me saluda
shot(WT(14, 'el') - 0.1, (lt, d, t) => { water(); giantOver(t, 80, -40, 'wave', 'grin', 30); put(kid, 80, 0.3, 14, Math.PI, 'wave', 'happy', t); fx.ding = WT(14, 'saluda');
  cam(lt, d, V(80, 2.0, 30), V(80, 2.5, 30), V(80, 40, 0), V(80, 90, -30), 70); });
// 39 · dale like y suscríbete
shot(LS(15), (lt, d, t) => { water(); put(kid, 80, 0.3, 14, 0, 'wave', 'happy', t); fx.sub = WT(15, 'suscribete'); faceCam(lt, d, kid, 80, 0.3, 14, 0, 3.6, 3.0, 0, 48, -0.4); });
// 40 · o mañana el de la pecera eres tú
shot(WT(15, 'o') - 0.05, (lt, d, t) => { water(); put(kid, 80, 0.3, 14, 0, 'pointFwd', t > WT(15, 'eres') ? 'wink' : 'happy', t); 
  fx.boom = WT(15, 'tu'); cam(lt, d, V(80, 3.2, 21), V(80, 3.0, 18.5), V(80, 3.4, 14), V(80, 3.2, 14), 55); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);
// ---------- subtítulos ----------
const KEY = new Set(['pueblo', 'pecera', 'gigante', 'cristal', 'ocho', 'comida', 'techo', 'copos', 'puerta', 'panadero', 'pala', 'peces', 'autobuses', 'siete', 'cole', 'estornudas', 'burbuja', 'cielo', 'sombra', 'enorme', 'nubes', 'nada', 'alcalde', 'cien', 'burbujas', 'mochila', 'subi', 'alcaldia', 'frio', 'ojo', 'cara', 'gorra', 'nino', 'mueve', 'clase', 'trabajo', 'el', 'diez', 'doble', 'racion', 'saluda', 'like', 'suscribete', 'tu'])
const chunks = [];
{ let cur = null;
  T.words.forEach((w, i) => { const nx = T.words[i + 1];
    if (!cur) cur = { words: [w], s: w.start, line: w.line };
    else cur.words.push(w);
    const len = cur.words.map(x => x.text).join(' ').length;
    const end = !nx || nx.line !== w.line || cur.words.length >= 2 || len + (nx ? nx.text.length : 0) > 11 || (nx.start - w.end) > 0.18;
    if (end) { cur.e = nx && nx.line === w.line ? nx.start : w.end + 0.25; chunks.push(cur); cur = null; } });
  chunks.forEach((c, i) => { const n = chunks[i + 1]; if (n && n.s - c.e < 0.35) c.e = n.s; }); }
function drawText(txt, x, y, size, fill, stroke = '#000', sw = 0.17) {
  ctx.font = `900 ${size}px Montserrat`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.lineWidth = size * sw; ctx.strokeStyle = stroke; ctx.strokeText(txt, x, y); ctx.fillStyle = fill; ctx.fillText(txt, x, y);
}
function drawSubs(t) {
  const c = chunks.find(c => t >= c.s - 0.04 && t < c.e); if (!c) return;
  const k = clamp((t - c.s + 0.04) / 0.14); const sc = k < 1 ? 0.7 + 0.45 * Ez.back(k) * 0.8 : 1;
  const sz = W * 0.088; const words = c.words.map(w => w.text.toUpperCase().replace(/[.,:;!?¡¿"…]/g, ''));
  ctx.save(); ctx.translate(W / 2, H * 0.70); ctx.scale(sc, sc);
  ctx.font = `900 ${sz}px Montserrat`; const sp = sz * 0.28;
  const ws = words.map(w => ctx.measureText(w).width); const tot = ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1);
  let x = -tot / 2; ctx.shadowColor = 'rgba(0,0,0,0.35)'; ctx.shadowOffsetY = sz * 0.06;
  words.forEach((w, i) => { const key = KEY.has(norm(w)); drawText(w, x + ws[i] / 2, 0, sz, key ? '#ffb21a' : '#ffffff'); x += ws[i] + sp; });
  ctx.restore();
}
function rrect(x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
function overlays(t) {
  if (fx.badge && t >= fx.badge.t0 - 0.05) { const b = fx.badge; const k = Ez.back(clamp((t - b.t0 + 0.05) / 0.3));
    ctx.save(); ctx.translate(W / 2, H * 0.16); ctx.scale(k, k); ctx.font = `900 ${W * 0.072}px Montserrat`;
    const tw = ctx.measureText(b.txt).width + W * 0.1; const fit = Math.min(1, W * 0.94 / tw); ctx.scale(fit, fit);
    ctx.fillStyle = 'rgba(25,12,50,0.82)'; rrect(-tw / 2, -W * 0.075, tw, W * 0.15, W * 0.04); ctx.fill();
    drawText(b.txt, 0, 4, W * 0.072, b.col, '#000', 0.12); ctx.restore(); }
  if (fx.sub != null && t > fx.sub - 0.1) { const k = Ez.back(clamp((t - fx.sub + 0.1) / 0.35)); ctx.save(); ctx.translate(W / 2, H * 0.80); ctx.scale(k, k);
    ctx.fillStyle = '#ffffff'; rrect(-W * 0.33, -W * 0.08, W * 0.66, W * 0.16, W * 0.035); ctx.fill();
    ctx.fillStyle = '#e8303a'; rrect(-W * 0.31, -W * 0.065, W * 0.62, W * 0.13, W * 0.03); ctx.fill();
    ctx.font = `900 ${W * 0.068}px Montserrat`; ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('SUSCRÍBETE', 0, 4); ctx.restore(); }
  if (fx.stamp != null && t > fx.stamp) { const k = clamp((t - fx.stamp) / 0.22); const sc = 2.2 - 1.2 * Ez.out(k); ctx.save(); ctx.translate(W * 0.5, H * 0.42); ctx.rotate(-0.22); ctx.scale(sc, sc); ctx.globalAlpha = 0.25 + 0.75 * k;
    ctx.strokeStyle = '#e8303a'; ctx.lineWidth = W * 0.03; ctx.beginPath(); ctx.arc(0, 0, W * 0.22, 0, 7); ctx.stroke(); ctx.font = `900 ${W * 0.34}px Montserrat`; ctx.fillStyle = '#e8303a'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(fx.stampTxt || '0', 0, W * 0.02); ctx.restore(); }
  if (fx.flash) { ctx.fillStyle = `rgba(255,255,255,${fx.flash})`; ctx.fillRect(0, 0, W, H); }
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.28)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

// ---------- render ----------
export const events = [];
function reset() {
  chars.forEach(c => { c.g.visible = false; c.body.rotation.set(0, 0, 0); c.body.position.set(0, 0, 0); c.headG.rotation.set(0, 0, 0); if (c.g.parent !== scene) scene.add(c.g); });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon', 'tinySign', 'tooth', 'crate']) if (props[k]) props[k].visible = false;
  FISH.forEach(f => f.g.visible = false); FL.forEach(f => f.m.visible = false); miniFl.forEach(o => o.f.visible = false);
  for (const o of [pile, sneezeB, cluster, eye, handSky, handGround]) o.visible = false;
  cluster.position.set(0, 0, 0); cluster.scale.setScalar(1); shovel.visible = true; can.visible = false; paper.visible = false;
  eye.rotation.set(0, 0, 0);
  tower.set(0); shake = 0; fx = {}; camera.far = 30000;
}
window.renderAt = (t, q = 0.9) => {
  reset(); const s = S.find(s => t >= s.s && t < s.e) || S[S.length - 1];
  waveWeeds(t); ambient(t);
  s.f(t - s.s, s.e - s.s, t);
  renderer.render(scene, camera);
  ctx.drawImage(renderer.domElement, 0, 0); drawSubs(t); overlays(t);
  return q ? out.toDataURL('image/jpeg', q) : null;
};
window.soundEvents = () => {
  const ev = [];
  S.forEach((s, i) => { reset(); s.f(0.01, s.e - s.s, s.s + 0.01); if (fx.pop) ev.push(['pop', fx.pop]); if (fx.boom) ev.push(['boom', fx.boom]); if (fx.ding) ev.push(['ding', fx.ding]); if (fx.pop2) ev.push(['pop', fx.pop2]); if (fx.sub) ev.push(['ding', fx.sub]); ev.push(['cut', s.s, i]); });
  return ev;
};
window.DUR = DUR; window.SHOTS = S.map(s => [s.s, s.e]);
window.READY = true;
