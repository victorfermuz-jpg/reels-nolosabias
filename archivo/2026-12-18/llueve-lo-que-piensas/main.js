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
const north = [[-48, 2, '#f4d58d'], [-36, 2, '#a8d8ea'], [-24, 2, '#e8f4f8'], [-12, 2, '#c7e9b0'], [0, 1, '#f7a1c4'], [12, 2, '#9ec5ff'], [24, 2, '#ffe07a'], [36, 3, '#ffb3a7'], [48, 2, '#d3b8ff'], [-60, 3, '#ffd1a1']];
const roofs = ['#c94b4b', '#3d6fb6', '#2f8a5a', '#8a4fb3', '#d9822b'];
for (const [x, f, c] of north) {
  const o = { x, z: -13, floors: f, wall: c, fh, w: 8, d: 7, roof: roofs[Math.abs(x / 12) % 5 | 0] };
  if (x === 0) Object.assign(o, { w: 5.5, d: 5.5, fh: 3.4, roof: '#8a6a4a', cols: 1, wall: '#d9c9b0' });
  if (x === 24) Object.assign(o, { roof: '#5a5a66', wall: '#b9b2a2' });
  HN[x] = makeHouse(o);
}
const south = [[-54, 3], [-42, 3], [-30, 3], [-18, 2], [-6, 3], [6, 3], [18, 4], [30, 3], [42, 2], [54, 3]];
const scol = ['#ffcf9e', '#b5e3d8', '#f6b8c8', '#d8e2a5', '#c6c1ff', '#ffe39a', '#a9d4ff', '#f7c0a0', '#cfe8b0', '#e7c6ff'];
south.forEach(([x, f], i) => { HS[x] = makeHouse({ x, z: 13, rot: Math.PI, floors: f, wall: scol[i], fh, w: 8, d: 7, roof: roofs[(i + 2) % 5] }); });
buildTown();
props.tooth.visible = false;
props.dentSign.position.set(-24, 4.6, -9.38); props.dentSign.scale.setScalar(0.85);
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
const bx = (w, h, d, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = true; b.receiveShadow = true; return b; };
const add = (o, x, y, z) => { o.position.set(x, y, z); scene.add(o); return o; };
const cv = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
// dibujo de perro (papel)
function dogDoodle(g, x, y, s) {
  g.strokeStyle = '#3a2a1a'; g.lineWidth = 6 * s; g.lineCap = 'round'; g.fillStyle = '#d99a5a';
  g.beginPath(); g.ellipse(x + 10 * s, y + 40 * s, 52 * s, 30 * s, 0, 0, 7); g.fill(); g.stroke();
  g.beginPath(); g.arc(x - 40 * s, y - 2 * s, 30 * s, 0, 7); g.fill(); g.stroke();
  g.fillStyle = '#7a4a22'; g.beginPath(); g.ellipse(x - 64 * s, y - 6 * s, 10 * s, 22 * s, 0.4, 0, 7); g.fill(); g.beginPath(); g.ellipse(x - 18 * s, y - 22 * s, 10 * s, 20 * s, -0.5, 0, 7); g.fill();
  g.fillStyle = '#1d1d1f'; g.beginPath(); g.arc(x - 48 * s, y - 6 * s, 5 * s, 0, 7); g.fill(); g.beginPath(); g.arc(x - 32 * s, y - 6 * s, 5 * s, 0, 7); g.fill();
  g.beginPath(); g.arc(x - 40 * s, y + 8 * s, 6 * s, 0, 7); g.fill();
  g.beginPath(); for (const lx of [-25, -5, 25, 45]) { g.moveTo(x + lx * s, y + 62 * s); g.lineTo(x + lx * s, y + 88 * s); } g.moveTo(x + 60 * s, y + 30 * s); g.quadraticCurveTo(x + 88 * s, y + 10 * s, x + 80 * s, y - 10 * s); g.stroke();
  g.strokeStyle = '#e03a3a'; g.beginPath(); g.moveTo(x - 60 * s, y + 24 * s); g.lineTo(x - 20 * s, y + 24 * s); g.stroke();
}
const drawT = cv(256, 256, g => { g.fillStyle = '#fffdf4'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#c8c0a8'; g.lineWidth = 4; g.strokeRect(4, 4, 248, 248); dogDoodle(g, 130, 100, 1); });
const qT = cv(128, 160, g => { g.font = '900 150px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 14; g.strokeStyle = '#1b1b55'; g.strokeText('?', 64, 86); g.fillStyle = '#ffd23f'; g.fillText('?', 64, 86); });
const pizzaT = cv(160, 160, g => { g.fillStyle = '#e0a040'; g.beginPath(); g.moveTo(80, 150); g.lineTo(10, 20); g.quadraticCurveTo(80, -5, 150, 20); g.closePath(); g.fill();
  g.fillStyle = '#ffd45a'; g.beginPath(); g.moveTo(80, 138); g.lineTo(24, 32); g.quadraticCurveTo(80, 14, 136, 32); g.closePath(); g.fill();
  g.fillStyle = '#d6352e'; for (const [x, y] of [[80, 50], [58, 60], [100, 64], [80, 95]]) { g.beginPath(); g.arc(x, y, 11, 0, 7); g.fill(); } });
const spr = (tex, s) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true })); m.scale.set(s, s * tex.image.height / tex.image.width, 1); return m; };
// cartel SE BUSCA
const posterT = cv(256, 340, g => { g.fillStyle = '#fffdf4'; g.fillRect(0, 0, 256, 340); g.fillStyle = '#d63a3a'; g.font = '900 44px Montserrat'; g.textAlign = 'center'; g.fillText('SE BUSCA', 128, 52);
  dogDoodle(g, 136, 150, 1); g.fillStyle = '#1d1d1f'; g.font = '900 52px Montserrat'; g.fillText('TOBY', 128, 310); });
