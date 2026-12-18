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
const north = [[-48, 2, '#f4d58d'], [-36, 2, '#a8d8ea'], [-24, 2, '#e8f4f8'], [-12, 2, '#c7e9b0'], [0, 2, '#f7a1c4'], [12, 2, '#9ec5ff'], [24, 2, '#ffe07a'], [36, 3, '#ffb3a7'], [48, 2, '#d3b8ff'], [-60, 3, '#ffd1a1']];
const roofs = ['#c94b4b', '#3d6fb6', '#2f8a5a', '#8a4fb3', '#d9822b'];
for (const [x, f, c] of north) HN[x] = makeHouse({ x, z: -13, floors: f, wall: c, fh, w: 8, d: 7, roof: roofs[Math.abs(x / 12) % 5 | 0] });
const south = [[-54, 3], [-42, 3], [-30, 3], [-18, 2], [-6, 3], [6, 3], [18, 4], [30, 3], [42, 2], [54, 3]];
const scol = ['#ffcf9e', '#b5e3d8', '#f6b8c8', '#d8e2a5', '#c6c1ff', '#ffe39a', '#a9d4ff', '#f7c0a0', '#cfe8b0', '#e7c6ff'];
south.forEach(([x, f], i) => { HS[x] = makeHouse({ x, z: 13, rot: Math.PI, floors: f, wall: scol[i], fh, w: 8, d: 7, roof: roofs[(i + 2) % 5] }); });
buildTown();
props.tooth.visible = false; props.dentSign.visible = false;
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
const bx = (w, h, d, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = true; b.receiveShadow = true; return b; };
const add = (o, x, y, z) => { o.position.set(x, y, z); scene.add(o); return o; };
const cv = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const noShadow = o => o.traverse(m => { if (m.isMesh) m.castShadow = false; });
// luz de relleno desde abajo (para ver el pueblo al revés)
const fill = new THREE.DirectionalLight('#fff2dd', 0); scene.add(fill); scene.add(fill.target);

// ---------- reloj de la torre ----------
const CLX = 80, CLY = 36, CLZ = -24.7;
const clock = new THREE.Group(); clock.position.set(CLX, CLY, CLZ); scene.add(clock);
{ const ft = cv(512, 512, g => { g.fillStyle = '#fff8e6'; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill(); g.lineWidth = 22; g.strokeStyle = '#e0b23a'; g.stroke();
    g.fillStyle = '#2a1a3a'; g.font = '900 64px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2; g.fillText(String(i), 256 + Math.sin(a) * 190, 256 - Math.cos(a) * 190); } });
  const face = new THREE.Mesh(new THREE.CircleGeometry(4.6, 48), new THREE.MeshBasicMaterial({ map: ft })); clock.add(face);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(4.75, 0.35, 8, 48), mat('#e0b23a', { metalness: 0.5, roughness: 0.35 })); clock.add(rim);
  const hm = mat('#1b1b22');
  clock.hh = new THREE.Group(); const h1 = bx(0.42, 2.6, 0.12, hm); h1.position.y = 1.15; clock.hh.add(h1); clock.hh.position.z = 0.12; clock.add(clock.hh);
  clock.mh = new THREE.Group(); const m1 = bx(0.28, 3.8, 0.12, hm); m1.position.y = 1.7; clock.mh.add(m1); clock.mh.position.z = 0.25; clock.add(clock.mh);
  const pin = bx(0.6, 0.6, 0.3, mat('#e0b23a')); pin.position.z = 0.35; clock.add(pin); }
const setClock = (h, m) => { clock.mh.rotation.z = -m / 60 * Math.PI * 2; clock.hh.rotation.z = -((h % 12) + m / 60) / 12 * Math.PI * 2; };
setClock(2, 55);
const clockCam = (lt, d, z0 = 2, z1 = -4) => cam(lt, d, V(CLX + 1.5, CLY - 1.5, CLZ + 37 + z0), V(CLX - 0.5, CLY - 1.2, CLZ + 37 + z1), V(CLX, CLY - 1.9, CLZ), V(CLX, CLY - 2.1, CLZ), 40);

// ---------- plaza: postes, cuerdas, árboles ----------
const PX = 80, PZ = 2;
const POSTS = [[62, 13], [68, 18], [75, 20], [88, 19], [95, 15]];
const postM = mat('#7a5230');
for (const [x, z] of POSTS) { const p = bx(0.45, 1.6, 0.45, postM); add(p, x, 0.8, z); const k = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.13, 6, 12), mat('#e0c08a')); k.rotation.x = Math.PI / 2; add(k, x, 1.45, z); }
// nudo doble grande (primer poste)
const knot2 = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.13, 6, 12), mat('#e0c08a')); knot2.rotation.x = Math.PI / 2; add(knot2, 62, 1.2, 13);
for (const [x, z, s] of [[57, 20, 1.6], [53, 14, 1.9], [104, 20, 1.7]]) { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.4 * s, 0.55 * s, 4 * s, 6), mat('#7a5230')); add(t, x, 2 * s, z); t.castShadow = true;
  const l = new THREE.Mesh(new THREE.IcosahedronGeometry(2.6 * s, 0), mat('#3e9e4a', { flatShading: true })); add(l, x, 5.2 * s, z); l.castShadow = true; }
const ropeM = mat('#e0c08a');
const ROPES = []; for (let i = 0; i < 10; i++) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1, 5), ropeM); r.castShadow = true; scene.add(r); ROPES.push(r); }
const Y1 = new THREE.Vector3(0, 1, 0);
function rope(i, a, b) { const r = ROPES[i]; const d = b.clone().sub(a); r.visible = true; r.position.copy(a).addScaledVector(d, 0.5); r.scale.set(1, d.length(), 1); r.quaternion.setFromUnitVectors(Y1, d.normalize()); }
// carteles SE BUSCA
const posterT = (col, hair) => cv(256, 340, g => { g.fillStyle = '#fffbe8'; g.fillRect(0, 0, 256, 340); g.strokeStyle = '#333'; g.lineWidth = 6; g.strokeRect(3, 3, 250, 334);
  g.fillStyle = '#e8303a'; g.font = '900 44px Montserrat'; g.textAlign = 'center'; g.fillText('SE BUSCA', 128, 56);
  g.fillStyle = '#f6d2a8'; g.fillRect(68, 90, 120, 120); g.fillStyle = hair; g.fillRect(64, 84, 128, 30); g.fillStyle = '#111'; g.fillRect(96, 132, 14, 20); g.fillRect(146, 132, 14, 20);
  g.fillRect(104, 176, 48, 8); g.fillStyle = col; g.fillRect(58, 214, 140, 60); g.fillStyle = '#333'; g.font = '900 30px Montserrat'; g.fillText('¿LO HAS VISTO?', 128, 312); });
