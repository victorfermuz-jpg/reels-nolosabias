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
function night(fog = [140, 650]) { setSky('night', fog); fill.intensity = 2.6; hemi.intensity = 0.85; banners.traverse(m => { if (m.isMesh && m.material.map) m.material.emissiveIntensity = 0.55; }); props.moon.visible = true; props.moon.position.set(-150, 300, -700); }

// ---------- pueblo ----------
const fh = 4.2;
const north = [[-48, 2, '#f4d58d'], [-36, 2, '#a8d8ea'], [-24, 2, '#e8f4f8'], [-12, 2, '#c7e9b0'], [0, 1, '#f7a1c4'], [12, 2, '#9ec5ff'], [24, 2, '#ffe07a'], [36, 3, '#ffb3a7'], [48, 2, '#d3b8ff'], [-60, 3, '#ffd1a1']];
const roofs = ['#c94b4b', '#3d6fb6', '#2f8a5a', '#8a4fb3', '#d9822b'];
for (const [x, f, c] of north) {
  const o = { x, z: -13, floors: f, wall: c, fh, w: 8, d: 7, roof: roofs[Math.abs(x / 12) % 5 | 0] };
  if (x === 0) Object.assign(o, { w: 6.5, d: 5.5, fh: 3.6, roof: '#b0503a', cols: 1, wall: '#f3d9c4' });
  makeHouse(o);
}
const south = [[-54, 3], [-42, 3], [-30, 3], [-18, 2], [-6, 3], [6, 3], [18, 4], [30, 3], [42, 2], [54, 3]];
const scol = ['#ffcf9e', '#b5e3d8', '#f6b8c8', '#d8e2a5', '#c6c1ff', '#ffe39a', '#a9d4ff', '#f7c0a0', '#cfe8b0', '#e7c6ff'];
south.forEach(([x, f], i) => makeHouse({ x, z: 13, rot: Math.PI, floors: f, wall: scol[i], fh, w: 8, d: 7, roof: roofs[(i + 2) % 5] }));
buildTown();
props.tooth.visible = false; props.dentSign.visible = false;
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
const bx = (w, h, d, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = true; b.receiveShadow = true; return b; };
const add = (o, x, y, z) => { o.position.set(x, y, z); scene.add(o); return o; };
const cv = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };

// ---------- etiquetas con el nombre ----------
const tagCache = {};
function tagTex(txt, bg, fg) {
  const k = txt + bg + fg; if (tagCache[k]) return tagCache[k];
  return tagCache[k] = cv(320, 120, g => { g.fillStyle = bg; rr(g, 6, 6, 308, 108, 22); g.fill(); g.lineWidth = 6; g.strokeStyle = 'rgba(0,0,0,0.35)'; g.stroke();
    let sz = 78; g.font = `900 ${sz}px Montserrat`; while (g.measureText(txt).width > 280) { sz -= 3; g.font = `900 ${sz}px Montserrat`; }
    g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, 160, 64); });
}
function nameTag(ch, txt, bg = '#ffffff', fg = '#1b1b2a') {
  const w = ch.o.hero ? 1.05 : 1.6; const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w * 0.375), new THREE.MeshBasicMaterial({ map: tagTex(txt, bg, fg), transparent: true }));
  m.position.set(0, ch.o.hero ? 3.45 : 3.25, ch.o.coat ? 0.59 : ch.o.hero ? 0.63 : 0.52); m.renderOrder = 3; ch.body.add(m); ch.tag = m; return m;
}
// ---------- transparencia (desaparecer) ----------
function setAlpha(o, a) {
  o.traverse(m => { if (!m.isMesh) return;
    if (!m.userData.own) { if (m.renderOrder !== 2) m.material = m.material.clone(); m.userData.own = true; m.userData.tr = m.material.transparent; m.userData.cs = m.castShadow; }
    m.material.transparent = a < 0.999 || m.userData.tr; m.material.opacity = a; m.material.depthWrite = a >= 0.999 && !m.userData.tr; m.castShadow = m.userData.cs && a > 0.6; });
}
const ALPHA = new Map();
const fade = (ch, a) => ALPHA.set(ch, a);

// ---------- personajes ----------
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 }); nameTag(kid, 'LEO', '#ffffff', '#e0303a');
const rosa = makeChar({ shirt: '#9b59b6', pants: '#5a3a6a', hair: 'bun', hairColor: '#d9d9de', lashes: true, old: true, scale: 0.66 }); nameTag(rosa, 'ROSA', '#ffe27a', '#6a2a8a');
const rosaNo = makeChar({ shirt: '#9b59b6', pants: '#5a3a6a', hair: 'bun', hairColor: '#d9d9de', lashes: true, scale: 0.66 }); nameTag(rosaNo, 'ROSA', '#ffe27a', '#6a2a8a');
const paco = makeChar({ shirt: '#2ecc71', pants: '#3a3a5a', hair: 'short', hairColor: '#888', mustache: true, scale: 0.76 }); nameTag(paco, 'PACO');
const carmen = makeChar({ shirt: '#ff7eb6', pants: '#4a4a6a', hair: 'long', hairColor: '#6b3f22', lashes: true, scale: 0.72 }); nameTag(carmen, 'CARMEN');
const lucia = makeChar({ shirt: '#f1c40f', pants: '#2f4f8f', hair: 'long', hairColor: '#d9a441', lashes: true, scale: 0.56 }); nameTag(lucia, 'LUCÍA', '#ffffff', '#2f6fd6');
const manolo = makeChar({ shirt: '#2f6fd6', pants: '#1f2f5a', scale: 0.76 }); nameTag(manolo, 'CORREOS', '#ffd23f', '#1f2f5a');
const mari = makeChar({ shirt: '#1abc9c', pants: '#333', hair: 'bun', hairColor: '#2b1a10', lashes: true, scale: 0.72 }); nameTag(mari, 'MARI');
const hugo = makeChar({ shirt: '#bfe3ff', pants: '#bfe3ff', hair: 'short', hairColor: '#d9a441', scale: 0.26 });
const mayor = makeChar({ shirt: '#ffffff', coat: '#3a1f5a', pants: '#2a1a3a', hair: 'tophat', mustache: true, sash: true, scale: 0.8 }); nameTag(mayor, 'ALCALDE', '#e0b23a', '#3a1f5a');
const amigo1 = makeChar({ shirt: '#e74c3c', pants: '#333', hair: 'cap', capColor: '#3498db', scale: 0.6 }); nameTag(amigo1, 'TONI');
const amigo2 = makeChar({ shirt: '#3498db', pants: '#5a3a2a', hair: 'long', hairColor: '#111', lashes: true, scale: 0.6 }); nameTag(amigo2, 'ALBA');
const NAMES = ['JUAN', 'LOLA', 'PEPE', 'ANA', 'LUIS', 'SARA', 'NICO', 'EVA', 'RAÚL', 'DANI', 'MARTA', 'IVÁN'];
const shirts = ['#e74c3c', '#3498db', '#9b59b6', '#f1c40f', '#1abc9c', '#e67e22', '#34495e', '#8bc34a', '#00bcd4', '#795548', '#ff5252', '#7c4dff'];
const hairs = ['#2b1a10', '#6b3f22', '#d9a441', '#111', '#a0522d', '#c0392b', '#888'];
const crowd = NAMES.map((n, i) => { const c = makeChar({ shirt: shirts[i], pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i % 4], hair: i % 3 === 0 ? 'long' : 'short', hairColor: hairs[i % 7], lashes: i % 3 === 0, scale: 0.68 + rnd() * 0.1 }); nameTag(c, n); return c; });
// pegatina en la frente del bebé
{ const m = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.34), new THREE.MeshBasicMaterial({ map: tagTex('HUGO', '#fff27a', '#e0303a'), transparent: true }));
  m.position.set(0, 1.08, 0.66); m.renderOrder = 3; hugo.headG.add(m); }
