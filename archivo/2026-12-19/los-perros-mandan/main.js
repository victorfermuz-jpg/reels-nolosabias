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
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const wpos = o => { o.updateWorldMatrix(true, false); return o.getWorldPosition(new THREE.Vector3()); };
const sph = (r, m) => { const s = new THREE.Mesh(new THREE.SphereGeometry(r, 12, 9), m); s.castShadow = true; return s; };
// ---------- carteles del pueblo ----------
const panSign = signMesh('PANADERÍA', '#ffe9b0', '#8a4a14', 5.2, 1.1); panSign.position.set(24, 3.55, -9.38); scene.add(panSign);
const polSign = signMesh('COMISARÍA', '#1d2a6a', '#ffffff', 5.2, 1.1); polSign.position.set(-12, 3.55, -9.38); scene.add(polSign);
const polSub = signMesh('CHIHUAHUAS', '#ffffff', '#1d2a6a', 3.4, 0.6, 384, 72); polSub.position.set(-12, 2.95, -9.37); scene.add(polSub);
const abSign = signMesh('LA ABUELA', '#fff4f8', '#c94b7b', 4.2, 1.0); abSign.position.set(-48, 3.55, -9.38); scene.add(abSign);
const litW = []; for (const x of [-50.6, -45.4]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 2.0), new THREE.MeshBasicMaterial({ color: '#ffd76a' })); w.position.set(x, 6.3, -9.36); scene.add(w); litW.push(w); }
const polL = new THREE.PointLight('#ff2a2a', 0, 18, 1.2); scene.add(polL);
// ---------- galletas, pan, correas ----------
const bisM = M('#d79a4a');
function mkBis(s = 1) { const g = new THREE.Group(); const b = bx(0.62, 0.2, 0.22, bisM); g.add(b); for (const x of [-0.32, 0.32]) for (const z of [-0.1, 0.1]) { const p = sph(0.13, bisM); p.position.set(x, 0, z); g.add(p); } g.scale.setScalar(s); return g; }
const handBis = mkBis(1.1); scene.add(handBis);
const flyBis = []; for (let i = 0; i < 8; i++) { const b = mkBis(0.9); scene.add(b); flyBis.push(b); }
const LP = []; for (let i = 0; i < 16; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1, 6), M('#e8303a')); m.castShadow = true; scene.add(m); LP.push(m); }
let lpi = 0;
function seg(a, b, col) { const m = LP[lpi++]; if (!m) return; m.visible = true; m.material.color.set(col); const d = b.clone().sub(a); const L = d.length(); m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); m.scale.set(1, L, 1); }
function leash(a, b, col = '#e8303a', sag = 0.45) { const mid = a.clone().add(b).multiplyScalar(0.5); mid.y -= sag; seg(a, mid, col); seg(mid, b, col); }
// ---------- perros de bloques ----------
const dogs = [];
const dark = c => '#' + new THREE.Color(c).multiplyScalar(0.62).getHexString();
function mkDog(o) {
  const d = { g: new THREE.Group(), o }; scene.add(d.g); const g = d.g; const kind = o.kind || 'mutt';
  const br = M(o.col), dk = M(o.dk || dark(o.col)), wh = M(o.wh || '#fff3e0'), bk = M('#1d1d1f');
  const L = kind === 'chi' ? 1.5 : 2.0;
  const body = bx(1.1, 1.0, L, br); body.position.y = 1.2; g.add(body);
  const chest = bx(0.9, 0.8, 0.1, kind === 'poodle' ? br : wh); chest.position.set(0, 1.15, L / 2 + 0.02); g.add(chest);
  const head = new THREE.Group(); head.position.set(0, 1.95, L / 2 + 0.05); g.add(head); d.head = head;
  const hd = bx(1.0, 0.95, 0.95, br); head.add(hd); const sn = bx(0.6, 0.45, 0.45, kind === 'chi' ? br : wh); sn.position.set(0, -0.18, 0.62); head.add(sn);
  const ns = bx(0.22, 0.16, 0.1, bk); ns.position.set(0, -0.04, 0.88); head.add(ns);
  const es = kind === 'chi' ? 1.35 : 1;
  for (const x of [-0.24, 0.24]) { const e = bx(0.14 * es, 0.2 * es, 0.05, bk); e.position.set(x * (kind === 'chi' ? 1.1 : 1), 0.15, 0.49); head.add(e); const ew = bx(0.05, 0.06, 0.02, M('#ffffff')); ew.position.set(x * (kind === 'chi' ? 1.1 : 1) - 0.03, 0.2 + 0.03 * es, 0.52); head.add(ew); }
  const tg = bx(0.22, 0.05, 0.25, M('#ff6a8a')); tg.position.set(0, -0.42, 0.72); head.add(tg); d.tongue = tg;
  if (kind === 'chi') d.ears = [-1, 1].map(s => { const e = new THREE.Group(); e.position.set(s * 0.36, 0.45, -0.05); const m = bx(0.42, 0.75, 0.12, br); m.position.y = 0.33; e.add(m); const i = bx(0.26, 0.5, 0.02, M('#f2a7a0')); i.position.set(0, 0.3, 0.07); e.add(i); e.rotation.z = -s * 0.45; head.add(e); e.userData.base = -s * 0.45; return e; });
  else if (kind === 'poodle') { d.ears = [-1, 1].map(s => { const e = new THREE.Group(); e.position.set(s * 0.58, 0.1, 0); const m = sph(0.38, dk); m.scale.set(0.8, 1.3, 0.9); m.position.y = -0.2; e.add(m); head.add(e); e.userData.base = 0; return e; });
    const top = sph(0.55, dk); top.position.set(0, 0.62, -0.05); head.add(top);
    const neck = sph(0.75, dk); neck.scale.set(1.0, 0.9, 0.8); neck.position.set(0, 1.45, L / 2 - 0.25); g.add(neck); }
  else d.ears = [-1, 1].map(s => { const e = new THREE.Group(); e.position.set(s * 0.55, 0.3, 0); const m = bx(0.2, 0.6, 0.45, dk); m.position.y = -0.15; e.add(m); head.add(e); e.userData.base = 0; return e; });
  d.legs = [[-0.35, L / 2 - 0.3], [0.35, L / 2 - 0.3], [-0.35, -L / 2 + 0.3], [0.35, -L / 2 + 0.3]].map(([x, z]) => { const p = new THREE.Group(); p.position.set(x, 0.85, z); const l = bx(0.3, 0.85, 0.3, br); l.position.y = -0.42; p.add(l);
    if (kind === 'poodle') { const pf = sph(0.27, dk); pf.position.y = -0.65; p.add(pf); } g.add(p); return p; });
  const tail = new THREE.Group(); tail.position.set(0, 1.55, -L / 2); const tl = bx(0.18, 0.18, 0.7, kind === 'poodle' ? br : dk); tl.position.z = -0.3; tail.add(tl);
  if (kind === 'poodle') { const tp = sph(0.33, dk); tp.position.z = -0.7; tail.add(tp); } tail.rotation.x = 0.7; g.add(tail); d.tail = tail;
  const collar = bx(1.12, 0.16, 0.12, M(o.collar || '#e8303a')); collar.position.set(0, 1.58, L / 2 + 0.04); g.add(collar);
  const tag = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.04, 12), M('#f2c230', { metalness: 0.6, roughness: 0.3 })); tag.rotation.x = Math.PI / 2; tag.position.set(0, 1.42, L / 2 + 0.11); g.add(tag);
  d.mouth = new THREE.Group(); d.mouth.position.set(0, -0.32, 0.92); head.add(d.mouth);
  d.bisNose = mkBis(0.75); d.bisNose.position.set(0, 0.1, 0.66); head.add(d.bisNose); d.bisNose.visible = false;
  d.bisMouth = mkBis(0.8); d.bisMouth.position.set(0, -0.32, 0.95); head.add(d.bisMouth); d.bisMouth.visible = false;
  if (o.cap) { const c = new THREE.Group(); const cy = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.45, 0.32, 16), M('#1d2a6a')); c.add(cy); const v = bx(0.8, 0.06, 0.4, M('#111')); v.position.set(0, -0.13, 0.42); c.add(v);
    const bdg = bx(0.22, 0.2, 0.04, M('#f2c230', { metalness: 0.6 })); bdg.position.set(0, 0.02, 0.47); c.add(bdg); c.position.set(0, 0.62, 0.02); head.add(c); }
  if (o.mayor) { const h = new THREE.Group(); const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.07, 20), M('#1b1b22')); h.add(brim); const top = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.75, 20), M('#1b1b22')); top.position.y = 0.4; h.add(top);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.41, 0.41, 0.14, 20), M('#e8303a')); band.position.y = 0.1; h.add(band); h.position.set(0, 1.05, -0.05); h.rotation.z = 0.12; head.add(h);
    const sash = bx(1.16, 1.06, 0.3, M('#e0b23a')); sash.position.set(0, 1.2, 0.15); sash.rotation.x = 0.5; g.add(sash);
    const med = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.05, 16), M('#f2c230', { metalness: 0.7, roughness: 0.25 })); med.rotation.x = Math.PI / 2; med.position.set(0, 1.0, L / 2 + 0.12); g.add(med); }
  dogs.push(d); return d;
}
function putD(d, x, y, z, ry, t, mode = 'idle', s = 0.8) {
  d.g.visible = true; d.g.position.set(x, y, z); d.g.rotation.set(0, ry, 0); d.g.scale.setScalar(s);
  const sad = mode === 'sad', fast = mode === 'wag' || mode === 'bark' || mode === 'run';
  d.tail.rotation.y = Math.sin(t * (sad ? 3 : fast ? 24 : 14)) * (sad ? 0.12 : 0.7); d.tail.rotation.x = sad ? -0.4 : 0.7;
  const w = mode === 'walk' || mode === 'run' ? Math.sin(t * (mode === 'run' ? 17 : 10)) * 0.6 : 0; d.legs.forEach((l, i) => l.rotation.x = (i === 0 || i === 3 ? w : -w));
  d.head.rotation.set(sad ? 0.35 : mode === 'lookUp' ? -0.5 : mode === 'bark' ? -0.15 - Math.abs(Math.sin(t * 9)) * 0.25 : Math.sin(t * 2) * 0.05, 0, mode === 'idle' || mode === 'wag' ? Math.sin(t * 3) * 0.12 : 0);
  d.ears.forEach((e, i) => e.rotation.z = e.userData.base + (i ? -1 : 1) * (sad ? -0.5 : 0.1 + Math.sin(t * 12) * 0.06));
  d.tongue.visible = mode !== 'sad' && mode !== 'sleep';
  if (mode === 'run') { d.g.position.y += Math.abs(Math.sin(t * 17)) * 0.25 * s; }
  if (mode === 'sit') { d.g.rotation.x = -0.55; d.g.position.y -= 0.24 * s; d.legs.forEach((l, i) => l.rotation.x = i < 2 ? 0.55 : -0.7); d.head.rotation.x += 0.45; }
  if (mode === 'sleep') { d.g.position.y -= 0.62 * s; d.legs.forEach((l, i) => l.rotation.x = i < 2 ? -1.45 : 1.45); d.head.rotation.x = 0.35; d.head.position.y = 1.65; } else d.head.position.y = 1.95;
}
function dogCam(lt, d, dog, x, y, z, ry, s, d0, d1, side = 0, fov = 46, up = 0.2) {
  const hy = y + 2.0 * s; const dx = Math.sin(ry), dz = Math.cos(ry), sx = Math.cos(ry), sz = -Math.sin(ry);
  cam(lt, d, V(x + dx * d0 + sx * side, hy + up, z + dz * d0 + sz * side), V(x + dx * d1 + sx * side, hy + up, z + dz * d1 + sz * side), V(x + dx * 0.6 * s, hy - 0.55 * s, z + dz * 0.6 * s), V(x + dx * 0.6 * s, hy - 0.55 * s, z + dz * 0.6 * s), fov);
}
const toby = mkDog({ col: '#c98a4a', dk: '#6b4022', collar: '#2f8ff0' });
const mayorD = mkDog({ kind: 'poodle', col: '#fdf1f6', dk: '#f5c6dc', collar: '#e0b23a', mayor: true });
const chis = [0, 1, 2].map(i => mkDog({ kind: 'chi', col: ['#e0b07a', '#d49a5e', '#efc79a'][i], collar: '#1d2a6a', cap: true }));
const MC = ['#3a3a3a', '#f0e0c0', '#8a5a3a', '#cfcfd4', '#b5651d', '#ffffff'];
const mutts = MC.map((c, i) => mkDog({ kind: i === 5 ? 'poodle' : 'mutt', col: c, dk: i === 1 ? '#c8a878' : i === 5 ? '#e8e8f0' : undefined, wh: i === 0 ? '#f2f2f2' : undefined, collar: ['#2fc49a', '#ff8a1c', '#8a4fb3', '#e8303a', '#ffd21f', '#ff6fae'][i] }));
// ---------- interiores (lejos del pueblo) ----------
function room(x0, wall, floor, w = 16, d = 12, h = 7) {
  const g = new THREE.Group(); g.position.set(x0, 0, 0); scene.add(g);
  const m = (o, x, y, z) => { o.position.set(x, y, z); o.castShadow = false; o.receiveShadow = true; g.add(o); return o; };
  m(new THREE.Mesh(new THREE.BoxGeometry(w, 0.1, d + 4), M(floor)), 0, 0.0, -d / 2 + 2);
  m(new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.4), M(wall)), 0, h / 2, -d + 2 - 0.2);
  for (const s of [-1, 1]) m(new THREE.Mesh(new THREE.BoxGeometry(0.4, h, d + 4), M(wall)), s * (w / 2 + 0.2), h / 2, -d / 2 + 2);
  return g;
}
const RX = -300, RX2 = -420;
const home = room(RX, '#f6dcc8', '#a8774a');
const kidRoom = room(RX2, '#cfe3ff', '#a8774a');
function mkBed(x, z, frame, blanket, w = 3.0) { const g = new THREE.Group(); g.position.set(x, 0, z); scene.add(g);
  const f = bx(w, 0.9, 5.0, M(frame)); f.position.y = 0.45; g.add(f); const hb = bx(w, 2.6, 0.3, M(frame)); hb.position.set(0, 1.3, -2.55); g.add(hb);
  const m = bx(w - 0.2, 0.4, 4.7, M('#ffffff')); m.position.y = 1.1; g.add(m); const p = bx(w * 0.6, 0.22, 0.9, M('#eef0ff')); p.position.set(0, 1.4, -1.9); g.add(p);
  const bl = bx(w - 0.1, 0.55, 3.2, M(blanket)); bl.position.set(0, 1.95, 0.75); g.add(bl); return g; }
