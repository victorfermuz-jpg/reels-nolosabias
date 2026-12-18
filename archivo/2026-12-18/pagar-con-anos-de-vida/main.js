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
const north = [[-48, 2, '#f4d58d'], [-36, 2, '#a8d8ea'], [-24, 3, '#e8f4f8'], [-12, 2, '#c7e9b0'], [0, 1, '#f7a1c4'], [12, 2, '#9ec5ff'], [24, 3, '#ffe07a'], [36, 3, '#ffb3a7'], [48, 2, '#d3b8ff'], [-60, 3, '#ffd1a1']];
const roofs = ['#c94b4b', '#3d6fb6', '#2f8a5a', '#8a4fb3', '#d9822b'];
for (const [x, f, c] of north) {
  const o = { x, z: -13, floors: f, wall: c, fh, w: 8, d: 7, roof: roofs[Math.abs(x / 12) % 5 | 0] };
  if (x === 0) Object.assign(o, { w: 5.5, d: 5.5, fh: 3.4, roof: '#8a6a4a', cols: 1, wall: '#d9c9b0' });
  HN[x] = makeHouse(o);
}
const south = [[-54, 3], [-42, 3], [-30, 3], [-18, 2], [-6, 3], [6, 3], [18, 4], [30, 3], [42, 2], [54, 3]];
const scol = ['#ffcf9e', '#b5e3d8', '#f6b8c8', '#d8e2a5', '#c6c1ff', '#ffe39a', '#a9d4ff', '#f7c0a0', '#cfe8b0', '#e7c6ff'];
south.forEach(([x, f], i) => { HS[x] = makeHouse({ x, z: 13, rot: Math.PI, floors: f, wall: scol[i], fh, w: 8, d: 7, roof: roofs[(i + 2) % 5] }); });
buildTown();
props.dentSign.visible = false; props.tooth.visible = false;
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
const bx = (w, h, d, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = true; b.receiveShadow = true; return b; };
const add = (o, x, y, z) => { o.position.set(x, y, z); scene.add(o); return o; };
// banco del tiempo (la torre)
add(signMesh('BANCO DEL TIEMPO', '#e0b23a', '#3a1f5a', 11.6, 2.4), 80, 7.6, -24.55);
tower.cap.children.forEach(c => { if (c.isMesh && c.geometry.type === 'PlaneGeometry') c.visible = false; });
// panadería
add(signMesh('PANADERÍA', '#fff3d6', '#a0521f', 6.4, 1.4), -12, 3.7, -9.38);
const counter = add(bx(6, 1.6, 1.4, mat('#b07a45')), -12, 1.1, -7.6);
const priceBread = add(signMesh('PAN = 1 DÍA', '#fffdf2', '#c0392b', 4.2, 1.1), -12, 1.2, -6.88);
const loaf = add(bx(1.4, 0.7, 0.8, mat('#c98a3c')), -11, 2.25, -7.6);
const noMoney = add(signMesh('DINERO: NO', '#ffffff', '#d63a3a', 3.6, 1.0), -14.2, 2.6, -6.88);
// tienda de bicis
add(signMesh('BICIS', '#ffffff', '#2f6fd6', 4.4, 1.3), 12, 3.7, -9.38);
const bike = new THREE.Group(); scene.add(bike);
{ const tm = mat('#222'), fm = mat('#ff3b5c', { metalness: 0.3, roughness: 0.4 });
  for (const x of [-1.3, 1.3]) { const w = new THREE.Mesh(new THREE.TorusGeometry(0.9, 0.13, 8, 24), tm); w.position.set(x, 0.9, 0); w.castShadow = true; bike.add(w); }
  const f1 = bx(2.6, 0.18, 0.18, fm); f1.position.set(0, 1.7, 0); bike.add(f1);
  const f2 = bx(0.18, 1.2, 0.18, fm); f2.position.set(-0.5, 1.3, 0); f2.rotation.z = 0.4; bike.add(f2);
  const f3 = bx(0.18, 1.3, 0.18, fm); f3.position.set(1.2, 1.4, 0); f3.rotation.z = -0.2; bike.add(f3);
  const seat = bx(0.7, 0.18, 0.4, mat('#333')); seat.position.set(-0.7, 2.05, 0); bike.add(seat);
  const hb = bx(0.18, 0.18, 1.2, mat('#333')); hb.position.set(1.35, 2.15, 0); bike.add(hb); }