const posters = new THREE.Group(); scene.add(posters);
{ const pc = [['#ff5a5a', '#2b1a10'], ['#3ecf6a', '#e0b23a'], ['#4fb3ff', '#111'], ['#ff9f1c', '#6b3f22'], ['#c86ad8', '#111'], ['#ffd23f', '#2b1a10']];
  const spots = [[33.5, 2.6, -9.4], [36.5, 2.8, -9.4], [38.8, 2.4, -9.4], [45.5, 2.6, -9.4], [48.5, 2.9, -9.4], [50.6, 2.5, -9.4], [24, 2.7, -9.4], [26.5, 2.5, -9.4]];
  spots.forEach(([x, y, z], i) => { const [c, h] = pc[i % 6]; const p = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.72), new THREE.MeshStandardMaterial({ map: posterT(c, h) })); p.position.set(x, y, z); p.rotation.z = (i % 3 - 1) * 0.06; posters.add(p); }); }
// zapatillas abandonadas
const shoes = new THREE.Group(); for (const s of [-1, 1]) { const a = bx(0.42, 0.3, 0.8, mat('#3ecf6a')); a.position.set(s * 0.32, 0.25, 0); a.rotation.y = s * 0.2; shoes.add(a); const so = bx(0.46, 0.1, 0.84, mat('#ffffff')); so.position.set(s * 0.32, 0.08, 0); so.rotation.y = s * 0.2; shoes.add(so); }
add(shoes, 68.6, 0.3, 19.2);

// ---------- casa por dentro (techo) ----------
const RX = -300;
const house = new THREE.Group(); house.position.set(RX, 0, 0); scene.add(house);
{ const m = (o, x, y, z) => { o.position.set(x, y, z); o.castShadow = false; o.receiveShadow = true; house.add(o); return o; };
  const w = 16, d = 12, h = 8;
  m(new THREE.Mesh(new THREE.BoxGeometry(w, 0.1, d + 4), mat('#c79a62')), 0, 0, -d / 2 + 2);
  m(new THREE.Mesh(new THREE.BoxGeometry(w, 0.3, d + 4), mat('#f3efe6')), 0, h, -d / 2 + 2);
  m(new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.4), mat('#a8d8ea')), 0, h / 2, -d + 2 - 0.2);
  for (const s of [-1, 1]) m(new THREE.Mesh(new THREE.BoxGeometry(0.4, h, d + 4), mat('#a8d8ea')), s * (w / 2 + 0.2), h / 2, -d / 2 + 2);
  // mesa y sillas atornilladas al techo
  const tb = bx(4, 0.3, 2.4, mat('#d9a35a')); m(tb, 2.5, h - 1.6, -5); for (const [x, z] of [[-1.7, -1], [1.7, -1], [-1.7, 1], [1.7, 1]]) m(bx(0.2, 1.6, 0.2, mat('#8a5a3a')), 2.5 + x, h - 0.8, -5 + z);
  for (const c of ['#ff8a2a', '#4fb3ff']) { const cu = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.2, 0.4, 12), mat(c)); m(cu, 2.5 + (c === '#ff8a2a' ? -0.9 : 0.8), h - 1.95, -5); }
  // lámpara de pie hacia abajo y cuadro al revés
  m(bx(0.15, 2.6, 0.15, mat('#555')), -5, h - 1.3, -7); const sh = new THREE.Mesh(new THREE.ConeGeometry(0.8, 0.9, 12, 1, true), mat('#ffe7a0', { side: THREE.DoubleSide, emissive: '#806a30' })); m(sh, -5, h - 2.8, -7);
  const pic = signMesh('HOGAR', '#ffffff', '#e8303a', 3, 1.2); pic.rotation.z = Math.PI; m(pic, -2, 4.4, -9.7);
  // alfombra en el suelo con zapatillas de casa "olvidadas"
  m(bx(5, 0.05, 3, mat('#e86fa0')), -1, 0.05, -4); }

// ---------- pueblo al revés (en el cielo) ----------
const UY = 245, UX = 70, UZ = 0;
const up = new THREE.Group(); scene.add(up);
{ const slab = new THREE.Mesh(new THREE.BoxGeometry(130, 4, 90), new THREE.MeshStandardMaterial({ color: '#7cc45a', roughness: 0.9, emissive: '#2a4a1e' })); slab.position.set(UX, UY + 2, UZ); slab.receiveShadow = true; up.add(slab);
  const road = new THREE.Mesh(new THREE.BoxGeometry(110, 0.1, 8), mat('#5b5d66', { emissive: '#1a1a20' })); road.position.set(UX, UY - 0.05, UZ); up.add(road);
  // tierra colgante por encima (roca)
  for (let i = 0; i < 18; i++) { const r = new THREE.Mesh(new THREE.DodecahedronGeometry(8 + rnd() * 8, 0), mat('#8a6a4a', { flatShading: true })); r.position.set(UX - 55 + rnd() * 110, UY + 6 + rnd() * 6, UZ - 40 + rnd() * 80); up.add(r); }
  const uc = ['#ffcf9e', '#b5e3d8', '#f6b8c8', '#d8e2a5', '#c6c1ff', '#ffe39a', '#a9d4ff', '#f7c0a0'];
  [[UX - 36, -13], [UX - 22, -13], [UX - 8, -13], [UX + 22, -13], [UX + 36, -13], [UX - 30, 13], [UX - 16, 13], [UX + 16, 13], [UX + 30, 13]].forEach(([x, z], i) => {
    const h = makeHouse({ x, z, rot: z < 0 ? Math.PI : 0, floors: 2 + (i % 2), wall: uc[i % 8], fh, w: 8, d: 7, roof: roofs[i % 5] });
    h.g.position.y = UY; h.g.rotation.x = Math.PI; noShadow(h.g); up.attach(h.g); });
  for (const [x, z] of [[UX - 48, -8], [UX + 48, 9], [UX + 4, 22], [UX - 4, -24], [UX + 52, -18]]) { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.6, 4, 6), mat('#7a5230')); t.position.set(x, UY - 2, z); up.add(t);
    const l = new THREE.Mesh(new THREE.IcosahedronGeometry(2.8, 0), mat('#3e9e4a', { flatShading: true })); l.position.set(x, UY - 5.2, z); up.add(l); }
  noShadow(up); }
// columpio al revés
const swing = new THREE.Group(); swing.position.set(UX + 6, UY, UZ + 9); up.add(swing);
{ const fm = mat('#e8303a'); for (const s of [-1, 1]) { const l = bx(0.3, 6, 0.3, fm); l.position.set(s * 2.6, -3, 0); swing.add(l); } const top = bx(5.6, 0.35, 0.35, fm); top.position.y = -6; swing.add(top);
  swing.seat = new THREE.Group(); swing.seat.position.y = -6; swing.add(swing.seat);
  for (const s of [-0.7, 0.7]) { const r = bx(0.06, 3.4, 0.06, mat('#555')); r.position.set(s, 1.7, 0); swing.seat.add(r); } const st = bx(1.8, 0.18, 0.8, mat('#ffd23f')); st.position.y = 3.4; swing.seat.add(st); noShadow(swing); }
