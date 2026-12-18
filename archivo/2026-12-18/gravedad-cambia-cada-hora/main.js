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

// ---------- reloj ----------
const clockT = cv(256, 256, g => { g.fillStyle = '#fffdf4'; g.beginPath(); g.arc(128, 128, 122, 0, 7); g.fill(); g.lineWidth = 10; g.strokeStyle = '#2a2a3a'; g.stroke();
  g.fillStyle = '#2a2a3a'; g.font = '900 34px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2; g.fillText(String(i), 128 + Math.sin(a) * 92, 130 - Math.cos(a) * 92); } });
function mkClock(parent, x, z, H = 7) {
  const g = new THREE.Group(); add(g, x, 0, z, parent);
  const m = mat('#3a3f52', { metalness: 0.3, roughness: 0.5 });
  const pole = bx(0.5, H, 0.5, m); pole.position.y = H / 2; g.add(pole);
  const head = bx(3.0, 3.0, 0.8, mat('#c9a13a', { metalness: 0.4, roughness: 0.4 })); head.position.y = H + 1.4; g.add(head);
  const face = new THREE.Mesh(new THREE.CircleGeometry(1.3, 40), new THREE.MeshBasicMaterial({ map: clockT })); face.position.set(0, H + 1.4, 0.41); g.add(face);
  const mkHand = (len, w, col) => { const p = new THREE.Group(); p.position.set(0, H + 1.4, 0.46); const b = bx(w, len, 0.06, new THREE.MeshBasicMaterial({ color: col }), false); b.position.y = len / 2; p.add(b); g.add(p); return p; };
  const hh = mkHand(0.75, 0.16, '#1b1b22'), hm = mkHand(1.1, 0.1, '#d63a3a');
  const c = { g, H, set(h, mi) { hm.rotation.z = -mi / 60 * Math.PI * 2; hh.rotation.z = -((h % 12) + mi / 60) / 12 * Math.PI * 2; } };
  c.set(2, 55); return c;
}
const CKX = -8, CKZ = -5.2; const CLK = mkClock(scene, CKX, CKZ);

// ---------- farola y cuerdas ----------
const LPX = 6, LPZ = -5.2; const ANC = V(LPX, 3.0, LPZ);
const lampLight = new THREE.PointLight('#ffcf7a', 0, 30, 1.2);
{ const m = mat('#2f3442', { metalness: 0.4, roughness: 0.5 }); const g = new THREE.Group(); add(g, LPX, 0, LPZ);
  const p = bx(0.4, 6.6, 0.4, m); p.position.y = 3.3; g.add(p); const a = bx(2.0, 0.3, 0.3, m); a.position.set(0.9, 6.5, 0); g.add(a);
  const hd = bx(0.9, 0.6, 0.9, m); hd.position.set(1.7, 6.2, 0); g.add(hd);
  const bulb = bx(0.6, 0.25, 0.6, new THREE.MeshBasicMaterial({ color: '#ffe9a6' }), false); bulb.position.set(1.7, 5.85, 0); g.add(bulb);
  const knot = bx(0.6, 0.4, 0.6, mat('#e0c08a')); knot.position.set(0, 3.0, 0); g.add(knot);
  lampLight.position.set(LPX + 1.7, 5.5, LPZ); scene.add(lampLight); }
const ropeG = new THREE.CylinderGeometry(1, 1, 1, 6);
const ropeM = mat('#e0c08a'), steelM = mat('#9aa3b3', { metalness: 0.7, roughness: 0.3 });
const ROPES = []; for (let i = 0; i < 10; i++) { const r = new THREE.Mesh(ropeG, ropeM); r.castShadow = true; scene.add(r); ROPES.push(r); }
let ropeN = 0;
function rope(a, b, steel = false) { const r = ROPES[ropeN++]; if (!r) return; const d = b.clone().sub(a); r.visible = true; r.material = steel ? steelM : ropeM;
  const rad = steel ? 0.11 : 0.06; r.scale.set(rad, d.length(), rad); r.position.copy(a).add(b).multiplyScalar(0.5); r.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); }
const waist = (ch) => { const s = ch.g.scale.y; return ch.g.localToWorld(V(0, 2.1, 0.0)); };

// ---------- habitaciones (techo) ----------
function room(x0, wall, floor, w = 16, d = 12, h = 7) {
  const g = new THREE.Group(); g.position.set(x0, 0, 0); scene.add(g);
  const m = (o, x, y, z) => { o.position.set(x, y, z); o.castShadow = false; o.receiveShadow = true; g.add(o); return o; };
  m(new THREE.Mesh(new THREE.BoxGeometry(w, 0.1, d + 4), mat(floor)), 0, 0.0, -d / 2 + 2);
  m(new THREE.Mesh(new THREE.BoxGeometry(w, 0.3, d + 4), mat('#f3efe6')), 0, h + 0.15, -d / 2 + 2);
  m(new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.4), mat(wall)), 0, h / 2, -d + 2 - 0.2);
  for (const s of [-1, 1]) m(new THREE.Mesh(new THREE.BoxGeometry(0.4, h, d + 4), mat(wall)), s * (w / 2 + 0.2), h / 2, -d / 2 + 2);
  const ceil = new THREE.Group(); ceil.position.set(0, h, 0); ceil.rotation.z = Math.PI; g.add(ceil);
  const lamp = new THREE.PointLight('#fff1d6', 2.2, 30, 1); lamp.position.set(0, h - 1.2, -2); g.add(lamp);
  return { g, ceil, h };
}
// casa (x=-300)
const RH = room(-300, '#ffd9b3', '#b98a5a');
{ const tbl = bx(4, 0.3, 2.4, mat('#8a5a3a')); add(tbl, 0, 1.8, -4, RH.g); for (const x of [-1.7, 1.7]) for (const z of [-1, 1]) add(bx(0.25, 1.8, 0.25, mat('#6b4022')), x, 0.9, -4 + z, RH.g);
  add(bx(1.6, 1.2, 0.1, mat('#3d6fb6')), -4, 4, -9.75, RH.g); add(bx(2.4, 1.6, 0.1, mat('#e86f6f')), 4, 4.2, -9.75, RH.g);
  const sofa = bx(5, 1.4, 1.8, mat('#5a8fd8')); add(sofa, 4, 0.7, -8.5, RH.g); }
// panadería (x=-400)
const RB = room(-400, '#fff0c8', '#d9c4a0');
{ const s = signMesh('PANADERÍA', '#c9862a', '#ffffff', 6, 1.4); add(s, 0, 5.6, -9.75, RB.g);
  for (const y of [1.2, 2.6]) { const sh = bx(5, 0.2, 1.2, mat('#8a5a3a')); add(sh, -5, y, -9.2, RB.g);
    for (let i = 0; i < 5; i++) { const br = new THREE.Mesh(new THREE.CapsuleGeometry(0.3, 0.6, 4, 8), mat('#d99a4a')); br.rotation.z = Math.PI / 2; add(br, -6.8 + i * 0.9, y + 0.4, -9.2, RB.g); } }
  // mesa pegada al techo con la masa
  const t2 = bx(4, 0.3, 2.2, mat('#c9a07a')); add(t2, 0, 1.6, -4, RB.ceil); for (const x of [-1.7, 1.7]) for (const z of [-0.9, 0.9]) add(bx(0.25, 1.6, 0.25, mat('#8a5a3a')), x, 0.8, -4 + z, RB.ceil);
  const dough = new THREE.Mesh(new THREE.SphereGeometry(0.7, 16, 12), mat('#f6e3bf')); dough.scale.y = 0.55; add(dough, 0, 1.95, -4, RB.ceil); RB.dough = dough;
  for (let i = 0; i < 6; i++) { const fl = bx(0.12, 0.12, 0.12, new THREE.MeshBasicMaterial({ color: '#ffffff' }), false); add(fl, 0, 0, 0, RB.g); (RB.flour = RB.flour || []).push(fl); } }

