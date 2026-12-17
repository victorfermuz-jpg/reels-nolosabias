// Mundo 3D de bloques: personajes, casas, torre, pueblo
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export const scene = new THREE.Scene();

// ---------- utilidades ----------
let seed = 7;
export function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, metalness: 0, ...o });
function box(w, h, d, m, r = 0) {
  const g = r > 0 ? new RoundedBoxGeometry(w, h, d, 2, r) : new THREE.BoxGeometry(w, h, d);
  const me = new THREE.Mesh(g, m); me.castShadow = true; me.receiveShadow = true; return me;
}
function canvasTex(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

// ---------- caras ----------
const faceCache = {};
export function faceTex(name, opt = {}) {
  const key = name + (opt.hero ? 'h' : '') + (opt.mustache ? 'm' : '') + (opt.lashes ? 'l' : '') + (opt.old ? 'o' : '');
  if (faceCache[key]) return faceCache[key];
  const t = canvasTex(256, 256, (g) => {
    g.lineCap = 'round'; g.lineJoin = 'round';
    const K = '#1d1d1f';
    const eye = (x, y, rx = 13, ry = 19) => { g.fillStyle = K; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(x - 4, y - 7, 4.5, 0, 7); g.fill(); };
    const closed = (x, y, up = true) => { g.strokeStyle = K; g.lineWidth = 9; g.beginPath();
      if (up) g.arc(x, y + 8, 15, Math.PI * 1.15, Math.PI * 1.85); else g.arc(x, y - 8, 15, Math.PI * 0.15, Math.PI * 0.85); g.stroke(); };
    const brow = (x, y, a) => { g.strokeStyle = K; g.lineWidth = 9; g.beginPath();
      g.moveTo(x - 18, y + a); g.lineTo(x + 18, y - a); g.stroke(); };
    const L = 92, R = 164, EY = 112;
    const cheeks = () => { g.fillStyle = 'rgba(255,120,140,0.35)'; g.beginPath(); g.ellipse(64, 150, 16, 10, 0, 0, 7); g.fill();
      g.beginPath(); g.ellipse(192, 150, 16, 10, 0, 0, 7); g.fill(); };
    const smile = (w = 34, y = 155, d = 22) => { g.strokeStyle = K; g.lineWidth = 9; g.beginPath(); g.moveTo(128 - w, y);
      g.quadraticCurveTo(128, y + d * 2, 128 + w, y); g.stroke(); };
    const frown = (w = 26, y = 172) => { g.strokeStyle = K; g.lineWidth = 9; g.beginPath(); g.moveTo(128 - w, y);
      g.quadraticCurveTo(128, y - 34, 128 + w, y); g.stroke(); };
    const openMouth = (w, h, y = 162) => { g.fillStyle = '#3a1010'; g.beginPath(); g.ellipse(128, y, w, h, 0, 0, 7); g.fill();
      g.fillStyle = '#e8566a'; g.beginPath(); g.ellipse(128, y + h * 0.5, w * 0.6, h * 0.35, 0, 0, 7); g.fill(); };
    if (opt.hero && name === 'happy') name = 'grin';
    switch (name) {
      case 'grin': eye(L, EY - 4, 12, 17); eye(R, EY - 4, 12, 17); g.fillStyle = '#2a1010'; g.beginPath(); g.moveTo(84, 142); g.lineTo(172, 142); g.quadraticCurveTo(170, 214, 128, 216); g.quadraticCurveTo(86, 214, 84, 142); g.fill();
        g.fillStyle = '#e8566a'; g.beginPath(); g.ellipse(128, 198, 26, 13, 0, 0, 7); g.fill();
        g.fillStyle = 'rgba(255,110,130,0.55)'; g.beginPath(); g.ellipse(58, 148, 20, 14, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(198, 148, 20, 14, 0, 0, 7); g.fill(); break;
      case 'happy': eye(L, EY); eye(R, EY); smile(); cheeks(); break;
      case 'smile': closed(L, EY); closed(R, EY); smile(36, 150, 26); cheeks(); break;
      case 'blink': closed(L, EY + 6, false); closed(R, EY + 6, false); smile(); cheeks(); break;
      case 'sad': eye(L, EY + 4); eye(R, EY + 4); brow(L, 80, -8); brow(R, 80, 8); frown(); break;
      case 'angry': eye(L, EY + 6, 12, 14); eye(R, EY + 6, 12, 14); brow(L, 86, 12); brow(R, 86, -12); frown(30, 176); break;
      case 'shock': g.fillStyle = '#fff'; g.strokeStyle = K; g.lineWidth = 6;
        for (const x of [L, R]) { g.beginPath(); g.arc(x, EY, 24, 0, 7); g.fill(); g.stroke(); g.fillStyle = K; g.beginPath(); g.arc(x, EY, 9, 0, 7); g.fill(); g.fillStyle = '#fff'; }
        brow(L, 72, -6); brow(R, 72, 6); openMouth(18, 24, 172); break;
      case 'scared': g.fillStyle = '#fff'; g.strokeStyle = K; g.lineWidth = 6;
        for (const x of [L, R]) { g.beginPath(); g.arc(x, EY, 20, 0, 7); g.fill(); g.stroke(); g.fillStyle = K; g.beginPath(); g.arc(x, EY + 2, 6, 0, 7); g.fill(); g.fillStyle = '#fff'; }
        brow(L, 76, -10); brow(R, 76, 10);
        g.strokeStyle = K; g.lineWidth = 7; g.beginPath(); g.moveTo(92, 170);
        for (let i = 0; i < 6; i++) g.lineTo(98 + i * 12, i % 2 ? 162 : 176); g.stroke();
        g.fillStyle = '#7cc8ff'; g.beginPath(); g.moveTo(206, 60); g.quadraticCurveTo(222, 92, 206, 100); g.quadraticCurveTo(190, 92, 206, 60); g.fill(); break;
      case 'smug': g.strokeStyle = K; g.lineWidth = 9;
        for (const x of [L, R]) { g.beginPath(); g.moveTo(x - 17, EY); g.lineTo(x + 17, EY); g.stroke();
          g.fillStyle = K; g.beginPath(); g.arc(x, EY + 2, 10, 0, Math.PI); g.fill(); }
        g.beginPath(); g.moveTo(100, 160); g.quadraticCurveTo(140, 178, 168, 146); g.stroke(); break;
      case 'meh': g.strokeStyle = K; g.lineWidth = 9;
        for (const x of [L, R]) { g.beginPath(); g.moveTo(x - 16, EY - 4); g.lineTo(x + 16, EY - 4); g.stroke(); g.fillStyle = K; g.beginPath(); g.arc(x, EY + 2, 9, 0, Math.PI); g.fill(); }
        g.beginPath(); g.moveTo(100, 166); g.lineTo(156, 162); g.stroke(); break;
      case 'shout': closed(L, EY - 4, false); closed(R, EY - 4, false); brow(L, 78, 10); brow(R, 78, -10);
        g.fillStyle = '#3a1010'; g.beginPath(); g.moveTo(88, 146); g.lineTo(168, 146); g.quadraticCurveTo(166, 206, 128, 208); g.quadraticCurveTo(90, 206, 88, 146); g.fill();
        g.fillStyle = '#fff'; g.fillRect(96, 146, 64, 12); g.fillStyle = '#e8566a'; g.beginPath(); g.ellipse(128, 194, 22, 10, 0, 0, 7); g.fill(); break;
      case 'determined': eye(L, EY + 4, 12, 15); eye(R, EY + 4, 12, 15); brow(L, 84, 8); brow(R, 84, -8);
        g.strokeStyle = K; g.lineWidth = 9; g.beginPath(); g.moveTo(104, 160); g.quadraticCurveTo(128, 172, 152, 160); g.stroke(); break;
      case 'wink': eye(L, EY); closed(R, EY); g.fillStyle = '#3a1010'; g.beginPath(); g.moveTo(92, 150); g.quadraticCurveTo(128, 210, 164, 150); g.closePath(); g.fill();
        g.fillStyle = '#fff'; g.fillRect(98, 150, 60, 9); cheeks(); break;
      case 'innocent': g.strokeStyle = K; g.lineWidth = 8; eye(L, EY, 11, 16); eye(R, EY, 11, 16);
        g.beginPath(); g.moveTo(110, 158); g.quadraticCurveTo(128, 170, 146, 158); g.stroke(); cheeks(); break;
    }
    if (opt.lashes) { g.strokeStyle = '#1d1d1f'; g.lineWidth = 5; for (const x of [L, R]) { g.beginPath(); g.moveTo(x + 12, EY - 18); g.lineTo(x + 22, EY - 26); g.stroke(); } }
    if (opt.mustache) { g.fillStyle = '#3b2a1e'; g.beginPath(); g.moveTo(128, 140);
      g.bezierCurveTo(100, 126, 70, 140, 64, 160); g.bezierCurveTo(90, 150, 110, 156, 128, 150);
      g.bezierCurveTo(146, 156, 166, 150, 192, 160); g.bezierCurveTo(186, 140, 156, 126, 128, 140); g.fill(); }
    if (opt.old) { g.strokeStyle = 'rgba(90,60,40,0.45)'; g.lineWidth = 3; g.beginPath(); g.arc(70, 116, 10, 1.2, 2.4); g.stroke(); g.beginPath(); g.arc(186, 116, 10, 0.7, 1.9); g.stroke();
      g.strokeStyle = '#555'; g.lineWidth = 4; g.beginPath(); g.arc(L, EY, 26, 0, 7); g.stroke(); g.beginPath(); g.arc(R, EY, 26, 0, 7); g.stroke(); g.beginPath(); g.moveTo(L + 26, EY); g.lineTo(R - 26, EY); g.stroke(); }
  });
  faceCache[key] = t; return t;
}

// ---------- personajes ----------
const SKIN = '#f6c99a';
export const chars = [];
export function makeChar(o) {
  const g = new THREE.Group(); g.scale.setScalar(o.scale || 0.75);
  const body = new THREE.Group(); g.add(body);
  const shirt = o.hero ? new THREE.MeshStandardMaterial({ map: heroTex('torso'), roughness: 0.8 }) : mat(o.shirt);
  const pants = mat(o.pants || '#2f4f8f'), skin = mat(o.skin || SKIN);
  const torso = box(2, 2, 1, shirt, 0.12); torso.position.y = 3; body.add(torso);
  const mkLimb = (m, x, y, len = 2, hand = null) => {
    const p = new THREE.Group(); p.position.set(x, y, 0);
    const b = box(0.95, len, 0.95, m, 0.12); b.position.y = -len / 2; p.add(b);
    if (hand) { const h = box(0.95, 0.5, 0.95, hand, 0.12); h.position.y = -len + 0.25; p.add(h); b.scale.y = (len - 0.4) / len; b.position.y = -(len - 0.4) / 2; }
    body.add(p); return p;
  };
  const sleeve = o.coat ? mat(o.coat) : o.hero ? new THREE.MeshStandardMaterial({ map: heroTex('arm'), roughness: 0.8 }) : shirt;
  const armL = mkLimb(sleeve, -1.48, 3.95, 2, skin), armR = mkLimb(sleeve, 1.48, 3.95, 2, skin);
  const legL = mkLimb(pants, -0.5, 2, 2), legR = mkLimb(pants, 0.5, 2, 2);
  if (o.coat) { const c = box(2.15, 2.6, 1.12, mat(o.coat), 0.1); c.position.y = 2.75; body.add(c);
    const inner = box(0.7, 2, 0.05, shirt); inner.position.set(0, 3.05, 0.58); body.add(inner); }
  const headG = new THREE.Group(); headG.position.y = 4; body.add(headG);
  const head = box(1.25, 1.25, 1.25, skin, 0.28); head.position.y = 0.66; headG.add(head);
  const faceMat = new THREE.MeshBasicMaterial({ map: faceTex('happy', o), transparent: true, depthWrite: false });
  const face = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.2), faceMat); face.position.set(0, 0.62, 0.64); face.renderOrder = 2; headG.add(face);
  // pelo / sombrero
  const hc = mat(o.hairColor || '#4a3020');
  if (o.hair === 'cap') { const c = box(1.36, 0.45, 1.36, mat(o.capColor || '#2fb35a'), 0.15); c.position.y = 1.32; headG.add(c);
    const v = box(1.3, 0.12, 0.8, mat(o.capColor || '#2fb35a')); v.position.set(0, 1.12, 0.9); headG.add(v);
    const b = box(0.25, 0.18, 0.25, mat('#ffd23f')); b.position.y = 1.6; headG.add(b); }
  if (o.hair === 'short') { const h = box(1.38, 0.42, 1.38, hc, 0.15); h.position.y = 1.3; headG.add(h);
    const bk = box(1.38, 0.8, 0.3, hc, 0.1); bk.position.set(0, 0.95, -0.56); headG.add(bk); }
  if (o.hair === 'long') { const h = box(1.4, 0.45, 1.4, hc, 0.15); h.position.y = 1.32; headG.add(h);
    const bk = box(1.42, 2.2, 0.4, hc, 0.15); bk.position.set(0, 0.35, -0.55); headG.add(bk);
    for (const x of [-0.66, 0.66]) { const s = box(0.18, 1.3, 1.1, hc, 0.06); s.position.set(x, 0.7, -0.05); headG.add(s); } }
  if (o.hair === 'bun') { const h = box(1.38, 0.38, 1.38, hc, 0.15); h.position.y = 1.3; headG.add(h);
    const b = new THREE.Mesh(new THREE.SphereGeometry(0.42, 12, 10), hc); b.position.set(0, 1.62, -0.25); b.castShadow = true; headG.add(b); }
  if (o.hair === 'tophat') { const brim = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.0, 0.1, 24), mat('#1b1b22')); brim.position.y = 1.32; headG.add(brim);
    const top = new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.66, 1.3, 24), mat('#1b1b22')); top.position.y = 2.0; top.castShadow = true; headG.add(top);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.68, 0.25, 24), mat('#e0b23a', { metalness: 0.4, roughness: 0.4 })); band.position.y = 1.5; headG.add(band); }
  if (o.hero) heroExtras(body, headG, legL, legR, skin);
  // banda (alcalde / alcaldesa)
  const sash = box(0.5, 2.9, 0.08, mat(o.sashColor || '#e0b23a')); sash.rotation.z = 0.68; sash.position.set(0, 3.0, o.coat ? 0.6 : 0.54);
  sash.visible = !!o.sash; body.add(sash);
  // objeto en la mano (se rellena después)
  const handR = new THREE.Group(); handR.position.set(0, -2.0, 0.2); armR.add(handR);
  const ch = { g, body, torso, armL, armR, legL, legR, headG, faceMat, o, sash, handR, face: 'happy' };
  ch.setFace = (n) => { if (ch.face !== n) { ch.face = n; faceMat.map = faceTex(n, o); faceMat.needsUpdate = true; } };
  scene.add(g); chars.push(ch); return ch;
}

