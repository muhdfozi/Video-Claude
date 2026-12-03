// 3D — "Apa jadi kalau Pikachu ada di Malaysia?" Raysha & kawan kuning (reka bentuk ASLI, bukan Pikachu).
// Three.js (WebGL, SwiftShader) dirender ke kanvas tersembunyi, kemudian digubah dengan overlay 2D (kapsyen, tajuk).
import * as THREE from 'three';
import { RoundedBoxGeometry } from '/tools/vendor/addons/RoundedBoxGeometry.js';
const { W, H, S, clamp, lerp, inOut, out3, in3, back, P, pop, life, rnd, label, bigText, caption, fillP, rr, grain, vignette } = PAPER;

const Q = new URLSearchParams(location.search).get('preview') ? 0.5 : 1;
const glc = document.createElement('canvas');
const R = new THREE.WebGLRenderer({ canvas: glc, antialias: true, alpha: true, preserveDrawingBuffer: true });
R.setPixelRatio(1); R.setSize(W * Q, H * Q, false); R.setClearColor(0x000000, 0);
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.08; R.outputColorSpace = THREE.SRGBColorSpace;
const out = document.getElementById('c'), ctx = out.getContext('2d');
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(32, W / H, 0.1, 400);
let TL, CAPS, BEAT, E;

// ================================================================ bahan & bentuk asas
const MC = {};
const M = (col, r = 0.6, o = {}) => { const k = col + r + JSON.stringify(o); return MC[k] || (MC[k] = new THREE.MeshStandardMaterial({ color: col, roughness: r, metalness: 0, ...o })); };
const mesh = (geo, mat, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; return m; };
const sph = (r, seg = 32) => new THREE.SphereGeometry(r, seg, Math.round(seg * 0.66));
const cap = (r, l) => new THREE.CapsuleGeometry(r, l, 8, 16);
const box = (w, h, d, rad = 0.08) => new RoundedBoxGeometry(w, h, d, 3, rad);
const cyl = (rt, rb, h, seg = 32) => new THREE.CylinderGeometry(rt, rb, h, seg);
function textTex(text, w, h, bg, fg, size) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
  x.fillStyle = bg; x.fillRect(0, 0, w, h); x.fillStyle = fg; x.font = `800 ${size}px 'Baloo 2'`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, w / 2, h / 2 + size * 0.06);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function heartGeo(s = 1, depth = 0.25) {
  const sh = new THREE.Shape(); sh.moveTo(0, -0.6 * s); sh.bezierCurveTo(-1.2 * s, 0.1 * s, -0.6 * s, 1.1 * s, 0, 0.45 * s); sh.bezierCurveTo(0.6 * s, 1.1 * s, 1.2 * s, 0.1 * s, 0, -0.6 * s);
  const g = new THREE.ExtrudeGeometry(sh, { depth: depth * s, bevelEnabled: true, bevelThickness: 0.08 * s, bevelSize: 0.08 * s, bevelSegments: 4, curveSegments: 24 }); g.center(); return g;
}
function boltGeo(s = 1) {
  const sh = new THREE.Shape(); [[-0.05, 0], [0.35, 0.72], [0.12, 0.66], [0.38, 1.25], [-0.22, 0.48], [0.02, 0.54]].forEach(([x, y], i) => i ? sh.lineTo(x * s, y * s) : sh.moveTo(x * s, y * s)); sh.closePath();
  const g = new THREE.ExtrudeGeometry(sh, { depth: 0.12 * s, bevelEnabled: true, bevelThickness: 0.03 * s, bevelSize: 0.03 * s, bevelSegments: 2 }); g.center(); return g;
}

// ================================================================ watak: RAYSHA (3D)
function makeRaysha() {
  const g = new THREE.Group(), p = {};
  const skin = M('#F2C8A6', 0.55), hair = M('#3A2A22', 0.55), top = M('#FFF8F0', 0.75), pants = M('#F7A6C0', 0.65), tie = M('#FF4F92', 0.35), dark = M('#1A1212', 0.15);
  const rig = new THREE.Group(); g.add(rig);
  const hip = new THREE.Group(); hip.position.y = 0.46; rig.add(hip); p.hip = hip;
  p.legs = [-1, 1].map(sd => { const L = new THREE.Group(); L.position.set(sd * 0.13, 0, 0); hip.add(L); L.add(mesh(cap(0.105, 0.22), pants, 0, -0.2, 0)); L.add(mesh(sph(0.12), M('#FF7FAE', 0.5), 0, -0.4, 0.05)); L.children[1].scale.set(1, 0.6, 1.35); return L; });
  const torso = new THREE.Group(); torso.position.y = 0.0; hip.add(torso); p.torso = torso;
  const body = mesh(cap(0.25, 0.22), top, 0, 0.26, 0); body.scale.set(1.05, 1, 0.85); torso.add(body);
  [[-0.08, 0.32], [0.09, 0.2], [-0.05, 0.12], [0.1, 0.38]].forEach(([x, y]) => torso.add(mesh(sph(0.028, 12), M('#FFB6CF', 0.6), x, y, 0.21)));
  p.arms = [-1, 1].map(sd => { const A = new THREE.Group(); A.position.set(sd * 0.27, 0.42, 0); torso.add(A); A.add(mesh(cap(0.075, 0.2), top, 0, -0.16, 0)); A.add(mesh(sph(0.075), skin, 0, -0.33, 0)); return A; });
  const head = new THREE.Group(); head.position.y = 0.95; torso.add(head); p.head = head;
  head.add(mesh(sph(0.42, 48), skin));
  const hairCap = mesh(new THREE.SphereGeometry(0.445, 48, 24, 0, Math.PI * 2, 0, 1.75), hair, 0, 0.03, -0.035); hairCap.rotation.x = -0.32; head.add(hairCap);
  for (let i = 0; i < 6; i++) { const a = -0.62 + i * 0.25; const b2 = mesh(sph(0.11, 16), hair, Math.sin(a) * 0.36, 0.25 - Math.abs(a) * 0.08, Math.cos(a) * 0.3); b2.scale.set(1.1, 0.75, 0.6); head.add(b2); }
  [-1, 1].forEach(sd => { const sdh = mesh(sph(0.16, 16), hair, sd * 0.36, -0.02, -0.08); sdh.scale.set(0.6, 1.25, 0.9); head.add(sdh); });
  p.tails = [-1, 1].map(sd => { const T = new THREE.Group(); T.position.set(sd * 0.42, 0.22, -0.08); head.add(T); const tl = mesh(sph(0.13, 16), hair, sd * 0.1, -0.1, 0); tl.scale.set(0.85, 1.35, 0.85); T.add(tl); T.add(mesh(sph(0.055, 12), tie, sd * 0.02, 0.04, 0)); return T; });
  // muka
  p.eyes = [-1, 1].map(sd => { const e = new THREE.Group(); e.position.set(sd * 0.15, 0.01, 0.385); head.add(e); const ball = mesh(sph(0.068, 20), dark); ball.scale.set(1, 1.28, 0.55); e.add(ball); const hl = new THREE.Mesh(sph(0.022, 10), new THREE.MeshBasicMaterial({ color: '#ffffff' })); hl.position.set(-0.02, 0.035, 0.04); e.add(hl); return e; });
  p.hearts = [-1, 1].map(sd => { const h = new THREE.Mesh(heartGeo(0.085, 0.3), M('#E8335A', 0.35)); h.position.set(sd * 0.15, 0.01, 0.4); h.visible = false; head.add(h); return h; });
  p.closed = [-1, 1].map(sd => { const c2 = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.012, 8, 16, Math.PI), dark); c2.position.set(sd * 0.15, 0.0, 0.405); c2.rotation.z = Math.PI; c2.visible = false; head.add(c2); return c2; });
  [-1, 1].forEach(sd => { const bl = new THREE.Mesh(new THREE.CircleGeometry(0.07, 20), new THREE.MeshBasicMaterial({ color: '#FF8FA3', transparent: true, opacity: 0.5 })); bl.position.set(sd * 0.25, -0.09, 0.335); bl.lookAt(sd * 0.75, -0.27, 1.0); head.add(bl); });
  p.smile = new THREE.Mesh(new THREE.TorusGeometry(0.065, 0.014, 8, 20, Math.PI), M('#A33A4A', 0.4)); p.smile.position.set(0, -0.16, 0.39); p.smile.rotation.z = Math.PI; head.add(p.smile);
  p.open = mesh(sph(0.06, 16), M('#7A2232', 0.4), 0, -0.17, 0.385); p.open.scale.set(1, 0.8, 0.35); p.open.visible = false; head.add(p.open);
  head.add(mesh(sph(0.03, 10), M('#E9B08C', 0.5), 0, -0.05, 0.42));
  return { g, p, kid: true };
}
// ================================================================ watak: KAWAN KUNING (asli)
function makeBuddy() {
  const g = new THREE.Group(), p = {};
  const yel = M('#FFD23F', 0.42, { emissive: '#3a2a00', emissiveIntensity: 0.15 }), dark = M('#1A1212', 0.15);
  const root = new THREE.Group(); g.add(root); p.root = root;
  const body = mesh(sph(0.5, 48), yel, 0, 0.5, 0); body.scale.set(1, 0.95, 0.9); root.add(body); p.body = body;
  const belly = mesh(sph(0.3, 32), M('#FFE79A', 0.5), 0, 0.4, 0.3); belly.scale.set(1, 0.85, 0.45); root.add(belly);
  const tuft = mesh(boltGeo(0.55), M('#FF9A1F', 0.4), 0.05, 1.12, 0); tuft.rotation.z = -0.15; root.add(tuft);
  [-1, 1].forEach(sd => { const f = mesh(sph(0.14, 16), M('#F2B132', 0.5), sd * 0.2, 0.06, 0.1); f.scale.set(1.2, 0.55, 1.5); root.add(f); });
  p.arms = [-1, 1].map(sd => { const A = new THREE.Group(); A.position.set(sd * 0.46, 0.55, 0); root.add(A); const a = mesh(sph(0.11, 16), yel, sd * 0.04, -0.08, 0); a.scale.set(0.8, 1.4, 0.8); A.add(a); return A; });
  p.eyes = [-1, 1].map(sd => { const e = new THREE.Group(); e.position.set(sd * 0.17, 0.62, 0.42); root.add(e); const b = mesh(sph(0.06, 16), dark); b.scale.set(1, 1.35, 0.5); e.add(b); const hl = new THREE.Mesh(sph(0.02, 8), new THREE.MeshBasicMaterial({ color: '#fff' })); hl.position.set(-0.018, 0.035, 0.03); e.add(hl); return e; });
  p.closed = [-1, 1].map(sd => { const c2 = new THREE.Mesh(new THREE.TorusGeometry(0.055, 0.012, 8, 16, Math.PI), dark); c2.position.set(sd * 0.17, 0.6, 0.44); c2.rotation.z = Math.PI; c2.visible = false; root.add(c2); return c2; });
  p.smile = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.014, 8, 20, Math.PI), dark); p.smile.position.set(0, 0.5, 0.45); p.smile.rotation.z = Math.PI; root.add(p.smile);
  return { g, p, buddy: true };
}

