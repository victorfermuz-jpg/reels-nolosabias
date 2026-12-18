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


// ---------- utilidades propias ----------
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
const bx = (w, h, d, m, sh = true) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = sh; b.receiveShadow = true; return b; };
const add = (o, x, y, z, parent = scene) => { o.position.set(x, y, z); parent.add(o); return o; };
const cv = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const V = (x, y, z) => new THREE.Vector3(x, y, z);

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
// banco (casa x=24 norte) con cartel
const bankSign = signMesh('BANCO', '#2a3a6a', '#ffd23f', 6, 1.4); bankSign.position.set(24, 4.0, -9.4); scene.add(bankSign);
// ventanas encendidas de noche
const litM = new THREE.MeshBasicMaterial({ color: '#ffd76a' });
const LIT = []; for (const x of [-36, -12, 12, 36]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.6), litM); w.position.set(x + 2, 6.3, -9.44); scene.add(w); LIT.push(w); }

// ---------- habitaciones ----------
function room(x0, wall, floor, w = 16, d = 12, h = 7) {
  const g = new THREE.Group(); g.position.set(x0, 0, 0); scene.add(g);
  const m = (o, x, y, z) => { o.position.set(x, y, z); o.castShadow = false; o.receiveShadow = true; g.add(o); return o; };
  m(new THREE.Mesh(new THREE.BoxGeometry(w, 0.1, d + 4), mat(floor)), 0, 0.0, -d / 2 + 2);
  m(new THREE.Mesh(new THREE.BoxGeometry(w, 0.3, d + 4), mat('#f3efe6')), 0, h + 0.15, -d / 2 + 2);
  m(new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.4), mat(wall)), 0, h / 2, -d + 2 - 0.2);
  for (const s of [-1, 1]) m(new THREE.Mesh(new THREE.BoxGeometry(0.4, h, d + 4), mat(wall)), s * (w / 2 + 0.2), h / 2, -d / 2 + 2);
  const lamp = new THREE.PointLight('#fff1d6', 2.2, 30, 1); lamp.position.set(0, h - 1.2, -2); g.add(lamp);
  return { g, h, x0, lamp };
}
const a = (o, x, y, z, p) => add(o, x, y, z, p.g);
function table(p, x, z, w = 4, dd = 2.4, col = '#8a5a3a') { a(bx(w, 0.3, dd, mat(col)), x, 1.8, z, p); for (const sx of [-1, 1]) for (const sz of [-1, 1]) a(bx(0.25, 1.8, 0.25, mat('#6b4022')), x + sx * (w / 2 - 0.3), 0.9, z + sz * (dd / 2 - 0.3), p); }
function bed(p, x, z, col = '#5a8fd8') { a(bx(3.4, 1.0, 6.0, mat('#8a5a3a')), x, 0.5, z, p); a(bx(3.2, 0.4, 5.8, mat('#ffffff')), x, 1.2, z, p);
  a(bx(3.3, 0.5, 3.8, mat(col)), x, 1.45, z + 1.0, p); a(bx(2.2, 0.4, 1.1, mat('#f4f4f4')), x, 1.55, z - 2.2, p); a(bx(3.4, 2.4, 0.3, mat('#6b4022')), x, 1.2, z - 3.0, p); }
function sofa(p, x, z, col = '#d8605a') { a(bx(6, 1.2, 2.4, mat(col)), x, 0.6, z, p); a(bx(6, 1.6, 0.6, mat(col)), x, 1.9, z - 1.0, p); for (const s of [-1, 1]) a(bx(0.6, 1.0, 2.4, mat(col)), x + s * 3.0, 1.5, z, p); }

// panadería (x=-300)
const RB = room(-300, '#fff0c8', '#d9c4a0');
{ const s = signMesh('PANADERÍA', '#c9862a', '#ffffff', 6, 1.4); a(s, 0, 5.6, -9.75, RB);
  for (const y of [1.2, 2.6]) { a(bx(5, 0.2, 1.2, mat('#8a5a3a')), -5, y, -9.2, RB);
    for (let i = 0; i < 5; i++) { const br = new THREE.Mesh(new THREE.CapsuleGeometry(0.3, 0.6, 4, 8), mat('#d99a4a')); br.rotation.z = Math.PI / 2; a(br, -6.8 + i * 0.9, y + 0.4, -9.2, RB); } }
  table(RB, 0, -4, 4, 2.2, '#c9a07a');
  const dough = new THREE.Mesh(new THREE.SphereGeometry(0.75, 16, 12), mat('#f6e3bf')); dough.scale.y = 0.55; a(dough, 0, 2.15, -4, RB); RB.dough = dough; }
// alcaldía (x=-400)
const RM = room(-400, '#d8e6f4', '#8a6a4a');
{ a(signMesh('ALCALDÍA', '#2a3a6a', '#ffd23f', 6, 1.4), 0, 5.6, -9.75, RM); table(RM, 0, -4, 5, 2.4, '#6b4022');
  RM.pile = []; for (let i = 0; i < 14; i++) { const p = bx(1.5, 0.12, 1.1, mat(i % 2 ? '#ffffff' : '#f4f0e4')); a(p, 1.6, 2.02 + i * 0.13, -4, RM); RM.pile.push(p); }
  const st = bx(0.5, 0.5, 0.5, mat('#c0303a')); RM.stamp = st; RM.g.add(st); }
// cuarto del hijo de la vecina (x=-500)
const RK = room(-500, '#ffe0f0', '#c9a07a');
{ table(RK, -2, -5, 4, 2.2, '#f0c080'); bed(RK, 4.5, -5.5, '#7fd17f');
  const nb = signMesh('2 + 2 = 4\n10 x 10 = 100', '#ffffff', '#2a2a3a', 2.4, 1.6, 384, 256); nb.rotation.x = -Math.PI / 2; a(nb, -2, 1.97, -4.6, RK); RK.nb = nb;
  a(signMesh('DEBERES', '#3d6fb6', '#ffffff', 4, 1), -2, 4.6, -9.75, RK); }
