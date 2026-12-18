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
props.dentSign.visible = false;
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
const bx = (w, h, d, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = true; b.receiveShadow = true; return b; };
const add = (o, x, y, z) => { o.position.set(x, y, z); scene.add(o); return o; };
const cv = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
// ---------- números en la frente ----------
const numCache = {};
function numTex(txt, col) {
  const k = txt + col; if (numCache[k]) return numCache[k];
  return numCache[k] = cv(256, 160, g => { const sz = txt.length >= 3 ? 104 : 136; g.font = `900 ${sz}px Montserrat`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.lineJoin = 'round'; g.lineWidth = 20; g.strokeStyle = '#ffffff'; g.strokeText(txt, 128, 86); g.lineWidth = 7; g.strokeStyle = '#1b1b2a'; g.strokeText(txt, 128, 86); g.fillStyle = col; g.fillText(txt, 128, 86); });
}
const NUMS = [];
function giveNum(ch, txt, col = '#2b3a8f') {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.66, 0.41), new THREE.MeshBasicMaterial({ map: numTex(txt, col), transparent: true, depthWrite: false }));
  m.position.set(0, 1.0, ch.o.hero ? 0.86 : 0.74); m.renderOrder = 3; ch.headG.add(m); ch.num = m; ch.numTxt = txt; ch.numCol = col; NUMS.push(ch); return m;
}
function setNum(ch, txt, col) { const m = numTex(txt, col || ch.numCol); if (ch.num.material.map !== m) { ch.num.material.map = m; ch.num.material.needsUpdate = true; } }
let NS = 1;
// ---------- objetos ----------
function mkBroom() { const g = new THREE.Group(); const st = bx(0.14, 3.2, 0.14, mat('#a0703a')); st.position.y = -1.3; g.add(st);
  const br = bx(1.3, 0.5, 0.35, mat('#e0b84a')); br.position.y = -3.0; g.add(br); g.visible = false; return g; }
function mkCup() { const g = new THREE.Group(); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.26, 0.6, 14), mat('#ffffff')); g.add(c);
  const cf = new THREE.Mesh(new THREE.CylinderGeometry(0.29, 0.29, 0.05, 14), mat('#5a3418')); cf.position.y = 0.28; g.add(cf);
  const h = bx(0.08, 0.3, 0.2, mat('#ffffff')); h.position.set(0.36, 0, 0); g.add(h); g.position.set(0, -0.2, 0.45); g.visible = false; return g; }
function mkLantern() { const g = new THREE.Group(); const b = bx(0.5, 0.7, 0.5, new THREE.MeshStandardMaterial({ color: '#ffd76a', emissive: '#ffb030', emissiveIntensity: 1.2 })); b.position.y = -0.5; g.add(b);
  const l = new THREE.PointLight('#ffb84a', 0, 14, 1.4); l.position.y = -0.5; g.add(l); g.light = l; g.visible = false; return g; }
// páginas del libro
function portrait(g, x, y, s, hero) {
  g.fillStyle = '#f6d2a8'; g.fillRect(x - 60 * s, y - 60 * s, 120 * s, 120 * s); g.strokeStyle = '#3a2a1a'; g.lineWidth = 5 * s; g.strokeRect(x - 60 * s, y - 60 * s, 120 * s, 120 * s);
  if (hero) { g.fillStyle = '#2b2b30'; g.beginPath(); for (let i = 0; i < 7; i++) g.arc(x - 60 * s + i * 20 * s, y - 64 * s, 20 * s, 0, 7); g.fill(); g.fillRect(x - 64 * s, y - 72 * s, 128 * s, 22 * s); }
  else { g.fillStyle = '#1b1b22'; g.fillRect(x - 40 * s, y - 140 * s, 80 * s, 76 * s); g.fillRect(x - 70 * s, y - 70 * s, 140 * s, 12 * s); }
  g.fillStyle = '#1d1d1f'; g.beginPath(); g.ellipse(x - 24 * s, y - 6 * s, 8 * s, 12 * s, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(x + 24 * s, y - 6 * s, 8 * s, 12 * s, 0, 0, 7); g.fill();
  g.lineWidth = 6 * s; g.beginPath(); if (hero) g.arc(x, y + 18 * s, 22 * s, 0.2, Math.PI - 0.2); else { g.moveTo(x - 30 * s, y + 30 * s); g.lineTo(x + 30 * s, y + 30 * s); } g.stroke();
  if (!hero) { g.fillStyle = '#3a2a1a'; g.fillRect(x - 30 * s, y + 14 * s, 60 * s, 10 * s); }
}
const paper = (g, w, h) => { g.fillStyle = '#f3e6c4'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c9b27a'; g.lineWidth = 10; g.strokeRect(14, 14, w - 28, h - 28); g.textAlign = 'center'; g.textBaseline = 'middle'; };
const pgIndex = cv(512, 660, g => { paper(g, 512, 660); g.fillStyle = '#5a3418'; g.font = '900 54px Montserrat'; g.fillText('EL LIBRO', 256, 200); g.fillText('DE LOS', 256, 270); g.fillText('NÚMEROS', 256, 340);
  g.strokeStyle = '#8a6a3a'; g.lineWidth = 4; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(80, 430 + i * 34); g.lineTo(432, 430 + i * 34); g.stroke(); } });
const pgBlank = cv(64, 64, g => paper(g, 64, 64));
const pg1 = cv(512, 660, g => { paper(g, 512, 660); g.font = '900 150px Montserrat'; g.lineWidth = 12; g.strokeStyle = '#3a2a1a'; g.strokeText('1', 256, 130); g.fillStyle = '#e0b23a'; g.fillText('1', 256, 130);
  portrait(g, 256, 380, 1.3, false); g.fillStyle = '#3a2a1a'; g.font = '900 56px Montserrat'; g.fillText('ALCALDE', 256, 590); });
const pg0 = cv(512, 660, g => { paper(g, 512, 660); g.font = '900 150px Montserrat'; g.lineWidth = 12; g.strokeStyle = '#0b2a40'; g.strokeText('0', 256, 120); g.fillStyle = '#21d4ff'; g.fillText('0', 256, 120);
  portrait(g, 256, 330, 1.2, true); g.fillStyle = '#3a2a1a'; g.font = '900 36px Montserrat';
  ['EL 0 NO ES EL ÚLTIMO.', 'ES EL QUE VA', 'ANTES DEL 1.'].forEach((l, i) => g.fillText(l, 256, 500 + i * 46)); });
// habitación genérica (abierta hacia +z)
function room(x0, wall, floor, w = 16, d = 12, h = 7) {
  const g = new THREE.Group(); g.position.set(x0, 0, 0); scene.add(g);
  const m = (o, x, y, z) => { o.position.set(x, y, z); o.castShadow = false; o.receiveShadow = true; g.add(o); return o; };
  m(new THREE.Mesh(new THREE.BoxGeometry(w, 0.1, d + 4), mat(floor)), 0, 0.0, -d / 2 + 2);
  m(new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.4), mat(wall)), 0, h / 2, -d + 2 - 0.2);
  for (const s of [-1, 1]) m(new THREE.Mesh(new THREE.BoxGeometry(0.4, h, d + 4), mat(wall)), s * (w / 2 + 0.2), h / 2, -d / 2 + 2);
  return g;
}
// hospital
const HX = -300;
{ const r = room(HX, '#dff3ee', '#c9d6de'); const s = signMesh('HOSPITAL', '#ffffff', '#e0303a', 6, 1.4); s.position.set(0, 5.4, -9.75); r.add(s);
  const cross = bx(0.6, 1.8, 0.1, mat('#e0303a')); cross.position.set(-5, 5.4, -9.7); r.add(cross); const c2 = bx(1.8, 0.6, 0.1, mat('#e0303a')); c2.position.set(-5, 5.4, -9.7); r.add(c2);
  const crib = new THREE.Group(); crib.position.set(0, 0, -4); r.add(crib);
  const wd = mat('#ffffff'); const base = bx(2.0, 0.3, 2.8, wd); base.position.y = 0.95; crib.add(base);
  const mt = bx(1.8, 0.2, 2.6, mat('#bfe3ff')); mt.position.y = 1.15; crib.add(mt);
  for (const [x, z] of [[-1, -1.4], [1, -1.4], [-1, 1.4], [1, 1.4]]) { const l = bx(0.15, 2.0, 0.15, wd); l.position.set(x, 1.0, z); crib.add(l); }
  for (const x of [-1, 1]) { const rl = bx(0.12, 0.12, 2.8, wd); rl.position.set(x, 1.9, 0); crib.add(rl); for (let z = -1.2; z <= 1.2; z += 0.4) { const b = bx(0.06, 0.8, 0.06, wd); b.position.set(x, 1.5, z); crib.add(b); } }
  const bl = bx(1.5, 0.25, 1.3, mat('#ffd1e0')); bl.position.set(0, 1.42, 0.55); crib.add(bl); }