// nubes propias por debajo del pueblo al revés
const cloudM = mat('#ffffff', { roughness: 1, flatShading: true, emissive: '#9a9a9a' });
const myClouds = new THREE.Group(); scene.add(myClouds);
for (let i = 0; i < 16; i++) { const c = new THREE.Group(); for (let k = 0; k < 5; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(3 + rnd() * 3, 1), cloudM); b.position.set((k - 2) * 4, rnd() * 2, (rnd() - 0.5) * 4); c.add(b); }
  c.position.set(UX - 70 + rnd() * 140, 168 + rnd() * 14, UZ - 50 + rnd() * 100); c.scale.setScalar(1.4 + rnd()); if (Math.abs(c.position.x - 66) < 14 && Math.abs(c.position.z - 12) < 14) c.position.x += 30; myClouds.add(c); }
noShadow(myClouds);

// ---------- perro con botas de plomo ----------
const dog = { g: new THREE.Group() }; scene.add(dog.g);
{ const br = mat('#c98a4a'), dk = mat('#6b4022'), wh = mat('#fff3e0'), bk = mat('#1d1d1f'), lead = mat('#6f7680', { metalness: 0.6, roughness: 0.35 }); const g = dog.g;
  const body = bx(1.1, 1.0, 2.0, br); body.position.y = 1.2; g.add(body); const chest = bx(0.9, 0.8, 0.1, wh); chest.position.set(0, 1.15, 1.02); g.add(chest);
  const head = new THREE.Group(); head.position.set(0, 1.95, 1.05); g.add(head); dog.head = head;
  const hd = bx(1.0, 0.95, 0.95, br); head.add(hd); const sn = bx(0.6, 0.45, 0.45, wh); sn.position.set(0, -0.18, 0.65); head.add(sn);
  const ns = bx(0.22, 0.16, 0.1, bk); ns.position.set(0, -0.02, 0.9); head.add(ns);
  for (const x of [-0.24, 0.24]) { const e = bx(0.14, 0.2, 0.05, bk); e.position.set(x, 0.15, 0.49); head.add(e); const ew = bx(0.05, 0.06, 0.02, wh); ew.position.set(x - 0.03, 0.2, 0.52); head.add(ew); }
  const tg = bx(0.22, 0.05, 0.25, mat('#ff6a8a')); tg.position.set(0, -0.42, 0.75); head.add(tg);
  dog.ears = [-0.5, 0.5].map(x => { const e = bx(0.2, 0.6, 0.45, dk); e.position.set(x * 1.1, 0.15, 0); head.add(e); return e; });
  dog.legs = [[-0.35, 0.7], [0.35, 0.7], [-0.35, -0.7], [0.35, -0.7]].map(([x, z]) => { const p = new THREE.Group(); p.position.set(x, 0.85, z); const l = bx(0.3, 0.85, 0.3, br); l.position.y = -0.42; p.add(l);
    const boot = bx(0.5, 0.5, 0.62, lead); boot.position.set(0, -0.62, 0.06); p.add(boot); g.add(p); return p; });
  const tail = new THREE.Group(); tail.position.set(0, 1.55, -1.0); const tl = bx(0.18, 0.18, 0.7, dk); tl.position.z = -0.3; tail.add(tl); tail.rotation.x = 0.7; g.add(tail); dog.tail = tail;
  const collar = bx(1.05, 0.15, 0.1, mat('#e8303a')); collar.position.set(0, 1.55, 1.03); g.add(collar); }
function putDog(x, y, z, ry, t, walk = false, s = 0.9, floaty = 0) { dog.g.visible = true; dog.g.position.set(x, y + 0.2, z); dog.g.rotation.set(0, ry, 0); dog.g.scale.setScalar(s);
  dog.legs.forEach((l, i) => l.rotation.x = walk ? Math.sin(t * 9 + (i % 2 ? 0 : Math.PI) + (i > 1 ? Math.PI : 0)) * 0.35 : 0);
  dog.tail.rotation.set(0.7 + floaty * 1.4, Math.sin(t * 12) * 0.5, 0); dog.ears.forEach((e, i) => e.rotation.x = -floaty * 2.2 + Math.sin(t * 8 + i) * 0.1 * floaty); dog.head.rotation.x = -0.1 * floaty; }

// ---------- personajes ----------
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const mom = makeChar({ shirt: '#e86fa0', pants: '#3a3a5a', hair: 'long', hairColor: '#2b1a10', lashes: true, scale: 0.8 });
const dad = makeChar({ shirt: '#4fb3ff', pants: '#333', hair: 'short', hairColor: '#111', mustache: true, scale: 0.8 });
const gran = makeChar({ shirt: '#c86ad8', pants: '#3a3a5a', hair: 'bun', hairColor: '#ffffff', lashes: true, old: true, scale: 0.74 });
const mayor = makeChar({ shirt: '#6a3a9a', pants: '#222', hair: 'tophat', mustache: true, sash: true, coat: '#3a1f5a', scale: 0.82 });
const son = makeChar({ shirt: '#8a4fb3', pants: '#222', hair: 'cap', capColor: '#6a3a9a', scale: 0.56 });
const vill = [makeChar({ shirt: '#3ecf6a', pants: '#444', hair: 'short', hairColor: '#6b3f22', scale: 0.78 }), makeChar({ shirt: '#ff9f1c', pants: '#2f4f8f', hair: 'cap', capColor: '#e8303a', scale: 0.76 }),
  makeChar({ shirt: '#ffffff', pants: '#3a3a5a', hair: 'short', hairColor: '#888', mustache: true, old: true, scale: 0.76 }), makeChar({ shirt: '#ffd23f', pants: '#333', hair: 'long', hairColor: '#e0b23a', lashes: true, scale: 0.76 })];
const KC = [['#ff5a5a', 'cap', '#e8303a'], ['#3ecf6a', 'short', '#e0b23a'], ['#4fb3ff', 'long', '#111'], ['#ff9f1c', 'short', '#6b3f22'], ['#c86ad8', 'bun', '#111'], ['#ffd23f', 'cap', '#2f6fd6'],
  ['#ffffff', 'long', '#e0b23a'], ['#ff8ad8', 'short', '#111'], ['#2fa35a', 'cap', '#ffd23f'], ['#e8303a', 'long', '#6b3f22'], ['#7ad1ff', 'short', '#2b1a10'], ['#b48cff', 'bun', '#e0b23a'],
  ['#ffb27a', 'cap', '#3ecf6a'], ['#9ec5ff', 'long', '#2b1a10'], ['#d8e2a5', 'short', '#6b3f22'], ['#f7a1c4', 'cap', '#8a4fb3']];