// tatuaje en la calva del cartero
{ const t = cv(256, 256, g => { g.translate(128, 128); g.font = '900 62px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#1f3a8a'; g.fillText('MANOLO', 0, 0);
    g.strokeStyle = '#1f3a8a'; g.lineWidth = 6; g.beginPath(); g.moveTo(-100, 40); g.quadraticCurveTo(0, 70, 100, 40); g.stroke();
    g.fillStyle = '#e0303a'; g.beginPath(); g.moveTo(0, -78); g.bezierCurveTo(-30, -108, -60, -70, 0, -40); g.bezierCurveTo(60, -70, 30, -108, 0, -78); g.fill(); });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 1.15), new THREE.MeshBasicMaterial({ map: t, transparent: true })); m.rotation.x = -Math.PI / 2; m.position.set(0, 1.3, 0.02); m.renderOrder = 3; manolo.headG.add(m);
  const bag = bx(0.5, 1.5, 1.4, mat('#c8862a')); bag.position.set(1.35, 2.3, 0.1); manolo.body.add(bag);
  const strap = bx(0.12, 2.6, 0.12, mat('#8a5a1a')); strap.rotation.z = 0.6; strap.position.set(0.3, 3.4, 0.55); manolo.body.add(strap); }
// letrero de neón de Paco
const neon = new THREE.Group(); paco.body.add(neon);
{ const pole = bx(0.14, 3.6, 0.14, mat('#555')); pole.position.set(0, 5.6, -0.75); neon.add(pole);
  const t = cv(512, 192, g => { g.fillStyle = '#1a0a2a'; rr(g, 8, 8, 496, 176, 40); g.fill(); g.strokeStyle = '#3cf0ff'; g.lineWidth = 8; g.shadowColor = '#3cf0ff'; g.shadowBlur = 18; g.stroke();
    g.font = '900 120px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.shadowColor = '#ff3cc8'; g.shadowBlur = 30; g.fillStyle = '#ffd0f2'; g.fillText('PACO', 256, 102); g.shadowBlur = 10; g.fillText('PACO', 256, 102); });
  const s = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 1.12), new THREE.MeshBasicMaterial({ map: t, transparent: true, side: THREE.DoubleSide })); s.position.set(0, 7.7, -0.75); neon.add(s);
  const L = new THREE.PointLight('#ff6ad8', 3, 10, 1.4); L.position.set(0, 7.2, 0.4); neon.add(L); }
// carrito del bebé
const pram = new THREE.Group(); scene.add(pram);
{ const b = bx(1.3, 0.7, 2.0, mat('#4a7fd9')); b.position.y = 1.05; pram.add(b); 
  for (const [x, z] of [[-0.6, -0.7], [0.6, -0.7], [-0.6, 0.7], [0.6, 0.7]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.14, 14), mat('#222')); w.rotation.z = Math.PI / 2; w.position.set(x, 0.32, z); pram.add(w); }
  const h = bx(0.1, 0.1, 1.0, mat('#222')); h.position.set(0, 1.7, 1.35); h.rotation.x = 0.6; pram.add(h); const hb = bx(1.2, 0.1, 0.1, mat('#222')); hb.position.set(0, 2.0, 1.75); pram.add(hb); }
// llaves, brocha
const keys = new THREE.Group(); { const r = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.05, 6, 14), mat('#c0c0c8', { metalness: 0.6, roughness: 0.3 })); keys.add(r);
  for (const a of [0.3, -0.4]) { const k = bx(0.08, 0.55, 0.03, mat('#ffd23f', { metalness: 0.5, roughness: 0.4 })); k.position.set(Math.sin(a) * 0.35, -0.42, 0); k.rotation.z = a; keys.add(k); } keys.position.set(0, -0.35, 0.3); rosaNo.handR.add(keys); }
const brush = new THREE.Group(); { const st = bx(0.12, 1.8, 0.12, mat('#a0703a')); st.position.y = -0.7; brush.add(st); const hd = bx(0.6, 0.35, 0.25, mat('#e0303a')); hd.position.y = -1.7; brush.add(hd); kid.handR.add(brush); }
// nieve
const snow = new THREE.Group(); scene.add(snow);
const snowPts = (() => { const n = 700, p = new Float32Array(n * 3), base = []; for (let i = 0; i < n; i++) base.push([(rnd() - 0.5) * 34, rnd() * 22, (rnd() - 0.5) * 34]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); const pts = new THREE.Points(g, new THREE.PointsMaterial({ color: '#ffffff', size: 5, sizeAttenuation: false })); snow.add(pts); return { pts, base, p }; })();
function snowAt(t, x, z) { snow.visible = true; snow.position.set(x, 0, z); const { base, p, pts } = snowPts;
  base.forEach((b, i) => { p[i * 3] = b[0] + Math.sin(t * 0.8 + i) * 0.6; p[i * 3 + 1] = ((b[1] - t * 2.2) % 22 + 22) % 22; p[i * 3 + 2] = b[2]; }); pts.geometry.attributes.position.needsUpdate = true; }

