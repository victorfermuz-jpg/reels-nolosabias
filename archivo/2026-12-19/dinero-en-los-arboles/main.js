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

// ---------- pueblo ----------
const fh = 4.2;
const HN = {}, HS = {};
const north = [[-48, 2, '#f4d58d'], [-36, 2, '#a8d8ea'], [-24, 3, '#e8f4f8'], [-12, 2, '#c7e9b0'], [0, 2, '#f7a1c4'], [12, 2, '#9ec5ff'], [24, 3, '#ffe07a'], [36, 3, '#ffb3a7'], [48, 2, '#d3b8ff'], [-60, 3, '#ffd1a1']];
const roofs = ['#c94b4b', '#3d6fb6', '#2f8a5a', '#8a4fb3', '#d9822b'];
for (const [x, f, c] of north) HN[x] = makeHouse({ x, z: -13, floors: f, wall: c, fh, w: 8, d: 7, roof: roofs[Math.abs(x / 12) % 5 | 0] });
const south = [[-54, 3], [-42, 3], [-30, 3], [-18, 2], [-6, 3], [6, 3], [18, 4], [30, 3], [42, 2], [54, 3]];
const scol = ['#ffcf9e', '#b5e3d8', '#f6b8c8', '#d8e2a5', '#c6c1ff', '#ffe39a', '#a9d4ff', '#f7c0a0', '#cfe8b0', '#e7c6ff'];
south.forEach(([x, f], i) => { HS[x] = makeHouse({ x, z: 13, rot: Math.PI, floors: f, wall: scol[i], fh, w: 8, d: 7, roof: roofs[(i + 2) % 5] }); });
buildTown();

props.dentSign.visible = false; props.tooth.visible = false; props.dentSign.position.set(0, -50, 0); props.tooth.position.set(0, -50, 0);
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.7, ...o });
const bx = (w, h, d, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = true; b.receiveShadow = true; return b; };
const cv = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const gold = '#f2c230';
const WY = 0;
// billetes
const billT = cv(128, 64, g => { g.fillStyle = '#4caf50'; g.fillRect(0, 0, 128, 64); g.strokeStyle = '#2e7d32'; g.lineWidth = 6; g.strokeRect(4, 4, 120, 56); g.fillStyle = '#e8f5e9'; g.beginPath(); g.arc(64, 32, 18, 0, 7); g.fill(); g.fillStyle = '#2e7d32'; g.font = '900 26px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('100', 64, 34); });
const bills = new THREE.Group(); scene.add(bills);
for (let i = 0; i < 90; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.5), new THREE.MeshStandardMaterial({ map: billT, side: THREE.DoubleSide, roughness: 0.8 })); m.userData = { x: rnd() * 2 - 1, z: rnd() * 2 - 1, ph: rnd(), sp: 0.7 + rnd() * 0.6 }; bills.add(m); }
function billRain(t, cx, cz, top = 14, R = 5) { bills.visible = true; bills.children.forEach(m => { const u = m.userData; const y = WY + top - ((t * 3 * u.sp + u.ph * top) % top);
  m.position.set(cx + u.x * R + Math.sin(t * 2 + u.ph * 9) * 0.6, y, cz + u.z * R); m.rotation.set(t * 3 * u.sp + u.ph * 6, t * 2 + u.ph, Math.sin(t * 4 + u.ph) * 0.8); }); }
const pile = new THREE.Group(); scene.add(pile);
for (let i = 0; i < 40; i++) { const b = bx(1.0, 0.18, 0.5, new THREE.MeshStandardMaterial({ map: billT })); const r = rnd() * 2.2, a = rnd() * 6.28; b.position.set(Math.cos(a) * r, 0.1 + (2.4 - r) * 0.55 * rnd() + 0.1, Math.sin(a) * r); b.rotation.y = rnd() * 3; pile.add(b); }
{ const core = new THREE.Mesh(new THREE.ConeGeometry(2.4, 1.5, 12), M('#4caf50')); core.position.y = 0.6; pile.add(core); }
// ---------- árboles de dinero / manzanas ----------
const trunkM = M('#7a5230'), leafMs = [M('#3e9e4a', { flatShading: true }), M('#58b84f', { flatShading: true }), M('#2f8a46', { flatShading: true })];
const billLeafM = new THREE.MeshStandardMaterial({ map: billT, side: THREE.DoubleSide, roughness: 0.8 });
const billLeafG = new THREE.PlaneGeometry(0.95, 0.48);
const appleM = M('#e0262e', { roughness: 0.35 }), appleG = new THREE.SphereGeometry(0.34, 12, 9);
const trees = [];
function mkTree(x, z, kind = 'money', s = 1, y = 0) {
  const g = new THREE.Group(); g.position.set(x, y, z); scene.add(g);
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.38 * s, 0.5 * s, 3.6 * s, 7), trunkM); tr.position.y = 1.8 * s; tr.castShadow = true; g.add(tr);
  const top = new THREE.Group(); top.position.y = 4.9 * s; g.add(top);
  const blobs = [[0, 0, 0, 2.1], [-1.2, -0.4, 0.4, 1.4], [1.2, -0.3, -0.3, 1.5], [0.2, 1.0, -0.4, 1.4]];
  blobs.forEach(([bx_, by, bz, r], i) => { const l = new THREE.Mesh(new THREE.IcosahedronGeometry(r * s, 0), leafMs[i % 3]); l.position.set(bx_ * s, by * s, bz * s); l.castShadow = true; top.add(l); });
  let fr = null;
  if (kind === 'money') {
    const n = 46; fr = new THREE.InstancedMesh(billLeafG, billLeafM, n); const o = new THREE.Object3D();
    for (let i = 0; i < n; i++) { const u = rnd() * 2 - 1, a = rnd() * 6.283; const r = 2.15 * s; const sq = Math.sqrt(1 - u * u);
      o.position.set(Math.cos(a) * sq * r, u * r * 0.85 - 0.1 * s, Math.sin(a) * sq * r); o.lookAt(o.position.clone().multiplyScalar(2)); o.rotateZ(rnd() * 3); o.rotateX(0.5 - rnd()); o.scale.setScalar(s); o.updateMatrix(); fr.setMatrixAt(i, o.matrix); }
    fr.castShadow = true; top.add(fr);
  } else if (kind === 'apple') {
    fr = new THREE.Group(); top.add(fr);
    for (let i = 0; i < 16; i++) { const u = rnd() * 1.4 - 0.7, a = rnd() * 6.283, r = 2.1 * s, sq = Math.sqrt(1 - u * u); const m = new THREE.Mesh(appleG, appleM); m.position.set(Math.cos(a) * sq * r, u * r, Math.sin(a) * sq * r); m.scale.setScalar(s); fr.add(m); }
  }
  const T = { g, top, fr, s, x, z, kind }; trees.push(T); return T;
}
function sway(t) { trees.forEach((T, i) => { T.top.rotation.z = Math.sin(t * 1.3 + i) * 0.03; T.top.rotation.x = Math.sin(t * 1.1 + i * 2) * 0.02; }); }
const grow = (T, k) => { if (T.fr) T.fr.scale.setScalar(Math.max(0.001, k)); };
// árboles del pueblo (delante de las casas)
const townTrees = [];
for (const x of [-42, -18, 6, 30]) townTrees.push(mkTree(x, -8.2, 'money', 0.85));
for (const x of [-36, -12, 12, 36]) townTrees.push(mkTree(x, 8.2, 'money', 0.85));
const T0 = townTrees[4]; // árbol que se riega (sur, x=-36)
// el banco (huerto) en x=-110
const BX = -112;
const bankTrees = []; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) bankTrees.push(mkTree(BX - 9 + c * 6 + (r % 2) * 2, -4 - r * 6, 'money', 0.95));
const arch = new THREE.Group(); arch.position.set(BX, 0, 4); scene.add(arch);
{ for (const x of [-4.2, 4.2]) { const p = bx(0.7, 6.4, 0.7, M('#e8e2d0')); p.position.set(x, 3.2, 0); arch.add(p); const cap = bx(1.1, 0.4, 1.1, M(gold, { metalness: 0.5, roughness: 0.4 })); cap.position.set(x, 6.6, 0); arch.add(cap); }
  const beam = bx(9.6, 1.6, 0.6, M('#e8e2d0')); beam.position.set(0, 6.0, 0); arch.add(beam);
  const sg = signMesh('BANCO', '#1f3d7a', '#ffd23f', 7.0, 1.3, 512, 96); sg.position.set(0, 6.0, 0.32); arch.add(sg); }