const kids = KC.map(([sh, hair, hc], i) => makeChar({ shirt: sh, pants: i % 2 ? '#2f4f8f' : '#3a3a5a', hair, hairColor: hc, capColor: hc, lashes: hair === 'long' || hair === 'bun', scale: 0.5 + (i % 3) * 0.04 }));
const leader = kids[0];
// botas de plomo para los adultos de fuera
const bootM = mat('#6f7680', { metalness: 0.6, roughness: 0.35 });
for (const c of [mom, mayor, ...vill]) for (const l of [c.legL, c.legR]) { const b = bx(1.15, 0.7, 1.35, bootM); b.position.set(0, -1.75, 0.12); l.add(b); }
// ropa del pueblo al revés: los niños de arriba (posiciones bajo la losa)
const UPK = []; for (let i = 0; i < kids.length; i++) { const a = i * 2.39; UPK.push([UX - 10 + (i % 6) * 4 + Math.sin(a) * 0.8, UZ - 3 + Math.floor(i / 6) * 4 + Math.cos(a) * 0.8]); }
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
const S = [];
const shot = (s, f) => S.push({ s, f });
const badge = (txt, col, t0) => { fx.badge = { txt, col, t0 }; };
function faceCam(lt, d, ch, x, y, z, ry, d0, d1, side = 0, fov = 45, dy = 0) {
  const hy = y + 4.75 * ch.g.scale.y + dy; const dx = Math.sin(ry), dz = Math.cos(ry); const sx = Math.cos(ry), sz = -Math.sin(ry);
  cam(lt, d, V(x + dx * d0 + sx * side, hy + 0.1, z + dz * d0 + sz * side), V(x + dx * d1 + sx * side, hy, z + dz * d1 + sz * side), V(x, hy, z), V(x, hy, z), fov);
}

// ---------- ayudas de esta historia ----------
function putInv(ch, x, y, z, ry, ps, face, t) { put(ch, x, y, z, ry, ps, face, t); ch.g.rotation.set(0, ry, Math.PI); }
const upCam = () => camera.up.set(0, -1, 0);
const upLight = () => { fill.intensity = 1.5; fill.target.position.set(UX, UY, UZ); fill.position.set(UX + 30, UY - 90, UZ + 40); };
const upSky = () => { setSky('day', [220, 1100]); upLight(); };
const waist = (ch, x, y, z) => V(x, y + 2.3 * ch.g.scale.y, z);
const POST = i => V(POSTS[i][0], 1.45, POSTS[i][1]);
// el protagonista flotando atado al primer poste
const HX0 = 63.2, HY0 = 6.6, HZ0 = 15;
function heroFloat(t, face = 'happy', ps = 'hang', dy = 0) { const y = HY0 + dy + Math.sin(t * 1.8) * 0.3, x = HX0 + Math.sin(t * 1.1) * 0.3;
  put(kid, x, y, HZ0, 0.3, ps, face, t); kid.body.rotation.z = Math.sin(t * 1.4) * 0.08; rope(0, POST(0), waist(kid, x, y, HZ0)); }
// niños-globo de la plaza
const FK = [[72.4, 6.4, 21.5, 1], [75.6, 9.0, 22.5, 2], [78.8, 6.9, 22, 3], [92, 7.5, 17.5, 3]];
function balloonKids(t, n = 4, face = 'happy') { for (let i = 0; i < n; i++) { const [x0, y0, z, p] = FK[i]; const k = kids[i + 1]; const x = x0 + Math.sin(t * 1.3 + i) * 0.3, y = y0 + Math.sin(t * 1.7 + i * 2) * 0.35;
  put(k, x, y, z, 0.2 - i * 0.15, i % 2 ? 'hang' : 'cheer', face, t + i); rope(i + 1, POST(p), waist(k, x, y, z)); } }
const MOMX = 60.6, MOMZ = 15.6;
const upKids = (t, face = 'happy', ps = 'idle', skip = -1) => kids.forEach((k, i) => { if (i === skip) return; const [x, z] = UPK[i]; putInv(k, x, UY, z, Math.PI + Math.sin(i * 1.7) * 0.6, i % 3 === 0 ? 'wave' : ps, face, t + i * 0.7); });

// 0 · gancho: el niño flota atado como un globo
shot(0, (lt, d, t) => { setSky('day'); heroFloat(t, 'happy', 'hang'); put(mom, MOMX, 0.3, MOMZ, 2.3, 'idle', 'happy', t);
  props.crate.visible = true; props.crate.position.set(70, 2.5 + lt * 1.6, 15); props.crate.rotation.set(lt * 0.4, lt * 0.6, 0.2); badge('LA GRAVEDAD CAMBIA', '#ffd23f', WT(0, 'gravedad'));
  cam(lt, d, V(69.8, 2.4, 27.5), V(69.2, 2.8, 26.5), V(63.4, 8.4, 15), V(63.4, 8.8, 15), 50); });
// 1 · cada hora (el reloj gira)
shot(WT(0, 'cada') - 0.12, (lt, d, t) => { setSky('day'); const m = lt * 900; setClock(Math.floor(m / 60), m % 60); badge('CADA HORA', '#ffffff', WT(0, 'cada')); fx.pop = WT(0, 'hora');
  clockCam(lt, d, 6, -2); });
// 2 · a las tres en punto
shot(LS(1) - 0.05, (lt, d, t) => { setSky('day'); const tt = WT(1, 'tres'); const m = clamp((t - tt + 0.6) / 0.6) * 5; setClock(2, 55 + m); fx.ding = tt; badge('3:00', '#ffd23f', tt);
  shake = t > tt && t < tt + 0.4 ? 0.12 : 0; clockCam(lt, d, -1, -5); });
// 3 · todo el mundo camina por el techo
shot(WT(1, 'todo') - 0.1, (lt, d, t) => { setSky('day'); hemi.intensity = 1.5; hemi.groundColor.set('#fff1dc'); badge('POR EL TECHO', '#ffd23f', WT(1, 'techo'));
  const x = RX - 1.8 + lt * 1.2; putInv(dad, x, 7.85, -3.6, Math.PI / 2, 'walk', 'happy', t); putInv(gran, RX + 1.9, 7.85, -6.0, 0.3, 'idle', 'smile', t);
  cam(lt, d, V(RX + 0.2, 2.6, 5.0), V(RX + 0.4, 2.8, 4.4), V(RX + 0.2, 5.4, -5), V(RX + 0.3, 5.5, -5), 55); });
// 4 · los perros llevan botas de plomo
shot(LS(2), (lt, d, t) => { setSky('day'); const x = 66 + lt * 1.8; putDog(x, 0.3, 22, Math.PI / 2, t, true, 0.95, 0.3); fx.boom = WT(2, 'plomo'); badge('BOTAS DE PLOMO', '#ffd23f', WT(2, 'botas'));
  cam(lt, d, V(x + 4.6, 1.3, 27.5), V(x + 4.0, 1.4, 27.2), V(x + 0.2, 1.2, 22), V(x + 0.5, 1.2, 22), 48); });
