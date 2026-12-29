// GR86 RC 2024 — versi gaya "editorial collage" (ilustrasi dari footage pengguna, kertas, highlighter, pen merah).
// Bahagian 1 (0 – 24.35 s). Masa dikunci pada perkataan VO (vo_timing.json).
'use strict';
const Q = new URLSearchParams(location.search);
const OW = +(Q.get('w') || 1080), SC = OW / 1080;
const W = 1080, H = 1920;
const cv = document.getElementById('c'); cv.width = OW; cv.height = Math.round(H * SC);
const ctx = cv.getContext('2d');

// ---------------------------------------------------------------- warna gaya rujukan
const INK = '#1E1A17', CREAM = '#EFEBE3', STRIP = '#F5F2EA', PINK = '#E58DB7', HILITE = 'rgba(247,212,64,0.92)', PEN = '#C9232B', CAPBG = '#172024';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const P = (t, a, b) => clamp((t - a) / (b - a));
const out3 = x => 1 - Math.pow(1 - clamp(x), 3);
const out5 = x => 1 - Math.pow(1 - clamp(x), 5);
const inOut = x => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const back = (x, s = 1.4) => { x = clamp(x); if (x <= 0) return 0; x -= 1; return x * x * ((s + 1) * x + s) + 1; };
const rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

let VT, T = {}, DURATION = 24.35;
const LS = i => VT.lines[i].start;
function Wd(line, word, nth = 0, lag = 0.04) {
  const ws = VT.lines[line].words.filter(w => w.w.toLowerCase().replace(/[.,?!]/g, '').startsWith(word.toLowerCase()));
  const w = ws[Math.min(nth, ws.length - 1)];
  return (w ? Math.max(w.t, LS(line) - 0.05) : LS(line)) + lag;
}

// ---------------------------------------------------------------- aset
const IMG = {};
const loadImg = src => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = src; });
// tekstur kertas (bunyi halus + gentian)
function paper(col, seed, w = W, h = H) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  g.fillStyle = col; g.fillRect(0, 0, w, h);
  const id = g.getImageData(0, 0, w, h), d = id.data;
  for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - 0.5) * 14; d[i] += n; d[i + 1] += n; d[i + 2] += n; }
  g.putImageData(id, 0, 0);
  g.globalAlpha = 0.05; g.strokeStyle = '#000';
  for (let i = 0; i < 260; i++) { const x = rnd(seed + i) * w, y = rnd(seed + i * 3.1) * h, a = rnd(seed + i * 7) * 6.28, l = 8 + rnd(i * 5 + seed) * 30; g.lineWidth = 0.6; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  g.globalAlpha = 1;
  // vinyet lembut kertas
  const r = g.createRadialGradient(w / 2, h / 2, h * 0.2, w / 2, h / 2, h * 0.75);
  r.addColorStop(0, 'rgba(0,0,0,0)'); r.addColorStop(1, 'rgba(60,30,20,0.10)'); g.fillStyle = r; g.fillRect(0, 0, w, h);
  return c;
}