// pose & ekspresi (b = beat)
function animKid(ch, o) {
  const { p } = ch, b = S.B, pose = o.pose || 'idle', ex = o.expr || 'happy';
  const w = Math.sin(b * Math.PI * 2);
  p.hip.position.y = 0.46; p.hip.rotation.set(0, 0, 0); p.torso.rotation.set(0, 0, 0); p.head.rotation.set(0, 0, Math.sin(b * Math.PI * 0.5) * 0.06);
  p.legs.forEach(L => L.rotation.set(0, 0, 0)); p.arms.forEach((A, i) => A.rotation.set(0, 0, (i ? -1 : 1) * 0.15));
  let y = 0;
  if (pose === 'idle') { y = Math.abs(Math.sin(b * Math.PI)) * 0.03; p.arms.forEach((A, i) => A.rotation.z = (i ? -1 : 1) * (0.15 + 0.05 * w)); }
  if (pose === 'walk') { p.legs.forEach((L, i) => L.rotation.x = (i ? 1 : -1) * 0.55 * Math.sin(b * Math.PI * 2)); p.arms.forEach((A, i) => A.rotation.x = (i ? -1 : 1) * 0.5 * Math.sin(b * Math.PI * 2)); y = Math.abs(Math.sin(b * Math.PI * 2)) * 0.05; }
  if (pose === 'cheer' || pose === 'jump') { p.arms.forEach((A, i) => A.rotation.z = (i ? -1 : 1) * (2.6 + 0.2 * w)); if (pose === 'jump') y = Math.abs(Math.sin(b * Math.PI)) * 0.45; else y = Math.abs(Math.sin(b * Math.PI)) * 0.06; }
  if (pose === 'wave') { p.arms[1].rotation.z = -2.5 - 0.35 * w; y = Math.abs(Math.sin(b * Math.PI)) * 0.03; }
  if (pose === 'sit' || pose === 'ride') { p.hip.position.y = 0.3; p.legs.forEach((L, i) => L.rotation.x = -1.45 + (pose === 'ride' ? Math.sin(b * Math.PI * 2 + i * Math.PI) * 0.35 : 0)); }
  if (pose === 'ride') p.arms.forEach(A => { A.rotation.x = -1.2; });
  if (pose === 'eat') { p.arms[1].rotation.x = -1.6 - 0.5 * Math.abs(Math.sin(b * Math.PI * 2)); p.head.rotation.x = 0.08 * Math.sin(b * Math.PI * 4); }
  if (pose === 'hug') p.arms.forEach((A, i) => { A.rotation.x = -1.3; A.rotation.z = (i ? 1 : -1) * 0.35; });
  if (pose === 'raise') { p.arms[1].rotation.z = -2.9; }
  if (pose === 'lie') { p.arms.forEach((A, i) => A.rotation.z = (i ? -1 : 1) * 0.5); }
  ch.g.children[0].position.y = y;
  p.tails.forEach((T, i) => T.rotation.z = (i ? -1 : 1) * (0.25 + 0.12 * Math.sin(b * Math.PI * 2 + i)));
  face(ch, ex);
}
function animBuddy(ch, o) {
  const { p } = ch, b = S.B, pose = o.pose || 'idle';
  let y = 0, sq = 0;
  if (pose === 'idle') { sq = Math.abs(Math.sin(b * Math.PI)) * 0.05; }
  if (pose === 'jump' || pose === 'cheer') { y = Math.abs(Math.sin(b * Math.PI)) * (pose === 'jump' ? 0.5 : 0.12); sq = 0.06; }
  if (pose === 'walk') { y = Math.abs(Math.sin(b * Math.PI * 2)) * 0.08; }
  p.root.position.y = y; p.root.scale.set(1 + sq * 0.5, 1 - sq, 1 + sq * 0.5);
  p.arms.forEach((A, i) => A.rotation.z = (i ? -1 : 1) * ((o.wave || pose === 'cheer' || pose === 'jump') ? 1.4 + 0.5 * Math.sin(b * Math.PI * 2 + i) : 0.2));
  face(ch, o.expr || 'happy');
}
function face(ch, ex) {
  const { p } = ch, b = S.B, blink = ex !== 'sleep' && ((b * 0.8 + (ch.buddy ? 0.5 : 0)) % 4 < 0.12);
  const closed = ex === 'sleep' || blink, squint = ex === 'laugh';
  p.eyes.forEach(e => { e.visible = !closed && ex !== 'love'; e.scale.set(ex === 'wow' ? 1.3 : 1, squint ? 0.35 : (ex === 'wow' ? 1.3 : 1), 1); });
  p.closed.forEach(c => c.visible = closed);
  if (p.hearts) p.hearts.forEach(h => { h.visible = ex === 'love'; const k = 1 + 0.15 * Math.sin(b * Math.PI * 2); h.scale.set(k, k, k); });
  const openMouth = ex === 'wow' || ex === 'laugh' || (ex === 'eat' && Math.sin(b * Math.PI * 4) > 0);
  p.smile.visible = !openMouth && ex !== 'sleep'; if (p.open) { p.open.visible = openMouth; p.open.scale.set(ex === 'wow' ? 0.8 : 1.2, ex === 'wow' ? 1.0 : 0.7, 0.35); }
  if (ex === 'sleep') { p.smile.visible = true; p.smile.scale.set(0.6, 0.6, 1); } else p.smile.scale.set(1, 1, 1);
}

