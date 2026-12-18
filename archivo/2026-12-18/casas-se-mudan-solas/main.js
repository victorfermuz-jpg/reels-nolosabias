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
// ---------- casas con patas ----------
const L = 3.2; // largo de las patas
const brickT = cv(64, 128, g => { g.fillStyle = '#b5523b'; g.fillRect(0, 0, 64, 128); g.strokeStyle = '#e8c9a8'; g.lineWidth = 3;
  for (let y = 0; y <= 128; y += 16) { g.beginPath(); g.moveTo(0, y); g.lineTo(64, y); g.stroke(); const o = (y / 16) % 2 ? 16 : 0;
    for (let x = o; x < 64; x += 32) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 16); g.stroke(); } } });
const brickM = new THREE.MeshStandardMaterial({ map: brickT, roughness: 0.9 });
const LEGGED = [];
function legify(h) {
  const wr = new THREE.Group(); wr.rotation.order = 'YXZ'; scene.add(wr);
  h.home = [h.g.position.x, h.g.position.z, h.g.rotation.y];
  wr.add(h.g); h.g.position.set(0, 0, 0); h.g.rotation.set(0, 0, 0); h.wr = wr; h.legs = [];
  const lw = Math.min(1.5, h.w * 0.18);
  for (const [sx, sz, ph] of [[-1, -1, 0], [1, 1, 0], [1, -1, Math.PI], [-1, 1, Math.PI]]) {
    const p = new THREE.Group(); p.position.set(sx * (h.w / 2 - lw * 0.7), 0, sz * (h.d / 2 - lw * 0.7)); h.g.add(p);
    const b = bx(lw, L, lw, brickM); b.position.y = -L / 2; p.add(b);
    const foot = bx(lw * 1.25, 0.35, lw * 1.6, mat('#7a3a2a')); foot.position.set(0, -L + 0.17, 0.2); p.add(foot);
    p.ph = ph; h.legs.push(p);
  }
  LEGGED.push(h); return h;
}
function hpos(h, x, z, ry, k = 0, t = 0, walk = 0, sp = 7) {
  h.wr.visible = true; h.wr.position.set(x, 0, z); h.wr.rotation.set(h.wr.rotation.x, ry, 0);
  const bob = walk ? Math.abs(Math.sin(t * sp)) * 0.35 * walk : 0;
  h.g.position.y = L * k + bob; h.wr.rotation.z = walk ? Math.sin(t * sp) * 0.035 * walk : 0;
  h.legs.forEach(p => { p.visible = k > 0.01; p.scale.y = Math.max(0.01, k); p.rotation.x = walk ? Math.sin(t * sp + p.ph) * 0.45 * walk : 0; });
}
const home = h => hpos(h, ...h.home);
// mi casa (casa del protagonista): vive en la acera sur (x=42), cada noche se va a la esquina oeste
HS[42].g.visible = false; HS[30].g.visible = false;
const HH = legify(makeHouse({ x: 42, z: 12.5, rot: Math.PI, floors: 2, wall: '#ffe07a', roof: '#c94b4b', w: 7, d: 6.5, fh: 3.6, cols: 2, door: '#3d6fb6' }));
const HTOP = 7.2 + 2.6; // altura del pico del tejado
const CORNER = [-76, -11, 0];
// casita vieja de la esquina
const CVX = -87, CVZ = -11;
const CV = makeHouse({ x: CVX, z: CVZ, floors: 1, wall: '#c9b49a', roof: '#6a4a3a', w: 6, d: 6, fh: 3.8, cols: 2, door: '#5a3a22' });
const glowM = new THREE.MeshBasicMaterial({ color: '#ffd76a' });
const cvWin = [-1.5, 1.5].map(x => add(new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.45), glowM), CVX + x, 1.93, CVZ + 3.07));
const cvLight = add(new THREE.PointLight('#ffb84a', 0, 16, 1.4), CVX, 2.4, CVZ + 4.5);
// ventana encendida de la casa de la calle Mayor
const winA = add(new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.62), glowM), 14, 6.34, -9.44);
const mayorSign = new THREE.Group(); { const p = bx(0.25, 3.4, 0.25, mat('#555')); p.position.y = 1.7; mayorSign.add(p);
  const s = signMesh('CALLE MAYOR', '#2f6fd6', '#ffffff', 3.2, 0.8); s.position.y = 3.5; mayorSign.add(s); } add(mayorSign, 16.5, 0.3, -6.4);
// vecinos nuevos (casas que cambian en el sitio x=30)
const NB = [['#ff9fb0', '#2f8a5a'], ['#9fe0c9', '#8a4fb3'], ['#ffb36b', '#3d6fb6']].map(([w, r]) => makeHouse({ x: 30, z: 13, rot: Math.PI, floors: 2, wall: w, roof: r, w: 7, d: 6.5, fh: 3.8 }));
// otras casas que andan
[HN[-12], HN[12], HS[-6], HN[36], HS[-30]].forEach(legify);
// solar vacío (cuando la casa ya no estaba)
const lot = add(bx(7.4, 0.15, 6.9, mat('#9a948a')), 42, 0.07, 12.5);
// cuerdas y ancla
function seg(a, b, r, m) { const d = b.clone().sub(a); const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, d.length(), 6), m);
  c.position.copy(a).add(b).multiplyScalar(0.5); c.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); c.castShadow = true; scene.add(c); return c; }