// ---------- protagonista de Victor ----------
// pelo negro alborotado, sudadera arcoíris (sin logo), mochila gris, pantalón marrón con bolsillos, zapatillas verdes
const RAIN = ['#ef3b3b', '#ff8a1c', '#ffd21f', '#3cc84a', '#1fb5a8', '#2fa8e8'];
const heroCache = {};
function heroTex(kind) {
  if (heroCache[kind]) return heroCache[kind];
  const t = canvasTex(256, 256, (g) => {
    if (kind === 'torso') {
      const w = 256 / RAIN.length; RAIN.forEach((c, i) => { g.fillStyle = c; g.fillRect(i * w, 0, w + 1, 256); });
      g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(0, 0, 256, 18);
      g.strokeStyle = '#222'; g.lineWidth = 5; g.lineCap = 'round';
      g.beginPath(); g.moveTo(108, 14); g.lineTo(104, 80); g.moveTo(148, 14); g.lineTo(152, 80); g.stroke();
      g.fillStyle = '#222'; g.fillRect(100, 78, 8, 10); g.fillRect(148, 78, 8, 10);
    } else {
      const cols = ['#2fa8e8', '#1fb5a8', '#3cc84a', '#ffd21f', '#ff8a1c', '#ef3b3b', '#ff6fae'];
      const h = 256 / cols.length; g.save(); g.translate(128, 128); g.rotate(-0.35); g.translate(-200, -200);
      cols.forEach((c, i) => { g.fillStyle = c; g.fillRect(0, 400 * i / cols.length, 400, 400 / cols.length + 2); }); g.restore();
    }
  });
  heroCache[kind] = t; return t;
}
function heroExtras(body, headG, legL, legR, skin) {
  const hair = mat('#2b2b30', { roughness: 0.55 });
  const blob = (x, y, z, sx, sy, sz, rx = 0, rz = 0) => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.5, 14, 10), hair);
    m.position.set(x, y, z); m.scale.set(sx, sy, sz); m.rotation.set(rx, 0, rz); m.castShadow = true; headG.add(m); };
  const cap = box(1.42, 0.5, 1.42, hair, 0.22); cap.position.y = 1.3; headG.add(cap);
  for (let i = 0; i < 7; i++) { const a = (i / 6 - 0.5) * 1.3; blob(Math.sin(a) * 0.62, 1.38 - Math.abs(a) * 0.15, 0.55, 0.45, 0.75, 0.4, 0.5, -a * 0.6); }
  for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; blob(Math.cos(a) * 0.45, 1.62, Math.sin(a) * 0.45 - 0.05, 0.6, 0.45, 0.6, 0, 0); }
  for (const x of [-0.7, 0.7]) blob(x, 1.05, -0.1, 0.32, 0.8, 1.1);
  blob(0, 0.95, -0.66, 1.3, 1.0, 0.45);
  // dobladillo blanco de la sudadera
  const hem = box(2.04, 0.28, 1.04, mat('#f2f2f2'), 0.08); hem.position.y = 2.12; body.add(hem);
  // mochila gris
  const gray = mat('#8b8d93', { roughness: 0.7 });
  const bag = box(1.7, 1.9, 0.75, gray, 0.25); bag.position.set(0, 3.05, -0.85); body.add(bag);
  const pocket = box(1.1, 0.7, 0.25, mat('#7a7c82'), 0.12); pocket.position.set(0, 2.6, -1.25); body.add(pocket);
  for (const x of [-0.62, 0.62]) { const st = box(0.24, 2.0, 0.1, mat('#6f7177')); st.position.set(x, 3.0, 0.53); body.add(st);
    const top = box(0.24, 0.1, 1.1, mat('#6f7177')); top.position.set(x, 4.0, 0); body.add(top);
    const buckle = box(0.3, 0.18, 0.06, mat('#222')); buckle.position.set(x, 3.3, 0.6); body.add(buckle); }
  // bolsillos del pantalón y zapatillas verdes
  const brownD = mat('#8a4419');
  for (const [leg, sx] of [[legL, -1], [legR, 1]]) {
    const pk = box(0.2, 0.6, 0.6, brownD, 0.06); pk.position.set(sx * 0.5, -1.0, 0); leg.add(pk);
    const shoe = box(1.02, 0.42, 1.2, mat('#2fc49a'), 0.12); shoe.position.set(0, -1.82, 0.1); leg.add(shoe);
    const sole = box(1.04, 0.14, 1.24, mat('#f4f4f4'), 0.05); sole.position.set(0, -2.0, 0.1); leg.add(sole);
    const lace = box(0.5, 0.06, 0.4, mat('#ffffff')); lace.position.set(0, -1.6, 0.45); leg.add(lace);
  }
}