const banker = makeChar({ shirt: '#ffffff', coat: '#2b2b3a', pants: '#2b2b3a', hair: 'short', hairColor: '#3a2a1a', scale: 0.76 });
{ const tie = bx(0.3, 1.2, 0.06, M('#d62f2f')); tie.position.set(0, 3.2, 0.62); banker.g.children[0].add(tie); }
const seed = new THREE.Mesh(new THREE.SphereGeometry(0.14, 10, 8), M('#7a4a1e')); seed.scale.set(1, 1.4, 1); scene.add(seed);
// panadería (casa norte x=12) y tiendas
const bakSign = signMesh('PANADERÍA', '#8a4a1e', '#ffe9b0', 5.6, 1.1, 512, 100); bakSign.position.set(12, 4.6, -9.38); scene.add(bakSign);
const mkSign = signMesh('MERCADO', '#2f8a5a', '#ffffff', 5.6, 1.1, 512, 100); mkSign.position.set(-12, 4.6, -9.38); scene.add(mkSign);
const frSign = signMesh('FRUTERÍA', '#e0262e', '#ffffff', 5.6, 1.1, 512, 100); frSign.position.set(6, 4.6, 9.38); frSign.rotation.y = Math.PI; scene.add(frSign);
const closed = [12, -12].map(x => { const s = signMesh('CERRADO', '#ffffff', '#d62f2f', 1.9, 0.6, 256, 80); s.position.set(x, 2.0, -9.25); scene.add(s); return s; });
{ const s = signMesh('CERRADO', '#ffffff', '#d62f2f', 1.9, 0.6, 256, 80); s.position.set(6, 2.0, 9.25); s.rotation.y = Math.PI; scene.add(s); closed.push(s); }
const stall = new THREE.Group(); stall.position.set(12, 0.3, -6.3); scene.add(stall);
{ const c = bx(3.4, 1.3, 1.0, M('#c98a55')); c.position.y = 0.65; stall.add(c);
  const loaf = new THREE.Mesh(new THREE.CapsuleGeometry(0.28, 1.0, 4, 10), M('#d9963f')); loaf.rotation.z = Math.PI / 2; loaf.position.set(-0.4, 1.6, 0.1); stall.add(loaf);
  for (let i = 0; i < 3; i++) { const cut = bx(0.06, 0.12, 0.5, M('#f3d29a')); cut.position.set(-0.8 + i * 0.4, 1.86, 0.1); stall.add(cut); }
  const stick = bx(0.08, 1.0, 0.08, M('#7a4f28')); stick.position.set(1.1, 1.8, 0); stall.add(stick); }
const price1 = signMesh('1.000.000 €', '#ffffff', '#d62f2f', 2.2, 0.75, 384, 128); price1.position.set(1.1, 2.55, 0.06); stall.add(price1);
const price2 = signMesh('2.000.000 €', '#ffe23f', '#d62f2f', 2.2, 0.75, 384, 128); price2.position.set(1.1, 2.55, 0.07); stall.add(price2);
// cajas vacías de la frutería
const crates = new THREE.Group(); scene.add(crates);
for (let i = 0; i < 3; i++) { const c = bx(1.4, 0.7, 1.0, M('#b07a45')); c.position.set(4.6 + i * 1.5, 0.65, 6.4); crates.add(c); }
// regaderas, sacos, manzana suelta, bocado
function mkCan(col) { const g = new THREE.Group(); const b = bx(0.6, 0.55, 0.4, M(col)); g.add(b); const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, 0.7, 6), M(col)); sp.rotation.z = -1.0; sp.position.set(0.5, 0.15, 0); g.add(sp);
  const h = bx(0.08, 0.35, 0.08, M(col)); h.position.set(-0.2, 0.42, 0); g.add(h); scene.add(g); return g; }
const cans = [mkCan('#3ecf6a'), mkCan('#ff7eb6'), mkCan('#4fb3ff')];
const drops = new THREE.Group(); scene.add(drops);
for (let i = 0; i < 14; i++) drops.add(new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.16, 0.08), new THREE.MeshBasicMaterial({ color: '#8fd6ff' })));
const euroT = cv(128, 128, g => { g.fillStyle = '#b8894f'; g.fillRect(0, 0, 128, 128); g.fillStyle = '#2e7d32'; g.font = '900 70px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('€', 64, 68); });
function mkSack() { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(0.6, 14, 10), new THREE.MeshStandardMaterial({ map: euroT, roughness: 0.9 })); b.scale.y = 1.1; g.add(b);
  const nk = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.25, 0.3, 8), M('#a07a45')); nk.position.y = 0.7; g.add(nk); scene.add(g); return g; }