function V3(x, y, z) { return new THREE.Vector3(x, y, z); }
const ropeM = mat('#e0c08a');
const pegs = [[35.5, 8.2], [48.5, 8.2], [35.5, 16.8], [48.5, 16.8]];
const ropes = new THREE.Group(); scene.add(ropes); const stubs = new THREE.Group(); scene.add(stubs);
pegs.forEach(([x, z]) => { const pg = bx(0.35, 0.9, 0.35, mat('#7a5230')); pg.position.set(x, 0.45, z); ropes.add(pg);
  const tx = x < 42 ? 38.5 : 45.5, tz = z < 12.5 ? 9.25 : 15.75; const r = seg(V3(x, 0.8, z), V3(tx, 4.2, tz), 0.15, ropeM); ropes.add(r);
  const pg2 = pg.clone(); stubs.add(pg2); const s = seg(V3(x, 0.8, z), V3(x + (tx - x) * 0.25, 1.4, z + (tz - z) * 0.2), 0.09, ropeM); stubs.add(s); });
// cuerdas: que también se vean pegadas a la fachada
const anchor = new THREE.Group(); { const am = mat('#55585f', { metalness: 0.5, roughness: 0.4 });
  const sh = bx(0.45, 3.4, 0.45, am); sh.position.y = 1.9; anchor.add(sh); const cb = bx(2.2, 0.38, 0.38, am); cb.position.y = 3.0; anchor.add(cb);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.12, 8, 16), am); ring.position.y = 3.95; anchor.add(ring);
  for (const s of [-1, 1]) { const a = bx(1.7, 0.42, 0.42, am); a.position.set(s * 0.75, 0.55, 0); a.rotation.z = s * 0.55; anchor.add(a);
    const tip = new THREE.Mesh(new THREE.ConeGeometry(0.35, 0.8, 4), am); tip.position.set(s * 1.55, 1.15, 0); anchor.add(tip); }
  anchor.traverse(m => { if (m.isMesh) m.castShadow = true; }); scene.add(anchor); }
const chainM = mat('#777b84', { metalness: 0.5 });
let chain = null;
function drawChain(a, b) { if (chain) { scene.remove(chain); chain.geometry.dispose(); } chain = seg(a, b, 0.12, chainM); }
// tuba
const tuba = new THREE.Group(); { const gm = mat('#e8b83a', { metalness: 0.6, roughness: 0.3 });
  const coil = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.2, 10, 24), gm); coil.position.set(0.1, 3.0, 0.95); tuba.add(coil);
  const bell = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.28, 1.5, 20, 1, true), new THREE.MeshStandardMaterial({ color: '#e8b83a', metalness: 0.6, roughness: 0.3, side: THREE.DoubleSide }));
  bell.position.set(0.75, 4.5, 0.85); bell.rotation.z = -0.25; tuba.add(bell);
  const tube = bx(0.16, 1.4, 0.16, gm); tube.position.set(-0.35, 4.0, 1.0); tube.rotation.z = 0.5; tuba.add(tube); tuba.visible = false; }
// paquete, maleta
const parcel = bx(1.1, 0.8, 0.8, mat('#c9955a')); { const tp = bx(1.12, 0.82, 0.18, mat('#e8d9a8')); parcel.add(tp); } parcel.position.set(0, -2.0, 0.55); parcel.visible = false;
const mkCase = () => { const s = bx(1.3, 0.95, 0.42, mat('#8a4a2a')); const hd = bx(0.5, 0.15, 0.12, mat('#3a2a1a')); hd.position.y = 0.55; s.add(hd); return s; };
const suit = mkCase(); suit.position.set(0, -0.75, 0); suit.visible = false;
const suit2 = mkCase(); scene.add(suit2); suit2.visible = false;
// sprites: notas musicales y zetas
const noteT = cv(128, 128, g => { g.fillStyle = '#1b1b2a'; g.strokeStyle = '#ffffff'; g.lineWidth = 8;
  g.beginPath(); g.ellipse(46, 96, 24, 18, -0.4, 0, 7); g.stroke(); g.fill(); g.fillRect(62, 20, 10, 78); g.strokeRect(62, 20, 10, 78);
  g.beginPath(); g.moveTo(72, 20); g.quadraticCurveTo(110, 40, 100, 70); g.lineWidth = 12; g.strokeStyle = '#1b1b2a'; g.stroke(); });
const zT = cv(128, 128, g => { g.font = '900 110px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = 14; g.strokeStyle = '#1b2a5a'; g.strokeText('Z', 64, 70); g.fillStyle = '#ffffff'; g.fillText('Z', 64, 70); });
const notes = [0, 1, 2, 3, 4].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: noteT, transparent: true, depthWrite: false })); s.scale.setScalar(1.1); scene.add(s); return s; });
const zs = [0, 1, 2].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: zT, transparent: true, depthWrite: false })); scene.add(s); return s; });
function floaters(list, t, x, y, z, dx, dz, period = 1.6, size = 1.1, rise = 3) {
  list.forEach((s, i) => { const ph = ((t / period) + i / list.length) % 1; s.visible = true; s.position.set(x + dx * ph + Math.sin(ph * 9 + i) * 0.3, y + ph * rise, z + dz * ph);
    s.scale.setScalar(size * (0.6 + ph * 0.7)); s.material.opacity = ph < 0.15 ? ph / 0.15 : 1 - Math.max(0, (ph - 0.7) / 0.3); });
}