// ---------- perro con botas de imán ----------
const toby = { g: new THREE.Group() }; scene.add(toby.g);
{ const br = mat('#c98a4a'), dk = mat('#6b4022'), wh = mat('#fff3e0'), bk = mat('#1d1d1f'); const g = toby.g;
  const body = bx(1.1, 1.0, 2.0, br); body.position.y = 1.2; g.add(body); const chest = bx(0.9, 0.8, 0.1, wh); chest.position.set(0, 1.15, 1.02); g.add(chest);
  const head = new THREE.Group(); head.position.set(0, 1.95, 1.05); g.add(head); toby.head = head;
  const hd = bx(1.0, 0.95, 0.95, br); head.add(hd); const sn = bx(0.6, 0.45, 0.45, wh); sn.position.set(0, -0.18, 0.65); head.add(sn);
  const ns = bx(0.22, 0.16, 0.1, bk); ns.position.set(0, -0.02, 0.9); head.add(ns);
  for (const x of [-0.24, 0.24]) { const e = bx(0.14, 0.2, 0.05, bk); e.position.set(x, 0.15, 0.49); head.add(e); const ew = bx(0.05, 0.06, 0.02, wh); ew.position.set(x - 0.03, 0.2, 0.52); head.add(ew); }
  const tg = bx(0.22, 0.05, 0.25, mat('#ff6a8a')); tg.position.set(0, -0.42, 0.75); head.add(tg);
  toby.ears = [-0.5, 0.5].map(x => { const e = bx(0.2, 0.6, 0.45, dk); e.position.set(x * 1.1, 0.15, 0); head.add(e); return e; });
  const bootM = mat('#e0303a', { metalness: 0.3, roughness: 0.4 }), magM = mat('#c0c4cc', { metalness: 0.7, roughness: 0.3 });
  toby.legs = [[-0.35, 0.7], [0.35, 0.7], [-0.35, -0.7], [0.35, -0.7]].map(([x, z]) => { const p = new THREE.Group(); p.position.set(x, 0.85, z); const l = bx(0.3, 0.85, 0.3, br); l.position.y = -0.42; p.add(l);
    const bt = bx(0.42, 0.4, 0.5, bootM); bt.position.set(0, -0.68, 0.05); p.add(bt); const mg = bx(0.46, 0.1, 0.54, magM); mg.position.set(0, -0.86, 0.05); p.add(mg); g.add(p); return p; });
  const tail = new THREE.Group(); tail.position.set(0, 1.55, -1.0); const tl = bx(0.18, 0.18, 0.7, dk); tl.position.z = -0.3; tail.add(tl); tail.rotation.x = 0.7; g.add(tail); toby.tail = tail;
  const collar = bx(1.05, 0.15, 0.1, mat('#2f8ff0')); collar.position.set(0, 1.55, 1.03); g.add(collar); }
function putDog(x, y, z, ry, t, mode = 'idle', s = 0.8) { const d = toby; d.g.visible = true; d.g.position.set(x, y, z); d.g.rotation.set(0, ry, 0); d.g.scale.setScalar(s);
  d.tail.rotation.y = Math.sin(t * 18) * 0.7; const w = mode === 'walk' ? Math.sin(t * 10) * 0.6 : 0; d.legs.forEach((l, i) => l.rotation.x = (i === 0 || i === 3 ? w : -w));
  d.head.rotation.set(mode === 'lookUp' ? -0.5 : Math.sin(t * 2) * 0.05, 0, mode === 'idle' ? Math.sin(t * 3) * 0.12 : 0);
  d.ears.forEach((e, i) => e.rotation.z = (i ? -1 : 1) * (0.25 + Math.sin(t * 12) * 0.08)); }
// cosas que flotan (gorra, cubo, maceta)
const FLOAT = [['#e0303a', 1.0, 0.5, 1.0], ['#3d6fb6', 0.9, 1.0, 0.9], ['#ff9f1c', 0.8, 0.8, 0.8], ['#2f8a5a', 1.2, 0.6, 0.7], ['#9b59b6', 0.7, 0.7, 0.7]].map(([c, w, h, d]) => { const b = bx(w, h, d, mat(c)); scene.add(b); return b; });

// ---------- carteles de niños perdidos ----------
const POST = [['PERDIDO\nLUCAS\n2016', '#fffdf0'], ['PERDIDA\nSARA\n2021', '#fff4f4'], ['PERDIDO\nMARIO\n2019', '#f4fbff']].map(([tx, bg], i) => { const s = signMesh(tx, bg, '#c0303a', 2.0, 2.6, 256, 333); s.position.set(-14.4 + i * 2.4, 3.0, -9.43); s.rotation.z = (i - 1) * 0.06; scene.add(s); return s; });

// ---------- avión ----------
const plane = new THREE.Group(); scene.add(plane);
{ const w = mat('#f4f6fa'), r = mat('#d63a3a'), gl = mat('#2a4a7a');
  const f = bx(2.6, 2.6, 16, w); plane.add(f); const n = bx(2.0, 2.0, 1.6, w); n.position.z = 8.6; plane.add(n);
  const wg = bx(18, 0.35, 3.2, w); wg.position.set(0, -0.4, 0.5); plane.add(wg); const st = bx(2.62, 0.4, 16.02, r); st.position.y = -0.3; plane.add(st);
  const tf = bx(0.35, 3.2, 2.4, r); tf.position.set(0, 2.6, -6.8); plane.add(tf); const tw = bx(6, 0.3, 1.8, w); tw.position.set(0, 0.6, -6.8); plane.add(tw);
  for (let i = 0; i < 9; i++) for (const s of [-1, 1]) { const win = bx(0.05, 0.55, 0.5, gl, false); win.position.set(s * 1.32, 0.5, -4 + i * 1.3); plane.add(win); }
  const ck = bx(1.9, 0.7, 0.8, gl, false); ck.position.set(0, 0.7, 8.2); plane.add(ck); }
// nubes propias (para pasar entre ellas)
const myClouds = new THREE.Group(); scene.add(myClouds);
{ const cm = mat('#ffffff', { roughness: 1, flatShading: true, emissive: '#8a8a8a' });
  for (let i = 0; i < 9; i++) { const c = new THREE.Group(); for (let k = 0; k < 5; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(2.6 + rnd() * 2, 1), cm); b.position.set((k - 2) * 2.8, rnd() * 1.4, (rnd() - 0.5) * 2.6); c.add(b); }
    c.position.set(8.5 + (rnd() - 0.5) * 34 + (i % 2 ? 10 : -10), 100 + i * 5, -6 + (rnd() - 0.5) * 22); myClouds.add(c); } }

