import * as THREE from 'three';
import { scene, rnd, makeChar, pose, makeHouse, houses, tower, buildTown, props, chars, signMesh, signTex } from './world.js';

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
  night: ['#6a7cc0', '#2d3a58', 1.4, '#9db0ff', 0.6],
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
const north = [[-48, 2, '#f4d58d'], [-36, 2, '#a8d8ea'], [-24, 2, '#e8f4f8'], [-12, 2, '#c7e9b0'], [0, 2, '#f7a1c4'], [12, 2, '#9ec5ff'], [24, 2, '#b9b2a2'], [36, 3, '#ffb3a7'], [48, 2, '#d3b8ff'], [-60, 3, '#ffd1a1']];
const roofs = ['#c94b4b', '#3d6fb6', '#2f8a5a', '#8a4fb3', '#d9822b'];
for (const [x, f, c] of north) {
  const o = { x, z: -13, floors: f, wall: c, fh, w: 8, d: 7, roof: roofs[Math.abs(x / 12) % 5 | 0] };
  if (x === 24) Object.assign(o, { roof: '#5a5a66', win: '#5a6070' });
  HN[x] = makeHouse(o);
}
const south = [[-54, 3], [-42, 3], [-30, 3], [-18, 2], [-6, 3], [6, 3], [18, 4], [30, 3], [42, 2], [54, 3]];
const scol = ['#ffcf9e', '#b5e3d8', '#f6b8c8', '#d8e2a5', '#c6c1ff', '#ffe39a', '#a9d4ff', '#f7c0a0', '#cfe8b0', '#e7c6ff'];
south.forEach(([x, f], i) => { HS[x] = makeHouse({ x, z: 13, rot: Math.PI, floors: f, wall: scol[i], fh, w: 8, d: 7, roof: roofs[(i + 2) % 5] }); });
buildTown();
props.tooth.visible = false; props.dentSign.visible = false;
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
const bx = (w, h, d, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = true; b.receiveShadow = true; return b; };
const cyl = (r1, r2, h, m, n = 16) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, n), m); b.castShadow = true; return b; };
const cv = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
// globos fuera de mi casa (x=12)
const outBalloons = new THREE.Group(); scene.add(outBalloons);
['#ff5a7a', '#ffd23f', '#3fa9f5', '#7ed957'].forEach((c, i) => { const b = new THREE.Mesh(new THREE.SphereGeometry(0.55, 14, 10), mat(c, { roughness: 0.3 })); b.scale.y = 1.2; b.position.set(9.6 + i * 1.6 + (i > 1 ? 1.6 : 0), 4.6 + (i % 2) * 0.6, -9.3); outBalloons.add(b);
  const s = bx(0.04, 2.2, 0.04, mat('#ffffff')); s.position.set(b.position.x, b.position.y - 1.6, -9.3); outBalloons.add(s); });
// habitación genérica (abierta hacia +z)
function room(x0, wall, floor, w = 16, d = 12, h = 7) {
  const g = new THREE.Group(); g.position.set(x0, 0, 0); scene.add(g);
  const m = (o, x, y, z) => { o.position.set(x, y, z); o.castShadow = false; o.receiveShadow = true; g.add(o); return o; };
  m(new THREE.Mesh(new THREE.BoxGeometry(w, 0.1, d + 4), mat(floor)), 0, 0.0, -d / 2 + 2);
  m(new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.4), mat(wall)), 0, h / 2, -d + 2 - 0.2);
  for (const s of [-1, 1]) m(new THREE.Mesh(new THREE.BoxGeometry(0.4, h, d + 4), mat(wall)), s * (w / 2 + 0.2), h / 2, -d / 2 + 2);
  return g;
}
function mkBed(r, x, z, col, blanket) { const b = new THREE.Group(); b.position.set(x, 0, z); r.add(b);
  const fr = bx(3.0, 0.8, 4.6, mat(col)); fr.position.y = 0.4; b.add(fr); const hb = bx(3.0, 2.2, 0.3, mat(col)); hb.position.set(0, 1.1, -2.3); b.add(hb);
  const mt = bx(2.8, 0.35, 4.3, mat('#f4f4f4')); mt.position.y = 0.95; b.add(mt); const pl = bx(1.8, 0.35, 0.8, mat('#ffffff')); pl.position.set(0, 1.25, -1.7); b.add(pl);
  const bl = bx(2.9, 0.2, 2.6, mat(blanket)); bl.position.set(0, 1.18, 0.85); b.add(bl); return b; }
function winPlane(r, x, y, z, w = 3, h = 2.6) { const f = bx(w + 0.4, h + 0.4, 0.12, mat('#ffffff')); f.position.set(x, y, z); r.add(f);
  const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: '#9fd4ff' })); p.position.set(x, y, z + 0.08); r.add(p);
  const c1 = bx(0.12, h, 0.1, mat('#ffffff')); c1.position.set(x, y, z + 0.12); r.add(c1); const c2 = bx(w, 0.12, 0.1, mat('#ffffff')); c2.position.set(x, y, z + 0.12); r.add(c2); return p; }