const sacks = [mkSack(), mkSack(), mkSack(), mkSack()];
const apple = new THREE.Mesh(appleG, appleM); apple.castShadow = true; scene.add(apple);
{ const st = bx(0.05, 0.2, 0.05, M('#5a3a1a')); st.position.y = 0.36; apple.add(st); const lf = bx(0.18, 0.04, 0.1, M('#3e9e4a')); lf.position.set(0.1, 0.38, 0); apple.add(lf); }
const bite = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 0.48), billLeafM); scene.add(bite);
const fan = new THREE.Group(); scene.add(fan); // abanico de billetes en la mano
for (let i = 0; i < 6; i++) { const p = new THREE.Group(); const b = new THREE.Mesh(billLeafG, billLeafM); b.rotation.z = Math.PI / 2; b.position.y = 0.45; p.add(b); p.rotation.z = -0.65 + i * 0.26; p.position.z = i * 0.01; fan.add(p); }
// ---------- mi casa (pobre) en x=-200 ----------
const GX = -200;
const myHouse = makeHouse({ x: GX - 2, z: -11, floors: 1, wall: '#c9bfae', fh: 4.2, w: 8, d: 7, roof: '#7a6a5a' });
const appleTree = mkTree(GX + 6, -2, 'apple', 1.1);
const fence = new THREE.Group(); scene.add(fence);
for (let x = GX - 12; x <= GX + 14; x += 1.3) { const p = bx(0.22, 1.4, 0.18, M('#f3efe6')); p.position.set(x, 0.7, 4); fence.add(p); }
for (const y of [0.45, 1.05]) { const r = bx(26.5, 0.14, 0.1, M('#f3efe6')); r.position.set(GX + 1, y, 4.05); fence.add(r); }
const path = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 11), M('#c9b08a')); path.rotation.x = -Math.PI / 2; path.position.set(GX - 2, 0.02, -1.5); scene.add(path);
const sideRoad = new THREE.Mesh(new THREE.PlaneGeometry(60, 6), M('#5b5d66')); sideRoad.rotation.x = -Math.PI / 2; sideRoad.position.set(GX, 0.02, 9); sideRoad.receiveShadow = true; scene.add(sideRoad);
const deal = new THREE.Group(); deal.position.set(GX + 1.5, 0, 3.4); scene.add(deal);
{ const p = bx(0.25, 2.6, 0.25, M('#7a4f28')); p.position.y = 1.3; deal.add(p); const s = signMesh('1 MANZANA =\n1 ÁRBOL DE DINERO', '#fff7e0', '#2d1a0a', 3.4, 1.4, 512, 210); s.position.set(0, 2.9, 0.15); deal.add(s); }
const richTrees = [[GX - 9, -2], [GX - 15, -12], [GX + 13, -9], [GX + 17, -1], [GX - 18, 1], [GX - 8, -20], [GX + 7, -19], [GX - 23, -9], [GX + 23, -15], [GX + 26, 0], [GX - 2, -27], [GX + 15, -27], [GX - 17, -26], [GX - 28, -18]].map(([x, z]) => mkTree(x, z, 'money', 1.0));
function chair(col) { const g = new THREE.Group(); const st = M(col); const s = bx(1.4, 0.15, 1.8, st); s.position.y = 0.7; g.add(s); const b = bx(1.4, 1.6, 0.15, st); b.position.set(0, 1.3, -0.95); b.rotation.x = -0.45; g.add(b);
  for (const x of [-0.6, 0.6]) for (const z of [-0.8, 0.8]) { const l = bx(0.1, 0.7, 0.1, M('#d9c08a')); l.position.set(x, 0.35, z); g.add(l); } scene.add(g); return g; }
const chairs = [chair('#ff6a6a'), chair('#4fb3ff')];
const lemon = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.13, 0.4, 10), M('#ffe23f', { roughness: 0.2 })); scene.add(lemon);
for (let i = 0; i < 6; i++) { const x = GX - 34 + rnd() * 70, z = 18 + rnd() * 14; mkTree(x, z, 'plain', 0.9 + rnd() * 0.3); }
// ---------- personajes ----------
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const gpa = makeChar({ shirt: '#8a6a4a', coat: '#5f7a5a', pants: '#4a3a2a', hair: 'short', hairColor: '#c9c9c9', mustache: true, scale: 0.74 });
const rich = makeChar({ shirt: '#ffffff', coat: '#c9a227', pants: '#3a2a10', hair: 'short', hairColor: '#2b1a10', scale: 0.8 });
{ const h = new THREE.Group(); const b = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 1.1, 16), M('#16161c')); b.position.y = 1.75; h.add(b); const r = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.15, 0.1, 18), M('#16161c')); r.position.y = 1.2; h.add(r);
  const bd = new THREE.Mesh(new THREE.CylinderGeometry(0.77, 0.77, 0.22, 16), M(gold)); bd.position.y = 1.35; h.add(bd); rich.headG.add(h); }
const bakr = makeChar({ shirt: '#ffffff', coat: '#ff9ec4', pants: '#4a4a5a', hair: 'long', hairColor: '#8a4a1e', lashes: true, scale: 0.72 });
{ const h = new THREE.Group(); const t = bx(0.9, 0.55, 0.9, M('#ffffff')); t.position.y = 1.55; h.add(t); const tt = new THREE.Mesh(new THREE.SphereGeometry(0.65, 12, 8), M('#ffffff')); tt.scale.y = 0.55; tt.position.y = 1.95; h.add(tt); bakr.headG.add(h); }
const mayor = makeChar({ shirt: '#ffffff', coat: '#5a2d82', pants: '#3a1f5a', hair: 'short', hairColor: '#9a9a9a', mustache: true, sash: true, scale: 0.78 });
const kidC = makeChar({ shirt: '#ffd23f', pants: '#2f4f8f', hair: 'short', hairColor: '#d9a441', scale: 0.5 });
const crowd = [];
const shirts = ['#e74c3c', '#3498db', '#2ecc71', '#f1c40f', '#1abc9c', '#e67e22', '#ff7eb6', '#8bc34a'];
for (let i = 0; i < 8; i++) crowd.push(makeChar({ shirt: shirts[i], pants: ['#2f4f8f', '#333', '#5a3a2a'][i % 3], hair: i % 3 === 0 ? 'long' : 'short', hairColor: ['#2b1a10', '#6b3f22', '#d9a441', '#111'][i % 4], lashes: i % 3 === 0, scale: 0.68 + rnd() * 0.1 }));
const streetL = new THREE.PointLight('#ffe0a0', 0, 40, 1.2); scene.add(streetL);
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
const popK = (T0, tp, d = 0.4) => T0 < tp ? 0 : Ez.back(clamp((T0 - tp) / d));
function crowdPlaza(t, face, ps, look = null) {
  crowd.forEach((c, i) => { const a = (i / 15) * Math.PI * 0.9 + 0.15 * Math.PI; const r = 9 + (i % 3) * 2.6;
    const x = 80 + Math.cos(a) * r * (i % 2 ? 1 : -1) * 0.95, z = 8 + Math.sin(a) * r * 0.55;
    const ry = look ? facing(x, z, look[0], look[1]) : Math.PI + (i % 5 - 2) * 0.1;
    put(c, x, 0.3, z, ry, typeof ps === 'function' ? ps(i) : ps, typeof face === 'function' ? face(i) : face, t + i * 0.37); });
}


