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
// ---------- pozo de los deseos (plaza, x=68) ----------
const WX = 68, WZ = 4, WY = 0.3;
const well = new THREE.Group(); scene.add(well); well.position.set(WX, WY, WZ);
{ const stoneT = cv(256, 64, g => { g.fillStyle = '#a9a39a'; g.fillRect(0, 0, 256, 64); for (let r = 0; r < 4; r++) for (let i = 0; i < 9; i++) { g.fillStyle = ['#bdb6ab', '#9c968c', '#b2ab9f'][(i + r) % 3]; g.fillRect(i * 30 + (r % 2) * 15 - 10, r * 16 + 1, 27, 14); } });
  stoneT.wrapS = THREE.RepeatWrapping; stoneT.repeat.set(3, 1);
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.3, 1.8, 24, 1, true), new THREE.MeshStandardMaterial({ map: stoneT, side: THREE.DoubleSide, roughness: 0.9 })); ring.position.y = 0.9; ring.castShadow = true; well.add(ring);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(2.2, 0.25, 8, 28), M('#c8c1b4')); rim.rotation.x = Math.PI / 2; rim.position.y = 1.8; well.add(rim);
  const wat = new THREE.Mesh(new THREE.CircleGeometry(2.1, 28), M('#1d4f8a', { roughness: 0.1 })); wat.rotation.x = -Math.PI / 2; wat.position.y = 1.2; well.add(wat);
  for (const x of [-2.1, 2.1]) { const p = bx(0.35, 4.6, 0.35, M('#7a4f28')); p.position.set(x, 2.3, 0); well.add(p); }
  const beam = bx(4.8, 0.3, 0.3, M('#7a4f28')); beam.position.set(0, 4.3, 0); well.add(beam);
  const rg = new THREE.ConeGeometry(1, 1, 4); rg.rotateY(Math.PI / 4); const roof = new THREE.Mesh(rg, M('#b5483f', { flatShading: true })); roof.scale.set(3.9, 1.6, 2.6); roof.position.y = 5.2; roof.castShadow = true; well.add(roof);
  const rope = bx(0.05, 1.6, 0.05, M('#d9c08a')); rope.position.set(0, 3.5, 0); well.add(rope);
  const buck = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.28, 0.5, 12), M('#8a6a3a')); buck.position.set(0, 2.5, 0); well.add(buck);
  const sign = signMesh('POZO DE\nLOS DESEOS', '#2d1a4a', '#ffd23f', 3.0, 1.1, 384, 140); sign.position.set(0, 4.3, 0.2); well.add(sign); }
const glow = new THREE.Mesh(new THREE.CircleGeometry(2.1, 28), new THREE.MeshBasicMaterial({ color: '#ffe27a', transparent: true, opacity: 0 })); glow.rotation.x = -Math.PI / 2; glow.position.set(WX, WY + 1.22, WZ); scene.add(glow);
const wlight = new THREE.PointLight('#ffd66a', 0, 30, 1.4); wlight.position.set(WX, WY + 3, WZ); scene.add(wlight);
const sparks = new THREE.Group(); scene.add(sparks);
for (let i = 0; i < 50; i++) { const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.16, 0), new THREE.MeshBasicMaterial({ color: ['#ffe27a', '#ff9cf0', '#9fe6ff', '#ffffff'][i % 4] })); m.userData = { a: rnd() * 6.283, r: 0.3 + rnd() * 1.6, v: 2 + rnd() * 4, ph: rnd() }; sparks.add(m); }
function wish(t, t0, col = '#ffe27a', big = 1) { if (t < t0) return; const dt = t - t0; const k = Math.min(1, dt / 0.25) * Math.max(0.35, 1 - dt * 0.4);
  glow.material.color.set(col); glow.material.opacity = 0.85 * k; wlight.color.set(col); wlight.intensity = 60 * k * big; sparks.visible = true;
  sparks.children.forEach(m => { const u = m.userData; const h = ((dt * u.v + u.ph * 3) % 5); const a = u.a + dt * 2; m.position.set(WX + Math.cos(a) * u.r * (1 + h * 0.15 * big), WY + 1.3 + h * big, WZ + Math.sin(a) * u.r * (1 + h * 0.15 * big)); m.rotation.set(dt * 5, dt * 4 + u.a, 0); m.scale.setScalar(big * (1 - h / 5 * 0.6)); }); }
// moneda
const coin = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.07, 20), M(gold, { metalness: 0.7, roughness: 0.25 })); coin.castShadow = true; scene.add(coin);
const wpos = o => { o.updateWorldMatrix(true, false); return o.getWorldPosition(new THREE.Vector3()); };
function coinFly(t, t0, from, dur = 0.6) { if (t < t0) return false; const k = (t - t0) / dur; if (k > 1) return false; coin.visible = true;
  const to = V(WX, WY + 1.25, WZ); const p = from.clone().lerp(to, k); p.y += Math.sin(k * Math.PI) * 2.2; coin.position.copy(p); coin.rotation.set(t * 18, 0, t * 7); coin.scale.setScalar(1.3); return true; }