// ---------------------------------------------------------------- teks & elemen kertas
function font(c, size, f = 'Bask') { c.font = `${size}px ${f}`; }
function tw(c, s, size, f = 'Bask') { c.save(); font(c, size, f); const w = c.measureText(s).width; c.restore(); return w; }
// highlighter kuning di belakang perkataan (lap kiri->kanan, hujung kasar)
function hilite(c, x, y, w, h, k, seed = 1) {
  if (k <= 0) return;
  c.save(); c.fillStyle = HILITE;
  const ww = w * out3(k);
  c.beginPath(); c.moveTo(x - 6, y - h / 2 + 4 * rnd(seed));
  c.lineTo(x + ww, y - h / 2 + 3 * rnd(seed + 1)); c.lineTo(x + ww + 6, y + h / 2 - 2 * rnd(seed + 2)); c.lineTo(x - 4, y + h / 2 + 3 * rnd(seed + 3)); c.closePath(); c.fill();
  c.restore();
}
// garisan pen merah tangan (beralun), dilukis ikut k
function penLine(c, x1, y1, x2, y2, k, o = {}) {
  if (k <= 0) return;
  const n = 40, wob = o.wob ?? 5, seed = o.seed ?? 3;
  c.save(); c.strokeStyle = o.col || PEN; c.lineWidth = o.w || 7; c.lineCap = 'round'; c.lineJoin = 'round';
  c.beginPath();
  const m = Math.max(2, Math.round(n * out3(k)));
  for (let i = 0; i <= m; i++) {
    const u = i / n, x = lerp(x1, x2, u), y = lerp(y1, y2, u) + Math.sin(u * 9 + seed) * wob * (0.5 + 0.5 * Math.sin(u * 3 + seed));
    i ? c.lineTo(x, y) : c.moveTo(x, y);
  }
  c.stroke(); c.restore();
}
// bulatan pensel merah (lebih sedikit dari 360°, berjejak)
function penCircle(c, x, y, rx, ry, k, o = {}) {
  if (k <= 0) return;
  const seed = o.seed ?? 2, span = Math.PI * 2.15, a0 = o.a0 ?? -2.4;
  c.save(); c.strokeStyle = o.col || PEN; c.lineWidth = o.w || 8; c.lineCap = 'round';
  c.beginPath();
  const n = 80, m = Math.round(n * out3(k));
  for (let i = 0; i <= m; i++) {
    const u = i / n, a = a0 + u * span, j = 1 + 0.05 * Math.sin(u * 7 + seed) + u * 0.06;
    const px = x + Math.cos(a) * rx * j, py = y + Math.sin(a) * ry * j;
    i ? c.lineTo(px, py) : c.moveTo(px, py);
  }
  c.stroke(); c.restore();
}
// jalur kertas berlabel (seperti "Owner pertama?" dalam rujukan). parts: [[teks, {hl:k, ul:k}], ...]
function strip(c, x, y, parts, o = {}) {
  const size = o.size || 74, padX = o.padX ?? 34, padY = o.padY ?? 22, rot = o.rot ?? -0.015, k = o.k ?? 1;
  if (k <= 0) return;
  const ws = parts.map(([s]) => tw(c, s, size)), tot = ws.reduce((a, b) => a + b, 0);
  const bw = tot + padX * 2, bh = size * 1.12 + padY * 2;
  c.save(); c.translate(x, y); c.rotate(rot); const sc = o.pop === false ? 1 : lerp(0.92, 1, out3(k)); c.scale(sc, sc); c.globalAlpha = clamp(k * 1.6);
  if (o.bg !== false) {
    c.shadowColor = 'rgba(0,0,0,0.28)'; c.shadowBlur = 18; c.shadowOffsetY = 8;
    c.fillStyle = STRIP; c.fillRect(-bw / 2, -bh / 2, bw, bh); c.shadowColor = 'transparent';
  }
  let cx = -tot / 2;
  parts.forEach(([s, f = {}], i) => {
    if (f.hl) hilite(c, cx - 4, 4, ws[i] + 8, size * 0.86, f.hl, i + 7);
    cx += ws[i];
  });
  font(c, size); c.fillStyle = o.col || INK; c.textBaseline = 'middle'; c.textAlign = 'left';
  cx = -tot / 2;
  parts.forEach(([s, f = {}], i) => {
    c.fillText(s, cx, 4);
    if (f.ul) penLine(c, cx, size * 0.58, cx + ws[i], size * 0.62, f.ul, { w: 6, wob: 4, seed: i + 2 });
    if (f.st) penLine(c, cx - 8, 6, cx + ws[i] + 8, 0, f.st, { w: 9, wob: 3, seed: i + 5 });
    cx += ws[i];
  });
  c.restore();
}
// kapsyen kotak hitam (gaya rujukan)
let CAPS = [];
function buildCaps() {
  const caps = [];
  VT.lines.forEach((l, li) => {
    const ws = l.words.map(w => ({ ...w })); const toks = [];
    for (const w of ws) { if (/^[.,\-]/.test(w.w) && toks.length) toks[toks.length - 1].w += w.w.replace(/^-/, '-'); else toks.push(w); }
    let g = [];
    const flush = () => { if (g.length) caps.push({ a: g[0].t, words: g.map(x => x.w), li }); g = []; };
    toks.forEach((w, i) => {
      g.push(w);
      const nx = toks[i + 1], txt = g.map(x => x.w).join(' ');
      if (/[.,?!]$/.test(w.w) && txt.length > 10 || txt.length > 26 || (nx && nx.t - w.t > 0.6)) flush();
    });
    flush();
  });
  caps.forEach((c, i) => { const nx = caps[i + 1]; c.b = nx && nx.li === c.li ? nx.a : VT.lines[c.li].end + 0.25; });
  return caps;
}
function captions(c, t) {
  const cp = CAPS.find(x => t >= x.a - 0.05 && t < x.b);
  if (!cp) return;
  const size = 46, lh = 58, max = 560;
  font(c, size, 'Rob');
  const lines = []; let cur = '';
  for (const w of cp.words) { const s = cur ? cur + ' ' + w : w; if (c.measureText(s).width > max && cur) { lines.push(cur); cur = w; } else cur = s; }
  lines.push(cur);
  const y0 = 1420 - (lines.length - 1) * lh / 2;
  lines.forEach((s, i) => {
    const w = c.measureText(s).width, y = y0 + i * lh;
    c.fillStyle = CAPBG; c.fillRect(540 - w / 2 - 16, y - lh / 2 - (i ? 0 : 6), w + 32, lh + (i ? 0 : 6) + (i === lines.length - 1 ? 6 : 0));
  });
  lines.forEach((s, i) => { c.fillStyle = '#FFFFFF'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, 540, y0 + i * lh + 2); });
}
// papan flip (gaya odometer rujukan) — sel berpusing ke aksara sasaran
function flipBoard(c, x, y, target, t, t0, o = {}) {
  const n = target.length, cw = o.cw || 74, ch = o.ch || 104, gap = 8, bw = n * cw + (n - 1) * gap + 40, bh = ch + 36;
  c.save(); c.translate(x, y);
  c.shadowColor = 'rgba(0,0,0,0.45)'; c.shadowBlur = 20; c.shadowOffsetY = 8;
  c.fillStyle = '#121a1c'; c.beginPath(); c.roundRect(-bw / 2, -bh / 2, bw, bh, 18); c.fill(); c.shadowColor = 'transparent';
  c.strokeStyle = 'rgba(255,255,255,0.18)'; c.lineWidth = 3; c.stroke();
  const CH = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
  for (let i = 0; i < n; i++) {
    const cx = -bw / 2 + 20 + i * (cw + gap);
    const g = c.createLinearGradient(0, -ch / 2, 0, ch / 2); g.addColorStop(0, '#2a3436'); g.addColorStop(0.5, '#1b2325'); g.addColorStop(0.5, '#151c1e'); g.addColorStop(1, '#202a2c');
    c.fillStyle = g; c.fillRect(cx, -ch / 2, cw, ch);
    const tg = target[i]; if (tg === ' ') continue;
    const settle = t0 + 0.12 * i + 0.5, spinning = t < settle;
    let s = tg, dy = 0;
    if (spinning) { const f = Math.floor((t - t0) * 22 + i * 3); s = CH[Math.abs(f + i * 7) % CH.length]; dy = ((t - t0) * 22 % 1) * ch * 0.25; }
    c.save(); c.beginPath(); c.rect(cx, -ch / 2, cw, ch); c.clip();
    font(c, ch * 0.72, 'Rob7'); c.fillStyle = '#EDE6D6'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText(s, cx + cw / 2, 4 - dy); c.restore();
    c.fillStyle = 'rgba(0,0,0,0.55)'; c.fillRect(cx, -1.5, cw, 3);
  }
  c.restore();
}