// poses: todas dependen del tiempo t
export function pose(ch, name, t = 0, k = 1) {
  const { armL, armR, legL, legR, headG, body } = ch;
  for (const p of [armL, armR, legL, legR, headG]) p.rotation.set(0, 0, 0);
  body.position.set(0, 0, 0); body.rotation.set(0, 0, 0);
  const s = Math.sin, br = s(t * 2.2) * 0.03;
  armL.rotation.z = -0.06; armR.rotation.z = 0.06; headG.rotation.x = br; body.position.y = Math.abs(br) * 0.5;
  switch (name) {
    case 'walk': { const a = s(t * 8) * 0.7; legL.rotation.x = a; legR.rotation.x = -a; armL.rotation.x = -a * 0.8; armR.rotation.x = a * 0.8; body.position.y = Math.abs(s(t * 8)) * 0.15; break; }
    case 'run': { const a = s(t * 13) * 1.0; legL.rotation.x = a; legR.rotation.x = -a; armL.rotation.x = -a; armR.rotation.x = a; body.rotation.x = 0.15; body.position.y = Math.abs(s(t * 13)) * 0.3; break; }
    case 'wave': armR.rotation.z = 2.6 + s(t * 9) * 0.35; headG.rotation.z = s(t * 3) * 0.08; break;
    case 'wave2': armR.rotation.z = 2.6 + s(t * 9) * 0.35; armL.rotation.z = -2.6 - s(t * 9 + 1) * 0.35; break;
    case 'swear': armR.rotation.z = 2.9; armR.rotation.y = 0.0; armL.rotation.x = -1.2; armL.rotation.z = 0.5; headG.rotation.z = 0.12; break;
    case 'point': armR.rotation.x = -2.4 - s(t * 6) * 0.08; armR.rotation.z = 0.25; armL.rotation.z = -0.2; break;
    case 'pointFwd': armR.rotation.x = -1.5; break;
    case 'armsUp': armR.rotation.z = 2.5 + s(t * 10) * 0.15; armL.rotation.z = -2.5 - s(t * 10) * 0.15; headG.rotation.x = -0.15; break;
    case 'cheer': { const b = Math.abs(s(t * 7)); armR.rotation.z = 2.7 + b * 0.3; armL.rotation.z = -2.7 - b * 0.3; body.position.y = b * 0.6; break; }
    case 'hips': armR.rotation.z = 0.9; armR.rotation.x = -0.3; armL.rotation.z = -0.9; armL.rotation.x = -0.3; headG.rotation.x = 0.12; body.rotation.x = -0.04; break;
    case 'shrug': armR.rotation.z = 1.0; armR.rotation.x = -0.9; armL.rotation.z = -1.0; armL.rotation.x = -0.9; headG.rotation.z = s(t * 4) * 0.1; body.position.y = Math.abs(s(t * 4)) * 0.12; break;
    case 'hold': armR.rotation.x = -1.2; armL.rotation.x = -1.2; armR.rotation.z = -0.25; armL.rotation.z = 0.25; break;
    case 'chest': armR.rotation.x = -1.1; armR.rotation.z = -0.9; armL.rotation.z = -2.4 - s(t * 5) * 0.1; headG.rotation.x = -0.2; break;
    case 'megaphone': armR.rotation.x = -1.55; armR.rotation.z = -0.5; armL.rotation.z = -0.3 + s(t * 6) * 0.2; break;
    case 'scared': { const sh = s(t * 40) * 0.04; armL.rotation.x = -2.0; armR.rotation.x = -2.0; armL.rotation.z = 0.4; armR.rotation.z = -0.4; body.position.x = sh; body.rotation.x = 0.12; legL.rotation.z = 0.05; legR.rotation.z = -0.05; break; }
    case 'lookUp': headG.rotation.x = -0.45; armR.rotation.x = -0.2; break;
    case 'hang': armR.rotation.z = Math.PI; armL.rotation.z = -0.5 + s(t * 3) * 0.4; legL.rotation.x = s(t * 3.3) * 0.5; legR.rotation.x = -s(t * 3.3) * 0.5; headG.rotation.x = 0.25; break;
    case 'jump': { armR.rotation.z = 2.0 * k; armL.rotation.z = -2.0 * k; legL.rotation.x = -0.4 * k; legR.rotation.x = 0.3 * k; break; }
    case 'idle': default: headG.rotation.y = s(t * 0.9) * 0.08; break;
  }
}