// colegio (aula)
const SX = 300;
{ const r = room(SX, '#f6e7c1', '#c79a62'); const bt = cv(512, 256, g => { g.fillStyle = '#2f5a3a'; g.fillRect(0, 0, 512, 256); g.strokeStyle = '#8a5a2a'; g.lineWidth = 16; g.strokeRect(0, 0, 512, 256);
    g.fillStyle = '#ffffff'; g.font = '900 44px Montserrat'; g.textAlign = 'center'; g.fillText('HOY: CONTAMOS', 256, 90); g.fillText('1, 2, 3... 100', 256, 170); });
  const b = new THREE.Mesh(new THREE.PlaneGeometry(8, 4), new THREE.MeshStandardMaterial({ map: bt })); b.position.set(0, 4.2, -9.75); r.add(b);
  for (const z of [-3.5, -0.5]) for (const x of [-3.2, 0, 3.2]) { const d = bx(2.0, 0.15, 1.2, mat('#d9a35a')); d.position.set(x, 1.6, z - 1.0); r.add(d);
    for (const lx of [-0.9, 0.9]) { const l = bx(0.12, 1.6, 0.12, mat('#555')); l.position.set(x + lx, 0.8, z - 1.0); r.add(l); } } }
// sótano
const BX = -420;
const book = {};
{ const r = room(BX, '#4a4458', '#3a3540', 16, 12, 6); const ped = bx(1.6, 1.6, 1.4, mat('#6a6478')); ped.position.set(0, 0.8, -4); r.add(ped);
  for (let i = 0; i < 5; i++) { const st = bx(3, 0.5, 1.2, mat('#5a5468')); st.position.set(-6, 0.25 + i * 0.5, -8.5 + i * 1.2); st.scale.y = 1 + i; st.position.y = (1 + i) * 0.25; r.add(st); }
  const bg = new THREE.Group(); bg.position.set(0, 1.62, -4); r.add(bg); book.g = bg;
  const cov = bx(3.8, 0.16, 2.5, mat('#7a2a2a')); cov.position.y = 0.08; bg.add(cov);
  const blk = bx(3.5, 0.22, 2.3, mat('#efe2bd')); blk.position.y = 0.27; bg.add(blk);
  const P = (tex, x) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(1.72, 2.2), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 })); p.rotation.x = -Math.PI / 2; p.position.set(x, 0.39, 0); bg.add(p); return p; };
  book.L = P(pg0, -0.87); book.R = P(pg1, 0.87);
  const leaf = new THREE.Group(); leaf.position.set(0, 0.41, 0); bg.add(leaf); book.leaf = leaf;
  const lf = new THREE.Mesh(new THREE.PlaneGeometry(1.72, 2.2), new THREE.MeshStandardMaterial({ map: pgIndex, roughness: 0.9 })); lf.rotation.x = -Math.PI / 2; lf.position.set(-0.87, 0.005, 0); leaf.add(lf);
  const lb = new THREE.Mesh(new THREE.PlaneGeometry(1.72, 2.2), new THREE.MeshStandardMaterial({ map: pgBlank, roughness: 0.9 })); lb.rotation.x = Math.PI / 2; lb.position.set(-0.87, -0.005, 0); leaf.add(lb);
  book.glow = new THREE.PointLight('#ffe08a', 0, 9, 1.5); book.glow.position.set(0, 2.2, 0.6); bg.add(book.glow);
  for (const [x, z] of [[-6.5, -9], [6.5, -9], [6.5, -1]]) { const c = bx(0.25, 0.7, 0.25, mat('#fff3d0', { emissive: '#ffcc66', emissiveIntensity: 0.6 })); c.position.set(x, 3.2, z); r.add(c);
    const f = bx(0.12, 0.25, 0.12, new THREE.MeshBasicMaterial({ color: '#ffb030' })); f.position.set(x, 3.7, z); r.add(f);
    const L = new THREE.PointLight('#ffb050', 6, 16, 1.6); L.position.set(x, 4, z + 0.5); r.add(L); } }