function faceCam(lt, d, ch, x, y, z, ry, d0, d1, side = 0, fov = 45, dy = 0) {
  const sc = ch.g.scale.y, hy = y + 4.66 * sc, ay = hy - 0.75 * sc + dy * 0.3, cy = hy - 0.2 * sc; d0 *= 1.45; d1 *= 1.45;
  const dx = Math.sin(ry), dz = Math.cos(ry); const sx = Math.cos(ry), sz = -Math.sin(ry);
  cam(lt, d, V(x + dx * d0 + sx * side, cy, z + dz * d0 + sz * side), V(x + dx * d1 + sx * side, cy, z + dz * d1 + sz * side), V(x, ay, z), V(x, ay, z), fov);
}
function lie(ch, bd, face, t) { const s = ch.g.scale.y, L = 5.3 * s; put(ch, 0, 0, 0, 0, 'idle', face, t); ch.headG.rotation.y = 0;
  ch.g.rotation.set(-Math.PI / 2, 0, 0); ch.g.position.set(bd.position.x, 1.3 + 0.5 * s, bd.position.z - 2.35 + L); }
const wpos = o => { o.updateWorldMatrix(true, false); return o.getWorldPosition(new THREE.Vector3()); };
function inHand(obj, ch, dy = 0) { ch.g.updateMatrixWorld(true); obj.visible = true; obj.position.copy(wpos(ch.handR)); obj.position.y += dy; }
function canIn(can, ch, pour = 0.6) { inHand(can, ch, 0.1); const ry = ch.g.rotation.y; can.rotation.set(0, ry - Math.PI / 2, -pour); }
function water(can, ch, t, i0 = 0, n = 7) { const ry = ch.g.rotation.y; const f = V(Math.sin(ry), 0, Math.cos(ry)); const tip = can.position.clone().add(f.clone().multiplyScalar(0.8)); drops.visible = true;
  for (let i = i0; i < i0 + n; i++) { const m = drops.children[i]; const ph = (t * 2.2 + (i - i0) / n) % 1; m.visible = true; m.position.copy(tip).add(f.clone().multiplyScalar(ph * 0.9)); m.position.y -= ph * ph * 2.4; } }
function sit(ch, c, x, y, z, ry, face, t) { c.visible = true; c.position.set(x, y, z); c.rotation.y = ry; const s = ch.g.scale.y;
  put(ch, x, y + 0.78 - 2 * s, z + 0.1, ry, 'idle', face, t); ch.legL.rotation.x = -1.45; ch.legR.rotation.x = -1.45; ch.armR.rotation.z = 2.7; ch.armL.rotation.z = -2.7; }
function sackOn(sk, ch) { const ry = ch.g.rotation.y, s = ch.g.scale.y; sk.visible = true; sk.position.set(ch.g.position.x + Math.sin(ry) * 1.0 * s, ch.g.position.y + 2.7 * s, ch.g.position.z + Math.cos(ry) * 1.0 * s); sk.scale.setScalar(s * 1.3); }
function fanIn(ch, k = 1) { inHand(fan, ch, 0); fan.rotation.set(0, ch.g.rotation.y, 0); fan.scale.setScalar(k * 1.1); }
const night = () => { setSky('night'); hemi.intensity = 1.4; streetL.intensity = 50; };
const S = [];
const shot = (s, f) => S.push({ s, f });
const TX = T0.x, TZ = T0.z;
// 0 · gancho: árboles con billetes desde arriba
shot(0, (lt, d, t) => { setSky('day'); billRain(t, TX, TZ + 1.5, 9, 3); fx.pop = WT(0, 'dinero');
  for (let i = 0; i < 3; i++) put(crowd[i], -26 + i * 5 + t * 1.4 * (i % 2 ? 1 : -1), 0, i % 2 ? 1.6 : -1.6, i % 2 ? Math.PI / 2 : -Math.PI / 2, 'walk', 'happy', t + i);
  cam(lt, d, V(-6, 17, 13), V(TX + 6, 5.8, 2), V(TX, 3.5, TZ), V(TX, 4.4, TZ), 50); });
// 1 · riegas un árbol por la noche
shot(LS(1), (lt, d, t) => { night(); grow(T0, 0); const ry = facing(TX + 1.8, -5.4, TX, TZ); put(rich, TX + 1.8, 0.3, -5.4, ry, 'hold', 'smug', t); canIn(cans[0], rich); water(cans[0], rich, t);
  cam(lt, d, V(TX + 6.5, 3.8, 1.8), V(TX + 5.5, 3.5, 0.8), V(TX + 0.8, 2.4, -6.8), V(TX + 0.8, 2.6, -6.8), 50); });
// 2 · y por la mañana tiene billetes en las ramas
shot(WT(1, 'y') - 0.1, (lt, d, t) => { setSky('morning'); const tb = WT(1, 'billetes') - 0.15; grow(T0, t < tb ? 0 : Ez.back(clamp((t - tb) / 0.5))); fx.pop = tb;
  put(rich, TX + 2.2, 0.3, -5.0, facing(TX + 2.2, -5, TX, TZ) + 0.5, t < tb ? 'idle' : 'cheer', t < tb ? 'blink' : 'grin', t);
  cam(lt, d, V(TX + 4.5, 4.2, 2.5), V(TX + 3.5, 4.8, 1.2), V(TX + 0.8, 4.0, TZ + 0.5), V(TX + 0.5, 4.5, TZ), 50); });