const winT = cv(256, 256, g => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#0b1640'); gr.addColorStop(1, '#2a4380'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); g.fillStyle = '#fff'; for (let i = 0; i < 25; i++) g.fillRect((i * 97) % 256, (i * 61) % 200, 3, 3); g.fillStyle = '#e9e6da'; g.beginPath(); g.arc(190, 60, 26, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 12; g.strokeRect(0, 0, 256, 256); g.beginPath(); g.moveTo(128, 0); g.lineTo(128, 256); g.moveTo(0, 128); g.lineTo(256, 128); g.stroke(); });
// mesa del desayuno con tortitas
const table = new THREE.Group(); scene.add(table); table.position.set(RX + 3.5, 0, -4.5);
{ const top = bx(4.2, 0.25, 2.6, M('#c98a55')); top.position.y = 2.0; table.add(top);
  for (const [x, z] of [[-1.9, -1.1], [1.9, -1.1], [-1.9, 1.1], [1.9, 1.1]]) { const l = bx(0.22, 2.0, 0.22, M('#a0683a')); l.position.set(x, 1.0, z); table.add(l); }
  const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.06, 20), M('#ffffff')); plate.position.set(0, 2.16, 0.2); table.add(plate);
  for (let i = 0; i < 6; i++) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, 0.14, 20), M('#e8a84a')); p.position.set(Math.sin(i) * 0.04, 2.25 + i * 0.15, 0.2); table.add(p); }
  const syr = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.55, 0.06, 20), M('#8a4a14', { roughness: 0.2 })); syr.position.set(0, 3.12, 0.2); table.add(syr);
  const but = bx(0.3, 0.18, 0.3, M('#fff3a0')); but.position.set(0, 3.22, 0.2); table.add(but); }