// 5 · para no irse volando (orejas y cola hacia arriba)
shot(WT(2, 'para') - 0.1, (lt, d, t) => { setSky('day'); putDog(70.5, 0.3, 22.5, 0.4, t, false, 0.95, 1); dog.g.position.y += Math.abs(Math.sin(t * 5)) * 0.15; badge('¡NO SALEN VOLANDO!', '#ffffff', WT(2, 'volando'));
  cam(lt, d, V(72.6, 2.4, 30.5), V(72.2, 2.0, 29.5), V(70.6, 1.6, 22.5), V(70.6, 1.5, 22.5), 48); });
// 6 · los niños vamos atados con una cuerda
shot(LS(3), (lt, d, t) => { setSky('day'); balloonKids(t, 4); heroFloat(t); badge('NIÑOS ATADOS', '#ffd23f', WT(3, 'atados'));
  cam(lt, d, V(75.6, 2.6, 37), V(75.6, 3.0, 36), V(75.6, 8.6, 22), V(75.6, 8.8, 22), 55); });
// 7 · como globos (primer plano del protagonista)
shot(WT(3, 'como') - 0.1, (lt, d, t) => { setSky('day'); heroFloat(t, 'grin', 'cheer'); balloonKids(t, 2); badge('COMO GLOBOS', '#ff8ad8', WT(3, 'globos')); fx.pop = WT(3, 'globos');
  const hy = HY0 + 3.0; cam(lt, d, V(HX0 + 2.2, hy + 0.2, HZ0 + 7.5), V(HX0 + 1.4, hy + 0.4, HZ0 + 6.5), V(HX0, hy - 0.6, HZ0), V(HX0, hy - 0.5, HZ0), 50); });
// 8 · mamá: ¡nudo doble, que te conozco!
shot(LS(4) - 0.05, (lt, d, t) => { setSky('day'); heroFloat(t, 'smile'); put(mom, MOMX, 0.3, MOMZ, 1.9, t < WT(4, 'que') ? 'hold' : 'point', 'angry', t); mom.headG.rotation.x = -0.15;
  knot2.scale.setScalar(1 + Ez.back(clamp((t - WT(4, 'doble') + 0.1) / 0.3)) * 0.5); fx.pop = WT(4, 'doble'); badge('NUDO DOBLE', '#ffd23f', WT(4, 'nudo'));
  cam(lt, d, V(MOMX + 7.4, 2.6, MOMZ + 3.4), V(MOMX + 6.8, 2.7, MOMZ + 3.0), V(MOMX + 0.6, 2.7, MOMZ - 1.0), V(MOMX + 0.5, 2.8, MOMZ - 1.0), 48); });
// 9 · pero cada mes desaparece un niño (tarde, carteles)
shot(LS(5), (lt, d, t) => { setSky('evening'); badge('CADA MES', '#ff8a5a', WT(5, 'mes'));
  cam(lt, d, V(42, 3.0, -0.5), V(38, 3.0, -1.5), V(40, 2.7, -9.4), V(36.5, 2.7, -9.4), 45); });
// 10 · desaparece un niño (cuerda rota balanceándose)
shot(WT(5, 'un') - 0.1, (lt, d, t) => { setSky('evening'); const a = Math.sin(t * 2.5) * 0.25; rope(1, POST(1), POST(1).clone().add(V(Math.sin(a) * 1.4, 1.1, 0.6))); fx.boom = WT(5, 'nino');
  badge('DESAPARECE', '#ff5a5a', WT(5, 'desaparece')); cam(lt, d, V(69.5, 1.4, 23.5), V(69.2, 1.6, 22.8), V(68, 1.8, 18), V(68, 2.2, 18), 46); });
// 11 · solo quedan sus zapatillas
shot(WT(5, 'solo') - 0.1, (lt, d, t) => { setSky('evening'); rope(1, POST(1), POST(1).clone().add(V(0.2, 1.3, 0.5))); badge('SUS ZAPATILLAS', '#3ecf6a', WT(5, 'zapatillas'));
  cam(lt, d, V(70.4, 1.3, 22.2), V(70.0, 1.1, 21.6), V(68.6, 0.4, 19.2), V(68.6, 0.4, 19.2), 45); });
// 12 · y nadie mira hacia arriba (vista desde el cielo)
shot(WT(5, 'y') - 0.08, (lt, d, t) => { setSky('evening'); vill.forEach((v, i) => { const x = 71.5 + i * 2.4 + lt * 1.2 * (i % 2 ? 1 : -1); put(v, x, 0.3, 7.5 + (i % 2) * 3.5, i % 2 ? Math.PI / 2 : -Math.PI / 2, 'walk', 'meh', t + i); v.headG.rotation.x = 0.5; });
  badge('NADIE MIRA ARRIBA', '#ffffff', WT(5, 'nadie')); cam(lt, d, V(75, 19, 17), V(75, 17, 16), V(75, 0, 10), V(75, 0, 10), 52); });
// 13 · alcalde: arriba no hay nada
const MX = 84, MZ = 9;
shot(LS(6) - 0.05, (lt, d, t) => { setSky('evening'); put(mayor, MX, 0.3, MZ, 0.35, t < WT(6, 'solo') ? 'point' : 'hips', 'angry', t); fx.pop = WT(6, 'nada'); badge('NO HAY NADA', '#ffffff', WT(6, 'nada'));
  cam(lt, d, V(MX + 3.2, 3.1, MZ + 9), V(MX + 2.5, 3.3, MZ + 7.8), V(MX + 0.2, 3.9, MZ), V(MX + 0.2, 4.0, MZ), 45); });
// 14 · solo cielo (pero algo asoma entre las nubes)
shot(WT(6, 'solo') - 0.1, (lt, d, t) => { setSky('evening', [140, 700]); upLight(); fill.intensity = 0.8; badge('SOLO CIELO...', '#ffffff', WT(6, 'cielo'));
  cam(lt, d, V(70, 2, 30), V(70, 2.5, 30), V(70, 90, 0), V(71, 140, -4), 62); });
// 15 · un martes, a las tres
shot(LS(7), (lt, d, t) => { setSky('day'); setClock(3, 0); badge('MARTES 3:00', '#ffd23f', WT(7, 'martes')); fx.ding = WT(7, 'tres'); clockCam(lt, d, 3, -3); });
// 16 · mi cuerda se rompió
shot(WT(7, 'mi') - 0.1, (lt, d, t) => { setSky('day'); const tb = WT(7, 'rompio'); const k = Math.max(0, t - tb); fx.boom = tb;
  const y = HY0 + k * k * 3 + k * 1.5; put(kid, HX0, y, HZ0, 0.3, k > 0 ? 'armsUp' : 'hang', k > 0 ? 'shock' : 'happy', t);
  if (k <= 0) rope(0, POST(0), waist(kid, HX0, y, HZ0)); else { rope(0, POST(0), POST(0).clone().add(V(0.3, 2.2 - k * 1.5, 0.4))); rope(1, waist(kid, HX0, y, HZ0), waist(kid, HX0, y, HZ0).add(V(0.2, -1.8, 0.3))); }
  badge('¡CRAC!', '#ff5a5a', tb); cam(lt, d, V(HX0 + 4.5, 4.0, HZ0 + 11), V(HX0 + 4, 4.5, HZ0 + 10), V(HX0, 6.8, HZ0), V(HX0, 8.5, HZ0), 52); });