// 3 · aquí nadie trabaja
shot(LS(2), (lt, d, t) => { setSky('day'); sit(crowd[0], chairs[0], 4.6, 0.3, -5.9, 0, 'smile', t); sit(crowd[1], chairs[1], 7.4, 0.3, -5.9, 0, 'happy', t);
  cam(lt, d, V(7.5, 4.2, 6.2), V(6.5, 3.8, 5.2), V(6, 2.0, -5.8), V(6, 2.0, -5.8), 50); });
// 4 · el banco es un huerto
shot(WT(2, 'el') - 0.1, (lt, d, t) => { setSky('day'); put(banker, BX - 1.5, 0, 5.5, 0.2, 'wave', 'happy', t);
  cam(lt, d, V(BX + 4, 2.2, 19), V(BX + 1.5, 4.2, 14), V(BX, 4.6, 0), V(BX, 4.4, 1), 50); });
// 5 · y si pides un préstamo
shot(LS(3), (lt, d, t) => { setSky('day'); const ts = WT(3, 'semilla') - 0.25; const c = crowd[2];
  put(banker, BX - 1.0, 0, 6.5, Math.PI / 2, t < ts ? 'pointFwd' : 'hips', 'smug', t); put(c, BX + 1.0, 0, 6.5, -Math.PI / 2, 'pointFwd', 'happy', t);
  inHand(seed, t < ts ? banker : c, -0.15);
  cam(lt, d, V(BX + 0.5, 3.4, 15), V(BX + 0.2, 3.2, 13.6), V(BX, 2.4, 6.5), V(BX, 2.4, 6.5), 50); });
// 6 · te dan una semilla
shot(WT(3, 'semilla') - 0.05, (lt, d, t) => { setSky('day'); const c = crowd[2]; fx.pop = WT(3, 'semilla'); put(c, BX + 1.3, 0, 6.5, -Math.PI / 2 + 0.8, 'pointFwd', 'shock', t); inHand(seed, c, -0.1); seed.scale.setScalar(2);
  faceCam(lt, d, c, BX + 1.3, 0, 6.5, -Math.PI / 2 + 0.8, 3.0, 2.6, 0, 46); });
// 7 · los niños no piden paga
shot(LS(4), (lt, d, t) => { setSky('day'); const dad = crowd[3]; put(dad, 31.2, 0.3, -5.4, -Math.PI / 2 + 0.4, 'pointFwd', 'happy', t); fanIn(dad);
  put(kidC, 28.8, 0.3, -5.4, Math.PI / 2 + 0.4, 'hips', 'meh', t); kidC.headG.rotation.y = Math.sin(lt * 12) * 0.4;
  cam(lt, d, V(30.4, 3.2, 4.2), V(30.0, 3.0, 3.2), V(30, 2.0, -5.4), V(30, 2.0, -5.4), 50); });
// 8 · piden una regadera
shot(WT(4, 'piden', 2) - 0.1, (lt, d, t) => { setSky('day'); const k2 = crowd[7]; const tr = townTrees[3]; fx.pop = WT(4, 'regadera');
  put(kidC, tr.x - 1.9, 0.3, -6.3, facing(tr.x - 1.9, -6.3, tr.x, tr.z), 'hold', 'grin', t); canIn(cans[1], kidC); water(cans[1], kidC, t, 0, 7);
  put(k2, tr.x + 1.9, 0.3, -6.3, facing(tr.x + 1.9, -6.3, tr.x, tr.z), 'hold', 'happy', t); k2.g.scale.setScalar(0.5); canIn(cans[2], k2); water(cans[2], k2, t + 0.3, 7, 7);
  cam(lt, d, V(tr.x - 0.8, 3.4, 0.5), V(tr.x, 3.8, -0.2), V(tr.x, 2.8, -7), V(tr.x, 3.2, -7.5), 50); });
// 9 · como todos son millonarios
shot(LS(5), (lt, d, t) => { setSky('day'); const xl = -6 + lt * 1.9; const zs = [-1.4, 1.5, 0.1], of = [0, -2.6, -5];
  for (let i = 0; i < 3; i++) { const c = crowd[4 + i]; put(c, xl + of[i], 0, zs[i], Math.PI / 2, 'hold', 'smug', t + i * 0.3); sackOn(sacks[i], c); }
  cam(lt, d, V(xl + 9, 4.4, 7.0), V(xl + 8, 4.0, 6.6), V(xl - 1.5, 2.2, 0), V(xl - 1, 2.2, 0), 52); });
// 10 · una barra de pan cuesta un millón
shot(WT(5, 'una') - 0.1, (lt, d, t) => { setSky('day'); fx.pop = WT(5, 'millon'); put(bakr, 11.2, 0, -7.7, 0.2, 'idle', 'smile', t);
  const k = popK(t, WT(5, 'millon'), 0.35); price1.scale.setScalar(t < WT(5, 'millon') ? 1 : 0.85 + 0.15 * k);
  cam(lt, d, V(13.2, 2.9, -1.8), V(13.4, 2.8, -2.8), V(12.6, 2.2, -6.3), V(12.8, 2.3, -6.3), 50); });
// 11 · dos millones, cariño
shot(LS(6) - 0.05, (lt, d, t) => { setSky('day'); put(bakr, 11.2, 0, -7.7, 0.3, 'hips', 'smug', t);
  faceCam(lt, d, bakr, 11.2, 0, -7.7, 0.3, 3.3, 2.9, 0, 46); });
// 12 · ha subido
shot(WT(6, 'ha') - 0.1, (lt, d, t) => { setSky('day'); const tu = WT(6, 'subido') - 0.05; fx.pop = tu; price2.visible = t >= tu; price1.visible = t < tu; price2.scale.setScalar(t >= tu ? Ez.back(clamp((t - tu) / 0.3)) : 1);
  put(bakr, 11.2, 0, -7.7, 0.2, 'pointFwd', 'smug', t); 
  cam(lt, d, V(10.2, 3.4, -1.4), V(10.6, 3.3, -2.2), V(11.5, 2.7, -7.2), V(12.6, 2.4, -5.8), 50); });
// 13 · pero en mi casa somos pobres
shot(LS(7), (lt, d, t) => { setSky('day'); put(kid, GX + 3.2, 0, 0.2, 0.15, 'idle', 'meh', t); put(gpa, GX + 1, 0, -0.4, 0.3, 'idle', 'sad', t);
  cam(lt, d, V(GX + 2, 4.6, 15), V(GX + 2.5, 3.8, 12.2), V(GX + 2, 3.0, -3), V(GX + 2.5, 3.0, -3), 50); });