// ---------------------------------------------------------------- kereta & latar
const CAR = { F: [0.658, 0.764], R: [0.979, 0.57] };   // pusat roda dalam imej kereta (nisbah)
function drawCar(c, img, x, y, w, o = {}) {      // x,y = kiri-atas
  const h = w * img.height / img.width;
  // bayang sentuhan tanah
  c.save(); c.globalAlpha = o.shadow ?? 0.55;
  const g = c.createRadialGradient(x + w * 0.5, y + h * 0.95, 10, x + w * 0.5, y + h * 0.95, w * 0.55);
  g.addColorStop(0, 'rgba(0,0,0,0.6)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  c.fillStyle = g; c.beginPath(); c.ellipse(x + w * 0.52, y + h * 0.93, w * 0.55, h * 0.12, -0.12, 0, 7); c.fill(); c.restore();
  c.drawImage(img, x, y, w, h);
  return h;
}
function bgCover(c, img, s = 1, fx = 0.5, fy = 0.5) {
  const b = Math.max(W / img.width, H / img.height) * s, w = img.width * b, h = img.height * b;
  c.drawImage(img, (W - w) * fx, (H - h) * fy, w, h);
}
function cam(c, s, fx, fy) { c.translate(fx * W, fy * H); c.scale(s, s); c.translate(-fx * W, -fy * H); }

// speaker ilustrasi
function speaker(c, x, y, r, k) {
  if (k <= 0) return;
  c.save(); c.translate(x, y); const s = back(k); c.scale(s, s);
  c.shadowColor = 'rgba(0,0,0,0.35)'; c.shadowBlur = 30; c.shadowOffsetY = 14;
  c.fillStyle = '#1b1c1f'; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill(); c.shadowColor = 'transparent';
  for (let i = 0; i < 6; i++) { const a = i / 6 * 6.28 + 0.5; c.fillStyle = '#9a9ca2'; c.beginPath(); c.arc(Math.cos(a) * r * 0.9, Math.sin(a) * r * 0.9, r * 0.035, 0, 7); c.fill(); }
  let g = c.createRadialGradient(-r * 0.2, -r * 0.25, r * 0.1, 0, 0, r * 0.82);
  g.addColorStop(0, '#5a5d63'); g.addColorStop(1, '#202226'); c.fillStyle = g; c.beginPath(); c.arc(0, 0, r * 0.8, 0, 7); c.fill();
  g = c.createRadialGradient(r * 0.1, r * 0.15, r * 0.05, 0, 0, r * 0.66);
  g.addColorStop(0, '#3a3c41'); g.addColorStop(0.7, '#2a2c30'); g.addColorStop(1, '#141517'); c.fillStyle = g; c.beginPath(); c.arc(0, 0, r * 0.66, 0, 7); c.fill();
  g = c.createRadialGradient(-r * 0.06, -r * 0.08, 2, 0, 0, r * 0.22);
  g.addColorStop(0, '#8b8e94'); g.addColorStop(1, '#2e3034'); c.fillStyle = g; c.beginPath(); c.arc(0, 0, r * 0.22, 0, 7); c.fill();
  c.strokeStyle = 'rgba(255,255,255,0.12)'; c.lineWidth = 3; c.beginPath(); c.arc(0, 0, r * 0.74, 3.6, 5.2); c.stroke();
  c.restore();
}
// slot radio kosong (seperti plat "belum berdaftar" dalam rujukan)
function radioSlot(c, x, y, k) {
  if (k <= 0) return;
  c.save(); c.translate(x, y); const s = back(k); c.scale(s, s);
  c.shadowColor = 'rgba(0,0,0,0.35)'; c.shadowBlur = 26; c.shadowOffsetY = 12;
  let g = c.createLinearGradient(0, -130, 0, 130); g.addColorStop(0, '#2c2f33'); g.addColorStop(1, '#16181b');
  c.fillStyle = g; c.beginPath(); c.roundRect(-330, -120, 660, 240, 26); c.fill(); c.shadowColor = 'transparent';
  c.fillStyle = '#0c0d0f'; c.beginPath(); c.roundRect(-290, -80, 580, 160, 14); c.fill();
  c.strokeStyle = '#4a4e55'; c.lineWidth = 9; c.lineCap = 'round';
  for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(-235 + i * 84, 0); c.lineTo(-185 + i * 84, 0); c.stroke(); }
  for (const sx of [-300, 300]) { c.fillStyle = '#3c4046'; c.beginPath(); c.arc(sx, 92, 9, 0, 7); c.fill(); }
  c.restore();
}
// dokumen spek (gaya auction sheet)
function specSheet(c, x, y, rot, k, t) {
  if (k <= 0) return;
  c.save(); c.translate(x, y); c.rotate(rot);
  const w = 860, h = 1060;
  c.shadowColor = 'rgba(0,0,0,0.35)'; c.shadowBlur = 40; c.shadowOffsetY = 18;
  c.fillStyle = '#F7F5EF'; c.fillRect(-w / 2, -h / 2, w, h); c.shadowColor = 'transparent';
  c.strokeStyle = '#3b3b3b'; c.lineWidth = 2;
  font(c, 54); c.fillStyle = INK; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('Spesifikasi GR86', -w / 2 + 50, -h / 2 + 80);
  c.save(); c.strokeStyle = PEN; c.lineWidth = 4; c.strokeRect(w / 2 - 230, -h / 2 + 50, 180, 62); font(c, 34, 'Rob7'); c.fillStyle = PEN; c.textAlign = 'center'; c.fillText('CONTOH', w / 2 - 140, -h / 2 + 82); c.restore();
  const cols = [-w / 2 + 50, -w / 2 + 290, -w / 2 + 470, -w / 2 + 650, w / 2 - 50], top = -h / 2 + 170, rh = 150;
  const rows = [['', 'RZ', 'SZ', 'RC'], ['Rim', '18" alloy', '17" alloy', '16" besi'], ['Speaker', 'Penuh', 'Penuh', '2 je'], ['Skrin / radio', 'Ada', 'Ada', 'Tiada'], ['Gear', 'Auto / Manual', 'Auto / Manual', 'Manual'], ['Hiasan', 'Lengkap', 'Separuh', 'Kosong']];
  c.lineWidth = 2; c.strokeStyle = '#555';
  for (let r = 0; r <= rows.length; r++) { c.beginPath(); c.moveTo(cols[0], top + r * rh - (r ? 50 : 0) + (r ? 0 : 0)); }
  rows.forEach((row, r) => {
    const yy = top + (r ? 60 + (r - 1) * rh + rh / 2 : 20);
    if (r) { c.beginPath(); c.moveTo(cols[0], yy - rh / 2); c.lineTo(cols[4], yy - rh / 2); c.stroke(); }
    row.forEach((cell, i) => {
      if (!cell) return;
      const cx = i ? (cols[i] + cols[i + 1]) / 2 : cols[0] + 6;
      font(c, r ? (i ? 30 : 32) : 46, r ? (i ? 'Rob' : 'Rob7') : 'Bask'); c.fillStyle = INK; c.textAlign = i ? 'center' : 'left';
      if (cell.includes(' / ') && i) { const [a, b] = cell.split(' / '); c.fillText(a + ' /', cx, yy - 18); c.fillText(b, cx, yy + 20); }
      else c.fillText(cell, cx, yy);
    });
  });
  c.beginPath(); c.moveTo(cols[0], top + 60 + 5 * rh - rh / 2 + rh); c.lineTo(cols[4], top + 60 + 5 * rh - rh / 2 + rh); c.stroke();
  for (const i of [1, 2, 3]) { c.beginPath(); c.moveTo(cols[i], top - 30); c.lineTo(cols[i], top + 60 + 5 * rh + rh / 2); c.stroke(); }
  c.restore();
  return { cols, top, rh, w, h };
}
function stampMark(c, x, y, rot, k, word) {
  if (k <= 0) return;
  c.save(); c.translate(x, y); c.rotate(rot); const s = lerp(1.6, 1, out5(k)); c.scale(s, s); c.globalAlpha = clamp(k * 3) * 0.9;
  c.strokeStyle = PEN; c.lineWidth = 10; c.strokeRect(-170, -70, 340, 140);
  font(c, 104, 'Rob7'); c.fillStyle = PEN; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(word, 0, 6);
  // tekstur dakwat tak sekata
  c.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < 90; i++) { c.globalAlpha = 0.5; c.beginPath(); c.arc((rnd(i) - 0.5) * 340, (rnd(i + 50) - 0.5) * 140, 2 + rnd(i + 9) * 5, 0, 7); c.fill(); }
  c.restore();
}
function stampHandle(c, x, y, k) {     // pemegang cop kayu turun-naik
  if (k <= 0 || k >= 1) return;
  const d = k < 0.45 ? 1 - out3(k / 0.45) : in3x((k - 0.55) / 0.45);
  const yy = y - 40 - d * 900;
  c.save(); c.translate(x, yy);
  c.shadowColor = 'rgba(0,0,0,0.4)'; c.shadowBlur = 30; c.shadowOffsetY = 20;
  let g = c.createLinearGradient(-180, 0, 180, 0); g.addColorStop(0, '#5b3a22'); g.addColorStop(0.5, '#9a6a42'); g.addColorStop(1, '#4a2e1a');
  c.fillStyle = g; c.fillRect(-180, -60, 360, 60);
  g = c.createLinearGradient(-60, 0, 60, 0); g.addColorStop(0, '#6b4429'); g.addColorStop(0.5, '#b07b4d'); g.addColorStop(1, '#5a3820');
  c.fillStyle = g; c.fillRect(-45, -260, 90, 205);
  c.beginPath(); c.ellipse(0, -270, 80, 50, 0, 0, 7); c.fill();
  c.restore();
}
const in3x = x => Math.pow(clamp(x), 3);