// mi cuarto (x=-600): sofá y desorden
const RH = room(-600, '#cfe3ff', '#b98a5a');
{ sofa(RH, 2.5, -7.0); bed(RH, -4.8, -5.5, '#e86f6f');
  const junk = ['#e74c3c', '#3498db', '#2ecc71', '#f1c40f', '#9b59b6', '#e67e22', '#ffffff', '#1abc9c', '#34495e'];
  RH.junk = []; for (let i = 0; i < 26; i++) { const s = 0.5 + rnd() * 0.9; const b = bx(s * 1.4, s * 0.5, s, mat(junk[i % 9])); b.rotation.set(rnd() * 0.6, rnd() * 3, rnd() * 0.6);
    a(b, -1.5 + (rnd() - 0.5) * 7, 0.3 + rnd() * 1.6, -2.5 + (rnd() - 0.5) * 5, RH); RH.junk.push(b); }
  const pz = bx(1.6, 0.15, 1.6, mat('#e0b060')); a(pz, 4.5, 0.15, -2.5, RH); a(bx(0.3, 1.2, 0.3, mat('#2f8a5a')), 6, 0.6, -2, RH); }
// cámara acorazada del banco (x=-700)
const RV = room(-700, '#9aa3b3', '#6a6c74');
{ a(signMesh('CAJA FUERTE', '#3a3f52', '#ffd23f', 6, 1.4), 0, 5.8, -9.75, RV);
  const door = new THREE.Mesh(new THREE.CylinderGeometry(2.6, 2.6, 0.5, 32), mat('#c0c4cc', { metalness: 0.6, roughness: 0.3 })); door.rotation.x = Math.PI / 2; a(door, -5, 3.2, -9.4, RV);
  table(RV, 1, -4, 4, 2.2, '#5a4a3a'); }
// hucha (cerdito) con mi nombre
const pig = new THREE.Group(); scene.add(pig);
{ const pk = mat('#ff9fc0'); const b = bx(2.2, 1.8, 1.6, pk); b.position.y = 0.9; pig.add(b); const sn = bx(0.8, 0.6, 0.3, mat('#ff7fa8')); sn.position.set(1.25, 1.0, 0); sn.rotation.y = Math.PI / 2; pig.add(sn);
  for (const z of [-0.4, 0.4]) { const e = bx(0.4, 0.5, 0.2, pk); e.position.set(0.8, 1.95, z); pig.add(e); const ey = bx(0.08, 0.2, 0.2, mat('#1d1d1f')); ey.position.set(1.11, 1.3, z * 0.8); pig.add(ey); }
  for (const x of [-0.7, 0.7]) for (const z of [-0.5, 0.5]) { const l = bx(0.4, 0.4, 0.4, pk); l.position.set(x, -0.15, z); pig.add(l); }
  const slot = bx(0.9, 0.06, 0.2, mat('#5a2a3a')); slot.position.set(0, 1.81, 0); pig.add(slot);
  const tag = signMesh('DANI', '#ffffff', '#c0303a', 1.5, 0.6, 256, 100); tag.position.set(0, 0.95, 0.81); pig.add(tag); }
const coinM = mat('#ffcf3a', { metalness: 0.6, roughness: 0.3 });
const COINS = []; for (let i = 0; i < 10; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.08, 18), coinM); scene.add(c); COINS.push(c); }
// billetes
const TIX = [0, 1].map(i => { const s = signMesh('BILLETE\nPLAYA ☀', i ? '#ffe9a6' : '#a9e4ff', '#c0303a', 2.2, 1.2, 384, 210); scene.add(s); return s; });
// póster de playa
const poster = signMesh('☀ PLAYA ☀\nSOL TODO EL DÍA', '#ffd23f', '#d6402a', 5.0, 3.2, 512, 330); scene.add(poster);
// carteles MULTA y Zzz
const fine = signMesh('MULTA\nSOMBRA VAGA', '#ffffff', '#c0303a', 2.2, 1.5, 384, 260); scene.add(fine);
const zzz = [0, 1, 2].map(i => { const s = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: cv(128, 128, g => { g.font = '900 110px Montserrat'; g.fillStyle = '#ffffff'; g.strokeStyle = '#2a2a6a'; g.lineWidth = 10; g.textAlign = 'center'; g.textBaseline = 'middle'; g.strokeText('Z', 64, 70); g.fillText('Z', 64, 70); }), transparent: true, depthWrite: false })); scene.add(s); return s; });
// escoba
function broom() { const g = new THREE.Group(); const st = bx(0.15, 3.4, 0.15, mat('#b07a45')); st.position.y = 1.7; g.add(st); const hd = bx(1.2, 0.6, 0.35, mat('#e0b23a')); hd.position.y = 0.2; g.add(hd); scene.add(g); return g; }
const BROOMS = [0, 1, 2, 3].map(broom);