// MI CUARTO (x=300)
const RA = 300; const winA = []; let calA;
{ const r = room(RA, '#a9d4ff', '#c79a62'); mkBed(r, -3, -6.5, '#3d6fb6', '#ffd23f');
  winA.push(winPlane(r, 3, 4.2, -9.95));
  calA = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 2.2), new THREE.MeshStandardMaterial({ map: cv(256, 320, g => { g.fillStyle = '#fff'; g.fillRect(0, 0, 256, 320); g.fillStyle = '#e8303a'; g.fillRect(0, 0, 256, 80);
    g.fillStyle = '#fff'; g.font = '900 48px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('HOY', 128, 42); g.fillStyle = '#222'; g.font = '900 170px Montserrat'; g.fillText('11', 128, 200); }) }));
  calA.position.set(-0.2, 4.4, -9.95); r.add(calA);
  const poster = signMesh('★ GOL ★', '#2f8a5a', '#ffffff', 2.4, 1.2, 256, 128); poster.position.set(-6.0, 4.6, -9.95); r.add(poster);
  const rug = bx(5, 0.05, 3.5, mat('#ff8fb1')); rug.position.set(1, 0.08, -3.5); r.add(rug); }
// CUARTO DE BRUNO (x=-300): gris, sin nada
const RB = -300; const winB = []; const mirror = {};
{ const r = room(RB, '#8f8f96', '#5a5a60'); mkBed(r, -4, -6.5, '#55555c', '#6f6f78'); winB.push(winPlane(r, -0.5, 4.4, -9.95, 2.4, 2.2));
  // espejo-armario: caja abierta con cristal; el "reflejo" es otro Bruno dentro
  const mg = new THREE.Group(); mg.position.set(4, 0, -5); r.add(mg); mirror.g = mg;
  const fm = mat('#c9a24a', { metalness: 0.4, roughness: 0.4 });
  for (const [w, h, x, y] of [[3.8, 0.35, 0, 0.3], [3.8, 0.35, 0, 5.4], [0.35, 5.4, -1.75, 2.85], [0.35, 5.4, 1.75, 2.85]]) { const p = bx(w, h, 0.4, fm); p.position.set(x, y, 0); mg.add(p); }
  const back = bx(3.6, 5.4, 0.2, mat('#7d7d84')); back.position.set(0, 2.85, -3.2); mg.add(back);
  for (const s of [-1, 1]) { const sd = bx(0.15, 5.4, 3.2, mat('#7d7d84')); sd.position.set(s * 1.72, 2.85, -1.6); mg.add(sd); }
  const top = bx(3.6, 0.15, 3.2, mat('#7d7d84')); top.position.set(0, 5.5, -1.6); mg.add(top);
  const gl = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 4.8), new THREE.MeshStandardMaterial({ color: '#cfe8ff', transparent: true, opacity: 0.18, roughness: 0.05, metalness: 0.6 })); gl.position.set(0, 2.85, 0.05); gl.visible = false; mg.add(gl);
  const tb = bx(2.4, 0.15, 1.6, mat('#6b5a4a')); tb.position.set(-0.5, 1.6, -3.2); r.add(tb); const tl = bx(0.15, 1.6, 0.15, mat('#4a3a2a')); tl.position.set(-0.5, 0.8, -3.2); r.add(tl);
  const plate = cyl(0.55, 0.45, 0.08, mat('#ffffff'), 20); plate.position.set(-0.5, 1.72, -3.2); r.add(plate); mirror.plate = plate; }
// SALÓN DE MI CASA (x=420): globos y tarta
const RC = 420; const candles = []; const roomBalloons = [];
{ const r = room(RC, '#ffe39a', '#c79a62', 16, 12, 7); winPlane(r, 4.5, 4.4, -9.95, 2.6, 2.2);
  const ban = signMesh('¡FELIZ CUMPLE!', '#ff5a7a', '#ffffff', 7, 1.4, 512, 100); ban.position.set(-1.5, 5.6, -9.95); r.add(ban);
  const tb = bx(5, 0.25, 2.6, mat('#c0703a')); tb.position.set(0, 1.7, -4); r.add(tb);
  for (const [x, z] of [[-2.2, -5], [2.2, -5], [-2.2, -3], [2.2, -3]]) { const l = bx(0.2, 1.6, 0.2, mat('#8a4a2a')); l.position.set(x, 0.8, z); r.add(l); }
  const cl = bx(5.2, 0.05, 2.8, mat('#ffffff')); cl.position.set(0, 1.85, -4); r.add(cl);
  const c1 = cyl(1.0, 1.0, 0.7, mat('#ffffff'), 24); c1.position.set(0, 2.2, -4); r.add(c1); const c2 = cyl(1.02, 1.02, 0.12, mat('#ff6fa5'), 24); c2.position.set(0, 2.5, -4); r.add(c2);
  for (let i = 0; i < 11; i++) { const a = i / 11 * Math.PI * 2; const x = Math.cos(a) * 0.7, z = -4 + Math.sin(a) * 0.7;
    const c = cyl(0.05, 0.05, 0.45, mat(['#3fa9f5', '#ffd23f', '#7ed957'][i % 3]), 6); c.position.set(x, 2.78, z); r.add(c);
    const f = new THREE.Mesh(new THREE.SphereGeometry(0.09, 8, 6), new THREE.MeshBasicMaterial({ color: '#ffb030' })); f.scale.y = 1.6; f.position.set(x, 3.1, z); r.add(f); candles.push(f); }
  const cl2 = new THREE.PointLight('#ffb050', 3, 6, 1.5); cl2.position.set(0, 3.4, -4); r.add(cl2); candles.light = cl2;
  ['#ff5a7a', '#ffd23f', '#3fa9f5', '#7ed957', '#b06bff', '#ff8f3f', '#3fe0d0', '#ff5a7a'].forEach((c, i) => { const b = new THREE.Mesh(new THREE.SphereGeometry(0.6, 14, 10), mat(c, { roughness: 0.3 })); b.scale.y = 1.2;
    const x = -7 + i * 2 - (i > 3 ? 0 : 0), y = 5.2 + (i % 3) * 0.5; b.position.set(x, y, -9.2 + (i % 2) * 0.5); r.add(b); roomBalloons.push(b); });
}
// PANADERÍA (x=-420)
const RK = -420;
{ const r = room(RK, '#f7d9b0', '#b08050'); const s = signMesh('PANADERÍA', '#ffffff', '#c0703a', 6, 1.3); s.position.set(0, 6.0, -9.75); r.add(s);
  const ov = bx(5, 5, 2.5, mat('#b5523a')); ov.position.set(2, 2.5, -8.6); r.add(ov);
  const mouth = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.3), new THREE.MeshBasicMaterial({ color: '#ff8a2a' })); mouth.position.set(2, 3.6, -7.33); r.add(mouth);
  const ol = new THREE.PointLight('#ff8a3a', 6, 8, 1.5); ol.position.set(2, 3.6, -6.5); r.add(ol);
  const ct = bx(4, 1.6, 1.4, mat('#d9a35a')); ct.position.set(-4, 0.8, -6); r.add(ct);
  for (let i = 0; i < 4; i++) { const br = new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.9, 4, 8), mat('#d99a4a')); br.rotation.z = Math.PI / 2; br.position.set(-5.2 + i * 0.8, 1.8, -6); r.add(br); } }