// ================================================================ props
const grass = M('#8CCB6E', 0.85), soil = M('#B9825A', 0.9), wood = M('#B07A4F', 0.7);
function island(w = 7, d = 7, top = grass) {
  const g = new THREE.Group();
  g.add(mesh(box(w, 0.5, d, 0.18), top, 0, -0.25, 0));
  g.add(mesh(box(w * 0.98, 0.9, d * 0.98, 0.25), soil, 0, -0.85, 0));
  return g;
}
function tree(x, z, s = 1) { const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); g.add(mesh(cyl(0.09, 0.12, 0.8, 12), M('#8A5A3A', 0.8), 0, 0.4, 0)); [[0, 1.05, 0, 0.45], [0.25, 0.85, 0.1, 0.32], [-0.22, 0.88, -0.05, 0.33]].forEach(([a, b2, c2, r]) => g.add(mesh(sph(r, 20), M('#4FA35E', 0.75), a, b2, c2))); return g; }
function cloud(x, y, z, s = 1) { const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); [[0, 0, 0.5], [0.5, -0.1, 0.38], [-0.5, -0.1, 0.4], [0.2, 0.25, 0.36]].forEach(([a, b2, r]) => { const m = new THREE.Mesh(sph(r, 20), M('#FFFFFF', 0.95)); m.position.set(a, b2, 0); g.add(m); }); return g; }
function flagTex() { const c = document.createElement('canvas'); c.width = 280; c.height = 140; const x = c.getContext('2d'); for (let k = 0; k < 14; k++) { x.fillStyle = k % 2 ? '#FFFFFF' : '#CC0001'; x.fillRect(0, k * 10, 280, 10); } x.fillStyle = '#010066'; x.fillRect(0, 0, 140, 70); x.fillStyle = '#FFCC00'; x.beginPath(); x.arc(52, 35, 22, 0, 7); x.fill(); x.fillStyle = '#010066'; x.beginPath(); x.arc(60, 35, 19, 0, 7); x.fill(); x.fillStyle = '#FFCC00'; x.beginPath(); for (let k = 0; k < 28; k++) { const r = k % 2 ? 6 : 16, a = k / 28 * 6.283 - 1.57; x.lineTo(100 + Math.cos(a) * r, 35 + Math.sin(a) * r); } x.fill(); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function tower(x, z) { const g = new THREE.Group(); g.position.set(x, 0, z); const m = M('#C9D3DF', 0.35, { metalness: 0.25 }); [[0.55, 1.6], [0.48, 1.2], [0.4, 0.9], [0.3, 0.6], [0.2, 0.4]].reduce((y, [r, h]) => { g.add(mesh(cyl(r * 0.92, r, h, 8), m, 0, y + h / 2, 0)); return y + h; }, 0); g.add(mesh(cyl(0.02, 0.05, 0.9, 8), m, 0, 5.15, 0)); return g; }
function bed() { const g = new THREE.Group(); g.add(mesh(box(2.4, 0.5, 3.0, 0.1), wood, 0, 0.25, 0)); g.add(mesh(box(2.3, 0.3, 2.9, 0.15), M('#FFFFFF', 0.8), 0, 0.62, 0)); g.add(mesh(box(2.4, 1.1, 0.2, 0.08), wood, 0, 0.75, -1.45)); g.add(mesh(box(1.4, 0.25, 0.55, 0.12), M('#FFF3E6', 0.9), 0, 0.88, -1.0)); return g; }
function blanket() { return mesh(box(2.25, 0.18, 1.8, 0.09), M('#7EC8E3', 0.8), 0, 0.86, 0.45); }
function tricycle() {
  const g = new THREE.Group(), frame = M('#FF6FA8', 0.45), tyre = M('#2B2B30', 0.6);
  const wheel = (x, z, r) => { const w = mesh(new THREE.TorusGeometry(r, r * 0.22, 12, 28), tyre, x, r, z); w.rotation.y = Math.PI / 2; g.add(w); const hub = mesh(cyl(r * 0.25, r * 0.25, 0.1, 12), M('#DDD', 0.4), x, r, z); hub.rotation.z = Math.PI / 2; g.add(hub); return w; };
  g.wheels = [wheel(0, 0.75, 0.38), wheel(-0.4, -0.55, 0.26), wheel(0.4, -0.55, 0.26)];
  const bar = (a, b2) => { const v = new THREE.Vector3().subVectors(b2, a), m = mesh(cyl(0.05, 0.05, v.length(), 10), frame); m.position.copy(a).add(b2).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.clone().normalize()); g.add(m); };
  bar(new THREE.Vector3(0, 0.38, 0.75), new THREE.Vector3(0, 1.05, 0.55)); bar(new THREE.Vector3(0, 0.75, 0.6), new THREE.Vector3(0, 0.55, -0.55)); bar(new THREE.Vector3(-0.4, 0.26, -0.55), new THREE.Vector3(0.4, 0.26, -0.55));
  g.add(mesh(box(0.6, 0.06, 0.1, 0.03), M('#333', 0.5), 0, 1.07, 0.55)); g.add(mesh(box(0.4, 0.1, 0.36, 0.05), M('#FFFFFF', 0.6), 0, 0.68, -0.35));
  const basket = mesh(box(0.62, 0.36, 0.46, 0.06), M('#C9A27A', 0.8), 0, 0.98, 0.98); g.add(basket);
  return g;
}
function schoolHouse() {
  const g = new THREE.Group();
  g.add(mesh(box(4.2, 2.2, 2.0, 0.08), M('#F6D6A8', 0.85), 0, 1.1, 0));
  const roof = mesh(new THREE.CylinderGeometry(0.01, 2.9, 1.2, 4), M('#E2483A', 0.6), 0, 2.8, 0); roof.rotation.y = Math.PI / 4; roof.scale.set(1.05, 1, 0.55); g.add(roof);
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 0.5), new THREE.MeshStandardMaterial({ map: textTex('TADIKA', 512, 128, '#2F6B45', '#FFF4E0', 96), roughness: 0.7 })); sign.position.set(0, 1.85, 1.02); g.add(sign);
  [-1.4, 1.4].forEach(x => g.add(mesh(box(0.8, 0.7, 0.06, 0.04), M('#7EC8E3', 0.2), x, 1.1, 1.01)));
  g.add(mesh(box(0.8, 1.2, 0.06, 0.04), M('#8A5A33', 0.7), 0, 0.6, 1.01));
  return g;
}
function board() { const g = new THREE.Group(); g.add(mesh(box(2.2, 1.3, 0.1, 0.04), M('#B07A4F', 0.7), 0, 1.6, 0)); const s = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 1.1), new THREE.MeshStandardMaterial({ map: textTex('A B C  1 2 3', 640, 352, '#2F5D46', '#F4F1EA', 92), roughness: 0.9 })); s.position.set(0, 1.6, 0.06); g.add(s); [-0.9, 0.9].forEach(x => g.add(mesh(cyl(0.05, 0.05, 1.0, 8), M('#8A5A33', 0.7), x, 0.5, 0))); return g; }
function food(kind) {
  const g = new THREE.Group();
  const plate = mesh(cyl(0.42, 0.36, 0.06, 32), M('#FFFFFF', 0.35), 0, 0.03, 0); g.add(plate);
  if (kind === 'chicken') { const m = mesh(sph(0.2, 24), M('#C9783A', 0.55), -0.05, 0.2, 0); m.scale.set(1.25, 0.9, 1); g.add(m); const bone = mesh(cyl(0.04, 0.04, 0.25, 10), M('#FFF4E0', 0.5), 0.22, 0.2, 0); bone.rotation.z = Math.PI / 2; g.add(bone); [0.35].forEach(x => { g.add(mesh(sph(0.055, 10), M('#FFF4E0', 0.5), x, 0.23, 0.03)); g.add(mesh(sph(0.055, 10), M('#FFF4E0', 0.5), x, 0.17, -0.03)); }); }
  if (kind === 'sayur') { g.add(mesh(cyl(0.05, 0.07, 0.22, 10), M('#8DC86A', 0.7), 0, 0.15, 0)); [[0, 0.33, 0, 0.13], [0.11, 0.28, 0.04, 0.1], [-0.11, 0.28, 0.03, 0.1], [0.04, 0.27, -0.1, 0.1], [-0.05, 0.28, 0.11, 0.09]].forEach(([a, b2, c2, r]) => g.add(mesh(sph(r, 14), M('#4E9B3A', 0.8), a, b2, c2))); }
  if (kind === 'nasi') { const d = mesh(sph(0.26, 24), M('#FBFAF5', 0.9), 0, 0.04, 0); d.scale.set(1, 0.75, 1); g.add(d); }
  if (kind === 'noodle') { g.add(mesh(cyl(0.3, 0.2, 0.22, 28), M('#E86A5C', 0.5), 0, 0.15, 0)); for (let i = 0; i < 7; i++) { const t = mesh(new THREE.TorusGeometry(0.1 + i * 0.012, 0.016, 6, 20), M('#F2C14E', 0.5), (rnd(i) - 0.5) * 0.18, 0.27, (rnd(i + 3) - 0.5) * 0.18); t.rotation.set(1.4 + rnd(i) * 0.4, rnd(i + 1) * 3, 0); g.add(t); } }
  if (kind === 'egg') { const w2 = mesh(sph(0.26, 24), M('#FFFFFF', 0.6), 0, 0.07, 0); w2.scale.set(1.1, 0.12, 0.95); g.add(w2); const y2 = mesh(sph(0.1, 20), M('#FFB51F', 0.35), 0.03, 0.1, 0); y2.scale.set(1, 0.6, 1); g.add(y2); }
  if (kind === 'ais') { const cone = mesh(new THREE.ConeGeometry(0.13, 0.42, 20), M('#D9A15C', 0.7), 0, 0.27, 0); cone.rotation.x = Math.PI; g.add(cone); g.add(mesh(sph(0.15, 20), M('#FF9EC2', 0.5), 0, 0.53, 0)); g.add(mesh(sph(0.13, 20), M('#FFF2C8', 0.5), 0, 0.72, 0)); g.add(mesh(sph(0.04, 10), M('#E2483A', 0.4), 0, 0.86, 0)); }
  return g;
}
function house() { const g = new THREE.Group(); g.add(mesh(box(3.0, 2.0, 2.4, 0.08), M('#FBE3C2', 0.85), 0, 1.0, 0)); const roof = mesh(new THREE.CylinderGeometry(0.01, 2.3, 1.2, 4), M('#B5452E', 0.6), 0, 2.6, 0); roof.rotation.y = Math.PI / 4; roof.scale.set(1, 1, 0.8); g.add(roof); g.add(mesh(box(0.75, 1.2, 0.06, 0.04), M('#8A5A33', 0.7), 0, 0.6, 1.21)); [-0.95, 0.95].forEach(x => g.add(mesh(box(0.6, 0.55, 0.06, 0.04), M('#FFE08A', 0.3, { emissive: '#FFC44D', emissiveIntensity: 0.6 }), x, 1.2, 1.21))); return g; }
function slide() { const g = new THREE.Group(), red = M('#E2483A', 0.5); [-0.35, 0.35].forEach(x => { g.add(mesh(cyl(0.05, 0.05, 1.6, 10), red, x, 0.8, -0.6)); }); g.add(mesh(box(0.9, 0.08, 0.6, 0.03), M('#5B8DB8', 0.5), 0, 1.6, -0.6)); const s = mesh(box(0.7, 0.06, 2.0, 0.03), M('#F2C14E', 0.4), 0, 0.85, 0.55); s.rotation.x = 0.75; g.add(s); return g; }
function swing() { const g = new THREE.Group(), m = M('#5B8DB8', 0.5); [-0.7, 0.7].forEach(x => { const l = mesh(cyl(0.05, 0.05, 1.9, 10), m, x, 0.95, 0); g.add(l); }); const top = mesh(cyl(0.05, 0.05, 1.5, 10), m, 0, 1.9, 0); top.rotation.z = Math.PI / 2; g.add(top); const seat = new THREE.Group(); seat.position.y = 1.9; g.add(seat); [-0.25, 0.25].forEach(x => seat.add(mesh(cyl(0.012, 0.012, 1.3, 6), M('#555', 0.5), x, -0.65, 0))); seat.add(mesh(box(0.6, 0.06, 0.3, 0.03), M('#F2C14E', 0.5), 0, -1.3, 0)); g.seat = seat; return g; }

