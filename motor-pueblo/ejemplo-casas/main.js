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
const north = [[-48, 2, '#f4d58d'], [-36, 2, '#a8d8ea'], [-24, 3, '#e8f4f8'], [-12, 2, '#c7e9b0'], [0, 1, '#f7a1c4'], [12, 2, '#9ec5ff'], [24, 8, '#ffe07a'], [36, 3, '#ffb3a7'], [48, 2, '#d3b8ff'], [-60, 3, '#ffd1a1']];
const roofs = ['#c94b4b', '#3d6fb6', '#2f8a5a', '#8a4fb3', '#d9822b'];
for (const [x, f, c] of north) {
  const o = { x, z: -13, floors: f, wall: c, fh, w: 8, d: 7, roof: roofs[Math.abs(x / 12) % 5 | 0] };
  if (x === 0) Object.assign(o, { w: 5.5, d: 5.5, fh: 3.4, roof: '#d94a4a', cols: 1 });
  if (x === -24) Object.assign(o, { w: 10, d: 8, roof: '#1a8fa0', win: '#bff3ff' });
  if (x === 24) Object.assign(o, { w: 5, d: 5, cols: 1, roof: '#d9822b' });
  HN[x] = makeHouse(o);
}
const south = [[-54, 3], [-42, 3], [-30, 3], [-18, 2], [-6, 3], [6, 3], [18, 4], [30, 3], [42, 2], [54, 3]];
const scol = ['#ffcf9e', '#b5e3d8', '#f6b8c8', '#d8e2a5', '#c6c1ff', '#ffe39a', '#a9d4ff', '#f7c0a0', '#cfe8b0', '#e7c6ff'];
south.forEach(([x, f], i) => { HS[x] = makeHouse({ x, z: 13, rot: Math.PI, floors: f, wall: scol[i], fh, w: 8, d: 7, roof: roofs[(i + 2) % 5] }); });
const defaults = houses.map(h => h.floors);
buildTown();
// letrero del dentista y muela
props.dentSign.position.set(-24, 3.6, -13 + 4 + 0.08);
props.tooth.position.set(-24, 3 * fh + 2.6, -13); props.tooth.scale.setScalar(1.1);
// letrero ALCALDÍA en la casa pequeña (final)
props.tinySign = signMesh('ALCALDÍA', '#e0b23a', '#3a1f5a', 4.6, 1.1); props.tinySign.position.set(0, 3.0 + 0.1, -13 + 2.75 + 0.06); scene.add(props.tinySign);

// ---------- personajes ----------
// protagonista fijo de Victor (ver PLANTILLA.md)
const kid = makeChar({ hero: true, pants: '#a0521f', skin: '#f6d2a8', scale: 0.62 });
const mom = makeChar({ shirt: '#ff6fa5', pants: '#4a4a8a', hair: 'long', hairColor: '#6b3f22', lashes: true, sashColor: '#d63a3a' });
const mayor = makeChar({ shirt: '#ffffff', coat: '#5a2d82', pants: '#3a1f5a', hair: 'tophat', mustache: true, sash: true, scale: 0.8 });
const grandma = makeChar({ shirt: '#9b6bd1', pants: '#6b4fa0', hair: 'bun', hairColor: '#dcdcdc', old: true, lashes: true, scale: 0.7 });
const giftKid = makeChar({ shirt: '#3fa9f5', pants: '#2b3a5a', hair: 'short', hairColor: '#2b1a10', scale: 0.62 });
const dentist = makeChar({ shirt: '#bfe8f0', coat: '#ffffff', pants: '#5a6a7a', hair: 'short', hairColor: '#8a8a8a' });
const patient = makeChar({ shirt: '#e04848', pants: '#2f3f6f', hair: 'short', hairColor: '#d9a441' });
const liarKid = makeChar({ shirt: '#ffd23f', pants: '#6b4a2a', hair: 'short', hairColor: '#c0392b', scale: 0.58 });
const liarMom = makeChar({ shirt: '#7fd17f', pants: '#3a5a3a', hair: 'long', hairColor: '#222222', lashes: true });
const crowd = [];
const shirts = ['#e74c3c', '#3498db', '#2ecc71', '#9b59b6', '#f1c40f', '#1abc9c', '#e67e22', '#34495e', '#ff7eb6', '#8bc34a', '#00bcd4', '#795548', '#ff5252', '#7c4dff', '#cddc39', '#607d8b'];
const hairs = ['#2b1a10', '#6b3f22', '#d9a441', '#111', '#a0522d', '#c0392b', '#888'];
for (let i = 0; i < 16; i++) crowd.push(makeChar({ shirt: shirts[i], pants: ['#2f4f8f', '#333', '#5a3a2a', '#3a5a3a'][i % 4], hair: i % 3 === 0 ? 'long' : 'short', hairColor: hairs[i % 7], lashes: i % 3 === 0, scale: 0.68 + rnd() * 0.12 }));
props.megaphone.visible = false; scene.add(props.megaphone);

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
const S = [];
const shot = (s, f) => S.push({ s, f });
const by = () => tower.by;
// 0 · pueblo desde el aire
shot(0, (lt, d, t) => { setSky('day'); cam(lt, d, V(-38, 46, 56), V(-8, 34, 40), V(-6, 0, -6), V(6, 4, -10), 50);
  [0, 1, 2, 3].forEach(i => put(crowd[i], -30 + i * 9 + t * 2.2 * (i % 2 ? 1 : -1), 0.3, i % 2 ? 5.5 : -5.5, i % 2 ? Math.PI / 2 : -Math.PI / 2, 'walk', 'happy', t + i)); });