// ---------- personajes ----------
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const baby = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.26 });
const mom = makeChar({ shirt: '#e86fa0', pants: '#3a3a5a', hair: 'long', hairColor: '#2b1a10', lashes: true, scale: 0.74 });
const dad = makeChar({ shirt: '#3a7bd5', pants: '#5a4a3a', hair: 'short', hairColor: '#111', skin: '#f6d2a8', scale: 0.8 });
const pj = makeChar({ shirt: '#9fd6ff', pants: '#9fd6ff', hair: 'short', hairColor: '#6b3f22', scale: 0.74 });
const post = makeChar({ shirt: '#2f5aa8', pants: '#2a3a5a', hair: 'cap', capColor: '#2f5aa8', mustache: true, scale: 0.76 });
const tubaMan = makeChar({ shirt: '#e67e22', pants: '#333', hair: 'short', hairColor: '#888', mustache: true, old: true, scale: 0.78 });
post.handR.add(props.megaphone); props.megaphone.position.set(0, -0.3, 0); props.megaphone.rotation.set(Math.PI / 2, 0, 0);
post.armL.add(parcel); tubaMan.body.add(tuba); dad.handR.add(suit);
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
  if (typeof fill !== "undefined") fill.position.copy(p0.clone().lerp(p1, ease(clamp(lt / d))));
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

// ---------- planos ----------
const S = [];
const shot = (s, f) => S.push({ s, f });
const badge = (txt, col, t0) => { fx.badge = { txt, col, t0 }; };
function faceCam(lt, d, ch, x, y, z, ry, d0, d1, side = 0, fov = 45, dy = 0) {
  const hy = y + 4.75 * ch.g.scale.y + dy; const dx = Math.sin(ry), dz = Math.cos(ry); const sx = Math.cos(ry), sz = -Math.sin(ry);
  cam(lt, d, V(x + dx * d0 + sx * side, hy + 0.1, z + dz * d0 + sz * side), V(x + dx * d1 + sx * side, hy, z + dz * d1 + sz * side), V(x, hy, z), V(x, hy, z), fov);
}
const fill = new THREE.PointLight('#b8c8ff', 0, 45, 1); scene.add(fill);
const night = (fog = [140, 650]) => { setSky('night', fog); fill.intensity = 1.6; props.moon.visible = true; props.moon.position.set(-150, 300, -700); cvWin.forEach(w => w.visible = true); cvLight.intensity = 6; };
const [HX0, HZ0] = HH.home;
// niño sentado en el tejado de mi casa
function onRoof(t, face, ps = 'idle') { HH.g.add(kid.g); put(kid, 0, HTOP - 1.05, 0.25, 0, ps, face, t); kid.legL.rotation.x = -1.35; kid.legR.rotation.x = -1.35; }
const roofY = (k = 0) => L * k + HTOP - 1.05;
const momBaby = (x, z, ry, t, face = 'smile') => { put(mom, x, 0, z, ry, 'hold', face, t);
  put(baby, x + Math.sin(ry) * 0.95, 1.55, z + Math.cos(ry) * 0.95, ry, 'wave', 'happy', t); };
const knockP = [CVX, -3.6];
const bump = x => x < -0.1 || x > 0.3 ? 0 : x < 0.05 ? Ez.out((x + 0.1) / 0.15) : 1 - Ez.io((x - 0.05) / 0.25);

// 0 · una casa andando de noche (gancho)
shot(0, (lt, d, t) => { night(); const x = -16 + lt * 3.4; hpos(HH, x, 0, Math.PI / 2, 1, t, 1);
  cam(lt, d, V(6, 1.0, 4.5), V(5, 1.4, 4.2), V(-12, 6.5, 0), V(-10, 6.8, 0), 52); });
// 1 · el pueblo entero se mueve (aéreo)
shot(WT(0, 'mudan'), (lt, d, t) => { night(); badge('SE MUDAN SOLAS', '#ffd23f', WT(0, 'mudan'));
  hpos(HN[-12], -12 + lt * 2.5, -4.5, Math.PI / 2, 1, t, 1); hpos(HS[-6], 2 - lt * 2.5, 4.5, -Math.PI / 2, 1, t + 0.3, 1); hpos(HN[12], 12, -13 + lt * 3, 0, 1, t + 0.6, 1);
  cam(lt, d, V(-1, 58, 28), V(0, 54, 26), V(0, 2, -2), V(0, 2, -2), 50); });
// 2 · te acuestas en la calle Mayor
shot(LS(1), (lt, d, t) => { night(); winA.visible = t < WT(1, 'calle');
  cam(lt, d, V(13.8, 3.4, 7), V(13.6, 3.8, 5.5), V(13.2, 5.0, -9.5), V(13.2, 5.2, -9.5), 52); badge('CALLE MAYOR', '#ffffff', WT(1, 'calle')); });
// 3 · y te despiertas en mitad de la plaza
shot(WT(1, 'despiertas') - 0.1, (lt, d, t) => { setSky('morning', [200, 900]); hpos(HN[12], 64, -4, Math.PI / 2); const x = 68.6 + Math.min(lt, 0.5) * 1.6;
  put(pj, x, 0.3, -4, t < WT(1, 'plaza') ? Math.PI / 2 : Math.PI / 2 + 0.4, t < WT(1, 'plaza') ? 'walk' : 'scared', t < WT(1, 'plaza') ? 'meh' : 'shock', t); fx.pop = WT(1, 'plaza');
  badge('¡EN LA PLAZA!', '#ffd23f', WT(1, 'plaza')); cam(lt, d, V(78, 3.6, 3.5), V(77, 3.4, 2.4), V(70, 3.2, -4), V(70, 3.0, -4), 50); });
// 4 · el cartero ya no busca casas
const PZ = -5.5;
shot(LS(2), (lt, d, t) => { setSky('day'); const x = -21 + lt * 1.6; put(post, x, 0.3, PZ, Math.PI / 2 + Math.sin(t * 2) * 0.6, 'walk', 'meh', t); parcel.visible = true; post.armL.rotation.x = -0.9;
  cam(lt, d, V(x + 7, 3.6, PZ + 3), V(x + 6, 3.5, PZ + 2.6), V(x, 3.0, PZ), V(x + 0.3, 3.1, PZ), 50); });