bike.position.set(12, 0.3, -7.4);
const priceBike = add(signMesh('BICI = 1 AÑO', '#fffdf2', '#c0392b', 4.2, 1.1), 12, 3.0, -7.8);
// reloj de arena brillante
function mkGlass(light) {
  const g = new THREE.Group(); const wood = mat('#7a4a2a'); const glassM = new THREE.MeshStandardMaterial({ color: '#fff6c8', emissive: '#ffc94a', emissiveIntensity: 1.2, roughness: 0.3 });
  for (const y of [-0.75, 0.75]) { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 0.18, 16), wood); d.position.y = y; g.add(d); }
  const top = new THREE.Mesh(new THREE.ConeGeometry(0.55, 0.7, 16), glassM); top.rotation.x = Math.PI; top.position.y = 0.33; g.add(top);
  const bot = new THREE.Mesh(new THREE.ConeGeometry(0.55, 0.7, 16), glassM); bot.position.y = -0.33; g.add(bot);
  if (light) { const L = new THREE.PointLight('#ffcf5a', 0, 16, 1.2); g.add(L); g.userData.L = L; }
  scene.add(g); return g;
}
const glass = mkGlass(true);
const minis = []; for (let i = 0; i < 6; i++) minis.push(mkGlass(false));
// calculadora y corona
const calc = new THREE.Group(); { const b = bx(0.9, 1.2, 0.2, mat('#555')); calc.add(b); const s = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.3), new THREE.MeshBasicMaterial({ color: '#9fe8a0' })); s.position.set(0, 0.35, 0.11); calc.add(s);
  for (let i = 0; i < 9; i++) { const k = bx(0.18, 0.14, 0.06, mat(i === 8 ? '#ff7a3a' : '#ddd')); k.position.set(-0.24 + (i % 3) * 0.24, -0.05 - Math.floor(i / 3) * 0.2, 0.12); calc.add(k); } }
const crown = new THREE.Group(); { const gm = mat('#ffcf33', { metalness: 0.6, roughness: 0.3 }); const r = bx(1.45, 0.4, 1.45, gm); crown.add(r);
  for (const [x, z] of [[-0.6, -0.6], [0.6, -0.6], [-0.6, 0.6], [0.6, 0.6], [0, 0.6]]) { const p = bx(0.3, 0.45, 0.3, gm); p.position.set(x, 0.4, z); crown.add(p); } }
const cushion = add(bx(3, 0.6, 3, mat('#d63a6a')), 80, 0.6, 12);
// salón de casa (lejos del pueblo)
const RX = -300;
const room = new THREE.Group(); room.position.set(RX, 0, 0); scene.add(room);
const wallM = new THREE.MeshStandardMaterial({ map: (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 64; const g = c.getContext('2d'); g.fillStyle = '#e8c9a0'; g.fillRect(0, 0, 64, 64); g.fillStyle = '#dbb98c'; for (let x = 0; x < 64; x += 16) g.fillRect(x, 0, 6, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 2); return t; })(), roughness: 0.9 });
{ const fl = bx(18, 0.3, 16, mat('#9a6a3e')); fl.position.set(0, 0.15, 0); room.add(fl);
  const bw = bx(18, 10, 0.4, wallM); bw.position.set(0, 5, -7); room.add(bw);
  const lw = bx(0.4, 10, 16, wallM); lw.position.set(-9, 5, 0); room.add(lw);
  const rw = bx(0.4, 10, 16, wallM); rw.position.set(9, 5, 0); room.add(rw);
  const bed = bx(4, 1.1, 6.5, mat('#6b4a8a')); bed.position.set(-5, 0.85, -2.6); room.add(bed);
  const pil = bx(2.6, 0.5, 1.2, mat('#ffffff')); pil.position.set(-5, 1.6, -5.2); room.add(pil);
  const blanket = bx(4.1, 0.25, 3.6, mat('#ff9fc4')); blanket.position.set(-5, 1.75, -0.9); room.add(blanket);
  const sofa = bx(5, 1.3, 2, mat('#3f8f8a')); sofa.position.set(2.2, 0.95, 2.6); room.add(sofa);
  const sback = bx(5, 1.6, 0.6, mat('#357a76')); sback.position.set(2.2, 2.2, 3.4); room.add(sback);
  for (const x of [-0.3, 4.7]) { const a = bx(0.6, 1.9, 2.4, mat('#357a76')); a.position.set(x, 1.25, 2.7); room.add(a); }
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.5, 12, 10), new THREE.MeshBasicMaterial({ color: '#fff2b0' })); lamp.position.set(0, 9, -1); room.add(lamp);
  const clockS = signMesh('3:00', '#1a1a1a', '#ff3a3a', 2.2, 1.0, 256, 128); clockS.position.set(-6.5, 5.6, -6.78); room.add(clockS);
}
const doorGlow = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 4.3), new THREE.MeshBasicMaterial({ color: '#cfe0ff' })); doorGlow.position.set(3, 2.45, -6.78); room.add(doorGlow);
const doorP = new THREE.Group(); doorP.position.set(1.8, 0.3, -6.62); room.add(doorP);
{ const d = bx(2.4, 4.3, 0.22, mat('#7a4a2a')); d.position.set(1.2, 2.15, 0); doorP.add(d); const k = bx(0.2, 0.2, 0.2, mat('#ffd23f')); k.position.set(2.1, 2.1, 0.18); doorP.add(k); }