// ---------- salón de la abuela ----------
function room(x0, wall, floor, w = 16, d = 12, h = 7) {
  const g = new THREE.Group(); g.position.set(x0, 0, 0); scene.add(g);
  const m = (o, x, y, z) => { o.position.set(x, y, z); o.castShadow = false; o.receiveShadow = true; g.add(o); return o; };
  m(new THREE.Mesh(new THREE.BoxGeometry(w, 0.1, d + 4), mat(floor)), 0, 0.0, -d / 2 + 2);
  m(new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.4), mat(wall)), 0, h / 2, -d + 2 - 0.2);
  for (const s of [-1, 1]) m(new THREE.Mesh(new THREE.BoxGeometry(0.4, h, d + 4), mat(wall)), s * (w / 2 + 0.2), h / 2, -d / 2 + 2);
  return g;
}
const RX = -300;
const cal = {};
{ const r = room(RX, '#f3d9c4', '#b5835a');
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(8, 5), mat('#c0504a')); rug.rotation.x = -Math.PI / 2; rug.position.set(0, 0.06, -4); r.add(rug);
  const sofa = new THREE.Group(); sofa.position.set(0, 0, -8.2); r.add(sofa); const sm = mat('#6a8f4a');
  const sb = bx(6, 1.1, 2.2, sm); sb.position.y = 0.8; sofa.add(sb); const sk = bx(6, 2.0, 0.6, sm); sk.position.set(0, 1.9, -0.9); sofa.add(sk);
  for (const x of [-3.1, 3.1]) { const a = bx(0.6, 1.6, 2.2, sm); a.position.set(x, 1.1, 0); sofa.add(a); }
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.8), new THREE.MeshStandardMaterial({ map: cv(256, 192, g => { g.fillStyle = '#8a5a2a'; g.fillRect(0, 0, 256, 192); g.fillStyle = '#bfe6ff'; g.fillRect(16, 16, 224, 160);
    g.fillStyle = '#f6d2a8'; g.fillRect(70, 60, 50, 50); g.fillRect(150, 70, 44, 44); g.fillStyle = '#2b2b30'; g.fillRect(64, 48, 62, 18); g.fillStyle = '#d9d9de'; g.fillRect(146, 58, 52, 16);
    g.fillStyle = '#e0303a'; g.font = '900 30px Montserrat'; g.textAlign = 'center'; g.fillText('LEO Y ROSA', 128, 156); }) }));
  pic.position.set(0, 4.6, -9.75); r.add(pic);
  cal.m = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 2.3), new THREE.MeshStandardMaterial({ map: cv(256, 330, g => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, 256, 330); g.fillStyle = '#e0303a'; g.fillRect(0, 0, 256, 80);
    g.fillStyle = '#fff'; g.font = '900 44px Montserrat'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('ENERO', 128, 42); g.fillStyle = '#1b1b2a'; g.font = '900 190px Montserrat'; g.fillText('?', 128, 210); }) }));
  cal.m.position.set(-7.75, 4.0, -5); cal.m.rotation.y = Math.PI / 2; r.add(cal.m);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(3, 2.4), new THREE.MeshBasicMaterial({ color: '#cfe8ff' })); win.position.set(7.75, 4, -5); win.rotation.y = -Math.PI / 2; r.add(win);
  const lamp = bx(0.2, 3.4, 0.2, mat('#444')); lamp.position.set(5, 1.7, -8); r.add(lamp); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.9, 0.9, 12), mat('#ffe6a0', { emissive: '#ffcc66', emissiveIntensity: 0.5 })); sh.position.set(5, 3.6, -8); r.add(sh);
  const tbl = bx(2.2, 0.15, 1.4, mat('#8a5a2a')); tbl.position.set(-4.5, 1.6, -7.5); r.add(tbl); for (const [x, z] of [[-1, -0.6], [1, -0.6], [-1, 0.6], [1, 0.6]]) { const l = bx(0.12, 1.6, 0.12, mat('#6a4020')); l.position.set(-4.5 + x, 0.8, -7.5 + z); r.add(l); }
  const L = new THREE.PointLight('#ffd9a0', 8, 22, 1.4); L.position.set(0, 6, -2); r.add(L); }

// ---------- pancartas ----------
const banners = new THREE.Group(); scene.add(banners);
const BN = ['ROSA', 'PACO', 'LUCÍA', 'LEO', 'MANOLO', 'HUGO', 'MARI', 'TONI', 'CARMEN', 'ALBA', 'JUAN', 'LOLA', 'PEPE', 'ANA', 'LUIS', 'SARA', 'NICO', 'EVA', 'RAÚL', 'DANI'];
const BC = [['#ffffff', '#e0303a'], ['#ffe27a', '#2f3a8f'], ['#ffffff', '#2f6fd6'], ['#ff6b6b', '#ffffff'], ['#7ee0a0', '#1b4a2a']];
const bannerAt = {};
function banner(txt, x, y, z, ry, w = 6, h = 1.7, ci = 0) { const [bg, fg] = BC[ci % BC.length]; const m = signMesh(txt, bg, fg, w, h, 512, 140); m.material.emissiveMap = m.material.map; m.material.emissive.set('#ffffff'); m.material.emissiveIntensity = 0; m.position.set(x, y, z); m.rotation.y = ry; banners.add(m);
  for (const s of [-1, 1]) { const r = bx(0.06, 0.06, 0.06, mat('#333')); r.position.set(x + Math.cos(ry) * s * w / 2, y + h / 2, z - Math.sin(ry) * s * w / 2); banners.add(r); } bannerAt[txt] = [x, y, z]; return m; }
const NB = ['JUAN', 'LOLA', 'PEPE', 'ANA', 'LEO', 'MARI', 'TONI', 'CARMEN', 'ALBA', 'HUGO'], SB = ['LUIS', 'SARA', 'NICO', 'EVA', 'ROSA', 'PACO', 'MANOLO', 'RAÚL', 'DANI', 'LUCÍA'];
north.forEach(([x], i) => banner(NB[i], x, x === 0 ? 4.4 : 5.0, x === 0 ? -10.15 : -9.4, 0, x === 0 ? 5.6 : 6.4, 1.7, i));
south.forEach(([x], i) => banner(SB[i], x, 5.0, 9.4, Math.PI, 6.4, 1.7, i + 2));
// árboles con pancarta
for (const x of [-34.5, -25.5]) { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.45, 5, 6), mat('#7a5230')); t.position.set(x, 2.5, 7.6); t.castShadow = true; scene.add(t);
  const l = new THREE.Mesh(new THREE.IcosahedronGeometry(2.4, 0), mat('#3e9e4a', { flatShading: true })); l.position.set(x, 5.8, 7.6); l.castShadow = true; scene.add(l); }