table.position.set(RX + 0.5, 0, -1.2);
const bed = mkBed(RX2 - 3.5, -5.5, '#c98a55', '#8fb8ff');
const cushion = new THREE.Group(); scene.add(cushion); cushion.position.set(RX2 + 2.6, 0, -4.5);
{ const a = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.6, 0.55, 20), M('#c0392b')); a.position.y = 0.28; a.castShadow = true; cushion.add(a); const b = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.15, 0.12, 20), M('#f5d0a0')); b.position.y = 0.58; cushion.add(b); }
const winK = new THREE.Mesh(new THREE.PlaneGeometry(3, 3), new THREE.MeshBasicMaterial({ map: winT })); winK.position.set(RX2 + 1, 4.2, -9.98); scene.add(winK);
const winG = new THREE.Mesh(new THREE.PlaneGeometry(3, 3), new THREE.MeshBasicMaterial({ map: winT })); winG.position.set(RX + 5, 4.2, -9.98); scene.add(winG);
const jar = new THREE.Group(); scene.add(jar); jar.position.set(RX + 6.8, 0, -8.6);
{ const st = bx(2.0, 2.2, 1.4, M('#a0683a')); st.position.y = 1.1; jar.add(st); const gl = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, 1.2, 16), M('#cfe8ff', { transparent: true, opacity: 0.55, roughness: 0.1 })); gl.position.y = 2.8; jar.add(gl);
  for (let i = 0; i < 6; i++) { const b = mkBis(0.6); b.position.set(Math.sin(i) * 0.25, 2.4 + i * 0.12, Math.cos(i) * 0.2); b.rotation.y = i; jar.add(b); }
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.65, 0.65, 0.15, 16), M('#e8303a')); lid.position.y = 3.45; jar.add(lid);
  const lab = signMesh('GALLETAS', '#ffffff', '#c94b7b', 1.5, 0.4, 256, 64); lab.position.set(0, 2.75, 0.62); jar.add(lab); }
const photo = signMesh('', '#e9d7b0', '#000', 1.8, 1.4, 128, 100); photo.position.set(RX - 3, 4.4, -9.98); scene.add(photo);
const lamp = new THREE.PointLight('#ffd9a0', 0, 30, 1.2); lamp.position.set(RX, 5.5, -3); scene.add(lamp);
const lamp2 = new THREE.PointLight('#ffd9a0', 0, 30, 1.2); lamp2.position.set(RX2, 5.5, -2); scene.add(lamp2);
// ---------- personajes ----------
function addCollar(ch, col = '#e8303a') { const c = bx(1.18, 0.3, 1.18, M(col)); c.position.y = 4.0; ch.body.add(c); ch.collar = c; const p = new THREE.Group(); p.position.set(0, 3.95, 0.62); ch.body.add(p); ch.neck = p; }
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 }); addCollar(kid, '#2f8ff0');
const lady = makeChar({ shirt: '#9b59b6', pants: '#333', hair: 'long', hairColor: '#d9a441', lashes: true, scale: 0.72 }); addCollar(lady, '#ffd21f');
const baker = makeChar({ shirt: '#ffffff', coat: '#f1ece2', pants: '#4a4a5a', hair: 'short', hairColor: '#5a3a20', scale: 0.74 }); addCollar(baker, '#2fc49a');
{ const h = new THREE.Group(); const t = bx(1.0, 0.7, 1.0, M('#ffffff')); t.position.y = 1.7; h.add(t); const tt = new THREE.Mesh(new THREE.SphereGeometry(0.75, 12, 8), M('#ffffff')); tt.scale.y = 0.6; tt.position.y = 2.15; h.add(tt); baker.headG.add(h);
  const bag = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.2, 2.6, 10), M('#e0a050')); bag.rotation.x = Math.PI / 2; bag.position.set(0, 0, 0.6); baker.handR.add(bag); }
const granny = makeChar({ shirt: '#9b6bc0', pants: '#5a5a6a', hair: 'bun', hairColor: '#e2e2e2', lashes: true, scale: 0.64 });
{ const fr = M('#c9a227', { metalness: 0.5 }); for (const x of [-0.22, 0.22]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.035, 6, 18), fr); r.position.set(x, 0.69, 0.68); granny.headG.add(r); }
  const br = bx(0.12, 0.03, 0.03, fr); br.position.set(0, 0.71, 0.68); granny.headG.add(br);
  const cr = new THREE.Group(); const gm = M('#f2c230', { metalness: 0.7, roughness: 0.25 }); const ring = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.35, 16, 1, true), gm); ring.material.side = THREE.DoubleSide; cr.add(ring);
  for (let i = 0; i < 6; i++) { const p = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.4, 4), gm); const a = i / 6 * Math.PI * 2; p.position.set(Math.sin(a) * 0.6, 0.35, Math.cos(a) * 0.6); cr.add(p); }
  cr.position.y = 1.85; granny.headG.add(cr); granny.crown = cr; cr.visible = false; }