// ================================================================ BABAK 1a — jalan, kereta kosong
function shotStreet(c, t) {
  const s = lerp(1.0, 1.05, P(t, 0, T.rim)), zoomW = out5(P(t, T.rim - 0.25, T.rim + 0.45));
  c.save();
  // zum ke roda depan pada "Rim besi"
  const carW = 1000, carX = 40, carY = 1395 - carW * IMG.rc.height / IMG.rc.width;
  const wx = carX + carW * CAR.F[0], wy = carY + carW * IMG.rc.height / IMG.rc.width * CAR.F[1];
  cam(c, s, 0.5, 0.55);
  if (zoomW > 0) { const zs = 1 + zoomW * 1.4; c.translate(lerp(0, 540 - zs * wx, zoomW), lerp(0, 860 - zs * wy, zoomW)); c.scale(zs, zs); }
  bgCover(c, IMG.street, 1.0, 0.5, 0.48);
  const carS = lerp(0.985, 1, out3(P(t, 0, 1.2)));
  c.save(); c.translate(540, 1395); c.scale(carS, carS); c.translate(-540, -1395);
  drawCar(c, IMG.rc, carX, carY, carW);
  // kilatan lampu pada "GR86"
  const fl = Math.max(0, 1 - Math.abs(t - T.gr86 - 0.1) / 0.18) + Math.max(0, 1 - Math.abs(t - T.gr86 - 0.45) / 0.15) * 0.8;
  if (fl > 0) for (const [lx, ly] of [[0.05, 0.43], [0.47, 0.37]]) {
    const px = carX + carW * lx, py = carY + carW * IMG.rc.height / IMG.rc.width * ly, g = c.createRadialGradient(px, py, 0, px, py, 150);
    g.addColorStop(0, `rgba(255,252,235,${0.95 * fl})`); g.addColorStop(0.25, `rgba(255,245,210,${0.45 * fl})`); g.addColorStop(1, 'rgba(255,245,210,0)');
    c.fillStyle = g; c.fillRect(px - 150, py - 150, 300, 300);
  }
  c.restore();
  // bulatan pensel merah pada roda
  penCircle(c, wx - 4, wy, 74, 132, P(t, T.rim + 0.25, T.rim + 0.85), { w: 7 / (1 + zoomW * 1.4), seed: 4 });
  c.restore();
  // papan flip & label
  flipBoard(c, 540, 205, 'GR86 RC', t, 0.15, { cw: 82, ch: 112 });
  if (zoomW < 0.5) strip(c, 540, 460, [['Kenapa beli yang '], ['kosong', { hl: P(t, T.kosong - 0.05, T.kosong + 0.4) }], ['?']], { size: 66, k: 1, rot: -0.018 });
  strip(c, 540, 470, [['Rim '], ['besi', { ul: P(t, T.besi, T.besi + 0.45) }], [' 16″']], { size: 84, k: P(t, T.rim + 0.05, T.rim + 0.35), rot: -0.02 });
}