// 5 · casas que se han ido (huecos)
shot(WT(2, 'casas') - 0.2, (lt, d, t) => { setSky('day'); hpos(HN[-12], -12, -40, 0); put(post, -12.5, 0.3, PZ, Math.PI, 'shrug', 'shock', t); parcel.visible = true;
  badge('¿DÓNDE ESTÁ?', '#ffffff', WT(2, 'casas')); cam(lt, d, V(-12, 4.2, 6), V(-12.2, 4.6, 4.8), V(-12.3, 3.2, -10), V(-12.3, 3.6, -10), 50); });
// 6 · grita
shot(WT(2, 'grita') - 0.35, (lt, d, t) => { setSky('day'); put(post, -12.5, 0.3, PZ, 0, 'megaphone', 'shout', t); props.megaphone.visible = true; parcel.visible = true; fx.boom = LS(3);
  shake = t > LS(3) ? 0.025 : 0; badge('¡PAQUETE!', '#ffd23f', LS(3)); faceCam(lt, d, post, -12.5, 0.3, PZ, 0, 4.4, 3.6, 1.3, 46, -0.3); });
// 7 · la casa del tejado azul sale corriendo
shot(WT(3, 'tejado') - 0.15, (lt, d, t) => { setSky('day'); const z = -24 - lt * 5; hpos(HN[-12], -12 + lt * 1.5, z, Math.PI + 0.2, 1, t, 1, 12);
  put(post, -12.5, 0.3, PZ, Math.PI, 'point', 'shout', t); props.megaphone.visible = true; fx.pop = WT(3, 'azul');
  cam(lt, d, V(-10.5, 6.5, 4), V(-10.5, 7.5, 3.5), V(-12, 5, -24), V(-12, 5.5, -26), 48); });
// 8 · vecinos nuevos cada mañana
const nbI = lt => Math.min(2, Math.floor(lt / 0.6));
shot(LS(4), (lt, d, t) => { setSky('morning', [200, 900]); home(HH); const i = nbI(lt); NB.forEach((h, j) => h.g.visible = j === i); if (i > 0) fx.pop = LS(4) + 0.6;
  put(kid, 34.5, 0.3, 6.8, i ? facing(34.5, 6.8, 30, 13) : 0.6, 'idle', i ? 'shock' : 'meh', t); badge('VECINOS NUEVOS', '#ffd23f', WT(4, 'vecinos'));
  cam(lt, d, V(40, 3.4, 1.5), V(39.5, 3.4, 2.0), V(30.5, 4.2, 11.5), V(30.5, 4.4, 11.5), 50); });
// 9 · ayer me tocó uno que toca la tuba
const TMX = 30, TMZ = 8.6;
const tubaOn = (t) => { tuba.visible = true; tubaMan.armR.rotation.x = -1.1; tubaMan.armL.rotation.x = -1.2; tubaMan.armR.rotation.z = 0.3; tubaMan.armL.rotation.z = -0.2;
  floaters(notes, t, TMX + 0.9, 3.9, TMZ - 0.3, -1.5, -2.5, 1.2, 0.9, 3); };
shot(WT(4, 'ayer') - 0.1, (lt, d, t) => { setSky('morning', [200, 900]); home(HH); NB.forEach((h, j) => h.g.visible = j === 2); put(tubaMan, TMX, 0, TMZ, Math.PI, 'idle', 'happy', t); tubaOn(t);
  cam(lt, d, V(32.5, 3.0, 1.5), V(32, 3.0, 2.5), V(30.2, 3.6, TMZ), V(30.2, 3.8, TMZ), 50); });
// 10 · la tuba (primer plano)
shot(WT(4, 'toca') - 0.45, (lt, d, t) => { setSky('morning', [200, 900]); home(HH); NB.forEach((h, j) => h.g.visible = j === 2); put(tubaMan, TMX, 0, TMZ, Math.PI, 'idle', 'grin', t); tubaOn(t);
  tubaMan.body.rotation.z = Math.sin(t * 6) * 0.06; fx.boom = WT(4, 'tuba'); faceCam(lt, d, tubaMan, TMX, 0, TMZ, Math.PI, 3.6, 3.0, -0.4, 50, -0.6); });
// 11 · ¡a las seis!
shot(WT(4, 'las') - 0.05, (lt, d, t) => { setSky('morning', [200, 900]); home(HH); put(kid, HX0, 0, 8.2, Math.PI - 0.5, 'scared', 'angry', t); floaters(notes, t, 33, 3.2, 8, 8, -1, 1.0, 0.9, 1.5);
  badge('¡A LAS 6:00!', '#ffd23f', WT(4, 'seis')); faceCam(lt, d, kid, HX0, 0, 8.2, Math.PI - 0.5, 3.0, 2.6, 0, 46, -0.2); });
// 12 · pero mi casa es rara
shot(LS(5), (lt, d, t) => { setSky('day'); home(HH); HH.g.scale.y = 1 + Math.sin(t * 4) * 0.02; put(kid, HX0 - 2.2, 0.3, 5.5, 0.35, 'idle', t < WT(5, 'rara') ? 'meh' : 'shock', t);
  badge('MI CASA', '#ffd23f', WT(5, 'casa')); cam(lt, d, V(HX0 - 4, 3.0, -4), V(HX0 - 3.2, 3.6, -2), V(HX0, 5.5, 12), V(HX0, 6.0, 12), 50); });
