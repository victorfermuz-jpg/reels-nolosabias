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
const fill = new THREE.PointLight('#b8c8ff', 0, 45, 1); scene.add(fill);
function night(fog = [140, 650]) { setSky('night', fog); fill.intensity = 2.6; hemi.intensity = 0.85; props.moon.visible = true; props.moon.position.set(-150, 300, -700); }

// ---------- pueblo ----------
const fh = 4.2;
const north = [[-60, 3, '#ffd1a1'], [-48, 2, '#f4d58d'], [-36, 2, '#a8d8ea'], [-24, 2, '#e8f4f8'], [-12, 2, '#c7e9b0'], [0, 2, '#f7a1c4'], [12, 2, '#9ec5ff'], [24, 2, '#ffe07a'], [36, 3, '#ffb3a7'], [48, 2, '#d3b8ff']];
const roofs = ['#c94b4b', '#3d6fb6', '#2f8a5a', '#8a4fb3', '#d9822b'];
north.forEach(([x, f, c]) => makeHouse({ x, z: -13, floors: f, wall: c, fh, w: 8, d: 7, roof: roofs[Math.abs(x / 12) % 5 | 0] }));
const south = [[-54, 3], [-42, 3], [-30, 3], [-18, 2], [-6, 3], [6, 3], [18, 4], [30, 3], [42, 2], [54, 3]];
const scol = ['#ffcf9e', '#b5e3d8', '#f6b8c8', '#d8e2a5', '#c6c1ff', '#ffe39a', '#a9d4ff', '#f7c0a0', '#cfe8b0', '#e7c6ff'];
south.forEach(([x, f], i) => makeHouse({ x, z: 13, rot: Math.PI, floors: f, wall: scol[i], fh, w: 8, d: 7, roof: roofs[(i + 2) % 5] }));
// mi casa: una caseta junto a la fábrica
const SHX = -73, SHZ = -13;
const shack = makeHouse({ x: SHX, z: SHZ, floors: 1, wall: '#b89a7a', fh: 3.4, w: 6, d: 5.5, roof: '#7a5a3a', cols: 1, roofH: 2.0 });
buildTown();
props.tooth.visible = false; props.dentSign.visible = false; tower.g.visible = false;
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
const bx = (w, h, d, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = true; b.receiveShadow = true; return b; };
const add = (o, x, y, z) => { o.position.set(x, y, z); scene.add(o); return o; };
const cv = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const txtTex = (txt, w, h, fg, bg = null, font = 0.62, stroke = null) => cv(w, h, g => { if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
  let sz = h * font; g.font = `900 ${sz}px Montserrat`; while (g.measureText(txt).width > w * 0.92) { sz -= 2; g.font = `900 ${sz}px Montserrat`; }
  g.textAlign = 'center'; g.textBaseline = 'middle'; if (stroke) { g.lineJoin = 'round'; g.lineWidth = sz * 0.16; g.strokeStyle = stroke; g.strokeText(txt, w / 2, h / 2 + 3); } g.fillStyle = fg; g.fillText(txt, w / 2, h / 2 + 3); });
// cartel de la panadería
{ const s = signMesh('PANADERÍA', '#f7e2b5', '#8a4a1a', 5.6, 1.2); s.position.set(-24, 3.6, -9.38); scene.add(s); }
// casa con letrero de valor
const shackTag = signMesh('VALOR:\n3.000 MONEDAS', '#ffffff', '#1b1b2a', 3.4, 1.7, 400, 200); shackTag.position.set(SHX + 1.8, 1.6, SHZ + 2.8); shackTag.rotation.y = -0.15; scene.add(shackTag);

// ---------- botes de silencio ----------
const jarGlass = new THREE.MeshStandardMaterial({ color: '#bfe6ff', transparent: true, opacity: 0.55, roughness: 0.1, emissive: '#5ab8ff', emissiveIntensity: 0.45 });
const labelT = cv(512, 96, g => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, 512, 96); g.fillStyle = '#2b3a6a'; g.font = '900 52px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('SHHH', 128, 52); g.fillText('SHHH', 384, 52); });
function mkJar(s = 1) { const g = new THREE.Group();
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 1.0, 20), jarGlass); b.position.y = 0.5; g.add(b);
  const core = new THREE.Mesh(new THREE.SphereGeometry(0.24, 12, 10), new THREE.MeshBasicMaterial({ color: '#e8f6ff' })); core.position.y = 0.55; g.add(core);
  const lab = new THREE.Mesh(new THREE.CylinderGeometry(0.432, 0.432, 0.36, 20, 1, true), new THREE.MeshStandardMaterial({ map: labelT })); lab.position.y = 0.42; g.add(lab);
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.47, 0.47, 0.18, 20), mat('#2b3a6a')); lid.position.y = 1.08; g.add(lid); g.lid = lid; g.scale.setScalar(s); return g; }
// puesto de la tienda
const SPX = 12, SPZ = -8.2;
const shop = new THREE.Group(); shop.position.set(SPX, 0.3, SPZ); scene.add(shop);
{ const c = bx(6, 1.6, 1.2, mat('#b07a45')); c.position.y = 0.8; shop.add(c); const top = bx(6.3, 0.15, 1.4, mat('#7a4f28')); top.position.y = 1.65; shop.add(top);
  const stripes = cv(256, 32, g => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#ffffff' : '#3d6fb6'; g.fillRect(i * 32, 0, 32, 32); } });
  const can = bx(7, 0.2, 2.6, new THREE.MeshStandardMaterial({ map: stripes })); can.position.set(0, 4.7, -0.2); shop.add(can);
  for (const x of [-3.3, 3.3]) { const p = bx(0.18, 3.1, 0.18, mat('#7a4f28')); p.position.set(x, 3.15, 0.9); shop.add(p); }
  for (const x of [-2.6, -1.75, 1.4, 2.5]) { const j = mkJar(1); j.position.set(x, 1.72, 0.1); shop.add(j); } }
const shopSign = signMesh('SILENCIO EN BOTES', '#2b3a6a', '#ffffff', 6.6, 1.2, 640, 120); shopSign.position.set(0, 5.45, 0.9); shop.add(shopSign);
const freeSign = signMesh('SILENCIO GRATIS', '#3ecf6a', '#ffffff', 6.6, 1.2, 640, 120); freeSign.position.set(0, 5.45, 0.92); shop.add(freeSign);
const priceTag = signMesh('100\nMONEDAS', '#fff27a', '#1b1b2a', 1.3, 0.95, 256, 190); priceTag.position.set(-0.45, 3.6, 0.15); shop.add(priceTag);
const heroJar = mkJar(1.15); heroJar.position.set(-0.45, 1.72, 0.1); shop.add(heroJar);
const offerTag = signMesh('OFERTA\n5.000 MONEDAS', '#ff4d4d', '#ffffff', 2.0, 1.25, 320, 200); offerTag.position.set(1.95, 2.45, 0.72); shop.add(offerTag);

// ---------- fábrica de silencio (fachada hacia +x) ----------
const FX = -85, FZ = -6;
const FAC = new THREE.Group(); FAC.position.set(-94, 0, FZ); FAC.rotation.y = Math.PI / 2; scene.add(FAC);
const facWin = [];
{ const body = bx(30, 16, 18, mat('#9aa1ad')); body.position.y = 8; FAC.add(body);
  const band = bx(30.3, 1.2, 18.3, mat('#3d6fb6')); band.position.y = 14.2; FAC.add(band);
  const par = bx(30.6, 0.8, 18.6, mat('#6a707c')); par.position.y = 16.4; FAC.add(par);
  for (const x of [-9, 8]) { const ch = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.6, 10, 12), mat('#7a808c')); ch.position.set(x, 21, -3); ch.castShadow = true; FAC.add(ch);
    const r = new THREE.Mesh(new THREE.CylinderGeometry(1.45, 1.45, 0.8, 12), mat('#d63a3a')); r.position.set(x, 25.6, -3); FAC.add(r); }
  const door = bx(6, 7, 0.3, mat('#4a4f5a')); door.position.set(0, 3.5, 9.1); FAC.add(door);
  const sign = signMesh('FÁBRICA DE SILENCIO', '#e8eef8', '#2b3a6a', 24, 2.6, 1024, 112); sign.position.set(0, 11.6, 9.08); FAC.add(sign);
  for (const [x, y] of [[-12, 4], [-7.5, 4], [7.5, 4], [12, 4], [-12, 8], [-7.5, 8], [7.5, 8], [12, 8], [-2.5, 8], [2.5, 8]]) {
    const w = new THREE.Mesh(new THREE.PlaneGeometry(3, 2.2), new THREE.MeshStandardMaterial({ color: '#2b3140', emissive: '#ffcf6a', emissiveIntensity: 0 })); w.position.set(x, y, 9.04); FAC.add(w); facWin.push(w); }
  const jl = mkJar(3.2); jl.position.set(0, 16.8, 6); FAC.add(jl); }