// tarta en trozo
const slice = new THREE.Group(); { const p = cyl(0.55, 0.45, 0.06, mat('#ffffff'), 18); slice.add(p); const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(0.6, -0.25); sh.lineTo(0.6, 0.25); sh.lineTo(0, 0);
  const sg = new THREE.ExtrudeGeometry(sh, { depth: 0.4, bevelEnabled: false }); const sm = new THREE.Mesh(sg, mat('#ffffff')); sm.rotation.x = -Math.PI / 2; sm.position.set(-0.3, 0.03, 0); slice.add(sm);
  const tp = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.08, bevelEnabled: false }), mat('#ff6fa5')); tp.rotation.x = -Math.PI / 2; tp.position.set(-0.3, 0.43, 0); slice.add(tp);
  const cd = cyl(0.04, 0.04, 0.35, mat('#3fa9f5'), 6); cd.position.set(0.0, 0.68, 0); slice.add(cd); const fl = new THREE.Mesh(new THREE.SphereGeometry(0.08, 8, 6), new THREE.MeshBasicMaterial({ color: '#ffb030' })); fl.scale.y = 1.6; fl.position.set(0, 0.92, 0); slice.add(fl); }
slice.visible = false; scene.add(slice);
// destello de cambio de cuerpo: cubitos que salen
const puff = new THREE.Group(); scene.add(puff);
for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.28, 0.28), new THREE.MeshBasicMaterial({ color: ['#ffffff', '#ffe066', '#b9f3ff', '#ff9ad5'][i % 4], transparent: true }));
  const a = rnd() * Math.PI * 2, e = (rnd() - 0.3) * 1.4; m.userData = { d: V0(Math.cos(a) * Math.cos(e), Math.sin(e) + 0.3, Math.sin(a) * Math.cos(e)), s: 1.5 + rnd() * 2 }; puff.add(m); }
function V0(x, y, z) { return new THREE.Vector3(x, y, z); }
const puffL = new THREE.PointLight('#fff2b0', 0, 10, 1.5); puff.add(puffL);

// ---------- personajes ----------
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const bruno = makeChar({ shirt: '#2b2b2b', pants: '#1f2f4f', hair: 'short', hairColor: '#c0392b', skin: '#f2c49b', scale: 0.8 });
const bruno2 = makeChar({ shirt: '#2b2b2b', pants: '#1f2f4f', hair: 'short', hairColor: '#c0392b', skin: '#f2c49b', scale: 0.8 });
const mom = makeChar({ shirt: '#ff6fa5', pants: '#4a4a8a', hair: 'long', hairColor: '#6b3f22', lashes: true, scale: 0.8 });
const stache = makeChar({ shirt: '#ff6fa5', pants: '#4a4a8a', hair: 'short', hairColor: '#6b3f22', mustache: true, scale: 0.84 });
const baker = makeChar({ shirt: '#ffffff', coat: '#ffffff', pants: '#5a5a6a', hair: 'short', hairColor: '#6b3f22', mustache: true, scale: 0.82 });
const babyB = makeChar({ shirt: '#ffffff', pants: '#5a5a6a', hair: 'short', hairColor: '#e0b070', scale: 0.34 });
const mayor = makeChar({ shirt: '#ffffff', coat: '#5a2d82', pants: '#3a1f5a', hair: 'tophat', mustache: true, sash: true, scale: 0.8 });
const pura = makeChar({ shirt: '#9b6bd1', pants: '#6b4fa0', hair: 'bun', hairColor: '#dcdcdc', old: true, lashes: true, sash: true, scale: 0.72 });
const crowd = [];
const shirts = ['#e74c3c', '#3498db', '#2ecc71', '#9b59b6', '#f1c40f', '#1abc9c', '#e67e22', '#34495e', '#ff7eb6', '#8bc34a', '#00bcd4', '#795548', '#ff5252', '#7c4dff', '#cddc39', '#607d8b'];
const hairs = ['#2b1a10', '#6b3f22', '#d9a441', '#111', '#a0522d', '#c0392b', '#888'];
for (let i = 0; i < 16; i++) crowd.push(makeChar({ shirt: shirts[i], pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i % 4], hair: i % 3 === 0 ? 'long' : (i % 5 === 1 ? 'cap' : 'short'), hairColor: hairs[i % 7], capColor: shirts[(i + 5) % 16], lashes: i % 3 === 0, mustache: i % 4 === 2, scale: 0.68 + rnd() * 0.12 }));
// gorros de chef y de fiesta
function chefHat(ch) { const g = new THREE.Group(); const b = cyl(0.62, 0.62, 0.9, mat('#ffffff'), 16); b.position.y = 1.85; g.add(b); const t = new THREE.Mesh(new THREE.SphereGeometry(0.8, 14, 10), mat('#ffffff')); t.scale.y = 0.55; t.position.y = 2.35; g.add(t); ch.headG.add(g); return g; }
chefHat(baker); chefHat(babyB);
function partyHat(ch, c) { const h = new THREE.Mesh(new THREE.ConeGeometry(0.45, 1.2, 14), mat(c)); h.position.set(0.15, 2.05, 0); h.rotation.z = -0.15; ch.headG.add(h); h.visible = false; return h; }
const hatK = partyHat(kid, '#3fa9f5'), hatB = partyHat(bruno, '#ff5a7a'), hatM = partyHat(mom, '#ffd23f');
const lipstick = cyl(0.12, 0.12, 0.55, mat('#e0303a'), 10); lipstick.position.set(0, -0.15, 0.25); stache.handR.add(lipstick);
// etiquetas sobre la cabeza (quién va dentro)
function tag(txt, bg) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: signTex(txt, bg, '#ffffff', 320, 110), depthTest: false })); s.scale.set(1.5, 0.52, 1); s.renderOrder = 10; s.visible = false; scene.add(s); return s; }
const tagYo = tag('YO', '#21a0e8'), tagBr = tag('BRUNO', '#e8303a');
function tagOn(tg, ch) { tg.visible = true; const p = ch.g.position; tg.position.set(p.x, p.y + 4.75 * ch.g.scale.y + 0.9, p.z); }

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
function crowdPlaza(t, face, ps, n = 12) {
  for (let i = 0; i < n; i++) { const c = crowd[i]; const a = (i / 11) * Math.PI * 0.8 + 0.1 * Math.PI; const r = 7 + (i % 3) * 2.2;
    const x = 80 + Math.cos(a) * r * (i % 2 ? 1 : -1) * 0.95, z = -6 + Math.sin(a) * r * 0.5;
    put(c, x, 0.3, z, facing(x, z, 80, -22) + (i % 3 - 1) * 0.1, typeof ps === 'function' ? ps(i) : ps, typeof face === 'function' ? face(i) : face, t + i * 0.37); }
}
function walkers(t, n = 6, x0 = 0) { for (let i = 0; i < n; i++) { const c = crowd[i + 6]; const dir = i % 2 ? 1 : -1; const x = x0 - 14 + i * 5 + t * 2.2 * dir; const z = dir > 0 ? 5.5 : -5.5;
  put(c, x, 0.3, z, dir * Math.PI / 2, 'walk', 'happy', t + i); } }