// ---------- texturas de casa ----------
function wallTex(wall, win = '#9fd6ff', frame = '#ffffff', trim = null) {
  return canvasTex(128, 128, (g) => {
    g.fillStyle = wall; g.fillRect(0, 0, 128, 128);
    g.fillStyle = 'rgba(0,0,0,0.07)'; for (let y = 0; y < 128; y += 16) g.fillRect(0, y, 128, 2);
    if (trim) { g.fillStyle = trim; g.fillRect(0, 120, 128, 8); }
    g.fillStyle = frame; g.fillRect(34, 32, 60, 62);
    g.fillStyle = win; g.fillRect(40, 38, 48, 50);
    g.fillStyle = frame; g.fillRect(62, 38, 4, 50); g.fillRect(40, 60, 48, 4);
    g.fillStyle = 'rgba(255,255,255,0.45)'; g.beginPath(); g.moveTo(42, 40); g.lineTo(56, 40); g.lineTo(42, 56); g.fill();
    g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(30, 94, 68, 6);
  });
}
export function signTex(text, bg, fg, w = 512, h = 128, font = 900) {
  return canvasTex(w, h, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
    g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
    const lines = text.split('\n'); let sz = h * 0.62 / lines.length;
    g.font = `${font} ${sz}px Montserrat`;
    while (Math.max(...lines.map(l => g.measureText(l).width)) > w * 0.9) { sz -= 2; g.font = `${font} ${sz}px Montserrat`; }
    lines.forEach((l, i) => g.fillText(l, w / 2, h / 2 + (i - (lines.length - 1) / 2) * sz * 1.12 + 3));
  });
}
export function signMesh(text, bg, fg, w, h, pw = 512, ph = 128) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: signTex(text, bg, fg, pw, ph), roughness: 0.8 }));
  return m;
}