const poster = add(new THREE.Mesh(new THREE.PlaneGeometry(2.0, 2.65), new THREE.MeshStandardMaterial({ map: posterT })), 25.6, 2.0, -9.38);
// precipitaciones
const POOL = {};
function pool(kind, n, make) { POOL[kind] = []; for (let i = 0; i < n; i++) { const m = make(i); m.visible = false; scene.add(m); POOL[kind].push(m); } }
const hsh = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const candyC = ['#ff4f8b', '#4fc3ff', '#ffd23f', '#7cff6a', '#c77dff', '#ff8a3c'];
pool('hail', 70, () => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.16, 0), mat('#f4fbff', { flatShading: true, emissive: '#557' })); return m; });
pool('candy', 90, i => { const g = new THREE.Group(); const c = mat(candyC[i % 6], { roughness: 0.35 });
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.36, 10), c); b.rotation.z = Math.PI / 2; g.add(b);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.2, 6), c); e.rotation.z = s * Math.PI / 2; e.position.x = s * 0.27; g.add(e); } return g; });
pool('coin', 70, () => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.06, 14), mat('#ffcf33', { metalness: 0.6, roughness: 0.3, emissive: '#553300' })); return m; });
pool('qmark', 50, () => spr(qT, 1.3));
pool('qsmall', 12, () => spr(qT, 0.55));
pool('pizza', 30, () => spr(pizzaT, 0.95));
pool('drop', 90, () => new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.55, 0.05), new THREE.MeshBasicMaterial({ color: '#8fb4ff' })));
pool('draw', 50, () => spr(drawT, 0.9));
pool('ball', 70, () => new THREE.Mesh(new THREE.SphereGeometry(0.2, 10, 8), mat('#d8f23a', { roughness: 0.9 })));
const capM = mat('#d63a3a'), capW = mat('#ffffff');
function mkCap() { const g = new THREE.Group(); const d = new THREE.Mesh(new THREE.SphereGeometry(0.42, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2), capM); g.add(d);
  const v = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.05, 0.45), capM); v.position.set(0, 0.02, 0.5); g.add(v); const b = new THREE.Mesh(new THREE.SphereGeometry(0.07, 6, 4), capW); b.position.y = 0.42; g.add(b); return g; }
pool('cap', 60, mkCap);
function rain(kind, cx, top, cz, r, t, n, sp = 6, ground = 0.3, i0 = 0) {
  const P = POOL[kind]; const H = top - ground;
  for (let j = 0; j < n && i0 + j < P.length; j++) { const i = i0 + j, m = P[i]; m.visible = true; const a = hsh(i, 1) * 6.283, rr = Math.sqrt(hsh(i, 2)) * r;
    m.position.set(cx + Math.cos(a) * rr, top - ((t * sp * (0.85 + hsh(i, 4) * 0.3) + hsh(i, 3) * H) % H), cz + Math.sin(a) * rr);
    if (!m.isSprite && kind !== 'drop') m.rotation.set(t * 3 + i, t * 2 + i * 0.7, 0);
    if (m.isSprite) m.material.rotation = Math.sin(t * 3 + i) * 0.4; }
}
function pile(kind, cx, cz, r, n, i0 = 40, y = 0.35) {
  const P = POOL[kind]; for (let j = 0; j < n && i0 + j < P.length; j++) { const i = i0 + j, m = P[i]; m.visible = true; const a = hsh(i, 5) * 6.283, rr = Math.sqrt(hsh(i, 6)) * r;
    m.position.set(cx + Math.cos(a) * rr, y + hsh(i, 7) * 0.12, cz + Math.sin(a) * rr); if (!m.isSprite) m.rotation.set(kind === 'cap' ? 0 : hsh(i, 8) * 3, hsh(i, 9) * 6, 0); }
}
// nubes personales
const CL = {};
function mkCl(name, color, s, emissive = '#000000') { const g = new THREE.Group(); const m = mat(color, { roughness: 1, flatShading: true, emissive });
  [[0, 0, 0, 1.2], [-1.3, -0.2, 0.2, 0.9], [1.3, -0.15, -0.1, 0.95], [0.5, 0.6, 0.3, 0.8], [-0.6, 0.5, -0.4, 0.75]].forEach(([x, y, z, r]) => { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(r * s, 1), m); b.position.set(x * s, y * s, z * s); b.castShadow = false; g.add(b); });
  g.visible = false; scene.add(g); CL[name] = g; return g; }
mkCl('grey', '#9aa3ad', 1); mkCl('pink', '#ffb3d1', 1, '#552233'); mkCl('gold', '#ffe9a0', 1, '#554400'); mkCl('school', '#7d8594', 3.2);
mkCl('pizza', '#ffffff', 0.7, '#555555'); mkCl('black', '#2b2d35', 1.25); mkCl('white', '#ffffff', 1.0, '#666666'); mkCl('forest', '#ffffff', 1.2, '#666666'); mkCl('kid', '#ffffff', 0.55, '#777777'); mkCl('think', '#ffffff', 3.5, '#666666');
const cloudAt = (n, x, y, z, t = 0) => { const c = CL[n]; c.visible = true; c.position.set(x + Math.sin(t * 1.3) * 0.1, y + Math.sin(t * 2) * 0.08, z); return c; };
// rayo
const bolt = new THREE.Group(); { const bm = new THREE.MeshBasicMaterial({ color: '#fff36a' }); let x = 0, y = 0; for (let i = 0; i < 6; i++) { const nx = (i % 2 ? 0.45 : -0.45), seg = bx(0.14, 0.9, 0.14, bm); seg.castShadow = false; seg.position.set(x + nx / 2, y - 0.45, 0); seg.rotation.z = -nx * 0.9; bolt.add(seg); x += nx; y -= 0.9; } }
const boltL = new THREE.PointLight('#fff6b0', 0, 30, 1.2); bolt.add(boltL); scene.add(bolt);
// charco
const puddle = add(new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 0.05, 24), mat('#3f6fb8', { roughness: 0.1, metalness: 0.2 })), 0, 0.33, 0); puddle.scale.z = 0.7;
// paraguas
const umb = new THREE.Group(); { const cn = new THREE.Mesh(new THREE.ConeGeometry(1.9, 0.9, 8, 1, true), mat('#2f8ff0', { side: THREE.DoubleSide })); cn.position.y = 0.45; cn.castShadow = true; umb.add(cn);
  const st = bx(0.08, 2.0, 0.08, mat('#333')); st.position.y = -0.5; umb.add(st); const tip = bx(0.1, 0.3, 0.1, mat('#333')); tip.position.y = 1.0; umb.add(tip); } scene.add(umb);
// colegio (lejos)
const SX = 300;
{ const wt = cv(64, 64, g => { g.fillStyle = '#f2c46d'; g.fillRect(0, 0, 64, 64); g.fillStyle = '#ffffff'; g.fillRect(14, 16, 36, 30); g.fillStyle = '#9fd6ff'; g.fillRect(18, 20, 28, 22); });
  wt.wrapS = wt.wrapT = THREE.RepeatWrapping; wt.repeat.set(6, 2);
  const b = bx(26, 9, 9, new THREE.MeshStandardMaterial({ map: wt, roughness: 0.85 })); b.position.set(SX, 4.5, -10); scene.add(b);
  const rf = bx(27, 0.8, 10, mat('#c94b4b')); rf.position.set(SX, 9.4, -10); scene.add(rf);
  add(signMesh('COLEGIO', '#ffffff', '#2f6fd6', 9, 2), SX, 7.4, -5.44);
  const yard = new THREE.Mesh(new THREE.PlaneGeometry(36, 22), mat('#d47a5a')); yard.rotation.x = -Math.PI / 2; yard.position.set(SX, 0.04, 4); yard.receiveShadow = true; scene.add(yard);
  for (let x = -18; x <= 18; x += 1.2) { const p = bx(0.15, 2, 0.15, mat('#ffffff')); p.position.set(SX + x, 1, 15); scene.add(p); }
  const bar = bx(36, 0.15, 0.15, mat('#ffffff')); bar.position.set(SX, 1.9, 15); scene.add(bar);
  const door = bx(3, 4, 0.3, mat('#2f6fd6')); door.position.set(SX, 2, -5.4); scene.add(door); }