// campo de fútbol
const PX = -110;
{ const fld = new THREE.Mesh(new THREE.PlaneGeometry(30, 22), mat('#5cb84a')); fld.rotation.x = -Math.PI / 2; fld.position.set(PX, 0.03, 0); fld.receiveShadow = true; scene.add(fld);
  for (const [w, h, x, z] of [[30, 0.25, 0, -11], [30, 0.25, 0, 11], [0.25, 22, -15, 0], [0.25, 22, 15, 0], [0.25, 22, 0, 0]]) { const l = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat('#ffffff')); l.rotation.x = -Math.PI / 2; l.position.set(PX + x, 0.05, z); scene.add(l); }
  const gm = mat('#ffffff'); for (const x of [-3, 3]) { const p = bx(0.25, 3, 0.25, gm); p.position.set(PX + x, 1.5, -10); scene.add(p); } const cb = bx(6.25, 0.25, 0.25, gm); cb.position.set(PX, 3, -10); scene.add(cb); }
const ball = new THREE.Mesh(new THREE.IcosahedronGeometry(0.35, 1), mat('#ffffff', { flatShading: true })); ball.castShadow = true; scene.add(ball);
// emblema del 1 en la torre
const emb = new THREE.Mesh(new THREE.CircleGeometry(4, 32), new THREE.MeshStandardMaterial({ map: cv(256, 256, g => { g.fillStyle = '#e0b23a'; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill();
  g.fillStyle = '#3a1f5a'; g.font = '900 190px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('1', 128, 140); }), roughness: 0.5, metalness: 0.3 }));
emb.position.set(80, 34, -24.85); scene.add(emb);

// ---------- personajes ----------
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 }); giveNum(kid, '0', '#21d4ff');
const baby = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.3 }); giveNum(baby, '0', '#21d4ff');
const mayor = makeChar({ shirt: '#ffffff', coat: '#3a1f5a', pants: '#2a1a3a', hair: 'tophat', mustache: true, sash: true, scale: 0.8 }); giveNum(mayor, '1', '#e0b23a');
const dos = makeChar({ shirt: '#ffffff', pants: '#222', hair: 'short', hairColor: '#111', scale: 0.74 }); giveNum(dos, '2');
const tres = makeChar({ shirt: '#ff9f1c', pants: '#3a3a5a', hair: 'short', hairColor: '#a0522d', scale: 0.74 }); giveNum(tres, '3');
const cien = makeChar({ shirt: '#8a8f99', pants: '#4a4a4a', hair: 'cap', capColor: '#5a6a7a', scale: 0.84 }); giveNum(cien, '100', '#c0392b');
const nurse = makeChar({ shirt: '#7fd6c2', coat: '#ffffff', pants: '#7fd6c2', hair: 'bun', hairColor: '#6b3f22', lashes: true, scale: 0.76 }); giveNum(nurse, '34');
const doc = makeChar({ shirt: '#bfe9f0', coat: '#ffffff', pants: '#5a6a7a', hair: 'short', hairColor: '#888', mustache: true, old: true, scale: 0.78 }); giveNum(doc, '21');
const capi = makeChar({ shirt: '#e74c3c', pants: '#222', hair: 'short', hairColor: '#d9a441', scale: 0.6 }); giveNum(capi, '9');
const kids = [0, 1, 2, 3].map(i => { const c = makeChar({ shirt: ['#3498db', '#e74c3c', '#3498db', '#e74c3c'][i], pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i], hair: i % 2 ? 'short' : 'long', hairColor: ['#2b1a10', '#d9a441', '#a0522d', '#111'][i], lashes: !(i % 2), scale: 0.58 }); giveNum(c, ['52', '66', '18', '81'][i]); return c; });
const crowd = [];
const shirts = ['#e74c3c', '#3498db', '#2ecc71', '#9b59b6', '#f1c40f', '#1abc9c', '#e67e22', '#34495e', '#ff7eb6', '#8bc34a', '#00bcd4', '#795548', '#ff5252', '#7c4dff', '#cddc39', '#607d8b'];
const hairs = ['#2b1a10', '#6b3f22', '#d9a441', '#111', '#a0522d', '#c0392b', '#888'];
const cnum = ['47', '12', '8', '56', '31', '23', '77', '45', '14', '63', '28', '90', '15', '38', '71', '5'];
for (let i = 0; i < 16; i++) { const c = makeChar({ shirt: shirts[i], pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i % 4], hair: i % 3 === 0 ? 'long' : 'short', hairColor: hairs[i % 7], lashes: i % 3 === 0, scale: 0.68 + rnd() * 0.12 }); giveNum(c, cnum[i]); crowd.push(c); }
const broomC = mkBroom(); cien.handR.add(broomC); const broomM = mkBroom(); mayor.handR.add(broomM);
const cup = mkCup(); dos.handR.add(cup);
const lantern = mkLantern(); mayor.handR.add(lantern);
const page = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.68), new THREE.MeshStandardMaterial({ map: pg0, side: THREE.DoubleSide, roughness: 0.9 })); page.position.set(0, -0.3, 0.5); page.visible = false; kid.handR.add(page);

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
const crowdPos = i => { const a = (i / 15) * Math.PI * 0.9 + 0.15 * Math.PI; const r = 9 + (i % 3) * 2.6; return [80 + Math.cos(a) * r * (i % 2 ? 1 : -1) * 0.95, 8 + Math.sin(a) * r * 0.55]; };
function crowdPlaza(t, face, ps, look = null) {
  crowd.forEach((c, i) => { const [x, z] = crowdPos(i);
    const ry = look ? facing(x, z, look[0], look[1]) : Math.PI + (i % 5 - 2) * 0.1;
    put(c, x, 0.3, z, ry, typeof ps === 'function' ? ps(i) : ps, typeof face === 'function' ? face(i) : face, t + i * 0.37); });
}
// paseantes por la calle (al principio)
function walkers(t, n = 6) { for (let i = 0; i < n; i++) { const c = crowd[i]; const x = -4 + i * 1.6, z = -9 + (i % 3) * 1.6 + t * 1.2;
  put(c, x, 0.02, z, 0, 'walk', ['happy', 'smile', 'meh', 'happy'][i % 4], t + i * 0.3); } }