// cámara frente a una cara
function faceCam(lt, d, ch, x, y, z, ry, d0, d1, side = 0, fov = 45, dy = 0) {
  const hy = y + 4.75 * ch.g.scale.y + dy; const dx = Math.sin(ry), dz = Math.cos(ry); const sx = Math.cos(ry), sz = -Math.sin(ry);
  cam(lt, d, V(x + dx * d0 + sx * side, hy + 0.1, z + dz * d0 + sz * side), V(x + dx * d1 + sx * side, hy, z + dz * d1 + sz * side), V(x, hy - 0.15, z), V(x, hy - 0.15, z), fov);
}
// cambio de cuerpo: antes de tp sale A, después B, con destello de cubitos
function swap(t, tp, A, B, x, y, z, ry, psA, fA, psB, fB) {
  const ch = t < tp ? A : B; put(ch, x, y, z, ry, t < tp ? psA : psB, t < tp ? fA : fB, t);
  fx.pop = tp; if (t >= tp - 0.05) { const k = clamp((t - tp + 0.05) / 0.6); puff.visible = true; puff.position.set(x, y + 1.8 * ch.g.scale.y * 1.3, z); puffL.intensity = 25 * (1 - k);
    puff.children.forEach(m => { if (!m.userData.d) return; const s = m.userData.s * Ez.out(k) * 1.6 * (ch.g.scale.y + 0.3); m.position.copy(m.userData.d).multiplyScalar(s); m.material.opacity = 1 - k; m.scale.setScalar(1 - k * 0.6); });
    if (k < 1 && t - tp < 0.2) ch.g.scale.setScalar(ch.o.scale * (0.6 + 2 * (t - tp))); }
}
const lie = (ch, x, y, z, face, t, ps = 'idle') => { put(ch, x, y, z, 0, ps, face, t); ch.g.rotation.set(-Math.PI / 2, 0, 0); };
const AV = (x, y, z) => V(RA + x, y, z), BV = (x, y, z) => V(RB + x, y, z), CV = (x, y, z) => V(RC + x, y, z), KV = (x, y, z) => V(RK + x, y, z);
const badge = (txt, col, t0) => { fx.badge = { txt, col, t0 }; };
const fill = new THREE.PointLight('#ffffff', 0, 30, 1.2); scene.add(fill);
const nightIn = (c = '#1a2350') => { setSky('night'); winA.concat(winB).forEach(p => p.material.color.set(c)); fill.intensity = 14; };
const dayIn = (sk = 'day') => { setSky(sk); winA.concat(winB).forEach(p => p.material.color.set(sk === 'morning' ? '#ffd9a8' : '#9fd4ff')); };

// ---------- planos ----------
const S = [];
const shot = (s, f) => S.push({ s, f });
const by = () => tower.by;
const MZ = -22.6;
// 0 · pueblo desde el aire
shot(0, (lt, d, t) => { setSky('day'); walkers(t, 6, 0); outBalloons.visible = true;
  cam(lt, d, V(-26, 30, 40), V(-6, 18, 30), V(4, 0, -6), V(10, 2, -8), 52); badge('TU CUMPLEAÑOS', '#ffd23f', WT(0, 'cumple')); fx.ding = WT(0, 'cumple'); });
// 1 · te despiertas en otro cuerpo
shot(WT(0, 'te'), (lt, d, t) => { setSky('day'); const tp = WT(0, 'cuerpo');
  swap(t, tp, crowd[1], crowd[2], -12, 0.3, -6.2, 0.15, 'idle', 'happy', 'shrug', 'shock');
  cam(lt, d, V(-12.6, 3.6, 0.5), V(-12.3, 3.4, -0.6), V(-12, 2.4, -6.2), V(-12, 2.5, -6.2), 50); badge('OTRO CUERPO', '#ffd23f', tp); });
// 2 · al azar, sin avisar (tres cambios seguidos)
shot(LS(1), (lt, d, t) => { setSky('day'); const t1 = WT(1, 'azar'), t2 = WT(1, 'sin'), t3 = WT(1, 'avisar') + 0.15;
  const seq = [crowd[3], crowd[4], crowd[5], crowd[0]]; const i = t < t1 ? 0 : t < t2 ? 1 : t < t3 ? 2 : 3; const tp = [t1, t1, t2, t3][i];
  swap(t, tp, seq[Math.max(0, i - 1)], seq[i], 36, 0.3, -6.2, -0.1, 'idle', 'shock', i % 2 ? 'scared' : 'shrug', 'shock');
  cam(lt, d, V(35, 3.4, 1.8), V(36.4, 3.4, 0.8), V(36, 2.6, -6.2), V(36, 2.7, -6.2), 50); });
// 3 · mi madre cumplió cuarenta
shot(LS(2), (lt, d, t) => { setSky('day'); outBalloons.visible = true; hatM.visible = true;
  put(mom, 12, 0.3, -6.4, 0.1, 'wave', 'happy', t); badge('40', '#ff6fa5', WT(2, 'cuarenta'));
  cam(lt, d, V(14.5, 4.5, 3), V(13.2, 3.6, 0.8), V(12, 3, -8), V(12, 2.8, -7), 52); });
