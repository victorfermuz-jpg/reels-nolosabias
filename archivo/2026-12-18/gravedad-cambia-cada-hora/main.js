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
buildTown();
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
const bx = (w, h, d, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = true; b.receiveShadow = true; return b; };
const add = (o, x, y, z) => { o.position.set(x, y, z); scene.add(o); return o; };
const cv = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const txtTex = (txt, w, h, fg, bg = null, font = 0.62, stroke = null) => cv(w, h, g => { if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
  let sz = h * font; g.font = `900 ${sz}px Montserrat`; while (g.measureText(txt).width > w * 0.92) { sz -= 2; g.font = `900 ${sz}px Montserrat`; }
  g.textAlign = 'center'; g.textBaseline = 'middle'; if (stroke) { g.lineJoin = 'round'; g.lineWidth = sz * 0.16; g.strokeStyle = stroke; g.strokeText(txt, w / 2, h / 2 + 3); } g.fillStyle = fg; g.fillText(txt, w / 2, h / 2 + 3); });
props.tooth.visible = false; props.dentSign.visible = false; tower.g.visible = false;
const sparks = []; { const st = cv(64, 64, g => { g.fillStyle = '#fff6a0'; g.beginPath(); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, r = i % 2 ? 10 : 30; g.lineTo(32 + Math.cos(a) * r, 32 + Math.sin(a) * r); } g.fill(); });
  for (let i = 0; i < 8; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: st, transparent: true, depthWrite: false })); scene.add(s); sparks.push(s); } }