// ---------- personajes ----------
// protagonista fijo de Victor (ver PLANTILLA.md)
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const mom = makeChar({ shirt: '#ff6fa5', pants: '#4a4a8a', hair: 'long', hairColor: '#6b3f22', lashes: true });
const banker = makeChar({ shirt: '#f3f3f3', coat: '#2c3e50', pants: '#1e2a36', hair: 'tophat', mustache: true, old: true, scale: 0.74 });
const baker = makeChar({ shirt: '#ffffff', coat: '#ffffff', pants: '#5a6a7a', hair: 'short', hairColor: '#3a2a1a', mustache: true });
const vecina = makeChar({ shirt: '#9b6bd1', pants: '#6b4fa0', hair: 'bun', hairColor: '#dcdcdc', old: true, lashes: true, scale: 0.7 });
const oldman = makeChar({ shirt: '#a0703a', pants: '#4a3a2a', hair: 'short', hairColor: '#e0e0e0', old: true, scale: 0.72 });
const baby = makeChar({ shirt: '#ffe14a', pants: '#ffffff', hair: 'short', hairColor: '#f0c060', scale: 0.34 });
baby.headG.add(crown); crown.position.y = 1.6;
oldman.handR.add(calc); calc.position.set(0, -0.2, 0.5); calc.rotation.x = 1.4; calc.scale.setScalar(1.3);
const crowd = [];
const shirts = ['#e74c3c', '#3498db', '#2ecc71', '#9b59b6', '#f1c40f', '#1abc9c', '#e67e22', '#34495e', '#ff7eb6', '#8bc34a', '#00bcd4', '#795548', '#ff5252', '#7c4dff', '#cddc39', '#607d8b'];
const hairs = ['#2b1a10', '#6b3f22', '#d9a441', '#111', '#a0522d', '#c0392b', '#888'];
for (let i = 0; i < 16; i++) crowd.push(makeChar({ shirt: shirts[i], pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i % 4], hair: i % 3 === 0 ? 'long' : 'short', hairColor: hairs[i % 7], lashes: i % 3 === 0, scale: 0.68 + rnd() * 0.12 }));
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
banker.handR.add(glass); glass.position.set(0, -0.3, 0.9); glass.scale.setScalar(1.25);
crowd.slice(0, 6).forEach((c, i) => { c.handR.add(minis[i]); minis[i].position.set(0, -0.3, 0.8); minis[i].scale.setScalar(0.9); });
const S = [];
const shot = (s, f) => S.push({ s, f });
const badge = (txt, col, t0) => { fx.badge = { txt, col, t0 }; };
const RV = (x, y, z) => V(RX + x, y, z);
function home(t, mf = 'happy', kf = 'happy', mp = 'idle', kp = 'idle') { put(mom, -1.3, 0.3, -7.4, 0.1, mp, mf, t); put(kid, 1.3, 0.3, -7.2, -0.1, kp, kf, t + 0.5); }
function shopScene(t, bf = 'smug', bp = 'hips') { put(baker, -12, 0.3, -8.7, 0, bp, bf, t); }
function roomNight(on = false) { if (on) { setSky('evening', null); hemi.intensity = 1.5; hemi.color.set('#fff0d0'); sun.intensity = 1.2; } else { setSky('night', null); hemi.intensity = 1.0; sun.intensity = 0.6; } props.stars.visible = false; }
function momSleep(t, face = 'blink') { put(mom, RX - 5, 1.8, -1.5, 0, 'idle', face, t); mom.g.rotation.set(-Math.PI / 2, 0, 0); mom.headG.rotation.set(0, 0, 0); }
// 0 · pueblo desde el aire
shot(0, (lt, d, t) => { setSky('day'); cam(lt, d, V(-30, 40, 50), V(-12, 30, 36), V(-6, 0, -6), V(0, 3, -10), 50);
  [0, 1, 2, 3].forEach(i => put(crowd[i], -24 + i * 8 + t * 2.2 * (i % 2 ? 1 : -1), 0.3, i % 2 ? 5.5 : -5.5, i % 2 ? Math.PI / 2 : -Math.PI / 2, 'walk', 'happy', t + i)); });
