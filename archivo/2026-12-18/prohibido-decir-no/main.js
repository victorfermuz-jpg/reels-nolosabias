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
// cartel PROHIBIDO DECIR NO (calle, x=36)
const bigSign = new THREE.Group(); scene.add(bigSign);
{ for (const x of [-3.2, 3.2]) { const p = bx(0.35, 6.5, 0.35, M('#8a8a8a')); p.position.set(x, 3.25, -0.1); bigSign.add(p); }
  const back = bx(7.6, 3.6, 0.2, M('#ffffff')); back.position.set(0, 5.2, -0.15); bigSign.add(back);
  const a = signMesh('PROHIBIDO', '#d62f2f', '#ffffff', 7.2, 1.5, 512, 110); a.position.set(0, 6.1, 0.0); bigSign.add(a);
  const b = signMesh('DECIR «NO»', '#ffffff', '#d62f2f', 7.2, 1.6, 512, 112); b.position.set(0, 4.35, 0.0); bigSign.add(b); }
bigSign.position.set(36, 0.3, -6.5);
// fuente con la estatua de oro (x=104)
const FX = 104, FZ = 6;
const fountain = new THREE.Group(); scene.add(fountain); fountain.position.set(FX, 0, FZ);
{ const ring = new THREE.Mesh(new THREE.CylinderGeometry(6.5, 6.8, 1.4, 32, 1, true), M('#c9c4b8')); ring.position.y = 0.7; ring.material.side = THREE.DoubleSide; fountain.add(ring);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(6.55, 0.35, 8, 40), M('#d8d3c6')); rim.rotation.x = Math.PI / 2; rim.position.y = 1.4; fountain.add(rim);
  const water = new THREE.Mesh(new THREE.CircleGeometry(6.4, 40), M('#4fb7e8', { roughness: 0.15, metalness: 0.1 })); water.rotation.x = -Math.PI / 2; water.position.y = 1.1; fountain.add(water);
  const ped = bx(2.6, 3.2, 2.6, M('#d8d3c6')); ped.position.y = 1.6; fountain.add(ped);
  const plaque = signMesh('EL ALCALDE', '#e0b23a', '#3a1f5a', 2.4, 0.5, 256, 56); plaque.position.set(0, 2.2, 1.32); fountain.add(plaque); }
const splash = new THREE.Group(); scene.add(splash);
for (let i = 0; i < 70; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.28, 6, 5), new THREE.MeshBasicMaterial({ color: i % 3 ? '#8fd6ff' : '#ffffff' })); m.userData = { a: rnd() * 6.283, v: 3 + rnd() * 6, u: 7 + rnd() * 9 }; splash.add(m); }
const hose = new THREE.Group(); scene.add(hose);
for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.22, 6, 5), new THREE.MeshBasicMaterial({ color: '#8fd6ff' })); m.userData = { ph: i / 40 }; hose.add(m); }
// lavadoras
function mkWasher() { const g = new THREE.Group(); const b = bx(2, 2, 1.8, M('#f4f6f8', { roughness: 0.35 })); b.position.y = 1; g.add(b);
  const d = new THREE.Mesh(new THREE.CircleGeometry(0.6, 24), M('#2a5c8a', { roughness: 0.1 })); d.position.set(0, 0.9, 0.91); g.add(d);
  const r = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.08, 6, 24), M('#9aa4ad')); r.position.set(0, 0.9, 0.92); g.add(r);
  const p = bx(1.7, 0.3, 0.05, M('#d0d6dc')); p.position.set(0, 1.75, 0.91); g.add(p); scene.add(g); return g; }
const washers = []; { const pos = []; [5, 4, 3, 2].forEach((n, row) => { for (let i = 0; i < n; i++) pos.push([(i - (n - 1) / 2) * 2.1, row * 2]); });
  pos.forEach(([x, y]) => { const w = mkWasher(); w.userData.p = [x, y]; washers.push(w); }); }
const flyW = [0, 1, 2].map(() => mkWasher());
// pizarra del cole
const board = new THREE.Group(); scene.add(board);
{ const f = bx(6.4, 3.6, 0.3, M('#7a4f28')); f.position.y = 3.6; board.add(f);
  const s = signMesh('¿MÁS DEBERES?', '#244a33', '#ffffff', 6, 3.2, 512, 270); s.position.set(0, 3.6, 0.17); board.add(s);
  for (const x of [-2.4, 2.4]) { const l = bx(0.3, 2, 0.3, M('#7a4f28')); l.position.set(x, 1, 0); board.add(l); } }
// globo
const balloon = new THREE.Group(); scene.add(balloon);
{ const s = new THREE.Mesh(new THREE.SphereGeometry(0.9, 16, 12), M('#ff3b5c', { roughness: 0.3 })); s.scale.y = 1.15; s.position.y = 3.4; balloon.add(s);
  const st = bx(0.04, 3.2, 0.04, M('#ffffff')); st.position.y = 1.6; balloon.add(st); }