// sweeping
function sweep(ch, br, t, sp = 6) { br.visible = true; const a = -0.65 + Math.sin(t * sp) * 0.25; ch.armR.rotation.x = a; ch.armL.rotation.x = a + 0.1; ch.armR.rotation.z = -0.2; ch.armL.rotation.z = 0.2; br.rotation.x = 0; }
const holdCup = (t, up = 0) => { cup.visible = true; dos.armR.rotation.x = -1.2 - up; dos.armR.rotation.z = 0; cup.rotation.x = 1.2 + up; };
function fadeNums(list, t, t0, step = 0.2, d = 0.35) { list.forEach((c, i) => { const k = clamp((t - t0 - i * step) / d); c.num.material.opacity = 1 - k; c.num.scale.setScalar(NS * (1 + k * 0.6)); if (k >= 1) c.num.visible = false; }); }
const noNums = () => NUMS.forEach(c => c.num.visible = false);

// ---------- planos ----------
const S = [];
const shot = (s, f) => S.push({ s, f });
const badge = (txt, col, t0) => { fx.badge = { txt, col, t0 }; };
const HV = (x, y, z) => V(HX + x, y, z), SV = (x, y, z) => V(SX + x, y, z), BV = (x, y, z) => V(BX + x, y, z), PV = (x, y, z) => V(PX + x, y, z);
// cámara frente a una cara: personaje en (x,z) mirando con ángulo ry
function faceCam(lt, d, ch, x, y, z, ry, d0, d1, side = 0, fov = 45, dy = 0) {
  const hy = y + 4.75 * ch.g.scale.y + dy; const dx = Math.sin(ry), dz = Math.cos(ry); const sx = Math.cos(ry), sz = -Math.sin(ry);
  cam(lt, d, V(x + dx * d0 + sx * side, hy + 0.1, z + dz * d0 + sz * side), V(x + dx * d1 + sx * side, hy, z + dz * d1 + sz * side), V(x, hy, z), V(x, hy, z), fov);
}
const MZ = -12; // sitio del alcalde en la plaza
// 0 · en este pueblo todos nacemos con un número en la frente
shot(0, (lt, d, t) => { setSky('day'); NS = 1.8; walkers(t);
  cam(lt, d, V(0, 7.5, 9), V(0, 5.2, 7), V(0, 2.4, -5), V(0, 3, -5), 55); badge('UN NÚMERO EN LA FRENTE', '#ffd23f', WT(0, 'numero')); fx.pop = WT(0, 'numero'); });
// 1 · caras con número
shot(WT(0, 'frente') - 0.25, (lt, d, t) => { setSky('day'); put(crowd[0], 2.0, 0.3, -5.5, 0.15, 'idle', 'happy', t); put(crowd[1], 3.5, 0.3, -5.3, -0.15, 'idle', 'smile', t + 1);
  cam(lt, d, V(2.8, 3.9, -0.6), V(2.8, 3.8, -1.3), V(2.8, 3.6, -5.5), V(2.8, 3.7, -5.5), 50, Ez.out); });
// 2 · y el número uno manda
shot(WT(0, 'y'), (lt, d, t) => { setSky('day'); put(mayor, 80, 0.3, MZ, 0, 'chest', 'smug', t); 
  badge('EL 1 MANDA', '#ffd23f', WT(0, 'manda')); fx.boom = WT(0, 'manda');
  cam(lt, d, V(80, 1.6, MZ + 6.5), V(80, 1.9, MZ + 5.6), V(80, 4.6, MZ), V(80, 4.9, MZ), 52); });
// 3 · el dos le lleva el café
shot(LS(1), (lt, d, t) => { setSky('day'); put(mayor, 80, 0.3, MZ, 0, 'hips', 'smug', t); const x = 75 + Math.min(lt, 1.2) * 1.8; put(dos, x, 0.3, MZ + 2.2, facing(x, MZ + 2.2, 80, MZ), lt < 1.2 ? 'walk' : 'idle', 'happy', t); holdCup(t);
  cam(lt, d, V(76.5, 4.0, MZ + 11), V(77, 3.9, MZ + 10), V(77.2, 3.0, MZ + 1), V(77.8, 3.2, MZ + 1), 50); });
// 4 · café (detalle)
shot(WT(1, 'cafe') - 0.1, (lt, d, t) => { setSky('day'); put(mayor, 80, 0.3, MZ, -0.5, 'hips', 'grin', t); put(dos, 77.9, 0.3, MZ + 1.6, facing(77.9, MZ + 1.6, 80, MZ), 'idle', 'happy', t); holdCup(t, 0.15); fx.pop = WT(1, 'cafe');
  cam(lt, d, V(81.8, 4.1, MZ + 6.0), V(81.5, 4.0, MZ + 5.4), V(78.8, 3.3, MZ + 0.8), V(78.8, 3.4, MZ + 0.8), 48); });
// 5 · el tres le ríe los chistes
shot(WT(1, 'tres') - 0.2, (lt, d, t) => { setSky('day'); put(mayor, 80, 0.3, MZ, 0.5, 'point', 'grin', t); put(tres, 82.4, 0.3, MZ + 1.6, facing(82.4, MZ + 1.6, 80, MZ), 'shrug', 'grin', t);
  fx.pop = WT(1, 'chistes'); cam(lt, d, V(81.8, 4.2, MZ + 9.5), V(81.6, 4.0, MZ + 8.5), V(81.2, 3.4, MZ + 0.8), V(81.2, 3.5, MZ + 0.8), 50); });