// 1 · no se paga con dinero
shot(WT(0, 'con') - 0.1, (lt, d, t) => { setSky('day'); shopScene(t, 'meh', 'hips'); put(crowd[4], -14, 0.3, -5.4, Math.PI, 'hold', 'innocent', t);
  cam(lt, d, V(-19, 4.2, -2.2), V(-18.4, 4.0, -2.8), V(-13.4, 2.4, -7.2), V(-13.2, 2.4, -7.2), 48); });
// 2 · se paga con años de vida
shot(WT(0, 'se', 2), (lt, d, t) => { setSky('day'); put(kid, 2, 0.3, -6.4, 0.1, 'idle', 'shock', t); badge('⌛ AÑOS DE VIDA', '#ffd23f', WT(0, 'anos')); fx.pop = WT(0, 'anos');
  cam(lt, d, V(2.3, 2.9, -1.6), V(2.2, 2.8, -2.6), V(2, 2.6, -6.4), V(2, 2.6, -6.4), 46, Ez.out); });
// 3 · un pan cuesta un día
shot(LS(1), (lt, d, t) => { setSky('day'); shopScene(t, 'happy', 'idle'); put(crowd[5], -8.6, 0.3, -5.6, Math.PI + 0.6, 'idle', 'happy', t);
  loaf.position.y = 2.25 + Math.max(0, Math.sin(clamp((t - WT(1, 'dia')) / 0.4) * Math.PI)) * 0.6; fx.pop = WT(1, 'dia');
  cam(lt, d, V(-12.6, 4.4, -2.4), V(-12.2, 4.0, -3.2), V(-11.6, 1.9, -7.5), V(-11.4, 2.0, -7.5), 48); });
// 4 · una bici, un año entero
shot(WT(1, 'una'), (lt, d, t) => { setSky('day'); put(kid, 15.2, 0.3, -6.2, -1.4, 'idle', t > WT(1, 'ano') ? 'shock' : 'happy', t);
  cam(lt, d, V(9, 3.4, -1), V(10.2, 3.2, -1.6), V(12.5, 2.2, -7.4), V(12.8, 2.4, -7.4), 52); fx.pop = WT(1, 'ano'); });
// 5 · los bebés son los más ricos
shot(LS(2), (lt, d, t) => { setSky('day'); put(baby, 80, 0.9, 12, 0, 'cheer', 'happy', t);
  crowd.slice(6, 12).forEach((c, i) => { const a = -0.9 + i * 0.36 + Math.PI; const x = 80 + Math.sin(a) * -5, z = 12 - Math.cos(a) * -5; put(c, x, 0.3, z, facing(x, z, 80, 12), 'cheer', 'happy', t + i * 0.3); });
  badge('SALDO: 90 AÑOS', '#7dff8a', LS(2) + 0.3);
  cam(lt, d, V(80, 2.2, 19), V(80, 2.6, 17.5), V(80, 1.6, 12), V(80, 1.8, 12), 50); });
// 6 · los abuelos con calculadora
shot(WT(2, 'y'), (lt, d, t) => { setSky('day'); shopScene(t, 'meh'); put(oldman, -11, 0.3, -5.4, Math.PI + 0.5, 'hold', 'meh', t);
  cam(lt, d, V(-12.6, 3.6, -8.0), V(-12.8, 3.5, -8.3), V(-11, 2.4, -5.4), V(-11, 2.5, -5.4), 50); });
// 7 · mi vecina regatea
shot(LS(3), (lt, d, t) => { setSky('day'); shopScene(t, 'angry', 'hips'); put(vecina, -12.6, 0.3, -5.4, Math.PI, 'shrug', 'smug', t);
  cam(lt, d, V(-6, 4.5, -1), V(-7.5, 4, -2), V(-12.3, 2.2, -7), V(-12.3, 2.2, -7), 50); badge('PRECIO: 4 HORAS', '#ffffff', LS(3) + 0.2); });