// 4 · y se despertó con bigote
shot(WT(2, 'y') - 0.1, (lt, d, t) => { setSky('day'); const tp = WT(2, 'bigote');
  swap(t, tp, mom, stache, 12, 0.3, -6.4, 0.1, 'idle', 'smile', 'shrug', 'shock'); lipstick.visible = false; hatM.visible = t < tp;
  faceCam(lt, d, t < tp ? mom : stache, 12, 0.3, -6.4, 0.1, 4.4, 3.6, 0.2, 48, 0); fx.boom = tp; });
// 5 · ¿alguien ha visto mi pintalabios?
shot(LS(3) - 0.05, (lt, d, t) => { setSky('day'); lipstick.visible = true;
  put(stache, 12, 0.3, -6.4, 0.3, 'hold', 'sad', t); stache.armL.rotation.x = 0; stache.headG.rotation.z = Math.sin(t * 4) * 0.08;
  cam(lt, d, V(14.8, 4.2, -0.6), V(14.2, 4.0, -1.6), V(12.1, 3.4, -6.2), V(12.1, 3.5, -6.2), 46); });
// 6 · el panadero se despertó siendo un bebé
shot(LS(4), (lt, d, t) => { dayIn(); const tp = WT(4, 'bebe');
  swap(t, tp, baker, babyB, RK - 1, 0.05, -4.5, 0.25, 'hips', 'happy', 'idle', 'shock');
  cam(lt, d, KV(-2, 4.2, 4.5), KV(-1.4, 3.0, 2.6), KV(-0.6, 2.4, -6), KV(-0.8, 1.2, -5), 52); badge('EL PANADERO', '#ffffff', LS(4)); });
// 7 · no llegaba al horno
shot(WT(4, 'y') - 0.1, (lt, d, t) => { dayIn(); const j = Math.abs(Math.sin(t * 6)); 
  put(babyB, RK + 2, 0.05 + j * 0.9, -6.6, Math.PI + 0.001, 'jump', 'determined', t, j); babyB.armR.rotation.z = 2.9; babyB.armL.rotation.z = -2.9;
  cam(lt, d, KV(5.5, 3.0, 0.5), KV(5, 2.8, -0.4), KV(2, 2.4, -7.0), KV(2, 2.6, -7.2), 50); });
// 8 · el alcalde despertó en el cuerpo de la abuela Pura
shot(LS(5), (lt, d, t) => { setSky('day'); const tp = WT(5, 'abuela');
  swap(t, tp, mayor, pura, 80, by(), MZ, 0, 'chest', 'smug', 'wave', 'shock');
  cam(lt, d, V(77.8, by() + 3.4, MZ + 6.2), V(78.4, by() + 3.1, MZ + 4.8), V(80, by() + 2.4, MZ), V(80, by() + 2.5, MZ), 50); badge('LA ABUELA PURA', '#ffd23f', WT(5, 'pura')); });
// 9 · gobernó mejor que nunca
shot(WT(5, 'gobern') - 0.1, (lt, d, t) => { setSky('day'); put(pura, 80, by(), MZ, 0, 'wave2', 'happy', t);
  crowdPlaza(t, 'happy', 'cheer'); props.confetti.visible = true; props.confetti.children.forEach(m => { const u = m.userData; m.position.set(72 + u.x * 16, 0.3 + (14 - ((t * u.sp * 3 + u.ph * 3) % 14)), -12 + u.z * 10); m.rotation.set(t * 4 * u.sp + u.ph, t * 3 + u.ph, 0); });
  cam(lt, d, V(92, 4, 10), V(90, 6, 8), V(80, 8, -16), V(80, 13, -20), 55); badge('MEJOR QUE NUNCA', '#7ed957', WT(5, 'mejor')); fx.ding = WT(5, 'mejor'); });
// 10 · al día siguiente, todo vuelve a su sitio
shot(LS(6), (lt, d, t) => { setSky('morning'); const tp = WT(6, 'vuelve');
  swap(t, tp, stache, mom, 12, 0.3, -6.4, 0.1, 'shrug', 'meh', 'cheer', 'happy'); lipstick.visible = false;
  cam(lt, d, V(10.5, 3.6, 1.5), V(11.2, 3.3, 0.2), V(12, 2.6, -6.4), V(12, 2.7, -6.4), 50); badge('24 HORAS', '#ffffff', LS(6) + 0.1); });
// 11 · hoy cumplo once años
shot(LS(7), (lt, d, t) => { dayIn('morning'); hatK.visible = true;
  put(kid, RA + 0.8, 0.05, -5.5, 0, 'cheer', 'happy', t); fx.pop = WT(7, 'once');
  cam(lt, d, AV(1.5, 3.6, 4), AV(1.0, 3.0, 1.6), AV(0.2, 3.2, -9), AV(0.4, 2.6, -7), 52); badge('11 AÑOS', '#ffd23f', WT(7, 'once')); });
// 12 · una semana sin dormir
shot(WT(7, 'y') - 0.1, (lt, d, t) => { nightIn(); lie(kid, RA - 3, 1.45, -4.2, 'scared', t);
  kid.headG.rotation.y = Math.sin(t * 2) * 0.3;
  cam(lt, d, AV(-1.0, 5.4, -1.4), AV(-1.6, 4.6, -2.6), AV(-3, 1.4, -6.6), AV(-3, 1.4, -6.6), 50); badge('7 NOCHES SIN DORMIR', '#b9d0ff', WT(7, 'semana')); });
// 13 · porque Bruno, el matón del cole
shot(LS(8), (lt, d, t) => { setSky('day'); put(bruno, -24, 0.3, -6, 0.2, 'hips', 'angry', t);
  [0, 1, 2].forEach(i => put(crowd[8 + i], -28.5 + i * 1.4 + (i > 0 ? 6.0 : 0), 0.3, -5.2 + i * 0.3, facing(-28 + i * 7, -5, -24, -6), 'scared', 'scared', t + i));
  cam(lt, d, V(-22, 1.6, 2.5), V(-22.6, 1.8, 1.2), V(-24, 4.0, -6), V(-24, 4.2, -6), 50); badge('BRUNO, EL MATÓN', '#e8303a', WT(8, 'maton')); fx.boom = WT(8, 'maton'); });