function coinHand(ch) { coin.visible = true; ch.g.updateMatrixWorld(true); coin.position.copy(wpos(ch.handR)); coin.rotation.set(Math.PI / 2, 0, 0); coin.scale.setScalar(1.2); }
// billetes
const billT = cv(128, 64, g => { g.fillStyle = '#4caf50'; g.fillRect(0, 0, 128, 64); g.strokeStyle = '#2e7d32'; g.lineWidth = 6; g.strokeRect(4, 4, 120, 56); g.fillStyle = '#e8f5e9'; g.beginPath(); g.arc(64, 32, 18, 0, 7); g.fill(); g.fillStyle = '#2e7d32'; g.font = '900 26px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('100', 64, 34); });
const bills = new THREE.Group(); scene.add(bills);
for (let i = 0; i < 90; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.5), new THREE.MeshStandardMaterial({ map: billT, side: THREE.DoubleSide, roughness: 0.8 })); m.userData = { x: rnd() * 2 - 1, z: rnd() * 2 - 1, ph: rnd(), sp: 0.7 + rnd() * 0.6 }; bills.add(m); }
function billRain(t, cx, cz, top = 14, R = 5) { bills.visible = true; bills.children.forEach(m => { const u = m.userData; const y = WY + top - ((t * 3 * u.sp + u.ph * top) % top);
  m.position.set(cx + u.x * R + Math.sin(t * 2 + u.ph * 9) * 0.6, y, cz + u.z * R); m.rotation.set(t * 3 * u.sp + u.ph * 6, t * 2 + u.ph, Math.sin(t * 4 + u.ph) * 0.8); }); }
const pile = new THREE.Group(); scene.add(pile);
for (let i = 0; i < 40; i++) { const b = bx(1.0, 0.18, 0.5, new THREE.MeshStandardMaterial({ map: billT })); const r = rnd() * 2.2, a = rnd() * 6.28; b.position.set(Math.cos(a) * r, 0.1 + (2.4 - r) * 0.55 * rnd() + 0.1, Math.sin(a) * r); b.rotation.y = rnd() * 3; pile.add(b); }
{ const core = new THREE.Mesh(new THREE.ConeGeometry(2.4, 1.5, 12), M('#4caf50')); core.position.y = 0.6; pile.add(core); }
// piano
const piano = new THREE.Group(); scene.add(piano);
{ const blk = M('#16161c', { roughness: 0.25, metalness: 0.2 });
  const body = bx(3.6, 2.6, 1.4, blk); body.position.y = 2.1; piano.add(body);
  const kb = bx(3.4, 0.25, 0.8, blk); kb.position.set(0, 1.85, 1.05); piano.add(kb);
  const keys = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.6), new THREE.MeshStandardMaterial({ map: cv(256, 48, g => { g.fillStyle = '#fff'; g.fillRect(0, 0, 256, 48); g.fillStyle = '#111'; for (let i = 0; i < 22; i++) { g.fillRect(i * 11.6, 0, 1.5, 48); if ([1, 2, 4, 5, 6][i % 7 % 5] && i % 7 !== 2 && i % 7 !== 6) g.fillRect(i * 11.6 + 7, 0, 7, 28); } }) }));
  keys.rotation.x = -Math.PI / 2; keys.position.set(0, 1.99, 1.1); piano.add(keys);
  for (const x of [-1.6, 1.6]) { const l = bx(0.25, 1.0, 0.25, blk); l.position.set(x, 0.5, 1.2); piano.add(l); const b = bx(0.3, 0.8, 1.4, blk); b.position.set(x, 0.4, 0); piano.add(b); } }
const stars2 = new THREE.Group(); scene.add(stars2);
for (let i = 0; i < 5; i++) { const s = new THREE.Mesh(new THREE.OctahedronGeometry(0.28, 0), new THREE.MeshBasicMaterial({ color: '#ffe23f' })); stars2.add(s); }
function dizzy(t, x, y, z) { stars2.visible = true; stars2.children.forEach((s, i) => { const a = t * 4 + i * 1.256; s.position.set(x + Math.cos(a) * 1.1, y + Math.sin(t * 6 + i) * 0.1, z + Math.sin(a) * 1.1); s.rotation.y = t * 5; }); }
// cartera
const wallet = bx(0.7, 0.5, 0.18, M('#6b3e1e')); scene.add(wallet);
// ---------- casa (interior lejos, x=-300) ----------
function room(x0, wall, floor, w = 16, d = 12, h = 7) {
  const g = new THREE.Group(); g.position.set(x0, 0, 0); scene.add(g);
  const m = (o, x, y, z) => { o.position.set(x, y, z); o.castShadow = false; o.receiveShadow = true; g.add(o); return o; };
  m(new THREE.Mesh(new THREE.BoxGeometry(w, 0.1, d + 4), M(floor)), 0, 0.0, -d / 2 + 2);
  m(new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.4), M(wall)), 0, h / 2, -d + 2 - 0.2);
  for (const s of [-1, 1]) m(new THREE.Mesh(new THREE.BoxGeometry(0.4, h, d + 4), M(wall)), s * (w / 2 + 0.2), h / 2, -d / 2 + 2);
  return g;
}
const RX = -300;
const home = room(RX, '#f3d9b1', '#a8774a');
function mkBed(x, z, frame, blanket, w = 3.0) { const g = new THREE.Group(); g.position.set(x, 0, z); scene.add(g);
  const f = bx(w, 0.9, 5.0, M(frame)); f.position.y = 0.45; g.add(f); const hb = bx(w, 2.6, 0.3, M(frame)); hb.position.set(0, 1.3, -2.55); g.add(hb);
  const m = bx(w - 0.2, 0.4, 4.7, M('#ffffff')); m.position.y = 1.1; g.add(m); const p = bx(w * 0.6, 0.22, 0.9, M('#eef0ff')); p.position.set(0, 1.4, -1.9); g.add(p);
  const bl = bx(w - 0.1, 0.55, 3.2, M(blanket)); bl.position.set(0, 1.95, 0.75); g.add(bl); return g; }