// 14 · nuestro árbol es el único que no da dinero
shot(WT(7, 'nuestro') - 0.1, (lt, d, t) => { setSky('day'); put(kid, GX + 4.2, 0, 0.6, facing(GX + 4.2, 0.6, GX + 6, -2) , 'lookUp', 'meh', t);
  cam(lt, d, V(GX + 9.2, 1.6, 2.6), V(GX + 8.6, 1.9, 2.0), V(GX + 5.5, 4.4, -2), V(GX + 5.5, 5, -2), 56); });
// 15 · da manzanas (le cae una en la cabeza)
shot(LS(8) - 0.05, (lt, d, t) => { setSky('day'); const ti = WT(8, 'manzanas') + 0.1, t0 = LS(8) - 0.05; const hx = GX + 5, hz = -0.3, hy = 0.62 * 5.3;
  put(kid, hx, 0, hz, 0.3, 'idle', t < ti ? 'blink' : 'shock', t); apple.visible = true; fx.pop = ti;
  if (t < ti) { const k = clamp((t - t0) / (ti - t0)); apple.position.set(hx, 7.2 - (7.2 - hy) * k * k, hz); }
  else { const u = t - ti; apple.position.set(hx + u * 2.2, hy + 1.2 * u * 3 - 9 * u * u * 1.6, hz + u * 0.8); if (apple.position.y < 0.34) apple.position.y = 0.34; }
  cam(lt, d, V(GX + 6.6, 3.0, 3.4), V(GX + 6.3, 3.1, 3.0), V(hx, 2.6, hz), V(hx, 2.7, hz), 50); });
// 16 · ¡ja! ¿os presto una hoja?
shot(LS(9) - 0.05, (lt, d, t) => { setSky('day'); const ry = Math.PI - 0.35; put(rich, GX + 4, 0, 6.2, ry, 'pointFwd', 'smug', t); fanIn(rich);
  faceCam(lt, d, rich, GX + 4, 0, 6.2, ry, 3.4, 3.0, 0, 46); });
// 17 · muertos de hambre
shot(WT(9, 'muertos') - 0.1, (lt, d, t) => { setSky('day'); put(rich, GX + 5, 0, 6.2, Math.PI - 0.6, 'shrug', 'grin', t); fanIn(rich, 0);
  put(kid, GX + 3.2, 0, 0.6, 0.5, 'idle', 'sad', t); put(gpa, GX + 1.2, 0, 0.2, 0.4, 'idle', 'angry', t);
  cam(lt, d, V(GX + 11, 3.8, 13), V(GX + 9.8, 3.5, 12), V(GX + 3.5, 2.4, 2.5), V(GX + 3.5, 2.4, 2.5), 50); });
// 18 · todo el pueblo se reía de nosotros
shot(LS(10), (lt, d, t) => { setSky('day'); fx.ja = LS(10) + 0.2;
  for (let i = 0; i < 6; i++) { const x = GX - 3 + i * 2.3, z = 5.6 + (i % 2) * 1.6; put(crowd[i], x, 0, z, Math.PI + (i - 2.5) * 0.12, i % 2 ? 'point' : 'chest', 'grin', t + i * 0.4); }
  put(kid, GX + 1.8, 0, 0.8, Math.PI + 0.2, 'idle', 'sad', t);
  cam(lt, d, V(GX + 0.6, 3.6, -4.5), V(GX + 1.2, 3.8, -3.4), V(GX + 2.5, 2.8, 6), V(GX + 2.5, 2.8, 6), 50); });
// 19 · hasta que un lunes, la panadería no abrió
shot(LS(11), (lt, d, t) => { setSky('morning'); stall.visible = false; closed[0].visible = true; fx.lunes = WT(11, 'lunes'); fx.pop = WT(11, 'abrio');
  put(crowd[1], 9.6, 0.3, -5.6, facing(9.6, -5.6, 12, -9.5), 'idle', 'sad', t); put(crowd[2], 14.4, 0.3, -5.3, facing(14.4, -5.3, 12, -9.5), 'shrug', 'meh', t);
  cam(lt, d, V(12, 3.4, 1.5), V(12, 3.1, -0.6), V(12, 2.6, -9.3), V(12, 2.4, -9.3), 50); });
// 20 · ni el mercado
shot(LS(12), (lt, d, t) => { setSky('morning'); closed[1].visible = true; const c = crowd[3]; put(c, -9.9, 0.3, -7.6, Math.PI - 0.5, 'idle', 'sad', t); c.armR.rotation.x = -1.7 + Math.sin(lt * 16) * 0.25;
  cam(lt, d, V(-14.5, 3.6, 0.5), V(-14, 3.4, -0.8), V(-12, 2.6, -9), V(-12, 2.6, -9), 50); });
// 21 · ni la frutería
shot(WT(12, 'ni', 2) - 0.1, (lt, d, t) => { setSky('morning'); closed[2].visible = true; fx.pop = WT(12, 'fruteria'); put(crowd[4], 8.6, 0.3, 5.4, Math.PI - 0.5, 'shrug', 'sad', t);
  cam(lt, d, V(3.8, 3.4, -0.5), V(4.6, 3.2, 0.8), V(6.2, 2.4, 8.5), V(6.4, 2.4, 8.5), 50); });
// 22 · hacía años que nadie plantaba comida
shot(WT(12, 'hacia') - 0.1, (lt, d, t) => { setSky('day');
  cam(lt, d, V(-44, 24, 22), V(6, 22, 18), V(-24, 2, -2), V(18, 2, -3), 50, Ez.lin); });
// 23 · solo dinero
shot(LS(13), (lt, d, t) => { setSky('day'); put(crowd[0], 1.5, 0, -1.2, 0.2, 'hold', 'sad', t); fanIn(crowd[0]); put(crowd[2], 4.4, 0, -0.4, -0.3, 'idle', 'sad', t); put(crowd[5], -1.2, 0, -2.6, 0.5, 'idle', 'meh', t);
  cam(lt, d, V(2.6, 3.2, 6.6), V(2.2, 3.0, 5.4), V(1.8, 2.4, -1.2), V(1.8, 2.4, -1.2), 50); });
// 24 · y el dinero no se come
shot(WT(13, 'y') - 0.1, (lt, d, t) => { setSky('day'); const c = crowd[1], s = c.g.scale.y, ry = 0.3, x = 2, z = -1; const tc = WT(13, 'come');
  put(c, x, 0, z, ry, 'hold', t < tc ? 'shock' : 'sad', t); fx.pop = tc; bite.visible = true;
  const hy = 4.66 * s - 0.42 * s; bite.position.set(x + Math.sin(ry) * 0.78 * s, hy, z + Math.cos(ry) * 0.78 * s); bite.rotation.set(0, ry, t < tc ? 0.1 : 0.6);
  if (t > tc) { const u = t - tc; bite.position.add(V(Math.sin(ry) * u * 3, -u * 4 + u * u, Math.cos(ry) * u * 3)); bite.rotation.x = u * 6; }
  faceCam(lt, d, c, x, 0, z, ry, 2.8, 2.5, 0, 46); });