// ---------- playa (x=400) ----------
const BX = 400;
const beach = new THREE.Group(); beach.position.set(BX, 0, 0); scene.add(beach);
{ const sand = new THREE.Mesh(new THREE.PlaneGeometry(400, 120), mat('#f4dc9a')); sand.rotation.x = -Math.PI / 2; sand.position.set(0, 0.05, 20); sand.receiveShadow = true; beach.add(sand);
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(1600, 900), mat('#2fb0e0', { roughness: 0.15, metalness: 0.1 })); sea.rotation.x = -Math.PI / 2; sea.position.set(0, 0.12, -490); beach.add(sea);
  const foam = new THREE.Mesh(new THREE.PlaneGeometry(400, 1.4), mat('#ffffff')); foam.rotation.x = -Math.PI / 2; foam.position.set(0, 0.14, -40.5); beach.add(foam);
  for (const [x, z] of [[-14, -12], [16, -8], [-24, 4]]) { const p = new THREE.Group(); p.position.set(x, 0, z); beach.add(p);
    for (let i = 0; i < 6; i++) { const s = bx(0.7, 1.2, 0.7, mat('#9a6a3a')); s.position.set(i * 0.12, 0.6 + i * 1.15, 0); s.rotation.z = -0.05; s.castShadow = true; p.add(s); }
    for (let i = 0; i < 6; i++) { const l = bx(4.5, 0.2, 1.1, mat('#3ea84a')); const an = i / 6 * Math.PI * 2; l.position.set(0.7 + Math.cos(an) * 2, 7.4, Math.sin(an) * 2); l.rotation.y = -an; l.rotation.z = -0.35; l.castShadow = true; p.add(l); } }
  // sombrilla
  const um = new THREE.Group(); um.position.set(3, 0, 2); beach.add(um);
  const pole = bx(0.2, 5.2, 0.2, mat('#ffffff')); pole.position.y = 2.6; um.add(pole);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(4.2, 1.6, 12), [mat('#e8303a')][0]); cone.position.y = 5.4; cone.castShadow = true; um.add(cone);
  const stripes = new THREE.Mesh(new THREE.ConeGeometry(4.25, 1.62, 12, 1, true, 0, Math.PI / 3), mat('#ffffff', { side: THREE.DoubleSide })); stripes.position.y = 5.41; um.add(stripes);
  // toallas
  const t1 = bx(2.4, 0.08, 5.0, mat('#ffd23f')); t1.position.set(-3.2, 0.1, 2); beach.add(t1);
  const t2 = bx(2.4, 0.08, 5.0, mat('#3d6fb6')); t2.position.set(3, 0.1, 2.5); beach.add(t2); }
const sunBall = new THREE.Mesh(new THREE.SphereGeometry(30, 24, 16), new THREE.MeshBasicMaterial({ color: '#fff2a0', fog: false })); scene.add(sunBall);

// ---------- personajes ----------
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const baker = makeChar({ shirt: '#ffffff', coat: '#ffffff', pants: '#5a6a7a', hair: 'cap', capColor: '#ffffff', mustache: true, scale: 0.78 });
const mayor = makeChar({ shirt: '#3a3a5a', coat: '#2a2a3a', pants: '#2a2a3a', hair: 'tophat', mustache: true, sash: true, scale: 0.82 });
const neigh = makeChar({ shirt: '#b98ad8', pants: '#3a3a5a', hair: 'bun', hairColor: '#6b3f22', lashes: true, scale: 0.74 });
const boy = makeChar({ shirt: '#ffb21a', pants: '#2f4f8f', hair: 'short', hairColor: '#d9a441', scale: 0.56 });
const crowd = [];
const shirts = ['#e74c3c', '#3498db', '#2ecc71', '#9b59b6', '#f1c40f', '#1abc9c', '#e67e22', '#34495e'];
for (let i = 0; i < 8; i++) crowd.push(makeChar({ shirt: shirts[i], pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i % 4], hair: i % 3 === 0 ? 'long' : 'short', hairColor: ['#2b1a10', '#6b3f22', '#d9a441', '#111'][i % 4], lashes: i % 3 === 0, scale: 0.7 + rnd() * 0.1 }));
// sombras: muñecos negros con ojos blancos
const SHM = '#2a2440';
const eyeM = new THREE.MeshBasicMaterial({ color: '#ffffff' });
function makeShadow(sc, hair = null) {
  const s = makeChar({ shirt: SHM, pants: SHM, skin: SHM, hair, hairColor: SHM, capColor: SHM, scale: sc });
  s.faceMat.visible = false; s.g.rotation.order = 'YXZ'; s.shadow = true;
  s.eyes = [-0.27, 0.27].map(x => { const e = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.36, 0.05), eyeM); e.position.set(x, 0.72, 0.64); s.headG.add(e); return e; });
  s.mouth = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.08, 0.05), eyeM); s.mouth.position.set(0, 0.36, 0.64); s.headG.add(s.mouth);
  const gl = new THREE.Group(); s.headG.add(gl); s.glasses = gl; gl.visible = false;
  for (const x of [-0.3, 0.3]) { const l = bx(0.48, 0.34, 0.06, mat('#ff4fa0'), false); l.position.set(x, 0.72, 0.68); gl.add(l); }
  return s;
}
const myS = makeShadow(0.62, 'short');
const bakerS = makeShadow(0.78, 'cap'), mayorS = makeShadow(0.82, 'tophat'), neighS = makeShadow(0.74, 'bun');
const SH = []; for (let i = 0; i < 6; i++) SH.push(makeShadow(0.7 + (i % 3) * 0.05, i % 2 ? 'short' : 'long'));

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
const Ez = { io: x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, out: x => 1 - Math.pow(1 - x, 3), lin: x => x, in: x => x * x,
  back: x => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); } };