// 14 · también cumple hoy
shot(WT(8, 'tambien') - 0.1, (lt, d, t) => { setSky('day'); hatB.visible = true; put(bruno, -24, 0.3, -6, 0.2, 'chest', 'smug', t);
  faceCam(lt, d, bruno, -24, 0.3, -6, 0.2, 4.8, 3.8, -0.3, 48, 0); badge('¡TAMBIÉN CUMPLE HOY!', '#ffd23f', WT(8, 'cumple')); fx.pop = WT(8, 'cumple'); });
// 15 · como me toque tu cuerpo de enano
shot(LS(9) - 0.05, (lt, d, t) => { setSky('day'); put(bruno, -23, 0.3, -6.2, -1.25, 'point', 'angry', t); put(kid, -25.0, 0.3, -5.8, 1.3, 'scared', 'scared', t);
  cam(lt, d, V(-24.2, 3.4, 2.4), V(-24.0, 3.2, 1.6), V(-24.0, 2.6, -6), V(-24.0, 2.7, -6), 50); });
// 16 · te enteras
shot(WT(9, 'te') - 0.05, (lt, d, t) => { setSky('day'); const ry = -1.25; put(bruno, -23, 0.3, -6.2, ry, 'hips', 'angry', t); shake = 0.05;
  faceCam(lt, d, bruno, -23, 0.3, -6.2, ry, 4.0, 3.2, 0, 46, 0); fx.boom = WT(9, 'enteras'); });
// 17 · a las doce en punto
shot(LS(10), (lt, d, t) => { nightIn(); lie(kid, RA - 3, 1.45, -4.2, 'scared', t); fx.clock = '00:00';
  cam(lt, d, AV(2.6, 4.6, 1.8), AV(1.6, 4.2, 0.6), AV(-3, 1.6, -6), AV(-3, 1.5, -6), 50); fx.ding = WT(10, 'doce'); });
// 18 · un destello
shot(WT(10, 'un') - 0.05, (lt, d, t) => { nightIn(); const tp = WT(10, 'destello'); lie(kid, RA - 3, 1.45, -4.2, 'shock', t);
  fx.flash = t < tp ? 0 : Math.max(0, 1 - (t - tp) * 1.6); fx.boom = tp; shake = t > tp ? 0.12 : 0; fill.intensity = t > tp ? 60 : 14;
  cam(lt, d, AV(-1.2, 5.6, -1.6), AV(-1.6, 5.0, -2.4), AV(-3, 1.4, -6.6), AV(-3, 1.4, -6.6), 50); });
// 19 · me miro al espejo (por detrás)
const BXP = RB + 4, BZ = -2.4;
const mirrorSet = (t, face) => { put(bruno, BXP, 0.05, BZ, Math.PI, 'idle', face, t); put(bruno2, BXP, 0.05, -7.6, 0, 'idle', face, t); };
shot(LS(11), (lt, d, t) => { dayIn('morning'); mirrorSet(t, 'meh'); tagOn(tagYo, bruno);
  cam(lt, d, BV(6.6, 5.2, 3.6), BV(6.0, 4.8, 2.2), BV(4, 3.4, -7), BV(4, 3.6, -7), 50); });
// 20 · y tengo la cara de Bruno
shot(WT(11, 'y') - 0.05, (lt, d, t) => { dayIn('morning'); const tp = WT(11, 'cara'); mirrorSet(t, t < tp ? 'meh' : 'shock'); bruno.g.visible = false;
  cam(lt, d, BV(4, 4.0, -2.0), BV(4, 3.9, -3.4), BV(4, 3.8, -7.6), BV(4, 3.8, -7.6), 48); fx.boom = tp; badge('¡SOY BRUNO!', '#e8303a', tp); });
// 21 · y Bruno, en mi cuerpo, se ha despertado en mi cama
shot(LS(12), (lt, d, t) => { dayIn('morning'); const ks = Ez.out(clamp((t - WT(12, 'despertado')) / 0.5));
  put(kid, RA - 3, 1.15, -4.2, 0, 'idle', 'smug', t); kid.g.rotation.set(-Math.PI / 2 * (1 - ks), 0, 0); tagOn(tagBr, kid); if (ks < 0.9) tagBr.visible = false;
  cam(lt, d, AV(1.4, 4.0, 3.2), AV(0.6, 3.8, 2.0), AV(-3, 2.4, -5.5), AV(-3, 2.8, -4.8), 50); });
// 22 · pensé: me va a arruinar la vida
shot(LS(13), (lt, d, t) => { dayIn('morning'); const ry = 0.35; put(bruno, BXP - 2, 0.05, BZ + 0.5, ry, 'scared', 'scared', t);
  faceCam(lt, d, bruno, BXP - 2, 0.05, BZ + 0.5, ry, 5.0, 4.2, 0, 46, 0); badge('ME VA A ARRUINAR LA VIDA', '#ffffff', WT(13, 'arruinar')); });
// 23 · en casa de Bruno no había globos
shot(LS(14), (lt, d, t) => { setSky('evening'); outBalloons.visible = false;
  cam(lt, d, V(27, 2.5, 7), V(25.5, 3.0, 4), V(24, 5, -13), V(24, 4.5, -13), 52); badge('0 GLOBOS', '#b9b2a2', WT(14, 'globos')); fx.pop = WT(14, 'globos'); });
// 24 · ni tarta
shot(WT(14, 'ni') - 0.05, (lt, d, t) => { setSky('evening');
  cam(lt, d, BV(1.6, 3.4, -0.6), BV(1.0, 3.0, -1.0), BV(-0.5, 1.7, -3.2), BV(-0.5, 1.7, -3.2), 46); badge('0 TARTA', '#b9b2a2', WT(14, 'tarta')); fx.pop = WT(14, 'tarta'); });
// 25 · nadie se acordaba
shot(WT(14, 'nadie') - 0.05, (lt, d, t) => { setSky('evening'); put(bruno, BXP - 5, 0.05, -2.8, 0.3, 'idle', 'sad', t); tagOn(tagYo, bruno);
  cam(lt, d, BV(3.2, 5.6, 6.6), BV(2.0, 5.0, 5.0), BV(-1, 2.2, -4), BV(-1, 2.4, -4), 52); });