// ================================================================ dunia (diorama)
const D = [], POS = [[0, 0], [14, 0], [28, 0], [42, 0], [56, 0], [0, 16], [14, 16], [28, 16], [42, 16]];
const kidsAt = [], buddiesAt = [];
function addDio(i, build) { const g = new THREE.Group(); g.position.set(POS[i][0], 0, POS[i][1]); scene.add(g); const k = build(g) || {}; D[i] = { g, ...k }; }
let SUN, HEMI, LAMP, BOLT, CONF;
function buildWorld() {
  HEMI = new THREE.HemisphereLight('#FFF6E6', '#9C7A5E', 1.25); scene.add(HEMI);
  SUN = new THREE.DirectionalLight('#FFFFFF', 2.4); SUN.castShadow = true; SUN.shadow.mapSize.set(2048 * Q, 2048 * Q); SUN.shadow.radius = 5; SUN.shadow.bias = -0.0006;
  const sc = SUN.shadow.camera; sc.left = -6; sc.right = 6; sc.top = 6; sc.bottom = -6; sc.near = 1; sc.far = 30; scene.add(SUN); scene.add(SUN.target);
  LAMP = new THREE.PointLight('#FFC46B', 0, 9, 1.6); scene.add(LAMP);
  // 0: Malaysia
  addDio(0, g => {
    g.add(island(8, 8)); g.add(tower(-1.4, -1.6)); g.add(tower(0.2, -1.6));
    const sky = mesh(box(1.7, 0.12, 0.18), M('#C9D3DF', 0.35), -0.6, 2.6, -1.6); g.add(sky);
    [[2.3, -2.3, 1.8], [2.9, -0.6, 1.2], [-3.0, -2.6, 1.4], [2.2, 0.9, 0.9]].forEach(([x, z, h]) => g.add(mesh(box(0.9, h, 0.9), M('#E8D9C2', 0.8), x, h / 2, z)));
    [[-3.2, 1.2], [-3.1, 3.0], [3.2, 3.0]].forEach(([x, z]) => g.add(tree(x, z, 0.9)));
    g.add(mesh(cyl(0.04, 0.04, 2.6, 8), M('#BBB', 0.4), 2.2, 1.3, 1.9));
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.6, 12, 4), new THREE.MeshStandardMaterial({ map: flagTex(), side: THREE.DoubleSide, roughness: 0.8 })); fl.position.set(2.82, 2.3, 1.9); fl.castShadow = true; g.add(fl);
    const bd = makeBuddy(); bd.g.position.set(-0.4, 0, 1.4); bd.g.scale.setScalar(1.25); g.add(bd.g);
    BOLT = new THREE.Mesh(boltGeo(3.2), new THREE.MeshBasicMaterial({ color: '#FFF07A' })); BOLT.position.set(-0.4, 4.5, 1.4); BOLT.visible = false; g.add(BOLT);
    [[-3, 4.2, -3, 1.2], [3, 4.8, -2, 1.0]].forEach(([x, y, z, s]) => g.add(cloud(x, y, z, s)));
    return { bd, fl };
  });
  // 1: bilik tidur (malam)
  addDio(1, g => {
    g.add(island(7, 7, M('#C9A27A', 0.8)));
    g.add(mesh(box(7, 3.6, 0.3, 0.06), M('#5E6FA8', 0.9), 0, 1.8, -3.35)); g.add(mesh(box(0.3, 3.6, 7, 0.06), M('#4E5E96', 0.9), -3.35, 1.8, 0));
    const win = mesh(box(1.6, 1.4, 0.1, 0.05), M('#1E2850', 0.6), 1.4, 2.2, -3.18); g.add(win);
    const moon = new THREE.Mesh(sph(0.32, 24), new THREE.MeshBasicMaterial({ color: '#FFF3C4' })); moon.position.set(1.6, 2.35, -3.1); g.add(moon);
    g.add(mesh(box(4.2, 0.04, 2.6, 0.02), M('#F2B8C8', 0.95), 0.5, 0.02, 0.8));
    const b = bed(); b.position.set(-0.6, 0, -0.9); g.add(b);
    const k = makeRaysha(), bd = makeBuddy(); g.add(k.g); g.add(bd.g); const bl = blanket(); bl.position.add(new THREE.Vector3(-0.6, 0, -0.9)); g.add(bl);
    g.add(mesh(cyl(0.25, 0.3, 0.6, 16), wood, 1.6, 0.3, -1.9)); const lampShade = mesh(cyl(0.18, 0.3, 0.35, 16), M('#FFE6B0', 0.6, { emissive: '#FFC46B', emissiveIntensity: 0.8 }), 1.6, 0.85, -1.9); g.add(lampShade);
    return { k, bd, bl };
  });
  // 2: jalan & basikal
  addDio(2, g => {
    g.add(island(8, 7)); g.add(mesh(box(8, 0.06, 2.2, 0.02), M('#5A5763', 0.8), 0, 0.03, 0.6));
    const dashes = new THREE.Group(); for (let k = 0; k < 6; k++) dashes.add(mesh(box(0.6, 0.02, 0.1, 0.01), M('#FFF4E0', 0.6), -3.5 + k * 1.4, 0.07, 0.6)); g.add(dashes);
    const trees = new THREE.Group(); for (let k = 0; k < 8; k++) trees.add(tree(-4 + k * 1.15, -2.0 - (k % 2) * 0.8, 0.8 + rnd(k) * 0.3)); g.add(trees);
    const tri = tricycle(); tri.position.set(0, 0, 0.5); tri.rotation.y = Math.PI / 2; g.add(tri);
    const k = makeRaysha(); tri.add(k.g); k.g.position.set(0, 0.32, -0.35);
    const bd = makeBuddy(); tri.add(bd.g); bd.g.scale.setScalar(0.5); bd.g.position.set(0, 0.95, 0.98);
    [[-2.5, 4.5, -2.5, 1.1], [2.8, 5.0, -1.5, 0.9]].forEach(([x, y, z, s]) => g.add(cloud(x, y, z, s)));
    return { k, bd, tri, dashes, trees };
  });
  // 3: sekolah
  addDio(3, g => {
    g.add(island(8, 8)); const sh = schoolHouse(); sh.position.set(0, 0, -2.2); g.add(sh);
    const bo = board(); bo.position.set(-2.3, 0, 0.6); bo.rotation.y = 0.5; g.add(bo); bo.scale.setScalar(0.001);
    const ball = mesh(sph(0.22, 20), M('#5B8DB8', 0.4), 1.0, 0.22, 1.5); g.add(ball);
    const k = makeRaysha(), bd = makeBuddy(); g.add(k.g); g.add(bd.g); k.g.position.set(-0.5, 0, 1.4); bd.g.position.set(1.6, 0, 1.2);
    [[-3.2, 2.6], [3.2, 2.8], [3.4, -0.8]].forEach(([x, z]) => g.add(tree(x, z, 0.85)));
    return { k, bd, bo, ball };
  });
  // 4: kawan baik
  addDio(4, g => {
    g.add(island(7, 7, M('#FFC9DA', 0.85)));
    const h = mesh(heartGeo(1.6, 0.35), M('#FF6F91', 0.35), 0, 2.6, -1.8); g.add(h);
    const k = makeRaysha(), bd = makeBuddy(); g.add(k.g); g.add(bd.g); k.g.position.set(-0.45, 0, 0.8); bd.g.position.set(0.55, 0, 0.8);
    const hs = []; for (let i = 0; i < 10; i++) { const m = mesh(heartGeo(0.22, 0.3), M(i % 2 ? '#FF8FB1' : '#E8335A', 0.4)); g.add(m); hs.push(m); }
    return { k, bd, h, hs };
  });
  // 5: makan
  addDio(5, g => {
    g.add(island(8, 7, M('#F2D3A6', 0.85)));
    const k = makeRaysha(), bd = makeBuddy(); g.add(k.g); g.add(bd.g); k.g.position.set(-0.8, 0.0, -0.7); bd.g.position.set(0.9, 0.32, -0.7); g.add(mesh(cyl(0.32, 0.36, 0.32, 20), wood, 0.9, 0.16, -0.7));
    g.add(mesh(box(4.4, 0.14, 1.8, 0.06), wood, 0, 0.55, 0.2)); [[-2, -0.5], [2, -0.5], [-2, 0.9], [2, 0.9]].forEach(([x, z]) => g.add(mesh(cyl(0.07, 0.07, 0.5, 10), wood, x, 0.25, z)));
    const foods = ['chicken', 'sayur', 'nasi', 'noodle', 'egg', 'ais'].map((f, i) => { const m = food(f); m.position.set(-1.75 + i * 0.7, 0.63, 0.45); m.scale.setScalar(0.001); g.add(m); return m; });
    return { k, bd, foods };
  });
  // 6: balik rumah (senja)
  addDio(6, g => {
    g.add(island(8, 8)); const h = house(); h.position.set(0, 0, -2.0); g.add(h);
    g.add(mesh(box(1.0, 0.05, 3.8, 0.02), M('#E7D3B5', 0.9), 0, 0.03, 0.9));
    [[-2.8, -1.2], [2.8, -1.5], [-3, 2.5], [3.1, 2.4]].forEach(([x, z]) => g.add(tree(x, z, 0.95)));
    const k = makeRaysha(), bd = makeBuddy(); g.add(k.g); g.add(bd.g);
    return { k, bd };
  });
  // 7: playground
  addDio(7, g => {
    g.add(island(8, 8)); const sl = slide(); sl.position.set(-0.85, 0, -0.6); g.add(sl); const sw = swing(); sw.position.set(1.15, 0, -1.3); sw.scale.setScalar(0.85); g.add(sw);
    const k = makeRaysha(), bd = makeBuddy(); g.add(k.g); sw.seat.add(bd.g); bd.g.scale.setScalar(0.55); bd.g.position.set(0, -1.28, 0);
    [[-3.2, 2.6], [3.3, 2.8]].forEach(([x, z]) => g.add(tree(x, z, 0.9)));
    return { k, bd, sw, sl };
  });
  // 8: happy (konfeti)
  addDio(8, g => {
    g.add(island(7, 7, M('#FFE08A', 0.8)));
    const k = makeRaysha(), bd = makeBuddy(); g.add(k.g); g.add(bd.g); k.g.position.set(-0.5, 0, 0.6); bd.g.position.set(0.6, 0, 0.6);
    const N = 160, geo = new THREE.BoxGeometry(0.08, 0.02, 0.12), mats = new THREE.MeshStandardMaterial({ roughness: 0.6 }); CONF = new THREE.InstancedMesh(geo, mats, N);
    const cols = ['#FF8FB1', '#FFD447', '#7EC8E3', '#7EBF6B', '#E63B2E']; for (let i = 0; i < N; i++) CONF.setColorAt(i, new THREE.Color(cols[i % 5])); g.add(CONF);
    return { k, bd };
  });
}