// 1 · si mientes, tu casa crece
shot(WT(0, 'si'), (lt, d, t) => { setSky('day'); const tp = WT(0, 'crece');
  HN[12].set(2 + popK(t, tp)); fx.pop = tp;
  cam(lt, d, V(12, 3.4, 6.5), V(12, 5.2, 10.5), V(12, 4.2, -12), V(12, 8.5, -12), 52);
  put(crowd[4], 12, 0.3, -2.8, 0.1, t < tp ? 'shrug' : 'idle', t < tp ? 'smug' : 'shock', t); });
// 2 · regalo feo
shot(LS(1), (lt, d, t) => { setSky('day');
  put(grandma, -14.2, 0.3, -6.5, 1.2, 'idle', 'happy', t); put(giftKid, -10.8, 0.3, -6.2, -1.0, 'hold', t > WT(1, 'feo') - 0.3 ? 'meh' : 'innocent', t);
  props.sweater.visible = true; props.sweater.position.set(-10.8 - 1.0 * Math.sin(1.0), 2.2, -6.2 + 0.9); props.sweater.rotation.set(0, -1.0, 0); props.sweater.scale.setScalar(0.62);
  cam(lt, d, V(-12.6, 3.2, 1.5), V(-11.6, 3.0, -0.6), V(-12.4, 2.2, -6.4), V(-11.2, 2.4, -6.3), 48); });
// 3 · el dentista
shot(LS(2), (lt, d, t) => { setSky('day');
  put(dentist, -21.6, 0.3, -7.2, 0.2, 'hips', 'meh', t);
  cam(lt, d, V(-24, 2.5, 7), V(-24, 3.5, 9), V(-24, 4, -9), V(-24, 13, -12), 55); });
// 4 · edificios de tres plantas
shot(WT(2, 'viven'), (lt, d, t) => { setSky('day');
  cam(lt, d, V(-48, 7, -3), V(-20, 7, -3), V(-42, 7, 13), V(-14, 7, 13), 55, Ez.lin); });
// 5 · le juran
shot(WT(2, 'le'), (lt, d, t) => { setSky('day'); const tp = WT(2, 'juran') + 0.25;
  HN[-36].set(2 + popK(t, tp)); fx.pop = tp;
  put(patient, -35, 0.3, -5.6, 0.5, 'swear', 'smug', t); put(dentist, -30.2, 0.3, -5.2, -1.1, 'hips', 'meh', t);
  cam(lt, d, V(-31, 4, 7), V(-31.5, 5.5, 10), V(-34, 4.5, -8), V(-35, 8.5, -12), 52); });