// enchufe gigante (en la fachada, z mundo = 5)
const SOZ = 5, SOY = 1.9;
{ const s = bx(0.5, 2.6, 2.6, mat('#f2f2f2')); s.position.set(FX + 0.15, SOY, SOZ); scene.add(s);
  for (const dz of [-0.55, 0.55]) { const h = bx(0.1, 0.5, 0.3, mat('#222')); h.position.set(FX + 0.42, SOY, SOZ + dz); scene.add(h); } }
const plug = new THREE.Group(); scene.add(plug);
{ const pb = bx(1.4, 1.3, 1.3, mat('#2b2b30')); pb.position.x = 0.7; plug.add(pb); for (const dz of [-0.55, 0.55]) { const pin = bx(0.8, 0.2, 0.15, mat('#d9b44a', { metalness: 0.6, roughness: 0.3 })); pin.position.set(-0.3, 0, dz); plug.add(pin); }
  const cab = bx(32, 0.35, 0.35, mat('#1d1d22')); cab.position.x = 1.4 + 16; plug.add(cab); }
const sparks = []; { const st = cv(64, 64, g => { g.fillStyle = '#fff6a0'; g.beginPath(); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, r = i % 2 ? 10 : 30; g.lineTo(32 + Math.cos(a) * r, 32 + Math.sin(a) * r); } g.fill(); });
  for (let i = 0; i < 8; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: st, transparent: true, depthWrite: false })); scene.add(s); sparks.push(s); } }
function burst(t, t0, x, y, z, R = 3) { const k = (t - t0) / 0.6; if (k < 0 || k > 1) return; sparks.forEach((s, i) => { const a = i / sparks.length * Math.PI * 2; s.visible = true;
  s.position.set(x + Math.cos(a) * R * k * 0.4, y + Math.sin(a) * R * k, z + Math.cos(a * 1.7) * R * k); s.scale.setScalar(0.9 * (1 - k) + 0.2); }); }

// ---------- ondas de ruido ----------
const ringG = new THREE.TorusGeometry(1, 0.06, 6, 48);
const mkWaves = (col, n = 5) => [...Array(n)].map(() => { const m = new THREE.Mesh(ringG, new THREE.MeshBasicMaterial({ color: col, transparent: true, depthWrite: false, fog: false })); m.visible = false; scene.add(m); return m; });
const wavesA = mkWaves('#ff4d6d'), wavesB = mkWaves('#ffd23f', 4);
function waves(list, t, x, y, z, rx, ry, period = 0.9, R = 30) { list.forEach((m, i) => { const ph = ((t / period) + i / list.length) % 1; m.visible = true; m.position.set(x, y, z); m.rotation.set(rx, ry, 0);
  const r = 0.5 + ph * R; m.scale.set(r, r, r * 0.5); m.material.opacity = 0.9 * (1 - ph); }); }
// zetas, chispas de silencio y "guau"
const zT = cv(128, 128, g => { g.font = '900 110px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = 14; g.strokeStyle = '#1b2a5a'; g.strokeText('Z', 64, 70); g.fillStyle = '#ffffff'; g.fillText('Z', 64, 70); });
const glintT = cv(64, 64, g => { const gr = g.createRadialGradient(32, 32, 0, 32, 32, 30); gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.4, '#a8e0ff'); gr.addColorStop(1, 'rgba(120,200,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });
const spr = (map, n) => [...Array(n)].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, depthWrite: false })); s.visible = false; scene.add(s); return s; });
const zs = spr(zT, 3), glints = spr(glintT, 6);
function floaters(list, t, x, y, z, dx, dz, period = 1.6, size = 1.1, rise = 3) {
  list.forEach((s, i) => { const ph = ((t / period) + i / list.length) % 1; s.visible = true; s.position.set(x + dx * ph + Math.sin(ph * 9 + i) * 0.3, y + ph * rise, z + dz * ph);
    s.scale.setScalar(size * (0.6 + ph * 0.7)); s.material.opacity = ph < 0.15 ? ph / 0.15 : 1 - Math.max(0, (ph - 0.7) / 0.3); });
}
const guau = new THREE.Sprite(new THREE.SpriteMaterial({ map: cv(256, 128, g => { g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(128, 56, 118, 50, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(60, 90); g.lineTo(40, 126); g.lineTo(96, 98); g.fill();
  g.fillStyle = '#555'; g.font = '900 30px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('guau...', 128, 58); }), transparent: true, depthWrite: false })); guau.visible = false; scene.add(guau);

// ---------- personajes ----------
function addCush(ch, col) { const g = new THREE.Group(); for (const x of [-0.86, 0.86]) { const c = bx(0.5, 1.05, 1.05, mat(col)); c.position.set(x, 0.66, 0); g.add(c); }
  const st = bx(2.2, 0.14, 0.3, mat(col)); st.position.set(0, 1.4, 0); g.add(st); ch.headG.add(g); ch.cush = g; g.visible = false; }
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const abu = makeChar({ shirt: '#8fa3b8', pants: '#8fa3b8', hair: 'short', hairColor: '#d9d9de', mustache: true, old: true, scale: 0.7 }); addCush(abu, '#ffd6e0');
const don = makeChar({ shirt: '#ffffff', coat: '#2b2b36', pants: '#1b1b22', hair: 'tophat', mustache: true, scale: 0.82 }); addCush(don, '#ffffff');
const rico = makeChar({ shirt: '#f3d36b', pants: '#f3d36b', hair: 'short', hairColor: '#6b3f22', mustache: true, scale: 0.72 });
const pob1 = makeChar({ shirt: '#9fb8d9', pants: '#9fb8d9', hair: 'short', hairColor: '#2b1a10', scale: 0.62 }); addCush(pob1, '#ffffff');
const pob2 = makeChar({ shirt: '#d9a0b8', pants: '#d9a0b8', hair: 'long', hairColor: '#a0522d', lashes: true, scale: 0.6 }); addCush(pob2, '#ffe27a');
const baker = makeChar({ shirt: '#ffffff', pants: '#3a3a5a', hair: 'short', hairColor: '#6b3f22', mustache: true, scale: 0.78 });
{ const h = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.55, 0.9, 16), mat('#ffffff')); h.position.y = 1.85; baker.headG.add(h); const p = new THREE.Mesh(new THREE.SphereGeometry(0.78, 14, 10), mat('#ffffff')); p.position.y = 2.4; p.scale.y = 0.6; baker.headG.add(p); }
const bride = makeChar({ shirt: '#ffffff', pants: '#ffffff', hair: 'long', hairColor: '#d9a441', lashes: true, scale: 0.68 });
{ const v = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 2.6), new THREE.MeshStandardMaterial({ color: '#ffffff', transparent: true, opacity: 0.75, side: THREE.DoubleSide })); v.position.set(0, 0.4, -0.78); bride.headG.add(v);
  const fl = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.12, 6, 16), mat('#ff8ab0')); fl.rotation.x = Math.PI / 2; fl.position.y = 1.5; bride.headG.add(fl); }