function burst(t, t0, x, y, z, R = 3) { const k = (t - t0) / 0.6; if (k < 0 || k > 1) return; sparks.forEach((s, i) => { const a = i / sparks.length * Math.PI * 2; s.visible = true;
  s.position.set(x + Math.cos(a) * R * k * 0.4, y + Math.sin(a) * R * k, z + Math.cos(a * 1.7) * R * k); s.scale.setScalar(0.9 * (1 - k) + 0.2); }); }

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
let shake = 0, fx = {}, flipUp = false, sunBelow = false;
function cam(lt, d, p0, p1, t0, t1, fov = 50, ease = Ez.io) {
  const k = ease(clamp(lt / d)); const p = p0.clone().lerp(p1, k), t = t0.clone().lerp(t1, k);
  if (shake) { p.x += Math.sin(lt * 53) * shake; p.y += Math.sin(lt * 61 + 1) * shake; t.x += Math.sin(lt * 47 + 2) * shake; }
  camera.position.copy(p); camera.fov = fov; camera.updateProjectionMatrix(); camera.up.set(0, flipUp ? -1 : 1, 0); camera.lookAt(t); fill.position.copy(p);
  sun.target.position.copy(t); sun.position.copy(t).add(V(40, sunBelow ? -80 : 80, 30));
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

// =============== LA GRAVEDAD CAMBIA CADA HORA ===============

// ---------- reloj del pueblo ----------
const CKX = 52, CKZ = -6.2, CKY = 7.2;
const clock = new THREE.Group(); clock.position.set(CKX, 0.3, CKZ); scene.add(clock);
{ const p = bx(0.5, CKY, 0.5, mat('#3a3a44')); p.position.y = CKY / 2; clock.add(p);
  const rim = new THREE.Mesh(new THREE.CylinderGeometry(1.9, 1.9, 0.5, 32), mat('#2b2b36')); rim.rotation.x = Math.PI / 2; rim.position.y = CKY + 1.2; clock.add(rim);
  const faceT = cv(256, 256, g => { g.fillStyle = '#fffbe8'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#1b1b2a'; g.font = '900 36px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2; g.fillText(String(i), 128 + Math.sin(a) * 100, 128 - Math.cos(a) * 100); } });
  const face = new THREE.Mesh(new THREE.CircleGeometry(1.7, 32), new THREE.MeshStandardMaterial({ map: faceT, emissive: '#fffbe8', emissiveIntensity: 0.35 })); face.position.set(0, CKY + 1.2, 0.26); clock.add(face); }
const hH = new THREE.Group(), hM = new THREE.Group();
for (const [g, l, w, z] of [[hH, 0.85, 0.17, 0.3], [hM, 1.3, 0.1, 0.34]]) { const b = bx(w, l, 0.05, mat('#1b1b2a')); b.position.y = l / 2; g.add(b); g.position.set(0, CKY + 1.2, z); clock.add(g); }
function setClock(h, m = 0) { hH.rotation.z = -((h % 12) + m / 60) / 12 * Math.PI * 2; hM.rotation.z = -m / 60 * Math.PI * 2; }

// ---------- cuerdas ----------
const ropeM = mat('#e8d6a8'); const ropes = [];
const ropeG = new THREE.CylinderGeometry(1, 1, 1, 6); ropeG.translate(0, 0.5, 0); ropeG.rotateX(Math.PI / 2);
function rope(a, b, r = 0.07) { let o = ropes.find(x => !x.visible); if (!o) { o = new THREE.Mesh(ropeG, ropeM); o.castShadow = true; scene.add(o); ropes.push(o); }
  o.visible = true; o.position.copy(a); o.scale.set(r, r, Math.max(0.01, a.distanceTo(b))); o.lookAt(b); return o; }
const POSTS = [40, 44, 48, 56, 60, 64, 68, 72], PZ = 5.0;
for (const x of POSTS) { const p = bx(0.35, 1.4, 0.35, mat('#8a5a3a')); p.position.set(x, 1.0, PZ); scene.add(p); const k = bx(0.5, 0.2, 0.5, mat('#e0b23a')); k.position.set(x, 1.75, PZ); scene.add(k); }

// ---------- nubes ----------
const cloudM = mat('#ffffff', { roughness: 1, flatShading: true, emissive: '#a0a0a0' });
function mkPuff(s) { const c = new THREE.Group(); for (let k = 0; k < 5; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry((1 + rnd() * 0.7) * s, 1), cloudM);
  b.position.set((k - 2) * 1.1 * s, rnd() * 0.6 * s, (rnd() - 0.5) * s); c.add(b); } scene.add(c); return c; }
const pathClouds = [[52, 92, -4, 3], [69, 97, 0, 3.5], [55, 104, 12, 2.6], [67, 109, -6, 3], [50, 114, 6, 2.5], [70, 118, 10, 2.8], [58, 122, -8, 3.2], [64, 128, 14, 2.4]].map(([x, y, z, s]) => { const c = mkPuff(s); c.position.set(x, y, z); return c; });
const underClouds = [[48, 249, -8, 2.2], [72, 248, 14, 2.5], [88, 250, -4, 2.0], [40, 247, 12, 1.8], [66, 250, -14, 2.2]].map(([x, y, z, s]) => { const c = mkPuff(s); c.position.set(x, y, z); return c; });

// ---------- pájaro ----------
const bird = new THREE.Group(); scene.add(bird);
{ const bm = mat('#4fb3ff'); const b = bx(1.2, 0.9, 1.6, bm); bird.add(b); const h = bx(0.85, 0.85, 0.85, bm); h.position.set(0, 0.55, 0.95); bird.add(h);
  const bk = bx(0.3, 0.25, 0.55, mat('#ffb21a')); bk.position.set(0, 0.45, 1.6); bird.add(bk);
  for (const x of [-0.24, 0.24]) { const e = bx(0.14, 0.22, 0.05, mat('#111')); e.position.set(x, 0.7, 1.39); bird.add(e); }
  bird.wings = [-1, 1].map(s => { const p = new THREE.Group(); p.position.set(s * 0.6, 0.2, 0); const w = bx(1.5, 0.1, 0.9, mat('#2f8fd8')); w.position.x = s * 0.75; p.add(w); bird.add(p); return p; }); }
const qT = cv(128, 128, g => { g.font = '900 110px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = 14; g.strokeStyle = '#1b2a5a'; g.strokeText('?', 64, 70); g.fillStyle = '#ffd23f'; g.fillText('?', 64, 70); });
const qs = spr(qT, 3);

// ---------- farola + perro con casco ----------
const LPX = 36, LPZ = -6.3;
{ const p = bx(0.3, 6.2, 0.3, mat('#2b2b36')); p.position.set(LPX, 3.4, LPZ); scene.add(p); const a = bx(1.6, 0.2, 0.2, mat('#2b2b36')); a.position.set(LPX + 0.7, 6.4, LPZ); scene.add(a);
  const hd = bx(1.2, 0.5, 0.9, mat('#2b2b36')); hd.position.set(LPX + 1.4, 6.3, LPZ); scene.add(hd); const lg = bx(0.9, 0.12, 0.7, new THREE.MeshBasicMaterial({ color: '#fff3c0' })); lg.position.set(LPX + 1.4, 6.0, LPZ); scene.add(lg); }
{ const hm = new THREE.Mesh(new THREE.SphereGeometry(0.68, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), mat('#e8303a', { roughness: 0.35 })); hm.position.y = 0.42; dog.head.add(hm);
  const st = bx(0.12, 0.5, 0.12, mat('#222')); st.position.set(0, 0.95, 0); dog.head.add(st); }

// ---------- abuela y tendedero ----------
const TDX = 24, TDZ = -8.2;
const clothes = [];
{ for (const x of [TDX - 4.2, TDX + 4.2]) { const s = bx(0.2, 0.7, 0.2, mat('#7a5230')); s.position.set(x, 0.65, TDZ); scene.add(s); }
  const ln = bx(8.4, 0.05, 0.05, mat('#eeeeee')); ln.position.set(TDX, 0.95, TDZ); scene.add(ln);
  const cs = [['#e8303a', 1.3, 1.4], ['#3d6fb6', 1.0, 1.8], ['#ffd23f', 1.5, 1.3], ['#3ecf6a', 0.5, 0.9], ['#ffffff', 1.2, 1.0]];
  cs.forEach(([c, w, h], i) => { const g = new THREE.Group(); g.position.set(TDX - 3.2 + i * 1.6, 0.95, TDZ); const m = bx(w, h, 0.06, mat(c)); m.position.y = h / 2; g.add(m);
    const pg = bx(0.12, 0.3, 0.14, mat('#c98a4a')); pg.position.y = 0.05; g.add(pg); scene.add(g); clothes.push(g); }); }

// ---------- casa (personas por el techo) ----------
function room2(x0, wall, floor, w = 16, d = 12, h = 7, ceil = '#f3efe6') { const g = room(x0, wall, floor, w, d, h);
  const c = new THREE.Mesh(new THREE.BoxGeometry(w + 1, 0.3, d + 4), mat(ceil)); c.position.set(0, h + 0.15, -d / 2 + 2); g.add(c); return g; }
const HX = 300;
{ const r = room2(HX, '#bfe3c8', '#9a6a40');
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(7, 5), mat('#d06a4a')); rug.rotation.x = -Math.PI / 2; rug.position.set(0, 0.06, -4.5); r.add(rug);
  const tb = bx(3.4, 0.25, 2.0, mat('#7a4a20')); tb.position.set(-1.5, 1.6, -5); r.add(tb); for (const [x, z] of [[-3, -5.8], [0, -5.8], [-3, -4.2], [0, -4.2]]) { const l = bx(0.2, 1.5, 0.2, mat('#7a4a20')); l.position.set(x, 0.75, z); r.add(l); }
  const vase = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.22, 0.7, 12), mat('#3f7fd9')); vase.position.set(-1.5, 2.05, -5); r.add(vase);
  const sofa = bx(4, 1.1, 1.6, mat('#6a5acd')); sofa.position.set(4, 0.55, -8); r.add(sofa); const sb = bx(4, 1.4, 0.4, mat('#5a4abd')); sb.position.set(4, 1.5, -8.8); r.add(sb);
  const pic = signMesh('HOGAR', '#fff3c0', '#7a4a20', 2.4, 1.2, 256, 128); pic.position.set(-4, 4.2, -9.75); r.add(pic);
  const L = new THREE.PointLight('#fff1d8', 9, 26, 1.2); L.position.set(0, 4, -2); r.add(L);
  const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.9, 0.7, 12, 1, true), mat('#ffd76a', { side: THREE.DoubleSide, emissive: '#ffb21a', emissiveIntensity: 0.4 })); lamp.position.set(-1.5, 2.6, -5); lamp.rotation.x = Math.PI; r.add(lamp); }
// ---------- panadería ----------
const BX = 540;
const loafM = mat('#d9a05b'), tapeM = new THREE.MeshStandardMaterial({ color: '#e8f4ff', transparent: true, opacity: 0.75, roughness: 0.2 });
function mkLoaf(tape = true) { const g = new THREE.Group(); const l = new THREE.Mesh(new THREE.CapsuleGeometry(0.3, 1.3, 4, 10), loafM); l.rotation.z = Math.PI / 2; l.castShadow = true; g.add(l);
  for (const a of [-0.5, 0.5]) { const c = bx(0.1, 0.04, 0.08, mat('#b07a3a')); c.position.set(a * 0.9, 0.29, 0); c.rotation.y = 0.6; g.add(c); }
  if (tape) for (const a of [-0.6, 0.6]) { const s = bx(1.1, 0.03, 0.2, tapeM); s.position.y = 0.32; s.rotation.y = a; g.add(s); const s2 = bx(0.2, 0.66, 0.66, tapeM); s2.position.x = a * 0.5; g.add(s2); }
  scene.add(g); return g; }
{ const r = room2(BX, '#f7e2b5', '#c9b8a0');
  const ct = bx(8, 1.6, 1.6, mat('#a0683a')); ct.position.set(0, 0.8, -5.5); r.add(ct); const top = bx(8.3, 0.15, 1.8, mat('#e8d8c0')); top.position.set(0, 1.67, -5.5); r.add(top);
  const sg = signMesh('PANADERÍA', '#8a4a1a', '#ffffff', 6, 1.3, 640, 140); sg.position.set(0, 5.2, -9.75); r.add(sg);
  const sh = bx(10, 0.2, 1.0, mat('#7a4a20')); sh.position.set(0, 3.2, -9.3); r.add(sh);
  const L = new THREE.PointLight('#fff1d8', 9, 26, 1.2); L.position.set(0, 4, -2); r.add(L); }