// 6 · yo no he sido
shot(LS(3), (lt, d, t) => { setSky('day'); const tp = WT(3, 'sido') + 0.2;
  HN[24].set(8 + popK(t, tp)); fx.pop = tp;
  props.vase.visible = true; props.vase.position.set(23.2, 0.3, -6.3);
  put(liarKid, 24.6, 0.3, -6.8, 0.15, 'shrug', 'innocent', t); put(liarMom, 21.4, 0.3, -7.0, 0.9, 'hips', 'angry', t);
  cam(lt, d, V(23.2, 3.2, 3.5), V(23.6, 5.5, 6.5), V(23.4, 2.6, -7), V(24, 9, -11), 50); });
// 7 · noche, duerme más arriba
shot(WT(3, 'duerme'), (lt, d, t) => { setSky('night', [120, 600]); HN[24].set(9 + popK(t, LE(3) - 0.5));
  props.litWin.visible = true; props.litWin.position.set(24, (HN[24].H - fh / 2 + 0.3), -10.43);
  cam(lt, d, V(24, 2, 9), V(24, 3, 11), V(24, 8, -12), V(24, 38, -12), 58); });
// 8 · nuestra casa, la más baja
shot(LS(4), (lt, d, t) => { setSky('day');
  put(mom, -1.3, 0.3, -7.6, 0.1, 'wave', 'happy', t); put(kid, 1.3, 0.3, -7.4, -0.1, 'wave', 'happy', t + 0.5);
  cam(lt, d, V(0, 9, 22), V(0, 4.2, 9), V(0, 6, -12), V(0, 3, -10), 52); });
// 9 · mi madre no sabe mentir
shot(WT(4, 'porque'), (lt, d, t) => { setSky('day');
  put(mom, -0.9, 0.3, -7.6, 0.15, 'idle', 'smile', t); put(kid, 1.3, 0.3, -7.4, -0.3, 'idle', 'happy', t);
  cam(lt, d, V(-0.2, 3.3, -3.2), V(-0.5, 3.4, -4.0), V(-0.9, 3.0, -7.6), V(-0.9, 3.1, -7.6), 45); });
// 10 · la torre del alcalde
shot(LS(5), (lt, d, t) => { setSky('day');
  crowd.slice(0, 5).forEach((c, i) => put(c, 70 + i * 4.5 + Math.sin(i) * 2, 0.3, 4 + (i % 2) * 3, Math.PI + 0.3 * (i - 2), 'lookUp', 'happy', t + i));
  cam(lt, d, V(86, 2.5, 22), V(84, 3, 15), V(80, 10, -26), V(80, 24, -28), 55); });
// 11 · nadie ha visto el tejado
shot(WT(5, 'tan'), (lt, d, t) => { setSky('day', [200, 900]);
  cam(lt, d, V(84, 2, -16), V(87, 2, -15), V(80, 40, -24), V(80, 160, -30), 68); });
// 12 · por la mañana sale al balcón
shot(LS(6), (lt, d, t) => { setSky('morning', [200, 900]); const z = -22.6 - 1.6 * (1 - Ez.out(clamp(lt / 0.9)));
  put(mayor, 80, by(), z, 0, lt < 0.9 ? 'walk' : 'wave', 'happy', t);
  cam(lt, d, V(72, by() + 5, -6), V(74, by() + 4.5, -9), V(80, by() + 2.5, -22), V(80, by() + 2.8, -22), 50); });
// 13 · ¡este año bajaré los impuestos!
shot(LS(7) - 0.2, (lt, d, t) => { setSky('morning', [200, 900]);
  put(mayor, 80, by(), -22.6, 0, 'armsUp', 'shout', t);
  cam(lt, d, V(81.6, by() + 3.4, -16.2), V(81.2, by() + 3.3, -17.4), V(80, by() + 3.2, -22.6), V(80, by() + 3.4, -22.6), 48); });