// ---------- casas ----------
export const houses = [];
export function makeHouse(o) {
  const g = new THREE.Group(); g.position.set(o.x, 0, o.z); g.rotation.y = o.rot || 0;
  const tex = wallTex(o.wall, o.win, o.frame, o.trim); tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  const cols = o.cols || Math.max(1, Math.round(o.w / 4.2));
  tex.repeat.set(cols, o.floors);
  const body = box(o.w, 1, o.d, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 })); g.add(body);
  const rg = new THREE.ConeGeometry(1, 1, 4); rg.rotateY(Math.PI / 4); rg.translate(0, 0.5, 0);
  const roof = new THREE.Mesh(rg, mat(o.roof || '#c94b4b', { flatShading: true })); roof.castShadow = true;
  roof.scale.set((o.w + 1.0) / Math.SQRT2, o.roofH || 2.6, (o.d + 1.0) / Math.SQRT2); g.add(roof);
  const door = box(1.6, 2.7, 0.2, mat(o.door || '#7a4a2a')); door.position.set(0, 1.35, o.d / 2 + 0.05); g.add(door);
  const knob = box(0.18, 0.18, 0.1, mat('#ffd23f')); knob.position.set(0.5, 1.3, o.d / 2 + 0.18); g.add(knob);
  const step = box(2.4, 0.3, 1.0, mat('#bdbdbd')); step.position.set(0, 0.15, o.d / 2 + 0.5); g.add(step);
  const h = { ...o, g, body, roof, tex, cols, door };
  h.set = (floors) => { const H = floors * o.fh; body.scale.y = H; body.position.y = H / 2; tex.repeat.y = floors; roof.position.y = H; h.H = H; };
  h.set(o.floors); scene.add(g); houses.push(h); return h;
}