let shake = 0, fx = {};
const fill = new THREE.PointLight('#b8c8ff', 0, 45, 1); scene.add(fill);
function cam(lt, d, p0, p1, t0, t1, fov = 50, ease = Ez.io) {
  const k = ease(clamp(lt / d)); const p = p0.clone().lerp(p1, k), t = t0.clone().lerp(t1, k);
  if (shake) { p.x += Math.sin(lt * 53) * shake; p.y += Math.sin(lt * 61 + 1) * shake; t.x += Math.sin(lt * 47 + 2) * shake; }
  camera.position.copy(p); camera.fov = fov; camera.updateProjectionMatrix(); camera.lookAt(t);
  sun.target.position.copy(t); sun.position.copy(t).add(V(40, 80, 30)); fill.position.copy(p);
  const s = Math.min(200, Math.max(25, p.distanceTo(t) * 0.9)); const sc = sun.shadow.camera; sc.left = -s; sc.right = s; sc.top = s; sc.bottom = -s; sc.far = 400; sc.updateProjectionMatrix();
}
function put(ch, x, y, z, ry, ps, face, t, k) {
  ch.g.visible = true; ch.g.position.set(x, y, z); ch.g.rotation.set(0, ry, 0); pose(ch, ps, t, k);
  if (ch.shadow) { ch.mouth.scale.set(face === 'shock' || face === 'shout' ? 0.6 : 1, face === 'shock' || face === 'shout' ? 3 : 1, 1); ch.eyes.forEach(e => e.scale.y = (face === 'sleep' || ((t * 0.37) % 1) < 0.04) ? 0.2 : 1); return; }
  let f = face; const i = chars.indexOf(ch);
  if ((f === 'happy' || f === 'determined' || f === 'smug') && ((t * 0.37 + i * 0.13) % 1) < 0.04) f = 'blink';
  ch.setFace(f);
}
const putIn = (p, ch, x, y, z, ...r) => put(ch, p.x0 + x, y, z, ...r);
// tumbado boca arriba (sofá, cama, toalla)
function lie(ch, x, y, z, ry, face, t) { put(ch, x, y, z, ry, 'idle', face, t); ch.g.rotation.order = 'YXZ'; ch.g.rotation.x = -Math.PI / 2; ch.g.position.y = y + 0.6 * ch.g.scale.y; }
// sombra pegada al suelo (k=0) que se levanta (k=1)
function peel(s, x, z, ry, k, t, face = 'happy') { put(s, x, 0.33, z, ry, 'idle', face, t); s.g.rotation.x = -Math.PI / 2 * (1 - k); s.g.scale.z = s.o.scale * (0.08 + 0.92 * k); }
const facing = (x, z, tx, tz) => Math.atan2(tx - x, tz - z);
const badge = (txt, col, t0) => { fx.badge = { txt, col, t0 }; };
function faceCam(lt, d, ch, x, y, z, ry, d0, d1, side = 0, fov = 45, dy = 0) {
  const sc = ch.g.scale.y, hy = y + 4.66 * sc, ay = hy - 0.75 * sc + dy * 0.3, cy = hy - 0.2 * sc; d0 *= 1.45; d1 *= 1.45;
  const dx = Math.sin(ry), dz = Math.cos(ry); const sx = Math.cos(ry), sz = -Math.sin(ry);
  cam(lt, d, V(x + dx * d0 + sx * side, cy, z + dz * d0 + sz * side), V(x + dx * d1 + sx * side, cy, z + dz * d1 + sz * side), V(x, ay, z), V(x, ay, z), fov);
}
const night = (fog = [140, 650]) => { setSky('night', fog); fill.intensity = 1.6; props.moon.visible = true; props.moon.position.set(-150, 300, -700); LIT.forEach(w => w.visible = true); };
const sweep = (ch, br, t, ph = 0) => { ch.armR.rotation.x = -0.9 + Math.sin(t * 7 + ph) * 0.5; ch.armL.rotation.x = -0.9 + Math.sin(t * 7 + ph) * 0.5; ch.g.updateMatrixWorld(true);
  const p = ch.g.localToWorld(V(0.2, 2.2, 1.6)); br.visible = true; br.position.set(p.x, 0.3, p.z); br.rotation.set(Math.sin(t * 7 + ph) * 0.35, ch.g.rotation.y, 0.25); };
const walkers = (t, n = 6) => { for (let i = 0; i < n; i++) { const dir = i % 2 ? 1 : -1; const x = -30 + i * 8 + ((t * 2.0 * dir) % 12), z = i % 2 ? 5.5 : -5.5; put(crowd[i], x, 0.3, z, dir * Math.PI / 2, 'walk', 'happy', t + i); } };
function coin(i, x, y, z) { const c = COINS[i]; c.visible = true; c.position.set(x, y, z); c.rotation.set(Math.PI / 2, 0, y * 3); }

// ---------- planos ----------
const S = [];
const shot = (s, f) => S.push({ s, f });
// 0 · pueblo de día, la gente con su sombra
shot(0, (lt, d, t) => { setSky('day'); walkers(t);
  for (let i = 0; i < 3; i++) { const x = -14 + i * 9, z = -5.5; put(SH[i], x + 1.2, 0.3, z + 0.5, Math.PI / 2, 'walk', 'happy', t + i); sweep(SH[i], BROOMS[i], t, i); }
  cam(lt, d, V(-30, 26, 40), V(-18, 18, 30), V(-4, 3, -6), V(-2, 4, -6), 50); badge('LAS SOMBRAS TRABAJAN', '#c9b8ff', WT(0, 'sombras')); });
// 1 · una sombra barre mientras su dueño lee
shot(WT(0, 'trabajan'), (lt, d, t) => { setSky('day'); put(crowd[3], -2, 0.3, -6, 0.3, 'hold', 'smile', t); sit(crowd[3]); crowd[3].g.position.y = 0.0;
  put(SH[0], 2.5, 0.3, -5.0, -Math.PI / 2 + 0.4, 'idle', 'happy', t); sweep(SH[0], BROOMS[0], t);
  cam(lt, d, V(5, 2.6, 4.5), V(3.5, 2.3, 3.5), V(0.5, 1.8, -5.5), V(0.5, 1.8, -5.5), 48); });
// 2 · noche: duerme y la sombra se despega
shot(LS(1), (lt, d, t) => { setSky('night'); fill.intensity = 0.8; const X = RK.x0; RK.lamp.intensity = 0.5; lie(boy, X + 4.5, 1.6, -5.8, Math.PI, 'blink', t);
  const k = Ez.out(clamp((t - WT(1, 'despega')) / 1.0)); peel(neighS, X + 1.6, -3.4, -Math.PI / 2 - 0.4, k, t, k < 0.9 ? 'happy' : 'happy');
  cam(lt, d, V(X - 4, 9, 9), V(X - 3, 8, 8), V(X + 2.5, 1.2, -4.5), V(X + 2, 1.6, -4.5), 50); badge('Zzz...', '#9fe0ff', LS(1) + 0.1); });