const pieces = new THREE.Group(); scene.add(pieces);
for (let i = 0; i < 18; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.35, 0.35), new THREE.MeshBasicMaterial({ color: '#ff3b5c', side: THREE.DoubleSide })); m.userData = { a: rnd() * 6.28, b: rnd() * 3 - 1, v: 4 + rnd() * 4 }; pieces.add(m); }
// fuego pequeño (papelera)
const fire = new THREE.Group(); scene.add(fire);
{ const bin = bx(1.2, 1.4, 1.2, M('#5a6a5a')); bin.position.y = 0.7; fire.add(bin);
  [['#ff5a1f', 1.0, 2.2], ['#ffb21a', 0.7, 1.6], ['#fff07a', 0.35, 1.0]].forEach(([c, r, h]) => { const f = new THREE.Mesh(new THREE.ConeGeometry(r, h, 8), new THREE.MeshBasicMaterial({ color: c })); f.position.y = 1.4 + h / 2; fire.add(f); }); }
// tarta para "si alguien te pide algo"
const cake = new THREE.Group(); scene.add(cake);
{ const c = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 0.8, 20), M('#ffd6e6')); cake.add(c); const top = new THREE.Mesh(new THREE.CylinderGeometry(0.92, 0.92, 0.15, 20), M('#ff5c8a')); top.position.y = 0.45; cake.add(top);
  const ch = new THREE.Mesh(new THREE.SphereGeometry(0.2, 10, 8), M('#d0002a')); ch.position.y = 0.65; cake.add(ch); }
// ---------- personajes ----------
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const mayor = makeChar({ shirt: '#ffffff', coat: '#5a2d82', pants: '#3a1f5a', hair: 'tophat', mustache: true, sash: true, scale: 0.8 });
const wife = makeChar({ shirt: '#ff9ec7', pants: '#5a2d82', hair: 'bun', hairColor: '#3a2416', lashes: true, scale: 0.74 });
const carmen = makeChar({ shirt: '#e86a3a', pants: '#5a4a3a', hair: 'bun', hairColor: '#cfcfcf', old: true, lashes: true, scale: 0.7 });
const baker = makeChar({ shirt: '#ffffff', coat: '#f1ece2', pants: '#4a4a5a', hair: 'short', hairColor: '#5a3a20', mustache: true, scale: 0.78 });
const groom = makeChar({ shirt: '#ffffff', coat: '#22232a', pants: '#22232a', hair: 'short', hairColor: '#2b1a10' });
const brides = [0, 1, 2].map(i => makeChar({ shirt: '#ffffff', pants: '#f4f4f4', hair: 'long', hairColor: ['#f2f2f2', '#f7f0e0', '#eef3ff'][i], lashes: true, scale: 0.72 }));
const teacher = makeChar({ shirt: '#3a7bd5', pants: '#333', hair: 'short', hairColor: '#888', mustache: true, scale: 0.78 });
const gold = '#e0b23a';
const statue = makeChar({ shirt: gold, coat: gold, pants: gold, skin: gold, hair: 'tophat', mustache: true, sash: true, sashColor: '#c99a20', scale: 1.15 });
statue.g.traverse(o => { if (o.material && o.material.color && !o.material.map) { o.material = o.material.clone(); o.material.color.set(gold); o.material.metalness = 0.6; o.material.roughness = 0.3; } });
const crowd = [];
const shirts = ['#e74c3c', '#3498db', '#2ecc71', '#9b59b6', '#f1c40f', '#1abc9c', '#e67e22', '#34495e', '#ff7eb6', '#8bc34a', '#00bcd4', '#795548', '#ff5252', '#7c4dff', '#cddc39', '#607d8b'];
const hairs = ['#2b1a10', '#6b3f22', '#d9a441', '#111', '#a0522d', '#c0392b', '#888'];
for (let i = 0; i < 16; i++) crowd.push(makeChar({ shirt: shirts[i], pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i % 4], hair: i % 3 === 0 ? 'long' : 'short', hairColor: hairs[i % 7], lashes: i % 3 === 0, scale: 0.68 + rnd() * 0.12 }));
const pupils = [0, 1, 2, 3, 4].map(i => makeChar({ shirt: shirts[i + 6], pants: '#2b3a5a', hair: i % 2 ? 'long' : 'short', hairColor: hairs[i], lashes: i % 2 === 1, scale: 0.58 }));
props.megaphone.visible = false; scene.add(props.megaphone);
// sombreros del panadero
const hat = {};
{ const h = new THREE.Group(); const t = bx(1.0, 0.7, 1.0, M('#ffffff')); t.position.y = 1.7; h.add(t); const tt = new THREE.Mesh(new THREE.SphereGeometry(0.75, 12, 8), M('#ffffff')); tt.scale.y = 0.6; tt.position.y = 2.15; h.add(tt); hat.chef = h; }
{ const h = new THREE.Group(); const t = bx(1.45, 0.6, 1.45, M('#d62f2f', { roughness: 0.3 })); t.position.y = 1.5; h.add(t); const b = bx(1.9, 0.12, 1.9, M('#d62f2f', { roughness: 0.3 })); b.position.y = 1.22; h.add(b); const s = bx(0.4, 0.4, 0.08, M(gold)); s.position.set(0, 1.5, 0.74); h.add(s); hat.fire = h; }
{ const h = new THREE.Group(); const t = bx(1.5, 0.45, 1.5, M('#1f2d55')); t.position.y = 1.45; h.add(t); const v = bx(1.3, 0.1, 0.6, M('#111')); v.position.set(0, 1.25, 0.9); h.add(v); const s = bx(1.52, 0.12, 1.52, M(gold)); s.position.y = 1.3; h.add(s); hat.pilot = h; }
{ const h = new THREE.Group(); const t = bx(1.36, 0.18, 1.36, M('#ffffff')); t.position.y = 1.15; h.add(t); const m = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.06, 20), M('#e8f4ff', { metalness: 0.8, roughness: 0.1 })); m.rotation.x = Math.PI / 2; m.position.set(0, 1.2, 0.72); h.add(m); hat.dent = h; }
for (const k in hat) baker.headG.add(hat[k]);
const bread = bx(0.4, 0.4, 2.6, M('#d99a4a')); baker.handR.add(bread); bread.position.set(0, 0, 0.9);
const nozzle = bx(0.35, 0.35, 1.2, M('#d62f2f')); baker.handR.add(nozzle); nozzle.position.set(0, 0, 0.5);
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