// 14 · y la torre crece otro piso
shot(LS(8), (lt, d, t) => { setSky('morning', [200, 900]); const tp = WT(8, 'crece') + 0.1; tower.set(popK(t, tp, 0.5)); fx.pop = tp;
  put(mayor, 80, by(), -22.6, 0, t < tp ? 'wave' : 'jump', t < tp ? 'smug' : 'shock', t);
  cam(lt, d, V(96, 22, 12), V(97, 23, 14), V(80, 22, -24), V(80, 24, -24), 50); });
// 15 · nadie le dice nada / miedo
shot(LS(9), (lt, d, t) => { setSky('morning', [200, 900]); tower.set(1); const sc = t > WT(9, 'tienen') - 0.25;
  crowdPlaza(t, sc ? 'scared' : 'meh', sc ? 'scared' : 'lookUp');
  cam(lt, d, V(87, 3.4, 1), V(87.5, 3.2, 2.5), V(81, 2.8, 11), V(81, 2.8, 11), 55); });
// 16 · anunció
shot(LS(10), (lt, d, t) => { setSky('day', [200, 900]); tower.set(1);
  put(mayor, 80, by(), -22.6, 0, 'megaphone', 'smug', t);
  props.megaphone.visible = true; props.megaphone.position.set(81.1, by() + 2.55, -21.5); props.megaphone.rotation.set(0.2, 0, 0); props.megaphone.scale.setScalar(1.1);
  cam(lt, d, V(77, by() + 3.4, -14), V(77.5, by() + 3.5, -15.5), V(80, by() + 3, -22), V(80, by() + 3, -22), 50); });
// 17 · derribar la casa más pequeña
shot(WT(10, 'derribar'), (lt, d, t) => { setSky('day');
  props.poster.visible = true; props.poster.position.set(3.8, 0.3, -7.5); props.poster.rotation.y = -0.25;
  props.dozer.visible = true; props.dozer.position.set(-7 + Ez.out(clamp(lt / 1.6)) * 2, 0.3, -6.5); props.dozer.rotation.y = 0;
  cam(lt, d, V(8, 4.5, 10), V(4, 4, 7), V(0, 3, -10), V(0, 3, -10), 55); });
// 18 · la nuestra
shot(LS(11) - 0.05, (lt, d, t) => { setSky('day'); props.poster.visible = true; props.poster.position.set(3.8, 0.3, -7.5); props.poster.rotation.y = -0.25;
  put(mom, -1.0, 0.3, -6.5, 0.15, 'scared', 'shock', t); put(kid, 1.1, 0.3, -6.2, -0.15, 'scared', 'shock', t);
  cam(lt, d, V(0, 3.1, 3.0), V(0, 3.0, 0.6), V(0, 2.6, -6.5), V(0, 2.6, -6.5), 50, Ez.out); });
// 19 · fiesta en la plaza
shot(LS(12), (lt, d, t) => { setSky('evening', [200, 900]); tower.set(1);
  crowdPlaza(t, i => i % 3 ? 'happy' : 'smile', 'cheer', [80, 2]);
  put(mayor, 80, by(), -22.6, 0, 'wave', 'smug', t);
  cam(lt, d, V(100, 20, 34), V(92, 13, 26), V(80, 2, 4), V(80, 3, 4), 55); });
// 20 · me subí a una caja
shot(WT(12, 'me'), (lt, d, t) => { setSky('evening', [200, 900]); tower.set(1);
  const jk = clamp(lt / 0.5); const y = 0.3 + 1.7 * Ez.out(jk) + Math.sin(jk * Math.PI) * 1.2;
  put(kid, 80, y, 9, Math.PI, jk < 1 ? 'jump' : 'lookUp', 'determined', t, Math.sin(jk * Math.PI));
  const turn = Ez.io(clamp((lt - 0.8) / 0.8));
  crowdPlaza(t, 'shock', 'idle', null);
  crowd.forEach((c, i) => { const base = Math.PI + (i % 5 - 2) * 0.1; const tgt = facing(c.g.position.x, c.g.position.z, 80, 9); c.g.rotation.y = base + (((tgt - base + Math.PI * 3) % (Math.PI * 2)) - Math.PI) * turn; });
  cam(lt, d, V(70, 4, 22), V(72, 4.5, 20), V(80, 3, 8), V(80, 3.5, 8), 50); });