// 3 · las sombras salen a currar
shot(WT(1, 'pone') - 0.05, (lt, d, t) => { night();
  SH.forEach((s, i) => { const z = i % 2 ? 6 : -6, x = -24 + i * 6 + lt * 2; put(s, x, 0.3, z, Math.PI / 2, 'walk', 'happy', t + i); if (i < 4) { s.armR.rotation.x = -0.6; BROOMS[i].visible = true; s.g.updateMatrixWorld(true); const p = s.g.localToWorld(V(1.5, 1.0, 0.5)); BROOMS[i].position.set(p.x, p.y - 1.4, p.z); BROOMS[i].rotation.set(0, 0, -0.5); } });
  cam(lt, d, V(-6, 6, 16), V(0, 5, 14), V(-6, 2, 0), V(0, 2, 0), 50); fill.intensity = 3; });
// 4 · la del panadero amasa el pan
shot(LS(2), (lt, d, t) => { night(); const X = RB.x0; const k = Math.abs(Math.sin(t * 7));
  putIn(RB, bakerS, 0, 0, -6.4, 0, 'idle', 'happy', t); bakerS.armR.rotation.x = -1.3 - k * 0.3; bakerS.armL.rotation.x = -1.3 - k * 0.3; RB.dough.scale.set(1 + k * 0.25, 0.55 - k * 0.15, 1 + k * 0.1);
  cam(lt, d, V(X + 5, 5.5, 8), V(X + 3, 5, 6.5), V(X, 2.6, -5), V(X, 2.6, -5), 48); badge('PANADERO', '#ffd23f', WT(2, 'panadero')); });
// 5 · la del alcalde firma papeles
shot(WT(2, 'la', 2) - 0.05, (lt, d, t) => { night(); const X = RM.x0; const n = Math.min(14, Math.floor(lt * 7) + 2);
  putIn(RM, mayorS, 0, 0, -6.6, 0, 'idle', 'happy', t); const st = Math.abs(Math.sin(t * 12)); mayorS.armR.rotation.x = -1.2 - st * 0.4;
  RM.pile.forEach((p, i) => { p.visible = i < n; }); RM.stamp.visible = true; RM.stamp.position.set(0.4, 2.3 + st * 0.6, -3.6);
  cam(lt, d, V(X - 5, 5.5, 7), V(X - 3, 5, 5.5), V(X, 2.8, -5), V(X + 0.5, 2.8, -5), 50); badge('ALCALDE', '#ffd23f', WT(2, 'alcalde')); fx.pop = WT(2, 'firma'); });
// 6 · la de mi vecina hace los deberes
shot(LS(3), (lt, d, t) => { night(); const X = RK.x0; RK.lamp.intensity = 0.8; lie(boy, X + 4.5, 1.6, -5.8, Math.PI, 'blink', t);
  putIn(RK, neighS, -2, 0, -7.2, 0, 'idle', 'happy', t); neighS.armR.rotation.x = -1.2 + Math.sin(t * 14) * 0.12;
  cam(lt, d, V(X - 6, 6, 7), V(X - 4.5, 5.5, 6), V(X - 1, 2.4, -5.5), V(X, 2.4, -5.5), 50); badge('DEBERES', '#9fe0ff', WT(3, 'deberes')); });
// 7 · saca dieces
shot(WT(3, 'saca') - 0.05, (lt, d, t) => { setSky('day'); put(boy, -6, 0.3, -6, 0.2, 'cheer', 'happy', t); boy.armR.rotation.z = 2.7;
  cam(lt, d, V(-5.4, 3.0, 1), V(-5.6, 2.9, 0), V(-6, 2.6, -6), V(-6, 2.6, -6), 45); badge('10 · 10 · 10', '#5aff8a', WT(3, 'dieces')); fx.ding = WT(3, 'dieces'); });
// 8 · nadie barre, nadie friega...
shot(LS(4), (lt, d, t) => { setSky('morning'); for (let i = 0; i < 4; i++) { const x = -12 + i * 7; put(crowd[i], x, 0.3, -6.2, 0, 'idle', 'smile', t + i); sit(crowd[i]); crowd[i].g.position.y = 0.0; }
  for (let i = 0; i < 4; i++) { put(SH[i], -10 + i * 7 + Math.sin(t + i) * 0.6, 0.3, -3.5, 0.6, 'idle', 'happy', t + i); sweep(SH[i], BROOMS[i], t, i); }
  cam(lt, d, V(2, 3.5, 8), V(-6, 3.5, 7), V(-2, 1.6, -4), V(-6, 1.6, -4), 52); badge('NADIE MADRUGA', '#ffd23f', WT(4, 'madruga')); });
// 9 · todas las sombras trabajan (aéreo noche)
shot(LS(5), (lt, d, t) => { night(); SH.forEach((s, i) => { const x = -20 + i * 7, z = i % 2 ? 4 : -4; put(s, x, 0.3, z, i * 1.1 + t, 'idle', 'happy', t + i); sweep(s, BROOMS[i % 4], t, i); });
  cam(lt, d, V(-34, 7, 1), V(-30, 6, 1), V(-4, 1.5, 0), V(-2, 1.5, 0), 50); fill.intensity = 3; });
// 10 · menos la mía
shot(WT(5, 'menos') - 0.05, (lt, d, t) => { setSky('day'); const X = RH.x0; putIn(RH, kid, -1.5, 0, -3.5, 0.5, 'hips', 'meh', t);
  lie(myS, X + 4.2, 1.2, -6.9, Math.PI / 2, 'happy', t);
  cam(lt, d, V(X - 2, 9, 9), V(X - 1, 8.5, 8), V(X + 1, 1.5, -5), V(X + 1, 1.5, -5), 50); badge('MENOS LA MÍA', '#ff6a6a', WT(5, 'menos')); });