function confetti(t, cx, cz, top = 14) { props.confetti.visible = true; props.confetti.children.forEach(m => { const u = m.userData; m.position.set(cx - 8 + u.x * 16, 0.3 + (top - ((t * u.sp * 3 + u.ph * 3) % top)), cz - 5 + u.z * 10); m.rotation.set(t * 4 * u.sp + u.ph, t * 3 + u.ph, 0); }); }
function bakerHat(k) { for (const n in hat) hat[n].visible = n === k; }
function washersPile(t, t0) { washers.forEach((w, i) => { const k = popK(t, t0 + i * 0.09, 0.3); w.visible = k > 0.01; w.position.set(-36 + w.userData.p[0], 0.3 + w.userData.p[1], -6.5); w.scale.setScalar(Math.max(0.01, k)); }); }
function statueAt(t, tf, tl) { const k = Ez.io(clamp((t - tf) / Math.max(0.1, tl - tf)));
  put(statue, FX, 3.2 - 2.0 * k, FZ + 1.6 * k, 0, 'chest', 'smug', 0); statue.g.rotation.x = k * Math.PI / 2 * 0.92; }
function splashAt(t, ts) { if (t < ts) return; const dt = t - ts; splash.visible = true; splash.children.forEach(m => { const u = m.userData;
  m.position.set(FX + Math.cos(u.a) * u.v * dt, 1.2 + u.u * dt - 9.8 * dt * dt, FZ + 4 + Math.sin(u.a) * u.v * dt); m.visible = m.position.y > 0.8; }); }

// ---------- planos ----------
const S = [];
const shot = (s, f) => S.push({ s, f });
const by = () => tower.by;
// 0 · cartel PROHIBIDO DECIR NO, la cámara se aleja
shot(0, (lt, d, t) => { setSky('day'); fx.pop = 0.15;
  [0, 1, 2].forEach(i => put(crowd[i], 16 + i * 12 + t * 1.6 * (i % 2 ? 1 : -1), 0.3, i % 2 ? 1.5 : -3.2, i % 2 ? Math.PI / 2 : -Math.PI / 2, 'walk', 'happy', t + i));
  cam(lt, d, V(36, 5.4, 4.5), V(40, 16, 26), V(36, 5.2, -6.5), V(34, 3, -8), 52); });
// 1 · si alguien te pide algo
shot(LS(1), (lt, d, t) => { setSky('day'); const ts = WT(1, 'si', 2);
  put(crowd[3], 4.6, 0.3, -4.5, -1.3, 'hold', 'happy', t); cake.visible = true; cake.position.set(4.6 - 1.55, 2.25, -4.5 + 0.35);
  put(crowd[8], 1.4, 0.3, -4.7, 1.3, t < ts ? 'shrug' : 'wave', t < ts ? 'meh' : 'grin', t);
  cam(lt, d, V(3.2, 3.4, 4.5), V(2.8, 3.2, 3.2), V(3, 2.4, -4.6), V(3, 2.4, -4.6), 46); });
// 2 · siempre (todos dicen que sí)
shot(WT(1, 'siempre') - 0.1, (lt, d, t) => { setSky('day');
  [4, 5, 6, 7, 9].forEach((ci, i) => put(crowd[ci], -8 + i * 4, 0.3, -5 + (i % 2) * 2, 0.15 * (i - 2), 'cheer', 'grin', t + i * 0.3));
  cam(lt, d, V(-6, 3.5, 9), V(4, 3.5, 9), V(-2, 2.5, -4), V(6, 2.5, -4), 55, Ez.lin); });