// 8 · ¿me lo dejas en tres horas y media?
shot(LS(4) - 0.1, (lt, d, t) => { setSky('day'); shopScene(t, 'shock', 'hips'); put(vecina, -12.6, 0.3, -5.4, Math.PI - 0.5, 'shrug', 'innocent', t);
  cam(lt, d, V(-11.0, 3.2, -7.4), V(-11.1, 3.2, -7.7), V(-12.6, 2.8, -5.4), V(-12.6, 2.8, -5.4), 50); });
// 9 · el más rico: el banquero
shot(LS(5), (lt, d, t) => { setSky('day', [200, 900]); put(banker, 80, 0.3, -21.6, 0, 'chest', 'smug', t);
  cam(lt, d, V(86, 2, -4), V(84, 3, -8), V(80, 12, -26), V(80, 8, -24), 58); });
// 10 · trescientos años guardados
shot(WT(5, 'tiene'), (lt, d, t) => { setSky('day', [200, 900]); put(banker, 80, tower.by, -22.6, 0, 'armsUp', 'smug', t);
  const k = clamp((t - WT(5, 'trescientos')) / 0.9); badge('CÁMARA: ' + Math.round(300 * Ez.out(k)) + ' AÑOS', '#ffd23f', WT(5, 'tiene')); fx.ding = WT(5, 'guardados');
  cam(lt, d, V(83, tower.by + 3.6, -15.5), V(82.4, tower.by + 3.4, -16.8), V(80, tower.by + 3, -22.6), V(80, tower.by + 3.1, -22.6), 50); });
// 11 · mi familia es la más pobre
shot(LS(6), (lt, d, t) => { setSky('day'); home(t, 'sad', 'sad');
  cam(lt, d, V(0, 8, 20), V(0, 4.2, 9), V(0, 4, -12), V(0, 3, -9), 52); });
// 12 · a mi madre le quedan dos años
shot(WT(6, 'a'), (lt, d, t) => { setSky('day'); home(t, 'sad', 'sad'); badge('LE QUEDAN: 2 AÑOS', '#ff5a5a', WT(6, 'quedan')); fx.pop = WT(6, 'quedan');
  cam(lt, d, V(-1.0, 3.3, -3.4), V(-1.2, 3.35, -4.0), V(-1.3, 3.0, -7.4), V(-1.3, 3.0, -7.4), 45); });
// 13a · amanece
shot(LS(7), (lt, d, t) => { setSky('morning'); cam(lt, d, V(-6, 24, 26), V(-2, 19, 21), V(0, 2, -12), V(0, 2, -11), 52); });
// 13 · un año más
shot(WT(7, 'con'), (lt, d, t) => { setSky('morning'); home(t, t > WT(7, 'ano') ? 'happy' : 'meh', 'happy', 'armsUp', 'idle');
  badge(t > WT(7, 'ano') ? 'LE QUEDAN: 3 AÑOS' : 'LE QUEDAN: 2 AÑOS', t > WT(7, 'ano') ? '#7dff8a' : '#ff5a5a', t > WT(7, 'ano') ? WT(7, 'ano') : LS(7)); fx.ding = WT(7, 'ano');
  cam(lt, d, V(3, 4, -1), V(1.5, 3.6, -2), V(-0.5, 2.8, -7.4), V(-0.8, 3.0, -7.4), 50); });
// 14 · y nadie sabía por qué
shot(WT(7, 'y'), (lt, d, t) => { setSky('morning'); home(t, 'meh', 'meh', 'shrug', 'shrug');
  [7, 8].forEach((ci, i) => put(crowd[ci], -5 + i * 10, 0.3, -5.2, facing(-5 + i * 10, -5, 0, -7), 'shrug', 'meh', t + i));
  cam(lt, d, V(0, 3.4, 3.5), V(0, 3.2, 1.5), V(0, 2.4, -7), V(0, 2.4, -7), 55); });
// 15 · así que una noche
shot(LS(8), (lt, d, t) => { setSky('night', [120, 600]); props.litWin.visible = true; props.litWin.position.set(0, 1.9, -10.2);
  cam(lt, d, V(0, 3, 14), V(0, 2.8, 6), V(0, 3, -12), V(0, 2.6, -11), 50); });
// 16 · me escondí detrás del sofá
shot(WT(8, 'me'), (lt, d, t) => { roomNight(); momSleep(t); const py = 0.3 - 0.15 * Ez.out(clamp(lt / 0.5));
  put(kid, RX + 2.2, py, 4.8, Math.PI, 'idle', 'determined', t);
  cam(lt, d, RV(2.6, 3.6, 0.6), RV(2.4, 3.5, 1.2), RV(2.2, 2.9, 4.8), RV(2.2, 2.9, 4.8), 50); });