// ---------- pueblo del revés (arriba) ----------
const UY = 700;
const UP = new THREE.Group(); UP.position.set(0, UY, 0); UP.rotation.z = Math.PI; scene.add(UP);
{ const gr = new THREE.Mesh(new THREE.PlaneGeometry(500, 500), mat('#86c95e')); gr.rotation.x = -Math.PI / 2; gr.receiveShadow = true; UP.add(gr);
  const rd = new THREE.Mesh(new THREE.PlaneGeometry(200, 8), mat('#6a6c74')); rd.rotation.x = -Math.PI / 2; rd.position.y = 0.03; rd.receiveShadow = true; UP.add(rd);
  const ucol = ['#ffe39a', '#b5e3d8', '#f6b8c8', '#c6c1ff', '#ffcf9e', '#a9d4ff', '#d8e2a5'];
  [-36, -24, -12, 12, 24, 36].forEach((x, i) => { const h = makeHouse({ x, z: -14, floors: 1 + (i % 2), wall: ucol[i], fh, w: 8, d: 7, roof: roofs[(i + 1) % 5] }); UP.add(h.g); });
  [-30, -18, -6, 6, 18, 30].forEach((x, i) => { const h = makeHouse({ x, z: 14, rot: Math.PI, floors: 1 + ((i + 1) % 2), wall: ucol[(i + 3) % 7], fh, w: 8, d: 7, roof: roofs[(i + 3) % 5] }); UP.add(h.g); });
  for (let i = 0; i < 30; i++) { const x = -60 + rnd() * 120, z = (rnd() < 0.5 ? -1 : 1) * (24 + rnd() * 30), s = 0.8 + rnd() * 0.6;
    const t = new THREE.Mesh(new THREE.CylinderGeometry(0.35 * s, 0.45 * s, 3 * s, 6), mat('#7a5230')); t.position.set(x, 1.5 * s, z); UP.add(t);
    const l = new THREE.Mesh(new THREE.IcosahedronGeometry(2.2 * s, 0), mat(i % 2 ? '#e88ad0' : '#58b84f', { flatShading: true })); l.position.set(x, 4.2 * s, z); l.castShadow = true; UP.add(l); } }
const UCLK = mkClock(UP, -6, -6.5, 5);
const bench = new THREE.Group(); add(bench, -6, 0, 0.5, UP); { const m = mat('#8a5a3a'); add(bx(9, 0.3, 1.2, m), 0, 1.15, 0, bench); for (const x of [-4, 0, 4]) add(bx(0.3, 1.1, 1.0, m), x, 0.55, 0, bench); }
// marcas en la pared (10 años) y calendario
const tallyT = cv(512, 256, g => { g.fillStyle = '#f3ead8'; g.fillRect(0, 0, 512, 256); g.strokeStyle = '#3a2a2a'; g.lineWidth = 9; g.lineCap = 'round';
  for (let k = 0; k < 2; k++) { const x0 = 40 + k * 240, y0 = 60; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(x0 + i * 32, y0); g.lineTo(x0 + i * 32, y0 + 120); g.stroke(); } g.beginPath(); g.moveTo(x0 - 14, y0 + 100); g.lineTo(x0 + 112, y0 + 20); g.stroke(); }
  g.fillStyle = '#c0303a'; g.font = '900 40px Montserrat'; g.textAlign = 'center'; g.fillText('AÑOS AQUÍ', 256, 236); });
const tally = new THREE.Mesh(new THREE.PlaneGeometry(4.4, 2.2), new THREE.MeshStandardMaterial({ map: tallyT })); add(tally, 12, 3.0, -10.43, UP);
const calT = cv(512, 560, g => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, 512, 560); g.fillStyle = '#d63a3a'; g.fillRect(0, 0, 512, 110);
  g.fillStyle = '#fff'; g.font = '900 64px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('CALENDARIO', 256, 58);
  g.fillStyle = '#2a2a3a'; g.font = '900 40px Montserrat'; for (let d = 1; d <= 31; d++) { const c = (d - 1) % 7, r = (d - 1) / 7 | 0; g.fillText(String(d), 50 + c * 69, 160 + r * 84); }
  g.strokeStyle = '#d63a3a'; g.lineWidth = 9; g.beginPath(); g.arc(50 + 3 * 69, 160 + 2 * 84, 38, 0, 7); g.stroke(); });
const cal = new THREE.Group(); add(cal, -24, 0, -9.4, UP); { const p = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 4.6), new THREE.MeshStandardMaterial({ map: calT })); p.position.y = 4.0; p.position.z = 0.13; cal.add(p);
  const b = bx(4.5, 4.9, 0.2, mat('#3a2a2a')); b.position.y = 4.0; cal.add(b); for (const x of [-1.8, 1.8]) add(bx(0.3, 2, 0.3, mat('#3a2a2a')), x, 1.0, 0, cal); }
// cuerdas rotas de los niños perdidos (en UP)
const UROPES = []; for (let i = 0; i < 10; i++) { const r = new THREE.Mesh(ropeG, ropeM); UP.add(r); UROPES.push(r); }
let uropeN = 0;
function stub(ch, len = 1.4) { const r = UROPES[uropeN++]; if (!r) return; const p = ch.g.position, s = ch.g.scale.y, a = V(p.x, p.y + 2.1 * s, p.z + 0.4 * s);
  const b = a.clone().add(V(Math.sin(p.x * 3) * 0.3, -len, 0.35)); const d = b.clone().sub(a); r.visible = true; r.scale.set(0.05, d.length(), 0.05); r.position.copy(a).add(b).multiplyScalar(0.5); r.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); }

// sábana
const sheet = bx(5.0, 0.12, 3.0, mat('#ffffff', { roughness: 0.9 })); scene.add(sheet);