const young = makeChar({ shirt: '#e85a8a', pants: '#3a3a5a', hair: 'bun', hairColor: '#6b3f22', lashes: true, scale: 0.66 });
const crowd = [];
const shirts = ['#e74c3c', '#3498db', '#2ecc71', '#f1c40f', '#1abc9c', '#e67e22'];
for (let i = 0; i < 6; i++) { const c = makeChar({ shirt: shirts[i], pants: ['#2f4f8f', '#333', '#5a3a2a'][i % 3], hair: i % 3 === 0 ? 'long' : 'short', hairColor: ['#2b1a10', '#6b3f22', '#d9a441', '#111'][i % 4], lashes: i % 3 === 0, scale: 0.68 + rnd() * 0.08 }); addCollar(c, ['#ff8a1c', '#8a4fb3', '#e8303a', '#2fa8e8', '#ff6fae', '#3cc84a'][i]); crowd.push(c); }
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
function _crowdPlaza(t, face, ps, look = null) {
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
// ---------- ayudas de esta historia ----------
const S = [];
const shot = (s, f) => S.push({ s, f });
const RY = { px: Math.PI / 2, nx: -Math.PI / 2, pz: 0, nz: Math.PI };
function leashDH(dog, ch, sag = 0.4) { ch.g.updateMatrixWorld(true); dog.g.updateMatrixWorld(true); leash(wpos(dog.mouth), wpos(ch.neck), '#e8303a', sag); }
function pair(t, dog, ch, x, z, dir, face = 'meh', y = 0, ds = 0.8, gap = 3.3, dm = 'walk', hp = 'walk') { const ry = dir > 0 ? RY.px : RY.nx;
  putD(dog, x, y, z, ry, t, dm, ds); put(ch, x - dir * gap, y, z, ry, hp, face, t); leashDH(dog, ch); }
function nightSt() { setSky('night'); hemi.intensity = 1.4; streetL.intensity = 50; litW.forEach(w => w.visible = true); }
function inside(room, mode = 'night') { if (mode === 'night') { setSky('night', null); hemi.intensity = 1.35; hemi.color.set('#8a9ad0'); sun.intensity = 0.45; }
  else { setSky('day', null); hemi.intensity = 1.3; sun.intensity = 1.6; } props.stars.visible = false; (room === 2 ? lamp2 : lamp).intensity = 60; }
const ROW = i => [RX - 6.6 + i * 1.25, -6.2];
const rowDogs = () => [mutts[0], mutts[1], toby, mutts[2], mutts[3], mutts[4], mutts[5]];
function row(t, mode, nose = 0) { rowDogs().forEach((d, i) => { const [x, z] = ROW(i); putD(d, x, 0.05, z, 0, t + i * 0.3, mode, 0.68); d.bisNose.visible = nose && i < nose; }); }
const GR = [RX + 5.2, -3.4]; const MD = [RX + 2.6, -5.2];
function grannyMayor(t, face = 'smug', ps = 'pointFwd', md = 'sit') { put(granny, GR[0], 0.05, GR[1], -Math.PI / 2 - 0.25, ps, face, t); putD(mayorD, MD[0], 0.05, MD[1], 0.35, t, md, 0.72);
  granny.g.updateMatrixWorld(true); mayorD.g.updateMatrixWorld(true); leash(wpos(mayorD.mouth), wpos(granny.handR), '#e0b23a', 0.5); }
const PZ = [80, 9];
// 0 · gancho: perros que pasean humanos
shot(0, (lt, d, t) => { setSky('day'); fx.pop = WT(0, 'perros');
  const px = -12 + t * 2.3; pair(t, mutts[0], crowd[0], px, 2.2, 1, 'meh'); pair(t, mutts[1], crowd[1], -2 - t * 2.3, -2.2, -1, 'smile'); pair(t, mutts[3], crowd[3], px - 9, 5.5, 1, 'meh', 0.3);
  cam(lt, d, V(px + 5, 9, 9), V(px + 3.5, 4.2, 8.0), V(px - 2.5, 1.0, 1.5), V(px - 2.0, 1.6, 1.5), 50); });
// 1 · el alcalde es un caniche
shot(LS(1), (lt, d, t) => { setSky('day'); fx.pop = WT(1, 'caniche'); props.crate.visible = true;
  putD(mayorD, PZ[0], 2.0, PZ[1], 0, t, t > WT(1, 'caniche') ? 'bark' : 'idle', 0.9);
  [[-4.5, 12.5], [4.6, 12.2], [-6.5, 10.5], [6.8, 10.2]].forEach(([dx, dz], i) => { const c = crowd[i + 1]; put(c, PZ[0] + dx, 0.3, dz, facing(PZ[0] + dx, dz, PZ[0], PZ[1]), 'idle', 'meh', t + i); });
  cam(lt, d, V(PZ[0] + 2.4, 3.6, PZ[1] + 8.5), V(PZ[0] + 1.2, 3.4, PZ[1] + 6.2), V(PZ[0], 3.4, PZ[1]), V(PZ[0], 3.5, PZ[1]), 50); });
// 2 · la policía, chihuahuas
shot(WT(1, 'la') - 0.1, (lt, d, t) => { setSky('day'); fx.pop = WT(1, 'chihuahuas');
  chis.forEach((c, i) => putD(c, -13.6 + i * 1.6, 0.3, -6.3 + (i === 1 ? 0.5 : 0), 0, t + i * 0.4, (i === 1 && t > WT(1, 'chihuahuas')) ? 'bark' : 'idle', 0.5));
  cam(lt, d, V(-9.5, 1.5, 0.2), V(-10.8, 1.3, -1.4), V(-12.2, 1.6, -7), V(-12.1, 1.5, -7), 50); });
// 3 · y los humanos... llevamos correa
shot(LS(2), (lt, d, t) => { setSky('day'); fx.pop = WT(2, 'correa'); put(kid, 30, 0, 1, RY.px - 0.5, 'idle', t > WT(2, 'correa') ? 'sad' : 'meh', t);
  putD(toby, 33.2, 0, -0.6, RY.px, t, 'idle', 0.8); leashDH(toby, kid, 0.3);
  faceCam(lt, d, kid, 30, 0, 1, RY.px - 0.5, 3.6, 3.1, -0.8, 48, -1.6); });
// 4 · para ir a por el pan
shot(LS(3), (lt, d, t) => { setSky('day'); pair(t, mutts[2], baker, 22.5 + lt * 2.2, -6.6, 1, 'happy', 0.3, 0.8, 3.4, 'walk', 'walk'); baker.armR.rotation.x = -0.6; fx.pop = WT(3, 'pan');
  cam(lt, d, V(18, 3.4, 4.5), V(20.5, 3.0, 3.5), V(21.5, 2.2, -6.5), V(23.5, 2.2, -6.5), 50); });
// 5 · tu perro te saca a pasear
shot(WT(3, 'tu') - 0.1, (lt, d, t) => { setSky('day'); const px = 42 + lt * 2.3; pair(t, mutts[4], crowd[4], px, 2.0, 1, 'meh');
  cam(lt, d, V(px - 1.0, 2.8, 11.5), V(px - 0.2, 2.6, 10.6), V(px - 1.6, 1.8, 2), V(px - 1.4, 1.8, 2), 50); });
// 6 · si te portas bien, te dan una galleta
shot(LS(4), (lt, d, t) => { setSky('day'); const tg = WT(4, 'galleta'); fx.pop = tg; const got = t > tg;
  put(crowd[2], -1.0, 0.3, 5.6, RY.px, got ? 'hold' : 'idle', got ? 'grin' : 'happy', t); putD(mutts[1], 1.2, 0.3, 5.6, RY.nx, t, 'wag', 0.8); mutts[1].bisMouth.visible = !got;
  if (got) { crowd[2].g.updateMatrixWorld(true); handBis.visible = true; handBis.position.copy(wpos(crowd[2].handR)); handBis.position.y += 0.15; handBis.rotation.set(0, 0.3, 0); }
  cam(lt, d, V(0.6, 2.6, -3.6), V(0.1, 2.4, -2.6), V(0, 1.7, 5.6), V(0, 1.6, 5.6), 50); });
// 7 · y si le ladras a un perro, multa
shot(LS(5), (lt, d, t) => { setSky('day'); const tm = WT(5, 'multa'); fx.boom = tm; fx.multa = tm;
  put(lady, -19.4, 0.3, -6.4, RY.px, t > tm ? 'scared' : 'idle', t > tm ? 'shock' : 'meh', t); putD(chis[0], -17.6, 0.3, -6.4, RY.nx, t, t > tm - 0.3 ? 'bark' : 'idle', 0.55);
  cam(lt, d, V(-18.3, 2.8, 2.6), V(-18.5, 2.6, 1.4), V(-18.5, 1.9, -6.4), V(-18.5, 1.9, -6.4), 50); });
// 8 · ¡pero si solo he estornudado!
shot(LS(6) - 0.05, (lt, d, t) => { setSky('day'); put(lady, -20.2, 0.3, -6.4, RY.px + 0.4, 'shrug', 'shock', t); putD(chis[0], -17.6, 0.3, -6.4, RY.nx, t, 'bark', 0.55);
  faceCam(lt, d, lady, -20.2, 0.3, -6.4, RY.px + 0.4, 2.4, 2.0, 0.4, 45); });
// 9 · mi dueño se llama Toby
shot(LS(7), (lt, d, t) => { setSky('day'); fx.toby = WT(7, 'toby'); fx.pop = fx.toby; putD(toby, 40, 0.3, 6.0, RY.nz, t, 'wag', 0.85);
  dogCam(lt, d, toby, 40, 0.3, 6.0, RY.nz, 0.85, 4.6, 3.7, 0.4, 46, 0.4); });
// 10 · es muy bueno
shot(WT(7, 'es') - 0.1, (lt, d, t) => { setSky('day'); put(kid, 38.4, 0.3, 5.8, RY.px - 0.6, 'hold', 'grin', t);
  putD(toby, 40.4, 0.3 + Math.abs(Math.sin(t * 6)) * 0.9, 5.4, RY.nx + 0.4, t, 'wag', 0.85); leashDH(toby, kid, 0.25); fx.heart = WT(7, 'bueno');
  cam(lt, d, V(37.8, 2.8, -2.6), V(38.6, 2.6, -1.6), V(39.4, 1.9, 5.6), V(39.4, 1.9, 5.6), 50); });
// 11 · pero tira muchísimo
shot(WT(7, 'pero') - 0.1, (lt, d, t) => { setSky('day'); const px = 22 - lt * 7.5; shake = 0.06; fx.pop = WT(7, 'muchisimo');
  putD(toby, px, 0, 1, RY.nx, t, 'run', 0.85); put(kid, px + 3.0, 0, 1, RY.nx, 'run', 'scared', t); kid.body.rotation.x = 0.35; leashDH(toby, kid, 0.02);
  cam(lt, d, V(px - 8.5, 2.2, 4.6), V(px - 7.6, 2.0, 4.0), V(px + 1.2, 1.6, 0.6), V(px + 1.2, 1.6, 0.6), 50); });
// 12 · cada noche, a las doce
shot(LS(8), (lt, d, t) => { inside(2); lie(kid, bed, 'blink', t); kid.collar.visible = false; putD(toby, cushion.position.x, 0.62, cushion.position.z, -0.8, t, 'sleep', 0.75);
  fx.clock = WT(8, 'doce'); fx.ding = fx.clock;
  cam(lt, d, V(RX2 - 0.5, 5.2, 5.5), V(RX2 - 0.2, 4.8, 4.2), V(RX2 - 0.5, 1.6, -4.8), V(RX2 - 0.4, 1.6, -4.8), 50); });
// 13 · Toby desaparece
shot(WT(8, 'toby') - 0.1, (lt, d, t) => { inside(2); lie(kid, bed, t > WT(8, 'desaparece') + 0.2 ? 'shock' : 'blink', t); kid.collar.visible = false; fx.q = WT(8, 'desaparece'); fx.pop = fx.q;
  if (t < WT(8, 'desaparece')) putD(toby, cushion.position.x, 0.62, cushion.position.z, -0.8, t, 'sleep', 0.75);
  cam(lt, d, V(RX2 + 3.6, 3.2, 1.6), V(RX2 + 3.2, 2.8, 0.6), V(RX2 + 2.4, 0.6, -4.6), V(RX2 + 2.2, 0.8, -4.8), 50); });
// 14 · y todos los perros del pueblo, también
shot(LS(9), (lt, d, t) => { nightSt(); const all = [toby, mayorD, mutts[0], mutts[1], mutts[2], mutts[3], mutts[4], mutts[5], chis[2]];
  all.forEach((dg, i) => putD(dg, 22 - t * 0 - lt * 4.2 + i * 3.0, 0, (i % 2 ? 0.9 : -0.9), RY.nx, t + i * 0.2, 'walk', dg === chis[2] ? 0.5 : 0.75));
  cam(lt, d, V(30, 9, 6.5), V(25, 6.5, 6.0), V(19, 0.5, 0), V(16, 0.8, 0), 50); });
// 15 · una noche me soltó la correa
shot(LS(10), (lt, d, t) => { nightSt(); const ts = WT(10, 'solto') + 0.25; const off = t > ts;
  put(kid, 10, 0, 1, RY.nx, 'idle', off ? 'shock' : 'meh', t); putD(toby, 7.0, 0, 1, off ? RY.px : RY.nx, t, off ? 'idle' : 'idle', 0.8);
  if (off) { kid.g.updateMatrixWorld(true); leash(wpos(kid.neck), V(8.2, 0.08, 1.3), '#e8303a', 0.0); } else leashDH(toby, kid, 0.3); fx.pop = ts;
  cam(lt, d, V(8.3, 2.8, 10.4), V(8.5, 2.6, 9.4), V(8.6, 1.7, 1), V(8.6, 1.7, 1), 50); });
// 16 · me miró...
shot(WT(10, 'miro') - 0.1, (lt, d, t) => { nightSt(); putD(toby, 7.0, 0, 1, RY.px + 0.35, t, 'idle', 0.8); toby.head.rotation.z = Math.sin(t * 2) * 0.25;
  dogCam(lt, d, toby, 7.0, 0, 1, RY.px + 0.35, 0.8, 5.0, 4.4, 0, 44, 0.4); });
// 17 · y movió la cola. Sígueme.
shot(WT(10, 'movio') - 0.1, (lt, d, t) => { nightSt(); const tf = WT(10, 'sigueme'); fx.follow = tf; fx.ding = tf; const go = Math.max(0, t - tf - 0.2);
  const x = 7.0 - go * 3.2; putD(toby, x, 0, 1, RY.nx, t, go > 0 ? 'walk' : 'wag', 0.8);
  cam(lt, d, V(x + 4.8, 1.4, 3.4), V(x + 4.4, 1.5, 3.0), V(x, 1.3, 1), V(x, 1.3, 1), 50); });
// 18 · pasamos por la comisaría de los chihuahuas
shot(LS(11), (lt, d, t) => { nightSt(); const px = -4 - lt * 2.6; putD(toby, px - 2.4, 0, -1.6, RY.nx, t, 'walk', 0.8); put(kid, px, 0, -1.6, RY.nx, 'walk', 'meh', t); kid.collar.visible = false;
  chis.forEach((c, i) => putD(c, -13.6 + i * 1.6, 0.3, -6.4, 0.2, t + i, 'idle', 0.5)); polL.intensity = 30; polL.position.set(-12, 4.5, -7); polL.color.set(Math.floor(t * 4) % 2 ? '#ff2a2a' : '#2a5aff');
  cam(lt, d, V(-4.5, 4.2, 6.5), V(-7.5, 3.6, 5.5), V(-9.5, 2.0, -4.5), V(-11, 2.0, -4.5), 50); });
// 19 · ¡alto! ¿y su correa?
shot(LS(12) - 0.05, (lt, d, t) => { nightSt(); fx.pop = WT(12, 'alto'); putD(chis[1], -12, 0.3, -5.6, 0.25, t, 'bark', 0.5); putD(chis[0], -13.6, 0.3, -6.4, 0.2, t, 'idle', 0.5);
  polL.intensity = 30; polL.position.set(-12, 3.0, -4.5); polL.color.set(Math.floor(t * 4) % 2 ? '#ff2a2a' : '#2a5aff');
  dogCam(lt, d, chis[1], -12, 0.3, -5.6, 0.25, 0.5, 2.6, 2.1, -0.2, 46, 0.15); });
// 20 · Toby ladró una vez
shot(LS(13), (lt, d, t) => { nightSt(); const tb = WT(13, 'ladro'); fx.guau = tb; fx.boom = tb; const after = t > tb + 0.15;
  put(kid, -8.6, 0, -2.6, RY.nx + 0.3, 'idle', 'meh', t); kid.collar.visible = false; putD(toby, -11, 0, -2.2, RY.nz, t, t > tb - 0.1 && t < tb + 0.6 ? 'bark' : 'idle', 0.8);
  chis.forEach((c, i) => putD(c, -13.4 + i * 1.5, 0.3, -6.4, 0, t + i, after ? 'sad' : 'bark', 0.5 * (after ? 0.92 : 1)));
  polL.intensity = 26; polL.position.set(-12, 4.0, -5); polL.color.set(Math.floor(t * 4) % 2 ? '#ff2a2a' : '#2a5aff');
  cam(lt, d, V(-14.6, 2.6, 3.6), V(-14.0, 2.4, 2.8), V(-11.4, 1.2, -3.6), V(-11.4, 1.2, -3.6), 50); });
// 21 · y nos dejaron pasar
shot(WT(13, 'y') - 0.1, (lt, d, t) => { nightSt(); const px = -10.5 - lt * 2.6; put(kid, px + 2.2, 0, -1.8, RY.nx, 'walk', 'happy', t); kid.collar.visible = false; putD(toby, px, 0, -1.8, RY.nx, t, 'walk', 0.8);
  chis.forEach((c, i) => putD(c, -14.4 + i * 1.5, 0.3, -6.0, 0.3, t + i, 'sit', 0.5));
  polL.intensity = 26; polL.position.set(-13, 4.0, -5); polL.color.set(Math.floor(t * 4) % 2 ? '#ff2a2a' : '#2a5aff');
  cam(lt, d, V(-20.5, 2.6, 3.4), V(-19.5, 2.4, 2.6), V(-13, 1.4, -3.4), V(-13.5, 1.4, -3.4), 50); });
// 22 · llegamos a casa de mi abuela
shot(LS(14), (lt, d, t) => { nightSt(); const k = Ez.out(clamp(lt / 1.6)); const x = -43.5 - 3.5 * k, z = -3.5 - 3.2 * k;
  put(kid, x + 1.4, 0.3, z + 0.6, -2.6, k < 1 ? 'walk' : 'idle', 'meh', t); kid.collar.visible = false; putD(toby, x - 0.6, 0.3, z - 0.3, -2.6, t, k < 1 ? 'walk' : 'wag', 0.8);
  cam(lt, d, V(-41, 3.4, 6.2), V(-43, 3.2, 4.6), V(-47.5, 3.6, -9), V(-47.8, 3.8, -9), 50); });
// 23 · por la ventana vi al alcalde caniche... con correa
shot(WT(14, 'por') - 0.1, (lt, d, t) => { inside(1); fx.window = 1; fx.pop = WT(14, 'correa'); grannyMayor(t); row(t, 'idle');
  cam(lt, d, V(MD[0] - 0.6, 2.8, 4.2), V(MD[0] - 0.3, 2.6, 3.0), V(MD[0], 1.5, MD[1]), V(MD[0], 1.5, MD[1]), 40); });
// 24 · y al otro lado de la correa... mi abuela
shot(LS(15), (lt, d, t) => { inside(1); fx.window = 1; fx.pop = WT(15, 'abuela'); grannyMayor(t, t > WT(15, 'abuela') ? 'smug' : 'meh'); row(t, 'idle');
  const k = Ez.io(clamp((t - LS(15)) / (WT(15, 'abuela') - LS(15)))); const tg = V(MD[0], 1.5, MD[1]).lerp(V(GR[0], 2.4, GR[1]), k);
  camera.position.set(MD[0] - 0.3 + 1.6 * k, 2.6 + 0.2 * k, 3.0 + 0.6 * k); camera.fov = 40; camera.updateProjectionMatrix(); camera.lookAt(tg); sun.target.position.copy(tg); sun.position.copy(tg).add(V(40, 80, 30)); });
// 25 · sentados
shot(LS(16) - 0.05, (lt, d, t) => { inside(1); grannyMayor(t, 'angry', 'point'); row(t, 'idle');
  faceCam(lt, d, granny, GR[0], 0.05, GR[1], -Math.PI / 2 - 0.25, 2.4, 2.0, 0.5, 45); });
// 26 · muy bien (todos se sientan)
shot(WT(16, 'muy') - 0.1, (lt, d, t) => { inside(1); grannyMayor(t, 'smile', 'hold'); row(t, 'sit'); fx.pop = WT(16, 'muy');
  cam(lt, d, V(RX - 2.4, 3.0, 6.2), V(RX - 1.8, 2.8, 5.0), V(RX - 2.2, 1.2, -6.2), V(RX - 1.8, 1.2, -6.2), 52); });
// 27 · galleta para todos
shot(WT(16, 'galleta') - 0.1, (lt, d, t) => { inside(1); grannyMayor(t, 'happy', 'point'); const t0 = WT(16, 'galleta'); const rd = rowDogs();
  let n = 0; rd.forEach((dg, i) => { if (t > t0 + 0.15 + i * 0.12) n = i + 1; }); row(t, 'sit', n); fx.pop = t0 + 0.15; fx.pop2 = t0 + 0.5; fx.pop3 = t0 + 0.85;
  cam(lt, d, V(RX + 7.4, 4.2, 1.2), V(RX + 7.0, 4.0, 0.4), V(RX - 1.6, 1.3, -6.2), V(RX - 1.8, 1.3, -6.2), 50); });
// 28 · todos los perros del pueblo estaban allí
shot(LS(17), (lt, d, t) => { inside(1); row(t, 'sit', 9); grannyMayor(t, 'smug', 'hold'); mayorD.bisNose.visible = true;
  cam(lt, d, V(RX - 1.2, 6.4, 8.5), V(RX - 1.4, 5.4, 7.0), V(RX - 1.4, 1.4, -6.0), V(RX - 1.4, 1.4, -6.0), 50); });
// 29 · en fila, esperando su galleta
shot(WT(17, 'en') - 0.1, (lt, d, t) => { inside(1); row(t, 'sit', 9); rowDogs().forEach(dg => dg.head.rotation.z = Math.sin(t * 3 + dg.g.position.x) * 0.05);
  cam(lt, d, V(RX + 1.6, 1.7, -2.6), V(RX - 4.6, 1.7, -2.6), V(RX - 0.6, 1.3, -6.2), V(RX - 6.8, 1.3, -6.2), 50, Ez.lin); });
// 30 · hace cuarenta años (flashback)
shot(LS(18), (lt, d, t) => { setSky('day'); fx.sepia = 1; fx.ago = LS(18) + 0.1; props.crate.visible = false;
  put(young, 74.5, 0.3, 7.5, RY.px, 'point', 'determined', t); [mutts[0], toby, mutts[2], mutts[4]].forEach((dg, i) => putD(dg, 78 + i * 1.3, 0.3, 7.5, RY.nx, t + i, 'sit', 0.42));
  cam(lt, d, V(78, 2.8, 17.5), V(78, 2.6, 16.0), V(77.8, 1.7, 7.5), V(77.8, 1.7, 7.5), 50); });
// 31 · mi abuela adiestró a todos los perros
shot(WT(18, 'adiestro') - 0.1, (lt, d, t) => { setSky('day'); fx.sepia = 1; props.crate.visible = false; const t0 = WT(18, 'adiestro');
  put(young, 74.5, 0.3, 7.5, RY.px, 'armsUp', 'happy', t); [mutts[0], toby, mutts[2], mutts[4]].forEach((dg, i) => { const j = clamp((t - t0 - i * 0.18) / 0.45); putD(dg, 78 + i * 1.3, 0.3 + Math.sin(j * Math.PI) * 1.4, 7.5, RY.nx, t + i, j > 0 && j < 1 ? 'run' : 'sit', 0.42); });
  fx.pop = t0; fx.pop2 = t0 + 0.36;
  cam(lt, d, V(82.5, 2.0, 12.0), V(81.5, 2.2, 11.4), V(77.5, 1.5, 7.5), V(77.5, 1.6, 7.5), 50); });
// 32 · los perros mandan en el pueblo...
shot(LS(19), (lt, d, t) => { setSky('day'); props.crate.visible = true; putD(mayorD, PZ[0], 2.0, PZ[1], 0, t, 'bark', 0.9);
  [[-4.5, 12.5], [4.6, 12.2], [-6.5, 10.5], [6.8, 10.2], [-2, 15], [2.5, 15.5]].forEach(([dx, dz], i) => { const c = crowd[i]; put(c, PZ[0] + dx, 0.3, dz, facing(PZ[0] + dx, dz, PZ[0], PZ[1]), 'idle', 'meh', t + i); });
  cam(lt, d, V(PZ[0] + 9, 13, PZ[1] + 17), V(PZ[0] + 5, 10, PZ[1] + 12), V(PZ[0], 1.5, PZ[1] + 2), V(PZ[0], 2, PZ[1] + 2), 50); });
// 33 · pero en los perros manda mi abuela
shot(WT(19, 'pero') - 0.1, (lt, d, t) => { setSky('day'); props.crate.visible = true; fx.pop = WT(19, 'abuela'); const k = Ez.out(clamp(lt / 1.2));
  const gx = PZ[0] - 3.2, gz = PZ[1] + 4.6 - 0.8 * k; put(granny, gx, 0.3, gz, -0.15, k < 1 ? 'walk' : 'hips', 'smug', t); granny.crown.visible = true;
  putD(mayorD, PZ[0] - 0.8, 0.3, PZ[1] + 4.2 - 0.6 * k, -0.4, t, k < 1 ? 'walk' : 'sit', 0.72); granny.g.updateMatrixWorld(true); mayorD.g.updateMatrixWorld(true); leash(wpos(mayorD.mouth), wpos(granny.handR), '#e0b23a', 0.4);
  [[-6.5, 10.5], [5.6, 10.8]].forEach(([dx, dz], i) => put(crowd[i + 2], PZ[0] + dx, 0.3, dz + 2, facing(PZ[0] + dx, dz + 2, gx, gz), 'idle', 'shock', t));
  cam(lt, d, V(PZ[0] - 1.0, 2.7, PZ[1] + 13.5), V(PZ[0] - 1.6, 2.5, PZ[1] + 11.8), V(PZ[0] - 2.0, 2.2, PZ[1] + 4.2), V(PZ[0] - 2.0, 2.3, PZ[1] + 4.2), 50); });
// 34 · ahora ceno con ella cada noche
shot(LS(20), (lt, d, t) => { inside(1); table.visible = true; const tx = table.position.x, tz = table.position.z; put(granny, tx + 2.9, 0.05, tz - 0.2, -Math.PI / 2, 'hold', 'smile', t);
  put(kid, tx - 2.9, 0.05, tz + 0.2, Math.PI / 2, 'hold', 'grin', t); kid.collar.visible = false; putD(toby, tx - 2.6, 0.05, tz + 2.4, Math.PI / 2 + 0.6, t, 'sit', 0.68); toby.bisMouth.visible = true;
  cam(lt, d, V(tx + 0.6, 5.2, tz + 13), V(tx + 0.4, 4.8, tz + 11.6), V(tx, 2.4, tz), V(tx, 2.4, tz), 50); });
// 35 · y Toby me deja ir sin correa
shot(WT(20, 'y') - 0.1, (lt, d, t) => { setSky('day'); const px = -18 + lt * 2.3; put(kid, px, 0, 1.2, RY.px, 'walk', 'happy', t); kid.collar.visible = false; putD(toby, px + 0.4, 0, -0.9, RY.px, t, 'walk', 0.8); fx.pop = WT(20, 'sin');
  cam(lt, d, V(px + 7.5, 2.6, 3.4), V(px + 6.4, 2.4, 2.8), V(px, 1.8, 0.2), V(px, 1.8, 0.2), 50); });
// 36 · dale like y suscríbete
shot(LS(21), (lt, d, t) => { setSky('day'); fx.sub = WT(21, 'suscribete'); put(kid, 29.4, 0, 1, 0.2, 'wave', 'happy', t); kid.collar.visible = false; putD(toby, 31.4, 0, 1.4, -0.3, t, 'wag', 0.8);
  cam(lt, d, V(30.2, 2.5, 9.4), V(30.4, 2.4, 8.2), V(30.4, 2.0, 1.2), V(30.4, 2.0, 1.2), 50); });
// 37 · o te quedas sin galleta
shot(WT(21, 'o') - 0.1, (lt, d, t) => { setSky('day'); const tg = WT(21, 'galleta'); fx.pop = tg; putD(toby, 31.4, 0, 1.4, -0.3, t, t > tg ? 'wag' : 'sit', 0.8); toby.bisMouth.visible = t < tg;
  dogCam(lt, d, toby, 31.4, 0, 1.4, -0.3, 0.8, 4.0, 3.4, 0.2, 46, 0.4); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);
// ---------- subtítulos ----------
const KEY = new Set(['perros', 'alcalde', 'caniche', 'policia', 'chihuahuas', 'humanos', 'correa', 'pan', 'galleta', 'multa', 'estornudado', 'toby', 'muchisimo', 'noche', 'doce', 'desaparece', 'todos', 'solto', 'cola', 'sigueme', 'comisaria', 'alto', 'ladro', 'abuela', 'sentados', 'cuarenta', 'adiestro', 'manda', 'ceno', 'like', 'suscribete']);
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
function under(t) {
  if (fx.sepia) { ctx.save(); ctx.globalCompositeOperation = 'color'; ctx.fillStyle = '#a8804a'; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = '#f3e2c0'; ctx.fillRect(0, 0, W, H); ctx.restore(); }
  if (fx.window) { const m = W * 0.07, b = W * 0.045; ctx.fillStyle = '#141b33'; ctx.fillRect(0, 0, W, m); ctx.fillRect(0, H - m, W, m); ctx.fillRect(0, 0, m, H); ctx.fillRect(W - m, 0, m, H);
    ctx.fillStyle = '#6b4424'; ctx.fillRect(m, m, W - 2 * m, b); ctx.fillRect(m, H - m - b, W - 2 * m, b); ctx.fillRect(m, m, b, H - 2 * m); ctx.fillRect(W - m - b, m, b, H - 2 * m);
    ctx.fillRect(W / 2 - b * 0.35, m, b * 0.7, H - 2 * m); ctx.fillRect(m, H * 0.42, W - 2 * m, b * 0.7);
    ctx.fillStyle = 'rgba(180,210,255,0.07)'; ctx.fillRect(m + b, m + b, W - 2 * m - 2 * b, H - 2 * m - 2 * b); }
}
function overlays(t) {
  if (fx.multa != null && t > fx.multa) { const k = Ez.back(clamp((t - fx.multa) / 0.3)); ctx.save(); ctx.translate(W / 2, H * 0.2); ctx.rotate(-0.12); ctx.scale(k, k);
    ctx.strokeStyle = '#e8303a'; ctx.lineWidth = W * 0.018; rrect(-W * 0.3, -W * 0.1, W * 0.6, W * 0.2, W * 0.03); ctx.stroke(); drawText('¡MULTA!', 0, 6, W * 0.13, '#e8303a', '#ffffff', 0.14); ctx.restore(); }
  if (fx.toby != null) bigWord('TOBY', fx.toby, t, W / 2, H * 0.16, W * 0.16, -0.05, '#2f8ff0');
  if (fx.heart != null && t > fx.heart) { for (let i = 0; i < 3; i++) { const k = clamp((t - fx.heart - i * 0.2) / 1.2); if (k <= 0 || k >= 1) continue; ctx.save(); ctx.globalAlpha = 1 - k; ctx.translate(W * (0.42 + i * 0.09), H * (0.33 - k * 0.12)); ctx.scale(1.2, 1.2);
    ctx.fillStyle = '#ff4a7a'; ctx.beginPath(); ctx.moveTo(0, 30); ctx.bezierCurveTo(-60, -10, -30, -55, 0, -22); ctx.bezierCurveTo(30, -55, 60, -10, 0, 30); ctx.fill(); ctx.restore(); } }
  if (fx.clock != null && t > fx.clock - 0.1) { const k = Ez.back(clamp((t - fx.clock + 0.1) / 0.35)); const R = W * 0.13; ctx.save(); ctx.translate(W / 2, H * 0.17); ctx.scale(k, k);
    ctx.fillStyle = '#ffffff'; ctx.strokeStyle = '#16161c'; ctx.lineWidth = R * 0.12; ctx.beginPath(); ctx.arc(0, 0, R, 0, 7); ctx.fill(); ctx.stroke();
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; ctx.fillStyle = '#16161c'; ctx.fillRect(Math.sin(a) * R * 0.78 - 4, -Math.cos(a) * R * 0.78 - 4, 8, 8); }
    ctx.lineCap = 'round'; ctx.lineWidth = R * 0.09; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -R * 0.5); ctx.stroke(); ctx.lineWidth = R * 0.06; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -R * 0.75); ctx.stroke();
    drawText('00:00', 0, R * 1.45, W * 0.08, '#ffb21a'); ctx.restore(); }
  if (fx.q != null) bigWord('?', fx.q, t, W / 2, H * 0.2, W * 0.3, 0.1, '#ffb21a');
  if (fx.follow != null) bigWord('¡SÍGUEME!', fx.follow, t, W / 2, H * 0.2, W * 0.14, -0.05, '#ffb21a');
  if (fx.guau != null && t > fx.guau) { const k = Ez.back(clamp((t - fx.guau) / 0.3)); ctx.save(); ctx.translate(W * 0.5, H * 0.2); ctx.scale(k, k); ctx.fillStyle = '#ffffff';
    rrect(-W * 0.26, -W * 0.1, W * 0.52, W * 0.2, W * 0.08); ctx.fill(); ctx.beginPath(); ctx.moveTo(-W * 0.06, W * 0.09); ctx.lineTo(-W * 0.12, W * 0.2); ctx.lineTo(W * 0.03, W * 0.09); ctx.fill();
    ctx.font = `900 ${W * 0.11}px Montserrat`; ctx.fillStyle = '#16161c'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('¡GUAU!', 0, 6); ctx.restore(); }
  if (fx.ago != null) bigWord('HACE 40 AÑOS', fx.ago, t, W / 2, H * 0.14, W * 0.1, 0, '#ffffff');
  if (fx.sub != null && t > fx.sub - 0.1) { const k = Ez.back(clamp((t - fx.sub + 0.1) / 0.35)); ctx.save(); ctx.translate(W / 2, H * 0.82); ctx.scale(k, k);
    ctx.fillStyle = '#ffffff'; rrect(-W * 0.33, -W * 0.08, W * 0.66, W * 0.16, W * 0.035); ctx.fill();
    ctx.fillStyle = '#e8303a'; rrect(-W * 0.31, -W * 0.065, W * 0.62, W * 0.13, W * 0.03); ctx.fill();
    ctx.font = `900 ${W * 0.068}px Montserrat`; ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('SUSCRÍBETE', 0, 4); ctx.restore(); }
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, fx.sepia ? 'rgba(40,20,0,0.5)' : 'rgba(0,0,0,0.28)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