// 17 · a las tres de la madrugada
shot(LS(9), (lt, d, t) => { roomNight(); momSleep(t); badge('🕒 3:00', '#ffffff', LS(9));
  cam(lt, d, RV(-3, 5.4, 0), RV(-3.6, 5.5, -1.5), RV(-6.5, 5.6, -6.8), RV(-6.5, 5.6, -6.8), 45); });
// 18 · la puerta se abrió
const tDoor = WT(9, 'abrio');
shot(WT(9, 'la', 3), (lt, d, t) => { roomNight(); momSleep(t); doorP.rotation.y = -1.6 * Ez.out(clamp((t - tDoor + 0.2) / 0.6)); fx.boom = tDoor;
  put(kid, RX + 2.2, -0.5, 4.8, Math.PI, 'idle', 'scared', t);
  cam(lt, d, RV(5.5, 3.2, 6.5), RV(5.2, 3.2, 5.8), RV(2.8, 2.5, -6.6), RV(2.9, 2.6, -6.6), 48); });
// 19 · entró alguien con un reloj de arena
shot(WT(9, 'entro'), (lt, d, t) => { roomNight(); momSleep(t); doorP.rotation.y = -1.6; const k = Ez.io(clamp(lt / d));
  put(banker, RX + 3 - k * 2.4, 0.3, -5.8 + k * 2.4, Math.PI * 0.8 + k * 0.4 - Math.PI, 'hold', 'meh', t);
  banker.g.rotation.y = -0.7; pose(banker, 'walk', t); banker.armR.rotation.set(-1.2, 0, -0.25); banker.armL.rotation.set(-1.2, 0, 0.25); glass.visible = true; glass.userData.L.intensity = 6;
  cam(lt, d, RV(-4.5, 3.8, 4.5), RV(-4.2, 3.7, 4.0), RV(2, 2.6, -5), RV(1, 2.6, -4), 50); });
// 20 · lo giró encima de mi madre
const tFlip = WT(10, 'giro');
shot(LS(10), (lt, d, t) => { roomNight(); momSleep(t); doorP.rotation.y = -1.6;
  put(banker, RX - 2.3, 0.3, -3.2, -Math.PI / 2, 'hold', 'smile', t); glass.visible = true; glass.userData.L.intensity = 8 + Math.sin(t * 9) * 2;
  glass.rotation.x = Math.PI * Ez.io(clamp((t - tFlip) / 0.6));
  cam(lt, d, RV(-3, 4.2, 3.8), RV(-3.6, 4.4, 3.0), RV(-4.4, 2.4, -3.4), RV(-4.4, 2.4, -3.4), 50); });
// 21 · y su reloj subió un año
shot(WT(10, 'y'), (lt, d, t) => { roomNight(); momSleep(t, 'smile'); glass.visible = false;
  badge('LE QUEDAN: 3 AÑOS', '#7dff8a', WT(10, 'subio')); fx.ding = WT(10, 'subio');
  cam(lt, d, RV(-5, 4.6, 0.2), RV(-5, 4.4, -0.6), RV(-5, 2, -4.6), RV(-5, 2, -4.6), 48); });
// 22 · encendí la luz
shot(LS(11), (lt, d, t) => { const on = t > WT(11, 'luz') - 0.1; roomNight(on); momSleep(t); doorP.rotation.y = -1.6; fx.pop = WT(11, 'luz') - 0.1;
  put(kid, RX + 2.2, 0.3, 4.8, Math.PI, 'idle', on ? 'shock' : 'determined', t);
  cam(lt, d, RV(2.2, 3, -1.5), RV(2.2, 3.1, -0.8), RV(2.2, 2.6, 4.8), RV(2.2, 2.6, 4.8), 48); });
// 23 · era el banquero
shot(WT(11, 'era'), (lt, d, t) => { roomNight(true); momSleep(t); put(banker, RX - 2.3, 0.3, -3.2, 0.3, 'scared', 'scared', t); glass.visible = true; glass.userData.L.intensity = 4;
  cam(lt, d, RV(-1.4, 3.6, 2.2), RV(-1.6, 3.5, 1.6), RV(-2.3, 3.4, -3.2), RV(-2.3, 3.4, -3.2), 46, Ez.out); });