const bed = mkBed(RX - 4, -5.5, '#c98a55', '#8fb8ff');
const nstand = bx(1.2, 1.4, 1.2, M('#a0683a')); nstand.position.set(RX - 1.6, 0.7, -7.2); scene.add(nstand);
const mug = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.2, 0.4, 12), M('#ff7a7a')); mug.position.set(RX - 1.6, 1.6, -7.2); scene.add(mug);
const cal = signMesh('X X X X X\nX X X X X\nX X X X', '#ffffff', '#d62f2f', 2.4, 2.0, 256, 220); cal.position.set(RX - 4, 4.6, -10.0); scene.add(cal);
const calT = signMesh('MESES', '#d62f2f', '#ffffff', 2.4, 0.5, 256, 56); calT.position.set(RX - 4, 5.85, -9.99); scene.add(calT);
const winT = cv(256, 256, g => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#0b1640'); gr.addColorStop(1, '#2a4380'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); g.fillStyle = '#fff'; for (let i = 0; i < 25; i++) g.fillRect((i * 97) % 256, (i * 61) % 200, 3, 3); g.fillStyle = '#e9e6da'; g.beginPath(); g.arc(190, 60, 26, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 12; g.strokeRect(0, 0, 256, 256); g.beginPath(); g.moveTo(128, 0); g.lineTo(128, 256); g.moveTo(0, 128); g.lineTo(256, 128); g.stroke(); });
const winDay = cv(256, 256, g => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#ff9f6b'); gr.addColorStop(1, '#ffe7a8'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); g.fillStyle = '#fff3b0'; g.beginPath(); g.arc(80, 170, 40, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 12; g.strokeRect(0, 0, 256, 256); g.beginPath(); g.moveTo(128, 0); g.lineTo(128, 256); g.moveTo(0, 128); g.lineTo(256, 128); g.stroke(); });
const win = new THREE.Mesh(new THREE.PlaneGeometry(3, 3), new THREE.MeshBasicMaterial({ map: winT })); win.position.set(RX + 3, 4.2, -9.98); scene.add(win);
const lamp = new THREE.PointLight('#ffd9a0', 0, 30, 1.2); lamp.position.set(RX - 1, 5.5, -4); scene.add(lamp);
// mesa del desayuno con tortitas
const table = new THREE.Group(); scene.add(table); table.position.set(RX + 3.5, 0, -4.5);
{ const top = bx(4.2, 0.25, 2.6, M('#c98a55')); top.position.y = 2.0; table.add(top);
  for (const [x, z] of [[-1.9, -1.1], [1.9, -1.1], [-1.9, 1.1], [1.9, 1.1]]) { const l = bx(0.22, 2.0, 0.22, M('#a0683a')); l.position.set(x, 1.0, z); table.add(l); }
  const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.06, 20), M('#ffffff')); plate.position.set(0, 2.16, 0.2); table.add(plate);
  for (let i = 0; i < 6; i++) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, 0.14, 20), M('#e8a84a')); p.position.set(Math.sin(i) * 0.04, 2.25 + i * 0.15, 0.2); table.add(p); }
  const syr = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.55, 0.06, 20), M('#8a4a14', { roughness: 0.2 })); syr.position.set(0, 3.12, 0.2); table.add(syr);
  const but = bx(0.3, 0.18, 0.3, M('#fff3a0')); but.position.set(0, 3.22, 0.2); table.add(but); }
// ---------- personajes ----------
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const sis = makeChar({ shirt: '#ffb3d1', pants: '#7a5cc0', hair: 'long', hairColor: '#2b2b30', lashes: true, skin: '#f6d2a8', scale: 0.55 });
const smart = makeChar({ shirt: '#ffffff', coat: '#2f8a5a', pants: '#3a3a44', hair: 'short', hairColor: '#c08a2a', scale: 0.78 });
{ const fr = M('#111'); for (const x of [-0.19, 0.19]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.03, 6, 18), fr); r.position.set(x, 0.69, 0.67); smart.headG.add(r); }
  const br = bx(0.12, 0.03, 0.03, fr); br.position.set(0, 0.71, 0.67); smart.headG.add(br); }
const baker = makeChar({ shirt: '#ffffff', coat: '#f1ece2', pants: '#4a4a5a', hair: 'short', hairColor: '#5a3a20', scale: 0.78 });
{ const h = new THREE.Group(); const t = bx(1.0, 0.7, 1.0, M('#ffffff')); t.position.y = 1.7; h.add(t); const tt = new THREE.Mesh(new THREE.SphereGeometry(0.75, 12, 8), M('#ffffff')); tt.scale.y = 0.6; tt.position.y = 2.15; h.add(tt); baker.headG.add(h); }
const lady = makeChar({ shirt: '#9b59b6', pants: '#333', hair: 'long', hairColor: '#d9a441', lashes: true, scale: 0.72 });
const ladyM = makeChar({ shirt: '#9b59b6', pants: '#333', hair: 'long', hairColor: '#d9a441', lashes: true, mustache: true, scale: 0.72 });
const mayor = makeChar({ shirt: '#ffffff', coat: '#5a2d82', pants: '#3a1f5a', hair: 'short', hairColor: '#9a9a9a', mustache: true, sash: true, scale: 0.8 });
const mayorB = makeChar({ shirt: '#ffffff', coat: '#5a2d82', pants: '#3a1f5a', mustache: true, sash: true, scale: 0.8 });
mayorB.headG.children[0].material = M('#f6c99a', { roughness: 0.15, metalness: 0.15 });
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
// sitio delante del pozo
const SPOT = [WX + 3.2, WZ + 0.9]; const SRY = -0.55;
const atWell = (ch, ps, face, t) => put(ch, SPOT[0], WY, SPOT[1], SRY, ps, face, t);
const wellCam = (lt, d, ch, d0 = 3.2, d1 = 2.7, side = 0.6) => faceCam(lt, d, ch, SPOT[0], WY, SPOT[1], SRY, d0, d1, side, 46);
function walkers(t, n = 4, far = false) { for (let i = 0; i < n; i++) { const x = 50 + i * 7 + t * 1.3 * (i % 2 ? 1 : -1), z = far ? (i % 2 ? -6 : -2) : (i % 2 ? 13 : -3);
  put(crowd[i], x, WY, z, i % 2 ? Math.PI / 2 : -Math.PI / 2, 'walk', ['happy', 'smile', 'meh', 'happy'][i % 4], t + i * 0.3); } }