banner('LUCÍA', -30, 3.6, 7.5, Math.PI, 7.2, 1.9, 2); banner('PACO', -30, 1.6, 7.5, Math.PI, 5.5, 1.5, 1);
// pancarta de la torre
{ const m = signMesh('ROSA\nPACO\nLUCÍA\nLEO\nMANOLO\nHUGO\nMARI\nTONI', '#fffdf2', '#d63a3a', 11, 24, 300, 640); m.material.emissiveMap = m.material.map; m.material.emissive.set('#ffffff'); m.material.emissiveIntensity = 0; m.position.set(80, 24, -24.75); banners.add(m); }
// pancarta pintándose en el suelo
const paintTex = []; for (let n = 0; n <= 5; n++) paintTex.push(cv(512, 140, g => { g.fillStyle = '#fffdf2'; g.fillRect(0, 0, 512, 140); g.font = '900 96px Montserrat'; g.textBaseline = 'middle';
  const w = 'LUCÍA'; const tw = g.measureText(w).width; let x = 256 - tw / 2; g.fillStyle = '#2f6fd6'; for (let i = 0; i < n; i++) { g.fillText(w[i], x, 76); x += g.measureText(w[i]).width; } }));
const PZ = 12, PXX = 70;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(7, 1.9), new THREE.MeshStandardMaterial({ map: paintTex[0] })); ground.rotation.x = -Math.PI / 2; ground.position.set(PXX, 0.33, PZ); scene.add(ground);
const bucket = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.33, 0.7, 12), mat('#2f6fd6')); bucket.position.set(PXX + 4.2, 0.65, PZ + 0.8); scene.add(bucket);
const lamp2 = new THREE.PointLight('#ffcf80', 0, 18, 1.3); lamp2.position.set(PXX, 4, PZ + 2); scene.add(lamp2);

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
let shake = 0, fx = {};
function cam(lt, d, p0, p1, t0, t1, fov = 50, ease = Ez.io) {
  const k = ease(clamp(lt / d)); const p = p0.clone().lerp(p1, k), t = t0.clone().lerp(t1, k);
  if (shake) { p.x += Math.sin(lt * 53) * shake; p.y += Math.sin(lt * 61 + 1) * shake; t.x += Math.sin(lt * 47 + 2) * shake; }
  camera.position.copy(p); camera.fov = fov; camera.updateProjectionMatrix(); camera.lookAt(t); fill.position.copy(p);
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
function faceCam(lt, d, ch, x, y, z, ry, d0, d1, side = 0, fov = 45, dy = 0) {
  const sc = ch.g.scale.y, hy = y + 4.66 * sc, ay = hy - 0.75 * sc + dy * 0.3, cy = hy - 0.2 * sc; d0 *= 1.45; d1 *= 1.45;
  const dx = Math.sin(ry), dz = Math.cos(ry); const sx = Math.cos(ry), sz = -Math.sin(ry);
  cam(lt, d, V(x + dx * d0 + sx * side, cy, z + dz * d0 + sz * side), V(x + dx * d1 + sx * side, cy, z + dz * d1 + sz * side), V(x, ay, z), V(x, ay, z), fov);
}
const RV = (x, y, z) => V(RX + x, y, z);
const S = [];
const shot = (s, f) => S.push({ s, f });
const badge = (txt, col, t0) => { fx.badge = { txt, col, t0 }; };
// paseantes por la acera norte
function walkers(t, n = 7, a = null) { for (let i = 0; i < n; i++) { const c = crowd[i]; const x = -14 + i * 3.1 + t * 1.3 + (i % 2) * 0.6, z = -5.2 - (i % 2) * 1.0;
  put(c, x, 0.3, z, Math.PI / 2, 'walk', ['happy', 'smile', 'meh', 'happy'][i % 4], t + i * 0.3); if (a) fade(c, a(i)); } }
const crowdPos = i => { const a = (i / 11) * Math.PI * 0.9 + 0.05 * Math.PI; const r = 8 + (i % 3) * 2.6; return [80 + Math.cos(a) * r * (i % 2 ? 1 : -1) * 0.95, 9 + Math.sin(a) * r * 0.5]; };
function crowdPlaza(t, face, ps, look = null, a = null) {
  crowd.forEach((c, i) => { const [x, z] = crowdPos(i); const ry = look ? facing(x, z, look[0], look[1]) : Math.PI + (i % 5 - 2) * 0.1;
    put(c, x, 0.3, z, ry, typeof ps === 'function' ? ps(i) : ps, typeof face === 'function' ? face(i) : face, t + i * 0.37); if (a) fade(c, a(i, t)); });
}
const ghostA = (i, t) => 0.22 + 0.4 * ((i * 37) % 10) / 10 + 0.06 * Math.sin(t * 3 + i);
const handsA = (ch, a) => { fade(ch.armL, a); fade(ch.armR, a); };
const rosaPut = (glasses, x, y, z, ry, ps, face, t) => put(glasses ? rosa : rosaNo, x, y, z, ry, ps, face, t);

// ================= PLANOS =================
// 0 · en este pueblo, si alguien olvida tu nombre...
shot(0, (lt, d, t) => { setSky('day'); walkers(t);
  cam(lt, d, V(-2, 9, 9), V(-1, 5.5, 6.5), V(-4, 2.4, -5), V(-2, 2.8, -5), 55); badge('SI OLVIDAN TU NOMBRE...', '#ffd23f', WT(0, 'olvida')); });
// 1 · ...desapareces
shot(WT(0, 'desapareces') - 0.15, (lt, d, t) => { setSky('day'); const ry = 0.25; put(crowd[2], 2, 0.3, -5.6, ry, 'scared', 'shock', t); fade(crowd[2], 1 - Ez.io(clamp((lt - 0.25) / 0.8)));
  badge('...DESAPARECES', '#ffffff', t - lt + 0.1); fx.pop = t - lt + 0.3; faceCam(lt, d, crowd[2], 2, 0.3, -5.6, ry, 4.6, 3.8, 0, 50, -1.0); });
// 2 · por eso todos llevan su nombre en la camiseta
shot(LS(1), (lt, d, t) => { setSky('day'); walkers(t + 3);
  cam(lt, d, V(12, 3.2, -1.5), V(13, 3.0, -1.8), V(2, 2.4, -5.8), V(4, 2.4, -5.8), 50, Ez.lin); });
// 3 · camiseta (detalle)
shot(WT(1, 'camiseta') - 0.3, (lt, d, t) => { setSky('day'); put(crowd[3], 0, 0.3, -5.5, 0.1, 'idle', 'happy', t); put(crowd[4], 2.2, 0.3, -5.8, -0.2, 'hips', 'smile', t);
  fx.pop = WT(1, 'camiseta'); cam(lt, d, V(1.1, 3.0, 0.2), V(1.1, 2.9, -0.6), V(1.1, 2.6, -5.6), V(1.1, 2.6, -5.6), 50, Ez.out); });
// 4 · los bebés...
const pramAt = (x, z, ry) => { pram.visible = true; pram.position.set(x, 0.3, z); pram.rotation.y = ry; put(hugo, 0, 0, 0, 0, 'idle', 'happy', 0);
  hugo.g.position.set(x + Math.sin(ry) * 0.6, 1.78, z + Math.cos(ry) * 0.6); hugo.g.rotation.set(-Math.PI / 2, 0, 0); hugo.g.rotateOnWorldAxis(V(0, 1, 0), ry); };
shot(LS(2), (lt, d, t) => { setSky('day'); const x = -6 + lt * 1.3; pramAt(x + 2.0, -5.2, Math.PI / 2); put(mari, x, 0.3, -5.2, Math.PI / 2, 'hold', 'happy', t);
  hugo.armL.rotation.z = -0.6 + Math.sin(t * 5) * 0.3; hugo.armR.rotation.z = 0.6 - Math.sin(t * 5) * 0.3;
  cam(lt, d, V(x + 6, 4.6, 1.5), V(x + 5, 4.0, 0.8), V(x + 1.5, 1.6, -5.2), V(x + 1.6, 1.6, -5.2), 50); });
// 5 · pegatina en la frente
shot(WT(2, 'pegatina') - 0.25, (lt, d, t) => { setSky('day'); pramAt(0, -5.2, 0); hugo.armL.rotation.z = -0.6 + Math.sin(t * 5) * 0.3; hugo.armR.rotation.z = 0.6 - Math.sin(t * 5) * 0.3; hugo.setFace(lt > 0.6 ? 'grin' : 'happy');
  fx.ding = WT(2, 'pegatina'); badge('HUGO', '#fff27a', WT(2, 'frente'));
  cam(lt, d, V(0, 4.4, -3.6), V(0, 3.9, -4.1), V(0, 1.9, -5.8), V(0, 1.9, -5.8), 40, Ez.out); });
// 6 · el cartero...
shot(LS(3), (lt, d, t) => { setSky('day'); const x = 9 + lt * 1.6; put(manolo, x, 0.3, -5.4, Math.PI / 2, 'walk', 'happy', t);
  cam(lt, d, V(x + 5.5, 3.5, -0.5), V(x + 4.5, 3.4, -1.0), V(x, 2.8, -5.4), V(x + 0.4, 2.9, -5.4), 50); });
// 7 · ...se lo tatuó en la calva
shot(WT(3, 'tatuo') - 0.1, (lt, d, t) => { setSky('day'); put(manolo, 14, 0.3, -5.4, 0.3, 'idle', 'smile', t); manolo.headG.rotation.x = 0.35;
  fx.pop = WT(3, 'calva'); badge('POR SI ACASO', '#ffffff', WT(3, 'por'));
  cam(lt, d, V(14.8, 7.6, -2.6), V(14.6, 7.1, -3.1), V(14, 3.9, -5.6), V(14, 3.9, -5.6), 45); });
// 8 · y Paco lleva su nombre en luces de neón
shot(LS(4), (lt, d, t) => { setSky('evening'); const x = 26 + lt * 1.1; put(paco, x, 0.3, -5.4, Math.PI / 2, 'walk', 'happy', t); fade(paco, 0.55);
  badge('LUCES DE NEÓN', '#ff8ad8', WT(4, 'neon'));
  cam(lt, d, V(x + 7, 4.0, 3.0), V(x + 5.5, 4.4, 1.5), V(x, 4.2, -5.4), V(x + 0.5, 4.8, -5.4), 50); });
// 9 · porque su mujer tiene muy mala memoria
shot(WT(4, 'porque') - 0.1, (lt, d, t) => { setSky('evening'); put(paco, 31, 0.3, -5.6, 0.5, 'idle', 'happy', t); fade(paco, 0.55); put(carmen, 34, 0.3, -5.2, -0.7, 'shrug', 'meh', t);
  badge('MALA MEMORIA', '#ffffff', WT(4, 'memoria') - 0.2);
  cam(lt, d, V(33.6, 4.4, 4.2), V(33.0, 4.2, 3.2), V(32.6, 4.0, -5.4), V(32.6, 4.2, -5.4), 50); });
// 10 · ya es medio transparente
shot(LS(5) - 0.05, (lt, d, t) => { setSky('evening'); const ry = 0.2; put(paco, 31, 0.3, -5.6, ry, 'shrug', 'sad', t); fade(paco, 0.55 - 0.15 * Ez.io(clamp(lt / d)));
  fx.boom = WT(5, 'transparente'); faceCam(lt, d, paco, 31, 0.3, -5.6, ry, 4.4, 3.8, 0, 50, -0.6); });
// 11 · yo me llamo Leo
shot(LS(6) - 0.05, (lt, d, t) => { setSky('day'); put(kid, 0, 0.3, -5.6, 0, 'wave', 'happy', t); badge('LEO', '#ff6b6b', WT(6, 'leo'));
  faceCam(lt, d, kid, 0, 0.3, -5.6, 0, 4.0, 3.3, 0, 50, -0.9); });
// 12 · y quien mejor se sabe mi nombre es mi abuela Rosa
shot(WT(6, 'quien') - 0.15, (lt, d, t) => { setSky('day'); put(kid, RX + 1.0, 0.05, -4.6, -0.5, 'idle', 'happy', t); rosaPut(true, RX - 1.0, 0.05, -4.8, 0.5, 'wave', 'happy', t);
  badge('ABUELA ROSA', '#ffe27a', WT(6, 'abuela'));
  cam(lt, d, RV(0.4, 3.4, 4.0), RV(0, 3.1, 2.8), RV(0, 2.6, -4.7), RV(0, 2.7, -4.7), 50); });
// 13 · rosa (cara)
shot(WT(6, 'rosa') - 0.12, (lt, d, t) => { setSky('day'); rosaPut(true, RX - 1.0, 0.05, -4.8, 0.3, 'hips', 'happy', t); fx.pop = WT(6, 'rosa');
  faceCam(lt, d, rosa, RX - 1.0, 0.05, -4.8, 0.3, 3.4, 2.9, 0, 46, -0.5); });
// 14 · pero este invierno empezó a olvidar cosas
shot(LS(7), (lt, d, t) => { setSky('morning', [100, 500]); snowAt(t, 0, -4); rosaPut(true, 0, 0.0, -8.6, 0, 'idle', 'meh', t);
  badge('INVIERNO', '#bfe6ff', LS(7) + 0.3);
  cam(lt, d, V(2.5, 7, 9), V(1.5, 5, 5), V(0, 3.0, -9), V(0, 2.4, -9), 50); });
// 15 · empezó a olvidar cosas (cara)
shot(WT(7, 'olvidar') - 0.2, (lt, d, t) => { setSky('morning', [100, 500]); snowAt(t, 0, -4); rosaPut(true, 0, 0.0, -8.6, 0.2, 'shrug', 'meh', t);
  faceCam(lt, d, rosa, 0, 0, -8.6, 0.2, 3.6, 3.0, 0.3, 46, -0.6); });
// 16 · las llaves (en su mano)
shot(WT(7, 'las') - 0.1, (lt, d, t) => { setSky('day'); rosaPut(false, RX - 2, 0.05, -5, 0.6 + Math.sin(t * 3) * 0.4, 'point', 'meh', t);
  badge('¿LAS LLAVES?', '#ffd23f', WT(7, 'llaves')); fx.pop = WT(7, 'llaves');
  cam(lt, d, RV(0.5, 4.4, 1.5), RV(0.2, 4.2, 0.8), RV(-2, 3.8, -5), RV(-2, 4.0, -5), 48); });
// 17 · las gafas (las lleva puestas)
shot(WT(7, 'las', 2) - 0.1, (lt, d, t) => { setSky('day'); const ry = Math.sin(t * 2.5) * 0.5; rosaPut(true, RX - 2, 0.05, -5, ry, 'shrug', 'meh', t);
  badge('¿LAS GAFAS?', '#ffd23f', WT(7, 'gafas')); fx.pop = WT(7, 'gafas');
  faceCam(lt, d, rosa, RX - 2, 0.05, -5, 0, 3.0, 2.6, 0, 46, -0.4); });
// 18 · qué día es hoy
shot(WT(7, 'que') - 0.1, (lt, d, t) => { setSky('day'); rosaPut(true, RX - 4.5, 0.05, -4.4, -1.2, 'idle', 'meh', t); rosa.headG.rotation.z = 0.2;
  badge('¿QUÉ DÍA ES HOY?', '#ffd23f', WT(7, 'que'));
  cam(lt, d, RV(0.5, 4.2, -1.0), RV(-0.3, 4.1, -1.5), RV(-7.6, 3.9, -5), RV(-7.6, 4.0, -5), 46); });
// 19 · una mañana me miró y dijo:
shot(LS(8) - 0.05, (lt, d, t) => { setSky('day'); const x = RX + 3.5 - Math.min(lt, 0.8) * 1.5; put(kid, x, 0.05, -2.6, facing(x, -2.6, RX - 1, -5), lt < 0.8 ? 'walk' : 'wave', 'happy', t);
  const ry = facing(RX - 1, -5, x, -2.6) * Ez.io(clamp(lt / 0.9)); rosaPut(true, RX - 1, 0.05, -5, ry, 'idle', 'meh', t);
  cam(lt, d, RV(-4.6, 3.9, -7.2), RV(-4.3, 3.7, -6.8), RV(1.5, 2.4, -2.6), RV(1.5, 2.4, -2.6), 50); });
// 20 · ¿Y tú quién eres, guapo?
shot(LS(9) - 0.1, (lt, d, t) => { setSky('day'); const ry = facing(RX - 1, -5, RX + 2, -2.6); rosaPut(true, RX - 1, 0.05, -5, ry, 'idle', 'innocent', t);
  faceCam(lt, d, rosa, RX - 1, 0.05, -5, ry, 3.0, 2.5, 0, 45, -0.4); });
// 21 · mis manos se volvieron transparentes
shot(LS(10) - 0.05, (lt, d, t) => { setSky('day'); const ry = facing(RX + 2, -2.6, RX - 1, -5); put(kid, RX + 2, 0.05, -2.6, ry, 'hold', lt > 0.5 ? 'shock' : 'meh', t);
  handsA(kid, 1 - 0.8 * Ez.io(clamp((lt - 0.2) / 0.9))); fx.boom = WT(10, 'transparentes');
  badge('¡TRANSPARENTES!', '#bfe6ff', WT(10, 'transparentes'));
  const sd = ry + 1.2; faceCam(lt, d, kid, RX + 2, 0.05, -2.6, sd, 3.0, 2.6, 0, 50, -1.0); });
// 22 · salí corriendo a la plaza
shot(LS(11), (lt, d, t) => { setSky('day'); const x = 50 + lt * 7; put(kid, x, 0.02, 0.5, Math.PI / 2, 'run', 'scared', t); handsA(kid, 0.2);
  cam(lt, d, V(x + 7, 2.4, 4.5), V(x + 7.5, 2.6, 4.0), V(x, 2.0, 0.5), V(x + 1, 2.2, 0.5), 50, Ez.lin); });
// 23 · y no era el único
shot(WT(11, 'no') - 0.1, (lt, d, t) => { setSky('day'); crowdPlaza(t, i => i % 2 ? 'shock' : 'scared', 'hold', [80, 0], ghostA);
  put(kid, 77.5, 0.3, 14, 0.15, 'hold', 'shock', t); handsA(kid, 0.2);
  cam(lt, d, V(79, 8, 27), V(78.8, 7.2, 25), V(78.5, 1.6, 10), V(78.5, 1.6, 10), 52); });
// 24 · medio pueblo se estaba borrando
shot(LS(12), (lt, d, t) => { setSky('day'); crowdPlaza(t, 'scared', 'scared', [80, 0], ghostA); put(kid, 80, 0.3, 4.2, Math.PI, 'hold', 'shock', t); handsA(kid, 0.2);
  badge('SE ESTÁN BORRANDO', '#bfe6ff', WT(12, 'borrando'));
  cam(lt, d, V(80, 24, 34), V(80, 18, 28), V(80, 0, 6), V(80, 0, 6), 50); });
// 25 · porque la abuela conoce a todo el mundo
shot(WT(12, 'porque') - 0.05, (lt, d, t) => { setSky('day'); const x = -6 + lt * 1.2; rosaPut(true, x, 0.3, -5.2, Math.PI / 2, 'walk', 'happy', t);
  [0, 1, 3, 4, 5].forEach((ci, k) => { const c = crowd[ci]; const cx = x + 2.5 + k * 2.2, cz = k % 2 ? -6.4 : -4.2; put(c, cx, 0.3, cz, facing(cx, cz, x, -5.2), 'wave', 'happy', t + k); });
  badge('CONOCE A TODOS', '#ffe27a', WT(12, 'conoce'));
  cam(lt, d, V(x + 3, 6.5, 9), V(x + 3, 5.8, 7.6), V(x + 2.5, 2.2, -5.2), V(x + 2.5, 2.3, -5.2), 52); });
// 26 · no hay nada que hacer
shot(LS(13) - 0.1, (lt, d, t) => { setSky('day'); put(mayor, 80, 0.3, -12, 0, 'shrug', 'meh', t); fade(mayor, 0.5);
  faceCam(lt, d, mayor, 80, 0.3, -12, 0, 4.6, 4.0, 0, 48, -0.6); });
// 27 · pero yo tuve una idea
shot(LS(14) - 0.08, (lt, d, t) => { setSky('day'); put(kid, 80, 0.3, 4.2, 0, 'point', 'determined', t); handsA(kid, 0.2); fx.ding = WT(14, 'idea'); badge('¡UNA IDEA!', '#ffd23f', WT(14, 'idea'));
  faceCam(lt, d, kid, 80, 0.3, 4.2, 0, 3.2, 2.7, 0.3, 48, -0.4); });
// 28 · esa noche pintamos el nombre de todos
const painting = (t, n) => { ground.material.map = paintTex[n]; lamp2.intensity = 10; bucket.visible = true; ground.visible = true; };
shot(LS(15), (lt, d, t) => { night(); const n = Math.min(5, Math.floor(clamp((t - WT(15, 'pintamos')) / 1.6) * 6)); painting(t, n);
  const bxp = PXX - 2.6 + n * 1.05; put(kid, bxp, 0.3, PZ - 1.9, 0, 'hold', 'determined', t); brush.visible = true; kid.armR.rotation.x = -0.9 + Math.sin(t * 9) * 0.25; handsA(kid, 0.25);
  put(amigo1, PXX - 4.2, 0.3, PZ + 0.6, Math.PI / 2, 'point', 'happy', t); put(amigo2, PXX + 4.6, 0.3, PZ - 0.6, -Math.PI / 2, 'cheer', 'happy', t);
  cam(lt, d, V(PXX + 0.5, 9.5, PZ + 5.5), V(PXX + 0.5, 8.8, PZ + 4.8), V(PXX - 0.3, 0.6, PZ - 0.6), V(PXX, 0.6, PZ - 0.6), 52); });
// 29 · en pancartas gigantes
shot(WT(15, 'pancartas') - 0.1, (lt, d, t) => { night(); banners.visible = true; fx.pop = WT(15, 'gigantes');
  cam(lt, d, V(-6, 4, 2), V(-2, 6, 2), V(-6, 5, -9.4), V(-1, 5.5, -9.4), 50); badge('PANCARTAS GIGANTES', '#ffd23f', WT(15, 'gigantes')); });
// 30 · en las fachadas
shot(LS(16), (lt, d, t) => { night(); banners.visible = true;
  cam(lt, d, V(-20, 12, 1), V(-12, 11, 0), V(-20, 4, 9.4), V(-12, 4, 9.4), 52, Ez.lin); });
// 31 · en los árboles
shot(WT(16, 'arboles') - 0.15, (lt, d, t) => { night(); banners.visible = true; fx.pop = WT(16, 'arboles');
  cam(lt, d, V(-31, 3, -1.5), V(-30, 3.6, -0.5), V(-30, 3.4, 7.5), V(-30, 3.0, 7.5), 50); });
// 32 · hasta en la torre del alcalde
shot(WT(16, 'hasta') - 0.08, (lt, d, t) => { night(); banners.visible = true; fx.boom = WT(16, 'torre');
  cam(lt, d, V(80, 6, 12), V(80, 8, 8), V(80, 14, -25), V(80, 32, -25), 55); });
// 33 · por la mañana, la abuela salió
shot(LS(17), (lt, d, t) => { setSky('morning', [200, 900]); banners.visible = true; const z = -9.6 + Math.min(lt, 1.2) * 2.4; rosaPut(false, 0, z > -7 ? 0.3 : 0, z, 0, lt < 1.2 ? 'walk' : 'idle', 'meh', t);
  cam(lt, d, V(5, 4.6, 2), V(4, 4.2, 1.2), V(0, 3.4, -8), V(0, 3.2, -7), 52); });
// 34 · se puso las gafas
shot(WT(17, 'se') - 0.05, (lt, d, t) => { setSky('morning', [200, 900]); banners.visible = true; const on = t > WT(17, 'gafas'); rosaPut(on, 0, 0.3, -6.2, 0, on ? 'idle' : 'pointFwd', on ? 'happy' : 'meh', t);
  if (!on) { rosaNo.armR.rotation.x = -2.7; rosaNo.armR.rotation.z = -0.3; } fx.ding = WT(17, 'gafas');
  faceCam(lt, d, rosa, 0, 0.3, -6.2, 0, 3.0, 2.6, 0, 45, -0.4); });
// 35 · y empezó a leer en voz alta
shot(WT(17, 'empezo') - 0.1, (lt, d, t) => { setSky('morning', [200, 900]); banners.visible = true; rosaPut(true, 0, 0.3, -5.6, Math.PI + 0.3, 'point', 'happy', t);
  cam(lt, d, V(-1.6, 4.4, -9.0), V(-1.2, 4.0, -8.2), V(4, 4.5, 9.4), V(5, 4.8, 9.4), 50); });
// 36 · Paco (vuelve)
shot(WT(18, 'paco') - 0.08, (lt, d, t) => { setSky('morning', [200, 900]); banners.visible = true; const a = 0.4 + 0.6 * Ez.io(clamp(lt / 0.35)); const ry = Math.PI;
  put(paco, 6, 0.3, 4.4, ry, a > 0.9 ? 'cheer' : 'idle', a > 0.9 ? 'grin' : 'shock', t); fade(paco, a); fx.pop = WT(18, 'paco');
  cam(lt, d, V(6.4, 3.6, -1.0), V(6.3, 3.5, -0.5), V(6, 3.6, 4.4), V(6, 3.8, 4.4), 50); });
// 37 · Lucía (vuelve)
shot(WT(18, 'lucia') - 0.08, (lt, d, t) => { setSky('morning', [200, 900]); banners.visible = true; const a = 0.3 + 0.7 * Ez.io(clamp(lt / 0.35));
  put(lucia, -30, 0.3, 5.0, Math.PI, a > 0.9 ? 'cheer' : 'idle', a > 0.9 ? 'happy' : 'shock', t); fade(lucia, a); fx.pop = WT(18, 'lucia');
  cam(lt, d, V(-30.3, 2.7, 0.0), V(-30.2, 2.6, 0.5), V(-30, 2.6, 5.5), V(-30, 2.9, 5.5), 50); });
// 38 · Leo... (lee su nombre)
shot(WT(18, 'leo') - 0.08, (lt, d, t) => { setSky('morning', [200, 900]); banners.visible = true; rosaPut(true, 0, 0.3, -5.6, 0, 'idle', 'meh', t); rosa.headG.rotation.x = -0.35;
  badge('LEO', '#ff6b6b', WT(18, 'leo'));
  cam(lt, d, V(1.6, 3.2, -4.5), V(1.4, 3.0, -4.9), V(-1.0, 4.9, -10.15), V(-0.6, 4.6, -10.15), 50); });
// 39 · ¡Leo! (lo reconoce)
shot(WT(18, 'leo', 2) - 0.1, (lt, d, t) => { setSky('morning', [200, 900]); banners.visible = true; rosaPut(true, 0, 0.3, -5.6, Math.PI / 2 - 0.4, 'armsUp', 'shock', t);
  put(kid, 2.5, 0.3, -5.6, -Math.PI / 2 + 0.4, 'idle', 'happy', t); const a = 0.25 + 0.75 * Ez.io(clamp(lt / 0.5)); handsA(kid, a); fade(kid.body, 1); fx.boom = WT(18, 'leo', 2);
  cam(lt, d, V(1.3, 3.3, 2.4), V(1.25, 3.2, 1.6), V(1.25, 2.4, -5.6), V(1.25, 2.4, -5.6), 50); });
// 40 · ¡mi nieto! (abrazo)
shot(WT(18, 'mi') - 0.08, (lt, d, t) => { setSky('morning', [200, 900]); banners.visible = true; const ry = facing(0, -5.6, 1.2, -4.6); rosaPut(true, 0, 0.3, -5.6, ry, 'hold', 'grin', t);
  put(kid, 1.2, 0.3, -4.6, facing(1.2, -4.6, 0, -5.6), 'hold', 'grin', t);
  cam(lt, d, V(3.4, 3.2, -1.2), V(3.0, 3.1, -1.8), V(0.6, 2.6, -5.1), V(0.6, 2.6, -5.1), 50); });
// 41 · y volví a tener manos
shot(LS(19) - 0.05, (lt, d, t) => { setSky('morning', [200, 900]); banners.visible = true; put(kid, 1.2, 0.3, -4.6, 0.3, 'hold', 'grin', t); kid.armL.rotation.x = kid.armR.rotation.x = -1.3 + Math.sin(t * 6) * 0.15;
  fx.ding = WT(19, 'manos'); badge('¡MANOS!', '#7ee0a0', WT(19, 'manos'));
  faceCam(lt, d, kid, 1.2, 0.3, -4.6, 0.3, 4.0, 3.4, 0, 50, -1.0); });
// 42 · ahora la abuela lee el pueblo entero cada mañana
shot(LS(20), (lt, d, t) => { setSky('day'); banners.visible = true; const x = -10 + lt * 1.3; rosaPut(true, x, 0.3, -5.2, Math.PI / 2, 'walk', 'happy', t);
  [0, 3, 5, 7, 9].forEach((ci, k) => { const c = crowd[ci]; const cx = x + 4 + k * 3.2, cz = k % 2 ? -6.4 : 4.6; put(c, cx, 0.3, cz, facing(cx, cz, x, -5.2), 'wave', 'happy', t + k); });
  cam(lt, d, V(x - 4, 44, 30), V(x + 2, 38, 26), V(x + 4, 1, -2), V(x + 6, 1, -2), 52); });
// 43 · dice que es su libro favorito
shot(WT(20, 'dice') - 0.1, (lt, d, t) => { setSky('day'); banners.visible = true; rosaPut(true, 6, 0.3, -5.4, 0.25, 'hips', 'happy', t); badge('SU LIBRO FAVORITO', '#ffe27a', WT(20, 'libro'));
  faceCam(lt, d, rosa, 6, 0.3, -5.4, 0.25, 4.2, 3.4, 0, 50, -0.5); });
// 44 · dale like y suscríbete
shot(LS(21), (lt, d, t) => { setSky('day'); banners.visible = true; put(kid, 0, 0.3, -6.0, 0, 'wave', 'happy', t); fx.sub = WT(21, 'suscribete');
  cam(lt, d, V(0, 2.9, -0.6), V(0, 2.9, -1.4), V(0, 2.5, -6.0), V(0, 2.5, -6.0), 50); });
// 45 · y deja tu nombre en los comentarios, por si acaso
shot(WT(21, 'deja') - 0.2, (lt, d, t) => { setSky('day'); banners.visible = true; put(kid, 0.4, 0.3, -6.1, -0.15, 'pointFwd', t > WT(21, 'por') ? 'wink' : 'smug', t);
  badge('TU NOMBRE EN COMENTARIOS', '#ffd23f', WT(21, 'nombre')); fx.boom = WT(21, 'acaso');
  cam(lt, d, V(-0.4, 3.3, -0.8), V(-0.3, 3.3, -1.6), V(0.4, 3.0, -6.1), V(0.4, 3.1, -6.1), 48); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);

// ---------- subtítulos ----------
const KEY = new Set(['pueblo', 'olvida', 'nombre', 'desapareces', 'camiseta', 'bebes', 'pegatina', 'frente', 'cartero', 'calva', 'paco', 'neon', 'memoria', 'transparente', 'transparentes', 'leo', 'abuela', 'rosa', 'invierno', 'olvidar', 'llaves', 'gafas', 'hoy', 'guapo', 'manos', 'plaza', 'unico', 'borrando', 'nada', 'idea', 'noche', 'pancartas', 'gigantes', 'fachadas', 'arboles', 'torre', 'manana', 'leer', 'lucia', 'nieto', 'entero', 'libro', 'favorito', 'like', 'suscribete', 'comentarios']);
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
  chars.forEach(c => { c.g.visible = false; c.body.rotation.set(0, 0, 0); c.body.position.set(0, 0, 0); c.headG.rotation.set(0, 0, 0); });
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon', 'tinySign', 'tooth']) if (props[k]) props[k].visible = false;
  ALPHA.clear(); banners.visible = false; banners.traverse(m => { if (m.isMesh && m.material.emissiveMap) m.material.emissiveIntensity = 0; }); snow.visible = false; pram.visible = false; brush.visible = false; ground.visible = false; bucket.visible = false; lamp2.intensity = 0; fill.intensity = 0;
  tower.set(0); shake = 0; fx = {}; camera.far = 30000;
}
function applyAlpha() { chars.forEach(c => setAlpha(c.g, 1)); setAlpha(pram, 1); for (const [o, a] of ALPHA) setAlpha(o.g || o, a); }
window.renderAt = (t, q = 0.9) => {
  reset(); const s = S.find(s => t >= s.s && t < s.e) || S[S.length - 1];
  s.f(t - s.s, s.e - s.s, t); applyAlpha();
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