// 3 · el panadero también es bombero, piloto...
shot(LS(2), (lt, d, t) => { setSky('day'); const tb = WT(2, 'bombero'), tp = WT(2, 'piloto'), td = WT(2, 'dentista');
  bakerHat(t < tb - 0.05 ? 'chef' : t < tp - 0.05 ? 'fire' : t < td - 0.05 ? 'pilot' : 'dent'); bread.visible = t < tb - 0.05;
  fx.pop = tb - 0.05; fx.pop2 = tp - 0.05; fx.pop3 = td - 0.05;
  const k = Math.max(popK(t, tb - 0.05, 0.25), 0); const sq = (t > tb - 0.05 && t < tb + 0.2) || (t > tp - 0.05 && t < tp + 0.2) || (t > td - 0.05 && t < td + 0.2);
  put(baker, -12, 0.3, -6.8, 0.05, t < tb ? 'hold' : 'chest', t < tb ? 'happy' : 'smug', t); if (sq) baker.g.scale.setScalar(0.78 * 1.08);
  else baker.g.scale.setScalar(0.78);
  cam(lt, d, V(-11, 3.6, 0.6), V(-11.4, 3.5, -0.8), V(-12, 3.2, -6.8), V(-12, 3.4, -6.8), 48); });
// 4 · la señora Carmen y sus 14 lavadoras
shot(LS(3), (lt, d, t) => { setSky('day'); washersPile(t, WT(3, 'catorce') - 0.2); fx.pop = WT(3, 'catorce');
  put(carmen, -29.6, 0.3, -4.8, -0.6, t < WT(3, 'lavadoras') ? 'idle' : 'shrug', t < WT(3, 'catorce') ? 'smile' : 'meh', t);
  cam(lt, d, V(-29, 5, 11), V(-31, 6.5, 13), V(-33, 3.6, -6), V(-34, 4.2, -6), 52); });
// 5 · el vecino se ha casado tres veces
shot(LS(4), (lt, d, t) => { setSky('day'); const tt = WT(4, 'tres');
  put(groom, 18, 0.3, 7, Math.PI, 'wave', 'grin', t);
  brides.forEach((b, i) => { const x = 18 + [-2.6, 2.6, 0][i], z = 7.2 + [0, 0, 2.2][i]; const k = popK(t, tt - 0.25 + i * 0.18, 0.3); if (k < 0.02) return; put(b, x, 0.3, z, Math.PI, 'cheer', 'happy', t + i); b.g.scale.setScalar(0.72 * k); });
  fx.pop = tt - 0.25; confetti(t, 18, 7);
  cam(lt, d, V(18, 3.4, -1.5), V(18, 4.4, -3.8), V(18, 2.6, 7.5), V(18, 3.2, 8), 52); });
// 6 · en el cole: ¿más deberes?
shot(LS(5), (lt, d, t) => { setSky('day'); board.visible = true; board.position.set(-48, 0.3, -7); board.rotation.y = 0;
  put(teacher, -44.6, 0.3, -6.4, -0.4, 'point', 'smug', t);
  pupils.forEach((p, i) => put(p, -51 + i * 1.6, 0.3, -1 + (i % 2) * 0.9, Math.PI, 'idle', 'happy', t + i));
  put(kid, -48 + 0.2, 0.3, 0.4, Math.PI, 'idle', 'happy', t);
  cam(lt, d, V(-48, 4.6, 7.5), V(-47.4, 4.4, 5.8), V(-47.5, 3.0, -5), V(-47.5, 3.2, -5), 50); });
// 7 · adivina: todos levantan la mano (tristes)
shot(WT(5, 'adivina') - 0.1, (lt, d, t) => { setSky('day'); board.visible = true; board.position.set(-48, 0.3, -7);
  pupils.forEach((p, i) => put(p, -51 + i * 1.6, 0.3, -1 + (i % 2) * 0.9, 0.0, 'armsUp', 'sad', t + i));
  put(kid, -48 + 0.2, 0.3, 0.4, 0, 'armsUp', 'sad', t);
  cam(lt, d, V(-47.8, 3.2, 7.4), V(-47.8, 3.0, 6.2), V(-48, 2.4, 0), V(-48, 2.4, 0), 50); });
// 8 · yo nunca había dicho que no
shot(LS(6), (lt, d, t) => { setSky('day'); const tn = WT(6, 'ni');
  put(kid, 33.2, 0.3, -3.6, 0.15, t < tn ? 'idle' : 'shrug', t < tn ? 'meh' : 'innocent', t);
  cam(lt, d, V(33.6, 3.6, 4.8), V(34.2, 4.2, 6.6), V(34.6, 3.6, -5), V(35, 4.2, -6), 50); });