function inside(mode) { if (mode === 'night') { setSky('night', null); hemi.intensity = 1.3; hemi.color.set('#8a9ad0'); sun.intensity = 0.4; lamp.intensity = 60; win.material.map = winT; }
  else { setSky('morning', null); hemi.intensity = 1.3; sun.intensity = 1.6; lamp.intensity = 10; win.material.map = winDay; } props.stars.visible = false; }
const S = [];
const shot = (s, f) => S.push({ s, f });
const RC = (x, y, z) => V(RX + x, y, z);
// 0 · gancho: el pozo desde arriba
shot(0, (lt, d, t) => { setSky('day'); fx.rev = WT(0, 'reves') - 0.1; wish(t, WT(0, 'cumplen'), '#ffe27a', 0.8); walkers(t, 4, true);
  cam(lt, d, V(WX + 14, 22, WZ + 30), V(WX + 5, 5.5, WZ + 19), V(WX, 2.5, WZ), V(WX, 2.8, WZ), 50); });
// 1 · tiras una moneda
shot(LS(1), (lt, d, t) => { setSky('day'); const tt = WT(1, 'tiras'); const c = crowd[4];
  atWell(c, t < tt ? 'idle' : 'point', 'happy', t); c.g.updateMatrixWorld(true); if (!coinFly(t, tt + 0.15, wpos(c.handR), 0.6) && t < tt + 0.15) coinHand(c);
  fx.ding = tt + 0.75; wish(t, tt + 0.75);
  cam(lt, d, V(WX - 3, 4.6, WZ + 10), V(WX - 2.4, 4.2, WZ + 9), V(WX + 1.4, 2.0, WZ + 0.6), V(WX + 1, 1.6, WZ), 50); });
// 2 · pides algo... y pasa lo contrario
shot(WT(1, 'pides') - 0.1, (lt, d, t) => { setSky('day'); const tc = WT(1, 'contrario'); const c = crowd[4];
  atWell(c, t < tc ? 'hold' : 'scared', t < tc ? 'blink' : 'shock', t); wish(t, WT(1, 'pides') - 0.5);
  if (t > tc) { piano.visible = false; } fx.pop = tc;
  wellCam(lt, d, c, 3.0, 2.5); });
// 3 · el panadero pidió ser rico
shot(LS(2), (lt, d, t) => { setSky('day'); atWell(baker, 'hold', 'blink', t); wish(t, LS(2) - 0.3, '#7dff8a');
  cam(lt, d, V(WX + 6, 4, WZ + 9), V(WX + 5, 4.4, WZ + 7.5), V(SPOT[0], 3, SPOT[1]), V(SPOT[0], 3.2, SPOT[1]), 50); });
// 4 · al día siguiente perdió la cartera
shot(WT(2, 'al') - 0.1, (lt, d, t) => { setSky('morning'); const tp = WT(2, 'perdio'), tc = WT(2, 'cartera'); const x = -14 + lt * 1.8;
  put(baker, x, 0.3, -6.2, t < tc ? Math.PI / 2 : -0.4, t < tc ? 'walk' : 'scared', t < tc ? 'happy' : 'shock', t);
  wallet.visible = true; const fk = clamp((t - tp) / 0.35); const wx = t < tp ? x - 0.6 : -14 + (tp - (WT(2, 'al') - 0.1)) * 1.8 - 0.6;
  wallet.position.set(wx, t < tp ? 2.0 : 2.0 - 1.75 * fk * fk, -5.3); wallet.rotation.set(fk * 1.4, 0, fk * 0.4); wallet.visible = t >= tp;
  fx.pop = tc;
  cam(lt, d, V(x - 1.5, 3.2, 3.5), V(x - 1.2, 3.0, 3.0), V(x - 0.6, 2.0, -6), V(x - 0.4, 2.0, -6), 50); });
// 5 · mi vecina pidió estar más guapa
shot(LS(3), (lt, d, t) => { setSky('day'); atWell(lady, 'hold', 'blink', t); wish(t, LS(3) - 0.3, '#ff9cf0');
  wellCam(lt, d, lady, 3.2, 2.7, -0.6); });
// 6 · le salió bigote
shot(WT(3, 'le') - 0.1, (lt, d, t) => { setSky('day'); const tb = WT(3, 'bigote') - 0.1; fx.pop = WT(3, 'le');
  const ch = t < WT(3, 'le') ? lady : ladyM; atWell(ch, t < tb ? 'idle' : 'scared', t < WT(3, 'le') ? 'smile' : 'shock', t);
  wellCam(lt, d, ch, 2.4, 1.9, 0.3); });