// bosque (lejos)
const FX = -300;
{ const trunkM = mat('#7a5230'), lm = [mat('#2f8a46', { flatShading: true }), mat('#3e9e4a', { flatShading: true }), mat('#246b38', { flatShading: true })];
  for (let i = 0; i < 70; i++) { const a = hsh(i, 11) * 6.283, r = 9 + hsh(i, 12) * 40, x = FX + Math.cos(a) * r, z = Math.sin(a) * r * 0.8 - 6; if (z > 6 && Math.abs(x - FX) < 14) continue;
    const s = 1 + hsh(i, 13) * 0.9; const t = new THREE.Mesh(new THREE.CylinderGeometry(0.4 * s, 0.5 * s, 3.4 * s, 6), trunkM); t.position.set(x, 1.7 * s, z); t.castShadow = true; scene.add(t);
    const l = new THREE.Mesh(new THREE.ConeGeometry(2.4 * s, 5 * s, 7), lm[i % 3]); l.position.set(x, 5.4 * s, z); l.castShadow = true; scene.add(l); }
  const gr = new THREE.Mesh(new THREE.CircleGeometry(60, 32), mat('#4f9a45')); gr.rotation.x = -Math.PI / 2; gr.position.set(FX, 0.03, 0); gr.receiveShadow = true; scene.add(gr); }

// ---------- personajes ----------
// protagonista fijo de Victor (ver PLANTILLA.md)
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const ramon = makeChar({ shirt: '#6b7a5a', pants: '#4a3a2a', hair: 'cap', capColor: '#d63a3a', mustache: true, old: true, scale: 0.76 });
const profe = makeChar({ shirt: '#2f8a5a', pants: '#3a3a5a', hair: 'long', hairColor: '#2b1a10', lashes: true });
const dentist = makeChar({ shirt: '#bfe9f0', coat: '#ffffff', pants: '#5a6a7a', hair: 'short', hairColor: '#3a2a1a', mustache: true });
const sadGuy = makeChar({ shirt: '#5a6f8f', pants: '#333', hair: 'short', hairColor: '#111', scale: 0.74 });
const lovA = makeChar({ shirt: '#ff6fa5', pants: '#4a4a8a', hair: 'long', hairColor: '#6b3f22', lashes: true, scale: 0.72 });
const lovB = makeChar({ shirt: '#3498db', pants: '#2f4f8f', hair: 'short', hairColor: '#d9a441', scale: 0.76 });
const kids = [0, 1, 2, 3].map(i => makeChar({ shirt: ['#ff7eb6', '#00bcd4', '#cddc39', '#ff5252'][i], pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i], hair: i % 2 ? 'short' : 'long', hairColor: ['#2b1a10', '#d9a441', '#a0522d', '#111'][i], lashes: !(i % 2), scale: 0.58 }));
const crowd = [];
const shirts = ['#e74c3c', '#3498db', '#2ecc71', '#9b59b6', '#f1c40f', '#1abc9c', '#e67e22', '#34495e', '#ff7eb6', '#8bc34a', '#00bcd4', '#795548', '#ff5252', '#7c4dff', '#cddc39', '#607d8b'];
const hairs = ['#2b1a10', '#6b3f22', '#d9a441', '#111', '#a0522d', '#c0392b', '#888'];
for (let i = 0; i < 16; i++) crowd.push(makeChar({ shirt: shirts[i], pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i % 4], hair: i % 3 === 0 ? 'long' : 'short', hairColor: hairs[i % 7], lashes: i % 3 === 0, scale: 0.68 + rnd() * 0.12 }));
// Toby (perro de bloques)
const toby = { g: new THREE.Group() }; scene.add(toby.g);
{ const br = mat('#c98a4a'), dk = mat('#6b4022'), wh = mat('#fff3e0'), bk = mat('#1d1d1f'); const g = toby.g;
  const body = bx(1.1, 1.0, 2.0, br); body.position.y = 1.2; g.add(body); const chest = bx(0.9, 0.8, 0.1, wh); chest.position.set(0, 1.15, 1.02); g.add(chest);
  const head = new THREE.Group(); head.position.set(0, 1.95, 1.05); g.add(head); toby.head = head;
  const hd = bx(1.0, 0.95, 0.95, br); head.add(hd); const sn = bx(0.6, 0.45, 0.45, wh); sn.position.set(0, -0.18, 0.65); head.add(sn);
  const ns = bx(0.22, 0.16, 0.1, bk); ns.position.set(0, -0.02, 0.9); head.add(ns);
  for (const x of [-0.24, 0.24]) { const e = bx(0.14, 0.2, 0.05, bk); e.position.set(x, 0.15, 0.49); head.add(e); const ew = bx(0.05, 0.06, 0.02, wh); ew.position.set(x - 0.03, 0.2, 0.52); head.add(ew); }
  const tg = bx(0.22, 0.05, 0.25, mat('#ff6a8a')); tg.position.set(0, -0.42, 0.75); head.add(tg);
  toby.ears = [-0.5, 0.5].map(x => { const e = bx(0.2, 0.6, 0.45, dk); e.position.set(x * 1.1, 0.15, 0); head.add(e); return e; });
  toby.legs = [[-0.35, 0.7], [0.35, 0.7], [-0.35, -0.7], [0.35, -0.7]].map(([x, z]) => { const p = new THREE.Group(); p.position.set(x, 0.85, z); const l = bx(0.3, 0.85, 0.3, br); l.position.y = -0.42; p.add(l); g.add(p); return p; });
  const tail = new THREE.Group(); tail.position.set(0, 1.55, -1.0); const tl = bx(0.18, 0.18, 0.7, dk); tl.position.z = -0.3; tail.add(tl); tail.rotation.x = 0.7; g.add(tail); toby.tail = tail;
  const collar = bx(1.05, 0.15, 0.1, mat('#2f8ff0')); collar.position.set(0, 1.55, 1.03); g.add(collar);
  const tcap = mkCap(); tcap.position.set(0, 0.48, 0); tcap.scale.setScalar(1.15); head.add(tcap); toby.cap = tcap; }