// 13 · cada noche se escapa
shot(WT(5, 'cada') - 0.1, (lt, d, t) => { night(); const x = 14 - lt * 5; hpos(HH, x, -0.5, -Math.PI / 2, 1, t, 1);
  badge('CADA NOCHE', '#ffffff', WT(5, 'cada')); cam(lt, d, V(x - 1, 16, 7), V(x - 3, 15, 6.5), V(x - 2, 4, -1), V(x - 3, 4, -1), 50); });
// 14 · a la misma esquina
shot(WT(5, 'esquina') - 0.25, (lt, d, t) => { night(); const k = 1 - clamp((lt - 0.35) / 0.4); const z = CORNER[1] + 3 * (1 - clamp(lt / 0.4)); hpos(HH, CORNER[0], z, 0, k, t, k > 0.99 ? 1 : 0);
  if (lt > 0.35) fx.boom = WT(5, 'esquina') + 0.2; badge('LA MISMA ESQUINA', '#ffd23f', WT(5, 'esquina'));
  cam(lt, d, V(-80, 6, 15), V(-80.5, 5.5, 13), V(-81.5, 5, -10), V(-81.5, 4.8, -10), 50); });
// 15 · casita vieja con la luz encendida
shot(WT(5, 'casita') - 0.15, (lt, d, t) => { night(); hpos(HH, ...CORNER); fx.ding = WT(5, 'luz');
  cam(lt, d, V(CVX + 1.5, 2.6, CVZ + 13), V(CVX + 1.2, 2.5, CVZ + 10.5), V(CVX, 2.4, CVZ), V(CVX, 2.3, CVZ), 46); });
// 16 · ¿otra vez aquí?
shot(LS(6) - 0.1, (lt, d, t) => { setSky('morning', [200, 900]); hpos(HH, ...CORNER); put(mom, CORNER[0] + 0.3, 0, CORNER[1] + 4.2, 0.15, 'hips', 'meh', t);
  faceCam(lt, d, mom, CORNER[0] + 0.3, 0, CORNER[1] + 4.2, 0.15, 3.6, 3.0, 0.3, 46, -0.4); });
// 17 · mi madre la ató con cuerdas
shot(LS(7), (lt, d, t) => { setSky('day'); home(HH); ropes.visible = true; put(mom, 34.8, 0, 7.0, facing(34.8, 7.0, 38.5, 9.25), 'hold', 'determined', t); mom.body.rotation.x = -0.15;
  badge('CUERDAS', '#ffd23f', WT(7, 'cuerdas')); cam(lt, d, V(40.5, 3.4, -2.5), V(40, 3.4, -1.5), V(36.3, 3.0, 8.3), V(36.3, 3.1, 8.3), 50); });
// 18 · las rompió
shot(WT(7, 'rompio') - 0.55, (lt, d, t) => { night(); const tb = WT(7, 'rompio') - 0.05; const k = Ez.back(clamp((t - tb + 0.25) / 0.45));
  hpos(HH, HX0, HZ0, Math.PI, k, t); ropes.visible = t < tb; stubs.visible = t >= tb; fx.boom = tb; shake = t > tb && t < tb + 0.5 ? 0.06 : 0;
  cam(lt, d, V(HX0 - 3, 2.0, -1), V(HX0 - 3.5, 2.6, 0), V(HX0, 5, 11), V(HX0, 6, 11), 52); });
// 19 · le puso un ancla
shot(WT(7, 'le') - 0.1, (lt, d, t) => { setSky('day'); home(HH); anchor.visible = true; anchor.position.set(HX0 - 3.5, 0, 6.6); anchor.rotation.y = 0.4;
  drawChain(V(HX0 - 2.2, 0.6, 9.3), V(HX0 - 3.5, 3.9, 6.6)); put(mom, HX0 - 6.3, 0, 6.2, facing(HX0 - 6.3, 6.2, HX0 - 3.5, 6.6) - 0.8, 'chest', 'smug', t);
  badge('ANCLA', '#ffd23f', WT(7, 'ancla')); fx.pop = WT(7, 'ancla'); cam(lt, d, V(HX0 - 4, 3.0, -1.5), V(HX0 - 4.3, 3.4, -0.5), V(HX0 - 4.2, 3.0, 7), V(HX0 - 4.2, 3.4, 7), 50); });
// 20 · se la llevó
shot(WT(7, 'se') - 0.25, (lt, d, t) => { night(); const x = 6 - lt * 3.2; hpos(HH, x, -0.5, -Math.PI / 2, 1, t, 1); anchor.visible = true; anchor.position.set(x + 9.5, 0, -0.5); anchor.rotation.set(0, 0, -1.35);
  drawChain(V(x + 3.3, L + 0.5, -0.5), V(x + 9.5 - 3.9, 0.4, -0.5)); badge('SE LA LLEVÓ', '#ffffff', WT(7, 'llevo'));
  cam(lt, d, V(x + 2, 4, 14), V(x + 1.5, 4.5, 12), V(x + 3.5, 4, -0.5), V(x + 3, 4.5, -0.5), 50); });
// 21 · así que una noche me quedé despierto en el tejado
shot(LS(8), (lt, d, t) => { night(); home(HH); onRoof(t, 'determined');
  cam(lt, d, V(HX0 + 2, 1.5, 1), V(HX0 + 1.5, 9, -1.5), V(HX0, 6, HZ0), V(HX0, roofY() + 1.6, HZ0), 50); badge('DESPIERTO', '#ffffff', WT(8, 'despierto')); });
// 22 · en el tejado (primer plano)
shot(WT(8, 'en') - 0.1, (lt, d, t) => { night(); home(HH); onRoof(t, 'determined'); kid.headG.rotation.y = Math.sin(t * 3) * 0.3;
  faceCam(lt, d, kid, HX0, roofY() + 0.15, HZ0 - 0.25, Math.PI, 3.4, 2.8, 0.4, 46, -0.5); });