// 11 · le pido que me ordene el cuarto
shot(LS(6), (lt, d, t) => { setSky('day'); const X = RH.x0; putIn(RH, kid, -1.5, 0, -2.5, 0.9, 'point', 'determined', t);
  const k = Ez.out(clamp((t - WT(6, 'tumba')) / 0.5)); if (k <= 0) putIn(RH, myS, 2.5, 0, -4.6, -0.8, 'shrug', 'happy', t); else lie(myS, X + 4.2, 1.2 + (1 - k) * 1.5, -6.9, Math.PI / 2, 'happy', t);
  if (k > 0 && k < 1) fx.boom = WT(6, 'tumba');
  cam(lt, d, V(X + 7, 8, 7), V(X + 6, 7.5, 6), V(X + 0.5, 1.5, -5), V(X + 1, 1.5, -5.5), 52); });
// 12 · el alcalde: una sombra vaga es ilegal
shot(LS(7) - 0.05, (lt, d, t) => { setSky('day'); const ry = 0.25; put(mayor, 6, 0.3, -6.4, ry, 'point', 'angry', t);
  faceCam(lt, d, mayor, 6, 0.3, -6.4, ry, 7.5, 6.2, 0.8, 45); });
// 13 · tres multas en un mes
shot(LS(8), (lt, d, t) => { setSky('day'); put(kid, 0, 0.3, -6.2, 0, 'hold', 'sad', t); kid.g.updateMatrixWorld(true);
  const n = t < WT(8, 'multas') ? 1 : t < WT(8, 'mes') ? 2 : 3; fine.visible = true; fine.position.copy(kid.g.localToWorld(V(0, 3.4, 2.2))); fine.rotation.set(0, 0, Math.sin(t * 3) * 0.05);
  badge('MULTA x' + n, '#ff6a6a', LS(8)); fx.pop = WT(8, 'multas');
  cam(lt, d, V(0, 2.8, 2.6), V(0, 2.6, 1.6), V(0, 2.4, -6.2), V(0, 2.4, -6.2), 50); });
// 14 · mi cuarto parece un vertedero
shot(WT(8, 'mi') - 0.05, (lt, d, t) => { setSky('day'); const X = RH.x0; putIn(RH, kid, -1.5, 0, 3.2, 0.2, 'scared', 'shock', t);
  cam(lt, d, V(X - 1, 11, 9), V(X - 1, 9.5, 8), V(X - 1.5, 0.8, -2), V(X - 1.5, 0.8, -2), 55); badge('VERTEDERO', '#c9e06a', WT(8, 'vertedero')); });
// 15 · y mi sombra, roncando
shot(LS(9), (lt, d, t) => { setSky('day'); const X = RH.x0; lie(myS, X + 4.2, 1.2, -6.9, Math.PI / 2, 'sleep', t);
  zzz.forEach((z, i) => { const u = (lt * 0.7 + i / 3) % 1; z.visible = true; z.position.set(X + 2.6 + u * 1.5, 2.6 + u * 3, -6.2); z.scale.setScalar(0.5 + u * 0.9); z.material.opacity = 1 - u; });
  cam(lt, d, V(X + 2.5, 6.4, -2.4), V(X + 2.8, 6.1, -2.9), V(X + 2.5, 1.6, -6.9), V(X + 2.5, 1.6, -6.9), 50); });
// 16 · las sombras no roncan
shot(WT(9, 'las') - 0.05, (lt, d, t) => { setSky('day'); const X = RH.x0; const ry = 0.3; putIn(RH, kid, -1, 0, -2, ry, 'hips', 'meh', t);
  faceCam(lt, d, kid, X - 1, 0, -2, ry, 7.5, 6.5, 0.5, 45); });
// 17 · la mía, sí
shot(WT(9, 'la', 2) - 0.05, (lt, d, t) => { setSky('day'); const X = RH.x0; lie(myS, X + 4.2, 1.2, -6.9, Math.PI / 2, 'sleep', t); shake = 0.05;
  myS.mouth.scale.set(0.7, 2.5 + Math.sin(t * 9) * 1.2, 1); zzz.forEach((z, i) => { const u = (lt * 1.2 + i / 3) % 1; z.visible = true; z.position.set(X + 2.6 + u * 2, 2.6 + u * 3.5, -6.2); z.scale.setScalar(0.7 + u * 1.3); z.material.opacity = 1 - u; });
  cam(lt, d, V(X + 1.8, 6.4, -4.6), V(X + 1.9, 6.0, -5.0), V(X + 1.8, 1.7, -6.9), V(X + 1.8, 1.7, -6.9), 48); fx.boom = WT(9, 'si'); });
// 18 · una noche la seguí
shot(LS(10), (lt, d, t) => { night(); const x = -10 + lt * 3.2; put(myS, x + 7, 0.3, -5.5, Math.PI / 2, 'walk', 'happy', t); put(kid, x, 0.3, -5.5, Math.PI / 2, 'walk', 'determined', t + 0.3);
  cam(lt, d, V(x - 4, 3.5, 4), V(x - 3, 3.2, 3.5), V(x + 4, 2, -5.5), V(x + 5, 2, -5.5), 52); });
// 19 · se coló en el banco
shot(WT(10, 'se', 2) - 0.05, (lt, d, t) => { night(); const k = clamp(lt / d); put(myS, 24, 0.3, -7.6 - k * 1.6, Math.PI, 'walk', 'happy', t); myS.g.scale.z = myS.o.scale * (1 - k * 0.9);
  put(kid, 18 + k, 0.3, -3, 0.6, 'scared', 'shock', t);
  cam(lt, d, V(18, 4, 8), V(19, 4.5, 6), V(23, 3.5, -9), V(24, 3.6, -9), 52); badge('BANCO', '#ffd23f', WT(10, 'banco')); });
// 20 · ¡tu sombra está robando!
shot(LS(11) - 0.05, (lt, d, t) => { night(); const ry = 0.3; put(neigh, 30, 0.3, -6.4, ry, 'point', 'shout', t);
  faceCam(lt, d, neigh, 30, 0.3, -6.4, ry, 7, 5.6, -0.6, 45); });