function putDog(x, y, z, ry, t, mode = 'idle', s = 0.8) { const d = toby; d.g.visible = true; d.g.position.set(x, y, z); d.g.rotation.set(0, ry, 0); d.g.scale.setScalar(s);
  d.tail.rotation.y = Math.sin(t * (mode === 'sad' ? 3 : 18)) * (mode === 'sad' ? 0.15 : 0.7); d.tail.rotation.x = mode === 'sad' ? -0.3 : 0.7;
  const w = mode === 'walk' || mode === 'run' ? Math.sin(t * (mode === 'run' ? 16 : 10)) * 0.6 : 0; d.legs.forEach((l, i) => l.rotation.x = (i === 0 || i === 3 ? w : -w));
  d.head.rotation.set(mode === 'sad' ? 0.35 : mode === 'lookUp' ? -0.5 : Math.sin(t * 2) * 0.05, 0, mode === 'idle' ? Math.sin(t * 3) * 0.12 : 0);
  d.ears.forEach((e, i) => e.rotation.z = (i ? -1 : 1) * (mode === 'sad' ? 0.1 : 0.25 + Math.sin(t * 12) * 0.08)); }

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


// ---------- planos ----------
const S = [];
const shot = (s, f) => S.push({ s, f });
const badge = (txt, col, t0) => { fx.badge = { txt, col, t0 }; };
const FV = (x, y, z) => V(FX + x, y, z), SV = (x, y, z) => V(SX + x, y, z);
// nube encima + lluvia
function storm(cl, kind, x, z, cy, t, n = 40, r = 1.8, sp = 5, ground = 0.3) { cloudAt(cl, x, cy, z, t); rain(kind, x, cy - 0.6, z, r, t, n, sp, ground); }
function ramonWalk(t, x, face = 'angry', ps = 'walk', z = -5.5, ry = Math.PI / 2) { put(ramon, x, 0.3, z, ry, ps, face, t); storm('black', 'drop', x, z, 7.2, t, 70, 2.2, 9); puddle.visible = true; puddle.position.set(x, 0.33, z); }
function flashBolt(t, t0, x, y, z) { const k = t - t0; if (k > 0 && k < 0.5) { bolt.visible = (k < 0.12 || (k > 0.2 && k < 0.32)); bolt.position.set(x, y, z); boltL.intensity = bolt.visible ? 40 : 0; fx.flash = bolt.visible ? 0.28 : 0; } }
function yard(t, look = false, pz = false) { kids.forEach((c, i) => { const x = SX - 4.5 + i * 3, z = 4 + (i % 2) * 1.5; put(c, x, 0, z, look ? 0 : Math.PI, look ? 'lookUp' : 'idle', look ? 'shock' : 'meh', t + i); });
  put(kid, SX + 2, 0, 1.5, Math.PI, pz ? 'idle' : 'idle', pz ? 'innocent' : 'happy', t); }
// 0 · llueve lo que piensas (aéreo)
shot(0, (lt, d, t) => { setSky('day'); cam(lt, d, V(-12, 13, 20), V(-8, 10, 15), V(-6, 3, -3), V(-4, 3.4, -3), 55);
  [[crowd[0], -20, -5.5, 'grey', 'hail', 'sad'], [crowd[4], -4, 5.5, 'pink', 'candy', 'smile'], [crowd[7], 12, -5.5, 'gold', 'coin', 'grin']].forEach(([c, x, z, cl, k, f], i) => {
    const xx = x + t * 1.4 * (i % 2 ? -1 : 1); put(c, xx, 0.3, z, i % 2 ? -Math.PI / 2 : Math.PI / 2, 'walk', f, t + i); storm(cl, k, xx, z, 6.4, t, 30, 1.4); }); });
// 1 · lo que piensas (niño con nube de interrogaciones)
shot(WT(0, 'lo') - 0.05, (lt, d, t) => { setSky('day'); put(kid, 2, 0.3, -6, 0.2, 'lookUp', 'happy', t); storm('kid', 'qsmall', 2, -6, 5.6, t, 8, 0.9, 2.2, 3.4);
  badge('LLUEVE LO QUE PIENSAS', '#ffd23f', WT(0, 'piensas')); fx.pop = WT(0, 'piensas');
  cam(lt, d, V(3.4, 3.6, -0.5), V(3.0, 3.3, -1.6), V(2, 3.6, -6), V(2, 3.8, -6), 50, Ez.out); });
// 2 · si estás triste
shot(LS(1), (lt, d, t) => { setSky('day'); const x = -18 + lt * 1.2; put(sadGuy, x, 0.3, -5.5, Math.PI / 2, 'walk', 'sad', t); sadGuy.headG.rotation.x = 0.3;
  storm('grey', 'hail', x, -5.5, 6.6, t, 50, 1.5, 7);
  cam(lt, d, V(x + 5, 3.2, 1.5), V(x + 4, 3.4, 0.5), V(x, 3.4, -5.5), V(x + 0.6, 3.6, -5.5), 50); });
// 3 · granizo en la cabeza
shot(WT(1, 'granizo') - 0.05, (lt, d, t) => { setSky('day'); put(sadGuy, -15, 0.3, -5.5, 0.4, 'scared', 'sad', t); storm('grey', 'hail', -15, -5.5, 6.6, t, 70, 1.3, 9); pile('hail', -15, -5.5, 1.6, 0); fx.pop = WT(1, 'granizo');
  shake = 0.03; cam(lt, d, V(-13.8, 4.6, -2.2), V(-14.0, 4.4, -2.6), V(-15, 3.6, -5.5), V(-15, 3.6, -5.5), 48); });
// 4 · enamorado: llueven caramelos
shot(LS(2), (lt, d, t) => { setSky('day'); put(lovA, -5.2, 0.3, 5.5, Math.PI / 2, 'idle', 'smile', t); put(lovB, -2.8, 0.3, 5.5, -Math.PI / 2, 'idle', 'smile', t + 1);
  storm('pink', 'candy', -4, 5.5, 7.2, t, 50, 2.2, 4);
  cam(lt, d, V(-4, 3.2, -1.5), V(-4, 3.4, -0.5), V(-4, 3.4, 5.5), V(-4, 3.8, 5.5), 50); });
// 5 · caramelos (detalle)
shot(WT(2, 'caramelos') - 0.05, (lt, d, t) => { setSky('day'); put(lovA, -5.2, 0.3, 5.5, Math.PI / 2, 'cheer', 'happy', t); put(lovB, -2.8, 0.3, 5.5, -Math.PI / 2, 'cheer', 'happy', t + 1);
  storm('pink', 'candy', -4, 5.5, 7.2, t, 40, 2.2, 4); pile('candy', -4, 5.5, 2.4, 50); fx.pop = WT(2, 'caramelos');
  cam(lt, d, V(-3, 1.6, 2.4), V(-3.4, 1.4, 2.8), V(-4, 0.6, 5.5), V(-4, 0.8, 5.5), 50); });