const groom = makeChar({ shirt: '#ffffff', coat: '#1b1b22', pants: '#1b1b22', hair: 'short', hairColor: '#111', scale: 0.74 });
const siSign = ch => { const m = signMesh('SÍ', '#ffffff', '#e0303a', 1.8, 1.3, 256, 184); m.position.set(0, -0.2, 0.75); m.rotation.x = Math.PI / 2 - 0.35; ch.handR.add(m); return m; };
bride.si = siSign(bride); groom.si = siSign(groom);
const vecina = makeChar({ shirt: '#ff9fc4', pants: '#ff9fc4', hair: 'bun', hairColor: '#6b3f22', lashes: true, scale: 0.7 });
const shirts = ['#e74c3c', '#3498db', '#9b59b6', '#f1c40f', '#1abc9c', '#e67e22', '#34495e', '#8bc34a', '#00bcd4', '#795548'];
const hairs = ['#2b1a10', '#6b3f22', '#d9a441', '#111', '#a0522d', '#c0392b', '#888'];
const crowd = shirts.map((s, i) => makeChar({ shirt: s, pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i % 4], hair: i % 3 === 0 ? 'long' : i % 4 === 1 ? 'cap' : 'short', capColor: '#ff7a1a', hairColor: hairs[i % 7], lashes: i % 3 === 0, scale: 0.66 + rnd() * 0.1 }));
// objetos en la mano
const donJar = mkJar(1.3); donJar.rotation.x = Math.PI / 2 - 0.05; donJar.position.set(0, 0, 0.55); don.handR.add(donJar);
const richJar = mkJar(1.1); richJar.rotation.x = 1.2; richJar.position.set(0, 0.1, 0.4); rico.handR.add(richJar);
const torch = new THREE.Group(); { const tb = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.26, 1.0, 10), mat('#333')); torch.add(tb); const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.27, 0.06, 12), new THREE.MeshBasicMaterial({ color: '#fff6c8' })); lens.position.y = -0.52; torch.add(lens); }
torch.position.set(0, 0, 0.2); kid.handR.add(torch);
const torchL = new THREE.SpotLight('#fff1c0', 0, 40, 0.42, 0.5, 1); scene.add(torchL); scene.add(torchL.target);
// perro del panadero
const dog = { g: new THREE.Group() }; scene.add(dog.g);
{ const br = mat('#c98a4a'), dk = mat('#6b4022'), wh = mat('#fff3e0'), bk = mat('#1d1d1f'); const g = dog.g;
  const body = bx(1.1, 1.0, 2.0, br); body.position.y = 1.2; g.add(body); const chest = bx(0.9, 0.8, 0.1, wh); chest.position.set(0, 1.15, 1.02); g.add(chest);
  const head = new THREE.Group(); head.position.set(0, 1.95, 1.05); g.add(head); dog.head = head;
  const hd = bx(1.0, 0.95, 0.95, br); head.add(hd); const sn = bx(0.6, 0.45, 0.45, wh); sn.position.set(0, -0.18, 0.65); head.add(sn);
  const ns = bx(0.22, 0.16, 0.1, bk); ns.position.set(0, -0.02, 0.9); head.add(ns);
  for (const x of [-0.24, 0.24]) { const e = bx(0.14, 0.2, 0.05, bk); e.position.set(x, 0.15, 0.49); head.add(e); const ew = bx(0.05, 0.06, 0.02, wh); ew.position.set(x - 0.03, 0.2, 0.52); head.add(ew); }
  dog.jaw = bx(0.5, 0.12, 0.4, mat('#ff6a8a')); dog.jaw.position.set(0, -0.44, 0.7); head.add(dog.jaw);
  dog.ears = [-0.5, 0.5].map(x => { const e = bx(0.2, 0.6, 0.45, dk); e.position.set(x * 1.1, 0.15, 0); head.add(e); return e; });
  dog.legs = [[-0.35, 0.7], [0.35, 0.7], [-0.35, -0.7], [0.35, -0.7]].map(([x, z]) => { const p = new THREE.Group(); p.position.set(x, 0.85, z); const l = bx(0.3, 0.85, 0.3, br); l.position.y = -0.42; p.add(l); g.add(p); return p; });
  const tail = new THREE.Group(); tail.position.set(0, 1.55, -1.0); const tl = bx(0.18, 0.18, 0.7, dk); tl.position.z = -0.3; tail.add(tl); tail.rotation.x = 0.7; g.add(tail); dog.tail = tail; }
function putDog(x, y, z, ry, t, bark = false, s = 0.8) { const d = dog; d.g.visible = true; d.g.position.set(x, y, z); d.g.rotation.set(0, ry, 0); d.g.scale.setScalar(s);
  d.tail.rotation.y = Math.sin(t * 18) * 0.7; d.head.rotation.set(bark ? -0.15 + Math.abs(Math.sin(t * 7)) * 0.1 : Math.sin(t * 2) * 0.05, 0, 0); d.jaw.position.y = bark ? -0.44 - Math.abs(Math.sin(t * 7)) * 0.08 : -0.44;
  d.ears.forEach((e, i) => e.rotation.z = (i ? -1 : 1) * (0.25 + Math.sin(t * 12) * 0.08)); }
// arco de boda
const arch = new THREE.Group(); scene.add(arch);
{ const am = mat('#ffffff'); for (const x of [-2.6, 2.6]) { const p = bx(0.4, 5, 0.4, am); p.position.set(x, 2.5, 0); arch.add(p); } const tp = bx(5.6, 0.5, 0.5, am); tp.position.y = 5.1; arch.add(tp);
  const fc = ['#ff8ab0', '#ffd23f', '#ff5a7a', '#ffffff']; for (let i = 0; i < 26; i++) { const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.32, 0), mat(fc[i % 4], { flatShading: true }));
    const k = i / 25; const x = k < 0.35 ? -2.6 : k > 0.65 ? 2.6 : -2.6 + (k - 0.35) / 0.3 * 5.2; const y = k < 0.35 ? k / 0.35 * 5 : k > 0.65 ? (1 - k) / 0.35 * 5 : 5.4; f.position.set(x, y, 0.3); arch.add(f); } }
arch.position.set(66, 0.3, -1.5);

// ---------- habitaciones (lejos del pueblo) ----------
function room(x0, wall, floor, w = 16, d = 12, h = 7) {
  const g = new THREE.Group(); g.position.set(x0, 0, 0); scene.add(g);
  const m = (o, x, y, z) => { o.position.set(x, y, z); o.castShadow = false; o.receiveShadow = true; g.add(o); return o; };
  m(new THREE.Mesh(new THREE.BoxGeometry(w, 0.1, d + 4), mat(floor)), 0, 0.0, -d / 2 + 2);
  m(new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.4), mat(wall)), 0, h / 2, -d + 2 - 0.2);
  for (const s of [-1, 1]) m(new THREE.Mesh(new THREE.BoxGeometry(0.4, h, d + 4), mat(wall)), s * (w / 2 + 0.2), h / 2, -d / 2 + 2);
  return g;
}
function mkBed(x, z, frame, blanket, w = 3.0) { const g = new THREE.Group(); g.position.set(x, 0, z); scene.add(g);
  const f = bx(w, 0.9, 5.0, mat(frame)); f.position.y = 0.45; g.add(f); const hb = bx(w, 2.6, 0.3, mat(frame)); hb.position.set(0, 1.3, -2.55); g.add(hb);
  const m = bx(w - 0.2, 0.4, 4.7, mat('#ffffff')); m.position.y = 1.1; g.add(m); const p = bx(w * 0.6, 0.22, 0.9, mat('#eef0ff')); p.position.set(0, 1.4, -1.9); g.add(p);
  const bl = bx(w - 0.1, 0.55, 3.2, mat(blanket)); bl.position.set(0, 1.95, 0.75); g.add(bl); return g; }
const townT = cv(1024, 512, g => { const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#060d2e'); gr.addColorStop(1, '#22386e'); g.fillStyle = gr; g.fillRect(0, 0, 1024, 512);
  g.fillStyle = '#fff'; for (let i = 0; i < 80; i++) g.fillRect((i * 397) % 1024, (i * 131) % 250, 3, 3); g.fillStyle = '#e9e6da'; g.beginPath(); g.arc(820, 110, 50, 0, 7); g.fill();
  for (let i = 0; i < 14; i++) { const x = i * 76 - 10, w = 66, h = 120 + ((i * 53) % 120); g.fillStyle = '#141a33'; g.fillRect(x, 512 - h, w, h); g.beginPath(); g.moveTo(x - 6, 512 - h); g.lineTo(x + w / 2, 512 - h - 40); g.lineTo(x + w + 6, 512 - h); g.fill();
    g.fillStyle = '#ffd76a'; for (let k = 0; k < 4; k++) if ((i + k) % 3) g.fillRect(x + 10 + (k % 2) * 28, 512 - h + 20 + Math.floor(k / 2) * 50, 18, 22); } });
// cuarto del rico
const RICH = 300;
{ const r = room(RICH, '#f6e3a1', '#8a5a2a'); const rug = new THREE.Mesh(new THREE.PlaneGeometry(8, 6), mat('#a0203a')); rug.rotation.x = -Math.PI / 2; rug.position.set(0, 0.06, -4); r.add(rug);
  const pic = signMesh('$', '#e0b23a', '#7a4a10', 2.4, 2.4, 256, 256); pic.position.set(-4.5, 4.4, -9.75); r.add(pic);
  const ns = bx(1.4, 1.4, 1.4, mat('#7a4a20')); ns.position.set(2.7, 0.7, -7.6); r.add(ns);
  const L = new THREE.PointLight('#ffd9a0', 9, 24, 1.4); L.position.set(0, 6, -2); r.add(L); }
const richBed = mkBed(RICH, -6, '#e0b23a', '#c0392b');
const nsJar = mkJar(1.0); nsJar.position.set(RICH + 2.7, 1.4, -7.6); scene.add(nsJar);
// cuarto de los pobres
const POOR = 540;
{ const r = room(POOR, '#a7b4c2', '#7a6a5a'); const L = new THREE.PointLight('#c8d8ff', 6, 22, 1.4); L.position.set(0, 6, -2); r.add(L);
  const w = new THREE.Mesh(new THREE.PlaneGeometry(3, 2.2), new THREE.MeshBasicMaterial({ map: townT })); w.position.set(0, 4.6, -9.78); r.add(w); }