// ---------- personajes ----------
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const mom = makeChar({ shirt: '#e86fa0', pants: '#3a3a5a', hair: 'long', hairColor: '#2b1a10', lashes: true, scale: 0.74 });
const dad = makeChar({ shirt: '#3a7bd5', pants: '#5a4a3a', hair: 'short', hairColor: '#111', scale: 0.8 });
const baker = makeChar({ shirt: '#ffffff', coat: '#ffffff', pants: '#5a6a7a', hair: 'cap', capColor: '#ffffff', mustache: true, scale: 0.78 });
const mom2 = makeChar({ shirt: '#7fd17f', pants: '#3a5a3a', hair: 'bun', hairColor: '#6b3f22', lashes: true, scale: 0.74 });
const sara = makeChar({ shirt: '#ff7eb6', pants: '#4a4a8a', hair: 'long', hairColor: '#d9a441', lashes: true, scale: 0.56 });
const lucas = makeChar({ shirt: '#5a7a3a', pants: '#3a3a3a', hair: 'short', hairColor: '#4a3020', mustache: true, scale: 0.76 });
const LOST = [sara, lucas];
const kcol = ['#3fa9f5', '#ffd23f', '#9b59b6', '#2ecc71', '#e67e22', '#1abc9c', '#e74c3c'];
for (let i = 0; i < 7; i++) LOST.push(makeChar({ shirt: kcol[i], pants: ['#2b3a5a', '#6b4a2a', '#333'][i % 3], hair: i % 3 === 1 ? 'long' : i % 3 === 2 ? 'cap' : 'short', capColor: kcol[(i + 3) % 7], hairColor: ['#2b1a10', '#c0392b', '#d9a441', '#111'][i % 4], lashes: i % 3 === 1, scale: 0.54 + (i % 3) * 0.03 }));
const TK = [0, 1, 2].map(i => makeChar({ shirt: ['#ff5252', '#00bcd4', '#cddc39'][i], pants: '#2f4f8f', hair: i === 1 ? 'long' : 'short', hairColor: ['#111', '#6b3f22', '#d9a441'][i], lashes: i === 1, scale: 0.56 }));
const crowd = [];
const shirts = ['#e74c3c', '#3498db', '#2ecc71', '#9b59b6', '#f1c40f', '#1abc9c', '#e67e22', '#34495e'];
for (let i = 0; i < 8; i++) crowd.push(makeChar({ shirt: shirts[i], pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i % 4], hair: i % 3 === 0 ? 'long' : 'short', hairColor: ['#2b1a10', '#6b3f22', '#d9a441', '#111'][i % 4], lashes: i % 3 === 0, scale: 0.7 + rnd() * 0.1 }));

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
let shake = 0, fx = {}, inUp = false, below = false, roll = 0;
const fill = new THREE.PointLight('#b8c8ff', 0, 45, 1); scene.add(fill);
function cam(lt, d, p0, p1, t0, t1, fov = 50, ease = Ez.io) {
  const k = ease(clamp(lt / d)); let p = p0.clone().lerp(p1, k), t = t0.clone().lerp(t1, k);
  if (shake) { p.x += Math.sin(lt * 53) * shake; p.y += Math.sin(lt * 61 + 1) * shake; t.x += Math.sin(lt * 47 + 2) * shake; }
  if (inUp) { UP.updateMatrixWorld(true); p = UP.localToWorld(p); t = UP.localToWorld(t); camera.up.set(0, -1, 0); } else camera.up.set(0, 1, 0);
  camera.position.copy(p); camera.fov = fov; camera.updateProjectionMatrix(); camera.lookAt(t); if (roll) camera.rotateZ(roll);
  const dn = inUp || below; sun.target.position.copy(t); sun.position.copy(t).add(V(40, dn ? -80 : 80, 30)); fill.position.copy(p);
  if (dn) { const a = hemi.color.clone(); hemi.color.copy(hemi.groundColor); hemi.groundColor.copy(a); }
  const s = Math.min(200, Math.max(25, p.distanceTo(t) * 0.9)); const sc = sun.shadow.camera; sc.left = -s; sc.right = s; sc.top = s; sc.bottom = -s; sc.far = 400; sc.updateProjectionMatrix();
}
function put(ch, x, y, z, ry, ps, face, t, k) {
  ch.g.visible = true; ch.g.position.set(x, y, z); ch.g.rotation.set(0, ry, 0); pose(ch, ps, t, k);
  let f = face; const i = chars.indexOf(ch);
  if ((f === 'happy' || f === 'determined' || f === 'smug') && ((t * 0.37 + i * 0.13) % 1) < 0.04) f = 'blink';
  ch.setFace(f);
}
const putU = (ch, ...a) => { UP.add(ch.g); put(ch, ...a); };
const facing = (x, z, tx, tz) => Math.atan2(tx - x, tz - z);
const popK = (T0, tp, d = 0.4) => T0 < tp ? 0 : Ez.back(clamp((T0 - tp) / d));
const badge = (txt, col, t0) => { fx.badge = { txt, col, t0 }; };
function faceCam(lt, d, ch, x, y, z, ry, d0, d1, side = 0, fov = 45, dy = 0) {
  const sc = ch.g.scale.y, hy = y + 4.66 * sc, ay = hy - 0.75 * sc + dy * 0.3, cy = hy - 0.2 * sc; d0 *= 1.45; d1 *= 1.45;
  const dx = Math.sin(ry), dz = Math.cos(ry); const sx = Math.cos(ry), sz = -Math.sin(ry);
  cam(lt, d, V(x + dx * d0 + sx * side, cy, z + dz * d0 + sz * side), V(x + dx * d1 + sx * side, cy, z + dz * d1 + sz * side), V(x, ay, z), V(x, ay, z), fov);
}
const armsOut = ch => { ch.armL.rotation.z = -1.45; ch.armR.rotation.z = 1.45; };
const sit = ch => { ch.legL.rotation.x = -1.45; ch.legR.rotation.x = -1.45; };
const night = (fog = [140, 650]) => { setSky('night', fog); fill.intensity = 1.6; lampLight.intensity = 9; props.moon.visible = true; props.moon.position.set(-150, 300, -700); };
// niños flotando atados a la farola
const FK = [[kid, 2.4, 7.6, 2.6, 0], [TK[0], -1.6, 6.6, 2.2, 1.3], [TK[1], 0.6, 9.4, 1.0, 2.1], [TK[2], 3.6, 5.6, 0.6, 3.4]];
function floaters(t, steel = false, only = null, x0 = LPX, z0 = LPZ, anc = ANC) {
  FK.forEach(([ch, dx, y, dz, ph]) => { if (only && !only.includes(ch)) return;
    const sw = Math.sin(t * 1.3 + ph) * 0.5; put(ch, x0 + dx + sw, y + Math.sin(t * 1.7 + ph) * 0.35, z0 + dz, facing(dx, dz, 0, 12) + Math.sin(t + ph) * 0.2, ch === kid ? 'wave2' : 'cheer', 'happy', t + ph);
    ch.legL.rotation.x = 0.3; ch.legR.rotation.x = -0.2; ch.g.updateMatrixWorld(true); rope(anc, waist(ch), steel); });
}
const TAKEOFF = V(LPX + 2.4, 7.6, LPZ + 2.6);

// ---------- planos ----------
const S = [];
const shot = (s, f) => S.push({ s, f });
const walkers = (t, n = 6) => { for (let i = 0; i < n; i++) { const dir = i % 2 ? 1 : -1; put(crowd[i], -30 + i * 8 + ((t * 2.0 * dir) % 12), 0.3, i % 2 ? 5.5 : -5.5, dir * Math.PI / 2, 'walk', 'happy', t + i); } };
// 0 · pueblo desde el aire
shot(0, (lt, d, t) => { setSky('day'); walkers(t); putDog(14 + t * 1.5, 0.3, -5.5, Math.PI / 2, t, 'walk');
  cam(lt, d, V(-30, 30, 42), V(-16, 22, 32), V(-4, 3, -6), V(-2, 5, -6), 50); badge('LA GRAVEDAD CAMBIA CADA HORA', '#ffd23f', WT(0, 'gravedad')); });
// 1 · el reloj gira
shot(WT(0, 'cambia'), (lt, d, t) => { setSky('day'); const k = Ez.io(clamp(lt / d)); const m = 55 + k * (60 * 12 + 5); CLK.set(2 + Math.floor(m / 60), m % 60);
  if (k > 0.98) CLK.set(3, 0); cam(lt, d, V(CKX - 2, 6.6, CKZ + 7), V(CKX - 0.6, 8.2, CKZ + 5), V(CKX, 8.4, CKZ), V(CKX, 8.4, CKZ), 48); });
// 2 · a las tres en punto
shot(LS(1), (lt, d, t) => { setSky('day'); CLK.set(3, 0); fx.ding = LS(1) + 0.15; badge('15:00', '#ffffff', LS(1) + 0.1); walkers(t, 4);
  cam(lt, d, V(CKX + 1.5, 7.6, CKZ + 4.5), V(CKX + 0.6, 8.0, CKZ + 3.6), V(CKX, 8.3, CKZ), V(CKX, 8.4, CKZ), 50, Ez.out); });