// 21 · señor alcalde, ¿alguna vez ha mentido?
shot(LS(13) - 0.1, (lt, d, t) => { setSky('evening', [200, 900]); tower.set(1);
  put(kid, 80, 2.0, 9, Math.PI, 'point', 'determined', t);
  crowdPlaza(t, 'shock', 'idle', [80, 9]);
  cam(lt, d, V(76.3, 3.0, 3.2), V(76.8, 3.1, 3.8), V(80, 4.6, 9), V(80, 4.8, 9), 50); });
// 22 · ¡jamás!
shot(LS(14) - 0.1, (lt, d, t) => { setSky('evening', [200, 900]); tower.set(1);
  put(mayor, 80, by(), -22.6, 0, t < WT(14, 'soy') ? 'armsUp' : 'chest', t < WT(14, 'soy') ? 'angry' : 'smug', t);
  cam(lt, d, V(81.5, by() + 3.3, -16.5), V(81, by() + 3.2, -17.2), V(80, by() + 3.2, -22.6), V(80, by() + 3.3, -22.6), 48); });
// 23 · el más sincero del mundo (desde abajo)
shot(WT(14, 'hombre'), (lt, d, t) => { setSky('evening', [200, 900]); tower.set(1);
  put(mayor, 80, by(), -22.6, 0, 'chest', 'smug', t);
  crowdPlaza(t, 'shock', 'lookUp');
  cam(lt, d, V(90, 2.4, 27), V(89, 2.6, 24), V(80, 16, -20), V(80, 22, -22), 52); });
// 24 · la torre empezó a temblar
shot(LS(15), (lt, d, t) => { setSky('evening', [200, 900]); shake = 0.25 + lt * 0.15; const E = 1 + Ez.io(clamp((lt - 0.6) / 1.4)) * 4; tower.set(E); if (E - 1 >= 0.5) fx.counter = E - 1;
  crowdPlaza(t, 'scared', 'scared');
  cam(lt, d, V(92, 4, 18), V(91, 4.5, 17), V(80, 14, -24), V(80, 16, -24), 55); });
// 25 · diez, cien pisos
const tD = WT(15, 'diez'), tC = WT(15, 'cien'), tM = WT(15, 'mil');
const logE = (t) => { const pts = [[tD - 0.2, 5], [tD + 0.5, 11], [tC + 0.5, 101], [tM + 0.6, 1001], [LE(15) + 0.4, 1600]];
  if (t <= pts[0][0]) return pts[0][1]; for (let i = 1; i < pts.length; i++) if (t <= pts[i][0]) { const [a, va] = pts[i - 1], [b, vb] = pts[i]; const k = Ez.io((t - a) / (b - a)); return Math.exp(Math.log(va) + (Math.log(vb) - Math.log(va)) * k); } return 1600; };
shot(tD - 0.15, (lt, d, t) => { setSky('evening', null); const E = logE(t); tower.set(E); fx.counter = Math.min(1000, E - 1); shake = 0.6;
  cam(lt, d, V(118, 5, 22), V(116, 4, 20), V(80, 70, -32), V(80, 110, -32), 66, Ez.lin);
  crowdPlaza(t, 'scared', 'lookUp'); });
// 26 · atravesó las nubes
shot(LS(16), (lt, d, t) => { setSky('day', null); fx.counter = 1000; const top = 70 + lt * 140; tower.set(top / tower.fh - tower.base); shake = 0.4;
  cam(lt, d, V(118, 128, 18), V(118, 140, 18), V(80, 120, -32), V(80, 175, -32), 60, Ez.lin); });