const poorBedA = mkBed(POOR - 1.8, -6, '#8a6a4a', '#7a9a6a', 3.2), poorBedB = mkBed(POOR + 1.8, -6, '#8a6a4a', '#c08a6a', 3.2);
// nuestro cuarto
const OUR = 420;
const ourWinN = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 2.4), new THREE.MeshBasicMaterial({ map: townT })), ourWinD = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 2.4), new THREE.MeshBasicMaterial({ color: '#cfe8ff' }));
const clockF = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 0.5), new THREE.MeshBasicMaterial({ map: txtTex('3:00', 256, 128, '#ff3030', '#120808', 0.75) }));
const ourL = new THREE.PointLight('#ffd9a0', 6, 22, 1.4);
const frame = new THREE.Group();
{ const r = room(OUR, '#c8a27a', '#6a4a2a', 14, 11, 6.5);
  for (const w of [ourWinN, ourWinD]) { w.position.set(-6.97, 3.8, -5.5); w.rotation.y = Math.PI / 2; r.add(w); }
  const ns = bx(1.3, 1.3, 1.3, mat('#7a5230')); ns.position.set(2.5, 0.65, -7.4); r.add(ns); const ck = bx(1.1, 0.62, 0.5, mat('#2b2b30')); ck.position.set(2.5, 1.62, -7.4); r.add(ck);
  clockF.position.set(2.5, 1.63, -7.14); r.add(clockF);
  const pt = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 1.4), new THREE.MeshStandardMaterial({ map: cv(192, 150, g => { g.fillStyle = '#5a3a1a'; g.fillRect(0, 0, 192, 150); g.fillStyle = '#bfe6ff'; g.fillRect(12, 12, 168, 126); g.fillStyle = '#f6d2a8'; g.fillRect(50, 50, 36, 36); g.fillRect(110, 60, 28, 28); g.fillStyle = '#d9d9de'; g.fillRect(46, 40, 44, 12); g.fillStyle = '#111'; g.fillRect(106, 52, 36, 10); }) }));
  pt.position.set(0, 0, 0); frame.add(pt); frame.position.set(-2.8, 4.2, -8.75); r.add(frame);
  ourL.position.set(0, 5.5, -2); r.add(ourL); }
const ourBed = mkBed(OUR, -6, '#8a5a3a', '#5a7fa0');
// interior de la fábrica: cientos de altavoces que apuntan a la ventana (+z)
const FI = -300;
const fiL = new THREE.PointLight('#ff5a6a', 0, 45, 1.1), fiL2 = new THREE.PointLight('#8fb0ff', 0, 40, 1.1);
{ const r = room(FI, '#4f5562', '#30333b', 36, 26, 14);
  const fw = (w, h, x, y) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.5), mat('#4f5562')); b.position.set(x, y, 3.5); r.add(b); };
  fw(11, 14, -12.5, 7); fw(11, 14, 12.5, 7); fw(14, 5, 0, 11.5); fw(14, 2, 0, 1);
  const pane = new THREE.Mesh(new THREE.PlaneGeometry(30, 15), new THREE.MeshBasicMaterial({ map: townT, fog: false })); pane.position.set(0, 6, 12); pane.rotation.y = Math.PI; r.add(pane);
  const pane2 = pane.clone(); pane2.rotation.y = 0; pane2.position.z = 12.01; r.add(pane2);
  const rows = [-6, -9.5, -13, -16.5], base = [0, 1.4, 2.8, 4.2], cols = 15, stack = 3, N = rows.length * cols * stack;
  rows.forEach((z, i) => { if (base[i] > 0) { const p = new THREE.Mesh(new THREE.BoxGeometry(32, base[i], 3.5), mat('#3a3d45')); p.position.set(0, base[i] / 2, z); r.add(p); } });
  const bodyI = new THREE.InstancedMesh(new THREE.BoxGeometry(1.75, 1.95, 1.2), mat('#1d1e24', { roughness: 0.6 }), N);
  const wooI = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.62, 0.62, 0.1, 18), mat('#55586a', { roughness: 0.4, metalness: 0.3 }), N);
  const capI = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.2, 0.2, 0.12, 12), mat('#ff3a4a', { emissive: '#ff2030', emissiveIntensity: 0.6 }), N);
  const tw = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.22, 0.22, 0.1, 12), mat('#55586a'), N);
  const o = new THREE.Object3D(); let k = 0;
  rows.forEach((z, i) => { for (let c = 0; c < cols; c++) for (let s = 0; s < stack; s++) { const x = -14 + c * 2, y = base[i] + 1.0 + s * 2.0;
    o.rotation.set(0, 0, 0); o.position.set(x, y, z); o.updateMatrix(); bodyI.setMatrixAt(k, o.matrix);
    o.rotation.set(Math.PI / 2, 0, 0); o.position.set(x, y - 0.25, z + 0.62); o.updateMatrix(); wooI.setMatrixAt(k, o.matrix);
    o.position.set(x, y - 0.25, z + 0.68); o.updateMatrix(); capI.setMatrixAt(k, o.matrix); o.position.set(x, y + 0.6, z + 0.62); o.updateMatrix(); tw.setMatrixAt(k, o.matrix); k++; } });
  for (const im of [bodyI, wooI, capI, tw]) r.add(im);
  // mesa de control con el botón rojo
  const desk = bx(4, 1.8, 1.6, mat('#3a3d45')); desk.position.set(-10, 0.9, -0.5); r.add(desk);
  const btn = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.7, 0.4, 20), mat('#e0202a', { emissive: '#ff1020', emissiveIntensity: 0.5 })); btn.position.set(-10, 1.98, -0.7); r.add(btn); r.userData.btn = btn;
  const lt = signMesh('RUIDO', '#1b1b22', '#ff3030', 1.9, 0.62, 300, 98); lt.rotation.x = -Math.PI / 2; lt.position.set(-10, 1.81, 0.0); r.add(lt);
  const lf = signMesh('RUIDO', '#1b1b22', '#ff3030', 3.0, 0.9, 300, 90); lf.position.set(-10, 1.1, 0.31); r.add(lf);
  for (let i = 0; i < 6; i++) { const kn = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.15, 10), mat(['#ffd23f', '#3ecf6a', '#4fb3ff'][i % 3])); kn.position.set(-11.6 + (i % 3) * 0.4, 1.85, -1.0 + Math.floor(i / 3) * 0.35); r.add(kn); }
  // micrófono
  const mb = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.1, 16), mat('#222')); mb.position.set(4.85, 0.05, 0.4); r.add(mb);
  const mp = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 2.4, 8), mat('#444')); mp.position.set(4.85, 1.2, 0.4); r.add(mp);
  const mh = new THREE.Mesh(new THREE.CapsuleGeometry(0.17, 0.3, 4, 10), mat('#222', { metalness: 0.4, roughness: 0.4 })); mh.rotation.x = -0.9; mh.position.set(4.85, 2.5, 0.65); r.add(mh);
  fiL.position.set(0, 10, -2); fiL2.position.set(0, 9, 6); r.add(fiL); r.add(fiL2); }
// sala imaginaria: máquinas llenando botes
const CONV = -520, beltJars = [];
const beltT = cv(64, 64, g => { g.fillStyle = '#2b2d35'; g.fillRect(0, 0, 64, 64); g.fillStyle = '#4a4d58'; g.fillRect(0, 0, 10, 64); }); beltT.wrapS = THREE.RepeatWrapping; beltT.repeat.set(30, 1);
{ const r = room(CONV, '#e8f4ff', '#cfd8e0', 22, 12, 9);
  const belt = new THREE.Mesh(new THREE.BoxGeometry(20, 0.3, 2.2), new THREE.MeshStandardMaterial({ map: beltT })); belt.position.set(0, 1.6, -5); r.add(belt);
  for (let x = -9; x <= 9; x += 3) { const l = bx(0.3, 1.5, 2.0, mat('#9aa1ad')); l.position.set(x, 0.75, -5); r.add(l); }
  const nz = bx(1.4, 2.2, 1.4, mat('#9aa1ad')); nz.position.set(0, 5.0, -5); r.add(nz); const tip = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.4, 0.6, 12), mat('#6a707c')); tip.position.set(0, 3.6, -5); r.add(tip);
  const nl = signMesh('SILENCIO', '#2b3a6a', '#ffffff', 2.6, 0.7, 320, 86); nl.position.set(0, 6.6, -4.25); r.add(nl);
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.3, 1.4, 12), new THREE.MeshBasicMaterial({ color: '#bfe6ff', transparent: true, opacity: 0.6 })); beam.position.set(0, 2.85, -5); r.add(beam);
  for (const [x, z] of [[-6, -9.5], [6, -9.5]]) { const g2 = bx(3, 3.4, 1.4, mat('#c8d4e0')); g2.position.set(x, 1.7, z); r.add(g2); const sc = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 1.0), new THREE.MeshBasicMaterial({ color: '#7fe0ff' })); sc.position.set(x, 2.4, z + 0.71); r.add(sc); }
  const L = new THREE.PointLight('#ffffff', 10, 30, 1.2); L.position.set(0, 7, -2); r.add(L);
  for (let i = 0; i < 9; i++) { const j = mkJar(1.0); scene.add(j); beltJars.push(j); } }