// 24 · shhh, no se lo digas
shot(LS(12) - 0.1, (lt, d, t) => { roomNight(true); momSleep(t); put(banker, RX - 2.3, 0.3, -3.2, 0.5, 'idle', 'innocent', t);
  banker.armR.rotation.set(-2.3, 0, 0.35); glass.visible = false;
  cam(lt, d, RV(-0.8, 3.9, 0.8), RV(-1.0, 3.9, 0.4), RV(-2.3, 3.75, -3.2), RV(-2.3, 3.75, -3.2), 42); });
// 24b · no se lo digas (de cerca, mirando al niño)
shot(WT(12, 'no'), (lt, d, t) => { roomNight(true); momSleep(t); put(banker, RX - 2.3, 0.3, -3.2, 0.9, 'idle', 'meh', t); banker.armR.rotation.set(-2.3, 0, 0.35);
  cam(lt, d, RV(1.2, 3.4, 0.4), RV(0.9, 3.4, 0.0), RV(-2.3, 3.2, -3.2), RV(-2.3, 3.3, -3.2), 48); });
// 25 · es mi hija
shot(WT(12, 'es'), (lt, d, t) => { roomNight(true); momSleep(t, 'smile'); put(banker, RX - 2.3, 0.3, -3.2, -1.2, 'idle', 'smile', t); banker.headG.rotation.x = 0.25;
  cam(lt, d, RV(-0.6, 4.6, 3.6), RV(-0.9, 4.5, 3.0), RV(-2.9, 2.6, -3), RV(-2.9, 2.7, -3), 50); });
// 26 · el banquero es mi abuelo
shot(LS(13), (lt, d, t) => { roomNight(true); momSleep(t); put(banker, RX - 1, 0.3, -0.5, 1.0, 'idle', t > WT(13, 'abuelo') ? 'happy' : 'smile', t);
  put(kid, RX + 1.4, 0.3, -0.2, -1.3, t > WT(13, 'abuelo') ? 'cheer' : 'idle', t > WT(13, 'abuelo') ? 'happy' : 'shock', t); fx.ding = WT(13, 'abuelo');
  cam(lt, d, RV(0.4, 5.2, 7), RV(0.2, 4.8, 6.2), RV(0.2, 2.4, -0.4), RV(0.2, 2.5, -0.4), 50); });
// 27 · lleva años regalándonos su tiempo
shot(WT(13, 'lleva'), (lt, d, t) => { setSky('night', [120, 600]); const x = -16 + lt * 3.2;
  put(banker, x, 0.3, -5.4, Math.PI / 2, 'walk', 'smile', t); pose(banker, 'walk', t); banker.armR.rotation.set(-1.2, 0, -0.25); glass.visible = true; glass.userData.L.intensity = 10;
  props.litWin.visible = true; props.litWin.position.set(0, 1.9, -10.2);
  cam(lt, d, V(x + 4, 3.4, 4), V(x + 4.5, 3.2, 3.5), V(x, 2.8, -5.4), V(x + 0.5, 2.8, -5.4), 50); });
// 28 · el único rico que se hace viejo
shot(LS(14), (lt, d, t) => { setSky('evening', [200, 900]); put(banker, 80, 0.3, -21.4, 0.2, 'idle', 'sad', t);
  banker.body.rotation.x = 0.22; banker.headG.rotation.x = 0.35;
  cam(lt, d, V(83, 3, -14), V(82, 3.2, -15.5), V(80, 2.6, -21.4), V(80, 2.8, -21.4), 50); });
// 29 · cada vecino le regaló un día
shot(LS(15), (lt, d, t) => { setSky('day', [200, 900]); put(banker, 80, 0.3, -6, 0, 'idle', 'shock', t);
  crowd.forEach((c, i) => { const z = -2 + i * 2.6, x = 80 + (i % 2 ? 0.4 : -0.4); put(c, x, 0.3, z - (i === 0 ? Ez.out(clamp(lt / 1)) : 0), Math.PI, i < 6 ? 'hold' : 'idle', 'happy', t + i * 0.2); });
  minis.forEach(m => m.visible = true);
  cam(lt, d, V(90, 3.6, 18), V(88.5, 3.4, 15), V(80, 2.4, 0), V(80, 2.4, -2), 55); });