// ---------- torre del alcalde ----------
export const tower = {};
{
  const g = new THREE.Group(); g.position.set(80, 0, -32);
  const W = 14, fh = 4.5;
  const tex = wallTex('#7b4fb3', '#ffe9a6', '#e0b23a', '#e0b23a'); tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  const body = box(W, 1, W, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.6 })); g.add(body);
  const cg = new THREE.ConeGeometry(1, 1, 4); cg.rotateY(Math.PI / 4); cg.translate(0, 0.5, 0);
  const cap = new THREE.Group(); g.add(cap);
  const rf = new THREE.Mesh(cg, mat('#e0b23a', { metalness: 0.5, roughness: 0.35, flatShading: true })); rf.scale.set((W + 1.5) / Math.SQRT2, 9, (W + 1.5) / Math.SQRT2); rf.castShadow = true; cap.add(rf);
  const pole = box(0.3, 7, 0.3, mat('#ddd')); pole.position.y = 12; cap.add(pole);
  const flag = signMesh('A', '#e0b23a', '#7b4fb3', 3.4, 2.2, 192, 128); flag.material.side = THREE.DoubleSide; flag.position.set(1.8, 14.2, 0); cap.add(flag);
  // balcón
  const balc = new THREE.Group(); g.add(balc);
  const slab = box(8, 0.6, 3.4, mat('#e0b23a', { metalness: 0.3, roughness: 0.5 })); slab.position.set(0, -0.3, W / 2 + 1.7); balc.add(slab);
  for (let i = -3.8; i <= 3.8; i += 0.95) { const b = box(0.22, 1.8, 0.22, mat('#f3f3f3')); b.position.set(i, 0.9, W / 2 + 3.3); balc.add(b); }
  const rail = box(8, 0.25, 0.35, mat('#f3f3f3')); rail.position.set(0, 1.85, W / 2 + 3.3); balc.add(rail);
  const bdoor = box(3, 4, 0.3, mat('#4a2a6a')); bdoor.position.set(0, 2, W / 2 + 0.05); balc.add(bdoor);
  // puerta y letrero de la base
  const door = box(4, 6, 0.3, mat('#4a2a6a')); door.position.set(0, 3, W / 2 + 0.1); g.add(door);
  const sign = signMesh('ALCALDÍA', '#e0b23a', '#3a1f5a', 10, 2.2); sign.position.set(0, 7.6, W / 2 + 0.2); g.add(sign);
  scene.add(g);
  Object.assign(tower, { g, body, cap, balc, tex, W, fh, base: 30, balFloor: 5 });
  tower.set = (extra) => { const F = tower.base + extra, H = F * fh; body.scale.y = H; body.position.y = H / 2; tex.repeat.set(3, F); tex.offset.y = -extra; cap.position.y = H;
    balc.position.y = (tower.balFloor + extra) * fh; tower.H = H; tower.by = balc.position.y; tower.extra = extra; };
  tower.set(0);
}