// 9 · el alcalde sale al balcón
shot(LS(7), (lt, d, t) => { setSky('day', [200, 900]); const z = -22.6 - 1.6 * (1 - Ez.out(clamp(lt / 0.9)));
  put(mayor, 80, by(), z, 0, lt < 0.9 ? 'walk' : 'wave', 'smug', t);
  cam(lt, d, V(90, 3, 8), V(88, 4, 4), V(80, by() - 2, -24), V(80, by() + 2, -24), 55); });
// 10 · ¡vuestras casas son mías!
shot(LS(8) - 0.1, (lt, d, t) => { setSky('day', [200, 900]);
  put(mayor, 80, by(), -22.6, 0, 'megaphone', 'shout', t);
  props.megaphone.visible = true; props.megaphone.position.set(81.1, by() + 2.55, -21.5); props.megaphone.rotation.set(0.2, 0, 0); props.megaphone.scale.setScalar(1.1);
  cam(lt, d, V(77, by() + 3.4, -14), V(77.5, by() + 3.5, -15.5), V(80, by() + 3, -22), V(80, by() + 3, -22), 50); });
// 11 · ¿verdad? (desde la plaza)
shot(WT(8, 'verdad') - 0.1, (lt, d, t) => { setSky('day', [200, 900]); put(mayor, 80, by(), -22.6, 0, 'hips', 'smug', t);
  crowdPlaza(t, 'shock', 'lookUp');
  cam(lt, d, V(90, 2.4, 27), V(89, 2.6, 24), V(80, 14, -20), V(80, 18, -22), 52); });
// 12 · sí, señor alcalde (cabizbajos)
shot(LS(9), (lt, d, t) => { setSky('day', [200, 900]); const ts = WT(9, 'si');
  crowdPlaza(t, t < ts ? 'meh' : 'sad', 'idle');
  if (t > ts) crowd.forEach((c, i) => { c.headG.rotation.x = 0.35 * Math.abs(Math.sin((t - ts) * 5 + i * 0.3)); });
  cam(lt, d, V(86, 3.4, -2), V(86.5, 3.2, -0.5), V(81, 2.8, 10), V(81, 2.8, 10), 55); });
// 13 · esa noche lo entendí
shot(LS(10), (lt, d, t) => { setSky('night', [120, 700]);
  hemi.intensity = 0.85; put(kid, 74.4, 0.3, 5.5, Math.PI - 0.15, 'lookUp', 'determined', t);
  cam(lt, d, V(73, 2.8, 11), V(73.4, 3.0, 10), V(77, 5.5, -12), V(78, 12, -20), 55); });
// 14 · él prohibió el no
shot(WT(10, 'el'), (lt, d, t) => { setSky('night', [120, 700]); hemi.intensity = 0.95;
  put(mayor, 80, by(), -22.6, 0, 'chest', 'smug', t);
  cam(lt, d, V(82, by() + 3.2, -15.5), V(81.6, by() + 3.4, -16.6), V(80, by() + 3.1, -22.6), V(80, by() + 3.3, -22.6), 50); });
// 15 · ni siquiera su mujer
shot(WT(10, 'ni') - 0.1, (lt, d, t) => { setSky('night', [120, 700]); hemi.intensity = 0.95;
  put(mayor, 79.2, by(), -22.4, 0.2, 'hips', 'smug', t); put(wife, 82.2, by(), -23.2, -0.5, 'idle', 'sad', t);
  if (t > WT(10, 'mujer')) wife.headG.rotation.x = 0.3 * Math.abs(Math.sin((t - WT(10, 'mujer')) * 5));
  cam(lt, d, V(80.9, by() + 3.6, -14.2), V(80.7, by() + 3.4, -15.2), V(80.7, by() + 2.8, -22.8), V(80.7, by() + 2.8, -22.8), 50); });
// 16 · me subí a una caja
shot(LS(11), (lt, d, t) => { setSky('morning', [200, 900]);
  const jk = clamp((lt - 0.6) / 0.5); const y = 0.3 + 1.7 * Ez.out(jk) + Math.sin(jk * Math.PI) * 1.2;
  put(kid, 80, y, 9, Math.PI, jk < 1 ? (lt < 0.6 ? 'walk' : 'jump') : 'lookUp', 'determined', t, Math.sin(jk * Math.PI));
  crowdPlaza(t, 'meh', 'idle');
  cam(lt, d, V(70, 4, 22), V(72, 4.5, 20), V(80, 3, 8), V(80, 3.5, 8), 50); });
// 17 · niño, ¿a que me das tu casa?
shot(LS(12) - 0.1, (lt, d, t) => { setSky('morning', [200, 900]);
  put(mayor, 80, by(), -22.6, 0, 'megaphone', 'smug', t);
  props.megaphone.visible = true; props.megaphone.position.set(81.1, by() + 2.55, -21.5); props.megaphone.rotation.set(0.2, 0, 0); props.megaphone.scale.setScalar(1.1);
  cam(lt, d, V(76.6, by() + 3.4, -14.6), V(77.2, by() + 3.5, -15.8), V(80, by() + 3, -22), V(80, by() + 3, -22), 50); });