function belt(t) { beltT.offset.x = -t * 1.2; beltJars.forEach((j, i) => { const x = ((t * 1.6 + i * 2.2) % 19.8) - 9.9; j.visible = true; j.position.set(CONV + x, 1.75, -5); j.lid.visible = x > 0.3; }); }
// ---------- tiempos ----------
const T = window.TIMING;
const norm = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-zñ0-9]/g, '');
function WT(line, pre, nth = 1) {
  let n = 0; for (const w of T.words) if (w.line === line && norm(w.text) === norm(pre)) { n++; if (n === nth) return w.start; }
  throw new Error('no word ' + line + ' ' + pre);
}
const LS = i => T.lines[i].start;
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
  camera.position.copy(p); camera.fov = fov; camera.updateProjectionMatrix(); camera.lookAt(t); fill.position.copy(p);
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
function faceCam(lt, d, ch, x, y, z, ry, d0, d1, side = 0, fov = 45, dy = 0) {
  const sc = ch.g.scale.y, hy = y + 4.66 * sc, ay = hy - 0.75 * sc + dy * 0.3, cy = hy - 0.2 * sc; d0 *= 1.45; d1 *= 1.45;
  const dx = Math.sin(ry), dz = Math.cos(ry); const sx = Math.cos(ry), sz = -Math.sin(ry);
  cam(lt, d, V(x + dx * d0 + sx * side, cy, z + dz * d0 + sz * side), V(x + dx * d1 + sx * side, cy, z + dz * d1 + sz * side), V(x, ay, z), V(x, ay, z), fov);
}
const S = [];
const shot = (s, f) => S.push({ s, f });
const badge = (txt, col, t0) => { fx.badge = { txt, col, t0 }; };
const at = X => (x, y, z) => V(X + x, y, z);
const lampL = new THREE.PointLight('#ffd9a0', 0, 30, 1.2); lampL.position.set(-72, 7, 11); scene.add(lampL);
const RC = at(RICH), PC = at(POOR), OC = at(OUR), IC = at(FI), CC = at(CONV);
function lie(ch, bed, face, t, jig = 0) { const s = ch.g.scale.y, L = 5.3 * s; put(ch, 0, 0, 0, 0, 'idle', face, t); ch.headG.rotation.y = 0;
  ch.g.rotation.set(-Math.PI / 2, 0, 0); ch.g.position.set(bed.position.x, 1.3 + 0.5 * s + jig, bed.position.z - 2.35 + L); }
function walkers(t, n = 6, x0 = 0) { for (let i = 0; i < n; i++) { const x = x0 + i * 3.4 + t * 1.3 * (i % 2 ? 1 : -1) + (i % 2 ? -6 : 6), z = i % 2 ? -5.0 : -4.3;
  put(crowd[i], x, 0.3, z, i % 2 ? Math.PI / 2 : -Math.PI / 2, 'walk', ['happy', 'smile', 'meh', 'happy'][i % 4], t + i * 0.3); } }
const donShop = (t, ps = 'idle', face = 'smug') => put(don, SPX + 1.6, 0.3, SPZ - 0.85, 0, ps, face, t);
const wpos = o => { o.updateWorldMatrix(true, false); return o.getWorldPosition(new THREE.Vector3()); };
const torchOn = (t) => { torch.visible = true; kid.armR.rotation.x = -1.35; kid.g.updateMatrixWorld(true); const p = wpos(torch); torchL.intensity = 40; torchL.position.copy(p);
  const dir = new THREE.Vector3(0, 0, 1).applyQuaternion(kid.g.quaternion); torchL.target.position.copy(p).addScaledVector(dir, 10).add(V(0, -1.2, 0)); };
const roof = t => waves(wavesA, t, -94, 18, FZ, Math.PI / 2, 0, 0.8, 70);
const fiNight = (k = 1) => { night(); fiL.intensity = 3.2 * k; fiL2.intensity = 1.6; hemi.intensity = 0.5; };
const ourNight = () => { night(); ourWinD.visible = false; ourWinN.visible = true; ourL.intensity = 2.2; ourL.color.set('#8fa0ff'); };

// ================= PLANOS =================
// 0 · En este pueblo, el silencio se vende...
shot(0, (lt, d, t) => { setSky('day'); walkers(t, 6, SPX - 8); donShop(t);
  cam(lt, d, V(SPX, 26, 30), V(SPX + 0.5, 7, 7.5), V(SPX, 2, SPZ), V(SPX + 0.5, 3, SPZ), 52); badge('SILENCIO EN BOTES', '#bfe6ff', WT(0, 'silencio')); });
// 1 · ...en botes
shot(WT(0, 'vende') - 0.1, (lt, d, t) => { setSky('day'); donShop(t); fx.pop = WT(0, 'botes');
  cam(lt, d, V(SPX + 0.4, 3.4, SPZ + 7.0), V(SPX - 0.2, 3.1, SPZ + 5.4), V(SPX - 0.45, 2.7, SPZ), V(SPX - 0.45, 2.8, SPZ), 46, Ez.out); });
// 2 · un bote pequeño cuesta cien monedas
shot(LS(1) - 0.05, (lt, d, t) => { setSky('day'); donShop(t); fx.ding = WT(1, 'cien'); badge('100 MONEDAS', '#fff27a', WT(1, 'cien'));
  cam(lt, d, V(SPX + 1.2, 3.6, SPZ + 5.0), V(SPX + 0.2, 3.5, SPZ + 4.2), V(SPX - 0.45, 3.3, SPZ + 0.2), V(SPX - 0.45, 3.3, SPZ + 0.2), 46); });
// 3 · los ricos lo abren antes de dormir
shot(WT(2, 'los') - 0.05, (lt, d, t) => { setSky('day'); put(rico, RICH + 1.6, 0.05, -3.4, -0.35, 'hold', 'smug', t); richJar.visible = true;
  const k = Ez.out(clamp((t - WT(2, 'abren')) / 0.4)); richJar.lid.position.y = 1.08 + k * 0.9; richJar.lid.rotation.z = k * 0.6;
  if (k > 0) { const p = wpos(richJar); floaters(glints, t, p.x, p.y + 0.6, p.z, 0, 0, 1.0, 0.7, 1.6); }
  badge('LOS RICOS', '#ffd23f', WT(2, 'ricos'));
  cam(lt, d, RC(4.4, 4.0, 4.0), RC(3.6, 3.8, 2.8), RC(1.3, 2.9, -3.6), RC(1.3, 2.9, -3.6), 50); });
// 4 · ...y duermen como bebés
shot(WT(2, 'duermen') - 0.1, (lt, d, t) => { setSky('day'); lie(rico, richBed, 'smile', t); nsJar.lid.position.y = 1.9; floaters(glints, t, RICH + 2.7, 2.2, -7.6, 0, 0, 1.2, 0.6, 1.2);
  floaters(zs, t, RICH + 0.4, 2.6, -7.8, 1.2, 0.8, 1.6, 0.9, 2.6); badge('COMO BEBÉS', '#bfe6ff', WT(2, 'bebes'));
  cam(lt, d, RC(1.4, 6.2, -2.6), RC(1.0, 5.8, -3.2), RC(0.6, 1.9, -7.6), RC(0.6, 1.9, -7.7), 50); });
// 5 · los pobres duermen...
shot(WT(3, 'los') - 0.05, (lt, d, t) => { setSky('day'); lie(pob1, poorBedA, 'meh', t); lie(pob2, poorBedB, 'sad', t); pob1.cush.visible = pob2.cush.visible = true;
  badge('LOS POBRES', '#9fd6ff', WT(3, 'pobres'));
  cam(lt, d, PC(0, 6.8, 1.8), PC(0, 6.2, 0.6), PC(0, 1.6, -6.4), PC(0, 1.6, -6.6), 50); });
// 6 · ...con un cojín en cada oreja
shot(WT(3, 'cojin') - 0.15, (lt, d, t) => { setSky('day'); lie(pob1, poorBedA, 'meh', t); lie(pob2, poorBedB, 'sad', t); pob1.cush.visible = pob2.cush.visible = true;
  fx.pop = WT(3, 'cojin'); badge('UN COJÍN EN CADA OREJA', '#ffd6e0', WT(3, 'cojin'));
  cam(lt, d, PC(-1.4, 5.6, -3.8), PC(-1.5, 5.2, -4.3), PC(-1.8, 2.0, -7.6), PC(-1.8, 2.0, -7.6), 46); });