// 6 · aunque no tengan gracia
shot(WT(1, 'aunque') - 0.05, (lt, d, t) => { setSky('day'); const ry = facing(82.4, MZ + 1.6, 80, MZ); put(tres, 82.4, 0.3, MZ + 1.6, ry, 'shrug', t < WT(1, 'gracia') ? 'grin' : 'meh', t);
  badge('JA, JA, JA...', '#ffffff', WT(1, 'aunque')); faceCam(lt, d, tres, 82.4, 0.3, MZ + 1.6, ry, 2.6, 2.2, 0.3, 45); });
// 7 · y el cien barre la plaza
shot(LS(2), (lt, d, t) => { setSky('day'); const x = 72 + lt * 0.6; put(cien, x, 0.3, -1, 0.9, 'idle', 'sad', t); sweep(cien, broomC, t);
  cam(lt, d, V(x + 4.5, 3.4, 4.5), V(x + 3.5, 3.6, 3.8), V(x, 2.8, -1), V(x + 0.3, 3.2, -1), 52); });
// 8 · todos los días (pasa el tiempo)
shot(WT(2, 'todos') - 0.05, (lt, d, t) => { const k = clamp(lt / d); setSky(['morning', 'day', 'evening', 'night'][Math.min(3, k * 4 | 0)]); props.moon.visible = false;
  const x = 74 + Math.sin(t * 2) * 2; put(cien, x, 0.3, 1, 0.9 + Math.sin(t * 2) * 0.5, 'idle', 'sad', t); sweep(cien, broomC, t, 9);
  badge('TODOS LOS DÍAS', '#ffffff', WT(2, 'todos')); cam(lt, d, V(64, 7, 12), V(65, 6.5, 11), V(75, 2, 0), V(75, 2.2, 0), 52); });
// 9 · yo nací con un cero
const babyPut = (t, face) => { put(baby, HX, 1.42, -2.9, 0, 'idle', face, t); baby.g.rotation.set(-Math.PI / 2, 0, 0); baby.armL.rotation.z = -0.6 + Math.sin(t * 5) * 0.3; baby.armR.rotation.z = 0.6 - Math.sin(t * 5) * 0.3; };
shot(LS(3) - 0.05, (lt, d, t) => { setSky('day'); babyPut(t, 'happy'); NS = 1.8; fx.ding = WT(3, 'cero'); badge('NÚMERO 0', '#21d4ff', WT(3, 'cero'));
  cam(lt, d, HV(0.2, 3.9, -2.2), HV(0.1, 3.0, -3.0), HV(0, 1.6, -4.3), HV(0, 1.6, -4.3), 45, Ez.out); });
// 10 · ¿un cero?
shot(LS(4) - 0.1, (lt, d, t) => { setSky('day'); babyPut(t, 'happy'); put(nurse, HX - 1.9, 0.05, -4.2, Math.PI / 2 - 0.25, 'scared', 'shock', t);
  faceCam(lt, d, nurse, HX - 1.9, 0.05, -4.2, Math.PI / 2 - 0.25, 2.7, 2.3, -0.2, 45, -0.2); });
// 11 · eso no existe
shot(WT(4, 'eso') - 0.05, (lt, d, t) => { setSky('day'); babyPut(t, 'happy'); put(nurse, HX - 1.9, 0.05, -4.2, Math.PI / 2, 'shrug', 'meh', t); put(doc, HX + 1.9, 0.05, -4.0, -Math.PI / 2 + 0.3, 'hips', 'shock', t);
  cam(lt, d, HV(0, 4.4, 4.5), HV(0, 4.0, 3.5), HV(0, 2.6, -4), HV(0, 2.7, -4), 50); });
// 12 · nadie sabía qué significaba
shot(LS(5), (lt, d, t) => { setSky('day'); const x = -2 + lt * 1.2; put(kid, x, 0.3, -5.5, Math.PI / 2, 'walk', 'sad', t);
  [[crowd[2], 4, -6.5], [crowd[3], 6, -4.6], [crowd[5], 1.5, -7.2]].forEach(([c, cx, cz], i) => put(c, cx, 0.3, cz, facing(cx, cz, x, -5.5), i ? 'point' : 'scared', i ? 'shock' : 'meh', t + i));
  badge('¿QUÉ ES UN 0?', '#21d4ff', LS(5) + 0.2); cam(lt, d, V(x + 6.5, 3.6, -2.2), V(x + 5.5, 3.5, -2.5), V(x + 1.5, 3.0, -5.6), V(x + 1.8, 3.0, -5.6), 50); });
// 13 · en el cole me sentaban detrás del cien
const classK = (t) => { put(cien, SX, 0.05, -3.5, Math.PI, 'idle', 'happy', t); [[-3.2, -3.5], [3.2, -3.5], [-3.2, -0.5], [3.2, -0.5]].forEach(([x, z], i) => put(kids[i], SX + x, 0.05, z, Math.PI, 'idle', 'happy', t + i)); };
shot(WT(5, 'en') - 0.05, (lt, d, t) => { setSky('day'); classK(t); put(kid, SX, 0.05, -0.5, Math.PI, 'idle', 'meh', t); kid.body.rotation.z = Math.sin(t * 3) * 0.12;
  cam(lt, d, SV(0.3, 3.1, 4.5), SV(0.2, 3.2, 3.5), SV(0, 3.4, -6), SV(0, 3.5, -6), 50); });
// 14 · detrás del cien (no veo nada)
shot(WT(5, 'detras') - 0.1, (lt, d, t) => { setSky('day'); classK(t); put(kid, SX + 0.5, 0.05, -0.5, Math.PI, 'idle', 'meh', t); kid.body.rotation.z = 0.3;
  fx.pop = WT(5, 'cien'); cam(lt, d, SV(3.4, 3.8, -7.0), SV(3.2, 3.7, -6.6), SV(0.2, 3.0, -1.2), SV(0.3, 3.0, -1.2), 50); });