// 3 · todo se da la vuelta
shot(WT(1, 'todo'), (lt, d, t) => { setSky('day'); CLK.set(3, 0); const k = Ez.io(clamp(lt / (d * 0.9))); roll = k * Math.PI;
  for (let i = 0; i < 6; i++) { const up = Ez.in(clamp(lt / d)) * (2 + i % 3) * 3; put(crowd[i], -16 + i * 5, 0.3 + up, i % 2 ? 4 : -4, i * 0.8 + lt * (i % 2 ? 2 : -2), 'scared', 'shock', t + i); crowd[i].g.rotation.x = up * 0.15 * (i % 2 ? 1 : -1); }
  FLOAT.forEach((b, i) => { b.visible = true; b.position.set(-14 + i * 6, 0.6 + Ez.in(clamp(lt / d)) * (6 + i * 2), -2 + (i % 2) * 4); b.rotation.set(lt * 2 + i, lt * 3, 0); });
  cam(lt, d, V(-28, 3, 1.5), V(-26, 3.5, 1.5), V(-6, 5, 0), V(-6, 6, 0), 55); });
// 4 · andamos por el techo
shot(WT(1, 'andamos'), (lt, d, t) => { setSky('day'); const X = -300;
  RH.ceil.add(mom.g); put(mom, 2.6 - lt * 1.2, 0, -4.6, -Math.PI / 2, 'walk', 'happy', t);
  RH.ceil.add(dad.g); put(dad, -4.2 + lt * 0.4, 0, -6.4, 0.2, 'idle', 'happy', t);
  RH.ceil.add(kid.g); put(kid, 4.6 - lt * 1.6, 0, -2.6, -Math.PI / 2, 'walk', 'happy', t + 1);
  cam(lt, d, V(X + 1.5, 2.4, 11), V(X - 0.5, 2.6, 10), V(X, 4.8, -4), V(X, 5.0, -4), 58); badge('ANDAMOS POR EL TECHO', '#9fe0ff', WT(1, 'andamos')); });
// 5 · el panadero amasa boca abajo
shot(LS(2), (lt, d, t) => { setSky('day'); const X = -400; RB.ceil.add(baker.g); put(baker, 0, 0, -5.3, 0, 'hold', 'happy', t);
  const kn = Math.sin(t * 9); baker.armL.rotation.x = -1.2 + kn * 0.25; baker.armR.rotation.x = -1.2 - kn * 0.25; RB.dough.scale.set(1 + kn * 0.08, 0.55 - kn * 0.05, 1);
  RB.flour.forEach((f, i) => { const u = ((t * 0.8 + i / 6) % 1); f.visible = true; f.position.set(-0.8 + i * 0.3, 7 - 1.9 - u * 3.5, -4 + Math.sin(i * 2) * 0.6); });
  cam(lt, d, V(X + 2.5, 2.8, 7.5), V(X + 1.2, 2.9, 6.5), V(X, 4.4, -4.8), V(X, 4.5, -4.8), 55); badge('PANADERÍA BOCA ABAJO', '#ffe27a', LS(2) + 0.2); });
// 6 · perros con botas de imán
shot(WT(2, 'los'), (lt, d, t) => { setSky('day'); putDog(-20 + lt * 1.4, 0.3, -5.0, Math.PI / 2, t, 'walk', 0.9);
  FLOAT.forEach((b, i) => { b.visible = true; b.position.set(-22 + i * 2.2, 2 + ((t * 1.6 + i * 1.3) % 6), -6 + (i % 2) * 2.5); b.rotation.set(t * 2 + i, t * 3, 0); });
  put(crowd[3], -14.5, 5 + Math.sin(t * 2) * 0.4, -7, 0.4, 'scared', 'shock', t); crowd[3].g.rotation.z = 0.5;
  cam(lt, d, V(-23, 2.0, 4.5), V(-20, 2.0, 4.0), V(-20 + lt * 1.4, 2.2, -5), V(-18.8, 2.4, -5), 52); badge('BOTAS DE IMÁN', '#ff6b6b', WT(2, 'botas')); });
// 7 · niños atados a una farola
shot(LS(3), (lt, d, t) => { setSky('day'); floaters(t); put(mom, LPX - 2.5, 0.3, LPZ + 1.2, 0.5, 'lookUp', 'smile', t);
  cam(lt, d, V(LPX - 8, 2.2, 16), V(LPX - 5, 2.8, 14), V(LPX + 1, 6.0, LPZ + 1), V(LPX + 1, 6.4, LPZ + 1), 55); });
// 8 · como globos
shot(WT(3, 'como'), (lt, d, t) => { setSky('day'); floaters(t); const p = kid.g.position;
  cam(lt, d, V(p.x + 2.5, p.y + 2.2, p.z + 6.5), V(p.x + 1.2, p.y + 2.4, p.z + 5.5), V(p.x, p.y + 1.6, p.z), V(p.x, p.y + 1.7, p.z), 50); badge('COMO GLOBOS', '#ffd23f', WT(3, 'globos') - 0.2); });
// 9 · ¡no te sueltes nunca!
shot(LS(4) - 0.05, (lt, d, t) => { setSky('day'); floaters(t, false, [TK[0], TK[2]]); const ry = 0.5; put(mom, LPX - 2.5, 0.3, LPZ + 1.2, ry, 'point', 'shout', t);
  faceCam(lt, d, mom, LPX - 2.5, 0.3, LPZ + 1.2, ry, 4.4, 3.6, 0, 48, -0.6); });
// 10 · mi madre lo repite cada día
shot(LS(5), (lt, d, t) => { setSky('day'); floaters(t); put(mom, LPX - 2.5, 0.3, LPZ + 1.2, 0.8, 'point', 'angry', t); mom.headG.rotation.x = -0.4;
  cam(lt, d, V(LPX - 6, 1.6, LPZ + 9), V(LPX - 5.2, 1.8, LPZ + 8), V(LPX + 0.5, 6.2, LPZ + 1.6), V(LPX + 0.5, 6.6, LPZ + 1.6), 56); });
// 11 · los niños que se sueltan
shot(WT(5, 'porque'), (lt, d, t) => { setSky('evening', [200, 900]);
  cam(lt, d, V(-13.4, 3.0, 2.6), V(-11.6, 3.0, 2.4), V(-12.6, 3.0, -9.4), V(-11.6, 3.0, -9.4), 50, Ez.lin); badge('NIÑOS PERDIDOS', '#ffffff', WT(5, 'ninos')); });
// 12 · no vuelven (cuerda rota)
shot(WT(5, 'no') - 0.05, (lt, d, t) => { night(); const end = V(ANC.x + 0.6 + Math.sin(t * 2) * 0.25, ANC.y - 2.2, ANC.z + 0.6); rope(ANC, end);
  cam(lt, d, V(LPX - 3, 1.4, LPZ + 6.5), V(LPX - 2.4, 1.6, LPZ + 5.5), V(LPX, 3.0, LPZ), V(LPX, 3.6, LPZ), 50); });
// 13 · un martes a las tres
shot(LS(6), (lt, d, t) => { setSky('day'); CLK.set(3, 0); fx.ding = LS(6) + 0.3; badge('MARTES · 15:00', '#ffd23f', LS(6) + 0.1); floaters(t);
  cam(lt, d, V(CKX - 3, 4, CKZ + 9), V(CKX - 1.5, 6.5, CKZ + 6), V(CKX, 8.2, CKZ), V(CKX, 8.4, CKZ), 52); });