// 7 · y el perro del panadero
shot(WT(4, 'y') - 0.05, (lt, d, t) => { setSky('day'); put(baker, -24, 0.3, -6.6, 0.1, 'wave', 'happy', t); putDog(-21.8, 0.3, -5.4, -0.3, t);
  badge('EL PERRO', '#ffd23f', WT(4, 'perro'));
  cam(lt, d, V(-18.5, 3.8, 3.2), V(-19.8, 3.4, 1.8), V(-23, 2.2, -6), V(-22.8, 2.2, -6), 50); });
// 8 · aprendió a ladrar en voz baja
shot(WT(4, 'ladrar') - 0.1, (lt, d, t) => { setSky('day'); putDog(-22.2, 0.3, -5.2, 0.35, t, true); guau.visible = true; guau.position.set(-21.5, 2.9, -4.4); guau.scale.set(1.5, 0.75, 1);
  badge('EN VOZ BAJA', '#ffffff', WT(4, 'voz'));
  cam(lt, d, V(-20.4, 2.6, 0.6), V(-20.8, 2.5, -0.3), V(-21.9, 2.1, -5.0), V(-21.9, 2.1, -5.0), 46); });
// 9 · y en las bodas
const wedding = (t, ps) => { put(bride, 65, 0.3, -0.5, 0.1, ps, 'happy', t); put(groom, 67.2, 0.3, -0.5, -0.1, ps, 'happy', t);
  for (let i = 0; i < 8; i++) { const x = 61.5 + (i % 4) * 3, z = 5 + Math.floor(i / 4) * 2.6; put(crowd[i], x, 0.3, z, Math.PI, 'idle', i % 2 ? 'smile' : 'happy', t + i); } };
shot(WT(5, 'y') - 0.05, (lt, d, t) => { setSky('day'); wedding(t, 'idle'); badge('LAS BODAS', '#ff8ab0', WT(5, 'bodas'));
  cam(lt, d, V(66, 8, 15), V(66, 5.5, 11), V(66, 2.5, 0), V(66, 2.6, 0), 50); });
// 10 · los novios se dicen que sí por escrito
shot(WT(5, 'si') - 0.25, (lt, d, t) => { setSky('day'); wedding(t, 'hold'); bride.si.visible = groom.si.visible = true; fx.ding = WT(5, 'si'); badge('SÍ, POR ESCRITO', '#ffffff', WT(5, 'escrito'));
  cam(lt, d, V(66.1, 3.8, 7.6), V(66.1, 3.6, 6.4), V(66.1, 2.9, -0.5), V(66.1, 3.0, -0.5), 50); });
// 11 · yo vivo justo al lado...
shot(LS(6) - 0.1, (lt, d, t) => { setSky('day'); put(kid, SHX, 0, SHZ + 4.6, 0.15, 'wave', 'happy', t);
  cam(lt, d, V(SHX + 1.2, 3.0, SHZ + 12.5), V(SHX + 0.8, 2.7, SHZ + 11), V(SHX, 2.4, SHZ + 3.5), V(SHX, 2.4, SHZ + 3.5), 50); });
// 12 · ...de la fábrica de silencio
shot(WT(6, 'fabrica') - 0.15, (lt, d, t) => { setSky('day'); put(kid, SHX, 0, SHZ + 4.6, 0.15, 'wave', 'happy', t); badge('FÁBRICA DE SILENCIO', '#bfe6ff', WT(6, 'fabrica'));
  cam(lt, d, V(SHX + 8, 5, SHZ + 18), V(SHX + 18, 22, SHZ + 44), V(-80, 5, -8), V(-84, 9, -7), 55); });
// 13 · y cada noche
shot(WT(7, 'y') - 0.05, (lt, d, t) => { night(); facWin.forEach(w => w.material.emissiveIntensity = 0.8); badge('CADA NOCHE', '#9db0ff', WT(7, 'noche'));
  cam(lt, d, V(-28, 30, 32), V(-40, 25, 25), V(-85, 6, -6), V(-86, 7, -6), 52); });
// 14 · a las tres en punto
shot(WT(7, 'tres') - 0.15, (lt, d, t) => { ourNight(); fx.ding = WT(7, 'tres'); badge('3:00', '#ff5050', WT(7, 'tres'));
  cam(lt, d, OC(2.0, 2.4, -4.0), OC(2.2, 2.2, -4.7), OC(2.5, 1.63, -7.14), OC(2.5, 1.63, -7.14), 46); });
// 15 · empieza un ruido horrible
shot(WT(7, 'empieza') - 0.1, (lt, d, t) => { night(); facWin.forEach(w => w.material.emissiveIntensity = 0.8); const on = t > WT(7, 'ruido') - 0.1; if (on) { roof(t); shake = 0.12; }
  fx.boom = WT(7, 'ruido'); badge('RUIDO HORRIBLE', '#ff4d6d', WT(7, 'ruido'));
  cam(lt, d, V(-56, 6, 8), V(-61, 7, 5), V(-90, 11, -6), V(-90, 11, -6), 52); });
// 16 · ¡pum!
shot(WT(8, 'pum') - 0.05, (lt, d, t) => { night(); roof(t); shake = 0.1; shack.g.position.x = SHX + Math.sin(t * 60) * 0.12; fx.boom = WT(8, 'pum'); badge('¡PUM!', '#ff4d6d', WT(8, 'pum'));
  cam(lt, d, V(SHX + 7, 4.5, SHZ + 13), V(SHX + 6, 4.4, SHZ + 12), V(SHX - 1, 3.5, SHZ), V(SHX - 1, 3.5, SHZ), 50); });
// 17 · ¡pum! (el abuelo, con los ojos abiertos)
shot(WT(8, 'pum', 2) - 0.05, (lt, d, t) => { ourNight(); lie(abu, ourBed, 'shock', t, Math.abs(Math.sin(t * 30)) * 0.05); abu.cush.visible = true; frame.rotation.z = Math.sin(t * 40) * 0.12; shake = 0.08;
  fx.boom = WT(8, 'pum', 2); badge('¡PUM, PUM!', '#ff4d6d', WT(8, 'pum', 2));
  cam(lt, d, OC(1.4, 6.0, -2.8), OC(1.1, 5.6, -3.4), OC(0.3, 1.9, -7.6), OC(0.3, 1.9, -7.6), 50); });
// 18 · ¡pum! (todo el pueblo)
shot(WT(8, 'pum', 3) - 0.05, (lt, d, t) => { night(); waves(wavesA, t, -94, 18, FZ, Math.PI / 2, 0, 0.8, 150); shake = 0.1; fx.boom = WT(8, 'pum', 3); badge('¡PUM, PUM, PUM!', '#ff4d6d', WT(8, 'pum', 3));
  cam(lt, d, V(2, 3, 5), V(6, 3.5, 4), V(-6, 7, -13), V(-2, 7.5, -13), 52); });
// 19 · hasta que sale el sol
shot(WT(8, 'hasta') - 0.05, (lt, d, t) => { setSky('morning', [200, 900]); if (t < WT(8, 'sol')) roof(t); badge('HASTA QUE SALE EL SOL', '#ffb27a', WT(8, 'sale'));
  cam(lt, d, V(-55, 10, 16), V(-58, 12, 13), V(-90, 8, -6), V(-90, 9, -6), 52); });
// 20 · mi abuelo no pega ojo
shot(LS(9) - 0.1, (lt, d, t) => { setSky('morning', [200, 900]); lie(abu, ourBed, 'meh', t); abu.cush.visible = true; badge('MI ABUELO', '#ffd6e0', WT(9, 'abuelo'));
  cam(lt, d, OC(-1.2, 6.2, -2.2), OC(-0.7, 5.8, -3.0), OC(0, 1.9, -7.6), OC(0, 1.9, -7.7), 50); });
// 21 · desde hace un año
shot(WT(9, 'desde') - 0.1, (lt, d, t) => { setSky('morning', [200, 900]); lie(abu, ourBed, 'sad', t); abu.cush.visible = true; badge('UN AÑO SIN DORMIR', '#ffffff', WT(9, 'ano'));
  cam(lt, d, OC(0.2, 5.0, -4.2), OC(0.1, 4.7, -4.7), OC(0, 2.0, -7.7), OC(0, 2.0, -7.7), 46); });
// 22 · compra un bote, chaval
shot(LS(10) - 0.15, (lt, d, t) => { setSky('day'); donShop(t, 'pointFwd', 'smug'); donJar.visible = true; badge('DON SILENCIO', '#ffffff', LS(10) + 0.1);
  faceCam(lt, d, don, SPX + 1.6, 0.3, SPZ - 0.85, 0, 4.6, 3.9, 0.9, 48, -0.4); });