// ================================================================ BABAK 1b — speaker & radio (kertas krim)
function shotParts(c, t) {
  c.drawImage(IMG.cream, 0, 0);
  const radio = t >= T.radio - 0.1;
  if (!radio) {
    strip(c, 540, 470, [['Speaker '], ['2', { hl: P(t, T.dua, T.dua + 0.35) }], [' biji je']], { size: 84, bg: false, k: P(t, T.spk - 0.05, T.spk + 0.3), rot: 0 });
    speaker(c, 330, 860, 190, P(t, T.dua - 0.05, T.dua + 0.35));
    speaker(c, 750, 860, 190, P(t, T.biji, T.biji + 0.35));
  } else {
    const k = P(t, T.radio - 0.1, T.radio + 0.25);
    strip(c, 540, 470, [['Radio', { st: P(t, T.takada, T.takada + 0.4) }]], { size: 100, bg: false, k, rot: 0 });
    radioSlot(c, 540, 840, P(t, T.radio, T.radio + 0.35));
    strip(c, 540, 1080, [['Tiada', { ul: P(t, T.takada + 0.1, T.takada + 0.5) }]], { size: 58, bg: false, k: P(t, T.takada, T.takada + 0.3), rot: 0, col: INK });
  }
}

// ================================================================ BABAK 1c — "tak ada bajet?" / "tunggu dulu" (pink)
function shotBudget(c, t) {
  c.drawImage(IMG.pink, 0, 0);
  const wait = t >= T.tunggu - 0.15;
  const push = lerp(1, 1.06, P(t, T.mesti, T.s2));
  c.save(); cam(c, push, 0.5, 0.55);
  drawCar(c, IMG.rc, 110, 820, 860, { shadow: 0.4 });
  c.restore();
  if (!wait) {
    strip(c, 540, 470, [['Tak ada '], ['bajet', { hl: P(t, T.bajet, T.bajet + 0.4) }], ['?']], { size: 92, bg: false, k: P(t, T.mesti - 0.05, T.mesti + 0.3), rot: 0 });
    const kq = back(P(t, T.kan, T.kan + 0.35));
    if (kq > 0) { c.save(); c.translate(860, 700); c.rotate(0.12); c.scale(kq, kq); font(c, 260, 'Cav'); c.fillStyle = '#F2C230'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.shadowColor = 'rgba(0,0,0,0.25)'; c.shadowBlur = 10; c.fillText('?', 0, 0); c.restore(); }
  } else {
    strip(c, 540, 470, [['Tunggu '], ['dulu...', { ul: P(t, T.dulu, T.dulu + 0.45) }]], { size: 92, bg: false, k: P(t, T.tunggu - 0.15, T.tunggu + 0.2), rot: 0 });
  }
}