// 23 · a las tres
shot(LS(9), (lt, d, t) => { night(); home(HH); onRoof(t, 'meh'); badge('3:00', '#ffd23f', WT(9, 'tres'));
  cam(lt, d, V(HX0 + 9, 5, -6), V(HX0 + 8.5, 5.5, -5), V(HX0, 7, HZ0), V(HX0, 7.5, HZ0), 50); });
// 24 · a mi casa le salieron patas
shot(WT(9, 'salieron') - 0.25, (lt, d, t) => { night(); const tp = WT(9, 'patas') - 0.25; const k = Ez.back(clamp((t - tp) / 0.5)); hpos(HH, HX0, HZ0, Math.PI, k, t); onRoof(t, t > tp ? 'shock' : 'meh');
  fx.boom = tp + 0.1; shake = t > tp && t < tp + 0.4 ? 0.05 : 0; badge('¡PATAS!', '#ffd23f', WT(9, 'patas'));
  cam(lt, d, V(HX0 + 4.5, 0.5, 2.5), V(HX0 + 4, 0.7, 3), V(HX0, 4.5, 11), V(HX0, 5.0, 11), 50); });
// 25 · y echó a andar
shot(WT(9, 'y') - 0.1, (lt, d, t) => { night(); const z = HZ0 - lt * 2.6; hpos(HH, HX0, z, Math.PI, 1, t, 1); onRoof(t, 'scared', 'scared');
  cam(lt, d, V(HX0 + 12, 8, z - 3), V(HX0 + 11, 8.5, z - 3.5), V(HX0, 8, z), V(HX0, 8.5, z - 0.5), 50); });
// 26 · cruzó todo el pueblo
shot(LS(10), (lt, d, t) => { night(); const x = 30 - lt * 12; hpos(HH, x, -0.5, -Math.PI / 2, 1, t * 1.3, 1, 9); onRoof(t, 'scared', 'scared');
  badge('TODO EL PUEBLO', '#ffffff', WT(10, 'todo')); cam(lt, d, V(x + 3, 30, 10), V(x, 29, 9), V(x - 4, 4, -1), V(x - 6, 4, -1), 50); });
// 27 · llegó a la esquina
shot(WT(10, 'llego') - 0.1, (lt, d, t) => { night(); const x = -74 - lt * 12; hpos(HH, Math.max(knockP[0], x), knockP[1], -Math.PI / 2, 1, t, 1); onRoof(t, 'meh');
  cam(lt, d, V(-80, 5, 13), V(-81, 5, 12), V(-84, 6, -5), V(-85, 6, -5), 50); });
// 28 · y llamó a la casita
shot(WT(10, 'llamo') - 0.1, (lt, d, t) => { night(); const k = Ez.io(clamp(lt / 0.6)); hpos(HH, knockP[0], knockP[1], -Math.PI / 2 - k * Math.PI / 2, 1, t, 0.6); onRoof(t, 'meh');
  cam(lt, d, V(-77, 5, -1), V(-77.5, 5.5, -1.5), V(-86, 5, -6), V(-86.5, 5.2, -6), 50); });
// 29 · toc, toc (llama con la puerta)
shot(WT(10, 'toc') - 0.35, (lt, d, t) => { night(); const t1 = WT(10, 'toc'), t2 = WT(10, 'toc', 2); hpos(HH, knockP[0], knockP[1], Math.PI, 1, t);
  HH.wr.rotation.x = 0.2 * Math.max(bump(t - t1 + 0.08), bump(t - t2 + 0.08)); onRoof(t, 'scared'); fx.pop = t1; fx.pop2 = t2; badge('TOC, TOC', '#ffd23f', t1);
  cam(lt, d, V(-73.5, 4.5, -5.5), V(-74, 4.5, -5.8), V(-87, 4, -6.5), V(-87, 4.2, -6.5), 52); });
// 30 · abrió un hombre
const DX = CVX, DZ = CVZ + 3.6;
const doorOpen = () => { CV.door.material.emissive.set('#ffb030'); CV.door.material.emissiveIntensity = 1.1; };
shot(LS(11) - 0.1, (lt, d, t) => { night(); doorOpen(); hpos(HH, CORNER[0], CORNER[1] + 1, 0, 1, t); put(kid, DX + 2.8, 0, DZ + 3.0, facing(DX + 2.8, DZ + 3.0, DX, DZ), 'idle', 'shock', t);
  const k = Ez.out(clamp(lt / 0.5)); put(dad, DX, 0, DZ - 0.6 + k * 0.6, 0, 'idle', 'meh', t);
  cam(lt, d, V(DX - 0.5, 3.4, DZ + 9), V(DX - 0.4, 3.3, DZ + 8), V(DX + 0.8, 3.0, DZ + 0.5), V(DX + 0.8, 3.0, DZ + 0.5), 48); });
// 31 · con mi pelo
shot(WT(11, 'con') - 0.1, (lt, d, t) => { night(); doorOpen(); put(dad, DX, 0, DZ, 0.2, 'idle', 'meh', t); badge('MI PELO', '#ffd23f', WT(11, 'pelo'));
  faceCam(lt, d, dad, DX, 0, DZ, 0.2, 3.8, 3.2, 0, 44, 0); });