// 18 · respiré hondo
shot(LS(13) - 0.05, (lt, d, t) => { setSky('morning', [200, 900]);
  put(kid, 80, 2.0, 9, Math.PI, 'idle', 'determined', t); kid.body.scale.setScalar(1 + 0.05 * Math.sin(clamp(lt / 0.8) * Math.PI));
  crowdPlaza(t, 'meh', 'idle', [80, 9]);
  cam(lt, d, V(80, 4.5, 2.2), V(80, 4.4, 3.6), V(80, 4.0, 9), V(80, 4.0, 9), 50); });
// 19 · ¡NO!
shot(LS(14) - 0.05, (lt, d, t) => { setSky('morning', [200, 900]); const tn = LS(14);
  put(kid, 80, 2.0, 9, Math.PI, 'point', 'shout', t); crowdPlaza(t, 'shock', 'idle', [80, 9]);
  fx.bigNo = tn; fx.boom = tn; fx.flash = t < tn ? 0 : Math.max(0, 0.7 - (t - tn) * 3); shake = t < tn ? 0 : Math.max(0, 0.5 - (t - tn) * 1.2);
  cam(lt, d, V(80, 4.9, 2.4), V(80, 4.7, 1.2), V(80, 4.2, 9), V(80, 4.2, 9), 54, Ez.out); });
// 20 · sonó rarísimo, como un globo que explota
shot(WT(15, 'raris') - 0.15, (lt, d, t) => { setSky('morning', [200, 900]); const te = WT(15, 'explota');
  crowdPlaza(t, i => (i === 6 && t > te) ? 'shock' : 'shock', 'idle', [80, 9]);
  const c = crowd[6]; const p = c.g.position;
  if (t < te) { balloon.visible = true; balloon.position.set(p.x + 0.8, p.y, p.z); }
  else { pieces.visible = true; const dt = t - te; pieces.children.forEach(m => { const u = m.userData; m.position.set(p.x + 0.8 + Math.cos(u.a) * u.v * dt, p.y + 3.4 + u.b * u.v * dt * 0.6 - 4 * dt * dt, p.z + Math.sin(u.a) * u.v * dt); m.rotation.set(dt * 9 + u.a, dt * 7, 0); }); }
  fx.pop = te;
  cam(lt, d, V(p.x + 2, 4.2, p.z - 8), V(p.x + 1.5, 4.0, p.z - 6.8), V(p.x + 0.5, 3, p.z), V(p.x + 0.5, 3.1, p.z), 50); });
// 21 · silencio total
shot(LS(16), (lt, d, t) => { setSky('morning', [200, 900]); const te = WT(16, 'entonces');
  put(kid, 80, 2.0, 9, Math.PI, 'idle', 'meh', t);
  crowdPlaza(t, 'shock', 'idle', [80, 9]);
  const k = Ez.io(clamp((t - te) / 0.8)); put(carmen, 71 + 5 * k, 0.3, 7 - 2 * k, facing(71, 7, 76, 5), k > 0 && k < 1 ? 'walk' : 'idle', 'angry', t);
  cam(lt, d, V(92, 7, 30), V(88, 5.5, 25), V(79, 2, 9), V(77, 2, 11), 50); });
// 22 · ¡que no! ¡llévate tus lavadoras!
shot(LS(17) - 0.05, (lt, d, t) => { setSky('morning', [200, 900]);
  put(carmen, 76, 0.3, 5, Math.PI + 0.15, 'point', 'angry', t);
  crowdPlaza(t, 'shock', 'idle', [76, 5]);
  cam(lt, d, V(75.2, 3.2, -1.6), V(75.4, 3.1, -0.6), V(76, 2.6, 5), V(76, 2.7, 5), 50); });
// 23 · lavadoras al balcón
shot(WT(17, 'lavadoras') - 0.15, (lt, d, t) => { setSky('morning', [200, 900]); const t0 = WT(17, 'lavadoras') + 0.05;
  const land = [];
  flyW.forEach((w, i) => { const tl = t0 + i * 0.28 + 0.45; const k = clamp((t - (tl - 0.45)) / 0.45); w.visible = t > tl - 0.45; const x = [76.6, 83.4, 80][i];
    const yb = i === 2 ? by() + 4.55 : by(); w.position.set(x, yb + (1 - k * k) * 14, -23.6); w.rotation.set(0, (1 - k) * 3 * (i - 1), (1 - k) * 2); if (t > tl) land.push(tl); });
  fx.boom = t0 + 0.45; fx.boom2 = t0 + 0.73; fx.boom3 = t0 + 1.01;
  const hit = t > t0 + 1.01; put(mayor, 80, by() - (hit ? 0.3 : 0), -22.6, 0, 'scared', hit ? 'shock' : 'scared', t);
  shake = land.length ? Math.max(0, 0.25 - (t - land[land.length - 1]) * 0.6) : 0;
  cam(lt, d, V(87, by() + 5, -9), V(86, by() + 4.6, -11), V(80, by() + 3, -23), V(80, by() + 3, -23), 52); });