// 15 · en el fútbol, ni me elegían
const teams = (t, face = 'happy') => { kids.forEach((c, i) => put(c, PX - 3.3 + i * 1.8 + (i > 1 ? 1.2 : 0), 0, -3.4 - (i % 2) * 0.6, 0, 'idle', face, t + i)); };
shot(WT(5, 'en', 2) - 0.05, (lt, d, t) => { setSky('day'); teams(t); put(capi, PX - 0.6, 0, -1.6, -0.4, 'point', 'smug', t); put(kid, PX + 3.4, 0, 2.6, Math.PI + 0.7, 'idle', 'meh', t);
  ball.visible = true; ball.position.set(PX + 2.6, 0.35, 3.0); cam(lt, d, PV(1.5, 5.5, 11), PV(1.2, 4.8, 9.5), PV(0.5, 1.6, -0.5), PV(0.8, 1.8, -0.5), 50); });
// 16 · ni me elegían (solo con el balón)
shot(WT(5, 'elegian') - 0.1, (lt, d, t) => { setSky('day'); put(kid, PX + 3.4, 0, 2.6, 0.3, 'idle', 'sad', t); kid.headG.rotation.x = 0.25;
  ball.visible = true; const bx0 = PX + 2.0 + lt * 1.3; ball.position.set(bx0, 0.35, 3.6); ball.rotation.z = -lt * 4; fx.boom = WT(5, 'elegian');
  faceCam(lt, d, kid, PX + 3.4, 0, 2.6, 0.3, 3.2, 2.6, 0.2, 45, -0.6); });
// 17 · ¡el cero no juega!
shot(LS(6) - 0.1, (lt, d, t) => { setSky('day'); teams(t, 'smug'); const ry = facing(PX - 0.6, -1.6, PX + 3.4, 2.6); put(capi, PX - 0.6, 0, -1.6, ry, 'point', 'shout', t); fx.boom = LS(6);
  shake = 0.02; cam(lt, d, PV(1.8, 3.3, 1.0), PV(1.6, 3.2, 0.6), PV(-0.6, 3.0, -1.6), PV(-0.6, 3.0, -1.6), 46); });
// 18 · el alcalde, el número uno, me vigilaba desde su torre
const BY = 22.5, BZ = -23.3;
shot(LS(7), (lt, d, t) => { setSky('day'); put(mayor, 80, BY, BZ, 0, 'hips', 'angry', t); NS = 1.4;
  cam(lt, d, V(80, 7, 22), V(80, 8, 20), V(80, 25.6, BZ), V(80, 26.0, BZ), 16); });
// 19 · desde su torre (mira abajo)
shot(WT(7, 'vigilaba') - 0.1, (lt, d, t) => { setSky('day'); put(mayor, 80, BY, BZ, 0.1, 'hips', 'angry', t); put(kid, 79, 0.3, 9, Math.PI, 'lookUp', 'scared', t); NS = 2.2;
  cam(lt, d, V(83.6, 29.5, -24.4), V(83.4, 29.0, -24.4), V(79.6, 1, 9), V(79.4, 1, 9), 26); });
// 20 · una noche me colé en la alcaldía
shot(LS(8), (lt, d, t) => { setSky('night'); props.moon.visible = true; props.moon.position.set(150, 330, -700); const z = -12 - lt * 2.2; put(kid, 79, 0.3, z, Math.PI, 'walk', 'scared', t * 0.6);
  cam(lt, d, V(84, 4, z + 9), V(83, 3.6, z + 7), V(79.5, 6, z - 6), V(79.5, 5, z - 6), 55); });
// 21 · alcaldía (puerta)
shot(WT(8, 'alcaldia') - 0.1, (lt, d, t) => { setSky('night'); props.moon.visible = true; put(kid, 79.2, 0.3, -23.4, Math.PI - 0.6, 'scared', 'scared', t); badge('ALCALDÍA', '#ffd23f', WT(8, 'alcaldia'));
  cam(lt, d, V(76.5, 3.2, -19.5), V(77, 3.1, -20.2), V(79.4, 3.0, -24), V(79.4, 3.0, -24), 50); });
// 22 · en el sótano
const bookShow = (glow = 0) => { book.glow.intensity = glow; };
shot(WT(8, 'en', 2) - 0.05, (lt, d, t) => { setSky('night'); const k = clamp(lt / d); const x = BX - 3.5 + k * 2.2, z = 0.5 - k * 2.2; put(kid, x, 0.05, z, facing(x, z, BX, -4), 'walk', 'scared', t * 0.6); bookShow(4);
  cam(lt, d, BV(3.5, 5, 6.5), BV(3, 4.6, 5.5), BV(-1, 2.0, -3.5), BV(-0.6, 2.0, -3.5), 52); });
// 23 · un libro gigante
shot(WT(8, 'libro') - 0.1, (lt, d, t) => { setSky('night'); bookShow(8 + Math.sin(t * 6) * 2); put(kid, BX, 0.05, -1.7, Math.PI, 'idle', 'shock', t);
  badge('EL LIBRO DE LOS NÚMEROS', '#ffd23f', WT(8, 'numeros')); fx.ding = WT(8, 'libro');
  cam(lt, d, BV(-2.2, 4.2, 1.6), BV(-1.6, 4.4, 0.8), BV(0, 1.9, -4), BV(0, 2.0, -4), 52); });
// 24 · página uno: el alcalde
shot(LS(9), (lt, d, t) => { setSky('night'); bookShow(8); fx.pop = WT(9, 'alcalde');
  cam(lt, d, BV(0.87, 5.1, -1.6), BV(0.87, 4.8, -1.9), BV(0.87, 2.0, -4.0), BV(0.87, 2.0, -4.0), 50); });
// 25 · pero antes había otra página
shot(WT(9, 'pero') - 0.05, (lt, d, t) => { setSky('night'); bookShow(8); const t0 = WT(9, 'otra') - 0.2; book.leaf.rotation.z = -Math.PI * Ez.io(clamp((t - t0) / 0.8));
  put(kid, BX - 0.6, 0.05, -1.9, Math.PI, 'pointFwd', 'shock', t); fx.pop = t0;
  cam(lt, d, BV(-3.2, 4.6, -1.0), BV(-2.8, 4.4, -1.4), BV(0, 2.0, -4), BV(0, 2.0, -4), 50); });