// 6 · por eso los dentistas
shot(WT(2, 'por'), (lt, d, t) => { setSky('day'); put(dentist, -24, 0.3, -7.4, 0, 'hips', 'smug', t);
  cam(lt, d, V(-20, 4.2, 2), V(-21.5, 4.0, 0), V(-24, 3.4, -8), V(-24, 3.6, -8), 52); });
// 7 · son millonarios (lluvia de monedas)
shot(WT(2, 'millonarios') - 0.1, (lt, d, t) => { setSky('day'); put(dentist, -24, 0.3, -7.4, 0, 'cheer', 'grin', t); storm('gold', 'coin', -24, -7.4, 7.6, t, 60, 2.2, 6); pile('coin', -24, -6.5, 2.6, 30);
  badge('¡MILLONARIOS!', '#ffd23f', WT(2, 'millonarios')); fx.ding = WT(2, 'millonarios');
  cam(lt, d, V(-24, 3.6, -1.8), V(-24, 3.5, -2.8), V(-24, 3.4, -7.4), V(-24, 3.6, -7.4), 50); });
// 8 · día de examen (colegio)
shot(LS(3), (lt, d, t) => { setSky('day', [200, 900]); cloudAt('school', SX, 17, -6, t); rain('qmark', SX, 15, -2, 11, t, 45, 4, 0.5);
  badge('DÍA DE EXAMEN', '#ffffff', LS(3) + 0.15); yard(t);
  cam(lt, d, SV(10, 6, 26), SV(7, 7, 22), SV(0, 6, -4), SV(0, 7, -4), 55); });
// 9 · caen signos de interrogación
shot(WT(3, 'caen') - 0.05, (lt, d, t) => { setSky('day', [200, 900]); cloudAt('school', SX, 17, -6, t); rain('qmark', SX, 15, 2, 9, t, 45, 4, 0.5); yard(t, true);
  fx.pop = WT(3, 'interrogacion');
  cam(lt, d, SV(-1, 1.6, 10), SV(-0.5, 1.4, 9), SV(0, 6, 0), SV(0, 7.5, 0), 55); });
// 10 · mi profe ni pregunta
shot(LS(4), (lt, d, t) => { setSky('day', [200, 900]); yard(t); put(profe, SX + 0.5, 0, -2, 0, 'hips', 'meh', t);
  cam(lt, d, SV(0.5, 3.6, 4.5), SV(0.5, 3.6, 3.6), SV(0.5, 3.2, -2), SV(0.5, 3.4, -2), 50); });
// 11 · solo mira al cielo
shot(WT(4, 'solo'), (lt, d, t) => { setSky('day', [200, 900]); yard(t, false, true); put(profe, SX + 0.5, 0, -2, 0.4, 'lookUp', 'smug', t); storm('pizza', 'pizza', SX + 2, 1.5, 6.2, t, 10, 1.0, 3.5);
  cam(lt, d, SV(3.0, 1.8, 10), SV(3.0, 1.6, 9.2), SV(1.2, 4.0, -0.5), SV(1.4, 4.6, -0.5), 55); });
// 12 · ¿otra vez pensando en pizza?
shot(LS(5) - 0.1, (lt, d, t) => { setSky('day', [200, 900]); yard(t, false, true); put(profe, SX + 0.5, 0, -2, 0.5, 'hips', 'smug', t); profe.headG.rotation.y = 0.3;
  cam(lt, d, SV(1.6, 3.6, 0.6), SV(1.5, 3.6, 0.2), SV(0.5, 3.5, -2), SV(0.5, 3.5, -2), 46); });
// 13 · pizza
shot(WT(5, 'pizza') - 0.15, (lt, d, t) => { setSky('day', [200, 900]); put(kid, SX + 2, 0, 1.5, Math.PI - 0.3, 'shrug', 'innocent', t); storm('pizza', 'pizza', SX + 2, 1.5, 6.2, t, 14, 1.0, 3.5); pile('pizza', SX + 2, 1.5, 1.3, 8, 18, 0.3);
  fx.pop = WT(5, 'pizza'); cam(lt, d, SV(1.4, 3.2, -2.6), SV(1.5, 3.1, -2.1), SV(2, 2.8, 1.5), SV(2, 2.9, 1.5), 50); });
// 14 · en mi calle vive el señor Ramón
shot(LS(6), (lt, d, t) => { setSky('day'); ramonWalk(t, 18 + lt * 0.9, 'angry');
  cam(lt, d, V(8, 5, 6), V(11, 4.4, 5), V(20, 4, -6), V(21, 4, -6), 52); });
// 15 · el vecino más gruñón
shot(WT(6, 'vecino') - 0.1, (lt, d, t) => { setSky('day'); ramonWalk(t, 21, 'angry', 'hips', -5.5, 0.2);
  badge('EL MÁS GRUÑÓN', '#ff5a5a', WT(6, 'grunon')); fx.boom = WT(6, 'grunon');
  cam(lt, d, V(21.8, 3.8, -1.2), V(21.6, 3.7, -1.9), V(21, 3.5, -5.5), V(21, 3.6, -5.5), 48, Ez.out); });
// 16 · lleva una semana con una nube negra
shot(LS(7), (lt, d, t) => { setSky('day'); const x = 10 + lt * 1.3; ramonWalk(t, x, 'angry'); badge('NUBE NEGRA: 7 DÍAS', '#ffffff', WT(7, 'nube'));
  cam(lt, d, V(x - 4, 9, 6), V(x - 2, 8, 4), V(x, 5, -5.5), V(x + 1, 5.5, -5.5), 52); });
// 16b · nube negra encima (de cerca)
shot(WT(7, 'encima') - 0.1, (lt, d, t) => { setSky('day'); ramonWalk(t, 14, 'angry', 'idle', -5.5, 0.4); cam(lt, d, V(17.5, 3.0, 3.5), V(17.0, 3.2, 2.6), V(14, 4.6, -5.5), V(14, 5.0, -5.5), 52); });
// 17 · truenos
shot(WT(7, 'truenos') - 0.05, (lt, d, t) => { setSky('day'); ramonWalk(t, 16, 'angry', 'idle', -5.5, 0.6); fx.boom = WT(7, 'truenos'); shake = t > WT(7, 'truenos') ? 0.06 : 0;
  cam(lt, d, V(15, 1.2, -1.2), V(15.2, 1.1, -1.5), V(16, 7.0, -5.5), V(16, 7.2, -5.5), 58); });