// 17 · con nudo doble y todo (mamá mirando arriba)
shot(WT(7, 'con') - 0.1, (lt, d, t) => { setSky('day'); put(mom, MOMX, 0.3, MOMZ, 0.35, 'armsUp', 'shock', t); mom.headG.rotation.x = -0.45; rope(0, POST(0), POST(0).clone().add(V(0.3, 0.4, 0.5)));
  knot2.scale.setScalar(1.5); badge('CON NUDO DOBLE', '#ffd23f', WT(7, 'doble')); cam(lt, d, V(MOMX + 2.4, 1.2, MOMZ + 6.8), V(MOMX + 2.1, 1.1, MOMZ + 6.2), V(MOMX + 0.4, 3.2, MOMZ), V(MOMX + 0.4, 3.4, MOMZ), 50); });
// 18 · más alto que los árboles
shot(LS(8), (lt, d, t) => { setSky('day'); const y = 9 + lt * 6; put(kid, 60, y, 17, 0.4, 'armsUp', 'scared', t); kid.body.rotation.z = Math.sin(t * 2) * 0.2; badge('MÁS QUE LOS ÁRBOLES', '#3ecf6a', WT(8, 'arboles'));
  cam(lt, d, V(64, y - 2, 34), V(64, y + 2, 33), V(57, y - 2, 17), V(57, y + 1.5, 17), 55); });
// 19 · más alto que la alcaldía
shot(WT(8, 'mas', 2) - 0.1, (lt, d, t) => { setSky('day'); const y = 140 + lt * 5; put(kid, 72, y, -10, 0.3, 'armsUp', 'shock', t); kid.body.rotation.z = 0.2; badge('MÁS QUE LA ALCALDÍA', '#e0b23a', WT(8, 'alcaldia'));
  cam(lt, d, V(70, y + 6, 18), V(70, y + 9, 16), V(76, y - 6, -20), V(76, y - 3, -20), 55); });
// 20 · más alto que las nubes
shot(WT(8, 'mas', 3) - 0.1, (lt, d, t) => { setSky('day', [200, 900]); const y = 176 + lt * 6; put(kid, 66, y, 12, 0.3, 'hang', 'determined', t); badge('MÁS QUE LAS NUBES', '#ffffff', WT(8, 'nubes'));
  cam(lt, d, V(66, y + 9, 30), V(66, y + 10, 28), V(66, y + 1, 12), V(66, y + 2, 12), 55); });
// 21 · y allí, colgando del cielo, había otro pueblo
shot(LS(9) - 0.05, (lt, d, t) => { upSky(); const y = 200 + lt * 3; put(kid, 66, y, 12, 0.3, 'lookUp', t > WT(9, 'otro') ? 'shock' : 'meh', t); kid.headG.rotation.x = -0.6; badge('OTRO PUEBLO', '#ffd23f', WT(9, 'pueblo'));
  cam(lt, d, V(66, y - 4, 26), V(66, y - 5, 25), V(66, y + 10, 12), V(66, y + 22, 6), 62); });
// 21b · había otro pueblo (desde un lado)
shot(WT(9, 'otro') - 0.1, (lt, d, t) => { upSky(); upKids(t); const y = 203 + lt * 2; put(kid, 66, y, 12, 0.3, 'lookUp', 'shock', t); kid.headG.rotation.x = -0.6; badge('OTRO PUEBLO', '#ffd23f', WT(9, 'pueblo'));
  cam(lt, d, V(40, y - 6, 34), V(44, y - 5, 33), V(66, y + 16, 8), V(66, y + 18, 6), 55); });
// 22 · al revés (vista amplia)
shot(WT(9, 'reves') - 0.35, (lt, d, t) => { upSky(); upKids(t); put(kid, 66, 206, 12, 0.3, 'armsUp', 'shock', t); fx.boom = WT(9, 'reves'); badge('¡AL REVÉS!', '#ff5a5a', WT(9, 'reves'));
  cam(lt, d, V(UX + 34, UY - 40, UZ + 70), V(UX + 26, UY - 38, UZ + 68), V(UX, UY - 6, UZ), V(UX, UY - 6, UZ), 52); });
// 23 · casas boca abajo
shot(LS(10) - 0.05, (lt, d, t) => { upSky(); badge('CASAS BOCA ABAJO', '#ffd23f', WT(10, 'casas'));
  cam(lt, d, V(UX - 12, UY - 14, UZ + 2), V(UX - 4, UY - 13, UZ + 2), V(UX - 22, UY - 6, UZ - 12), V(UX - 12, UY - 6, UZ - 12), 55); });
// 24 · columpios boca abajo
shot(WT(10, 'columpios') - 0.1, (lt, d, t) => { upSky(); const a = Math.sin(t * 3) * 0.6; swing.seat.rotation.x = a; const k = kids[5]; k.g.visible = true; swing.seat.add(k.g); put(k, 0, 3.55, 0, 0, 'hold', 'grin', t); k.g.position.set(0, 3.5, 0); k.g.rotation.set(0, 0, Math.PI);
  badge('COLUMPIOS BOCA ABAJO', '#ff8ad8', WT(10, 'columpios')); cam(lt, d, V(UX + 6 - 3, UY - 7, UZ + 9 + 10), V(UX + 6 - 2, UY - 7.5, UZ + 9 + 8.5), V(UX + 6, UY - 4.6, UZ + 9), V(UX + 6, UY - 4.6, UZ + 9), 55); });
// 25 · y lleno de niños (cámara girada: ya lo vemos como ellos)
shot(WT(10, 'lleno') - 0.1, (lt, d, t) => { upSky(); upCam(); upKids(t, 'happy', 'cheer'); putInv(kid, UX - 3, UY, UZ + 12, Math.PI + 0.2, 'idle', 'shock', t); badge('¡LLENO DE NIÑOS!', '#ffd23f', WT(10, 'ninos')); fx.pop = WT(10, 'ninos');
  cam(lt, d, V(UX - 2, UY - 6.5, UZ + 22), V(UX - 1, UY - 5.5, UZ + 20), V(UX, UY - 1.8, UZ + 2), V(UX, UY - 1.8, UZ + 2), 55); });