// 26 · con mi cara
shot(WT(9, 'con') - 0.05, (lt, d, t) => { setSky('night'); bookShow(10); book.leaf.rotation.z = -Math.PI; fx.ding = WT(9, 'cara');
  cam(lt, d, BV(-0.87, 5.4, -1.3), BV(-0.87, 4.9, -1.8), BV(-0.87, 2.0, -4.0), BV(-0.87, 2.0, -4.0), 50); });
// 27 · el cero no es el último
shot(LS(10), (lt, d, t) => { setSky('night'); bookShow(10); book.leaf.rotation.z = -Math.PI;
  cam(lt, d, BV(-0.87, 4.6, -1.5), BV(-0.87, 4.4, -1.8), BV(-0.87, 2.0, -3.6), BV(-0.87, 2.0, -3.5), 50); });
// 28 · es el que va antes del uno
shot(WT(10, 'es', 2) - 0.05, (lt, d, t) => { setSky('night'); bookShow(10); book.leaf.rotation.z = -Math.PI; put(kid, BX, 0.05, -1.7, Math.PI, 'idle', 'determined', t); NS = 1 + 0.15 * Math.sin(t * 8);
  badge('EL 0 VA ANTES DEL 1', '#21d4ff', WT(10, 'antes')); fx.ding = WT(10, 'uno');
  faceCam(lt, d, kid, BX, 0.05, -1.7, Math.PI, 2.2, 1.7, 0.1, 45); });
// 29 · ¡suelta ese libro!
const mayorLamp = () => { lantern.visible = true; lantern.light.intensity = 20; };
shot(LS(11) - 0.1, (lt, d, t) => { setSky('night'); bookShow(6); book.leaf.rotation.z = -Math.PI; const ry = facing(BX + 3, 1.5, BX, -1.7); put(mayor, BX + 3, 0.05, 1.5, ry, 'pointFwd', 'shout', t); mayorLamp();
  fx.boom = LS(11); shake = 0.03; faceCam(lt, d, mayor, BX + 3, 0.05, 1.5, ry, 3.2, 2.7, 0, 48); });
// 30 · el alcalde lo sabía desde siempre
shot(LS(12), (lt, d, t) => { setSky('night'); bookShow(6); book.leaf.rotation.z = -Math.PI; put(mayor, BX + 3, 0.05, 1.5, facing(BX + 3, 1.5, BX, -1.7), 'pointFwd', 'angry', t); mayorLamp();
  put(kid, BX, 0.05, -1.7, facing(BX, -1.7, BX + 3, 1.5), 'hold', 'determined', t); page.visible = true; page.rotation.x = 1.0;
  cam(lt, d, BV(-2.6, 4.7, -3.2), BV(-2.3, 4.6, -2.9), BV(2.6, 3.2, 1.2), BV(2.6, 3.3, 1.2), 50); });
// 31 · por eso me tenía miedo
shot(WT(12, 'por') - 0.05, (lt, d, t) => { setSky('night'); bookShow(6); const z = 1.5 + lt * 0.6, ry = facing(BX + 3, z, BX, -1.7); put(mayor, BX + 3, 0.05, z, ry, 'scared', 'scared', t); mayorLamp(); lantern.visible = false; lantern.light.intensity = 0;
  mayor.num.material.opacity = 0.55 + 0.45 * Math.sin(t * 25); badge('TENÍA MIEDO', '#8fd0ff', WT(12, 'miedo'));
  faceCam(lt, d, mayor, BX + 3, 0.05, z, ry, 3.6, 3.1, 0.2, 45); });
// 32 · al día siguiente leí esa página en la plaza
const kidCrate = (t, face = 'determined') => { put(kid, 80, 2.0, 9, 0, 'hold', face, t); page.visible = true; page.rotation.x = 1.0; };
shot(LS(13), (lt, d, t) => { setSky('morning', [200, 900]); crowdPlaza(t, 'meh', 'idle', [80, 9]); kidCrate(t);
  cam(lt, d, V(80, 9.5, 31), V(80, 7.5, 27), V(80, 3.5, 7), V(80, 3.5, 7), 52); });
// 33 · delante de todo el pueblo
shot(WT(13, 'delante') - 0.1, (lt, d, t) => { setSky('morning', [200, 900]); crowdPlaza(t, i => i % 3 ? 'shock' : 'meh', 'idle', [80, 9]); kidCrate(t); NS = 1.5;
  cam(lt, d, V(82.2, 6.6, 6.2), V(82.0, 6.4, 6.8), V(80, 3.0, 16), V(80, 3.0, 16), 52); });
// 34 · los números empezaron a borrarse
shot(LS(14), (lt, d, t) => { setSky('morning', [200, 900]); crowdPlaza(t, i => i === 3 ? 'shock' : 'meh', 'idle', [80, 9]); kidCrate(t);
  const [x, z] = crowdPos(3), ry = facing(x, z, 80, 9); fadeNums([crowd[3]], t, WT(14, 'borrarse') - 0.1, 0, 0.6); fx.pop = WT(14, 'borrarse');
  faceCam(lt, d, crowd[3], x, 0.3, z, ry, 3.2, 2.8, 0, 45); });
// 35 · uno a uno
shot(WT(14, 'uno') - 0.15, (lt, d, t) => { setSky('morning', [200, 900]); crowdPlaza(t, 'happy', 'idle', [80, 9]); kidCrate(t, 'happy'); crowd[3].num.visible = false; NS = 1.5;
  const order = [0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15].map(i => crowd[i]).sort((a, b) => a.g.position.x - b.g.position.x);
  fadeNums(order, t, WT(14, 'uno') - 0.05, 0.09); fx.ding = WT(14, 'uno');
  cam(lt, d, V(80, 8.6, 9.4), V(80, 8.4, 9.8), V(80, 3.0, 15.5), V(80, 3.2, 15.5), 55); });