// ================================================================ kamera & babak
// syot: [beat mula, diorama, offset kamera (x,y,z), sasaran (x,y,z) relatif diorama, malam?]
let SHOTS;
function buildShots() {
  SHOTS = [
    [-1, 0, [7.5, 7.5, 13], [0, 1.6, 0], 0],
    [E.pika0 - 0.4, 0, [4.5, 3.4, 8.5], [-0.4, 1.4, 1.0], 0],
    [E.l2 - 0.6, 1, [5.2, 5.2, 7.5], [-0.6, 0.9, -0.6], 1],
    [E.main3 - 0.3, 1, [3.8, 3.4, 5.5], [-0.6, 1.2, -0.6], 1],
    [E.l4 - 0.6, 2, [6.5, 2.8, 7.5], [0, 1.1, 0.4], 0],
    [E.l5 - 0.6, 3, [5.5, 4.5, 9.0], [0, 1.2, 0.5], 0],
    [E.belajar - 0.4, 3, [3.0, 2.6, 6.5], [-1.2, 1.2, 0.8], 0],
    [E.l6 - 0.6, 4, [3.2, 2.6, 6.5], [0, 1.4, 0.3], 0],
    [E.l7 - 0.6, 5, [0.0, 3.8, 7.6], [0, 1.1, -0.2], 0],
    [E.chicken - 0.6, 5, [1.4, 2.9, 5.2], [0, 0.95, 0.2], 0],
    [E.l9 - 0.6, 6, [6.5, 4.6, 10.5], [0, 1.2, -0.4], 0.5],
    [E.l10 - 0.6, 7, [1.2, 4.4, 12.0], [0.1, 1.0, 0.1], 0],
    [E.l11 - 0.6, 8, [3.5, 2.4, 6.6], [0, 1.2, 0.5], 0],
    [E.l12 - 0.6, 1, [4.2, 3.8, 6.2], [-0.6, 1.0, -0.6], 1],
    [E.tidur12 - 0.6, 1, [2.6, 3.2, 3.6], [-0.6, 0.9, -1.0], 1],
    [E.outro - 0.4, 1, [10, 9, 13], [-0.6, 1.0, -0.6], 1],
  ];
}
const _v = new THREE.Vector3();
function shotState(sh) { const [, d, off, tg, night] = sh; const c = POS[d]; return { pos: new THREE.Vector3(c[0] + off[0], off[1], c[1] + off[2]), tgt: new THREE.Vector3(c[0] + tg[0], tg[1], c[1] + tg[2]), night }; }
function camState(b) {
  let i = 0; while (i + 1 < SHOTS.length && b >= SHOTS[i + 1][0]) i++;
  const cur = shotState(SHOTS[i]); let st = cur, speed = 0, prevDio = -1;
  const prev = i > 0 ? shotState(SHOTS[i - 1]) : cur, t0 = SHOTS[i][0], dur = SHOTS[i][1] !== (i > 0 ? SHOTS[i - 1][1] : -1) ? 1.3 : 2.0;
  const p = clamp((b - t0) / dur);
  if (i > 0 && p < 1) {
    const e = inOut(p), far = prev.tgt.distanceTo(cur.tgt) > 3;
    const lift = far ? Math.sin(p * Math.PI) * 6 : 0;
    st = { pos: prev.pos.clone().lerp(cur.pos, e).add(new THREE.Vector3(0, lift, 0)), tgt: prev.tgt.clone().lerp(cur.tgt, e), night: lerp(prev.night, cur.night, e) };
    speed = far ? Math.sin(p * Math.PI) : 0; prevDio = SHOTS[i - 1][1];
  }
  // sedikit orbit hidup
  const ang = Math.sin(b * 0.09) * 0.06; const rel = st.pos.clone().sub(st.tgt); rel.applyAxisAngle(new THREE.Vector3(0, 1, 0), ang);
  return { pos: st.tgt.clone().add(rel), tgt: st.tgt, night: st.night, speed, dio: SHOTS[i][1], prevDio };
}