// 24 · todo el pueblo: ¡no, no y no!
shot(LS(18), (lt, d, t) => { setSky('day', [200, 900]); const tn = [WT(18, 'no', 1), WT(18, 'no', 2), WT(18, 'no', 3)];
  crowdPlaza(t, 'shout', i => i % 2 ? 'armsUp' : 'cheer', [80, -22]); put(kid, 80, 2.0, 9, Math.PI, 'cheer', 'shout', t); put(carmen, 76, 0.3, 5, Math.PI, 'armsUp', 'shout', t);
  fx.nos = tn; fx.pop = tn[0]; fx.pop2 = tn[1]; fx.pop3 = tn[2];
  cam(lt, d, V(88, 6.5, -3), V(86, 5, 0), V(80, 2.6, 11), V(80, 2.8, 11), 58); });
// 25 · al alcalde lo echamos del pueblo
shot(LS(19), (lt, d, t) => { setSky('day'); const x = 58 - lt * 9;
  put(mayor, x, 0.3, 0, -Math.PI / 2, 'run', 'scared', t);
  [0, 1, 2, 3, 4, 5].forEach((ci, i) => put(crowd[ci], x + 7 + (i % 3) * 2.4, 0.3, -2.5 + (i % 2) * 3 + (i > 2 ? 1 : 0), -Math.PI / 2, 'run', 'angry', t + i * 0.2));
  cam(lt, d, V(x - 6, 3.6, 9), V(x - 6, 3.4, 9), V(x + 2, 2.4, 0), V(x + 2, 2.4, 0), 55, Ez.lin); });
// 26 · la estatua de oro acaba en la fuente
shot(WT(19, 'estatua') - 0.1, (lt, d, t) => { setSky('day'); const tf = WT(19, 'acabo') - 0.1, tl = WT(19, 'fuente') + 0.05;
  statueAt(t, tf, tl); splashAt(t, tl); fx.boom = tl; shake = t > tl ? Math.max(0, 0.3 - (t - tl)) : 0;
  [6, 7, 8].forEach((ci, i) => put(crowd[ci], FX - 4 + i * 3.6, 0.3, FZ - 8.5, 0.1 * (i - 1), t < tf ? 'armsUp' : 'cheer', 'shout', t + i));
  cam(lt, d, V(FX + 9, 6, FZ + 18), V(FX + 7, 5, FZ + 16), V(FX, 3.5, FZ), V(FX, 2.6, FZ + 2), 52); });
// 27 · ahora el panadero solo hace pan
shot(LS(20), (lt, d, t) => { setSky('day'); bakerHat('chef'); bread.visible = true; nozzle.visible = false;
  put(baker, -12, 0.3, -6.8, 0.1, 'hold', 'happy', t);
  cam(lt, d, V(-10.4, 3.4, -0.4), V(-11, 3.6, -1.6), V(-12, 3.3, -6.8), V(-12, 3.4, -6.8), 46); });
// 28 · y a veces apaga fuegos
shot(WT(20, 'bueno') - 0.1, (lt, d, t) => { setSky('day'); bakerHat('fire'); bread.visible = false; nozzle.visible = true;
  put(baker, -12, 0.3, -6.8, Math.PI / 2, 'pointFwd', 'grin', t);
  hose.visible = true; hose.children.forEach(m => { const u = (m.userData.ph + t * 1.4) % 1; m.position.set(-10 + u * 4.2, 2.9 + u * 1.2 - u * u * 3.4, -7.9 + Math.sin(u * 20 + t * 5) * 0.08); });
  fire.visible = true; const fs = Math.max(0.1, 1 - clamp((t - WT(20, 'apaga')) / 1.2)); fire.scale.setScalar(fs * (1 + Math.sin(t * 25) * 0.08)); fire.position.set(-5.8, 0.3, -7.9);
  cam(lt, d, V(-8.4, 3.4, 6.2), V(-8.8, 3.6, 5.2), V(-8.9, 2.4, -7.4), V(-8.9, 2.4, -7.4), 52); });
// 29 · dale like y suscríbete
shot(LS(21), (lt, d, t) => { setSky('day'); put(kid, 33.2, 0.3, -3.6, 0, 'wave', 'happy', t);
  fx.sub = WT(21, 'suscribete');
  cam(lt, d, V(33.2, 2.7, 2.6), V(33.2, 2.7, 1.8), V(33.2, 2.3, -3.6), V(33.2, 2.3, -3.6), 50); });