// 25 · esa tarde, todo el pueblo apareció en mi jardín
shot(LS(14), (lt, d, t) => { setSky('evening'); const ppl = [...crowd, rich, kidC];
  ppl.forEach((c, i) => { const x = GX + 15 - lt * 6 + (i % 4) * 2.4 + Math.floor(i / 4) * 3.5, z = 7.4 + (i % 3) * 1.3; put(c, x, 0, z, -Math.PI / 2, 'run', 'shout', t + i * 0.2); });
  put(kid, GX + 4, 0, 0.5, 1.2, 'idle', 'shock', t); put(gpa, GX + 2, 0, 0, 1.0, 'idle', 'shock', t);
  cam(lt, d, V(GX - 3, 9, -7), V(GX - 1.5, 7.5, -5), V(GX + 9, 1.8, 6), V(GX + 8, 1.8, 6), 50); });
// 26 · ¡te doy un millón por una manzana!
shot(LS(15) - 0.05, (lt, d, t) => { setSky('evening'); const ry = Math.PI - 0.5; put(rich, GX + 5, 0, 2.4, ry, 'armsUp', 'shout', t); fanIn(rich); fan.rotation.x = 0.4;
  faceCam(lt, d, rich, GX + 5, 0, 2.4, ry, 3.6, 3.1, 0, 46); });
// 27 · ¡yo, diez millones!
shot(LS(16) - 0.05, (lt, d, t) => { setSky('evening'); const ry = Math.PI + 0.45; put(kidC, GX + 7.6, 0, 2.6, ry, 'cheer', 'shout', t); put(rich, GX + 5.2, 0, 2.6, ry - 0.3, 'idle', 'angry', t);
  faceCam(lt, d, kidC, GX + 7.6, 0, 2.6, ry, 3.0, 2.6, 0, 46); });
// 28 · se pelearon por mi árbol como locos
shot(LS(17), (lt, d, t) => { setSky('evening'); fx.boom = LS(17) + 0.15; shake = 0.18; billRain(t, GX + 6, 0, 8, 5);
  const ppl = [...crowd, rich, kidC]; ppl.forEach((c, i) => { const a = i / ppl.length * 6.283 + Math.sin(t * 3 + i) * 0.15, r = 3.2 + (i % 2) * 0.8; const x = GX + 6 + Math.cos(a) * r, z = -2 + Math.sin(a) * r;
    put(c, x, Math.abs(Math.sin(t * 9 + i)) * 0.4, z, facing(x, z, GX + 6, -2) + Math.sin(t * 7 + i) * 0.4, ['armsUp', 'scared', 'point', 'cheer'][i % 4], ['angry', 'shout', 'shock'][i % 3], t + i); });
  cam(lt, d, V(GX + 6.5, 6.5, 12), V(GX + 5.5, 5.5, 10), V(GX + 6, 3, -1), V(GX + 6, 3, -1), 52); });
// 29 · el alcalde se subió a la copa
shot(LS(18), (lt, d, t) => { setSky('evening'); fx.pop = WT(18, 'copa'); put(mayor, GX + 6, 6.0, -0.2, 0.3, 'armsUp', 'scared', t); mayor.g.rotation.z = Math.sin(t * 5) * 0.1;
  for (let i = 0; i < 4; i++) put(crowd[i], GX + 3 + i * 2, 0, 2.2 + (i % 2), Math.PI + 0.2 * (i - 1.5), 'armsUp', 'angry', t + i);
  cam(lt, d, V(GX + 8.6, 4.6, 8), V(GX + 8.0, 5.8, 7), V(GX + 6, 7.2, -0.5), V(GX + 6, 7.6, -0.5), 54); });
// 30 · la panadera saltó la valla
shot(WT(18, 'la', 2) - 0.1, (lt, d, t) => { setSky('evening'); const t0 = WT(18, 'salto') - 0.2; const k = clamp((t - t0) / 0.9); const z = 7 - 6 * k, y = Math.sin(k * Math.PI) * 2.4;
  put(bakr, GX + 1, y, z, Math.PI, k > 0 && k < 1 ? 'jump' : 'run', 'determined', t); fx.pop = t0 + 0.45;
  cam(lt, d, V(GX - 6.5, 3.4, 11.5), V(GX - 5.8, 3.6, 10.8), V(GX + 1, 2.9, 4), V(GX + 1, 2.9, 4), 50); });
// 31 · pero mi abuelo sonrió
shot(LS(19), (lt, d, t) => { setSky('evening'); put(gpa, GX + 2.2, 0, 0.6, 0.25, 'idle', 'smile', t);
  faceCam(lt, d, gpa, GX + 2.2, 0, 0.6, 0.25, 3.4, 2.9, 0.3, 46); });
// 32 · y puso un cartel
shot(WT(19, 'cartel') - 0.15, (lt, d, t) => { setSky('evening'); const tc = WT(19, 'cartel'); deal.visible = true; deal.scale.setScalar(Math.max(0.01, popK(t, tc, 0.4))); fx.pop = tc;
  put(gpa, GX - 0.4, 0, 2.2, 0.5, 'point', 'smug', t);
  for (let i = 0; i < 5; i++) put(crowd[i], GX + 6 + i * 1.8, 0, 6.2 + (i % 2) * 0.8, -Math.PI / 2 - 0.4, 'idle', ['shock', 'meh', 'happy'][i % 3], t + i);
  cam(lt, d, V(GX + 1.2, 3.4, 10.5), V(GX + 1.4, 3.2, 9.2), V(GX + 1.4, 2.6, 3.4), V(GX + 1.4, 2.7, 3.4), 50); });
// 33 · ahora tenemos cuarenta árboles de billetes
shot(LS(20), (lt, d, t) => { setSky('day'); richTrees.forEach(T => T.g.visible = true); deal.visible = true; fx.forty = WT(20, 'cuarenta'); fx.pop = fx.forty;
  cam(lt, d, V(GX + 30, 28, 30), V(GX + 18, 20, 24), V(GX, 2, -8), V(GX - 2, 2, -8), 50); });