// ================================================================ animasi babak
function animate(b) {
  // 0: Malaysia — kawan kuning jatuh dengan kilat
  { const d = D[0], land = E.pika0 + 0.5, f = clamp((b - (E.pika0 - 0.4)) / 0.9);
    d.bd.g.position.y = b < E.pika0 - 0.4 ? 30 : lerp(7, 0, in3(f));
    d.bd.g.visible = b > E.pika0 - 0.4;
    BOLT.visible = b > E.pika0 - 0.45 && b < land + 0.5 && Math.sin(b * 40) > -0.3;
    const sq = b > land ? Math.max(0, 1 - (b - land) * 2) * 0.3 : 0; d.bd.p.root.scale.set(1 + sq, 1 - sq, 1 + sq);
    animBuddy(d.bd, { pose: b > land + 0.6 ? 'cheer' : 'idle', wave: true, expr: b > land ? 'laugh' : 'wow' });
    const pos = d.fl.geometry.attributes.position; for (let i = 0; i < pos.count; i++) { const x = pos.getX(i); pos.setZ(i, Math.sin(x * 4 - b * 3) * 0.06 * (x + 0.6)); } pos.needsUpdate = true; }
  // 1: bilik — tidur / main / tidur
  { const d = D[1], playing = (b > E.main3 - 0.2 && b < E.tidur3 + 0.3) || (b > E.main12 - 0.2 && b < E.tidur12 - 0.2);
    const lieK = (x, z) => { d.k.g.position.set(x, 0.72, z); d.k.g.rotation.set(-Math.PI / 2, 0, 0); };
    if (playing) { d.k.g.position.set(-1.0, 0.75 + Math.abs(Math.sin(b * Math.PI)) * 0.25, -0.5); d.k.g.rotation.set(0, 0.35, 0); d.bd.g.position.set(-0.05, 0.75 + Math.abs(Math.sin(b * Math.PI + 1)) * 0.3, -0.4); d.bd.g.rotation.set(0, -0.35, 0); d.bd.g.scale.setScalar(0.62); }
    else { lieK(-0.95, -0.55); d.bd.g.position.set(-0.15, 0.95, -0.95); d.bd.g.rotation.set(-1.2, 0, 0.2); d.bd.g.scale.setScalar(0.55); }
    animKid(d.k, { pose: playing ? 'cheer' : 'lie', expr: playing ? 'laugh' : 'sleep' });
    animBuddy(d.bd, { pose: playing ? 'jump' : 'idle', expr: playing ? 'laugh' : 'sleep' });
    d.bl.visible = !playing; }
  // 2: basikal
  { const d = D[2], sp = b * 0.9; d.dashes.position.x = -((sp * 1.4) % 1.4); d.trees.position.x = -((sp * 0.8) % 1.15);
    d.tri.wheels.forEach(w => w.rotation.x = -sp * 4); d.tri.position.y = Math.abs(Math.sin(b * Math.PI * 2)) * 0.03;
    animKid(d.k, { pose: 'ride', expr: b > E.basikal ? 'laugh' : 'happy' }); animBuddy(d.bd, { pose: 'idle', wave: true, expr: 'happy' }); }
  // 3: sekolah — main bola, kemudian belajar
  { const d = D[3], learn = b > E.belajar - 0.3;
    const bs = out3(clamp((b - (E.belajar - 0.3)) / 0.8)); d.bo.scale.setScalar(Math.max(0.001, back(bs) * 1.0));
    if (!learn) { const p = (b * 0.5) % 1; d.ball.position.set(lerp(-0.2, 1.3, Math.abs(p * 2 - 1)), 0.22 + Math.sin(p * Math.PI * 2) ** 2 * 1.2, 1.5); }
    else d.ball.position.set(1.6, 0.22, 2.4);
    d.k.g.rotation.y = learn ? -0.6 : 0.3; d.bd.g.rotation.y = learn ? -0.7 : -0.3;
    animKid(d.k, { pose: learn ? 'raise' : (b > E.main5 ? 'jump' : 'idle'), expr: learn ? 'wow' : 'laugh' }); animBuddy(d.bd, { pose: learn ? 'idle' : 'jump', expr: 'happy', wave: learn }); }
  // 4: kawan baik
  { const d = D[4], k2 = pop(E.kawan, 0.8); d.h.scale.setScalar(Math.max(0.001, k2 * (1 + 0.05 * Math.sin(b * Math.PI * 2)))); d.h.rotation.y = Math.sin(b * 0.8) * 0.3;
    d.k.g.rotation.y = 0.35; d.bd.g.rotation.y = -0.35;
    animKid(d.k, { pose: 'hug', expr: b > E.kawan ? 'love' : 'happy' }); animBuddy(d.bd, { pose: 'cheer', expr: 'laugh' });
    d.hs.forEach((m, i) => { const p = ((b * 0.35 + i / 10) % 1); m.position.set((rnd(i) - 0.5) * 5, 0.5 + p * 4.5, (rnd(i + 5) - 0.5) * 3); m.rotation.y = b + i; m.scale.setScalar(Math.max(0.001, Math.sin(p * Math.PI) * pop(E.l6, 0.6))); }); }
  // 5: makan
  { const d = D[5], eating = b > E.makan7 - 0.2;
    [E.chicken, E.sayur, E.nasi, E.noodle, E.egg, E.ais].forEach((bt, i) => { const s2 = back(clamp((b - bt + 0.15) / 0.6)); d.foods[i].scale.setScalar(Math.max(0.001, s2 * (i === 5 ? 1.0 : 1.1))); d.foods[i].rotation.y = b * 0.4 + i; d.foods[i].position.y = 0.63 + (s2 < 1 ? (1 - s2) * 0.6 : 0); });
    animKid(d.k, { pose: eating ? 'eat' : 'idle', expr: b > E.ais ? 'love' : (eating ? 'eat' : 'happy') }); animBuddy(d.bd, { pose: b > E.banyak ? 'jump' : 'idle', expr: eating ? 'laugh' : 'happy' }); }
  // 6: balik rumah
  { const d = D[6], p = clamp((b - E.l9) / 6), z = lerp(1.8, -0.5, p);
    d.k.g.position.set(-0.35, 0, z); d.bd.g.position.set(0.45, 0, z + 0.1); d.k.g.rotation.y = Math.PI; d.bd.g.rotation.y = Math.PI;
    animKid(d.k, { pose: p < 1 ? 'walk' : 'wave', expr: 'happy' }); animBuddy(d.bd, { pose: 'walk', expr: 'happy' }); }
  // 7: playground — gelongsor & buaian
  { const d = D[7], sp = clamp(((b - E.main10) % 4) / 2.2);
    if (b < E.main10) { d.k.g.position.set(-0.4, 0, 1.6); d.k.g.rotation.set(0, 0, 0); animKid(d.k, { pose: 'idle', expr: 'happy' }); }
    else { const e = inOut(sp), y = lerp(1.38, -0.02, e), z = lerp(-0.2, 1.4, e); d.k.g.position.set(-0.85, sp < 1 ? y : 0, sp < 1 ? z : 1.5); d.k.g.rotation.set(sp < 1 ? -0.25 : 0, 0, 0); animKid(d.k, { pose: sp < 1 ? 'sit' : 'cheer', expr: 'laugh' }); }
    d.sw.seat.rotation.x = Math.sin(b * Math.PI * 0.9) * 0.45; animBuddy(d.bd, { pose: 'idle', wave: true, expr: 'laugh' }); }
  // 8: happy — konfeti
  { const d = D[8], t = Math.max(0, b - E.happy + 0.4);
    animKid(d.k, { pose: 'jump', expr: 'laugh' }); animBuddy(d.bd, { pose: 'jump', expr: 'laugh' });
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e3 = new THREE.Euler();
    for (let i = 0; i < CONF.count; i++) { const a = rnd(i) * 6.283, sp = 1.5 + rnd(i + 3) * 2.5, up = 4 + rnd(i + 7) * 4; const x = Math.cos(a) * sp * t * 0.6, z = Math.sin(a) * sp * t * 0.6, y = 0.8 + up * t * 0.55 - 2.2 * t * t * 0.55; e3.set(t * 6 + i, t * 4, i); q.setFromEuler(e3); m4.compose(new THREE.Vector3(x, Math.max(0.05, y), z), q, new THREE.Vector3(t > 0 ? 1 : 0.0001, 1, 1)); CONF.setMatrixAt(i, m4); }
    CONF.instanceMatrix.needsUpdate = true; }
}