// 7 · el alcalde pidió no quedarse calvo
shot(LS(4), (lt, d, t) => { setSky('day'); atWell(mayor, 'hold', 'blink', t); wish(t, LS(4) - 0.2, '#9fe6ff');
  cam(lt, d, V(WX + 1.5, 4.6, WZ + 9.5), V(WX + 2, 4.4, WZ + 8.5), V(SPOT[0], 3.4, SPOT[1]), V(SPOT[0], 3.6, SPOT[1]), 48); });
// 8 · ya ves cómo acabó (calvo y brillante)
shot(WT(4, 'ya') - 0.1, (lt, d, t) => { setSky('day'); fx.pop = WT(4, 'ya'); fx.glint = WT(4, 'acabo');
  atWell(mayorB, 'idle', 'sad', t); mayorB.headG.rotation.x = 0.25;
  wellCam(lt, d, mayorB, 2.6, 2.2, 0.3); });
// 9 · el listo del pueblo pide desgracias
shot(LS(5), (lt, d, t) => { setSky('day'); const k = Ez.out(clamp(lt / 1.2)); const x = SPOT[0] + 5 * (1 - k), z = SPOT[1] + 2 * (1 - k);
  put(smart, x, WY, z, k < 1 ? facing(x, z, WX, WZ) : SRY, k < 1 ? 'walk' : 'hips', 'smug', t);
  cam(lt, d, V(WX + 3, 1.2, WZ + 12), V(WX + 2.5, 1.4, WZ + 10.5), V(SPOT[0] + 1, 3.6, SPOT[1]), V(SPOT[0], 3.6, SPOT[1]), 52); });
// 10 · ¡deseo que me caiga un piano encima!
shot(LS(6) - 0.05, (lt, d, t) => { setSky('day'); atWell(smart, 'armsUp', 'shout', t); fx.thought = LS(6) + 0.2;
  wellCam(lt, d, smart, 2.9, 2.4, 0.6); });
// 11 · y le cae una lluvia de billetes
shot(LS(7), (lt, d, t) => { setSky('day'); wish(t, LS(7) - 0.6, '#7dff8a'); atWell(smart, 'cheer', 'grin', t); billRain(t, SPOT[0], SPOT[1], 14, 4.5); fx.pop = WT(7, 'lluvia');
  cam(lt, d, V(SPOT[0] - 5, 6.5, SPOT[1] + 8), V(SPOT[0] - 4, 5, SPOT[1] + 7), V(SPOT[0], 3.4, SPOT[1]), V(SPOT[0], 3, SPOT[1]), 54); });
// 12 · es el más rico del pueblo
shot(WT(7, 'es') - 0.1, (lt, d, t) => { setSky('day'); pile.visible = true; pile.position.set(WX + 6, WY, WZ + 8); billRain(t * 0.6, WX + 6, WZ + 8, 9, 3);
  put(smart, WX + 6, WY + 1.9, WZ + 8, 0.3, 'chest', 'smug', t);
  cam(lt, d, V(WX + 9, 3, WZ + 16), V(WX + 7.5, 3.6, WZ + 15), V(WX + 6, 3.6, WZ + 8), V(WX + 6, 3.8, WZ + 8), 50); });
// 13 · en mi casa no pedimos nada
shot(LS(8), (lt, d, t) => { inside('night'); lie(sis, bed, 'sad', t); put(kid, RX - 0.6, 0.05, -1.8, -0.5, 'idle', 'sad', t);
  cam(lt, d, RC(4, 8, 7), RC(2.5, 7.4, 5.8), RC(-3, 1.8, -5), RC(-3, 1.8, -5), 50); });
// 14 · mi hermana lleva meses enferma
shot(WT(8, 'mi', 2) - 0.1, (lt, d, t) => { inside('night'); lie(sis, bed, 'sad', t); fx.pop = WT(8, 'meses');
  const hz = bed.position.z - 2.35 + 0.3; cam(lt, d, RC(-4 + 2.2, 4.4, hz + 3.0), RC(-4 + 1.6, 4.0, hz + 2.4), RC(-4, 1.8, hz + 0.2), RC(-4, 2.0, hz + 0.1), 50);
  if (t > WT(8, 'meses')) cam(lt, d, RC(-3.2, 4.4, -5.5), RC(-3.6, 4.6, -6.3), RC(-4, 4.8, -10), RC(-4, 4.9, -10), 50); });
// 15 · una noche, el listo me dio una moneda
shot(LS(9), (lt, d, t) => { setSky('night'); hemi.intensity = 1.4; streetL.intensity = 50;
  put(kid, 40, WY, -1.6, Math.PI / 2, 'idle', 'meh', t); put(smart, 43.2, WY, -1.6, -Math.PI / 2, 'pointFwd', 'smug', t); smart.g.updateMatrixWorld(true);
  const tm = WT(9, 'moneda'); if (t < tm + 0.2) coinHand(smart); else { coinHand(kid); kid.armR.rotation.x = -1.0; }
  cam(lt, d, V(41.6, 3.6, 9.5), V(41.6, 3.4, 8.2), V(41.6, 2.6, -1.6), V(41.6, 2.6, -1.6), 48); });
// 16 · es fácil, niño
shot(LS(10) - 0.05, (lt, d, t) => { setSky('night'); hemi.intensity = 1.4; streetL.intensity = 50; put(smart, 43.2, WY, -1.6, -Math.PI / 2, 'shrug', 'smug', t); fx.glint = 0;
  faceCam(lt, d, smart, 43.2, WY, -1.6, -Math.PI / 2 + 0.6, 3.0, 2.5, 0, 46); });