// 18 · rayos
shot(WT(7, 'rayos') - 0.05, (lt, d, t) => { setSky('day'); ramonWalk(t, 16, 'angry', 'idle', -5.5, 0.6); flashBolt(t, WT(7, 'rayos'), 17.2, 6.6, -5); put(kid, 13, 0.3, -2, 0.9, 'scared', 'scared', t);
  fx.boom = WT(7, 'rayos'); cam(lt, d, V(11, 3.4, 3.5), V(11.5, 3.3, 3), V(15.5, 3.4, -4.5), V(15.5, 3.6, -4.5), 52); });
// 19 · y un charco que le sigue
shot(WT(7, 'y'), (lt, d, t) => { setSky('day'); const x = 14 + lt * 1.6; ramonWalk(t, x, 'angry');
  cam(lt, d, V(x - 5.5, 1.6, 0.5), V(x - 4.8, 1.5, 0.2), V(x, 1.4, -5.5), V(x + 0.4, 1.6, -5.5), 52); });
// 20 · a todas partes (cruzando la calle, el charco detrás)
shot(WT(7, 'todas') - 0.05, (lt, d, t) => { setSky('day'); const z = -5.5 + lt * 3.6; ramonWalk(t, 24, 'angry', 'walk', Math.min(5.5, z), 0);
  cam(lt, d, V(25.5, 5, 13), V(25.2, 4.6, 11.5), V(24, 2.6, -2), V(24, 2.6, -0.5), 50); });
// 21 · los niños cambian de acera
shot(LS(8), (lt, d, t) => { setSky('day'); ramonWalk(t, 20 + lt * 0.8, 'angry');
  kids.slice(0, 3).forEach((c, i) => { const k = Ez.io(clamp(lt / 1.3)); const x = 26 + i * 1.6, z = -5.5 + k * 11; put(c, x, z > 4 || z < -4 ? 0.3 : 0, z, k < 1 ? 0 : -Math.PI / 2, k < 1 ? 'run' : 'idle', 'scared', t + i); });
  cam(lt, d, V(34, 5, 8), V(33, 4.6, 7), V(25, 1.6, 0), V(25, 1.8, 0), 52); });
// 22 · las madres dicen
shot(WT(8, 'las'), (lt, d, t) => { setSky('day'); put(crowd[0], 30, 0.3, 6, 0.7, 'idle', 'meh', t); put(crowd[3], 32.4, 0.3, 6.2, -1.2, 'shrug', 'smug', t + 1); ramonWalk(t, 22, 'angry', 'idle', -5.5, 0.3);
  cam(lt, d, V(33, 3.8, 10.5), V(33.4, 3.6, 10), V(30, 3.2, 5), V(29.6, 3.2, 5), 52); });
// 23 · que odia a todo el mundo
shot(WT(8, 'odia') - 0.05, (lt, d, t) => { setSky('day'); ramonWalk(t, 22, 'angry', 'hips', -5.5, 0.1); flashBolt(t, WT(8, 'todo'), 23, 6.6, -5.2); fx.boom = WT(8, 'todo');
  cam(lt, d, V(22.4, 3.8, -2.4), V(22.4, 3.75, -2.9), V(22, 3.6, -5.5), V(22, 3.6, -5.5), 46); });
// 24 · abrí mi paraguas
shot(LS(9), (lt, d, t) => { setSky('day'); put(kid, 18, 0.3, -2.0, -0.3, 'point', 'determined', t); const k = Ez.back(clamp((t - WT(9, 'abri')) / 0.4));
  umb.visible = true; umb.position.set(18.15, 4.3, -1.7); umb.scale.set(0.3 + 0.7 * k, 1, 0.3 + 0.7 * k); fx.pop = WT(9, 'paraguas');
  cam(lt, d, V(18.6, 3.0, 3.2), V(18.4, 3.0, 2.4), V(18, 3.2, -2), V(18, 3.6, -2), 52); });
// 25 · me metí debajo de su nube
shot(WT(9, 'me'), (lt, d, t) => { setSky('day'); ramonWalk(t, 22, 'meh', 'idle', -5.5, -0.8); const k = Ez.io(clamp(lt / d)); const x = 18 + k * 2.3, z = -2 - k * 3.2;
  put(kid, x, z < -4 ? 0.3 : 0, z, 0.6, 'point', 'determined', t); pose(kid, 'walk', t); kid.armR.rotation.set(-2.4, 0, 0.25); umb.visible = true; umb.position.set(x + 0.2, 4.3, z + 0.3); umb.scale.set(1, 1, 1);
  cam(lt, d, V(14, 6, 4), V(15, 5.5, 3), V(21, 3, -4.5), V(21, 3.4, -5), 52); });
// 26 · y no caían gotas
shot(LS(10), (lt, d, t) => { setSky('day'); put(ramon, 22, 0.3, -5.5, -0.8, 'idle', 'sad', t); cloudAt('black', 21.3, 7.2, -5.2, t); rain('draw', 21.3, 6.6, -5.2, 2.2, t, 30, 2.5); puddle.visible = true; puddle.position.set(22, 0.33, -5.5);
  put(kid, 20.3, 0.3, -5.2, 0.6, 'point', 'shock', t); umb.visible = true; umb.position.set(20.5, 4.3, -4.9);
  cam(lt, d, V(18.4, 3.6, 1.2), V(18.8, 3.5, 0.6), V(21.2, 4.0, -5.2), V(21.2, 4.6, -5.2), 55); });
// 27 · caían dibujos
shot(WT(10, 'caian', 2) - 0.05, (lt, d, t) => { setSky('day'); cloudAt('black', 21.3, 7.2, -5.2, t); rain('draw', 21.3, 6.6, -5.2, 2.2, t, 40, 2.5); pile('draw', 21.3, -5.2, 2.0, 10, 40, 0.33);
  fx.pop = WT(10, 'dibujos'); cam(lt, d, V(23.6, 1.4, -2.2), V(23.2, 1.3, -2.6), V(21.3, 1.4, -5.2), V(21.3, 1.2, -5.2), 52); });
// 28 · dibujos de un perro (primer plano del papel)
shot(WT(10, 'dibujos', 2) - 0.05, (lt, d, t) => { setSky('day'); const p = POOL.draw[49]; p.visible = true; p.position.set(20.6, 2.6, -3.2); p.material.rotation = 0.06 * Math.sin(t * 2); p.scale.set(1.25, 1.25, 1);
  put(kid, 20.3, 0.3, -4.6, Math.PI - 0.1, 'hold', 'shock', t); fx.ding = WT(10, 'perro');
  cam(lt, d, V(20.6, 2.7, -1.0), V(20.6, 2.65, -1.35), V(20.6, 2.6, -3.2), V(20.6, 2.6, -3.2), 50); });