// 26 · ¡por fin uno nuevo!
shot(LS(11) - 0.05, (lt, d, t) => { upSky(); upCam(); const [lx, lz] = [UX - 3, UZ + 8.6]; putInv(leader, lx, UY, lz, 0, 'cheer', 'grin', t);
  upKids(t, 'happy', 'idle', 0); cam(lt, d, V(lx + 1.2, UY - 3.2, lz + 6.6), V(lx + 0.8, UY - 3.1, lz + 5.6), V(lx, UY - 2.2, lz), V(lx, UY - 2.2, lz), 45); });
// 27 · ¿traes la hora?
shot(WT(11, 'traes') - 0.1, (lt, d, t) => { upSky(); upCam(); putInv(leader, UX - 3, UY, UZ + 8.6, 0, 'pointFwd', 'happy', t); putInv(kid, UX - 3, UY, UZ + 12, Math.PI, 'shrug', 'meh', t); badge('¿TRAES LA HORA?', '#ffffff', WT(11, 'hora'));
  cam(lt, d, V(UX - 4.2, UY - 3.2, UZ + 5.6), V(UX - 3.8, UY - 3.0, UZ + 6.2), V(UX - 3, UY - 2.6, UZ + 12), V(UX - 3, UY - 2.6, UZ + 12), 45); });
// 28 · eran los niños perdidos (el cartel SE BUSCA coincide)
shot(LS(12) - 0.05, (lt, d, t) => { upSky(); upCam(); upKids(t, 'sad', 'idle'); badge('LOS NIÑOS PERDIDOS', '#ff8a5a', WT(12, 'perdidos'));
  cam(lt, d, V(UX + 2, UY - 3, UZ + 16), V(UX + 4, UY - 3.2, UZ + 15), V(UX + 1, UY - 2, UZ + 3), V(UX + 1, UY - 2, UZ + 3), 55); });
// 29 · llevaban años esperando la hora buena para volver (miran su pueblo)
shot(WT(12, 'llevaban') - 0.1, (lt, d, t) => { upSky(); upCam(); [1, 2, 3, 4].forEach((j, i) => putInv(kids[j], UX + 40 + i * 2.6, UY, UZ + 40, Math.PI, 'idle', 'sad', t + i)); badge('AÑOS ESPERANDO', '#ffffff', WT(12, 'anos'));
  cam(lt, d, V(UX + 45, UY - 3.0, UZ + 33.5), V(UX + 44.6, UY - 3.1, UZ + 34.3), V(UX + 44, UY - 1.6, UZ + 40), V(UX + 44, UY - 1.6, UZ + 40), 55); });
// 30 · y la hora buena era justo ahora
shot(LS(13) - 0.05, (lt, d, t) => { upSky(); upCam(); putInv(kid, UX - 3, UY, UZ + 12, Math.PI, 'point', 'grin', t); putInv(leader, UX - 3, UY, UZ + 8.6, 0, 'idle', t > WT(13, 'ahora') ? 'shock' : 'happy', t);
  badge('¡JUSTO AHORA!', '#ffd23f', WT(13, 'ahora')); cam(lt, d, V(UX + 3.2, UY - 3.6, UZ + 15.5), V(UX + 2.6, UY - 3.4, UZ + 14.5), V(UX - 3, UY - 2.4, UZ + 11.5), V(UX - 3, UY - 2.4, UZ + 11.5), 46); });
// 31 · las cuatro en punto
shot(WT(13, 'las') - 0.1, (lt, d, t) => { setSky('day'); const tt = WT(13, 'cuatro'); setClock(3, 55 + clamp((t - tt + 0.5) / 0.5) * 5); fx.ding = tt; badge('4:00', '#ffd23f', tt); clockCam(lt, d, -2, -6); });
// 32 · la gravedad cambió: todos caen
shot(WT(13, 'gravedad') - 0.1, (lt, d, t) => { upSky(); const tg = WT(13, 'cambio') - 0.1; const k = Math.max(0, t - tg); fx.boom = tg; shake = k > 0 && k < 0.5 ? 0.25 : 0;
  kids.forEach((c, i) => { const [x, z] = UPK[i]; const kk = Math.max(0, k - (i % 4) * 0.06); const y = UY - kk * kk * 14 - (kk > 0 ? 4.75 * c.g.scale.y * clamp(kk / 0.35) : 0); put(c, x, y, z, Math.PI, kk > 0 ? 'armsUp' : 'idle', kk > 0 ? 'shock' : 'happy', t + i);
    c.g.rotation.set(0, Math.PI, Math.PI * (1 - clamp(kk / 0.35))); });
  { const kk = k; const y = UY - kk * kk * 14 - (kk > 0 ? 3 * clamp(kk / 0.35) : 0); put(kid, UX - 3, y, UZ + 12, Math.PI, kk > 0 ? 'cheer' : 'idle', 'grin', t); kid.g.rotation.set(0, Math.PI, Math.PI * (1 - clamp(kk / 0.35))); }
  badge('¡LA GRAVEDAD CAMBIÓ!', '#ff5a5a', tg); cam(lt, d, V(UX + 8, UY - 30, UZ + 46), V(UX + 6, UY - 34, UZ + 44), V(UX - 2, UY - 8, UZ + 4), V(UX - 2, UY - 12, UZ + 4), 55); });
// 33 · bajamos cuarenta niños a la vez
shot(LS(14) - 0.05, (lt, d, t) => { setSky('day', [200, 900]); const y0 = 150 - lt * 16;
  kids.forEach((c, i) => { const [x, z] = UPK[i]; put(c, x + Math.sin(i * 3.1) * 2, y0 + (i % 5) * 3.2 + Math.sin(i * 1.3) * 2, z + 4, Math.PI + Math.sin(i) * 0.6, i % 2 ? 'cheer' : 'armsUp', i % 3 ? 'grin' : 'happy', t + i); c.body.rotation.z = Math.sin(t * 2 + i) * 0.2; });
  put(son, UX + 3, y0 - 2, UZ + 2, Math.PI, 'armsUp', 'grin', t); badge('40 NIÑOS A LA VEZ', '#ffd23f', WT(14, 'cuarenta'));
  cam(lt, d, V(UX + 4, y0 - 22, UZ + 38), V(UX + 4, y0 - 20, UZ + 36), V(UX + 2, y0 + 4, UZ + 2), V(UX + 2, y0 + 3, UZ + 2), 55); });
// 34 · como lluvia (llegan a la plaza)
shot(WT(14, 'como') - 0.1, (lt, d, t) => { setSky('day'); const k = clamp(lt / (d + 0.3));
  kids.slice(0, 9).forEach((c, i) => { const x = 66 + (i % 5) * 4 + Math.sin(i) * 0.8, z = 13 + Math.floor(i / 5) * 4; const y = 0.3 + Math.max(0, (26 + (i % 4) * 5) * (1 - k) - 1); put(c, x, y, z, 0.3 * Math.sin(i), 'armsUp', 'grin', t + i); });
  vill.forEach((v, i) => put(v, 64 + i * 5, 0.3, 21 + (i % 2), Math.PI - 0.2, 'armsUp', 'happy', t + i)); badge('COMO LLUVIA', '#7ad1ff', WT(14, 'lluvia'));
  cam(lt, d, V(75, 1.2, 40), V(75, 1.6, 38), V(74, 9, 14), V(74, 7, 14), 55); });