// ---------- pueblo ----------
export const props = {};
export function buildTown() {
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), mat('#7cc45a')); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(150, 8), mat('#5b5d66')); road.rotation.x = -Math.PI / 2; road.position.set(5, 0.02, 0); road.receiveShadow = true; scene.add(road);
  for (let x = -68; x < 78; x += 6) { const l = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.3), mat('#f5f5f5')); l.rotation.x = -Math.PI / 2; l.position.set(x, 0.03, 0); scene.add(l); }
  for (const z of [-5.5, 5.5]) { const sw = box(150, 0.3, 3, mat('#c9c6bf')); sw.position.set(5, 0.15, z); scene.add(sw); }
  // plaza
  const plaza = new THREE.Mesh(new THREE.CylinderGeometry(24, 24, 0.3, 48), mat('#d8cfc0')); plaza.position.set(80, 0.15, 2); plaza.receiveShadow = true; scene.add(plaza);
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(4.5, 5, 1.2, 32), mat('#bfb6a8')); ring.position.set(80, 0.6, 2); ring.castShadow = true; ring.receiveShadow = true; scene.add(ring);
  const water = new THREE.Mesh(new THREE.CylinderGeometry(4.0, 4.0, 0.2, 32), mat('#4fb3ff', { roughness: 0.2 })); water.position.set(80, 1.15, 2); scene.add(water);
  const col = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.8, 3.5, 16), mat('#bfb6a8')); col.position.set(80, 2.5, 2); col.castShadow = true; scene.add(col);
  const bowl = new THREE.Mesh(new THREE.CylinderGeometry(1.8, 1.0, 0.6, 24), mat('#bfb6a8')); bowl.position.set(80, 4.2, 2); scene.add(bowl);
  // banderines
  const flags = new THREE.Group(); scene.add(flags); props.flags = flags;
  const cols = ['#ff5a5a', '#ffd23f', '#4fb3ff', '#3ecf6a', '#ff8ad8', '#ff9f1c'];
  const poles = [[62, -8], [98, -8], [98, 14], [62, 14]];
  for (const [x, z] of poles) { const p = box(0.4, 9, 0.4, mat('#8a5a3a')); p.position.set(x, 4.5, z); flags.add(p); }
  const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.Float32BufferAttribute([-0.55, 0, 0, 0.55, 0, 0, 0, -1.1, 0], 3)); tri.computeVertexNormals();
  for (let i = 0; i < 4; i++) { const [x1, z1] = poles[i], [x2, z2] = poles[(i + 1) % 4]; const n = 22;
    for (let k = 1; k < n; k++) { const f = k / n; const m = new THREE.Mesh(tri, new THREE.MeshStandardMaterial({ color: cols[k % 6], side: THREE.DoubleSide }));
      m.position.set(x1 + (x2 - x1) * f, 8.6 - Math.sin(f * Math.PI) * 1.6, z1 + (z2 - z1) * f); m.rotation.y = Math.atan2(-(z2 - z1), x2 - x1); flags.add(m); } }
  // caja de madera
  const crateT = canvasTex(64, 64, (g) => { g.fillStyle = '#b07a45'; g.fillRect(0, 0, 64, 64); g.strokeStyle = '#7a4f28'; g.lineWidth = 6; g.strokeRect(3, 3, 58, 58); g.beginPath(); g.moveTo(3, 3); g.lineTo(61, 61); g.stroke(); });
  const crate = box(2.4, 2.0, 2.4, new THREE.MeshStandardMaterial({ map: crateT })); crate.position.set(80, 1.0, 9); scene.add(crate); props.crate = crate;
  // árboles
  const trunkM = mat('#7a5230'), leafM = [mat('#3e9e4a', { flatShading: true }), mat('#58b84f', { flatShading: true }), mat('#2f8a46', { flatShading: true })];
  const treeSpots = [];
  for (let x = -70; x < 70; x += 7) { treeSpots.push([x + rnd() * 3, -24 - rnd() * 6]); treeSpots.push([x + rnd() * 3, 24 + rnd() * 6]); }
  for (let i = 0; i < 40; i++) treeSpots.push([-90 + rnd() * 250, (rnd() < 0.5 ? -1 : 1) * (40 + rnd() * 80)]);
  for (const [x, z] of treeSpots) { const s = 0.8 + rnd() * 0.6; const t = new THREE.Mesh(new THREE.CylinderGeometry(0.35 * s, 0.45 * s, 3 * s, 6), trunkM); t.position.set(x, 1.5 * s, z); t.castShadow = true; scene.add(t);
    const l = new THREE.Mesh(new THREE.IcosahedronGeometry(2.2 * s, 0), leafM[Math.floor(rnd() * 3)]); l.position.set(x, 4.2 * s, z); l.castShadow = true; scene.add(l); }
  // colinas lejanas
  for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; const r = 520 + rnd() * 80; const h = new THREE.Mesh(new THREE.SphereGeometry(90 + rnd() * 60, 10, 6), mat(i % 2 ? '#6bb556' : '#5fa84c', { flatShading: true }));
    h.position.set(40 + Math.cos(a) * r, -40, Math.sin(a) * r); h.scale.y = 0.6; scene.add(h); }
  // nubes
  const cm = mat('#ffffff', { roughness: 1, flatShading: true, emissive: '#8a8a8a' });
  const clouds = new THREE.Group(); scene.add(clouds); props.clouds = clouds;
  const mkCloud = (x, y, z, s) => { const c = new THREE.Group(); for (let k = 0; k < 5; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry((3 + rnd() * 2.5) * s, 1), cm);
    b.position.set((k - 2) * 3.2 * s, rnd() * 1.5 * s, (rnd() - 0.5) * 3 * s); c.add(b); } c.position.set(x, y, z); clouds.add(c); return c; };
  for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2; const r = 6 + rnd() * 28; mkCloud(80 + Math.cos(a) * r, 98 + rnd() * 16, -32 + Math.sin(a) * r, 1.6 + rnd() * 1.2); }
  for (let i = 0; i < 24; i++) mkCloud(-150 + rnd() * 380, 70 + rnd() * 50, -200 + rnd() * 330, 1.5 + rnd() * 1.5);
  // estrellas
  const sp = []; for (let i = 0; i < 1500; i++) { const v = new THREE.Vector3(rnd() - 0.5, rnd() - 0.2, rnd() - 0.5).normalize().multiplyScalar(3000); sp.push(v.x, v.y, v.z); }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3));
  props.stars = new THREE.Points(sg, new THREE.PointsMaterial({ color: '#ffffff', size: 3, sizeAttenuation: false })); scene.add(props.stars);
  // luna
  const moonT = canvasTex(512, 256, (g) => { g.fillStyle = '#e9e6da'; g.fillRect(0, 0, 512, 256); for (let i = 0; i < 40; i++) { g.fillStyle = 'rgba(150,145,130,0.5)'; g.beginPath(); g.arc(rnd() * 512, rnd() * 256, 6 + rnd() * 22, 0, 7); g.fill(); } });
  const moon = new THREE.Mesh(new THREE.IcosahedronGeometry(60, 3), new THREE.MeshStandardMaterial({ map: moonT, roughness: 1, flatShading: true, emissive: '#5a5a62' })); scene.add(moon); props.moon = moon;
  // jersey feo, jarrón roto, megáfono, cartel, excavadora
  const ugly = canvasTex(64, 64, (g) => { g.fillStyle = '#8a9a2a'; g.fillRect(0, 0, 64, 64); for (let i = 0; i < 9; i++) { g.fillStyle = i % 2 ? '#c2569b' : '#6b3e1e'; g.beginPath(); g.arc(rnd() * 64, rnd() * 64, 5 + rnd() * 5, 0, 7); g.fill(); } });
  const sweater = new THREE.Group(); const sm = new THREE.MeshStandardMaterial({ map: ugly });
  const st = box(2.2, 2.0, 0.3, sm, 0.08); sweater.add(st);
  for (const x of [-1.6, 1.6]) { const s2 = box(1.1, 1.8, 0.3, sm, 0.08); s2.position.set(x, -0.2, 0); s2.rotation.z = x < 0 ? -0.5 : 0.5; sweater.add(s2); }
  scene.add(sweater); props.sweater = sweater;
  const vase = new THREE.Group(); for (let i = 0; i < 6; i++) { const p = new THREE.Mesh(new THREE.TetrahedronGeometry(0.35 + rnd() * 0.25), mat(i % 2 ? '#3f7fd9' : '#f2f2f2', { flatShading: true }));
    p.position.set((rnd() - 0.5) * 2.4, 0.2, (rnd() - 0.5) * 1.6); p.rotation.set(rnd() * 3, rnd() * 3, 0); p.castShadow = true; vase.add(p); } scene.add(vase); props.vase = vase;
  const mg = new THREE.Group(); const cone = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.25, 1.6, 16, 1, true), mat('#ff5a3c', { side: THREE.DoubleSide })); cone.rotation.x = Math.PI / 2; cone.position.z = 0.8; mg.add(cone);
  props.megaphone = mg;
  const poster = new THREE.Group(); const pm = signMesh('AQUÍ IRÁ\nLA PISCINA\nDEL ALCALDE', '#ffffff', '#d63a3a', 5, 3.8, 512, 390); pm.position.y = 4.4; pm.position.z = 0.12; poster.add(pm);
  const pb = box(5.3, 4.1, 0.2, mat('#3a3a3a')); pb.position.y = 4.4; poster.add(pb);
  for (const x of [-2, 2]) { const leg = box(0.3, 3, 0.3, mat('#3a3a3a')); leg.position.set(x, 1.4, 0); poster.add(leg); }
  scene.add(poster); props.poster = poster;
  const dz = new THREE.Group(); const yel = mat('#ffc21a');
  const dzb = box(6, 2, 3.4, yel, 0.15); dzb.position.y = 1.8; dz.add(dzb); const cab = box(3, 2.4, 3, yel, 0.15); cab.position.set(-1.2, 4, 0); dz.add(cab);
  const gl = box(2.4, 1.6, 3.05, mat('#9fd6ff', { roughness: 0.2 })); gl.position.set(-1.2, 4.2, 0); dz.add(gl);
  for (const x of [-2, 2]) for (const z of [-1.9, 1.9]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 0.8, 16), mat('#222')); w.rotation.x = Math.PI / 2; w.position.set(x, 1, z); dz.add(w); }
  const blade = box(0.4, 2.6, 4.4, mat('#9a9a9a')); blade.position.set(3.8, 1.4, 0); dz.add(blade);
  dz.traverse(m => { if (m.isMesh) m.castShadow = true; }); scene.add(dz); props.dozer = dz;
  // confeti
  const conf = new THREE.Group(); scene.add(conf); props.confetti = conf;
  const cg2 = new THREE.PlaneGeometry(0.35, 0.22);
  for (let i = 0; i < 140; i++) { const m = new THREE.Mesh(cg2, new THREE.MeshBasicMaterial({ color: cols[i % 6], side: THREE.DoubleSide })); m.userData = { x: rnd(), z: rnd(), sp: 0.6 + rnd(), ph: rnd() * 6 }; conf.add(m); }
  // letrero dentista + muela
  props.dentSign = signMesh('DENTISTA', '#ffffff', '#1a8fa0', 7, 1.6); scene.add(props.dentSign);
  const tooth = new THREE.Group(); const tw = mat('#ffffff', { roughness: 0.3 });
  const tb = box(3, 2.6, 2, tw, 0.6); tb.position.y = 2.6; tooth.add(tb);
  for (const x of [-0.8, 0.8]) { const r = box(1.0, 2.0, 1.5, tw, 0.4); r.position.set(x, 1.0, 0); r.rotation.z = x < 0 ? 0.15 : -0.15; tooth.add(r); }
  scene.add(tooth); props.tooth = tooth;
  // ventana encendida (noche)
  props.litWin = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 2.2), new THREE.MeshBasicMaterial({ color: '#ffd76a' })); scene.add(props.litWin);
}