// ================================================================ overlay 2D
const ACC = '#FF6B35', INK = '#2B2024', CREAM = '#FFF4E0', YEL = '#FFD447', PINK = '#FF8FB1';
function skyBg(night, warm) {
  const g = ctx.createLinearGradient(0, 0, 0, H);
  const top = night > 0.5 ? '#1C2350' : (warm > 0 ? '#F7A27A' : '#8FD0F0'), bot = night > 0.5 ? '#4A3F7B' : (warm > 0 ? '#FFE0B5' : '#FFF1D6');
  g.addColorStop(0, top); g.addColorStop(1, bot); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  if (night > 0.5) for (let i = 0; i < 60; i++) { ctx.fillStyle = `rgba(255,245,210,${0.4 + 0.4 * Math.sin(S.B * 2 + i)})`; ctx.beginPath(); ctx.arc(rnd(i) * W, rnd(i + 9) * H * 0.6, 2 + rnd(i + 3) * 2.5, 0, 7); ctx.fill(); }
}
function overlay(cs) {
  const b = S.B; ctx.setTransform(1, 0, 0, 1, 0, 0); S.ZK = 1;
  if (b < E.l2 + 0.6) {
    const o = 1 - in3(P(E.l2 - 0.4, E.l2 + 0.4)), yo = -P(E.l2 - 0.4, E.l2 + 0.4) * 300;
    ctx.save(); ctx.globalAlpha = o;
    bigText(ctx, 'Apa jadi kalau', 540, 230 + yo, 88, { scale: pop(0, 0.7) });
    bigText(ctx, 'PIKACHU', 540, 345 + yo, 120, { scale: pop(E.pika0, 0.6), fill: YEL, stroke: '#7A4A12' });
    const s3 = pop(E.malaysia, 0.7);
    if (s3 > 0) { ctx.save(); ctx.translate(540, 470 + yo); ctx.rotate(-0.03); ctx.scale(s3, s3); fillP(ctx, ACC, cc => rr(cc, -380, -64, 760, 128, 24), 1.2); ctx.restore(); bigText(ctx, 'ada di Malaysia?', 540, 470 + yo, 88, { scale: s3, rot: -0.03, stroke: '#7A2A12' }); }
    ctx.restore();
  }
  [[E.tidur1, E.l3, 'TIDUR'], [E.main3, E.l4, 'MAIN & TIDUR'], [E.sekolah4, E.l5, 'KE SEKOLAH'], [E.main5, E.belajar, 'MAIN'], [E.belajar, E.l6, 'BELAJAR'],
   [E.kawan, E.l7, 'KAWAN BAIK'], [E.makan7, E.chicken, 'MAKAN!'], [E.balik, E.l10, 'BALIK RUMAH'], [E.playground, E.l11, 'PLAYGROUND'], [E.happy, E.l12, 'HAPPY!'], [E.tidur12, E.outro, 'SAMPAI TIDUR...']].forEach(([b0, b1, t]) => {
    const s = life(b0, b1 - 0.6, 0.5, 0.3); if (s > 0) bigText(ctx, t, 540, 230, 104, { scale: s });
  });
  [[E.chicken, 'CHICKEN'], [E.sayur, 'VEGETABLE'], [E.nasi, 'NASI'], [E.noodle, 'NOODLE'], [E.egg, 'EGG'], [E.ais, 'ICE CREAM']].forEach(([bt, t], i, arr) => {
    const nx = i + 1 < arr.length ? arr[i + 1][0] : E.l9; const s = life(bt, nx - 0.3, 0.5, 0.25); if (s > 0) bigText(ctx, t, 540, 240, 110, { scale: s, fill: [CREAM, '#BDF0A0', CREAM, YEL, '#FFE9A0', PINK][i] });
  });
  // Zzz
  if (cs.dio === 1 && cs.night > 0.5) { const sleeping = !((b > E.main3 - 0.2 && b < E.tidur3 + 0.3) || (b > E.main12 - 0.2 && b < E.tidur12 - 0.2)); if (sleeping) for (let k = 0; k < 3; k++) { const p = ((b * 0.4 + k / 3) % 1); ctx.save(); ctx.globalAlpha = 1 - p; bigText(ctx, 'Z', 470 + p * 160 + k * 40, 760 - p * 300, 70 + k * 20, { fill: '#BFD8FF', stroke: '#1C2350' }); ctx.restore(); } }
}
function outroCard() {
  const b = S.B; if (b < E.outro + 1) return;
  const s = pop(E.outro + 1, 0.7);
  ctx.save(); ctx.fillStyle = `rgba(20,16,40,${0.35 * Math.min(1, s)})`; ctx.fillRect(0, 0, W, H); ctx.restore();
  bigText(ctx, 'Kawan baik', 540, 760, 120, { scale: s, fill: YEL, stroke: '#3A2A60' });
  bigText(ctx, 'selamanya!', 540, 890, 110, { scale: pop(E.outro + 1.4, 0.7), stroke: '#3A2A60' });
  label(ctx, 'follow untuk cerita seterusnya', 540, 1040, { scale: pop(E.outro + 2, 0.6), size: 40, bg: CREAM });
}
function drawCaptions() {
  const t = S.B * BEAT; if (S.B > E.outro - 0.3) return;
  const cap = CAPS.find(k => t >= k.start && t < k.end); if (!cap || cap.hidden) return;
  const age = (t - cap.start) / BEAT;
  caption(ctx, cap.segs, 540, 1560, { scale: 0.9 + 0.1 * back(clamp(age / 0.35)), alpha: clamp(age / 0.15) });
}