// 32 · con mi sonrisa
shot(WT(11, 'con', 2) - 0.1, (lt, d, t) => { night(); doorOpen(); const kx = DX + 1.4, kz = DZ + 1.9; put(dad, DX, 0, DZ, facing(DX, DZ, kx, kz), 'idle', 'happy', t); put(kid, kx, 0, kz, facing(kx, kz, DX, DZ), 'idle', 'happy', t + 0.5);
  badge('MI SONRISA', '#ffd23f', WT(11, 'sonrisa')); cam(lt, d, V(DX - 0.9, 3.7, DZ + 3.6), V(DX - 0.8, 3.7, DZ + 3.2), V(DX, 3.6, DZ), V(DX, 3.7, DZ), 46); });
// 33 · ¿eres tú?
shot(LS(12) - 0.15, (lt, d, t) => { night(); doorOpen(); const ry = facing(DX, DZ, DX + 1.8, DZ + 2.4); put(dad, DX, 0, DZ, ry, 'shrug', 'shock', t); dad.headG.rotation.x = 0.25;
  faceCam(lt, d, dad, DX, 0, DZ, ry, 3.0, 2.6, 0.2, 44, -0.4); });
// 34 · era mi padre
shot(LS(13), (lt, d, t) => { night(); const kx = DX + 1.8, kz = DZ + 2.4, ry = facing(kx, kz, DX, DZ); put(kid, kx, 0, kz, ry, 'idle', 'shock', t); fx.ding = WT(13, 'padre');
  badge('PAPÁ', '#ffd23f', WT(13, 'padre')); faceCam(lt, d, kid, kx, 0, kz, ry, 2.8, 2.3, -0.2, 46, -0.3); });
// 35 · se fue a trabajar lejos (recuerdo)
shot(WT(13, 'se') - 0.1, (lt, d, t) => { setSky('evening', [200, 900]); home(HH); momBaby(HX0, 8.4, Math.PI, t, 'sad'); const x = HX0 - 3 - lt * 2.2; put(dad, x, 0.3, 4.6, -Math.PI / 2, 'walk', 'sad', t); suit.visible = true;
  dad.armR.rotation.x = 0; badge('HACE AÑOS', '#ffffff', WT(13, 'se')); cam(lt, d, V(HX0 + 3, 3.6, -4), V(HX0 + 2.5, 3.6, -3.5), V(HX0 - 3, 3, 6), V(HX0 - 3.5, 3, 6), 50); });
// 36 · cuando yo era un bebé
shot(WT(13, 'bebe') - 0.45, (lt, d, t) => { setSky('evening', [200, 900]); home(HH); momBaby(HX0, 8.4, Math.PI, t, 'sad'); fx.ding = WT(13, 'bebe');
  cam(lt, d, V(HX0 - 0.8, 2.8, 3.4), V(HX0 - 0.6, 2.7, 4.0), V(HX0, 2.5, 7.4), V(HX0, 2.5, 7.4), 46); badge('BEBÉ', '#ffd23f', WT(13, 'bebe')); });
// 37 · al volver, nuestra casa ya no estaba
shot(WT(13, 'al') - 0.1, (lt, d, t) => { setSky('day'); HH.wr.visible = false; lot.visible = true; const z = 3 + Math.min(lt, 0.9) * 3.5; const st = lt > 0.9;
  put(dad, HX0, st ? 0 : 0.3, z, 0, st ? 'scared' : 'walk', st ? 'shock' : 'happy', t); suit.visible = true;
  cam(lt, d, V(HX0 + 1.2, 4.2, -5), V(HX0 + 1, 4.4, -3.5), V(HX0, 2.5, 11), V(HX0, 2.5, 11), 50); });
// 38 · ya no estaba (plano alto)
shot(WT(13, 'ya') - 0.2, (lt, d, t) => { setSky('day'); HH.wr.visible = false; lot.visible = true; put(dad, HX0, 0, 6.2, 0, 'shrug', 'shock', t); suit2.visible = true; suit2.position.set(HX0 + 1.2, 0.48, 6.6); suit2.rotation.y = 0.5;
  badge('¿Y MI CASA?', '#ffd23f', WT(13, 'ya')); cam(lt, d, V(HX0, 16, 0), V(HX0, 18, 1), V(HX0, 0, 10), V(HX0, 0, 10), 50); });
// 39 · las casas eligen a sus dueños
shot(LS(14), (lt, d, t) => { night(); badge('ELIGEN DUEÑO', '#ffd23f', WT(14, 'eligen'));
  hpos(HN[36], 36 - lt * 2, -9 + lt * 2, -Math.PI / 2 + 0.6, 1, t, 1); hpos(HS[-6], -2 + lt * 2.6, 1, Math.PI / 2, 1, t + 0.4, 1); hpos(HN[-12], -16 + lt * 2, -1.5, Math.PI / 2, 1, t + 0.8, 1); hpos(HS[-30], -30 + lt * 1.5, 13 - lt * 2, Math.PI - 0.7, 1, t + 1.1, 1);
  cam(lt, d, V(5, 62, 30), V(2, 58, 28), V(2, 2, -1), V(-1, 2, -1), 50); });
// 40 · y la mía llevaba meses intentando...
shot(WT(14, 'y') - 0.05, (lt, d, t) => { night(); const x = -60 - lt * 3; hpos(HH, x, -1, -Math.PI / 2 - 0.15, 1, t, 1);
  badge('MESES', '#ffffff', WT(14, 'meses')); cam(lt, d, V(x + 16, 6, 3), V(x + 15, 6, 2.5), V(x - 14, 5, -8), V(x - 15, 5, -8), 50); });