// 17 · pide que no se cure
shot(WT(10, 'pide') - 0.1, (lt, d, t) => { setSky('night'); hemi.intensity = 1.4; streetL.intensity = 50; put(kid, 40, WY, -1.6, Math.PI / 2, 'idle', t < WT(10, 'cure') ? 'meh' : 'sad', t);
  faceCam(lt, d, kid, 40, WY, -1.6, Math.PI / 2 - 0.6, 2.8, 2.3, 0, 46); });
// 18 · fui al pozo
shot(LS(11), (lt, d, t) => { setSky('night'); hemi.intensity = 1.4; streetL.intensity = 50; const tw = WT(11, 'abri') - 0.1; const k = clamp(lt / Math.max(0.3, tw - LS(11)));
  const x = SPOT[0] + 6 * (1 - k), z = SPOT[1] + 3 * (1 - k); put(kid, x, WY, z, facing(x, z, WX, WZ), 'walk', 'determined', t); wlight.intensity = Math.max(wlight.intensity, 20);
  cam(lt, d, V(WX + 13, 4.5, WZ + 13), V(WX + 11, 3.8, WZ + 11), V(SPOT[0] + 2, 2, SPOT[1] + 1), V(SPOT[0] + 1, 2, SPOT[1] + 0.5), 52); });
// 19 · abrí la boca... y no pude
shot(WT(11, 'abri') - 0.1, (lt, d, t) => { setSky('night'); hemi.intensity = 1.4; streetL.intensity = 50; const tn = WT(11, 'no'); wlight.intensity = Math.max(wlight.intensity, 20);
  atWell(kid, t < tn ? 'hold' : 'idle', t < tn ? 'shock' : 'sad', t); kid.g.updateMatrixWorld(true); coinHand(kid);
  wellCam(lt, d, kid, 2.8, 2.3, 0.4); });
// 20 · no podía desear algo malo para mi hermana
shot(LS(12), (lt, d, t) => { inside('night'); lie(sis, bed, 'sad', t); lamp.intensity = 35;
  const hz = bed.position.z - 2.35 + 0.3; cam(lt, d, RC(-4 - 2.4, 4.6, hz + 3.4), RC(-4 - 1.8, 4.2, hz + 2.8), RC(-4, 1.8, hz + 0.3), RC(-4, 1.8, hz + 0.3), 48); });
// 21 · ni de broma
shot(WT(12, 'ni') - 0.1, (lt, d, t) => { setSky('night'); hemi.intensity = 1.4; streetL.intensity = 50; wlight.intensity = Math.max(wlight.intensity, 20); atWell(kid, 'idle', 'determined', t);
  kid.headG.rotation.y = Math.sin(lt * 14) * 0.35 * Math.max(0, 1 - lt);
  wellCam(lt, d, kid, 2.6, 2.9, -0.4); });
// 22 · tiré la moneda
shot(LS(13), (lt, d, t) => { setSky('night'); hemi.intensity = 1.4; streetL.intensity = 50; const tt = WT(13, 'tire'); wlight.intensity = Math.max(wlight.intensity, 20);
  atWell(kid, t < tt + 0.1 ? 'hold' : 'pointFwd', 'determined', t); kid.g.updateMatrixWorld(true); if (!coinFly(t, tt + 0.1, wpos(kid.handR), 0.8) && t < tt + 0.1) coinHand(kid);
  fx.ding = tt + 0.9; const cp = coin.position.clone();
  cam(lt, d, V(WX - 2, 5.0, WZ + 10), V(WX - 1.2, 5.4, WZ + 8.5), V(WX + 1.6, 2.2, WZ + 0.6), V(WX + 0.6, 1.4, WZ), 50); });
// 23 · pedí lo que de verdad quería: que se curara
shot(WT(13, 'pedi') - 0.1, (lt, d, t) => { setSky('night'); hemi.intensity = 1.4; streetL.intensity = 50; atWell(kid, 'hold', 'blink', t); wish(t, WT(13, 'pedi') - 0.4, '#ffe27a', 1.2);
  cam(lt, d, V(WX + 7, 3.4, WZ + 7), V(WX + 5.8, 3.2, WZ + 5.6), V(WX + 0.7, 2.4, WZ + 1.6), V(WX + 0.7, 2.4, WZ + 1.6), 50); });
// 24 · cerré los ojos, esperé lo peor
shot(LS(14), (lt, d, t) => { setSky('night'); hemi.intensity = 1.2; streetL.intensity = 40; atWell(kid, 'hold', t < WT(14, 'espere') ? 'blink' : 'scared', t); wish(t, LS(14) - 1.5, '#ffe27a', 0.6);
  wellCam(lt, d, kid, 3.0, 2.0, 0.2); });
// 25 · a la mañana siguiente, mi hermana bajó a desayunar
shot(LS(15), (lt, d, t) => { inside('day'); const tb = WT(15, 'bajo'); const k = Ez.out(clamp((t - tb) / 1.0)); const sx = RX + 7 - 3.0 * k;
  put(kid, RX + 2.2, 0.05, -2.4, Math.PI * 0.75, 'idle', t < tb ? 'meh' : 'shock', t);
  put(sis, sx, 0.05, -1.8, k < 1 ? -Math.PI / 2 : -2.2, k < 1 && t > tb ? 'walk' : 'wave', 'happy', t); sis.g.visible = t > tb - 0.3;
  cam(lt, d, RC(4, 4.2, 9), RC(4.5, 4.0, 7.5), RC(4.5, 2.4, -2.5), RC(4.5, 2.4, -2.5), 52); });