// ================================================================ render
async function renderFrame(t) {
  const b = t / BEAT; S.B = b;
  animate(b);
  const cs = camState(b);
  cam.position.copy(cs.pos); cam.lookAt(cs.tgt);
  D.forEach((d, i) => { d.g.visible = i === cs.dio || i === cs.prevDio; });
  const night = cs.night >= 0.99 ? 1 : cs.night <= 0.01 ? 0 : cs.night, warm = cs.dio === 6 ? 1 : 0;
  HEMI.intensity = lerp(1.25, 0.55, night); HEMI.color.set(night > 0.5 ? '#9FB4FF' : (warm ? '#FFD9B0' : '#FFF6E6'));
  SUN.intensity = lerp(2.4, 0.9, night); SUN.color.set(night > 0.5 ? '#9DB6FF' : (warm ? '#FFC08A' : '#FFFFFF'));
  SUN.position.copy(cs.tgt).add(new THREE.Vector3(4, 9, 5)); SUN.target.position.copy(cs.tgt);
  LAMP.position.set(POS[1][0] + 1.6, 1.6, POS[1][1] - 1.6); LAMP.intensity = night > 0.5 ? 9 : 0;
  R.render(scene, cam);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  skyBg(night, warm);
  if (cs.speed > 0.05) { ctx.filter = `blur(${Math.round(cs.speed * 10)}px)`; }
  ctx.drawImage(glc, 0, 0, W, H); ctx.filter = 'none';
  overlay(cs); drawCaptions(); outroCard();
  grain(ctx, 0.05); vignette(ctx, 0.25);
  const endB = TL.totalBeats + TL.tailSeconds / BEAT, fo = P(endB - 1.2, endB);
  if (fo > 0) { ctx.fillStyle = `rgba(0,0,0,${fo})`; ctx.fillRect(0, 0, W, H); }
}
window.ready = (async () => {
  TL = await (await fetch('timeline.json')).json();
  CAPS = await (await fetch('captions.json')).json();
  E = await (await fetch('events.json')).json();
  BEAT = 60 / TL.bpm;
  await document.fonts.load("800 50px 'Baloo 2'"); await document.fonts.load('900 50px Nunito'); await document.fonts.ready;
  buildWorld(); buildShots();
  window.DURATION = TL.totalBeats * BEAT + TL.tailSeconds;
  await renderFrame(0);
  return true;
})();
window.renderFrame = renderFrame;