// 27 · hasta chocar con la luna
const YM = 3000;
shot(WT(16, 'hasta'), (lt, d, t) => { setSky('space', null); const tc = WT(16, 'chocar') + 0.25;
  props.moon.visible = true; const hit = t >= tc; const w = hit ? Math.sin((t - tc) * 30) * Math.exp(-(t - tc) * 4) * 4 : 0;
  props.moon.position.set(80 + w, YM + Math.abs(w), -32); props.moon.rotation.set(0.3, t * 0.05, 0);
  const contact = YM - 60 - 13.5; const startTop = contact - 260; const k = clamp((t - (tc - 1.0)) / 1.0);
  const top = t < tc ? startTop + (contact - startTop) * k * k : contact; tower.set(top / tower.fh - tower.base);
  fx.flash = hit ? Math.max(0, 1 - (t - tc) * 3) : 0; fx.boom = tc; shake = hit ? Math.max(0, 3 - (t - tc) * 4) : 0;
  cam(lt, d, V(80 + 110, YM - 130, -32 + 190), V(80 + 115, YM - 128, -32 + 195), V(80, YM - 70, -32), V(80, YM - 70, -32), 50, Ez.lin); });
// 28 · el alcalde, colgado de la luna
shot(LS(17), (lt, d, t) => { setSky('space', null); props.moon.visible = true; props.moon.position.set(80, YM, -32); props.moon.rotation.set(0.3, t * 0.05, 0); props.moon.scale.setScalar(0.4);
  tower.set((YM - 24 - 13.5) / tower.fh - tower.base);
  const my = YM - Math.sqrt(24 * 24 - 8 * 8) - 4.75 + Math.sin(t * 3) * 0.1; put(mayor, 88, my, -32 + 6, 0.2 + Math.sin(t * 1.7) * 0.15, 'hang', 'scared', t);
  cam(lt, d, V(101, my - 7, 2), V(100, my - 6.5, -1), V(87, my + 9, -28), V(87, my + 9.5, -28), 50); });
// 29 · mi madre es la alcaldesa
shot(LS(18), (lt, d, t) => { setSky('day'); tower.set(1600); mom.sash.visible = true; props.tinySign.visible = true;
  put(mom, -1.0, 0.3, -7.2, 0.1, 'wave2', 'smile', t); put(kid, 1.4, 0.3, -7.0, -0.1, 'cheer', 'happy', t);
  [5, 6, 7, 8, 9].forEach((ci, i) => put(crowd[ci], -6 + i * 3 + (i > 1 ? 3 : 0), 0.3, -3.5 + (i % 2), facing(-6 + i * 3, -3, 0, -7), 'cheer', 'happy', t + i * 0.3));
  props.confetti.visible = true; props.confetti.children.forEach(m => { const u = m.userData; m.position.set(-8 + u.x * 16, 0.3 + (14 - ((t * u.sp * 3 + u.ph * 3) % 14)), -10 + u.z * 10); m.rotation.set(t * 4 * u.sp + u.ph, t * 3 + u.ph, 0); });
  cam(lt, d, V(0, 5, 7), V(0, 4.2, 4), V(0, 3, -7), V(0, 3, -7), 52); fx.ding = LS(18) + 0.6; });
// 30 · seguimos en la casa más baja
shot(WT(18, 'seguimos') - 0.2, (lt, d, t) => { setSky('day', [200, 1400]); tower.set(1600); mom.sash.visible = true; props.tinySign.visible = true;
  put(mom, -1.0, 0.3, -7.2, 0.1, 'idle', 'smile', t); put(kid, 1.4, 0.3, -7.0, -0.1, 'idle', 'happy', t);
  cam(lt, d, V(0, 4, 9), V(-14, 26, 52), V(0, 3, -10), V(30, 30, -20), 55); });
// 31 · dale like y suscríbete
shot(LS(19), (lt, d, t) => { setSky('day'); put(kid, 0, 0.3, -6.2, 0, 'wave', 'happy', t);
  fx.sub = WT(19, 'suscribete');
  cam(lt, d, V(0, 2.7, -0.6), V(0, 2.7, -1.4), V(0, 2.3, -6.2), V(0, 2.3, -6.2), 50); });
// 32 · mira tu tejado
shot(WT(19, 'mira') - 0.1, (lt, d, t) => { setSky('day'); const tp = WT(19, 'tejado') + 0.15;
  HS[6].set(3 + popK(t, tp)); fx.pop = tp;
  put(kid, 3.5, 0.3, 4.5, facing(3.5, 4.5, 6, -3), 'pointFwd', t < tp ? 'smug' : 'wink', t);
  cam(lt, d, V(6, 3, -4), V(6, 4, -6), V(6, 7, 13), V(6, 11, 13), 55); });