// 26 · ¡curada!
shot(WT(15, 'curada') - 0.1, (lt, d, t) => { inside('day'); fx.cured = WT(15, 'curada'); fx.pop = WT(15, 'curada');
  put(sis, RX + 4, 0.05, -1.8, -0.4, 'cheer', 'grin', t); faceCam(lt, d, sis, RX + 4, 0.05, -1.8, -0.4, 2.2, 1.7, 0, 46); });
// 27 · ¿hay tortitas?
shot(LS(16) - 0.05, (lt, d, t) => { inside('day'); put(sis, RX + 3.6, 0.05, -2.2, Math.PI, 'point', 'grin', t);
  cam(lt, d, RC(1.2, 3.6, -8), RC(1.8, 3.4, -8.5), RC(3.5, 2.7, -4), RC(3.5, 2.7, -4), 52); });
// 28 · entonces lo entendí
shot(LS(17), (lt, d, t) => { setSky('day'); atWell(kid, 'lookUp', 'determined', t); walkers(t);
  const a = 0.8 + lt * 0.25; cam(0, 1, V(WX + Math.cos(a) * 9, 4, WZ + Math.sin(a) * 9), V(0, 0, 0), V(WX + 0.5, 2.6, WZ + 1.5), V(0, 0, 0), 50); });
// 29 · el pozo solo da la vuelta a los deseos egoístas
shot(WT(17, 'el') - 0.1, (lt, d, t) => { setSky('day'); wish(t, WT(17, 'pozo'), '#ffe27a', 0.7); fx.ego = WT(17, 'egoistas') - 0.1; fx.pop = fx.ego;
  cam(lt, d, V(WX + 0.8, 8.5, WZ + 6), V(WX + 0.5, 6.5, WZ + 4.2), V(WX, 1.2, WZ), V(WX, 1.2, WZ), 50); });
// 30 · esa tarde, el listo pidió otro piano
shot(LS(18), (lt, d, t) => { setSky('evening'); atWell(smart, 'armsUp', 'grin', t); wish(t, LS(18) + 0.3, '#ff6a6a', 0.9);
  cam(lt, d, V(WX + 1.5, 3.6, WZ + 10), V(WX + 2, 3.8, WZ + 8.6), V(SPOT[0], 3.2, SPOT[1]), V(SPOT[0], 3.4, SPOT[1]), 50); });
// 31 · para ser aún más rico... (el piano asoma en el cielo)
shot(WT(18, 'para') - 0.1, (lt, d, t) => { setSky('evening'); atWell(smart, 'lookUp', t < WT(18, 'rico') ? 'grin' : 'shock', t);
  piano.visible = true; piano.position.set(SPOT[0] - 1.8, 40 - lt * 5, SPOT[1] - 0.7); piano.rotation.set(0.3, lt, 0.2);
  cam(lt, d, V(SPOT[0] + 1.5, 1.0, SPOT[1] + 4), V(SPOT[0] + 1.2, 1.0, SPOT[1] + 3.6), V(SPOT[0], 14, SPOT[1]), V(SPOT[0] - 0.5, 22, SPOT[1] - 1), 62); });
// 32 · y esta vez le cayó el piano
shot(WT(18, 'esta') - 0.1, (lt, d, t) => { setSky('evening'); const ti = WT(18, 'piano', 2) + 0.1; const t0 = WT(18, 'esta') - 0.1;
  const k = clamp((t - t0) / (ti - t0)); piano.visible = true; piano.position.set(SPOT[0] - 0.6 + 0.6 * k, WY + 26 * (1 - k * k), SPOT[1] - 0.6); piano.rotation.set(0.3 * (1 - k), 0, 0.2 * (1 - k));
  const hit = t >= ti; atWell(smart, hit ? 'idle' : 'scared', hit ? 'scared' : 'shock', t); if (hit) { smart.g.scale.set(0.78 * 1.25, 0.78 * 0.18, 0.78 * 1.25); smart.g.position.z += 2.4; smart.g.position.x += 0.6; dizzy(t, SPOT[0] + 0.6, WY + 1.2, SPOT[1] + 2.6); }
  fx.boom = ti; shake = hit ? Math.max(0, 0.5 - (t - ti) * 1.2) : 0;
  cam(lt, d, V(SPOT[0] - 1.5, 4.5, SPOT[1] + 11), V(SPOT[0] - 1.2, 4.2, SPOT[1] + 10), V(SPOT[0], 2.6, SPOT[1] + 0.6), V(SPOT[0], 2.2, SPOT[1] + 0.6), 54); });
// 33 · dale like y suscríbete
shot(LS(19), (lt, d, t) => { setSky('day'); fx.sub = WT(19, 'suscribete'); put(kid, WX + 2.6, WY, WZ + 4.2, -0.35, 'wave', 'happy', t); put(sis, WX + 4.3, WY, WZ + 4.0, -0.5, 'wave2', 'grin', t);
  cam(lt, d, V(WX + 1.6, 2.7, WZ + 11), V(WX + 2.0, 2.6, WZ + 9.6), V(WX + 3.2, 2.2, WZ + 4), V(WX + 3.2, 2.2, WZ + 4), 50); });