// 26 · me pasé el día solo, en su cuarto
shot(LS(15), (lt, d, t) => { const k = clamp(lt / d); if (k < 0.5) setSky('evening'); else nightIn('#1a2350');
  put(bruno, RB - 4, 0.95, -5.0, 0, 'idle', 'sad', t); bruno.legL.rotation.x = bruno.legR.rotation.x = -1.4; bruno.g.position.y = 0.95 + 0.3; bruno.headG.rotation.x = 0.3; tagOn(tagYo, bruno);
  cam(lt, d, BV(-3.2, 3.8, 0.2), BV(-2.2, 5.0, 3.2), BV(-4, 2.4, -5), BV(-4, 2.4, -5), 50); });
// 27 · mientras, en mi casa, Bruno soplaba mis velas
const cake = CV(0, 2.6, -4);
shot(LS(16), (lt, d, t) => { setSky('evening'); const tb = WT(16, 'velas'); hatK.visible = true;
  put(kid, RC, 0.05, -1.7, Math.PI, 'idle', t < tb - 0.3 ? 'smile' : 'shout', t); tagOn(tagBr, kid);
  candles.forEach(f => { f.scale.setScalar(t < tb ? 1 : Math.max(0.01, 1 - (t - tb) * 3)); f.scale.y *= 1.6; }); candles.light.intensity = t < tb ? 3 : 0;
  [0, 1, 2].forEach(i => put(crowd[12 + i], RC - 3.5 + i * 3.5 + (i === 1 ? 0 : 0), 0.05, -6.6 - (i === 1 ? 0.3 : 0), 0, 'cheer', 'happy', t + i));
  crowd[13].g.visible = false;
  cam(lt, d, CV(2.4, 3.8, 3.6), CV(1.6, 3.4, 2.4), CV(0, 2.6, -3.6), CV(0, 2.6, -3.6), 50); fx.pop = tb; });
// 28 · y mi madre le abrazaba
shot(WT(16, 'y') - 0.05, (lt, d, t) => { setSky('evening'); hatK.visible = true; candles.forEach(f => f.visible = false); candles.light.intensity = 0;
  put(kid, RC + 0.5, 0.05, -0.6, 0.9, 'idle', 'sad', t); put(mom, RC + 2.0, 0.05, -0.4, -1.5, 'hold', 'smile', t); tagOn(tagBr, kid);
  if (t > WT(16, 'abrazaba')) kid.setFace('smile');
  cam(lt, d, CV(-1.6, 3.6, 6.4), CV(-1.0, 3.4, 5.6), CV(1.2, 2.4, -0.5), CV(1.2, 2.5, -0.5), 50); });
// 29 · ¡feliz cumpleaños, cariño!
shot(LS(17) - 0.05, (lt, d, t) => { setSky('evening'); hatM.visible = true; const ry = -0.6; put(mom, RC + 2.0, 0.05, -0.4, ry, 'wave2', 'happy', t);
  faceCam(lt, d, mom, RC + 2.0, 0.05, -0.4, ry, 4.0, 3.3, 0, 46, 0); fx.ding = LS(17) + 0.2; });
// 30 · al día siguiente volví a mi cuerpo
shot(LS(18), (lt, d, t) => { dayIn('morning'); const tp = WT(18, 'cuerpo');
  if (t < tp) { put(bruno, RB - 4, 1.45, -4.2, 0, 'idle', 'sad', t); bruno.g.rotation.set(-Math.PI / 2, 0, 0); tagOn(tagYo, bruno);
    cam(lt, d, BV(-2.0, 5.2, -1.6), BV(-2.4, 5.0, -2.0), BV(-4, 1.4, -6.4), BV(-4, 1.4, -6.4), 50); }
  else { swap(t, tp - 0.01, kid, kid, RA - 3, 1.45, -4.2, 0, 'idle', 'happy', 'idle', 'happy'); kid.g.rotation.set(-Math.PI / 2, 0, 0); 
    cam(lt, d, AV(-1.0, 5.4, -1.4), AV(-1.4, 5.0, -2.2), AV(-3, 1.4, -6.6), AV(-3, 1.4, -6.6), 50); }
  badge('VUELVO A SER YO', '#21d4ff', tp); });
// 31 · y llamaron a la puerta
shot(WT(18, 'y') - 0.05, (lt, d, t) => { setSky('morning'); outBalloons.visible = true; put(bruno, 12, 0.3, -6.8, Math.PI, 'pointFwd', 'meh', t);
  const k1 = WT(18, 'puerta'); bruno.armR.rotation.x = -1.5 + (t > k1 && t < k1 + 0.6 ? Math.abs(Math.sin((t - k1) * 16)) * 0.4 : 0);
  cam(lt, d, V(17, 4.6, 1.5), V(16, 4.3, 0.5), V(12, 3, -9), V(12, 3, -9), 50); fx.pop = k1; fx.ding = k1 + 0.25; });
// 32 · era Bruno, con un trozo de tarta
shot(LS(19), (lt, d, t) => { setSky('morning'); outBalloons.visible = true; put(bruno, 12.9, 0.3, -6.3, -0.55, 'hold', 'meh', t); put(kid, 11.2, 0.3, -7.6, 0.5, 'idle', t < WT(19, 'con') ? 'shock' : 'innocent', t);
  slice.visible = true; bruno.handR.add(slice); slice.position.set(0, -0.1, 0.9); slice.rotation.set(1.2, 0, 0); slice.scale.setScalar(1.25);
  cam(lt, d, V(9.6, 3.8, 0.8), V(10.2, 3.6, -0.2), V(12.1, 2.8, -7.0), V(12.1, 2.8, -7.0), 50); });
// 33 · trozo de tarta (detalle)
shot(WT(19, 'trozo') - 0.1, (lt, d, t) => { setSky('morning'); put(bruno, 12.9, 0.3, -6.3, -0.55, 'hold', 'meh', t);
  slice.visible = true; bruno.handR.add(slice); slice.position.set(0, -0.1, 0.9); slice.rotation.set(1.2, 0, 0); slice.scale.setScalar(1.25);
  const sp = new THREE.Vector3(); slice.getWorldPosition(sp);
  cam(lt, d, V(sp.x - 1.4, sp.y + 1.0, sp.z + 2.0), V(sp.x - 1.0, sp.y + 0.8, sp.z + 1.4), sp, sp, 46); fx.pop = WT(19, 'tarta'); });