// 41 · llevarme con él (abrazo)
shot(WT(14, 'intentando') - 0.15, (lt, d, t) => { night(); doorOpen(); hpos(HH, CORNER[0], CORNER[1] + 1, 0, 1, t); const ry = facing(DX, DZ, DX + 1.2, DZ + 1.6);
  put(dad, DX, 0, DZ, ry, 'hold', 'smile', t); put(kid, DX + 1.2, 0, DZ + 1.6, ry + Math.PI, 'hold', 'smile', t); fx.ding = WT(14, 'llevarme');
  cam(lt, d, V(DX + 5.5, 3.2, DZ + 3.5), V(DX + 4.8, 3.2, DZ + 3.2), V(DX + 0.6, 2.8, DZ + 0.8), V(DX + 0.6, 2.8, DZ + 0.8), 46); });
// 42 · ahora vivimos los tres en la esquina
const fam = (t, ps = 'wave') => { put(mom, -80.5, 0, -4.8, 0.15, ps, 'happy', t); put(kid, -78.2, 0, -4.3, 0, ps, 'happy', t + 0.4); put(dad, -75.8, 0, -4.8, -0.15, ps, 'happy', t + 0.8); };
shot(LS(15), (lt, d, t) => { setSky('day'); hpos(HH, ...CORNER); fam(t); badge('LOS TRES', '#ffd23f', WT(15, 'tres'));
  cam(lt, d, V(-78.5, 3.2, 7), V(-78.3, 3.2, 5.5), V(-78.3, 3.3, -6), V(-78.3, 3.4, -6), 50); });
// 43 · y la casa por fin duerme quieta
shot(WT(15, 'y') - 0.05, (lt, d, t) => { night(); cvWin.forEach(w => w.visible = false); cvLight.intensity = 0; hpos(HH, ...CORNER);
  badge('QUIETA', '#ffffff', WT(15, 'quieta')); cam(lt, d, V(-80, 5, 22), V(-80, 5.5, 18), V(-81, 5, -11), V(-81, 5.2, -11), 50); });
// 44 · bueno, ronca
shot(WT(15, 'bueno') - 0.1, (lt, d, t) => { night(); cvWin.forEach(w => w.visible = false); cvLight.intensity = 0; hpos(HH, ...CORNER);
  const tr = WT(15, 'ronca') - 0.1; HH.g.scale.set(1 + Math.max(0, Math.sin((t - tr) * 3.2)) * 0.05, 1 + Math.max(0, Math.sin((t - tr) * 3.2)) * 0.06, 1);
  if (t > tr - 0.4) floaters(zs, t, CORNER[0] + 1.5, HTOP - 1, CORNER[1] + 1, 2.5, 1, 1.4, 1.6, 4); fx.pop = tr; badge('ZZZ...', '#ffffff', tr);
  cam(lt, d, V(-73, 5, 11), V(-73.5, 5.5, 9.5), V(-76, 6.5, -11), V(-76, 7, -11), 50); });
// 45 · dale like y suscríbete
shot(LS(16), (lt, d, t) => { setSky('day'); hpos(HH, ...CORNER); put(kid, -76, 0, -5.6, 0, 'wave', 'happy', t); fx.sub = WT(16, 'suscribete');
  faceCam(lt, d, kid, -76, 0, -5.6, 0, 3.6, 3.0, 0, 48, -0.4); });
// 46 · o mañana tu casa amanece en mi calle
shot(WT(16, 'o') - 0.05, (lt, d, t) => { setSky('day'); const tu = WT(16, 'amanece') - 0.2; const k = Ez.back(clamp((t - tu) / 0.45)); hpos(HH, CORNER[0], CORNER[1], 0, k, t, k > 0.95 ? 0.5 : 0);
  put(kid, -76.3, 0, -3.2, 0, 'pointFwd', t > tu ? 'wink' : 'happy', t); fx.boom = tu + 0.1;
  cam(lt, d, V(-76.2, 1.3, 4.0), V(-76.2, 1.3, 3.4), V(-76.2, 5.6, -11), V(-76.2, 5.8, -11), 55); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);
// ---------- subtítulos ----------
const KEY = new Set(['pueblo', 'casas', 'mudan', 'noche', 'mayor', 'plaza', 'cartero', 'grita', 'paquete', 'azul', 'vecinos', 'tuba', 'seis', 'rara', 'esquina', 'casita', 'luz', 'cuerdas', 'rompio', 'ancla', 'llevo', 'tejado', 'tres', 'patas', 'andar', 'toc', 'hombre', 'pelo', 'sonrisa', 'padre', 'bebe', 'estaba', 'eligen', 'duenos', 'meses', 'quieta', 'ronca', 'like', 'suscribete', 'calle']);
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
  if (kid.g.parent !== scene) scene.add(kid.g);
  LEGGED.forEach(h => { h.wr.rotation.x = 0; h.g.scale.set(1, 1, 1); home(h); });
  NB.forEach((h, j) => h.g.visible = j === 0);
  for (const o of [lot, ropes, stubs, anchor, tuba, parcel, suit, suit2, winA, ...cvWin, ...notes, ...zs]) o.visible = false;
  if (chain) chain.visible = false;
  cvLight.intensity = 0; fill.intensity = 0; CV.door.material.emissive.set('#000000'); CV.door.material.emissiveIntensity = 0;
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
  S.forEach((s, i) => { reset(); s.f(0.01, s.e - s.s, s.s + 0.01); if (fx.pop) ev.push(['pop', fx.pop]); if (fx.boom) ev.push(['boom', fx.boom]); if (fx.ding) ev.push(['ding', fx.ding]); if (fx.pop2) ev.push(['pop', fx.pop2]); if (fx.sub) ev.push(['ding', fx.sub]); ev.push(['cut', s.s, i]); });
  return ev;
};
window.DUR = DUR; window.SHOTS = S.map(s => [s.s, s.e]);
window.READY = true;