// 34 · y los usamos para dar sombra
shot(WT(20, 'y') - 0.1, (lt, d, t) => { setSky('day'); richTrees.forEach(T => T.g.visible = true); const tx = GX - 9;
  sit(gpa, chairs[0], tx - 1.2, 0, 0.6, 0, 'smile', t); sit(kid, chairs[1], tx + 1.2, 0, 0.6, 0, 'happy', t); gpa.armR.rotation.z = 0.2; gpa.armR.rotation.x = -1.3; inHand(lemon, gpa, 0.1);
  cam(lt, d, V(tx + 0.4, 3.0, 7.2), V(tx, 2.7, 6.0), V(tx, 2.0, 0.6), V(tx, 2.0, 0.6), 50); });
// 35 · dale like y suscríbete
shot(LS(21), (lt, d, t) => { setSky('day'); richTrees.forEach(T => T.g.visible = true); fx.sub = WT(21, 'suscribete');
  put(kid, GX + 2.5, 0, -3, 0.15, 'wave', 'happy', t); put(gpa, GX + 4.3, 0, -3.3, -0.2, 'wave2', 'grin', t);
  cam(lt, d, V(GX + 3.2, 2.8, 3.6), V(GX + 3.4, 2.7, 3.0), V(GX + 3.4, 2.2, -3), V(GX + 3.4, 2.2, -3), 58); });
// 36 · y cuida tus manzanas
shot(WT(21, 'y') - 0.1, (lt, d, t) => { setSky('day'); richTrees.forEach(T => T.g.visible = true); put(kid, GX + 3, 0, -1, 0.2, 'pointFwd', t < WT(21, 'oro') ? 'happy' : 'wink', t); inHand(apple, kid, 0.15); apple.scale.setScalar(1.4);
  faceCam(lt, d, kid, GX + 3, 0, -1, 0.2, 3.1, 2.6, 0, 46); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);


// ---------- subtítulos ----------
const KEY = new Set(['dinero', 'arboles', 'billetes', 'ramas', 'nadie', 'banco', 'huerto', 'prestamo', 'semilla', 'ninos', 'paga', 'regadera', 'millonarios', 'pan', 'millon', 'millones', 'subido', 'pobres', 'unico', 'manzanas', 'hoja', 'hambre', 'reia', 'lunes', 'panaderia', 'mercado', 'fruteria', 'comida', 'come', 'jardin', 'manzana', 'locos', 'alcalde', 'copa', 'panadera', 'valla', 'cartel', 'cuarenta', 'sombra', 'like', 'suscribete', 'oro']);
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
function bigWord(txt, t0, t, x, y, sz, rot = 0, col = '#ffb21a') { if (t < t0) return; const k = Ez.back(clamp((t - t0) / 0.3)); ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k);
  ctx.shadowColor = 'rgba(0,0,0,0.4)'; ctx.shadowOffsetY = sz * 0.06; drawText(txt, 0, 0, sz, col, '#ffffff', 0.14); ctx.restore(); }
function overlays(t) {
  if (fx.ja != null) { bigWord('¡JA, JA!', fx.ja, t, W * 0.5, H * 0.16, W * 0.14, -0.08, '#ffb21a'); bigWord('JA, JA', fx.ja + 0.4, t, W * 0.62, H * 0.24, W * 0.09, 0.07, '#ffffff'); }
  if (fx.lunes != null) bigWord('LUNES', fx.lunes, t, W / 2, H * 0.17, W * 0.15, -0.05, '#4fb3ff');
  if (fx.forty != null) bigWord('×40', fx.forty, t, W / 2, H * 0.18, W * 0.2, -0.06, '#3ecf6a');
  if (fx.sub != null && t > fx.sub - 0.1) { const k = Ez.back(clamp((t - fx.sub + 0.1) / 0.35)); ctx.save(); ctx.translate(W / 2, H * 0.82); ctx.scale(k, k);
    ctx.fillStyle = '#ffffff'; rrect(-W * 0.33, -W * 0.08, W * 0.66, W * 0.16, W * 0.035); ctx.fill();
    ctx.fillStyle = '#e8303a'; rrect(-W * 0.31, -W * 0.065, W * 0.62, W * 0.13, W * 0.03); ctx.fill();
    ctx.font = `900 ${W * 0.068}px Montserrat`; ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('SUSCRÍBETE', 0, 4); ctx.restore(); }
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.28)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

// ---------- render ----------
export const events = [];
function reset() {
  chars.forEach(c => { c.g.visible = false; c.g.rotation.set(0, 0, 0); const s = c.o.scale || 0.75; c.g.scale.setScalar(s); });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon']) props[k].visible = false;
  for (const o of [bills, pile, seed, closed[0], closed[1], closed[2], cans[0], cans[1], cans[2], drops, ...sacks, apple, bite, fan, chairs[0], chairs[1], lemon, deal, price2]) o.visible = false;
  drops.children.forEach(m => m.visible = false);
  for (const o of [stall, price1]) o.visible = true; price1.scale.setScalar(1); price2.scale.setScalar(1); seed.scale.set(1, 1.4, 1); apple.scale.setScalar(1); deal.scale.setScalar(1);
  richTrees.forEach(T => T.g.visible = false); grow(T0, 1); streetL.intensity = 0;
  tower.set(0); shake = 0; fx = {}; camera.far = 30000;
}
window.renderAt = (t, q = 0.9) => {
  reset(); const s = S.find(s => t >= s.s && t < s.e) || S[S.length - 1];
  sway(t); s.f(t - s.s, s.e - s.s, t);
  if (streetL.intensity > 0) streetL.position.copy(camera.position).add(V(0, 3, 0));
  renderer.render(scene, camera);
  ctx.drawImage(renderer.domElement, 0, 0); drawSubs(t); overlays(t);
  return q ? out.toDataURL('image/jpeg', q) : null;
};
window.soundEvents = () => {
  const ev = [];
  S.forEach((s, i) => { reset(); s.f(0.01, s.e - s.s, s.s + 0.01); for (const k of ['pop', 'pop2', 'pop3']) if (fx[k]) ev.push(['pop', fx[k]]); if (fx.boom) ev.push(['boom', fx.boom]); if (fx.ding) ev.push(['ding', fx.ding]); if (fx.sub) ev.push(['ding', fx.sub]); if (fx.rev) ev.push(['ding', fx.rev]); if (fx.cured) ev.push(['ding', fx.cured]); ev.push(['cut', s.s, i]); });
  return ev;
};
window.DUR = DUR; window.SHOTS = S.map(s => [s.s, s.e]);
window.READY = true;