// 14 · mi cuerda hizo crac
const tCrac = WT(6, 'crac') + 0.08;
shot(WT(6, 'mi'), (lt, d, t) => { setSky('day'); const br = t >= tCrac; const up = br ? Ez.in(clamp((t - tCrac) / 0.8)) * 6 : 0;
  put(kid, TAKEOFF.x, TAKEOFF.y + up + Math.sin(t * 1.7) * 0.2, TAKEOFF.z, facing(2.4, 2.6, 0, 12), br ? 'armsUp' : 'wave2', br ? 'shock' : 'happy', t); kid.g.updateMatrixWorld(true);
  const w = waist(kid); if (!br) rope(ANC, w); else { const mid = ANC.clone().lerp(w, 0.5); rope(ANC, V(ANC.x + 0.8, ANC.y - 1.6, ANC.z + 1.0)); rope(w, w.clone().add(V(-0.4, -1.4, -0.4))); }
  fx.boom = tCrac; if (br) shake = Math.max(0, 0.25 - (t - tCrac) * 0.5);
  cam(lt, d, V(LPX + 7, 5, LPZ + 14), V(LPX + 6, 5.4, LPZ + 13), V(LPX + 1.5, 6.6, LPZ + 1.5), V(LPX + 1.5, 7.2, LPZ + 1.5), 55); badge('¡CRAC!', '#ff6b6b', tCrac); });
// 15 · caí hacia arriba
shot(LS(7), (lt, d, t) => { setSky('day', [200, 900]); const y = TAKEOFF.y + 6 + lt * 6 + lt * lt * 7; put(kid, TAKEOFF.x, y, TAKEOFF.z, 0.2, 'armsUp', 'scared', t);
  floaters(t, false, [TK[0], TK[1], TK[2]]); put(mom, LPX - 2.5, 0.3, LPZ + 1.2, 0.5, 'armsUp', 'shock', t); mom.headG.rotation.x = -0.5;
  cam(lt, d, V(LPX - 3, 1.8, LPZ + 12), V(LPX - 3, 1.9, LPZ + 12), V(TAKEOFF.x, y - 3, TAKEOFF.z), V(TAKEOFF.x, y - 3, TAKEOFF.z), 60, Ez.lin); });
// 16 · pasé las nubes
shot(WT(7, 'pase', 1), (lt, d, t) => { setSky('day', null); const y = 96 + lt * 14; put(kid, TAKEOFF.x, y, TAKEOFF.z, 0.3, 'armsUp', 'shock', t);
  cam(lt, d, V(TAKEOFF.x + 9, y - 2, TAKEOFF.z + 16), V(TAKEOFF.x + 8, y - 0.5, TAKEOFF.z + 15), V(TAKEOFF.x, y + 1.5, TAKEOFF.z), V(TAKEOFF.x, y + 2, TAKEOFF.z), 55, Ez.lin); badge('LAS NUBES', '#ffffff', WT(7, 'nubes') - 0.2); });
// 17 · pasé los aviones
shot(WT(7, 'pase', 2), (lt, d, t) => { setSky('day', null); const y = 300 + lt * 10; put(kid, TAKEOFF.x, y, TAKEOFF.z, 0.3, 'armsUp', 'shock', t);
  plane.visible = true; plane.position.set(TAKEOFF.x + 16 - (lt / d) * 32, 302, TAKEOFF.z - 14); plane.rotation.set(0, -Math.PI / 2, 0);
  cam(lt, d, V(TAKEOFF.x + 6, y - 3, TAKEOFF.z + 22), V(TAKEOFF.x + 4, y - 1, TAKEOFF.z + 21), V(TAKEOFF.x - 3, y + 1, TAKEOFF.z - 6), V(TAKEOFF.x - 3, y + 2, TAKEOFF.z - 6), 55, Ez.lin); badge('LOS AVIONES', '#9fe0ff', WT(7, 'aviones') - 0.2); });
// 18 · me estampé contra un suelo
const tHit = WT(8, 'suelo');
shot(LS(8), (lt, d, t) => { setSky('day', null); below = true; const hit = t >= tHit;
  if (!hit) { const k = clamp((t - LS(8)) / (tHit - LS(8))); const y = UY - 40 + Ez.in(k) * (40 - 3.6); put(kid, 0, y, -3, 0.2, 'armsUp', 'scared', t); }
  else { putU(kid, 0, 0.35, 3, 0, 'wave2', 'shock', t); kid.g.rotation.x = -Math.PI / 2; kid.armL.rotation.z = -2.2; kid.armR.rotation.z = 2.2; }
  fx.boom = tHit; fx.flash = hit ? Math.max(0, 1 - (t - tHit) * 3) : 0; shake = hit ? Math.max(0, 1.2 - (t - tHit) * 2.5) : 0;
  cam(lt, d, V(6, UY - 15, 10), V(5, UY - 13, 9), V(0, UY - 5, -1), V(0, UY - 2, 0), 55); });
// 19 · arriba
shot(WT(8, 'arriba'), (lt, d, t) => { setSky('day', null); below = true; putU(kid, 0, 0.35, 3, 0, 'wave2', 'meh', t); kid.g.rotation.x = -Math.PI / 2; kid.armL.rotation.z = -2.2; kid.armR.rotation.z = 2.2;
  cam(lt, d, V(26, UY - 50, 44), V(22, UY - 44, 38), V(0, UY - 2, -2), V(0, UY - 2, -2), 55); badge('UN SUELO... ARRIBA', '#ffd23f', WT(8, 'arriba')); });
// 20 · del revés (giro de cámara)
shot(WT(8, 'del') - 0.05, (lt, d, t) => { setSky('day'); inUp = true; roll = Math.PI * (1 - Ez.io(clamp(lt / 0.9)));
  const k = clamp((lt - 0.3) / 0.5); putU(kid, 0, 0, 3, 0, 'idle', k < 1 ? 'shock' : 'meh', t); kid.headG.rotation.z = Math.sin(t * 6) * 0.2;
  cam(lt, d, V(3, 3.2, 12), V(2, 3.0, 10.5), V(0, 2.0, 3), V(0, 2.0, 3), 50); badge('DEL REVÉS', '#ffffff', WT(8, 'del')); });
// niños perdidos en el pueblo de arriba
const LP = [[-3.2, 6], [3.0, 6.4], [-5.5, 4.2], [5.8, 4.4], [-1.4, 8.2], [1.6, 8.6], [-7.4, 6.4], [7.6, 6.8], [0.2, 10.4]];
function lostKids(t, face = 'happy', ps = 'idle', tx = 0, tz = 3, ropes = true) { LOST.forEach((c, i) => { const [x, z] = LP[i]; putU(c, x, 0, z, facing(x, z, tx, tz), typeof ps === 'function' ? ps(i) : ps, typeof face === 'function' ? face(i) : face, t + i * 0.4); if (ropes) stub(c); }); }
// 21 · otro pueblo colgado del cielo
shot(LS(9), (lt, d, t) => { setSky('day', [200, 900]); inUp = true; putU(kid, 0, 0, 3, Math.PI, 'idle', 'shock', t);
  cam(lt, d, V(-26, 34, 50), V(-18, 26, 40), V(0, 0, -4), V(0, 1, -4), 52); badge('EL PUEBLO DE ARRIBA', '#ffd23f', LS(9) + 0.2); });
// 22 · lleno de niños
shot(WT(9, 'lleno'), (lt, d, t) => { setSky('day', [200, 900]); inUp = true; putU(kid, 0, 0, 3, Math.PI, 'idle', 'shock', t);
  const k = Ez.out(clamp(lt / 1.3)); LOST.forEach((c, i) => { const [x, z] = LP[i]; const sx = x * 3, sz = z * 2.2 + 6; const px = sx + (x - sx) * k, pz = sz + (z - sz) * k;
    putU(c, px, 0, pz, facing(px, pz, 0, 3), k < 1 ? 'run' : 'wave', 'happy', t + i); stub(c); });
  cam(lt, d, V(-1.5, 3.4, -3.5), V(-1.2, 3.6, -4.5), V(0, 2.4, 6), V(0, 2.4, 6), 58); });