// 23 · están de oferta
shot(WT(10, 'estan') - 0.15, (lt, d, t) => { setSky('day'); donShop(t, 'pointFwd', 'grin'); donJar.visible = true; put(kid, SPX + 2.9, 0.3, SPZ + 3.2, Math.PI - 0.3, 'idle', 'meh', t);
  fx.pop = WT(10, 'oferta'); badge('¡OFERTA!', '#ff4d4d', WT(10, 'oferta'));
  cam(lt, d, V(SPX + 0.2, 3.4, SPZ + 9.0), V(SPX + 0.4, 3.3, SPZ + 8.0), V(SPX + 1.4, 3.0, SPZ - 0.5), V(SPX + 1.4, 3.0, SPZ - 0.5), 50); });
// 24 · pero un bote cuesta más...
shot(WT(11, 'pero') - 0.05, (lt, d, t) => { setSky('day'); donShop(t); fx.pop = WT(11, 'cuesta');
  cam(lt, d, V(SPX + 2.3, 3.3, SPZ + 5.6), V(SPX + 2.1, 3.2, SPZ + 4.6), V(SPX + 1.95, 2.9, SPZ + 0.7), V(SPX + 1.95, 2.9, SPZ + 0.7), 46); });
// 25 · ...que nuestra casa
shot(WT(11, 'nuestra') - 0.15, (lt, d, t) => { setSky('day'); shackTag.visible = true; put(kid, SHX - 0.9, 0, SHZ + 4.4, 0.2, 'shrug', 'sad', t); badge('MÁS QUE MI CASA', '#ffd23f', WT(11, 'casa'));
  cam(lt, d, V(SHX + 1.5, 3.2, SHZ + 13), V(SHX + 1.2, 2.9, SHZ + 11.8), V(SHX + 0.4, 2.2, SHZ + 2.8), V(SHX, 2.2, SHZ + 2.8), 50); });
// 26 · así que una noche...
shot(WT(12, 'asi') - 0.05, (lt, d, t) => { night(); const k = clamp(lt / d); const x = -74 - k * 5, z = -1.5 - k * 2.5; put(kid, x, 0, z, facing(x, z, FX, FZ), 'walk', 'determined', t * 0.55); torchOn(t);
  badge('UNA NOCHE...', '#9db0ff', WT(12, 'noche'));
  cam(lt, d, V(-69, 2.8, 4.5), V(-71, 2.6, 2.5), V(-75, 2.2, -2), V(-79, 2.2, -4), 50, Ez.lin); });
// 27 · me colé en la fábrica
shot(WT(12, 'cole') - 0.1, (lt, d, t) => { night(); const k = clamp(lt / d); const x = -81 - k * 2.6; put(kid, x, 0, FZ + 0.4, -Math.PI / 2, 'walk', 'determined', t * 0.55); torchOn(t); fx.pop = WT(12, 'cole');
  cam(lt, d, V(-76, 3.2, -2.2), V(-77.5, 2.9, -3.2), V(-84, 2.8, FZ), V(-85, 2.8, FZ), 50); });
// 28 · esperaba ver máquinas
shot(LS(13) - 0.1, (lt, d, t) => { setSky('day'); belt(t); badge('LO QUE YO ESPERABA...', '#bfe6ff', LS(13));
  cam(lt, d, CC(5.5, 4.8, 3), CC(3.5, 4.2, 1.6), CC(0, 2.4, -5), CC(0, 2.4, -5), 52); });
// 29 · llenando botes de silencio
shot(WT(13, 'llenando') - 0.1, (lt, d, t) => { setSky('day'); belt(t); floaters(glints, t, CONV, 2.3, -5, 0, 0, 0.9, 0.6, 1.2);
  cam(lt, d, CC(1.6, 3.3, -1.2), CC(1.2, 3.0, -2.0), CC(0, 2.5, -5), CC(0, 2.5, -5), 46); });
// 30 · pero solo había altavoces
shot(WT(14, 'pero') - 0.05, (lt, d, t) => { fiNight(0.5); put(kid, FI + 0.8, 0, -1.2 - lt * 0.4, Math.PI, 'walk', 'scared', t * 0.5); torchOn(t);
  fx.boom = WT(14, 'altavoces'); badge('ALTAVOCES', '#ff4d6d', WT(14, 'altavoces'));
  cam(lt, d, IC(4.8, 3.6, 3.0), IC(4.4, 3.4, 2.4), IC(-1, 3.6, -8), IC(-1, 3.8, -8), 50); });
// 31 · cientos
shot(WT(14, 'cientos') - 0.15, (lt, d, t) => { fiNight(1); put(kid, FI + 0.8, 0, -1.6, Math.PI, 'idle', 'shock', t); torchOn(t); badge('CIENTOS', '#ff4d6d', WT(14, 'cientos'));
  cam(lt, d, IC(4, 15, 5), IC(6, 26, 9), IC(0, 2, -9), IC(0, 2, -10), 55); });
// 32 · apuntando al pueblo
shot(WT(14, 'apuntando') - 0.15, (lt, d, t) => { fiNight(1); badge('APUNTANDO AL PUEBLO', '#ffd23f', WT(14, 'pueblo'));
  cam(lt, d, IC(-16, 10.5, -12), IC(-15.5, 10, -10.5), IC(2, 3, 3), IC(2, 3, 3), 52); });
// 33 · y un botón rojo enorme
shot(WT(15, 'y') - 0.05, (lt, d, t) => { fiNight(1); const k = clamp(lt / d); const x = FI - 6.6 - k * 1.4, z = 3.2 - k * 1.2; put(kid, x, 0, z, facing(x, z, FI - 10, -0.5), 'walk', 'meh', t * 0.6); torchOn(t);
  cam(lt, d, IC(-13.5, 4.0, 2.9), IC(-13, 3.8, 2.5), IC(-10, 1.9, -0.5), IC(-10, 2.0, -0.5), 50); });
// 34 · que ponía: ruido
shot(WT(15, 'ponia') - 0.1, (lt, d, t) => { fiNight(1); fx.boom = WT(15, 'ruido'); badge('RUIDO', '#ff3030', WT(15, 'ruido'));
  cam(lt, d, IC(-10, 4.8, 3.2), IC(-10, 4.4, 2.6), IC(-10, 1.85, -0.3), IC(-10, 1.85, -0.3), 46); });
// 35 · la fábrica no vendía silencio
shot(LS(16) - 0.1, (lt, d, t) => { fiNight(1); put(kid, FI - 6, 0, 0.6, 0.3, 'scared', 'shock', t); torch.visible = true; badge('NO VENDÍA SILENCIO', '#ffffff', WT(16, 'silencio'));
  faceCam(lt, d, kid, FI - 6, 0, 0.6, 0.3, 3.2, 2.7, 0, 48, -0.6); });
// 36 · fabricaba el ruido para vendértelo
shot(WT(16, 'fabricaba') - 0.15, (lt, d, t) => { fiNight(1.3); put(don, FI - 10, 0, -2.1, 0, 'idle', 'smug', t); don.armR.rotation.x = -0.75 - Math.max(0, Math.sin(t * 8)) * 0.12;
  waves(wavesA, t, FI, 5, -4.8, 0, 0, 0.7, 16); shake = 0.05; fx.boom = WT(16, 'ruido'); badge('PARA VENDÉRTELO', '#ffd23f', WT(16, 'vendertelo'));
  cam(lt, d, IC(-6.8, 4.0, 3.0), IC(-7.4, 3.8, 2.6), IC(-10, 2.8, -1.6), IC(-10, 2.9, -1.6), 50); });
// 37 · cogí el micrófono y lo conté
shot(LS(17) - 0.1, (lt, d, t) => { fiNight(1); put(kid, FI + 4.5, 0, 1.6, Math.PI, 'hold', 'determined', t); fx.pop = WT(17, 'microfono');
  cam(lt, d, IC(4.1, 2.9, -2.3), IC(4.3, 2.8, -1.7), IC(4.5, 2.7, 1.5), IC(4.5, 2.7, 1.5), 48); });
// 38 · por todos los altavoces
shot(WT(17, 'por') - 0.1, (lt, d, t) => { night(); facWin.forEach(w => w.material.emissiveIntensity = 0.8); waves(wavesB, t, FX + 0.5, 8, FZ, 0, Math.PI / 2, 0.8, 45);
  badge('A TODO VOLUMEN', '#ffd23f', WT(17, 'altavoces'));
  cam(lt, d, V(-50, 8, 15), V(-55, 9, 12), V(-84, 8, -6), V(-84, 8, -6), 52); });
// 39 · ¿que nos ha estado timando?
shot(LS(18) - 0.15, (lt, d, t) => { night(); put(vecina, -40, 0.3, -5.6, 0, 'hips', 'angry', t); for (let i = 0; i < 4; i++) put(crowd[i], -43.5 + i * 2.4, 0.3, -8.4 + (i % 2) * 0.6, 0, 'idle', 'angry', t + i);
  fx.boom = WT(18, 'timando'); faceCam(lt, d, vecina, -40, 0.3, -5.6, 0, 4.8, 4.1, 0, 48, 0.8); });