const loaves = []; for (let i = 0; i < 5; i++) { const l = mkLoaf(true); l.position.set(BX - 3 + i * 1.5, 2.06, -5.4 + (i % 2) * 0.3); l.rotation.y = (i % 2 ? 0.25 : -0.2); loaves.push(l); }
for (let i = 0; i < 4; i++) { const l = mkLoaf(false); l.position.set(BX - 4 + i * 2.4, 6.7, -3 - (i % 2) * 2.5); l.rotation.set(Math.PI, i, 0); }
for (let i = 0; i < 5; i++) { const l = mkLoaf(true); l.position.set(BX - 4 + i * 2, 3.62, -9.3); }

// ---------- colegio y cocina ----------
const CX = -300, KX = -420;
{ const r = room2(CX, '#ffe9a8', '#b08a60');
  const pz = new THREE.Mesh(new THREE.PlaneGeometry(6, 2.6), new THREE.MeshStandardMaterial({ map: cv(512, 220, g => { g.fillStyle = '#24563a'; g.fillRect(0, 0, 512, 220); g.fillStyle = '#ffffff'; g.font = '900 90px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('2 + 2 = 4', 256, 112); }) }));
  pz.position.set(0, 4.6, -9.75); r.add(pz);
  for (let i = 0; i < 6; i++) { const d = bx(2.2, 0.2, 1.4, mat('#c98a4a')); d.position.set(-4.4 + (i % 3) * 4.4, 1.6, -6 + Math.floor(i / 3) * 3.4); r.add(d); }
  const L = new THREE.PointLight('#fff1d8', 9, 26, 1.2); L.position.set(0, 5, -2); r.add(L); }
{ const r = room2(KX, '#cfe6ff', '#e8e0d0');
  const ct = bx(9, 1.7, 1.8, mat('#ffffff')); ct.position.set(0, 0.85, -7.5); r.add(ct);
  const L = new THREE.PointLight('#fff1d8', 9, 26, 1.2); L.position.set(0, 5, -2); r.add(L);
  const bm = mat('#e0a860'), fm = mat('#d63a3a'), lm = mat('#3ecf6a'); const N = 40;
  for (let i = 0; i < N; i++) { const c = i % 4, k = Math.floor(i / 4); const g = new THREE.Group(); g.position.set(-3.3 + c * 2.2, 1.95 + k * 0.62, -7.5);
    const a = bx(1.7, 0.22, 0.8, bm); g.add(a); const f = bx(1.6, 0.1, 0.75, k % 2 ? fm : lm); f.position.y = 0.16; g.add(f); const b = bx(1.7, 0.2, 0.8, bm); b.position.y = 0.3; g.add(b); g.rotation.y = (i * 0.37 % 0.3) - 0.15; r.add(g); }
  const sg = signMesh('40', '#ffd23f', '#1b1b2a', 1.6, 1.2, 200, 150); sg.position.set(3.5, 5.2, -9.75); r.add(sg); }

// ---------- pueblo al revés (encima del cielo) ----------
const SKY = 260, STX = 75;
const SKYT = new THREE.Group(); SKYT.position.set(STX, SKY, 0); SKYT.rotation.x = Math.PI; scene.add(SKYT);
{ const slab = bx(90, 4, 50, mat('#7cc45a')); slab.position.y = -2; SKYT.add(slab);
  const rd = new THREE.Mesh(new THREE.PlaneGeometry(90, 7), mat('#5b5d66')); rd.rotation.x = -Math.PI / 2; rd.position.y = 0.03; SKYT.add(rd);
  const dirt = bx(90.4, 1.2, 50.4, mat('#8a5a3a')); dirt.position.y = -3.6; SKYT.add(dirt);
  const cols = ['#ffd1a1', '#a8d8ea', '#f7a1c4', '#c7e9b0', '#ffe07a', '#d3b8ff', '#ffb3a7', '#9ec5ff'];
  [-33, -21, -9, 3, 15, 27, 39].forEach((x, i) => { for (const [z, rot] of [[-12, 0], [12, Math.PI]]) { const h = makeHouse({ x, z, rot, floors: 2 + (i + (z > 0)) % 2, wall: cols[(i * 2 + (z > 0)) % 8], fh, w: 8, d: 7, roof: roofs[(i + (z > 0)) % 5] }); SKYT.add(h.g); } });
  const lm = [mat('#3e9e4a', { flatShading: true }), mat('#58b84f', { flatShading: true })];
  for (let i = 0; i < 14; i++) { const x = -42 + i * 6.3, z = i % 2 ? -21 : 21; const t = bx(0.6, 3, 0.6, mat('#7a5230')); t.position.set(x, 1.5, z); SKYT.add(t); const l = new THREE.Mesh(new THREE.IcosahedronGeometry(2, 0), lm[i % 2]); l.position.set(x, 4.2, z); SKYT.add(l); }
  const st = signMesh('PUEBLO DE LOS NIÑOS PERDIDOS', '#ffffff', '#d63a3a', 16, 2, 1024, 128); st.position.set(-20, 4, -16); st.rotation.y = 0; SKYT.add(st);
  const sp = bx(0.3, 3.4, 0.3, mat('#7a5230')); sp.position.set(-20, 1.7, -16.2); SKYT.add(sp); }
SKYT.visible = false;
const ROPE_TOP = V(60, SKY, 8), ROPE_BOT = V(78, 0.5, 10);
const onRope = u => ROPE_BOT.clone().lerp(ROPE_TOP, u);

// ---------- personajes ----------
const hero = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const mom = makeChar({ shirt: '#4fb3ff', pants: '#2f4f8f', hair: 'long', hairColor: '#1b1410', lashes: true, scale: 0.74 });
const dad = makeChar({ shirt: '#e67e22', pants: '#333', hair: 'short', hairColor: '#4a3020', mustache: true, scale: 0.76 });
const tia = makeChar({ shirt: '#9b59b6', pants: '#9b59b6', hair: 'bun', hairColor: '#6b3f22', lashes: true, scale: 0.72 });
const baker = makeChar({ shirt: '#ffffff', pants: '#3a3a5a', hair: 'short', hairColor: '#6b3f22', mustache: true, scale: 0.78 });
{ const h = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.55, 0.9, 16), mat('#ffffff')); h.position.y = 1.85; baker.headG.add(h); const p = new THREE.Mesh(new THREE.SphereGeometry(0.78, 14, 10), mat('#ffffff')); p.position.y = 2.4; p.scale.y = 0.6; baker.headG.add(p);
  const tp = new THREE.Mesh(new THREE.TorusGeometry(0.35, 0.14, 8, 16), tapeM); tp.position.set(0, 0, 0.3); baker.handR.add(tp); }
const abuela = makeChar({ shirt: '#c06a9a', pants: '#c06a9a', hair: 'bun', hairColor: '#d9d9de', lashes: true, old: true, scale: 0.68 });
for (const lg of [abuela.legL, abuela.legR]) { const b = bx(1.15, 0.8, 1.5, mat('#2b2b30', { metalness: 0.5, roughness: 0.4 })); b.position.set(0, -1.8, 0.2); lg.add(b); }
const teacher = makeChar({ shirt: '#3ecf6a', pants: '#2f4f8f', hair: 'short', hairColor: '#888', mustache: true, scale: 0.78 });
const paper = signMesh('NOTICIAS', '#ffffff', '#1b1b2a', 2.0, 1.4, 256, 180); paper.position.set(0.9, 3.2, 1.1); tia.body.add(paper);
const shirts = ['#e74c3c', '#3498db', '#9b59b6', '#f1c40f', '#1abc9c', '#e67e22', '#34495e', '#8bc34a', '#00bcd4', '#795548', '#ff8ad8', '#ffd23f', '#5a7fa0', '#c0392b', '#2ecc71', '#ff9f1c'];
const hairs = ['#2b1a10', '#6b3f22', '#d9a441', '#111', '#a0522d', '#c0392b', '#888'];
const kids = shirts.map((s, i) => makeChar({ shirt: s, pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i % 4], hair: i % 3 === 0 ? 'long' : i % 4 === 1 ? 'cap' : 'short', capColor: ['#ff7a1a', '#2fb35a', '#3d6fb6'][i % 3], hairColor: hairs[i % 7], lashes: i % 3 === 0, scale: 0.54 + (i % 5) * 0.02 }));
const kidPuffs = kids.slice(0, 6).map(k => { const p = mkPuff(0.28); scene.remove(p); p.position.set(0, -0.1, 0.5); k.handR.add(p); p.visible = false; return p; });

// ---------- ayudas de esta historia ----------
const wpos = o => { o.updateWorldMatrix(true, false); return o.getWorldPosition(new THREE.Vector3()); };
function flipPut(ch, x, y, z, a, ps, face, t) { put(ch, x, y, z, 0, ps, face, t); ch.g.rotation.set(Math.PI, Math.PI - a, 0); }
const waist = ch => { ch.g.updateMatrixWorld(true); return ch.body.localToWorld(V(0, 2.0, 0)); };
function floatKid(ch, px, t, i, h = 7, face = 'happy', ps = 'armsUp') { const x = px + Math.sin(t * 1.3 + i) * 0.6, y = h + Math.sin(t * 1.7 + i * 2) * 0.45, z = PZ + 0.8 + Math.cos(t * 1.1 + i) * 0.5;
  put(ch, x, y, z, 0.4 * Math.sin(i * 1.7), ps, face, t + i); ch.g.rotation.z = Math.sin(t * 1.5 + i) * 0.12; rope(V(px, 1.85, PZ), waist(ch)); }
const KPOST = POSTS.filter(x => x !== 60);
function balloonKids(t, k = 1) { KPOST.forEach((px, i) => floatKid(kids[i], px, t, i, 0.3 + (5.7 + (i % 3) * 1.3) * k, ['happy', 'grin', 'smile'][i % 3])); }
function streetKids(t) { for (let i = 0; i < 7; i++) { const dir = i % 2 ? 1 : -1, x = 42 + i * 4.2 + dir * t * 1.4, z = 1.6 + (i % 3) * 1.3; put(kids[i], x, 0.05, z, dir * Math.PI / 2, i === 3 ? 'jump' : 'walk', ['happy', 'grin', 'smile'][i % 3], t + i); } }
const heroFloat = (t, h = 7.5, face = 'happy', ps = 'hold') => floatKid(hero, 60, t, 9, h, face, ps);
const skyOn = () => { setSky('day', [400, 2600]); SKYT.visible = true; sunBelow = true; hemi.groundColor.set('#eef4ff'); hemi.intensity = 1.3; };
const HC = at(HX), BC = at(BX), CC = at(CX), KC = at(KX);
const lostSpots = [[50, -1], [52.5, 1.8], [54, -2.6], [49, 3], [55.5, 0.3], [47, 0.6], [53, 4], [51, -3.6], [57, 3.4], [46, -2.2], [58, -2.4], [48.5, 4.6]];
function lostKids(t, n = 12, walk = 0, face = 'happy') { for (let i = 0; i < n; i++) { const [x, z] = lostSpots[i]; const xx = x + walk; flipPut(kids[i], xx, SKY - 0.05, z, facing(xx, z, 60, 1), walk ? 'walk' : (i % 3 ? 'wave' : 'cheer'), ['happy', 'grin', 'smile', 'shock'][i % 4], t + i * 0.4); } }

// ================= PLANOS =================
// 0 · En este pueblo, la gravedad...
shot(0, (lt, d, t) => { setSky('day'); setClock(2, 55 + lt); streetKids(t); badge('LA GRAVEDAD', '#bfe6ff', WT(0, 'gravedad'));
  cam(lt, d, V(46, 24, 34), V(49, 10, 19), V(52, 2, 0), V(53, 4, -3), 52); });
// 1 · cambia cada hora
shot(WT(0, 'cambia') - 0.1, (lt, d, t) => { setSky('day'); const h = (t * 9) % 12; setClock(Math.floor(h), (h % 1) * 60); fx.pop = WT(0, 'cambia'); badge('CAMBIA CADA HORA', '#ffd23f', WT(0, 'hora'));
  cam(lt, d, V(CKX + 2.2, CKY + 1.6, CKZ + 8.5), V(CKX + 1.0, CKY + 1.4, CKZ + 6.2), V(CKX, CKY + 1.3, CKZ), V(CKX, CKY + 1.3, CKZ), 46); });
// 2 · a las tres en punto
shot(LS(1) - 0.1, (lt, d, t) => { setSky('day'); const T3 = WT(1, 'tres'); setClock(3, t < T3 ? 59 : 0); const k = Ez.out(clamp((t - T3) / 0.9)); balloonKids(t, k); fx.ding = T3; badge('3:00', '#ff5050', T3);
  cam(lt, d, V(53, 2.0, 15), V(53.5, 2.6, 13.5), V(55, 3.5, 4), V(56, 6.5, 4), 52); });
// 3 · todo el pueblo camina por el techo
shot(WT(1, 'todo') - 0.1, (lt, d, t) => { setSky('day'); flipPut(dad, HX - 1.8 + lt * 1.6, 7, -4.2, Math.PI / 2, 'walk', 'happy', t); flipPut(tia, HX + 2.5, 7, -6, 0.2, 'hold', 'smile', t);
  badge('POR EL TECHO', '#ffd23f', WT(1, 'techo'));
  cam(lt, d, HC(4, 1.8, 5), HC(3, 2.0, 4), HC(-0.5, 4.6, -5), HC(-0.2, 4.8, -5), 58); });
// 4 · los niños vamos atados
shot(LS(2) - 0.1, (lt, d, t) => { setSky('day'); setClock(3, 2); balloonKids(t); badge('ATADOS CON CUERDA', '#ffffff', WT(2, 'cuerda'));
  cam(lt, d, V(47, 1.4, 13), V(48, 1.6, 12), V(46, 6.5, 5), V(47, 7.5, 5), 55); });
// 5 · como globos
shot(WT(2, 'como') - 0.1, (lt, d, t) => { setSky('day'); balloonKids(t); heroFloat(t); fx.pop = WT(2, 'globos'); badge('COMO GLOBOS', '#ff8ab0', WT(2, 'globos'));
  cam(lt, d, V(78, 9, 24), V(73, 8.5, 22), V(57, 6, 4), V(56, 6.5, 4), 52); });
// 6 · el panadero
shot(LS(3) - 0.1, (lt, d, t) => { setSky('day'); flipPut(baker, BX + 0.5 - lt * 0.8, 7, -3.4, -Math.PI / 2, 'walk', 'happy', t); badge('EL PANADERO', '#f7e2b5', WT(3, 'panadero'));
  cam(lt, d, BC(3.6, 2.4, 5.2), BC(2.6, 2.6, 4.2), BC(0, 3.8, -4.5), BC(-0.3, 4.0, -4.5), 52); });
// 7 · pega las barras de pan con celo
shot(WT(3, 'barras') - 0.15, (lt, d, t) => { setSky('day'); flipPut(baker, BX - 1.2, 7, -4.0, 0.3, 'hold', 'grin', t); fx.pop = WT(3, 'celo'); badge('CON CELO', '#bfe6ff', WT(3, 'celo'));
  cam(lt, d, BC(1.4, 3.6, -1.2), BC(1.0, 3.2, -2.0), BC(-0.2, 1.9, -5.4), BC(-0.2, 2.0, -5.4), 48); });
// 8 · y los perros salen a pasear con casco
shot(LS(4) - 0.1, (lt, d, t) => { setSky('day'); const y = 4.05 + Math.abs(Math.sin(t * 4)) * 0.35; putDog(LPX + 1.4, y, LPZ + 0.2, 0.5, t, false, 0.75); dog.g.rotation.z = Math.sin(t * 3) * 0.15;
  rope(V(LPX, 1.2, LPZ + 0.15), wpos(dog.head).add(V(0, -0.5, -0.4)), 0.05); fx.boom = WT(4, 'casco'); badge('CON CASCO', '#ff5050', WT(4, 'casco'));
  cam(lt, d, V(LPX + 4.5, 4.0, LPZ + 8.5), V(LPX + 3.5, 4.6, LPZ + 7.0), V(LPX + 1.2, 5.0, LPZ), V(LPX + 1.2, 5.3, LPZ), 50); });
// 9 · y mi abuela tiende la ropa en el suelo
shot(LS(5) - 0.1, (lt, d, t) => { setSky('day'); clothes.forEach((c, i) => c.rotation.z = Math.sin(t * 3 + i) * 0.15); put(abuela, TDX + 4.6, 0.3, TDZ + 1.2, -0.6, 'hold', 'smile', t);
  badge('LA ROPA EN EL SUELO', '#ffffff', WT(5, 'suelo'));
  cam(lt, d, V(TDX + 3, 3.2, TDZ + 14), V(TDX + 2.6, 3.0, TDZ + 12.5), V(TDX + 2.4, 1.8, TDZ), V(TDX + 2.6, 1.9, TDZ), 50); });
// 10 · yo nunca me suelto
shot(LS(6) - 0.1, (lt, d, t) => { setSky('day'); balloonKids(t); heroFloat(t, 7.2, 'determined'); badge('YO NUNCA ME SUELTO', '#ffd23f', WT(6, 'suelto'));
  cam(lt, d, V(62.5, 6.4, 13.5), V(61.6, 7.0, 12), V(60, 8.6, 5.8), V(60, 8.8, 5.8), 50); });
// 11 · mi madre dice
shot(WT(6, 'mi') - 0.1, (lt, d, t) => { setSky('day'); put(mom, 48, 0.3, -8.4, 0, 'pointFwd', 'meh', t); badge('MI MADRE', '#4fb3ff', WT(6, 'madre'));
  faceCam(lt, d, mom, 48, 0.3, -8.4, 0, 4.8, 4.1, 0.8, 48, -0.4); });
// 12 · los niños que se sueltan no vuelven
shot(WT(6, 'los') - 0.1, (lt, d, t) => { night(); rope(V(44, 1.85, PZ), V(44.3 + Math.sin(t * 2) * 0.2, 4.6, PZ + 0.3)); badge('NO VUELVEN', '#9db0ff', WT(6, 'vuelven'));
  cam(lt, d, V(46.5, 1.4, 8.8), V(46, 1.2, 8.2), V(44, 3, 5), V(44, 14, 2), 52); });
// 13 · ¡agárrate fuerte, cariño!
shot(LS(7) - 0.15, (lt, d, t) => { setSky('day'); put(mom, 48, 0.3, -8.4, 0, 'point', 'determined', t); badge('¡AGÁRRATE FUERTE!', '#ffffff', LS(7) + 0.1);
  faceCam(lt, d, mom, 48, 0.3, -8.4, 0, 4.0, 3.5, -0.6, 48, -0.4); });
// 14 · pero ayer, a las tres
shot(LS(8) - 0.1, (lt, d, t) => { setSky('day'); setClock(3, 0); balloonKids(t); heroFloat(t, 7.4, 'happy'); badge('AYER, A LAS TRES', '#ff5050', WT(8, 'tres'));
  cam(lt, d, V(65, 5.5, 15), V(64, 6, 13.5), V(57, 7.5, 1), V(58, 7.8, 2), 52); });
// 15 · mi cuerda se rompió
shot(WT(8, 'mi') - 0.1, (lt, d, t) => { setSky('day'); const Ts = WT(8, 'rompio') + 0.1, u = Math.max(0, t - Ts);
  const x = 60, y = 7.4 + u * u * 5 + u * 2, z = PZ + 1.0;
  put(hero, x, y, z, 0.2, u > 0 ? 'scared' : 'hold', u > 0 ? 'shock' : 'meh', t); const w = waist(hero);
  if (u <= 0) rope(V(60, 1.85, PZ), w); else { rope(V(60, 1.85, PZ), V(60.2, 1.85 + 3 - u * 4, PZ + 0.4)); rope(w, w.clone().add(V(0.2, -2.5, -0.2))); burst(t, Ts, 60, w.y - 2.6, PZ + 0.6, 2); }
  fx.boom = Ts; badge('¡CRAC!', '#ff5050', Ts); shake = u > 0 && u < 0.3 ? 0.08 : 0;
  cam(lt, d, V(62.5, 6.2, 11), V(62.2, 6.6, 10.2), V(60, 6.4, 5.5), V(60, 7.6, 5.5), 50); });
// 16 · y empecé a caer... hacia el cielo
shot(LS(9) - 0.1, (lt, d, t) => { setSky('day'); balloonKids(t); const y = 14 + lt * 14; put(hero, 60, y, PZ + 1, 0, 'scared', 'shock', t); hero.g.rotation.x = -Math.PI / 2 + 0.3;
  badge('HACIA EL CIELO', '#bfe6ff', WT(9, 'cielo'));
  cam(lt, d, V(60.5, 52, 12), V(60.5, 56, 12), V(60, y, PZ), V(60, 0, PZ - 6), 50); });
// 17 · pasé las nubes
shot(LS(10) - 0.1, (lt, d, t) => { setSky('day', [200, 1200]); const y = 92 + lt * 9; put(hero, 60, y, PZ, 0.3, 'scared', 'shock', t);
  badge('LAS NUBES', '#ffffff', WT(10, 'nubes'));
  cam(lt, d, V(66, 92.5, 16), V(66, 92.5 + d * 9, 16), V(60, 94, PZ), V(60, 94 + d * 9, PZ), 52, Ez.lin); });
// 18 · pasé a un pájaro muy confundido
shot(WT(10, 'pase', 2) - 0.1, (lt, d, t) => { setSky('day', [200, 1200]); const y = 140 + lt * 2.5; put(hero, 60, y, PZ, 0.6, 'scared', 'shock', t);
  bird.visible = true; bird.position.set(63.2, y + 2.4, PZ + 0.4); bird.rotation.set(0, -Math.PI / 2 + 0.4, 0); bird.wings.forEach((w, i) => w.rotation.z = (i ? 1 : -1) * Math.sin(t * 22) * 0.7);
  qs.forEach((q, i) => { q.visible = true; q.position.set(62.8 + i * 0.7, y + 4.2 + Math.sin(t * 5 + i) * 0.2, PZ + 0.4); q.scale.setScalar(0.9 - i * 0.2); });
  badge('UN PÁJARO CONFUNDIDO', '#4fb3ff', WT(10, 'confundido'));
  cam(lt, d, V(62, y + 3, PZ + 12), V(61.8, y + 3.2, PZ + 10.5), V(61.4, y + 2.6, PZ), V(61.4, y + 2.8, PZ), 50); });
// 19 · cuando pensaba que acabaría en el espacio
shot(LS(11) - 0.1, (lt, d, t) => { setSky('space', null); props.moon.visible = true; props.moon.position.set(-400, 900, -1600); const y = 200 + lt * 5; put(hero, 60, y, PZ, 0, 'scared', 'scared', t);
  badge('¿EL ESPACIO?', '#c6c1ff', WT(11, 'espacio'));
  cam(lt, d, V(63, y - 7, PZ + 9), V(62.5, y - 5, PZ + 8), V(60, y + 3, PZ), V(60, y + 4, PZ - 2), 55); });
// 20 · choqué contra algo duro
shot(WT(11, 'choque') - 0.1, (lt, d, t) => { skyOn(); const Tc = WT(11, 'choque') + 0.15, hit = SKY - 0.25 - 5.3 * 0.62;
  const y = t < Tc ? hit - (Tc - t) * 7 : hit; put(hero, 60, y, 1, 0.2, t < Tc ? 'armsUp' : 'scared', t < Tc ? 'shock' : 'meh', t);
  if (t > Tc) { floaters(glints, t, 60, y + 3.2, 1, 0, 0, 0.9, 0.7, 0.4); hero.g.scale.set(0.62 * 1.08, 0.62 * 0.92, 0.62 * 1.08); shake = t - Tc < 0.35 ? 0.1 : 0; }
  fx.boom = Tc; badge('¡PLONK!', '#ffd23f', Tc);
  cam(lt, d, V(68, 253.5, 5), V(67.2, 253.8, 4.6), V(60, 256.8, 1), V(60, 257.0, 1), 52); });
// 21 · era un suelo
shot(LS(12) - 0.1, (lt, d, t) => { skyOn(); flipPut(hero, 60, SKY - 0.05, 1, 0.3, 'idle', 'shock', t); badge('UN SUELO', '#7cc45a', WT(12, 'suelo'));
  cam(lt, d, V(63, 254.8, 6.5), V(62.2, 254.6, 5.6), V(60, 257.2, 1), V(60, 257.4, 1), 50); });
// 22 · encima del cielo hay otro pueblo, al revés
shot(WT(12, 'encima') - 0.1, (lt, d, t) => { skyOn(); flipPut(hero, 60, SKY - 0.05, 1, 0.3, 'idle', 'shock', t); lostKids(t, 12);
  badge('OTRO PUEBLO AL REVÉS', '#ffd23f', WT(12, 'reves'));
  cam(lt, d, V(84, 200, 95), V(80, 214, 72), V(72, 252, 0), V(70, 254, 0), 55); });
// 23 · y estaba lleno de niños
shot(LS(13) - 0.1, (lt, d, t) => { skyOn(); flipPut(hero, 60, SKY - 0.05, 1, -1.3, 'idle', 'shock', t); lostKids(t, 6, 1.2 * Math.min(1, lt));
  badge('LLENO DE NIÑOS', '#ffd23f', WT(13, 'ninos'));
  cam(lt, d, V(64, 254.8, 6.5), V(63, 255, 5.8), V(54, 257.4, 0), V(54, 257.4, 0), 50); });
// 24 · todos los niños perdidos
shot(WT(13, 'todos') - 0.1, (lt, d, t) => { skyOn(); flipPut(hero, 60, SKY - 0.05, 1, -1.3, 'idle', 'meh', t); lostKids(t, 12);
  badge('NIÑOS PERDIDOS', '#ff8ab0', WT(13, 'perdidos'));
  cam(lt, d, V(70, 253.5, 5), V(68, 254, 4.2), V(52, 256.5, 0), V(52, 256.8, 0), 52); });
// 25 · ¡por fin, uno nuevo! ¿traes cuerda?  (cámara girada: el niño se ve derecho)
shot(LS(14) - 0.15, (lt, d, t) => { skyOn(); flipUp = true; flipPut(kids[3], 57, SKY - 0.05, 1.5, 0, 'wave2', 'grin', t); flipPut(hero, 59.6, SKY - 0.05, -0.3, -0.9, 'idle', 'meh', t);
  const sc = kids[3].g.scale.y, hy = SKY - 4.66 * sc; badge('¿TRAES CUERDA?', '#ffffff', WT(14, 'cuerda'));
  cam(lt, d, V(57.6, hy + 0.1, 1.5 + 5.6), V(57.5, hy + 0.1, 1.5 + 4.8), V(57, hy + 0.85 * sc, 1.5), V(57, hy + 0.85 * sc, 1.5), 46); });
// 26 · llevaban años allí
shot(LS(15) - 0.1, (lt, d, t) => { skyOn(); lostKids(t, 12); for (let i = 0; i < 6; i++) { kidPuffs[i].visible = true; pose(kids[i], 'idle', t); kids[i].armR.rotation.x = -2.0 - Math.abs(Math.sin(t * 6 + i)) * 0.3; }
  badge('AÑOS ALLÍ ARRIBA', '#ffffff', WT(15, 'anos'));
  cam(lt, d, V(66, 253.5, 5.5), V(64.5, 253.8, 5), V(51, 257, 0), V(51, 257, 0), 50); });
// 27 · comiendo nubes
shot(WT(15, 'comiendo') - 0.1, (lt, d, t) => { skyOn(); flipUp = true; flipPut(kids[4], 55.5, SKY - 0.05, 0.5, 0, 'idle', 'grin', t); kidPuffs[4].visible = true; kids[4].armR.rotation.x = -2.2 - Math.abs(Math.sin(t * 7)) * 0.35;
  const sc = kids[4].g.scale.y, hy = SKY - 4.66 * sc; fx.pop = WT(15, 'nubes'); badge('COMIENDO NUBES', '#ffffff', WT(15, 'nubes'));
  cam(lt, d, V(56.4, hy + 0.2, 0.5 + 6.0), V(56.2, hy + 0.2, 0.5 + 5.0), V(55.5, hy + 0.75 * sc, 0.5), V(55.5, hy + 0.75 * sc, 0.5), 46); });
// 28 · y esperando a que alguien los bajara
shot(WT(15, 'esperando') - 0.1, (lt, d, t) => { skyOn(); for (let i = 0; i < 6; i++) flipPut(kids[i], 32.5 + (i % 2) * 1.4, SKY - 0.05, -6 + i * 2.4, -Math.PI / 2, 'idle', 'sad', t + i);
  badge('ESPERANDO', '#9fd6ff', WT(15, 'esperando'));
  cam(lt, d, V(19, 254.5, 6), V(20, 254.2, 4.5), V(33, 256.3, 0), V(33, 256.4, 0), 58); });
// 29 · así que atamos todas sus cuerdas rotas
shot(LS(16) - 0.1, (lt, d, t) => { skyOn(); flipUp = true; const row = [kids[0], kids[1], hero, kids[2], kids[5]];
  row.forEach((c, i) => flipPut(c, 56 + i * 1.7, SKY - 0.05, 0, 0, 'hold', i === 2 ? 'determined' : 'grin', t + i));
  for (let i = 0; i < row.length - 1; i++) { const a = wpos(row[i].handR), b = wpos(row[i + 1].handR); rope(a, b, 0.06); }
  badge('ATAMOS LAS CUERDAS', '#ffd23f', WT(16, 'cuerdas'));
  cam(lt, d, V(59.4, 257.2, 7.4), V(59.4, 257.4, 6.6), V(59.4, 257.6, 0), V(59.4, 257.6, 0), 50); });
// 30 · en una muy larga
shot(WT(16, 'una') - 0.1, (lt, d, t) => { skyOn(); setSky('day', [600, 3000]); const k = Ez.io(clamp(lt / d)); const end = ROPE_TOP.clone().lerp(ROPE_BOT, k); rope(ROPE_TOP, end, 0.3);
  lostKids(t, 8); badge('UNA MUY LARGA', '#ffd23f', WT(16, 'larga'));
  const e0 = ROPE_TOP.clone().lerp(ROPE_BOT, 0.05), e1 = ROPE_TOP.clone().lerp(ROPE_BOT, 0.95);
  cam(lt, d, e0.clone().add(V(30, 0, 55)), e1.clone().add(V(30, 6, 55)), e0, e1, 55); });
// 31 · y a las cuatro
shot(LS(17) - 0.1, (lt, d, t) => { setSky('day'); const T4 = WT(17, 'cuatro'); setClock(t < T4 ? 3 : 4, t < T4 ? 59 : 0); rope(ROPE_TOP, ROPE_BOT, 0.14); balloonKids(t, 1 - Ez.out(clamp((t - T4) / 0.8)));
  fx.ding = T4; badge('4:00', '#3ecf6a', T4);
  cam(lt, d, V(54.2, 2.2, 8.8), V(54, 2.6, 8.0), V(52, 8.0, -6.2), V(52, 8.4, -6.2), 52); });
// 32 · cuando la gravedad volvió a cambiar, bajamos todos juntos
shot(WT(17, 'cuando') - 0.1, (lt, d, t) => { setSky('day', [400, 2600]); SKYT.visible = true; rope(ROPE_TOP, ROPE_BOT, 0.14); const list = [hero, ...kids.slice(0, 9)];
  const um = u0 => 0.22 - u0; let mid;
  list.forEach((c, i) => { const u = Math.max(0.004, 0.24 - lt * 0.05 - i * 0.012); const p = onRope(u); put(c, p.x - 0.5, p.y - 3.8 * c.g.scale.y, p.z + 0.3, -0.4, 'hang', i ? 'grin' : 'happy', t + i); if (i === 4) mid = p; });
  badge('TODOS JUNTOS', '#ffd23f', WT(17, 'juntos'));
  const a = onRope(0.2), b = onRope(0.2 - d * 0.05); cam(lt, d, a.clone().add(V(14, -4, 20)), b.clone().add(V(14, -4, 20)), a, b, 52, Ez.lin); });
// 33 · aterrizamos en la plaza, uno encima de otro
const pile = [[0, 0, 0, 1.4], [1.8, 0, 0.6, -1.5], [-1.8, 0, 0.4, 1.6], [0.6, 1.1, 0.2, -1.4], [-0.9, 1.1, 0.5, 1.3], [1.4, 2.0, 0.3, 1.5], [-0.4, 2.1, 0.7, -1.6], [0.5, 3.0, 0.4, 1.4], [-1.2, 3.1, 0.2, -1.2], [0.1, 3.9, 0.5, 0]];
shot(LS(18) - 0.1, (lt, d, t) => { setSky('day'); rope(ROPE_TOP, ROPE_BOT, 0.14); const list = [...kids.slice(0, 9), hero];
  list.forEach((c, i) => { const [x, y, z, rz] = pile[i]; const td = LS(18) + i * 0.12, fall = Math.max(0, td + 0.25 - t) * 30; const last = i === 9;
    put(c, 80 + x, 0.3 + y + fall, 13 + z, last ? 0 : 0.3, last ? 'cheer' : 'idle', ['grin', 'shock', 'happy', 'meh'][i % 4], t); if (!last) c.g.rotation.z = rz; });
  fx.boom = LS(18) + 0.3; badge('UNO ENCIMA DE OTRO', '#ffd23f', WT(18, 'encima'));
  cam(lt, d, V(84, 4.2, 26), V(83, 4.6, 24), V(80, 3, 13), V(80, 3.2, 13), 50); });
// 34 · ¿y todos estos niños?
shot(LS(19) - 0.15, (lt, d, t) => { setSky('day'); put(mom, 80, 0.3, 19, 0, 'scared', 'shock', t); const list = [...kids.slice(0, 9), hero];
  list.forEach((c, i) => { const [x, y, z, rz] = pile[i]; put(c, 80 + x, 0.3 + y, 13 + z, 0.3, i === 9 ? 'wave' : 'idle', 'grin', t); if (i < 9) c.g.rotation.z = rz; });
  badge('¿Y TODOS ESTOS NIÑOS?', '#ffffff', LS(19) + 0.1);
  faceCam(lt, d, mom, 80, 0.3, 19, 0, 4.4, 3.8, 0.9, 48, -0.4); });
// 35 · ahora en el colegio no cabemos
shot(LS(20) - 0.1, (lt, d, t) => { setSky('day'); put(teacher, CX - 5.6, 0.05, -7.5, 0.5, 'scared', 'shock', t);
  const list = [hero, ...kids]; list.forEach((c, i) => { const x = CX - 4.4 + (i % 6) * 1.8, z = -6.5 + Math.floor(i / 6) * 2.2, y = 1.7 * (i % 4 === 3 ? 1 : 0); put(c, x, 0.05 + y, z, 0, i % 3 ? 'idle' : 'armsUp', ['grin', 'happy', 'meh', 'smile'][i % 4], t + i); });
  badge('NO CABEMOS', '#ff5050', WT(20, 'cabemos'));
  cam(lt, d, CC(2.5, 4.4, 4), CC(1.5, 4.0, 2.8), CC(-0.5, 2.5, -5.5), CC(-0.5, 2.6, -5.5), 52); });
// 36 · mi madre hace cuarenta bocadillos al día
shot(WT(20, 'y') - 0.1, (lt, d, t) => { setSky('day'); put(mom, KX + 3.8, 0.05, -5.2, -0.4, 'hold', 'meh', t); fx.ding = WT(20, 'cuarenta'); badge('40 BOCADILLOS', '#ffd23f', WT(20, 'cuarenta'));
  cam(lt, d, KC(2.8, 4.4, 4.5), KC(2.0, 4.0, 3.2), KC(0, 3.4, -7), KC(0.2, 3.4, -7), 52); });
// 37 · dale like y suscríbete
shot(LS(21) - 0.1, (lt, d, t) => { setSky('day'); setClock(2, 50); put(hero, 60, 0.3, PZ + 1.3, 0, 'wave', 'happy', t); rope(V(60, 1.85, PZ), waist(hero));
  fx.sub = WT(21, 'suscribete');
  cam(lt, d, V(61.2, 3.4, 14), V(60.9, 3.1, 12.4), V(60, 2.5, 6), V(60, 2.5, 6), 50); });
// 38 · y átate fuerte, que son casi las tres
shot(WT(21, 'atate') - 0.1, (lt, d, t) => { setSky('day'); setClock(2, 59); put(hero, 60, 0.3, PZ + 1.3, 0.35, 'hold', 'determined', t); hero.body.rotation.x = Math.sin(t * 9) * 0.05;
  rope(V(60, 1.85, PZ), waist(hero)); rope(waist(hero).add(V(-0.5, 0, 0.6)), waist(hero).add(V(0.5, 0, 0.6)), 0.09); badge('¡CASI LAS TRES!', '#ff5050', WT(21, 'tres'));
  cam(lt, d, V(63.5, 3.6, 15.5), V(62.5, 3.4, 14), V(56.5, 4.6, 2), V(56.5, 4.8, 2), 50); });

S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);

// ---------- subtítulos ----------
const KEY = new Set(['pueblo','gravedad','hora','tres','techo','ninos','atados','cuerda','globos','panadero','pan','celo','perros','casco','abuela','ropa','suelo','suelto','madre','sueltan','vuelven','agarrate','fuerte','rompio','cielo','nubes','pajaro','confundido','espacio','duro','reves','perdidos','nuevo','anos','esperando','cuerdas','larga','cuatro','juntos','plaza','encima','colegio','cabemos','cuarenta','bocadillos','like','suscribete','atate']);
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
  chars.forEach(c => { c.g.visible = false; c.g.scale.setScalar(c.o.scale || 0.75); c.body.rotation.set(0, 0, 0); c.body.position.set(0, 0, 0); c.headG.rotation.set(0, 0, 0); });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon', 'tinySign', 'tooth', 'dentSign']) if (props[k]) props[k].visible = false;
  for (const l of [zs, glints, sparks, ropes, qs, kidPuffs]) l.forEach(m => m.visible = false);
  guau.visible = false; dog.g.visible = false; bird.visible = false; SKYT.visible = false; setClock(2, 50);
  fill.intensity = 0; tower.set(0); shake = 0; fx = {}; flipUp = false; sunBelow = false; camera.far = 30000;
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