// 34 · pide un deseo... pero que no sea para ti
shot(WT(19, 'pide') - 0.1, (lt, d, t) => { setSky('day'); const tt = WT(19, 'pide'); put(kid, SPOT[0], WY, SPOT[1], SRY, 'pointFwd', 'wink', t); kid.g.updateMatrixWorld(true);
  if (!coinFly(t, tt + 0.1, wpos(kid.handR), 0.7) && t < tt + 0.1) coinHand(kid); wish(t, tt + 0.8, '#ff9cf0', 0.8); fx.ding = tt + 0.8;
  piano.visible = true; piano.position.set(WX + 4, WY, WZ - 4); piano.rotation.set(0, -0.6, 0); put(smart, WX + 6.4, WY, WZ - 2.2, -0.6, 'idle', 'scared', t); smart.g.scale.set(0.98, 0.14, 0.98); dizzy(t, WX + 6.4, WY + 0.9, WZ - 2.2);
  cam(lt, d, V(WX - 2.5, 4.6, WZ + 10), V(WX - 1.2, 5.6, WZ + 12.5), V(WX + 1.6, 2.2, WZ + 1.5), V(WX + 2, 2.2, WZ), 52); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);

// ---------- subtítulos ----------
const KEY = new Set(['deseos', 'reves', 'pozo', 'moneda', 'contrario', 'rico', 'cartera', 'guapa', 'bigote', 'calvo', 'listo', 'desgracias', 'piano', 'billetes', 'hermana', 'enferma', 'meses', 'cure', 'pude', 'broma', 'curara', 'peor', 'curada', 'tortitas', 'egoistas', 'like', 'suscribete', 'deseo', 'ti']);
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
  if (fx.rev != null && t > fx.rev) { const k = Ez.io(clamp((t - fx.rev - 0.15) / 0.5)); ctx.save(); ctx.translate(W / 2, H * 0.2); ctx.rotate(Math.PI * k); const s = Ez.back(clamp((t - fx.rev) / 0.3)); ctx.scale(s, s);
    ctx.shadowColor = 'rgba(0,0,0,0.4)'; ctx.shadowOffsetY = 8; drawText('AL REVÉS', 0, 0, W * 0.15, '#ffb21a', '#ffffff', 0.14); ctx.restore(); }
  if (fx.thought != null && t > fx.thought) { const k = Ez.back(clamp((t - fx.thought) / 0.35)); ctx.save(); ctx.translate(W * 0.5, H * 0.18); ctx.scale(k, k);
    ctx.fillStyle = '#ffffff'; rrect(-W * 0.3, -W * 0.09, W * 0.6, W * 0.18, W * 0.07); ctx.fill(); ctx.beginPath(); ctx.arc(W * 0.06, W * 0.14, W * 0.03, 0, 7); ctx.fill(); ctx.beginPath(); ctx.arc(W * 0.1, W * 0.2, W * 0.018, 0, 7); ctx.fill();
    ctx.font = `900 ${W * 0.075}px Montserrat`; ctx.fillStyle = '#16161c'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('¿UN PIANO?', 0, 4); ctx.restore(); }
  if (fx.cured != null) bigWord('¡CURADA!', fx.cured, t, W / 2, H * 0.17, W * 0.15, -0.06, '#3ecf6a');
  if (fx.ego != null) { bigWord('SOLO LOS', fx.ego - 0.5, t, W / 2, H * 0.12, W * 0.09, 0, '#ffffff'); bigWord('EGOÍSTAS', fx.ego, t, W / 2, H * 0.19, W * 0.15, -0.04, '#ff4a4a'); }
  if (fx.glint) { const k = clamp((t - fx.glint) / 0.5); if (k > 0 && k < 1) { const a = Math.sin(k * Math.PI); ctx.save(); ctx.translate(W * 0.47, H * 0.36); ctx.rotate(k * 2); ctx.fillStyle = `rgba(255,255,255,${a})`;
    for (let i = 0; i < 4; i++) { ctx.rotate(Math.PI / 2); ctx.beginPath(); ctx.moveTo(0, -W * 0.09 * a); ctx.lineTo(W * 0.015, 0); ctx.lineTo(-W * 0.015, 0); ctx.fill(); } ctx.restore(); } }
  if (fx.sub != null && t > fx.sub - 0.1) { const k = Ez.back(clamp((t - fx.sub + 0.1) / 0.35)); ctx.save(); ctx.translate(W / 2, H * 0.82); ctx.scale(k, k);
    ctx.fillStyle = '#ffffff'; rrect(-W * 0.33, -W * 0.08, W * 0.66, W * 0.16, W * 0.035); ctx.fill();
    ctx.fillStyle = '#e8303a'; rrect(-W * 0.31, -W * 0.065, W * 0.62, W * 0.13, W * 0.03); ctx.fill();
    ctx.font = `900 ${W * 0.068}px Montserrat`; ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('SUSCRÍBETE', 0, 4); ctx.restore(); }
  if (fx.flash) { ctx.fillStyle = `rgba(255,255,255,${fx.flash})`; ctx.fillRect(0, 0, W, H); }
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.28)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

// ---------- render ----------
export const events = [];
function reset() {
  chars.forEach(c => { c.g.visible = false; c.g.rotation.set(0, 0, 0); const s = c.o.scale || 0.75; c.g.scale.setScalar(s); });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon']) props[k].visible = false;
  for (const o of [coin, bills, pile, piano, stars2, wallet, sparks]) o.visible = false;
  glow.material.opacity = 0; wlight.intensity = 0; lamp.intensity = 0; streetL.intensity = 0;
  tower.set(0); shake = 0; fx = {}; camera.far = 30000;
}
window.renderAt = (t, q = 0.9) => {
  reset(); const s = S.find(s => t >= s.s && t < s.e) || S[S.length - 1];
  s.f(t - s.s, s.e - s.s, t);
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