// 40 · esa misma noche, el pueblo entero...
shot(LS(19) - 0.1, (lt, d, t) => { night(); roof(t); const pts = [vecina, kid, ...crowd];
  pts.forEach((c, i) => { const x = -52 - lt * 6 + (i % 4) * 2.2 + Math.floor(i / 4) * 1.2, z = -2.5 + (i % 4) * 1.6; put(c, x, 0, z, -Math.PI / 2, 'run', 'angry', t + i * 0.2); });
  badge('EL PUEBLO ENTERO', '#ffd23f', WT(19, 'entero'));
  cam(lt, d, V(-38, 20, 2), V(-46, 18, 1), V(-58, 1, 0), V(-66, 1, 0), 52, Ez.lin); });
// 41 · desenchufó los altavoces
shot(WT(19, 'desenchufo') - 0.2, (lt, d, t) => { night(); const T0 = WT(19, 'desenchufo') + 0.2, k = Ez.out(clamp((t - T0) / 0.35)), off = 4 * k;
  if (t < T0) { roof(t); facWin.forEach(w => w.material.emissiveIntensity = 0.8); }
  plug.position.set(FX + 0.45 + off, SOY, SOZ); burst(t, T0, FX + 0.6, SOY, SOZ, 2.5);
  const pts = [vecina, kid, ...crowd.slice(0, 6)]; pts.forEach((c, i) => { const x = FX + 5 + i * 2.1 + off, z = SOZ + (i % 2 ? 0.9 : -0.9);
    put(c, x, 0, z, -Math.PI / 2, 'hold', k > 0.5 ? 'grin' : 'determined', t + i); c.body.rotation.x = -0.25 - k * 0.35; });
  lampL.intensity = 30; fx.boom = T0; badge('¡DESENCHUFADO!', '#ffd23f', T0);
  cam(lt, d, V(-62, 6, 18), V(-63, 6.2, 16.5), V(-77, 2.2, SOZ), V(-77, 2.2, SOZ), 52); });
// 42 · ahora el silencio es gratis
shot(LS(20) - 0.1, (lt, d, t) => { setSky('day'); shopSign.visible = false; freeSign.visible = true; offerTag.visible = priceTag.visible = false;
  for (let i = 0; i < 4; i++) put(crowd[i], SPX - 2.6 + i * 1.8, 0.3, SPZ + 2.2 + (i % 2) * 0.6, Math.PI, 'cheer', 'happy', t + i * 0.3);
  fx.ding = WT(20, 'gratis'); badge('SILENCIO GRATIS', '#3ecf6a', WT(20, 'gratis'));
  cam(lt, d, V(SPX + 5, 6.2, 9), V(SPX + 3, 5.2, 7), V(SPX, 3.2, SPZ), V(SPX, 3.3, SPZ), 50); });
// 43 · y mi abuelo ronca como un tractor
shot(WT(20, 'y') - 0.05, (lt, d, t) => { setSky('day'); lie(abu, ourBed, 'smile', t, Math.abs(Math.sin(t * 14)) * 0.08); ourBed.position.x = OUR + Math.sin(t * 28) * 0.05; abu.g.position.x = ourBed.position.x;
  floaters(zs, t, OUR + 0.4, 2.6, -7.7, 1.5, 0.6, 1.0, 1.2, 2.8); fx.pop = WT(20, 'ronca'); badge('COMO UN TRACTOR', '#ffd23f', WT(20, 'tractor'));
  cam(lt, d, OC(1.6, 6.0, -2.6), OC(1.1, 5.6, -3.4), OC(0.3, 2.0, -7.6), OC(0.3, 2.0, -7.6), 50); });
// 44 · y el dueño vive en su fábrica
shot(LS(21) - 0.1, (lt, d, t) => { fiNight(1.2); put(don, FI - 1, 0, -2.2, 0.1, 'scared', 'angry', t); waves(wavesA, t, FI, 5, -4.8, 0, 0, 0.7, 16); shake = 0.05; badge('EL DUEÑO', '#ffffff', WT(21, 'dueno'));
  cam(lt, d, IC(2.4, 4.4, 6.2), IC(1.6, 4.2, 5.2), IC(-0.8, 3.4, -4), IC(-0.8, 3.6, -4), 50); });
// 45 · con un cojín en cada oreja
shot(WT(21, 'con') - 0.1, (lt, d, t) => { fiNight(1.2); put(don, FI - 1, 0, -2.2, 0.1, 'idle', 'angry', t); don.cush.visible = true; waves(wavesA, t, FI, 5, -4.8, 0, 0, 0.7, 16); shake = 0.03;
  fx.pop = WT(21, 'cojin'); badge('UN COJÍN EN CADA OREJA', '#ffffff', WT(21, 'cojin'));
  faceCam(lt, d, don, FI - 1, 0, -2.2, 0.1, 3.8, 3.2, 0, 48, -0.5); });
// 46 · dale like y suscríbete
shot(LS(22) - 0.1, (lt, d, t) => { setSky('day'); lie(abu, ourBed, 'smile', t); floaters(zs, t, OUR + 0.4, 2.6, -7.7, 1.2, 0.6, 1.6, 0.9, 2.4); put(kid, OUR + 3.4, 0.05, -2.8, -0.1, 'wave', 'happy', t);
  fx.sub = WT(22, 'suscribete');
  cam(lt, d, OC(2.2, 3.2, 4.6), OC(2.2, 3.1, 3.6), OC(2.4, 2.5, -3.5), OC(2.4, 2.5, -3.5), 50); });
// 47 · pero bajito, que el abuelo está durmiendo
shot(WT(22, 'pero') - 0.1, (lt, d, t) => { setSky('day'); lie(abu, ourBed, 'smile', t); floaters(zs, t, OUR + 0.4, 2.6, -7.7, 1.2, 0.6, 1.6, 0.9, 2.4);
  put(kid, OUR + 3.4, 0.05, -2.8, -0.25, 'idle', 'innocent', t); kid.armR.rotation.x = -2.45; kid.armR.rotation.z = 0.55;
  badge('SHHH... BAJITO', '#bfe6ff', WT(22, 'bajito'));
  cam(lt, d, OC(4.2, 3.4, 3.4), OC(3.8, 3.3, 2.6), OC(2.0, 2.4, -4.2), OC(1.8, 2.4, -4.4), 48); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);

// ---------- subtítulos ----------
const KEY = new Set(['pueblo', 'silencio', 'botes', 'bote', 'cien', 'monedas', 'ricos', 'bebes', 'pobres', 'cojin', 'oreja', 'perro', 'panadero', 'ladrar', 'baja', 'bodas', 'novios', 'si', 'escrito', 'fabrica', 'noche', 'tres', 'ruido', 'horrible', 'pum', 'sol', 'abuelo', 'ojo', 'ano', 'oferta', 'casa', 'cole', 'maquinas', 'altavoces', 'cientos', 'boton', 'rojo', 'vendia', 'vendertelo', 'microfono', 'timando', 'entero', 'desenchufo', 'gratis', 'ronca', 'tractor', 'dueno', 'like', 'suscribete', 'bajito', 'durmiendo']);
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
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.28)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}


// ---------- render ----------
function reset() {
  chars.forEach(c => { c.g.visible = false; c.body.rotation.set(0, 0, 0); c.body.position.set(0, 0, 0); c.headG.rotation.set(0, 0, 0); if (c.cush) c.cush.visible = false; });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon', 'tinySign', 'tooth']) if (props[k]) props[k].visible = false;
  for (const l of [wavesA, wavesB, zs, glints, sparks, beltJars]) l.forEach(m => m.visible = false);
  guau.visible = false; dog.g.visible = false; donJar.visible = richJar.visible = false; richJar.lid.position.y = 1.08; richJar.lid.rotation.z = 0; nsJar.lid.position.y = 1.08;
  bride.si.visible = groom.si.visible = false; torch.visible = false; torchL.intensity = 0; shackTag.visible = false;
  shopSign.visible = true; freeSign.visible = false; offerTag.visible = priceTag.visible = true;
  plug.position.set(FX + 0.45, SOY, SOZ); facWin.forEach(w => w.material.emissiveIntensity = 0);
  ourWinD.visible = true; ourWinN.visible = false; ourL.intensity = 6; ourL.color.set('#ffd9a0'); fiL.intensity = 0; fiL2.intensity = 0;
  shack.g.position.x = SHX; ourBed.position.x = OUR; frame.rotation.z = 0;
  fill.intensity = 0; if (typeof lampL !== 'undefined') lampL.intensity = 0; tower.set(0); shake = 0; fx = {}; camera.far = 30000;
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