// 23 · ¿tú también te soltaste?
shot(LS(10) - 0.05, (lt, d, t) => { setSky('day', [200, 900]); inUp = true; lostKids(t); const [x, z] = LP[0]; putU(sara, x, 0, z, facing(x, z, 0, 3), 'pointFwd', 'innocent', t);
  faceCam(lt, d, sara, x, 0, z, facing(x, z, 0, 3), 3.6, 3.0, 0, 46, -0.6); });
// 24 · eran todos los niños perdidos
shot(LS(11), (lt, d, t) => { setSky('day', [200, 900]); inUp = true; lostKids(t, i => i % 3 ? 'happy' : 'smile', 'idle', 0, 3); putU(kid, 0, 0, 3, Math.PI, 'idle', 'shock', t);
  cam(lt, d, V(0, 4.2, -5.0), V(0, 4.6, -6.0), V(0, 1.8, 6.4), V(0, 1.8, 6.4), 58); badge('NIÑOS PERDIDOS', '#ffffff', WT(11, 'perdidos') - 0.2); });
// 25 · diez años
shot(WT(11, 'algunos'), (lt, d, t) => { setSky('day', [200, 900]); inUp = true; putU(lucas, 9.0, 0, -8.6, 0.3, 'shrug', 'meh', t); stub(lucas, 1.8);
  cam(lt, d, V(10.8, 3.4, 0.6), V(11.0, 3.4, -0.6), V(10.8, 3.0, -10), V(10.8, 3.0, -10), 52); badge('LUCAS · 10 AÑOS', '#ffd23f', WT(11, 'diez') - 0.15); });
// 26 · una vez al año
shot(LS(12), (lt, d, t) => { setSky('day', [200, 900]); inUp = true; putU(sara, -21.6, 0, -6.8, -0.6, 'pointFwd', 'determined', t);
  cam(lt, d, V(-24.5, 4.0, -1.6), V(-24.3, 4.0, -3.2), V(-24, 3.9, -9.4), V(-24, 3.9, -9.4), 55); badge('1 VEZ AL AÑO', '#ff6b6b', WT(12, 'una')); });
// 27 · esperando la hora correcta
shot(LS(13), (lt, d, t) => { setSky('day', [200, 900]); inUp = true; UCLK.set(2, 59);
  [kid, sara, LOST[2], LOST[3], LOST[4]].forEach((c, i) => { const x = -6 - 3.6 + i * 1.8; putU(c, x, 0.0, 0.9, Math.PI, 'idle', i === 0 ? 'meh' : 'determined', t + i); sit(c); });
  cam(lt, d, V(-4.5, 3.2, 7.5), V(-5.2, 4.0, 6.0), V(-6, 5.4, -6.5), V(-6, 6.2, -6.5), 52); });
// 28 · ¡es hoy!
shot(LS(14) - 0.05, (lt, d, t) => { setSky('day', [200, 900]); inUp = true; UCLK.set(2, 59); const ry = 0.2; putU(sara, -2, 0, 4, ry, 'armsUp', 'shout', t); stub(sara);
  faceCam(lt, d, sara, -2, 0, 4, ry, 3.8, 3.1, 0, 46, -0.6); });
// 29 · a las tres y un minuto
shot(WT(14, 'tres'), (lt, d, t) => { setSky('day', [200, 900]); inUp = true; const tm = WT(14, 'minuto'); UCLK.set(t < tm ? 2 : 3, t < tm ? 59 : 1); fx.ding = tm;
  badge('15:01', '#ffd23f', tm); cam(lt, d, V(-4.5, 5.2, -1.5), V(-5.4, 5.6, -2.8), V(-6, 6.4, -6.5), V(-6, 6.4, -6.5), 50); });
// 30 · nos cogimos todos de la mano
const RING = [kid, ...LOST];
const ringPos = (i, r = 4.2) => { const a = i / RING.length * Math.PI * 2; return [Math.sin(a) * r, 3 + Math.cos(a) * r]; };
function ring(t, lift = 0, face = 'determined') { RING.forEach((c, i) => { const [x, z] = ringPos(i); putU(c, x, lift * (0.9 + (i % 3) * 0.1), z, facing(x, z, 0, 3), 'idle', face, t + i); armsOut(c); }); }
shot(LS(15), (lt, d, t) => { setSky('day', [200, 900]); inUp = true; ring(t);
  cam(lt, d, V(0, 15, 9), V(0, 13, 8), V(0, 0, 3), V(0, 0.5, 3), 55); badge('TODOS DE LA MANO', '#ffffff', LS(15) + 0.3); });
// 31 · el suelo dejó de tirar
shot(WT(15, 'el'), (lt, d, t) => { setSky('day', [200, 900]); inUp = true; ring(t, Ez.in(clamp(lt / d)) * 3, 'shock');
  cam(lt, d, V(-9, 1.2, 12), V(-8.5, 1.0, 11), V(0, 2.4, 3), V(0, 3.4, 3), 55); });
// 32 · y caímos (visto desde abajo)
shot(WT(15, 'caimos') - 0.1, (lt, d, t) => { setSky('day', null); below = true; const L = 5 + lt * 12 + lt * lt * 12; ring(t, L, 'happy');
  cam(lt, d, V(26, UY - 80 - lt * 18, 30), V(26, UY - 86 - lt * 24, 30), V(0, UY - L - 2, 3), V(0, UY - L - 2, 3), 55, Ez.lin); });
// 33 · llovieron niños sobre el pueblo
const RP = [[-14, -2], [-4, 3], [8, -1], [18, 2], [-9, 6], [3, -4], [14, 6], [-18, 4], [24, -3]];
shot(LS(16), (lt, d, t) => { setSky('evening', [200, 900]); LOST.forEach((c, i) => { const [x, z] = RP[i]; const y = 46 - ((lt * 14 + i * 5.3) % 44);
    put(c, x, y, z, t * 2 + i, 'armsUp', i % 2 ? 'happy' : 'shock', t + i); c.g.rotation.z = Math.sin(t * 3 + i) * 0.5; });
  for (let i = 0; i < 5; i++) put(crowd[i], -16 + i * 8, 0.3, i % 2 ? 5.5 : -5.5, Math.PI / 2 * (i % 2 ? -1 : 1), 'armsUp', 'shock', t + i);
  cam(lt, d, V(2, 2.2, 24), V(2, 3.0, 22), V(2, 14, -2), V(2, 17, -2), 60); badge('LLOVIERON NIÑOS', '#ffd23f', WT(16, 'llovieron')); });
// 34 · las madres los cogían con sábanas
const SX = 20, SZ = 0;
shot(WT(16, 'las'), (lt, d, t) => { setSky('evening', [200, 900]); const tc = WT(16, 'sabanas') + 0.1; const hit = t >= tc;
  const dip = hit ? Math.sin((t - tc) * 14) * Math.exp(-(t - tc) * 4) * 0.5 : 0;
  sheet.visible = true; sheet.position.set(SX, 2.3 - Math.abs(dip), SZ); sheet.rotation.y = Math.PI / 2;
  put(mom2, SX, 0.3, SZ - 3.1, 0, 'hold', hit ? 'happy' : 'scared', t); put(crowd[5], SX, 0.3, SZ + 3.1, Math.PI, 'hold', hit ? 'happy' : 'scared', t);
  const c = LOST[3]; const y = hit ? 2.45 - Math.abs(dip) + Math.max(0, Math.sin((t - tc) * 7)) * 1.5 * Math.exp(-(t - tc) * 3) : 2.45 + (tc - t) * 16; put(c, SX, y, SZ, 0.3, hit ? 'cheer' : 'armsUp', hit ? 'happy' : 'shock', t);
  fx.pop = tc; cam(lt, d, V(SX + 16, 3.4, SZ + 2), V(SX + 15, 3.8, SZ + 1.6), V(SX, 4.0, SZ), V(SX, 4.6, SZ), 55); });