S.forEach((s, i) => s.e = i + 1 < S.length ? S[i + 1].s : DUR);
for (let i = 1; i < S.length; i++) if (S[i].s <= S[i - 1].s) throw new Error('shot order ' + i);

// ---------- subtítulos ----------
const KEY = new Set(['piso', 'mientes', 'regalo', 'feo', 'dentista', 'plantas', 'juran', 'dientes', 'sido', 'arriba', 'baja', 'mentir', 'alcalde', 'torre', 'tejado', 'balcon', 'impuestos', 'miedo',
  'derribar', 'piscina', 'nuestra', 'plaza', 'caja', 'mentido', 'jamas', 'sincero', 'temblar', 'diez', 'cien', 'mil', 'nubes', 'luna', 'colgado', 'alcaldesa', 'like', 'suscribete', 'pueblo', 'crece', 'pequena']);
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
  if (fx.counter != null) { const n = Math.round(fx.counter); const s = '+' + n.toLocaleString('es-ES').replace(/\s/g, '.') + ' PISOS';
    const k = 1 + Math.sin(t * 20) * 0.02; ctx.save(); ctx.translate(W / 2, H * 0.17); ctx.scale(k, k);
    ctx.fillStyle = 'rgba(30,10,60,0.75)'; rrect(-W * 0.36, -W * 0.075, W * 0.72, W * 0.15, W * 0.04); ctx.fill();
    drawText(s, 0, 4, W * 0.075, '#ffd23f', '#000', 0.12); ctx.restore(); }
  if (fx.sub != null && t > fx.sub - 0.1) { const k = Ez.back(clamp((t - fx.sub + 0.1) / 0.35)); ctx.save(); ctx.translate(W / 2, H * 0.80); ctx.scale(k, k);
    ctx.fillStyle = '#ffffff'; rrect(-W * 0.33, -W * 0.08, W * 0.66, W * 0.16, W * 0.035); ctx.fill();
    ctx.fillStyle = '#e8303a'; rrect(-W * 0.31, -W * 0.065, W * 0.62, W * 0.13, W * 0.03); ctx.fill();
    ctx.font = `900 ${W * 0.068}px Montserrat`; ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('SUSCRÍBETE', 0, 4); ctx.restore(); }
  if (fx.flash) { ctx.fillStyle = `rgba(255,255,255,${fx.flash})`; ctx.fillRect(0, 0, W, H); }
  // viñeta suave
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.28)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

// ---------- render ----------
export const events = [];
function reset() {
  chars.forEach(c => { c.g.visible = false; });
  mom.sash.visible = false;
  for (const k of ['sweater', 'vase', 'megaphone', 'poster', 'dozer', 'confetti', 'litWin', 'moon', 'tinySign']) props[k].visible = false;
  props.moon.scale.setScalar(1);
  houses.forEach((h, i) => h.set(defaults[i])); tower.set(0); shake = 0; fx = {}; camera.far = 30000;
}
window.renderAt = (t, q = 0.9) => {
  reset(); const s = S.find(s => t >= s.s && t < s.e) || S[S.length - 1];
  s.f(t - s.s, s.e - s.s, t);
  renderer.render(scene, camera);
  ctx.drawImage(renderer.domElement, 0, 0); drawSubs(t); overlays(t);
  return q ? out.toDataURL('image/jpeg', q) : null;
};
// eventos de sonido: recorrer los planos para sacar pops, golpes, etc.
window.soundEvents = () => {
  const ev = [];
  S.forEach((s, i) => { reset(); s.f(0.01, s.e - s.s, s.s + 0.01); if (fx.pop) ev.push(['pop', fx.pop]); if (fx.boom) ev.push(['boom', fx.boom]); if (fx.ding) ev.push(['ding', fx.ding]); if (fx.sub) ev.push(['ding', fx.sub]); ev.push(['cut', s.s, i]); });
  return ev;
};
window.DUR = DUR; window.SHOTS = S.map(s => [s.s, s.e]);
window.READY = true;