// 29 · llamé a su puerta
shot(LS(11) - 0.1, (lt, d, t) => { setSky('day'); const kk = Math.max(0, Math.sin((t - WT(11, 'puerta')) * 18)); put(kid, 24, 0.3, -7.6, Math.PI, 'pointFwd', 'determined', t); kid.armR.rotation.x = -1.5 - kk * 0.4; fx.pop = WT(11, 'puerta');
  cam(lt, d, V(27, 3.2, -4.5), V(26.6, 3.1, -5), V(24.4, 2.2, -9.4), V(24.4, 2.2, -9.4), 50); });
// 30 · se llama Toby
shot(LS(12) - 0.1, (lt, d, t) => { setSky('day'); put(ramon, 24, 0.3, -9.0, 0, 'idle', 'meh', t); put(kid, 24, 0.3, -6.4, Math.PI, 'idle', 'meh', t); cloudAt('black', 24, 7.6, -8.6, t); rain('drop', 24, 7.0, -8.6, 1.4, t, 30, 6);
  cam(lt, d, V(26.2, 3.4, -4.0), V(25.9, 3.3, -4.4), V(24.6, 3.3, -9.2), V(25.0, 3.3, -9.2), 48); });
// 31 · se escapó hace siete días (cartel)
shot(WT(12, 'se', 2) - 0.05, (lt, d, t) => { setSky('day'); put(ramon, 24, 0.3, -9.0, 0.9, 'pointFwd', 'sad', t); badge('PERDIDO: 7 DÍAS', '#ff5a5a', WT(12, 'siete'));
  cam(lt, d, V(25.3, 2.4, -6.4), V(25.4, 2.3, -6.9), V(25.6, 2.0, -9.4), V(25.6, 2.0, -9.4), 48); });
// 32 · no estaba enfadado
shot(LS(13), (lt, d, t) => { setSky('day'); put(kid, 24, 0.3, -6.4, Math.PI, 'idle', 'shock', t); put(ramon, 24, 0.3, -9.0, 0, 'idle', 'sad', t);
  cam(lt, d, V(22.9, 4.0, -8.1), V(23.0, 3.9, -8.3), V(24.2, 2.6, -6.4), V(24.2, 2.7, -6.4), 50); });
// 33 · estaba preocupado
shot(WT(13, 'estaba', 2) - 0.05, (lt, d, t) => { setSky('day'); put(ramon, 24, 0.3, -9.0, 0, 'idle', 'sad', t); ramon.setFace('scared'); ramon.headG.rotation.x = 0.2; cloudAt('black', 24, 7.6, -8.8, t); rain('drop', 24, 7.0, -8.8, 1.4, t, 30, 4);
  badge('PREOCUPADO', '#8fd0ff', WT(13, 'preocupado')); cam(lt, d, V(24, 3.6, -5.6), V(24, 3.6, -6.0), V(24, 3.4, -9), V(24, 3.4, -9), 46); });
// 34 · junté a todo el pueblo en la plaza
shot(LS(14), (lt, d, t) => { setSky('day', [200, 900]); crowdPlaza(t, 'happy', 'idle', [80, 8]); put(kid, 80, 1.2, 7.5, 0, 'armsUp', 'determined', t); put(ramon, 83, 0.3, 9, -0.6, 'idle', 'sad', t);
  cam(lt, d, V(80, 28, 36), V(80, 20, 28), V(80, 1, 6), V(80, 2, 6), 52); });
// 35 · todos pensamos en Toby a la vez
shot(WT(14, 'todos') - 0.05, (lt, d, t) => { setSky('day', [200, 900]); crowdPlaza(t, i => 'blink', 'idle', [80, 8]); put(kid, 80, 1.2, 7.5, 0, 'idle', 'blink', t); put(ramon, 83, 0.3, 9, -0.6, 'idle', 'blink', t);
  cloudAt('think', 80, 16, 4, t); rain('draw', 80, 14, 4, 7, t, 30, 2.4, 6); badge('TODOS: ¡TOBY!', '#ffd23f', WT(14, 'toby')); fx.ding = WT(14, 'toby');
  cam(lt, d, V(80, 4, 26), V(80, 5.5, 23), V(80, 4, 6), V(80, 7, 6), 55); });
// 36 · y lejos, en el bosque
shot(LS(15), (lt, d, t) => { setSky('day', [120, 500]); cloudAt('forest', FX, 9, -2, t);
  cam(lt, d, FV(-6, 14, 30), FV(-3, 10, 22), FV(0, 4, -2), FV(0, 5, -2), 52); });
// 37 · empezó a llover algo rarísimo
shot(WT(15, 'empezo') - 0.05, (lt, d, t) => { setSky('day', [120, 500]); storm('forest', 'cap', FX, -2, 9, t, 25, 2.2, 3, 0.4);
  cam(lt, d, FV(3, 2.4, 8), FV(2.5, 2.2, 7), FV(0, 5, -2), FV(0, 6, -2), 52); });
// 38 · gorras
shot(WT(15, 'gorras') - 0.05, (lt, d, t) => { setSky('day', [120, 500]); storm('forest', 'cap', FX, -2, 9, t, 35, 2.2, 3, 0.4); pile('cap', FX, -2, 2.4, 18, 40, 0.32); fx.pop = WT(15, 'gorras');
  badge('LLUEVEN GORRAS', '#ff5a5a', WT(15, 'gorras')); cam(lt, d, FV(1.5, 1.6, 2.5), FV(1.3, 1.5, 2.0), FV(0, 1, -2), FV(0, 1.2, -2), 50); });
// 39 · gorras como la del señor Ramón (Toby debajo)
shot(WT(15, 'gorras', 2) - 0.05, (lt, d, t) => { setSky('day', [120, 500]); storm('forest', 'cap', FX, -2, 9, t, 20, 2.2, 3, 0.4); pile('cap', FX, -2, 2.4, 18, 40, 0.32);
  putDog(FX, 0.05, -2, 0.2, t, 'lookUp', 0.9); toby.cap.visible = true;
  cam(lt, d, FV(1.6, 2.6, 5.4), FV(1.2, 2.4, 4.6), FV(0, 1.5, -1.6), FV(0, 1.6, -1.6), 50); });
// 40 · Toby también le echaba de menos (reencuentro)
shot(LS(16), (lt, d, t) => { setSky('day', [120, 500]); pile('cap', FX, -2, 2.4, 18, 40, 0.32); const k = Ez.out(clamp(lt / 1.0));
  put(ramon, FX - 6 + k * 4.6, 0.05, 1, Math.PI * 0.6, k < 1 ? 'run' : 'armsUp', 'happy', t); putDog(FX + 0.4, 0.05 + (k >= 1 ? Math.abs(Math.sin(t * 7)) * 0.5 : 0), 0.4, -1.4, t, 'idle', 0.9); toby.cap.visible = true; fx.ding = WT(16, 'menos');
  cam(lt, d, FV(3.5, 3.4, 10), FV(3.0, 3.2, 8.8), FV(-0.8, 2, 0.6), FV(-0.6, 2.2, 0.6), 52); });