// ================================================================ BABAK 2a — 3 spek (jalur pink / biru / krim)
const BANDS = [
  { key: 'rz', name: 'RZ', sub: 'paling penuh', bg: 'pink' },
  { key: 'sz', name: 'SZ', sub: 'tengah', bg: 'blue' },
  { key: 'rc', name: 'RC', sub: 'paling bawah', bg: 'cream' },
];
function shotSpecs(c, t) {
  c.drawImage(IMG.cream, 0, 0);
  if (t < T.rz - 0.2) {     // pengenalan "3 spek"
    c.drawImage(IMG.pink, 0, 0);
    strip(c, 540, 760, [['GR86 ada']], { size: 74, bg: false, k: P(t, T.s2, T.s2 + 0.3), rot: 0 });
    strip(c, 540, 900, [['3 spek', { hl: P(t, T.tiga, T.tiga + 0.4) }]], { size: 130, bg: false, k: P(t, T.s2 + 0.1, T.s2 + 0.4), rot: 0 });
    return;
  }
  const bh = 640;
  BANDS.forEach((b, i) => {
    const ta = [T.rz, T.sz, T.rc][i] - 0.2, k = out5(P(t, ta, ta + 0.45));
    if (k <= 0) return;
    const y = i * bh, x = (1 - k) * W * (i % 2 ? -1 : 1);
    c.save(); c.translate(x, 0);
    c.save(); c.beginPath(); c.rect(0, y, W, bh); c.clip(); c.drawImage(IMG[b.bg], 0, 0); c.restore();
    c.fillStyle = 'rgba(0,0,0,0.12)'; c.fillRect(0, y + bh - 3, W, 3);
    // malapkan jalur lain bila RC disebut
    const sub = [T.penuh, T.tengah, T.bawah][i];
    font(c, 92); c.fillStyle = INK; c.textAlign = 'left'; c.textBaseline = 'middle';
    c.fillText(b.name, 70, y + 120);
    const nw = tw(c, b.name, 92);
    if (i === 2) penLine(c, 66, y + 172, 70 + nw + 6, y + 176, P(t, T.bawah, T.bawah + 0.45), { w: 7 });
    font(c, 44, 'Cav'); c.fillStyle = i === 2 ? PEN : '#3a3330'; c.globalAlpha = P(t, sub - 0.05, sub + 0.25);
    c.fillText(b.sub, 70, y + 205); c.globalAlpha = 1;
    drawCar(c, IMG[b.key], 330, y + 150, 720, { shadow: 0.35 });
    c.restore();
  });
  // sorotan RC: jalur lain malap
  const dim = P(t, T.bawah, T.bawah + 0.4) * 0.35;
  if (dim > 0) { c.fillStyle = `rgba(20,15,10,${dim})`; c.fillRect(0, 0, W, 2 * bh); }
}