// ---------- render ----------
export const events = [];
function reset() {
  chars.forEach(c => { c.g.visible = false; c.g.rotation.set(0, 0, 0); const s = c.o.scale || 0.75; c.g.scale.setScalar(s); c.body.rotation.x = 0; if (c.collar) c.collar.visible = true; });
  dogs.forEach(d => { d.g.visible = false; d.bisNose.visible = false; d.bisMouth.visible = false; });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon']) props[k].visible = false;
  props.crate.visible = true; table.visible = false; granny.crown.visible = false; LP.forEach(m => m.visible = false); lpi = 0; handBis.visible = false; flyBis.forEach(b => b.visible = false);
  litW.forEach(w => w.visible = false); lamp.intensity = 0; lamp2.intensity = 0; streetL.intensity = 0; polL.intensity = 0;
  tower.set(0); shake = 0; fx = {}; camera.far = 30000;
}
window.renderAt = (t, q = 0.9) => {
  reset(); const s = S.find(s => t >= s.s && t < s.e) || S[S.length - 1];
  s.f(t - s.s, s.e - s.s, t);
  if (streetL.intensity > 0) streetL.position.copy(camera.position).add(V(0, 3, 0));
  renderer.render(scene, camera);
  ctx.drawImage(renderer.domElement, 0, 0); under(t); drawSubs(t); overlays(t);
  return q ? out.toDataURL('image/jpeg', q) : null;
};
window.soundEvents = () => {
  const ev = [];
  S.forEach((s, i) => { reset(); s.f(0.01, s.e - s.s, s.s + 0.01); for (const k of ['pop', 'pop2', 'pop3']) if (fx[k]) ev.push(['pop', fx[k]]); if (fx.boom) ev.push(['boom', fx.boom]); if (fx.ding) ev.push(['ding', fx.ding]); if (fx.sub) ev.push(['ding', fx.sub]);  ev.push(['cut', s.s, i]); });
  return ev;
};
window.DUR = DUR; window.SHOTS = S.map(s => [s.s, s.e]);
window.READY = true;