// 30 · y si no quieres, puedes decir que no
shot(WT(21, 'si') - 0.1, (lt, d, t) => { setSky('day'); const tn = WT(21, 'no', 2);
  put(kid, 33.2, 0.3, -3.6, 0.15, t < tn ? 'pointFwd' : 'wave', t < tn ? 'smug' : 'wink', t); fx.smallNo = tn; fx.pop = tn;
  cam(lt, d, V(33.6, 3.4, 5.8), V(34.4, 4.8, 9), V(34.6, 3.6, -5), V(35, 4.2, -6), 52); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);
// ---------- subtítulos ----------
const KEY = new Set(['no', 'prohibido', 'si', 'siempre', 'panadero', 'bombero', 'piloto', 'dentista', 'carmen', 'catorce', 'lavadoras', 'tres', 'casado', 'deberes', 'adivina', 'nunca', 'alcalde', 'balcon', 'casas', 'mias', 'verdad', 'noche', 'prohibio', 'contraria', 'mujer', 'caja', 'plaza', 'hondo', 'rarisimo', 'globo', 'explota', 'silencio', 'pueblo', 'estatua', 'oro', 'fuente', 'pan', 'fuegos', 'like', 'suscribete']);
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
function bigWord(txt, t0, t, x, y, sz, rot = 0) { if (t < t0) return; const k = Ez.back(clamp((t - t0) / 0.3)); ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k);
  ctx.shadowColor = 'rgba(0,0,0,0.4)'; ctx.shadowOffsetY = sz * 0.06; drawText(txt, 0, 0, sz, '#ff3030', '#ffffff', 0.14); ctx.restore(); }
function overlays(t) {
  if (fx.bigNo != null) bigWord('¡NO!', fx.bigNo, t, W / 2, H * 0.16, W * 0.26);
  if (fx.nos) fx.nos.forEach((tn, i) => bigWord('¡NO!', tn, t, W * [0.28, 0.72, 0.5][i], H * [0.18, 0.27, 0.40][i], W * [0.17, 0.2, 0.26][i], [-0.2, 0.18, -0.05][i]));
  if (fx.smallNo != null) bigWord('¡NO!', fx.smallNo, t, W / 2, H * 0.22, W * 0.14);
  if (fx.sub != null && t > fx.sub - 0.1) { const k = Ez.back(clamp((t - fx.sub + 0.1) / 0.35)); ctx.save(); ctx.translate(W / 2, H * 0.80); ctx.scale(k, k);
    ctx.fillStyle = '#ffffff'; rrect(-W * 0.33, -W * 0.08, W * 0.66, W * 0.16, W * 0.035); ctx.fill();
    ctx.fillStyle = '#e8303a'; rrect(-W * 0.31, -W * 0.065, W * 0.62, W * 0.13, W * 0.03); ctx.fill();
    ctx.font = `900 ${W * 0.068}px Montserrat`; ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('SUSCRÍBETE', 0, 4); ctx.restore(); }
  if (fx.flash) { ctx.fillStyle = `rgba(255,255,255,${fx.flash})`; ctx.fillRect(0, 0, W, H); }
  // viñeta suave
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.28)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

// ---------- render ----------
export const events = [];
function reset() {
  chars.forEach(c => { c.g.visible = false; });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon']) props[k].visible = false;
  for (const o of [board, balloon, pieces, cake, splash, hose, fire, ...washers, ...flyW]) o.visible = false;
  bakerHat('chef'); bread.visible = true; nozzle.visible = false; baker.g.scale.setScalar(0.78); kid.body.scale.setScalar(1);
  chars.forEach(c => { c.g.rotation.set(0, 0, 0); }); tower.set(0); shake = 0; fx = {}; camera.far = 30000;
}
window.renderAt = (t, q = 0.9) => {
  reset(); const s = S.find(s => t >= s.s && t < s.e) || S[S.length - 1];
  s.f(t - s.s, s.e - s.s, t);
  renderer.render(scene, camera);
  ctx.drawImage(renderer.domElement, 0, 0); drawSubs(t); overlays(t);
  return q ? out.toDataURL('image/jpeg', q) : null;
};
// eventos de sonido: recorrer los planos para sacar pops, golpes, etc.
window.soundEvents = () => {
  const ev = [];
  S.forEach((s, i) => { reset(); s.f(0.01, s.e - s.s, s.s + 0.01); for (const k of ['pop', 'pop2', 'pop3']) if (fx[k]) ev.push(['pop', fx[k]]); for (const k of ['boom2', 'boom3']) if (fx[k]) ev.push(['boom', fx[k]]); if (fx.smallNo) ev.push(['ding', fx.smallNo]); if (fx.boom) ev.push(['boom', fx.boom]); if (fx.ding) ev.push(['ding', fx.ding]); if (fx.sub) ev.push(['ding', fx.sub]); ev.push(['cut', s.s, i]); });
  return ev;
};
window.DUR = DUR; window.SHOTS = S.map(s => [s.s, s.e]);
window.READY = true;