// ================================================================ BABAK 2b — "atas kertas" -> SKIP
function shotPaper(c, t) {
  c.drawImage(IMG.pink, 0, 0);
  const kIn = out5(P(t, T.kalau - 0.1, T.kalau + 0.5));
  const z = lerp(1, 1.32, inOut(P(t, T.memang - 0.2, T.memang + 0.6)));
  c.save(); cam(c, z, 0.73, 0.55);
  const y = lerp(2400, 900, kIn);
  const g = specSheet(c, 540, y, lerp(0.12, -0.025, kIn), kIn, t);
  if (g) {
    c.save(); c.translate(540, y); c.rotate(lerp(0.12, -0.025, kIn));
    const rcX = (g.cols[3] + g.cols[4]) / 2;
    for (let r = 1; r <= 5; r++) {
      const yy = g.top + 60 + (r - 1) * g.rh + g.rh / 2;
      penCircle(c, rcX, yy, 100, 56, P(t, T.memang + (r - 1) * 0.14, T.memang + (r - 1) * 0.14 + 0.35), { w: 6, seed: r * 3 });
    }
    stampMark(c, rcX - 10, g.top + 520, -0.2, P(t, T.skip, T.skip + 0.18), 'SKIP');
    c.restore();
  }
  c.restore();
  stampHandle(c, 843, 1100, P(t, T.skip - 0.32, T.skip + 0.45));
  strip(c, 540, 175, [['Atas '], ['kertas', { hl: P(t, T.kertas, T.kertas + 0.4) }]], { size: 80, k: P(t, T.kalau, T.kalau + 0.3), rot: -0.02 });
}