// 21 · pero no robaba
shot(LS(12), (lt, d, t) => { night(); const X = RV.x0; putIn(RV, myS, 1, 0, -6.6, 0, 'hold', 'happy', t); pig.visible = true; pig.position.set(X + 1, 1.95, -4); pig.rotation.y = -Math.PI / 2 + 0.6;
  cam(lt, d, V(X - 3, 5.5, 7), V(X - 2, 5, 6), V(X + 1, 2.8, -4.5), V(X + 1, 2.8, -4.5), 48); });
// 22 · metía monedas en una hucha con mi nombre
shot(WT(12, 'metia') - 0.05, (lt, d, t) => { night(); const X = RV.x0; putIn(RV, myS, 2.6, 0, -6.4, -0.3, 'idle', 'happy', t); myS.armR.rotation.x = -2.0;
  pig.visible = true; pig.position.set(X + 1, 1.95, -4); pig.rotation.y = -Math.PI / 2 + 0.3;
  for (let i = 0; i < 4; i++) { const u = (lt * 1.6 + i / 4) % 1; coin(i, X + 1, 5.6 - u * 1.8, -3.9); }
  fx.ding = WT(12, 'nombre'); badge('HUCHA', '#ff9fc0', WT(12, 'hucha'));
  cam(lt, d, V(X + 0.5, 4.6, 4.5), V(X + 0.7, 4.3, 3.6), V(X + 1.4, 2.9, -4.5), V(X + 1.4, 2.9, -4.5), 46); });
// 23 · años trabajando para las otras sombras
shot(LS(13), (lt, d, t) => { night(); for (let i = 0; i < 4; i++) put(SH[i], -6 + i * 4, 0.3, -6.5, 0, 'idle', 'smug', t + i);
  for (let i = 0; i < 4; i++) { BROOMS[i].visible = false; } const x = -8 + ((lt * 8) % 16); put(myS, x, 0.3, -3.5, Math.PI / 2, 'run', 'happy', t * 1.5); sweep(myS, BROOMS[0], t * 2);
  cam(lt, d, V(0, 4, 9), V(0, 4.5, 8), V(0, 2, -4), V(0, 2, -4), 55); badge('AÑOS A ESCONDIDAS', '#c9b8ff', WT(13, 'escondidas')); });
// 24 · ¿y para qué quiere dinero una sombra?
shot(LS(14) - 0.05, (lt, d, t) => { night(); const ry = -0.3; put(neigh, 30, 0.3, -6.4, ry, 'shrug', 'meh', t);
  faceCam(lt, d, neigh, 30, 0.3, -6.4, ry, 7, 5.6, 0.6, 45); });
// 25 · un sitio con sol
shot(LS(15), (lt, d, t) => { night(); const X = RV.x0; poster.visible = true; poster.position.set(X + 3.5, 3.6, -9.5); poster.rotation.set(0, 0, 0);
  putIn(RV, myS, 7.2, 0, -7.4, -0.6, 'hold', 'happy', t); myS.armR.rotation.x = -2.2; myS.armL.rotation.x = -2.2;
  cam(lt, d, V(X + 3.5, 4.5, 5), V(X + 4.2, 4.3, 3.5), V(X + 4.6, 3.2, -9), V(X + 4.8, 3.2, -9), 50); badge('SOL', '#ffd23f', WT(15, 'sol')); fx.ding = WT(15, 'sol'); });
// 26 · a la mañana, dos billetes en mi cama
shot(LS(16), (lt, d, t) => { setSky('morning'); const X = RH.x0; putIn(RH, kid, -4.8, 0, -1.6, Math.PI, 'idle', 'shock', t);
  TIX.forEach((s, i) => { s.visible = true; s.rotation.set(-Math.PI / 2, 0, (i - 0.5) * 0.4); s.position.set(X - 5.4 + i * 1.3, 1.72, -5.2 + i * 0.4); });
  cam(lt, d, V(X - 4.8, 6, -0.5), V(X - 4.8, 5.4, -1.0), V(X - 4.8, 1.7, -5.2), V(X - 4.8, 1.7, -5.2), 48); badge('PLAYA', '#5ad0ff', WT(16, 'playa')); });
// 27 · uno para ella, otro para mí
shot(WT(16, 'uno') - 0.05, (lt, d, t) => { setSky('morning'); const X = RH.x0; putIn(RH, kid, -2, 0, -3, 0.15, 'hold', 'happy', t); putIn(RH, myS, 2, 0, -3, -0.15, 'hold', 'happy', t);
  const k = Ez.out(clamp((t - WT(16, 'otro')) / 0.4));
  kid.g.updateMatrixWorld(true); myS.g.updateMatrixWorld(true); const p0 = myS.g.localToWorld(V(0, 2.7, 2.0)), p1 = kid.g.localToWorld(V(0, 2.7, 2.0));
  TIX[0].visible = true; TIX[0].position.copy(p0); TIX[0].rotation.set(0, 0, 0.05); TIX[1].visible = true; TIX[1].position.copy(p1); TIX[1].scale.setScalar(Math.max(0.01, k)); TIX[1].rotation.set(0, 0, -0.05);
  if (k > 0.98) { pose(kid, 'cheer', t); }
  cam(lt, d, V(X, 4.2, 9.5), V(X, 4.0, 8.2), V(X, 2.4, -3), V(X, 2.4, -3), 50); });
// 28 · ¿y quién me hace ahora los deberes?
shot(LS(17) - 0.05, (lt, d, t) => { setSky('day'); const X = RK.x0; const ry = 0.2; putIn(RK, boy, -2, 0, -2.6, ry, 'shrug', 'sad', t);
  faceCam(lt, d, boy, X - 2, 0, -2.6, ry, 7, 5.8, 0.5, 45); });