// 36 · ahora nadie manda sobre nadie
shot(LS(15), (lt, d, t) => { setSky('day', [200, 900]); noNums(); crowdPlaza(t, 'happy', i => i % 2 ? 'cheer' : 'wave', [80, 30]);
  put(dos, 78.3, 0.3, 17.5, 0, 'idle', 'smile', t); holdCup(t, 0.6); put(tres, 81.8, 0.3, 17.5, 0, 'cheer', 'grin', t); put(cien, 84.5, 0.3, 16.5, -0.3, 'wave', 'happy', t);
  cam(lt, d, V(80, 4.2, 27), V(80, 4.0, 25.5), V(80, 3.0, 15), V(80, 3.2, 15), 52); });
// 37 · bueno, al alcalde...
shot(WT(15, 'bueno') - 0.05, (lt, d, t) => { setSky('day'); noNums(); put(mayor, 80, 0.3, MZ, 0, 'idle', 'meh', t);
  cam(lt, d, V(81.5, 4.6, MZ + 7), V(81, 4.4, MZ + 6), V(80, 3.6, MZ), V(80, 3.8, MZ), 50); });
// 38 · le salió un número nuevo: el cien
shot(WT(15, 'numero') - 0.1, (lt, d, t) => { setSky('day'); noNums(); const tc = WT(15, 'cien') - 0.05; put(mayor, 80, 0.3, MZ, 0, t < tc ? 'idle' : 'scared', t < tc ? 'meh' : 'shock', t);
  setNum(mayor, '100', '#c0392b'); if (t >= tc) { mayor.num.visible = true; mayor.num.scale.setScalar(Math.max(0.01, popK(t, tc, 0.35))); }
  badge('NÚMERO 100', '#ff5a5a', tc); fx.boom = tc; faceCam(lt, d, mayor, 80, 0.3, MZ, 0, 2.9, 2.4, 0, 45, 0.15); });
// 39 · y barre la plaza
shot(WT(15, 'y') - 0.05, (lt, d, t) => { setSky('day'); noNums(); setNum(mayor, '100', '#c0392b'); mayor.num.visible = true; NS = 1.4;
  const x = 76 + lt * 0.6; put(mayor, x, 0.3, -3, 0.9, 'idle', 'angry', t); sweep(mayor, broomM, t, 8); put(cien, x + 4.5, 0.3, -5.5, -0.6, 'hips', 'smug', t); put(dos, x + 6, 0.3, -6.5, -0.8, 'idle', 'smile', t); holdCup(t, 0.5);
  cam(lt, d, V(x + 1, 4.5, 4.5), V(x + 1.6, 4.2, 3.6), V(x + 1.5, 2.8, -3.5), V(x + 1.9, 3.0, -3.5), 52); });
// 40 · dale like y suscríbete
shot(LS(16), (lt, d, t) => { setSky('day'); noNums(); put(kid, 0, 0.3, -6.2, 0, 'wave', 'happy', t); fx.sub = WT(16, 'suscribete');
  cam(lt, d, V(0, 2.9, -0.8), V(0, 2.9, -1.6), V(0, 2.5, -6.2), V(0, 2.5, -6.2), 50); });
// 41 · o te pongo un cero
shot(WT(16, 'o') - 0.05, (lt, d, t) => { setSky('day'); noNums(); put(kid, 0.4, 0.3, -6.3, -0.15, 'pointFwd', t > WT(16, 'cero') - 0.1 ? 'wink' : 'smug', t); fx.stamp = WT(16, 'cero') - 0.05; fx.boom = fx.stamp;
  cam(lt, d, V(-0.4, 3.3, -1.0), V(-0.3, 3.3, -1.8), V(0.4, 3.3, -6.3), V(0.4, 3.4, -6.3), 48); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);

// ---------- subtítulos ----------
const KEY = new Set(['pueblo', 'numero', 'frente', 'uno', 'manda', 'dos', 'cafe', 'tres', 'chistes', 'gracia', 'cien', 'plaza', 'dias', 'cero', 'existe', 'cole', 'futbol', 'juega', 'alcalde', 'torre', 'noche', 'alcaldia', 'sotano', 'libro', 'gigante', 'numeros', 'pagina', 'cara', 'ultimo', 'antes', 'miedo', 'siempre', 'borrarse', 'nadie', 'nuevo', 'barre', 'like', 'suscribete']);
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
    ctx.strokeStyle = '#e8303a'; ctx.lineWidth = W * 0.03; ctx.beginPath(); ctx.arc(0, 0, W * 0.22, 0, 7); ctx.stroke(); ctx.font = `900 ${W * 0.34}px Montserrat`; ctx.fillStyle = '#e8303a'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('0', 0, W * 0.02); ctx.restore(); }
  if (fx.flash) { ctx.fillStyle = `rgba(255,255,255,${fx.flash})`; ctx.fillRect(0, 0, W, H); }
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.28)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

// ---------- render ----------
export const events = [];
function reset() {
  chars.forEach(c => { c.g.visible = false; c.body.rotation.set(0, 0, 0); c.body.position.set(0, 0, 0); c.headG.rotation.set(0, 0, 0); });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon', 'tinySign', 'tooth']) if (props[k]) props[k].visible = false;
  NUMS.forEach(c => { c.num.visible = true; c.num.material.opacity = 1; c.num.scale.setScalar(1); setNum(c, c.numTxt, c.numCol); });
  NS = 1; broomC.visible = broomM.visible = cup.visible = lantern.visible = page.visible = false; lantern.light.intensity = 0; ball.visible = false;
  book.leaf.rotation.z = 0; book.glow.intensity = 0;
  tower.set(0); shake = 0; fx = {}; camera.far = 30000;
}
function applyNS() { NUMS.forEach(c => { if (c.num.scale.x === 1) c.num.scale.setScalar(NS); c.num.position.y = 1.0 + (c.num.scale.x - 1) * 0.22; }); }
window.renderAt = (t, q = 0.9) => {
  reset(); const s = S.find(s => t >= s.s && t < s.e) || S[S.length - 1];
  s.f(t - s.s, s.e - s.s, t); applyNS();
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