// 35 · el primero en aterrizar: el hijo del alcalde
shot(LS(15) - 0.05, (lt, d, t) => { setSky('day'); const y = Math.max(5, 13 - lt * 5); put(son, MX + 0.4, y, MZ + 1.6, Math.PI, 'armsUp', 'grin', t); put(mayor, MX, 0.3, MZ, 0, 'lookUp', t > WT(15, 'hijo') ? 'shock' : 'meh', t); mayor.headG.rotation.x = -0.5;
  badge('EL HIJO DEL ALCALDE', '#ffd23f', WT(15, 'hijo')); cam(lt, d, V(MX + 3.5, 1.0, MZ + 9), V(MX + 3.0, 1.1, MZ + 8.5), V(MX + 0.2, 5.8, MZ), V(MX + 0.2, 6.2, MZ), 55); });
// 36 · justo en sus brazos
shot(WT(15, 'justo') - 0.1, (lt, d, t) => { setSky('day'); const tl = WT(15, 'brazos') - 0.15; const k = clamp((t - tl + 0.4) / 0.4); put(mayor, MX, 0.3, MZ, 0, 'hold', k >= 1 ? 'grin' : 'shock', t);
  put(son, MX + 1.4, 1.6 + (1 - k) * 4, MZ + 0.9, 0.2, 'cheer', 'grin', t); fx.pop = tl; badge('¡EN SUS BRAZOS!', '#ff8ad8', tl);
  cam(lt, d, V(MX - 1.2, 3.4, MZ + 8.2), V(MX - 0.9, 3.5, MZ + 7.4), V(MX + 0.7, 3.8, MZ), V(MX + 0.7, 3.9, MZ), 48); });
// 37 · ¡te lo dije, papá!
shot(LS(16) - 0.05, (lt, d, t) => { setSky('day'); put(mayor, MX, 0.3, MZ, 0.5, 'hold', 'sad', t); put(son, MX + 1.4, 1.6, MZ + 0.8, 0.3, 'point', 'grin', t); son.armR.rotation.x = -2.7;
  cam(lt, d, V(MX - 1.6, 3.8, MZ + 7.0), V(MX - 1.2, 3.9, MZ + 6.4), V(MX + 0.7, 4.1, MZ + 0.4), V(MX + 0.7, 4.2, MZ + 0.4), 48); });
// 38 · ¡arriba había algo! (todo el pueblo mira arriba por fin)
shot(WT(16, 'arriba') - 0.1, (lt, d, t) => { setSky('day'); vill.forEach((v, i) => { put(v, 70 + i * 3.2, 0.3, 14 + (i % 2) * 2.5, -0.2 + i * 0.12, 'lookUp', 'shock', t + i); v.headG.rotation.x = -0.6; });
  put(mom, 82.5, 0.3, 15, 0, 'lookUp', 'shock', t); mom.headG.rotation.x = -0.6; badge('¡MIRAD ARRIBA!', '#ffd23f', WT(16, 'arriba'));
  cam(lt, d, V(76, 9, 30), V(76, 7, 29), V(76, 3, 14), V(76, 3, 14), 50); });
// 39 · dale like y suscríbete
shot(LS(17) - 0.05, (lt, d, t) => { setSky('day'); put(kid, 72, 0.3, 24, 0, 'wave', 'happy', t); fx.sub = WT(17, 'suscribete'); faceCam(lt, d, kid, 72, 0.3, 24, 0, 6.5, 5.2, 0.3, 45, -0.4); });
// 40 · y átate bien, que son casi las tres
shot(WT(17, 'atate') - 0.1, (lt, d, t) => { setSky('day'); setClock(2, 59); put(kid, MOMX + 1.6, 0.3, MOMZ - 0.6, 0.6, 'idle', t > WT(17, 'tres') ? 'wink' : 'happy', t); put(mom, MOMX + 3.8, 0.3, MOMZ - 0.2, -Math.PI / 2 - 0.2, 'hold', 'smug', t);
  rope(0, POST(0), waist(kid, MOMX + 1.6, 0.3, MOMZ - 0.6)); knot2.scale.setScalar(1.4); badge('2:59', '#ff5a5a', WT(17, 'casi')); fx.boom = WT(17, 'tres');
  cam(lt, d, V(MOMX + 4.2, 2.6, MOMZ + 8.2), V(MOMX + 4.0, 2.5, MOMZ + 7.4), V(MOMX + 2.4, 2.6, MOMZ - 0.4), V(MOMX + 2.4, 2.6, MOMZ - 0.4), 48); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);
// ---------- subtítulos ----------
const KEY = new Set(['pueblo', 'gravedad', 'hora', 'tres', 'techo', 'perros', 'plomo', 'volando', 'ninos', 'cuerda', 'globos', 'doble', 'mes', 'desaparece', 'zapatillas', 'arriba', 'nada', 'cielo', 'martes', 'rompio', 'arboles', 'alcaldia', 'nubes', 'reves', 'casas', 'columpios', 'perdidos', 'anos', 'ahora', 'cuatro', 'cambio', 'cuarenta', 'lluvia', 'hijo', 'alcalde', 'brazos', 'algo', 'like', 'suscribete', 'atate'])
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
    ctx.strokeStyle = '#e8303a'; ctx.lineWidth = W * 0.03; ctx.beginPath(); ctx.arc(0, 0, W * 0.22, 0, 7); ctx.stroke(); ctx.font = `900 ${W * 0.34}px Montserrat`; ctx.fillStyle = '#e8303a'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(fx.stampTxt || '0', 0, W * 0.02); ctx.restore(); }
  if (fx.flash) { ctx.fillStyle = `rgba(255,255,255,${fx.flash})`; ctx.fillRect(0, 0, W, H); }
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.28)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

// ---------- render ----------
export const events = [];
function reset() {
  chars.forEach(c => { c.g.visible = false; c.body.rotation.set(0, 0, 0); c.body.position.set(0, 0, 0); c.headG.rotation.set(0, 0, 0); if (c.g.parent !== scene) scene.add(c.g); });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon', 'tinySign', 'tooth', 'crate']) if (props[k]) props[k].visible = false;
  ROPES.forEach(r => r.visible = false); dog.g.visible = false;
  camera.up.set(0, 1, 0); fill.intensity = 0; knot2.scale.setScalar(1); setClock(2, 55); swing.seat.rotation.x = 0; if (kids[5].g.parent !== scene) scene.add(kids[5].g);
  chars.forEach(c => { c.g.scale.setScalar(c.g.scale.x); });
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