// 34 · es tuyo. feliz cumpleaños
shot(LS(20) - 0.05, (lt, d, t) => { setSky('morning'); const ry = -0.55; put(bruno, 12.9, 0.3, -6.3, ry, 'hold', t < WT(20, 'feliz') ? 'meh' : 'smile', t);
  slice.visible = true; bruno.handR.add(slice); slice.position.set(0, -0.1, 0.9); slice.rotation.set(1.2, 0, 0); slice.scale.setScalar(1.25);
  faceCam(lt, d, bruno, 12.9, 0.3, -6.3, ry, 4.4, 3.6, 0, 46, 0); });
// 35 · desde ese día, Bruno celebra su cumpleaños en mi casa
shot(LS(21), (lt, d, t) => { setSky('evening'); hatK.visible = hatB.visible = hatM.visible = true; candles.light.intensity = 3;
  put(kid, RC - 1.1, 0.05, -1.6, Math.PI + 0.25, 'cheer', 'happy', t); put(bruno, RC + 1.3, 0.05, -1.6, Math.PI - 0.25, 'cheer', 'happy', t + 0.4);
  put(mom, RC + 3.6, 0.05, -2.6, -2.0, 'wave2', 'happy', t);
  props.confetti.visible = true; props.confetti.children.forEach(m => { const u = m.userData; m.position.set(RC - 6 + u.x * 12, 0.3 + (8 - ((t * u.sp * 2 + u.ph * 3) % 8)), -6 + u.z * 6); m.rotation.set(t * 4 * u.sp + u.ph, t * 3 + u.ph, 0); });
  cam(lt, d, CV(0.2, 4.8, 9.0), CV(0.2, 4.0, 7.0), CV(0, 2.4, -3), CV(0, 2.5, -3), 52); fx.ding = WT(21, 'mi'); });
// 36 · dale like y suscríbete
shot(LS(22), (lt, d, t) => { setSky('evening'); hatK.visible = hatB.visible = true; candles.light.intensity = 3;
  put(kid, RC - 0.9, 0.05, 0.4, -0.15, 'wave', 'happy', t); put(bruno, RC + 1.1, 0.05, 0.2, 0.15, 'wave', 'smile', t + 0.5);
  cam(lt, d, CV(0.1, 3.4, 7.4), CV(0.1, 3.2, 6.4), CV(0.1, 2.5, 0.3), CV(0.1, 2.5, 0.3), 50); fx.sub = WT(22, 'suscribete'); });
// 37 · y felicita al que nadie felicita
shot(WT(22, 'y') - 0.05, (lt, d, t) => { setSky('evening'); hatB.visible = true; const ry = 0.1; put(bruno, RC + 1.1, 0.05, 0.2, ry, 'idle', t < WT(22, 'nadie') ? 'smile' : 'happy', t);
  faceCam(lt, d, bruno, RC + 1.1, 0.05, 0.2, ry, 4.4, 3.4, 0, 46, 0); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);

// ---------- subtítulos ----------
const KEY = new Set(['pueblo', 'cumpleanos', 'cuerpo', 'azar', 'avisar', 'madre', 'cuarenta', 'bigote', 'pintalabios', 'panadero', 'bebe', 'horno', 'alcalde', 'abuela', 'pura', 'nunca', 'sitio', 'once', 'semana', 'dormir', 'bruno', 'maton', 'hoy', 'enano', 'enteras', 'doce', 'destello', 'espejo', 'cara', 'cama', 'vida', 'globos', 'tarta', 'nadie', 'solo', 'velas', 'abrazaba', 'carino', 'puerta', 'tuyo', 'casa', 'like', 'suscribete', 'felicita']);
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
  if (fx.clock) { ctx.save(); ctx.translate(W / 2, H * 0.28); const bl = Math.floor(t * 2) % 2 ? 1 : 0.85; ctx.fillStyle = 'rgba(10,10,20,0.85)'; rrect(-W * 0.26, -W * 0.1, W * 0.52, W * 0.2, W * 0.04); ctx.fill();
    ctx.globalAlpha = bl; drawText(fx.clock, 0, 6, W * 0.14, '#ff4040', '#300', 0.06); ctx.restore(); }
  if (fx.badge && t >= fx.badge.t0 - 0.05) { const b = fx.badge; const k = Ez.back(clamp((t - b.t0 + 0.05) / 0.3));
    ctx.save(); ctx.translate(W / 2, H * 0.16); ctx.scale(k, k); ctx.font = `900 ${W * 0.072}px Montserrat`;
    const tw = ctx.measureText(b.txt).width + W * 0.1; const fit = Math.min(1, W * 0.94 / tw); ctx.scale(fit, fit);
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
const allTags = [tagYo, tagBr];
function reset() {
  chars.forEach(c => { c.g.visible = false; c.g.scale.setScalar(c.o.scale || 0.75); c.body.rotation.set(0, 0, 0); c.body.position.set(0, 0, 0); c.headG.rotation.set(0, 0, 0); });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon', 'tinySign', 'tooth']) if (props[k]) props[k].visible = false;
  allTags.forEach(s => s.visible = false); [hatK, hatB, hatM].forEach(h => h.visible = false); lipstick.visible = true; slice.visible = false;
  candles.forEach(f => { f.visible = true; f.scale.set(1, 1.6, 1); }); candles.light.intensity = 3; puff.visible = false; puffL.intensity = 0; outBalloons.visible = true;
  fill.intensity = 0; winA.concat(winB).forEach(p => p.material.color.set('#9fd4ff'));
  tower.set(0); shake = 0; fx = {}; camera.far = 30000;
}
window.renderAt = (t, q = 0.9) => {
  reset(); const s = S.find(s => t >= s.s && t < s.e) || S[S.length - 1];
  s.f(t - s.s, s.e - s.s, t); fill.position.copy(camera.position);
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