// 35 · mi madre cogió a cuatro
shot(LS(17), (lt, d, t) => { setSky('evening', [200, 900]); sheet.visible = true; sheet.position.set(SX, 2.2, SZ); sheet.rotation.y = Math.PI / 2;
  put(mom, SX, 0.3, SZ - 3.1, 0, 'hold', 'happy', t); put(mom2, SX, 0.3, SZ + 3.1, Math.PI, 'hold', 'happy', t);
  [LOST[2], LOST[4], LOST[5], LOST[6]].forEach((c, i) => { put(c, SX - 0.3 + (i % 2) * 0.6, 1.1, SZ - 1.6 + i * 1.05, Math.PI / 2 + 0.2 * (i - 1.5), 'wave', 'happy', t + i); sit(c); });
  cam(lt, d, V(SX + 11, 4.2, SZ + 1), V(SX + 9.5, 4.0, SZ + 0.5), V(SX, 2.8, SZ), V(SX, 2.8, SZ), 52); badge('CUATRO', '#ffd23f', WT(17, 'cuatro')); });
// 36 · ninguno era yo
shot(WT(17, 'ninguno'), (lt, d, t) => { setSky('evening', [200, 900]); sheet.visible = true; sheet.position.set(SX, 2.2, SZ); sheet.rotation.y = Math.PI / 2; const ry = 1.1;
  put(mom, SX, 0.3, SZ - 3.1, ry, 'idle', 'shock', t); [LOST[2], LOST[4]].forEach((c, i) => { put(c, SX - 0.3 + i * 0.6, 1.1, SZ - 1.6 + i * 1.05, -2.4, 'idle', 'innocent', t); sit(c); });
  faceCam(lt, d, mom, SX, 0.3, SZ - 3.1, ry, 4.4, 3.7, 0, 48, -0.6); });
// 37 · yo caí en la farola
shot(WT(17, 'yo', 2) - 0.05, (lt, d, t) => { setSky('evening', [200, 900]); lampLight.intensity = 3; const sw = Math.sin(t * 2.4) * 0.12;
  put(kid, LPX + 1.15, 2.95, LPZ + 0.25, 0.15 + sw, 'hang', 'wink', t); kid.armL.rotation.z = -0.4;
  cam(lt, d, V(LPX + 3.5, 3.0, LPZ + 8.5), V(LPX + 2.6, 3.6, LPZ + 7.2), V(LPX + 1.2, 4.6, LPZ), V(LPX + 1.2, 4.8, LPZ), 50); badge('EN LA FAROLA', '#ffffff', WT(17, 'farola') - 0.1); });
// 38 · cuerdas de acero
shot(LS(18), (lt, d, t) => { setSky('day'); floaters(t, true);
  cam(lt, d, V(LPX - 6, 3, LPZ + 15), V(LPX - 3.5, 3.6, LPZ + 13), V(LPX + 1, 5.6, LPZ + 1), V(LPX + 1, 6.0, LPZ + 1), 55); badge('CUERDAS DE ACERO', '#cfd8e8', WT(18, 'acero') - 0.1); });
// 39 · los martes a las tres hay fiesta
shot(WT(18, 'y'), (lt, d, t) => { setSky('day', [200, 900]); const A = V(80, 3.5, 2);
  floaters(t, true, null, 80, 2, A);
  LOST.forEach((c, i) => { const a = i / 9 * Math.PI * 2; put(c, 80 + Math.cos(a) * 10, 0.3 + Math.abs(Math.sin(t * 6 + i)) * 0.8, 2 + Math.sin(a) * 7, facing(80 + Math.cos(a) * 10, 2 + Math.sin(a) * 7, 80, 2), 'cheer', 'happy', t + i); });
  crowd.forEach((c, i) => { const a = i / 8 * Math.PI * 2 + 0.3; put(c, 80 + Math.cos(a) * 15, 0.3, 2 + Math.sin(a) * 10, facing(80 + Math.cos(a) * 15, 2 + Math.sin(a) * 10, 80, 2), 'cheer', 'happy', t + i); });
  props.confetti.visible = true; props.confetti.children.forEach(m => { const u = m.userData; m.position.set(70 + u.x * 20, 0.3 + (16 - ((t * u.sp * 3 + u.ph * 3) % 16)), -6 + u.z * 16); m.rotation.set(t * 4 * u.sp + u.ph, t * 3 + u.ph, 0); });
  fx.ding = WT(18, 'fiesta'); cam(lt, d, V(96, 9, 30), V(92, 8, 26), V(80, 4, 2), V(80, 5, 2), 55); badge('¡FIESTA!', '#ff8ad8', WT(18, 'fiesta')); });
// 40 · dale like y suscríbete
shot(LS(19), (lt, d, t) => { setSky('day'); put(kid, 0, 0.3, -6.2, 0, 'wave', 'happy', t); fx.sub = WT(19, 'suscribete');
  faceCam(lt, d, kid, 0, 0.3, -6.2, 0, 4.6, 3.8, 0, 50, -0.9); });
// 41 · luego el botón está en el techo
shot(WT(19, 'luego') - 0.05, (lt, d, t) => { setSky('day'); const k = Ez.in(clamp(lt / d)); put(kid, 0, 0.3 + k * 4, -6.2, 0, 'point', 'wink', t); kid.armR.rotation.x = -3.0;
  fx.sub = WT(19, 'suscribete'); fx.subUp = WT(19, 'techo') - 0.3;
  cam(lt, d, V(0, 3.4, 4.0), V(0, 3.0, 5.0), V(0, 2.8, -6.2), V(0, 4.6, -6.2), 55); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);

// ---------- subtítulos ----------
const KEY = new Set(['gravedad', 'hora', 'tres', 'techo', 'panadero', 'abajo', 'perros', 'iman', 'farola', 'globos', 'sueltes', 'nunca', 'vuelven', 'martes', 'crac', 'arriba', 'nubes', 'aviones',
  'suelo', 'reves', 'pueblo', 'ninos', 'perdidos', 'diez', 'anos', 'ano', 'hoy', 'minuto', 'mano', 'caimos', 'llovieron', 'sabanas', 'cuatro', 'yo', 'acero', 'fiesta', 'like', 'suscribete', 'cielo', 'cuerda']);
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
  chars.forEach(c => { if (c.g.parent !== scene) scene.add(c.g); c.g.visible = false; c.g.rotation.set(0, 0, 0); });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon', 'tooth', 'dentSign']) if (props[k]) props[k].visible = false;
  ROPES.forEach(r => r.visible = false); ropeN = 0; UROPES.forEach(r => r.visible = false); uropeN = 0;
  FLOAT.forEach(b => b.visible = false); RB.flour.forEach(f => f.visible = false); toby.g.visible = false; plane.visible = false; sheet.visible = false;
  CLK.set(2, 55); UCLK.set(2, 50); fill.intensity = 0; lampLight.intensity = 0;
  tower.set(0); shake = 0; fx = {}; inUp = false; below = false; roll = 0; camera.far = 30000;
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