// 29 · ahora mi sombra toma el sol
shot(LS(18), (lt, d, t) => { setSky('day', [300, 1400]); lie(myS, BX - 3.2, 0.15, 2.6, 0, 'happy', t); myS.glasses.visible = true; myS.armR.rotation.z = 0.4; myS.armL.rotation.z = -0.4;
  sunBall.visible = true; sunBall.position.set(BX - 40, 260, -600);
  cam(lt, d, V(BX - 3.2, 7, 9), V(BX - 3.2, 6, 7), V(BX - 3.2, 0.5, 2), V(BX - 3.2, 0.8, 1), 50); badge('☀ PLAYA ☀', '#ffd23f', LS(18) + 0.1); });
// 30 · y yo, la sombra
shot(WT(18, 'y') - 0.05, (lt, d, t) => { setSky('day', [300, 1400]); lie(myS, BX - 3.2, 0.15, 2.6, 0, 'happy', t); myS.glasses.visible = true;
  put(kid, BX + 3, 0.15, 3.0, 0.3, 'idle', 'smile', t); sit(kid); kid.g.position.y = 0.0; sunBall.visible = true; sunBall.position.set(BX + 300, 260, -500);
  cam(lt, d, V(BX + 4.8, 3, 11), V(BX + 4, 2.8, 9.5), V(BX + 1.5, 1.6, 2.5), V(BX + 2, 1.6, 2.5), 50); badge('Y YO, LA SOMBRA', '#c9b8ff', WT(18, 'sombra')); });
// 31 · dale like y suscríbete
shot(LS(19), (lt, d, t) => { setSky('day', [300, 1400]); put(kid, BX - 9.6, 0.15, 5, 0.15, 'wave', 'happy', t); put(myS, BX - 6.4, 0.15, 5, -0.15, 'wave', 'happy', t + 0.5); myS.glasses.visible = true;
  sunBall.visible = true; sunBall.position.set(BX - 60, 200, -600); fx.sub = WT(19, 'suscribete');
  cam(lt, d, V(BX - 8, 3.4, 15), V(BX - 8, 3.2, 13.5), V(BX - 8, 2.4, 5), V(BX - 8, 2.4, 5), 50); });
// 32 · tu sombra ya lo ha hecho
shot(WT(19, 'tu') - 0.05, (lt, d, t) => { setSky('day', [300, 1400]); put(myS, BX - 6.4, 0.15, 5, -0.15, 'point', 'happy', t); myS.glasses.visible = true; put(kid, BX - 9.6, 0.15, 5, 0.15, 'idle', 'wink', t);
  sunBall.visible = true; sunBall.position.set(BX - 60, 200, -600); fx.sub = WT(19, 'suscribete');
  cam(lt, d, V(BX - 7, 3.6, 13), V(BX - 7.4, 3.4, 11.5), V(BX - 7.6, 2.6, 5), V(BX - 7.6, 2.6, 5), 50); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);
const sit = ch => { ch.legL.rotation.x = -1.45; ch.legR.rotation.x = -1.45; };
const KEY = new Set(['sombras', 'sombra', 'trabajan', 'despega', 'pies', 'currar', 'panadero', 'pan', 'alcalde', 'papeles', 'deberes', 'dieces', 'nadie', 'madruga', 'menos', 'mia', 'sofa', 'vaga', 'ilegal', 'multas', 'tres', 'vertedero', 'roncando', 'roncan', 'si', 'noche', 'banco', 'robando', 'monedas', 'hucha', 'nombre', 'anos', 'escondidas', 'dinero', 'sol', 'billetes', 'playa', 'ella', 'mi', 'like', 'suscribete', 'hecho']);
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
  const fit = Math.min(1, W * 0.92 / tot); ctx.scale(fit, fit);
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
  if (fx.sub != null && t > fx.sub - 0.1) { const k = Ez.back(clamp((t - fx.sub + 0.1) / 0.35)); const u = fx.subUp != null ? Ez.io(clamp((t - fx.subUp) / 0.6)) : 0;
    ctx.save(); ctx.translate(W / 2, H * (0.80 - u * 0.70)); ctx.rotate(u * Math.PI); ctx.scale(k, k);
    ctx.fillStyle = '#ffffff'; rrect(-W * 0.33, -W * 0.08, W * 0.66, W * 0.16, W * 0.035); ctx.fill();
    ctx.fillStyle = '#e8303a'; rrect(-W * 0.31, -W * 0.065, W * 0.62, W * 0.13, W * 0.03); ctx.fill();
    ctx.font = `900 ${W * 0.068}px Montserrat`; ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('SUSCRÍBETE', 0, 4); ctx.restore(); }
  if (fx.flash) { ctx.fillStyle = `rgba(255,255,255,${fx.flash})`; ctx.fillRect(0, 0, W, H); }
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.28)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}


// ---------- render ----------
function reset() {
  chars.forEach(c => { if (c.g.parent !== scene) scene.add(c.g); c.g.visible = false; c.g.rotation.set(0, 0, 0); c.g.scale.setScalar(c.o.scale || 0.75); if (c.glasses) c.glasses.visible = false; });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon', 'tooth', 'dentSign']) if (props[k]) props[k].visible = false;
  [...BROOMS, ...COINS, ...TIX, ...zzz, pig, poster, fine, sunBall].forEach(o => o.visible = false); TIX[1].scale.setScalar(1);
  LIT.forEach(w => w.visible = false); RM.stamp.visible = false; RM.pile.forEach(p => p.visible = true); RB.dough.scale.set(1, 0.55, 1);
  [RB, RM, RK, RH, RV].forEach(r => r.lamp.intensity = 2.2); fill.intensity = 0;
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
  S.forEach((s, i) => { reset(); s.f(0.01, s.e - s.s, s.s + 0.01); if (fx.pop) ev.push(['pop', fx.pop]); if (fx.boom) ev.push(['boom', fx.boom]); if (fx.ding) ev.push(['ding', fx.ding]); if (fx.sub && i === S.length - 2) ev.push(['ding', fx.sub]); ev.push(['cut', s.s, i]); });
  return ev;
};
window.DUR = DUR; window.SHOTS = S.map(s => [s.s, s.e]);
window.READY = true;