// ================================================================ jadual
let SCENES = [];
function schedule() {
  T.gr86 = Wd(0, 'gr86'); T.kosong = Wd(0, 'kosong'); T.rim = Wd(0, 'rim') - 0.05; T.besi = Wd(0, 'besi');
  T.spk = Wd(0, 'speaker') - 0.1; T.dua = Wd(0, '2'); T.biji = Wd(0, 'biji'); T.radio = Wd(0, 'radio'); T.takada = Wd(0, 'tak');
  T.mesti = Wd(0, 'mesti') - 0.1; T.bajet = Wd(0, 'bajet'); T.kan = Wd(0, 'kan'); T.tunggu = Wd(0, 'tunggu'); T.dulu = Wd(0, 'dulu');
  T.s2 = LS(1) - 0.2; T.tiga = Wd(1, '3'); T.rz = Wd(1, 'rz'); T.penuh = Wd(1, 'penuh'); T.sz = Wd(1, 'sz'); T.tengah = Wd(1, 'tengah');
  T.rc = Wd(1, 'rc'); T.bawah = Wd(1, 'bawah'); T.kalau = Wd(1, 'kalau') - 0.1; T.kertas = Wd(1, 'kertas'); T.memang = Wd(1, 'memang'); T.skip = Wd(1, 'skip');
  T.parts = Wd(0, 'speaker') - 0.12;
  SCENES = [[0, T.parts, shotStreet], [T.parts, T.mesti, shotParts], [T.mesti, T.s2, shotBudget], [T.s2, T.kalau, shotSpecs], [T.kalau, 999, shotPaper]];
  const S = window.SFX = [];
  S.push([0.15, 'count', 0.35], [T.gr86, 'shine', 0.6], [T.kosong, 'swish', 0.5], [T.rim - 0.2, 'whoosh2', 0.55], [T.rim + 0.2, 'swish', 0.5], [T.besi, 'pop', 0.6],
    [T.parts, 'swoosh', 0.55], [T.dua, 'pop', 0.7], [T.biji, 'pop', 0.7], [T.radio - 0.1, 'whoosh2', 0.45], [T.radio, 'pop', 0.6], [T.takada, 'swish', 0.6],
    [T.mesti, 'swoosh', 0.55], [T.bajet, 'swish', 0.5], [T.kan, 'pop', 0.7], [T.tunggu - 0.15, 'whoosh2', 0.45], [T.dulu, 'swish', 0.5],
    [T.s2, 'swoosh', 0.55], [T.tiga, 'swish', 0.55], [T.rz - 0.2, 'whoosh2', 0.5], [T.sz - 0.2, 'whoosh2', 0.5], [T.rc - 0.2, 'whoosh2', 0.5], [T.bawah, 'swish', 0.5],
    [T.kalau - 0.1, 'swoosh', 0.6], [T.kertas, 'swish', 0.5], [T.memang, 'click', 0.5], [T.memang + 0.3, 'click', 0.5], [T.skip, 'hit', 0.9]);
  window.MUSIC_MUTE = [];
}

window.renderFrame = async t => {
  ctx.setTransform(SC, 0, 0, SC, 0, 0);
  ctx.clearRect(0, 0, W, H);
  const sc = SCENES.find(([a, b]) => t >= a && t < b) || SCENES[SCENES.length - 1];
  // potongan: sedikit tolak masuk 1.04 -> 1 (rasa kamera)
  const dt = t - sc[0], k = sc[0] > 0 ? 1 - out3(P(dt, 0, 0.35)) : 0;
  ctx.save(); if (k > 0) cam(ctx, 1 + 0.04 * k, 0.5, 0.5);
  sc[2](ctx, t);
  ctx.restore();
  captions(ctx, t);
};

window.ready = (async () => {
  VT = await (await fetch('vo_timing.json')).json();
  window.DURATION = DURATION;
  await Promise.all(['74px Bask', '46px Rob', '46px Rob7', '60px Cav'].map(f => document.fonts.load(f)));
  const [street, rc, rz, sz] = await Promise.all(['build/v2/bg_street.jpg', 'build/v2/car_rc.png', 'build/v2/car_rz.png', 'build/v2/car_sz.png'].map(loadImg));
  Object.assign(IMG, { street, rc, rz, sz, cream: paper(CREAM, 1), pink: paper(PINK, 2), blue: paper('#BFD2D8', 3) });
  CAPS = buildCaps();
  schedule();
})();