// 29b · un día de su vida (de cerca)
shot(WT(15, 'un'), (lt, d, t) => { setSky('day', [200, 900]); put(banker, 80, 0.3, -6, 0, 'idle', 'shock', t);
  crowd.forEach((c, i) => { const z = -2 + i * 2.6, x = 80 + (i % 2 ? 0.4 : -0.4); put(c, x, 0.3, z - (i === 0 ? 1 : 0), Math.PI, i < 6 ? 'hold' : 'idle', 'happy', t + i * 0.2); }); minis.forEach(m => m.visible = true);
  cam(lt, d, V(85, 3.6, -1.5), V(84.4, 3.5, -2), V(80, 2.6, -5), V(80, 2.8, -5), 50); });
// 30 · mil vecinos, mil días
shot(WT(15, 'mil'), (lt, d, t) => { setSky('day', [200, 900]); put(banker, 80, 0.3, 4, 0, 'cheer', 'happy', t);
  crowdPlaza(t, 'happy', 'cheer', [80, 4]);
  const k = clamp((t - WT(15, 'mil')) / (LE(15) - WT(15, 'mil'))); badge('+' + Math.round(1000 * Ez.out(k)).toLocaleString('es-ES').replace(/\s/g, '.') + ' DÍAS', '#7dff8a', WT(15, 'mil')); fx.ding = WT(15, 'dias');
  props.confetti.visible = true; props.confetti.children.forEach(m => { const u = m.userData; m.position.set(70 + u.x * 20, 0.3 + (14 - ((t * u.sp * 3 + u.ph * 3) % 14)), -6 + u.z * 18); m.rotation.set(t * 4 * u.sp + u.ph, t * 3 + u.ph, 0); });
  cam(lt, d, V(80, 26, 34), V(80, 18, 26), V(80, 1, 4), V(80, 2, 4), 55); });
// 31 · ahora vive con nosotros
shot(LS(16), (lt, d, t) => { setSky('day'); put(banker, -3.6, 0.3, -7.2, 0.3, 'wave', 'happy', t); home(t, 'smile', 'happy', 'wave2', 'wave');
  cam(lt, d, V(-0.8, 5, 8), V(-0.8, 4, 4.5), V(-1, 3, -7), V(-1, 3, -7), 52); });
// 32 · el abuelo más joven del pueblo
shot(WT(16, 'y'), (lt, d, t) => { setSky('day'); const jk = (t * 1.6) % 1; put(banker, -1.2, 0.3 + Math.sin(jk * Math.PI) * 0.8, -6.6, 0.1, 'cheer', 'grin', t, 1);
  cam(lt, d, V(-1.2, 3.0, 2.2), V(-1.2, 3.1, 1.2), V(-1.2, 3.4, -6.6), V(-1.2, 3.5, -6.6), 50); badge('EL ABUELO MÁS JOVEN', '#ffd23f', WT(16, 'abuelo')); });
// 33 · dale like y suscríbete
shot(LS(17), (lt, d, t) => { setSky('day'); put(kid, 0, 0.3, -6.2, 0, 'wave', 'happy', t);
  fx.sub = WT(17, 'suscribete');
  cam(lt, d, V(0, 2.7, -0.6), V(0, 2.7, -1.4), V(0, 2.3, -6.2), V(0, 2.3, -6.2), 50); });
// 34 · solo te cuesta un segundo
shot(WT(17, 'solo') - 0.1, (lt, d, t) => { setSky('day'); put(kid, 0.6, 0.3, -6.4, -0.2, 'pointFwd', t > WT(17, 'segundo') ? 'wink' : 'smug', t);
  badge('-1 SEGUNDO', '#ff5a5a', WT(17, 'segundo')); fx.pop = WT(17, 'segundo');
  cam(lt, d, V(-0.6, 2.8, -1.2), V(-0.4, 2.8, -2.0), V(0.6, 2.5, -6.4), V(0.6, 2.5, -6.4), 48); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);

// ---------- subtítulos ----------
const KEY = new Set(['pueblo', 'dinero', 'anos', 'vida', 'pan', 'dia', 'bici', 'ano', 'bebes', 'ricos', 'calculadora', 'regatea', 'minuto', 'horas', 'banquero', 'trescientos',
  'pobre', 'dos', 'noche', 'sofa', 'madrugada', 'puerta', 'reloj', 'arena', 'luz', 'hija', 'abuelo', 'tiempo', 'viejo', 'mil', 'dias', 'joven', 'like', 'suscribete', 'segundo']);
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
  glass.visible = false; glass.rotation.set(0, 0, 0); glass.userData.L.intensity = 0; minis.forEach(m => m.visible = false);
  doorP.rotation.y = 0; loaf.position.y = 2.25;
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