// 41 · ahora el señor Ramón saluda
shot(LS(17), (lt, d, t) => { setSky('day'); put(ramon, 22, 0.3, -5.5, 0.3, 'wave', 'happy', t); putDog(23.6, 0.3, -4.8, -0.4, t, 'idle', 0.8); toby.cap.visible = false;
  put(crowd[2], 16, 0.3, -5.5, Math.PI / 2, 'wave', 'happy', t); put(crowd[5], 27, 0.3, 5.5, -Math.PI / 2, 'wave', 'smile', t + 1);
  cam(lt, d, V(20, 4.4, 8), V(21, 4.0, 5.5), V(22, 3, -5), V(22, 3.2, -5), 52); });
// 42 · en su calle solo llueven pelotas de tenis
shot(WT(17, 'y'), (lt, d, t) => { setSky('day'); put(ramon, 22, 0.3, -5.5, 0.3, 'cheer', 'grin', t); storm('white', 'ball', 22, -4.8, 7.8, t, 55, 3, 5); pile('ball', 22, -4.8, 3, 25, 45, 0.5);
  putDog(24, 0.3 + Math.abs(Math.sin(t * 6)) * 1.1, -4.0, -0.6, t, 'idle', 0.8); toby.cap.visible = false; fx.pop = WT(17, 'tenis'); badge('PELOTAS DE TENIS', '#d8f23a', WT(17, 'pelotas'));
  cam(lt, d, V(25.5, 2.6, 2.5), V(25, 2.5, 1.5), V(22.8, 2.6, -4.8), V(22.8, 2.8, -4.8), 52); });
// 43 · dale like y suscríbete
shot(LS(18), (lt, d, t) => { setSky('day'); put(kid, 0, 0.3, -6.2, 0, 'wave', 'happy', t); fx.sub = WT(18, 'suscribete');
  cam(lt, d, V(0, 2.7, -0.6), V(0, 2.7, -1.4), V(0, 2.3, -6.2), V(0, 2.3, -6.2), 50); });
// 44 · piensa en algo bonito, que se te ve la nube
shot(WT(18, 'y', 2) - 0.05, (lt, d, t) => { setSky('day'); put(kid, 0.6, 0.3, -6.4, -0.2, 'pointFwd', t > WT(18, 'nube') ? 'wink' : 'smug', t); storm('kid', 'candy', 0.6, -6.4, 5.2, t, 14, 0.8, 2.5);
  fx.pop = WT(18, 'nube'); cam(lt, d, V(-0.6, 3.2, -0.4), V(-0.4, 3.2, -1.3), V(0.6, 3.4, -6.4), V(0.6, 3.6, -6.4), 48); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);

// ---------- subtítulos ----------
const KEY = new Set(['pueblo', 'llueve', 'piensas', 'triste', 'granizo', 'enamorado', 'caramelos', 'dentistas', 'millonarios', 'examen', 'colegio', 'interrogacion', 'profe', 'cielo', 'pizza', 'ramon', 'grunon', 'semana', 'nube', 'negra', 'truenos', 'rayos', 'charco', 'acera', 'odia', 'paraguas', 'gotas', 'dibujos', 'perro', 'puerta', 'toby', 'siete', 'dias', 'enfadado', 'preocupado', 'plaza', 'bosque', 'rarisimo', 'gorras', 'menos', 'saluda', 'pelotas', 'tenis', 'like', 'suscribete', 'bonito']);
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
    const tw = ctx.measureText(b.txt).width + W * 0.1;
    ctx.fillStyle = 'rgba(25,12,50,0.82)'; rrect(-tw / 2, -W * 0.075, tw, W * 0.15, W * 0.04); ctx.fill();
    drawText(b.txt, 0, 4, W * 0.072, b.col, '#000', 0.12); ctx.restore(); }
  if (fx.sub != null && t > fx.sub - 0.1) { const k = Ez.back(clamp((t - fx.sub + 0.1) / 0.35)); ctx.save(); ctx.translate(W / 2, H * 0.80); ctx.scale(k, k);
    ctx.fillStyle = '#ffffff'; rrect(-W * 0.33, -W * 0.08, W * 0.66, W * 0.16, W * 0.035); ctx.fill();
    ctx.fillStyle = '#e8303a'; rrect(-W * 0.31, -W * 0.065, W * 0.62, W * 0.13, W * 0.03); ctx.fill();
    ctx.font = `900 ${W * 0.068}px Montserrat`; ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('SUSCRÍBETE', 0, 4); ctx.restore(); }
  if (fx.flash) { ctx.fillStyle = `rgba(255,255,255,${fx.flash})`; ctx.fillRect(0, 0, W, H); }
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.28)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

// ---------- render ----------
export const events = [];
function reset() {
  chars.forEach(c => { c.g.visible = false; c.body.rotation.set(0, 0, 0); });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon', 'tinySign']) if (props[k]) props[k].visible = false;
  for (const k in POOL) POOL[k].forEach(m => { m.visible = false; if (m.isSprite) { m.material.rotation = 0; } });
  POOL.draw[49].scale.set(0.9, 0.9, 1);
  for (const k in CL) CL[k].visible = false;
  bolt.visible = false; boltL.intensity = 0; puddle.visible = false; umb.visible = false; umb.scale.set(1, 1, 1);
  toby.g.visible = false; toby.cap.visible = true;
  tower.set(0); shake = 0; fx = {}; camera.far = 30000;
}
window.renderAt = (t, q = 0.9) => {
  reset(); const s = S.find(s => t >= s.s && t < s.e) || S[S.length - 1];
  s.f(t - s.s, s.e - s.s, t);
  renderer.render(scene, camera);
  ctx.drawImage(renderer.domElement, 0, 0); drawSubs(t); overlays(t);
  return q ? out.toDataURL('image/jpeg', q) : null;
};
window.soundEvents = () => {
  const ev = [];
  S.forEach((s, i) => { reset(); s.f(0.01, s.e - s.s, s.s + 0.01); if (fx.pop) ev.push(['pop', fx.pop]); if (fx.boom) ev.push(['boom', fx.boom]); if (fx.ding) ev.push(['ding', fx.ding]); if (fx.sub) ev.push(['ding', fx.sub]); ev.push(['cut', s.s, i]); });
  return ev;
};
window.DUR = DUR; window.SHOTS = S.map(s => [s.s, s.e]);
window.READY = true;
