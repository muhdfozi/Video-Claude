// GR86 RC 2024 — "Kenapa beli yang kosong?"  Masa dikunci pada perkataan VO (vo_timing.json).
'use strict';
const Q = new URLSearchParams(location.search);
const OW = +(Q.get('w') || 1080), SC = OW / 1080;
const W = 1080, H = 1920;
const cv = document.getElementById('c'); cv.width = OW; cv.height = Math.round(H * SC);
const ctx = cv.getContext('2d');

const RED = '#E0141B', RED_D = '#8E0A0E', RED_L = '#FF4A3D', INK = '#0A0B0E', WHITE = '#F5F5F3', GREY = '#9AA0A8', GOLD = '#C9A36A';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const P = (t, a, b) => clamp((t - a) / (b - a));
const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const out3 = x => 1 - Math.pow(1 - clamp(x), 3);
const out5 = x => 1 - Math.pow(1 - clamp(x), 5);
const in3 = x => Math.pow(clamp(x), 3);
const inOut = x => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const back = (x, s = 1.7) => { x = clamp(x); if (x <= 0) return 0; x -= 1; return x * x * ((s + 1) * x + s) + 1; };
const rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// muncul -> kekal -> hilang
const life = (t, a, b, i = 0.35, o = 0.25) => t < a || t > b + o ? 0 : t < a + i ? back(P(t, a, a + i)) : t > b ? 1 - in3(P(t, b, b + o)) : 1;

let VT, CAPS = [], DURATION = 0, T = {};
const LS = i => VT.lines[i].start, LE = i => VT.lines[i].end;
function Wd(line, word, nth = 0, lag = 0.06) {
  const ws = VT.lines[line].words.filter(w => w.w.toLowerCase().replace(/[.,?!]/g, '').startsWith(word.toLowerCase()));
  const w = ws[Math.min(nth, ws.length - 1)];
  return (w ? Math.max(w.t, LS(line) - 0.05) : LS(line)) + lag;
}

// ================================================================ teks
function txt(c, s, x, y, o = {}) {
  c.save();
  c.font = `${o.size || 60}px ${o.font || 'Euro'}`;
  c.textAlign = o.align || 'center'; c.textBaseline = 'middle';
  if (o.track) c.letterSpacing = o.track + 'px';
  if (o.shadow !== false) { c.shadowColor = 'rgba(0,0,0,0.55)'; c.shadowBlur = o.blur || 18; c.shadowOffsetY = 6; }
  if (o.stroke) { c.lineJoin = 'round'; c.lineWidth = o.stroke; c.strokeStyle = o.strokeCol || INK; c.strokeText(s, x, y); c.shadowColor = 'transparent'; }
  c.fillStyle = o.col || WHITE; c.fillText(s, x, y);
  c.restore();
}
function tw(c, s, size, font = 'Euro') { c.save(); c.font = `${size}px ${font}`; const w = c.measureText(s).width; c.restore(); return w; }
function rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
function chip(c, s, x, y, o = {}) {   // label pil
  const size = o.size || 40, f = o.font || 'F1';
  const w = tw(c, s, size, f) + size * 1.2, h = size * 1.7;
  c.save(); c.translate(x, y); c.rotate(o.rot || 0); c.scale(o.sc ?? 1, o.sc ?? 1);
  c.shadowColor = 'rgba(0,0,0,0.45)'; c.shadowBlur = 22; c.shadowOffsetY = 8;
  c.fillStyle = o.bg || RED; rr(c, -w / 2, -h / 2, w, h, o.r ?? 10); c.fill();
  c.shadowColor = 'transparent';
  if (o.line) { c.strokeStyle = o.line; c.lineWidth = 3; c.stroke(); }
  c.fillStyle = o.fg || WHITE; c.font = `${size}px ${f}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, 0, size * 0.05);
  c.restore();
  return w;
}

// ================================================================ kereta GR86 (pandangan sisi, menghadap kanan; asal = tanah tengah)
const WB = 272, WR = 67;  // separuh wheelbase, jejari tayar
function bodyPath(c) {   // ZN8: hud panjang, bumbung fastback, ducktail
  c.beginPath();
  c.moveTo(-438, -50);
  c.lineTo(-451, -96);
  c.quadraticCurveTo(-458, -150, -449, -192);
  c.lineTo(-431, -212);
  c.quadraticCurveTo(-420, -214, -404, -208);
  c.quadraticCurveTo(-340, -214, -276, -236);
  c.quadraticCurveTo(-180, -270, -96, -278);
  c.quadraticCurveTo(-30, -281, 22, -268);
  c.quadraticCurveTo(80, -240, 150, -198);
  c.quadraticCurveTo(240, -186, 330, -178);
  c.quadraticCurveTo(410, -170, 442, -150);
  c.quadraticCurveTo(462, -128, 458, -96);
  c.lineTo(448, -54);
  c.closePath();
}
function windowPath(c) {
  c.beginPath();
  c.moveTo(138, -201);
  c.quadraticCurveTo(76, -236, 20, -260);
  c.quadraticCurveTo(-30, -272, -94, -268);
  c.quadraticCurveTo(-180, -260, -252, -228);
  c.lineTo(-282, -214);
  c.quadraticCurveTo(-70, -210, 138, -201);
  c.closePath();
}
function wheel(c, x, kind, ang, s = 1) {
  c.save(); c.translate(x, -WR);
  // tayar
  const tg = c.createRadialGradient(0, 0, WR * 0.55, 0, 0, WR);
  tg.addColorStop(0, '#26272b'); tg.addColorStop(0.75, '#141518'); tg.addColorStop(1, '#060607');
  c.fillStyle = tg; c.beginPath(); c.arc(0, 0, WR, 0, 7); c.fill();
  c.strokeStyle = 'rgba(255,255,255,0.06)'; c.lineWidth = 2; c.beginPath(); c.arc(0, 0, WR - 6, 0, 7); c.stroke();
  c.rotate(ang);
  if (kind === 'steel') {
    const r = 42;
    const g = c.createRadialGradient(-10, -12, 4, 0, 0, r); g.addColorStop(0, '#4a4c52'); g.addColorStop(1, '#1d1e22');
    c.fillStyle = g; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill();
    c.strokeStyle = '#0e0f11'; c.lineWidth = 3; c.beginPath(); c.arc(0, 0, r - 4, 0, 7); c.stroke();
    c.beginPath(); c.arc(0, 0, 22, 0, 7); c.stroke();
    c.fillStyle = '#0b0c0e';
    for (let i = 0; i < 8; i++) { c.save(); c.rotate(i * Math.PI / 4); rr(c, 26, -5, 11, 10, 4); c.fill(); c.restore(); }
    c.fillStyle = '#34363b'; c.beginPath(); c.arc(0, 0, 13, 0, 7); c.fill();
    c.fillStyle = '#8b8f96'; for (let i = 0; i < 5; i++) { const a = i * 1.2566; c.beginPath(); c.arc(Math.cos(a) * 8, Math.sin(a) * 8, 2.4, 0, 7); c.fill(); }
  } else if (kind === 'alloy' || kind === 'alloyDark') {
    const r = 50, dark = kind === 'alloyDark';
    c.fillStyle = dark ? '#141518' : '#2a2c30'; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill();
    c.strokeStyle = dark ? '#3c3f45' : '#c9ccd2'; c.lineWidth = 4; c.beginPath(); c.arc(0, 0, r - 2, 0, 7); c.stroke();
    c.fillStyle = dark ? '#4a4d54' : '#cfd2d8';
    for (let i = 0; i < 10; i++) { c.save(); c.rotate(i * Math.PI / 5); c.beginPath(); c.moveTo(-3, 10); c.lineTo(3, 10); c.lineTo(6, r - 5); c.lineTo(-6, r - 5); c.closePath(); c.fill(); c.restore(); }
    c.fillStyle = dark ? '#2a2c30' : '#9ea2a9'; c.beginPath(); c.arc(0, 0, 11, 0, 7); c.fill();
  } else if (kind === 'work') {   // rim sport gangsa + bibir berkilat + nat merah
    const r = 54;
    const lip = c.createLinearGradient(-r, -r, r, r); lip.addColorStop(0, '#f4f4f4'); lip.addColorStop(0.5, '#8d9096'); lip.addColorStop(1, '#e8e8e8');
    c.fillStyle = lip; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill();
    c.fillStyle = '#2b2620'; c.beginPath(); c.arc(0, 0, r - 9, 0, 7); c.fill();
    const br = c.createRadialGradient(-8, -8, 2, 0, 0, r - 9); br.addColorStop(0, '#b39a6c'); br.addColorStop(1, '#6e5b3c');
    c.fillStyle = br;
    for (let i = 0; i < 5; i++) { c.save(); c.rotate(i * 1.2566); c.beginPath(); c.moveTo(-9, 12); c.lineTo(9, 12); c.lineTo(15, r - 10); c.lineTo(-15, r - 10); c.closePath(); c.fill(); c.restore(); }
    c.strokeStyle = '#d8d8d8'; c.lineWidth = 1.5; c.beginPath(); c.arc(0, 0, r - 9, 0, 7); c.stroke();
    c.fillStyle = '#8a7451'; c.beginPath(); c.arc(0, 0, 14, 0, 7); c.fill();
    c.fillStyle = '#ff2a2a'; for (let i = 0; i < 5; i++) { const a = i * 1.2566 + 0.63; c.beginPath(); c.arc(Math.cos(a) * 9, Math.sin(a) * 9, 3, 0, 7); c.fill(); }
  }
  c.restore();
}
function gr86(c, x, y, s, o = {}) {
  if (s <= 0.001) return;
  const body = o.color || RED, dark = o.dark || RED_D, light = o.light || RED_L;
  c.save(); c.translate(x, y); c.scale(s * (o.flip ? -1 : 1), s);
  // bayang tanah
  const sh = c.createRadialGradient(0, 0, 40, 0, 0, 520); sh.addColorStop(0, 'rgba(0,0,0,0.75)'); sh.addColorStop(1, 'rgba(0,0,0,0)');
  c.save(); c.scale(1, 0.07); c.fillStyle = sh; c.beginPath(); c.arc(0, 0, 520, 0, 7); c.fill(); c.restore();
  // sayap GT (unit sebenar)
  if (o.wing) {
    c.fillStyle = '#16171a';
    c.beginPath(); c.moveTo(-392, -204); c.lineTo(-372, -300); c.lineTo(-352, -300); c.lineTo(-360, -206); c.fill();
    c.beginPath(); c.moveTo(-300, -222); c.lineTo(-322, -300); c.lineTo(-302, -300); c.lineTo(-280, -226); c.fill();
    const wg = c.createLinearGradient(0, -330, 0, -292); wg.addColorStop(0, '#3a3c42'); wg.addColorStop(1, '#0d0e10');
    c.fillStyle = wg; c.beginPath(); c.moveTo(-470, -312); c.quadraticCurveTo(-370, -336, -262, -318); c.lineTo(-262, -300); c.quadraticCurveTo(-370, -310, -472, -296); c.closePath(); c.fill();
    c.fillStyle = RED; c.fillRect(-478, -336, 14, 46);
  }
  // badan
  const bg = c.createLinearGradient(0, -285, 0, -45);
  bg.addColorStop(0, light); bg.addColorStop(0.35, body); bg.addColorStop(0.72, body); bg.addColorStop(1, dark);
  bodyPath(c); c.fillStyle = bg; c.fill();
  c.save(); bodyPath(c); c.clip();
  // pantulan bahu & lantai
  const hl = c.createLinearGradient(0, -215, 0, -160); hl.addColorStop(0, 'rgba(255,255,255,0)'); hl.addColorStop(0.45, 'rgba(255,255,255,0.32)'); hl.addColorStop(1, 'rgba(255,255,255,0)');
  c.fillStyle = hl; c.beginPath(); c.moveTo(-450, -205); c.quadraticCurveTo(0, -205, 460, -170); c.lineTo(460, -150); c.quadraticCurveTo(0, -178, -450, -176); c.fill();
  const fl = c.createLinearGradient(0, -110, 0, -48); fl.addColorStop(0, 'rgba(0,0,0,0)'); fl.addColorStop(1, 'rgba(0,0,0,0.45)');
  c.fillStyle = fl; c.fillRect(-470, -110, 940, 70);
  // haunch belakang (bayang lengkung)
  const hr = c.createRadialGradient(-WB, -WR, 70, -WB, -WR, 150); hr.addColorStop(0, 'rgba(0,0,0,0.0)'); hr.addColorStop(0.6, 'rgba(0,0,0,0.12)'); hr.addColorStop(1, 'rgba(0,0,0,0)');
  c.fillStyle = hr; c.fillRect(-470, -300, 400, 260);
  // garis pintu
  c.strokeStyle = 'rgba(40,0,0,0.55)'; c.lineWidth = 2.2;
  c.beginPath(); c.moveTo(146, -199); c.quadraticCurveTo(140, -120, 132, -56); c.stroke();
  c.beginPath(); c.moveTo(-206, -230); c.quadraticCurveTo(-214, -140, -204, -56); c.stroke();
  // pemegang pintu & lubang angin sisi
  c.fillStyle = 'rgba(30,0,0,0.6)'; rr(c, -170, -182, 42, 8, 4); c.fill();
  c.fillStyle = '#121316'; c.beginPath(); c.moveTo(196, -150); c.lineTo(220, -150); c.lineTo(212, -95); c.lineTo(192, -100); c.closePath(); c.fill();
  // skirt sisi
  c.fillStyle = '#121316'; c.beginPath(); c.moveTo(-190, -62); c.lineTo(195, -62); c.lineTo(200, -46); c.lineTo(-196, -46); c.closePath(); c.fill();
  c.restore();
  // tingkap
  const gg = c.createLinearGradient(0, -270, 0, -210); gg.addColorStop(0, '#2c3442'); gg.addColorStop(1, '#0c0f14');
  windowPath(c); c.fillStyle = gg; c.fill();
  c.save(); windowPath(c); c.clip();
  c.fillStyle = 'rgba(255,255,255,0.16)'; c.beginPath(); c.moveTo(60, -280); c.lineTo(120, -280); c.lineTo(40, -200); c.lineTo(-20, -200); c.fill();
  c.fillStyle = 'rgba(255,255,255,0.08)'; c.beginPath(); c.moveTo(-60, -280); c.lineTo(-30, -280); c.lineTo(-110, -200); c.lineTo(-140, -200); c.fill();
  c.restore();
  c.strokeStyle = '#0b0c0f'; c.lineWidth = 6; c.beginPath(); c.moveTo(-196, -250); c.lineTo(-206, -218); c.stroke();
  // bibir ducktail hitam
  c.fillStyle = '#121316'; c.beginPath(); c.moveTo(-449, -194); c.lineTo(-431, -214); c.lineTo(-404, -210); c.lineTo(-420, -204); c.closePath(); c.fill();
  // cermin sisi
  c.fillStyle = body; c.beginPath(); c.moveTo(126, -204); c.quadraticCurveTo(124, -232, 98, -228); c.lineTo(92, -206); c.closePath(); c.fill();
  c.fillStyle = '#111'; c.fillRect(102, -206, 20, 6);
  // lampu depan
  const lg = c.createLinearGradient(380, -175, 450, -135); lg.addColorStop(0, '#20242b'); lg.addColorStop(1, '#e9eef5');
  c.fillStyle = lg; c.beginPath(); c.moveTo(372, -178); c.quadraticCurveTo(420, -170, 446, -146); c.lineTo(452, -130); c.quadraticCurveTo(410, -142, 380, -160); c.closePath(); c.fill();
  // bampar depan / gril bawah
  c.fillStyle = '#0d0e10'; c.beginPath(); c.moveTo(398, -80); c.lineTo(454, -84); c.lineTo(448, -56); c.lineTo(404, -58); c.closePath(); c.fill();
  // lampu belakang
  const rg = c.createLinearGradient(-450, -180, -400, -170); rg.addColorStop(0, '#ff3a30'); rg.addColorStop(1, '#5a0306');
  c.fillStyle = rg; c.beginPath(); c.moveTo(-449, -168); c.lineTo(-441, -188); c.quadraticCurveTo(-420, -193, -396, -190); c.lineTo(-402, -172); c.quadraticCurveTo(-428, -168, -449, -152); c.closePath(); c.fill();
  // resapan belakang + tow hook
  c.fillStyle = '#121316'; c.beginPath(); c.moveTo(-452, -90); c.lineTo(-380, -84); c.lineTo(-372, -50); c.lineTo(-440, -50); c.closePath(); c.fill();
  // lengkung roda
  for (const wx of [-WB, WB]) {
    c.save(); bodyPath(c); c.clip();
    c.fillStyle = '#060607'; c.beginPath(); c.arc(wx, -WR, WR + 13, 0, 7); c.fill();
    c.strokeStyle = 'rgba(255,255,255,0.15)'; c.lineWidth = 2; c.beginPath(); c.arc(wx, -WR, WR + 14, Math.PI * 1.05, Math.PI * 1.95); c.stroke();
    c.restore();
  }
  const drop = o.drop || 0;   // rendahkan suspensi (unit sebenar)
  c.translate(0, drop);
  wheel(c, -WB, o.wheel || 'steel', o.spin || 0);
  wheel(c, WB, o.wheel || 'steel', o.spin || 0);
  c.translate(0, -drop);
  // tag "RC" tergantung dari cermin
  if (o.tag) {
    const sw = Math.sin(o.tagT * 3.2) * 0.25 * Math.exp(-o.tagT * 0.9) + 0.05;
    c.save(); c.translate(110, -212); c.rotate(sw); c.scale(o.tag, o.tag);
    c.strokeStyle = '#e8e8e8'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, 70); c.stroke();
    c.shadowColor = 'rgba(0,0,0,0.5)'; c.shadowBlur = 14; c.shadowOffsetY = 6;
    c.fillStyle = WHITE; c.beginPath(); c.moveTo(-46, 90); c.lineTo(-22, 66); c.lineTo(22, 66); c.lineTo(46, 90); c.lineTo(46, 150); c.lineTo(-46, 150); c.closePath(); c.fill();
    c.shadowColor = 'transparent';
    c.fillStyle = '#1a1a1a'; c.beginPath(); c.arc(0, 80, 5, 0, 7); c.fill();
    c.fillStyle = RED; c.font = '46px Euro'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('RC', 0, 120);
    c.restore();
  }
  c.restore();
}
// pantulan lantai berkilat
function carWithReflection(c, x, y, s, o) {
  gr86(c, x, y, s, o);
  c.save(); c.translate(x, y); c.scale(1, -1); c.globalAlpha = 0.22;
  c.beginPath(); c.rect(-600 * s, 0, 1200 * s, 140 * s); c.clip();
  gr86(c, 0, 0, s, { ...o, tag: 0 });
  c.restore();
  const fade = c.createLinearGradient(0, y, 0, y + 150 * s); fade.addColorStop(0, 'rgba(10,11,14,0)'); fade.addColorStop(1, 'rgba(10,11,14,1)');
  c.save(); c.globalCompositeOperation = 'source-atop'; c.restore();
}

// ================================================================ latar
function studio(c, t, o = {}) {
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#15171c'); g.addColorStop(0.55, '#0d0e12'); g.addColorStop(1, '#060709');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
  // lampu sorot
  const hz = o.horizon || 1180;
  const sp = c.createRadialGradient(W / 2, hz - 160, 30, W / 2, hz - 160, 900);
  sp.addColorStop(0, 'rgba(255,255,255,0.13)'); sp.addColorStop(0.5, 'rgba(255,255,255,0.03)'); sp.addColorStop(1, 'rgba(0,0,0,0)');
  c.fillStyle = sp; c.fillRect(0, 0, W, H);
  // lantai
  const fg = c.createLinearGradient(0, hz, 0, H); fg.addColorStop(0, '#1b1d22'); fg.addColorStop(1, '#07080a');
  c.fillStyle = fg; c.fillRect(0, hz, W, H - hz);
  c.strokeStyle = 'rgba(255,255,255,0.045)'; c.lineWidth = 1.5;
  for (let i = -12; i <= 12; i++) { c.beginPath(); c.moveTo(W / 2 + i * 60, hz); c.lineTo(W / 2 + i * 260, H); c.stroke(); }
  for (let k = 0; k < 9; k++) { const yy = hz + Math.pow(k / 8, 2) * (H - hz); c.beginPath(); c.moveTo(0, yy); c.lineTo(W, yy); c.stroke(); }
  c.fillStyle = 'rgba(255,255,255,0.08)'; c.fillRect(0, hz - 1, W, 2);
  // garis merah halus berjalan
  c.globalAlpha = 0.5;
  for (let i = 0; i < 5; i++) {
    const yy = 200 + rnd(i) * 900, x0 = ((t * (180 + rnd(i + 9) * 200) + rnd(i + 3) * 2000) % 2200) - 600;
    const lg = c.createLinearGradient(x0, 0, x0 + 500, 0); lg.addColorStop(0, 'rgba(224,20,27,0)'); lg.addColorStop(1, 'rgba(224,20,27,0.35)');
    c.fillStyle = lg; c.fillRect(x0, yy, 500, 2);
  }
  c.globalAlpha = 1;
}
function grain(c, t) {
  c.save(); c.globalAlpha = 0.05;
  for (let i = 0; i < 260; i++) { const k = i + Math.floor(t * 30) * 997; c.fillStyle = rnd(k) > 0.5 ? '#fff' : '#000'; c.fillRect(rnd(k + 1) * W, rnd(k + 2) * H, 2.5, 2.5); }
  c.restore();
}
function vignette(c) {
  const v = c.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75);
  v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.55)');
  c.fillStyle = v; c.fillRect(0, 0, W, H);
}
function flash(c, t, at, dur = 0.18, col = '255,255,255') {
  const k = t < at || t > at + dur ? 0 : 1 - (t - at) / dur;
  if (k > 0) { c.fillStyle = `rgba(${col},${0.85 * k})`; c.fillRect(0, 0, W, H); }
}

// ================================================================ ikon
function speakerIcon(c, x, y, s) {
  if (s <= 0.01) return;
  c.save(); c.translate(x, y); c.scale(s, s);
  c.shadowColor = 'rgba(0,0,0,0.5)'; c.shadowBlur = 18; c.shadowOffsetY = 6;
  c.fillStyle = '#1b1c20'; c.beginPath(); c.arc(0, 0, 70, 0, 7); c.fill(); c.shadowColor = 'transparent';
  c.strokeStyle = '#3a3c42'; c.lineWidth = 6; c.beginPath(); c.arc(0, 0, 62, 0, 7); c.stroke();
  const g = c.createRadialGradient(-12, -14, 4, 0, 0, 50); g.addColorStop(0, '#5a5d64'); g.addColorStop(1, '#16171a');
  c.fillStyle = g; c.beginPath(); c.arc(0, 0, 50, 0, 7); c.fill();
  c.fillStyle = '#0b0b0d'; c.beginPath(); c.arc(0, 0, 18, 0, 7); c.fill();
  c.fillStyle = 'rgba(255,255,255,0.25)'; c.beginPath(); c.arc(-5, -6, 6, 0, 7); c.fill();
  c.restore();
}
function radioIcon(c, x, y, s, crossK) {
  if (s <= 0.01) return;
  c.save(); c.translate(x, y); c.scale(s, s);
  c.shadowColor = 'rgba(0,0,0,0.5)'; c.shadowBlur = 18; c.shadowOffsetY = 6;
  c.fillStyle = '#1b1c20'; rr(c, -150, -70, 300, 140, 16); c.fill(); c.shadowColor = 'transparent';
  c.fillStyle = '#0a1016'; rr(c, -120, -48, 170, 96, 8); c.fill();
  c.fillStyle = '#2f3a46'; c.font = '30px F1'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('- - -', -35, 0);
  c.fillStyle = '#3a3c42'; c.beginPath(); c.arc(100, -20, 22, 0, 7); c.fill(); c.beginPath(); c.arc(100, 38, 14, 0, 7); c.fill();
  if (crossK > 0) {
    c.strokeStyle = RED; c.lineWidth = 18; c.lineCap = 'round';
    const k1 = clamp(crossK * 2), k2 = clamp(crossK * 2 - 1);
    c.beginPath(); c.moveTo(-160, -80); c.lineTo(-160 + 320 * k1, -80 + 160 * k1); c.stroke();
    if (k2 > 0) { c.beginPath(); c.moveTo(160, -80); c.lineTo(160 - 320 * k2, -80 + 160 * k2); c.stroke(); }
  }
  c.restore();
}
function stamp(c, s, x, y, k, o = {}) {   // cop jatuh dari besar
  if (k <= 0) return;
  const sc = lerp(2.4, 1, out5(k)), a = clamp(k * 4);
  c.save(); c.translate(x, y); c.rotate(o.rot ?? -0.12); c.scale(sc, sc); c.globalAlpha = a;
  const size = o.size || 110, w = tw(c, s, size) + 80, h = size * 1.5;
  c.strokeStyle = o.col || RED; c.lineWidth = 12; rr(c, -w / 2, -h / 2, w, h, 14); c.stroke();
  c.fillStyle = o.col || RED; c.font = `${size}px Euro`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, 0, 6);
  c.restore();
}

// ================================================================ kapsyen (perkataan VO, 1–3 patah sebaris)
function buildCaps() {
  const out = [];
  VT.lines.forEach((ln, li) => {
    const raw = [];
    for (const w of ln.words) {
      const s = w.w;
      if (raw.length && /^[.,\-]/.test(s)) { raw[raw.length - 1].w += s; raw[raw.length - 1].e = w.e; continue; }
      if (/^japan/i.test(s) && raw.length && /^carbon/i.test(raw[raw.length - 1].w)) raw.push({ w: 'Result', t: (raw[raw.length - 1].t + w.t) / 2, e: w.t });
      raw.push({ w: s, t: Math.max(w.t, ln.start - 0.05), e: w.e });
    }
    let cur = [];
    const flush = () => { if (cur.length) out.push(cur); cur = []; };
    raw.forEach((w, i) => {
      cur.push(w);
      const end = /[.,?!]$/.test(w.w) || cur.length >= 3 || (raw[i + 1] && raw[i + 1].t - w.e > 0.35);
      if (end) flush();
    });
    flush();
  });
  // tandakan penekanan dari teks timeline (*...*)
  return out;
}
const EMPH = /^(gr86|kosong|besi|2|radio|bajet|tunggu|rz|sz|rc|skip|3|subaru|lsd|manual|boxer|2\.4|work|merah|carbon|bride|momo|screen|cabut|strut|camber|kucing|2024|19,000|rm150,000|modal|fungsi|wing|tergelak|jemur|usik|sama|auto|pandai-pandai|result)$/i;
function captions(c, t) {
  if (T.noCap && T.noCap(t)) return;
  let g = null;
  for (const grp of CAPS) { if (grp[0].t <= t + 0.02) g = grp; else break; }
  if (!g) return;
  const last = g[g.length - 1];
  if (t > last.e + 0.45) return;
  const words = g.map(w => w.w.replace(/[.,?!]+$/, '').toUpperCase());
  const size = 76, gap = 22, y = T.capY ? T.capY(t) : 1420;
  const widths = words.map(w => tw(c, w, size, 'Mont'));
  const total = widths.reduce((a, b) => a + b, 0) + gap * (words.length - 1);
  let x = W / 2 - total / 2;
  const fit = Math.min(1, 940 / total);
  const age = t - g[0].t, pop = (1 + 0.08 * Math.max(0, 1 - age / 0.12)) * fit;
  c.save(); c.translate(W / 2, y); c.scale(pop, pop); c.translate(-W / 2, -y);
  words.forEach((w, i) => {
    const on = g[i].t <= t + 0.02;
    const emph = EMPH.test(w.replace(/[^A-Z0-9.,]/g, ''));
    c.save(); c.globalAlpha = on ? 1 : 0.35;
    txt(c, w, x + widths[i] / 2, y, { font: 'Mont', size, col: on && emph ? '#FF2B2B' : WHITE, stroke: 12, strokeCol: '#050505', shadow: true, blur: 10 });
    c.restore();
    x += widths[i] + gap;
  });
  c.restore();
}

// ================================================================ BABAK 1 — kereta kosong
function scene1(c, t) {
  studio(c, t, { horizon: 1250 });
  const tIn = 0, tStop = 1.25;
  const drive = out3(P(t, tIn, tStop));
  // kamera: zum ke roda depan pada "rim besi", balik keluar pada "speaker"
  const zRim = inOut(P(t, T.rim - 0.15, T.rim + 0.35)) * (1 - inOut(P(t, T.spk - 0.25, T.spk + 0.2)));
  const zEnd = inOut(P(t, T.tunggu - 0.1, T.s1end));
  const carX = lerp(-260, 540, drive), carY = 1250, cs = 1.08;
  const camS = 1 + zRim * 1.35 + zEnd * 0.18;
  const fx = carX + WB * cs, fy = carY - WR * cs;   // roda depan
  const cx = lerp(540, fx, zRim), cy = lerp(1000, fy, zRim);
  c.save(); c.translate(540, 1000); c.scale(camS, camS); c.translate(-cx, -cy);
  // garis laju semasa masuk
  if (drive < 1) {
    c.save(); c.globalAlpha = (1 - drive) * 0.6;
    for (let i = 0; i < 9; i++) { c.fillStyle = 'rgba(255,255,255,0.5)'; c.fillRect(carX - 900 - rnd(i) * 400, carY - 40 - rnd(i + 4) * 240, 380 + rnd(i + 7) * 300, 3); }
    c.restore();
  }
  const settle = Math.sin(P(t, tStop, tStop + 0.6) * Math.PI) * 4 * (t > tStop ? 1 : 0);
  carWithReflection(c, carX, carY + settle, cs, { wheel: 'steel', spin: -drive * 14, tag: back(P(t, T.kosong, T.kosong + 0.45)), tagT: Math.max(0, t - T.kosong) });
  c.restore();

  // tajuk — mesti kelihatan dari frame pertama
  const hOut = 1 - inOut(P(t, T.rim - 0.3, T.rim));
  if (hOut > 0) {
    const k = 0.92 + 0.08 * out3(P(t, 0, 0.5));
    c.save(); c.globalAlpha = hOut; c.translate(540, 360); c.scale(k, k);
    txt(c, 'KENAPA BELI', 0, -62, { size: 74 });
    txt(c, 'YANG KOSONG?', 0, 44, { size: 84, col: RED });
    c.fillStyle = RED; c.fillRect(-260, 118, 520 * out3(P(t, 0.2, 0.9)), 8);
    c.restore();
  }
  // callout rim besi
  const kRim = life(t, T.besi, T.spk - 0.2, 0.3, 0.2);
  if (kRim > 0) {
    c.save(); c.globalAlpha = clamp(kRim);
    c.strokeStyle = WHITE; c.lineWidth = 4; c.beginPath(); c.arc(540, 1000, 250 * kRim, 0, 7); c.stroke();
    c.restore();
    chip(c, 'RIM BESI 16"', 540, 650, { sc: kRim, size: 58, rot: -0.03 });
  }
  // 2 speaker
  const kS1 = life(t, T.spk, T.bajet - 0.3, 0.35, 0.25), kS2 = life(t, T.dua, T.bajet - 0.3, 0.35, 0.25);
  speakerIcon(c, 330, 560, kS1 * 1.05); speakerIcon(c, 530, 560, kS2 * 1.05);
  if (kS2 > 0) chip(c, '2 SPEAKER JE', 430, 700, { sc: kS2, size: 44, bg: WHITE, fg: INK });
  // tiada radio
  const kR = life(t, T.radio, T.bajet - 0.3, 0.35, 0.25);
  radioIcon(c, 820, 560, kR * 0.9, P(t, T.takada, T.takada + 0.3));
  if (kR > 0) chip(c, 'TIADA RADIO', 820, 700, { sc: P(t, T.takada, T.takada + 0.3) > 0 ? back(P(t, T.takada, T.takada + 0.35)) : 0, size: 44 });
  // tak ada bajet?
  const kB = life(t, T.bajet, T.s1end - 0.2, 0.35, 0.25);
  if (kB > 0) {
    c.save(); c.translate(540, 520); c.scale(kB, kB); c.rotate(-0.04);
    txt(c, 'TAK ADA', 0, -60, { size: 84 });
    txt(c, 'BAJET?', 0, 50, { size: 120, col: RED });
    c.restore();
  }
  const kT = life(t, T.tunggu, T.s1end, 0.3, 0.2);
  if (kT > 0) chip(c, 'TUNGGU DULU...', 540, 740, { sc: kT, size: 52, bg: WHITE, fg: INK, rot: 0.03 });
}

// ================================================================ BABAK 2 — RZ / SZ / RC
const SPECS = [
  { id: 'RZ', sub: 'PALING PENUH', col: '#E9EAEC', dark: '#8d9096', light: '#ffffff', wheel: 'alloyDark' },
  { id: 'SZ', sub: 'TENGAH', col: '#6d7178', dark: '#2a2c30', light: '#a9adb4', wheel: 'alloy' },
  { id: 'RC', sub: 'PALING BAWAH', col: RED, dark: RED_D, light: RED_L, wheel: 'steel' },
];
const RCLOSE = [['RIM ALLOY 18"', 'RIM BESI 16"'], ['SPEAKER PENUH', '2 SPEAKER'], ['SKRIN / RADIO', 'TIADA RADIO'], ['AUTO / MANUAL', 'MANUAL SAHAJA']];
function scene2(c, t) {
  studio(c, t, { horizon: 2400 });
  const t0 = T.s2;
  // tajuk
  const kH = back(P(t, t0 + 0.05, t0 + 0.45)) * (1 - inOut(P(t, T.kertas - 0.3, T.kertas + 0.1)));
  c.save(); c.translate(540, 210); c.scale(kH, kH);
  txt(c, 'GR86', 0, -40, { size: 100 });
  txt(c, '3 SPEK', 0, 60, { size: 64, col: RED, font: 'F1', track: 6 });
  c.restore();
  const focus = inOut(P(t, T.kertas - 0.2, T.kertas + 0.5));   // RC ke tengah
  const ys = [600, 930, 1260];
  SPECS.forEach((sp, i) => {
    const ti = [T.rz, T.sz, T.rc][i];
    const kin = out3(P(t, ti - 0.05, ti + 0.45));
    if (kin <= 0) return;
    const isRC = sp.id === 'RC';
    let x = lerp(1500, 650, kin), y = ys[i], s = 0.56, a = 1;
    if (isRC) { y = lerp(ys[i], 780, focus); x = lerp(650, 540, focus); s = lerp(0.56, 0.95, focus); }
    else { a = 1 - focus; y = ys[i] - focus * 200; }
    if (a <= 0.01) return;
    c.save(); c.globalAlpha = a;
    gr86(c, x, y, s, { color: sp.col, dark: sp.dark, light: sp.light, wheel: sp.wheel, spin: -(1 - kin) * 8 });
    // label
    const lx = isRC ? lerp(70, 540, focus) : 70, ly = isRC ? lerp(y - 110, 420, focus) : y - 110;
    txt(c, sp.id, lx, ly, { size: isRC ? lerp(90, 150, focus) : 90, col: isRC ? RED : WHITE, align: isRC && focus > 0.5 ? 'center' : 'left' });
    if (focus < 0.5 || !isRC) txt(c, sp.sub, 74, ly + 64, { size: 30, font: 'F1', col: GREY, align: 'left', track: 3 });
    c.restore();
  });
  // ciri RC hilang satu-satu: label RZ -> terbalik jadi realiti RC
  if (focus > 0) {
    const slots = [[285, 1060], [795, 1060], [285, 1210], [795, 1210]];
    const times = [T.kertas + 0.35, T.kertas + 0.95, T.memang, T.memang + 0.55];
    RCLOSE.forEach(([a, b], i) => {
      const kin = back(P(t, T.kertas + 0.1 + i * 0.12, T.kertas + 0.45 + i * 0.12));
      if (kin <= 0) return;
      const flip = P(t, times[i], times[i] + 0.28);
      const sy = Math.abs(Math.cos(flip * Math.PI));
      const showB = flip > 0.5;
      c.save(); c.translate(slots[i][0], slots[i][1]); c.scale(kin, kin * Math.max(0.02, sy));
      chip(c, showB ? b : a, 0, 0, { size: 46, bg: showB ? RED : '#2a2d33', fg: showB ? WHITE : '#c8ccd2', line: showB ? null : 'rgba(255,255,255,0.15)' });
      if (!showB && flip > 0) { c.strokeStyle = RED; c.lineWidth = 6; c.beginPath(); c.moveTo(-200, 0); c.lineTo(-200 + 400 * clamp(flip * 2), 0); c.stroke(); }
      c.restore();
    });
  }
  stamp(c, 'SKIP', 790, 560, P(t, T.skip, T.skip + 0.25), { rot: 0.14, size: 80 });
}


// ================================================================ footage
const FOOTDIR = OW > 720 ? 'build/foot1080' : 'build/foot';
const IMG = new Map();
function loadImg(src) {
  if (IMG.has(src)) return IMG.get(src);
  const p = new Promise(r => { const im = new Image(); im.onload = () => r(im); im.onerror = () => r(null); im.src = src; });
  IMG.set(src, p); return p;
}
const FOOT = { 3734: { fps: 60, n: 309 }, 3698: { fps: 30, n: 66 } };
function footFrame(id, tl, speed = 1) {
  const f = FOOT[id], n = clamp(Math.floor(Math.max(0, tl) * speed * f.fps) + 1, 1, f.n);
  return loadImg(`${FOOTDIR}/${id}/${String(n).padStart(4, '0')}.jpg`);
}
function drawCover(c, im, o = {}) {   // o.s zum, o.cx/o.cy fokus (0..1), o.rot
  if (!im) return;
  const iw = im.width, ih = im.height, b = Math.max(W / iw, H / ih) * (o.s || 1);
  const hw = W / 2 / b, hh = H / 2 / b;
  const cx = clamp((o.cx ?? 0.5) * iw, hw, iw - hw), cy = clamp((o.cy ?? 0.5) * ih, hh, ih - hh);
  c.save(); c.translate(W / 2, H / 2); c.rotate(o.rot || 0); c.scale(b, b); c.drawImage(im, -cx, -cy); c.restore();
}
function grade(c, a = 0.22) {   // gred filem: gelap sedikit atas & bawah
  const g = c.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, `rgba(0,0,0,${a + 0.25})`); g.addColorStop(0.35, `rgba(0,0,0,${a * 0.3})`); g.addColorStop(0.7, `rgba(0,0,0,${a * 0.3})`); g.addColorStop(1, `rgba(0,0,0,${a + 0.3})`);
  c.fillStyle = g; c.fillRect(0, 0, W, H);
}
function boxerIcon(c, x, y, s, t) {   // dua omboh bertentangan
  if (s <= 0.01) return;
  c.save(); c.translate(x, y); c.scale(s, s);
  c.shadowColor = 'rgba(0,0,0,0.6)'; c.shadowBlur = 20;
  c.fillStyle = 'rgba(10,11,14,0.75)'; rr(c, -300, -80, 600, 160, 24); c.fill(); c.shadowColor = 'transparent';
  const a = t * 14, off = Math.cos(a) * 24;
  c.strokeStyle = '#cfd2d8'; c.lineWidth = 6; rr(c, -270, -42, 180, 84, 10); c.stroke(); rr(c, 90, -42, 180, 84, 10); c.stroke();
  c.fillStyle = RED; rr(c, -210 + off, -34, 64, 68, 8); c.fill(); rr(c, 146 - off, -34, 64, 68, 8); c.fill();
  c.strokeStyle = '#9aa0a8'; c.lineWidth = 9; c.lineCap = 'round';
  c.beginPath(); c.moveTo(-146 + off, 0); c.lineTo(Math.cos(a) * 20, Math.sin(a) * 20); c.lineTo(146 - off, 0); c.stroke();
  c.fillStyle = '#e8e8e8'; c.beginPath(); c.arc(0, 0, 16, 0, 7); c.fill();
  c.restore();
}

// ================================================================ BABAK 3 — enjin (IMG_3697 pegun)
async function scene3(c, t) {
  const im = await loadImg(`${FOOTDIR}/../foot/3697hi.jpg`);
  let o;
  if (t < T.boxer - 0.1) { const k = P(t, T.s3, T.boxer - 0.1); o = { s: lerp(1.03, 1.2, ease(k)), cx: 0.5, cy: lerp(0.64, 0.56, k) }; }
  else if (t < T.subaru - 0.1) { const z = out5(P(t, T.boxer - 0.1, T.boxer + 0.12)), k = P(t, T.boxer, T.subaru); o = { s: lerp(1.2, 2.4, z) + 0.12 * k, cx: lerp(0.5, 0.55, z), cy: lerp(0.56, 0.49, z) }; }
  else { const k = P(t, T.subaru - 0.1, T.s3b); o = { s: lerp(1.55, 1.75, k), cx: lerp(0.38, 0.6, k), cy: 0.7 }; }
  drawCover(c, im, o);
  grade(c, 0.2);
  // label
  const kU = life(t, T.usik, T.sama - 0.15, 0.3, 0.2);
  if (kU > 0) chip(c, 'ENJIN TAK DIUSIK', 540, 330, { sc: kU, size: 54, bg: WHITE, fg: INK, rot: -0.02 });
  const kS = life(t, T.sama, T.boxer - 0.2, 0.35, 0.2);
  if (kS > 0) {
    c.save(); c.translate(540, 330); c.scale(kS, kS);
    txt(c, 'RC', -230, 0, { size: 150, col: RED }); txt(c, '=', 0, 0, { size: 130 }); txt(c, 'RZ', 230, 0, { size: 150 });
    txt(c, 'ENJIN SAMA', 0, 120, { size: 44, font: 'F1', col: WHITE, track: 6 });
    c.restore();
  }
  const kB = life(t, T.boxer, T.subaru - 0.2, 0.35, 0.2);
  if (kB > 0) {
    c.save(); c.translate(540, 330); c.scale(kB, kB);
    txt(c, '2.4L', 0, -20, { size: 190, col: WHITE });
    txt(c, 'BOXER', 0, 120, { size: 70, font: 'F1', col: RED, track: 14 });
    c.restore();
    boxerIcon(c, 540, 1150, kB * 0.9, t);
  }
  const kT = life(t, T.subaru - 0.25, T.s3b - 0.2, 0.35, 0.2), kT2 = life(t, T.subaru, T.s3b - 0.2, 0.35, 0.2);
  if (kT > 0) {
    chip(c, 'TOYOTA', 330, 330, { sc: kT, size: 64, bg: WHITE, fg: INK, rot: -0.03 });
    txt(c, '×', 540, 335, { size: 90 * kT2 });
    chip(c, 'SUBARU', 760, 330, { sc: kT2, size: 64, bg: '#1d4fa3', rot: 0.03 });
  }
  const kL = life(t, T.lsd, T.s3b - 0.2, 0.35, 0.2);
  if (kL > 0) {
    chip(c, 'LSD  \u2713', 540, 520, { sc: kL, size: 80, bg: RED });
    txt(c, 'LIMITED SLIP DIFFERENTIAL', 540, 625, { size: 32 * kL, font: 'F1', track: 4 });
  }
}

// ================================================================ BABAK 3b — manual sahaja (gate 6-speed)
const GATE = { 1: [380, 760], 2: [380, 1040], 3: [540, 760], 4: [540, 1040], 5: [700, 760], 6: [700, 1040], R: [860, 760] };
function scene3b(c, t) {
  studio(c, t, { horizon: 2400 });
  const t0 = T.s3b;
  // gate
  c.save(); c.globalAlpha = out3(P(t, t0, t0 + 0.4));
  c.strokeStyle = '#2b2e35'; c.lineWidth = 46; c.lineCap = 'round';
  c.beginPath(); c.moveTo(380, 900); c.lineTo(860, 900);
  for (const x of [380, 540, 700]) { c.moveTo(x, 760); c.lineTo(x, 1040); }
  c.moveTo(860, 760); c.lineTo(860, 900); c.stroke();
  c.strokeStyle = '#3c4049'; c.lineWidth = 3; c.stroke();
  for (const [g, [x, y]] of Object.entries(GATE)) txt(c, g, x, y + (y < 900 ? -80 : 80), { size: 54, font: 'F1', col: g === 'R' ? GREY : WHITE });
  c.restore();
  // tombol bergerak 1->6
  const seq = ['N', 1, 2, 3, 4, 5, 6], dt = (T.so2 - 0.6 - (t0 + 0.5)) / 6;
  const pos = g => g === 'N' ? [540, 900] : GATE[g];
  let i = clamp(Math.floor((t - t0 - 0.5) / dt), 0, 5), k = inOut(P(t, t0 + 0.5 + i * dt, t0 + 0.5 + i * dt + Math.min(0.35, dt * 0.8)));
  const a = pos(seq[i]), b = pos(seq[i + 1]);
  // laluan: tengah dulu kemudian menegak
  const midY = 900, ax = a[0], ay = a[1], bx = b[0], by = b[1];
  let kx, ky;
  if (k < 0.33) { kx = ax; ky = lerp(ay, midY, k / 0.33); } else if (k < 0.66) { kx = lerp(ax, bx, (k - 0.33) / 0.33); ky = midY; } else { kx = bx; ky = lerp(midY, by, (k - 0.66) / 0.34); }
  const kg = c.createRadialGradient(kx - 20, ky - 24, 6, kx, ky, 74); kg.addColorStop(0, '#4b4e56'); kg.addColorStop(1, '#0d0e11');
  c.save(); c.shadowColor = 'rgba(0,0,0,0.7)'; c.shadowBlur = 30; c.shadowOffsetY = 14;
  c.fillStyle = kg; c.beginPath(); c.arc(kx, ky, 72, 0, 7); c.fill(); c.restore();
  c.strokeStyle = RED; c.lineWidth = 5; c.beginPath(); c.arc(kx, ky, 60, 0, 7); c.stroke();
  txt(c, String(seq[Math.min(6, i + (k > 0.5 ? 1 : 0))]).replace('N', 'N'), kx, ky + 3, { size: 50, font: 'F1', shadow: false });
  // teks
  const kM = back(P(t, t0 + 0.05, t0 + 0.45));
  c.save(); c.translate(540, 360); c.scale(kM, kM); txt(c, 'MANUAL', 0, 0, { size: 130 }); c.restore();
  const kA = life(t, T.auto, T.so2, 0.3, 0.2);
  if (kA > 0) {
    c.save(); c.translate(540, 1240); c.scale(kA, kA);
    chip(c, 'AUTO', 0, 0, { size: 70, bg: '#2a2d33', fg: '#c8ccd2' });
    c.strokeStyle = RED; c.lineWidth = 14; c.lineCap = 'round'; const q = P(t, T.auto + 0.1, T.auto + 0.35);
    c.beginPath(); c.moveTo(-150, -50); c.lineTo(-150 + 300 * q, -50 + 100 * q); c.stroke();
    c.restore();
  }
  stamp(c, 'MANUAL SAHAJA', 540, 560, P(t, T.manual2, T.manual2 + 0.25), { size: 64, rot: -0.06 });
}

// ================================================================ BABAK 3c — kereta kosong, "pandai-pandai korang"
function dashed(c, f) { c.save(); c.setLineDash([16, 14]); c.lineDashOffset = -performance.now() * 0; c.strokeStyle = 'rgba(255,255,255,0.85)'; c.lineWidth = 5; f(c); c.stroke(); c.restore(); }
function scene3c(c, t) {
  studio(c, t, { horizon: 1250 });
  const t0 = T.so2 - 0.15, kin = out3(P(t, t0, t0 + 0.7));
  const push = inOut(P(t, T.andthen, T.jadi)) * 0.25;
  c.save(); c.translate(540, 1000); c.scale(1 + push, 1 + push); c.translate(-540, -1000);
  const x = lerp(1400, 540, kin), y = 1250, s = 1.0;
  carWithReflection(c, x, y, s, { wheel: 'steel', spin: -(1 - kin) * 10, tag: 1, tagT: 3 });
  // rangka putus-putus barang yang belum ada
  const kg = P(t, T.lain, T.lain + 0.5);
  if (kg > 0) {
    c.save(); c.globalAlpha = kg; c.translate(x, y); c.scale(s, s);
    dashed(c, cc => { cc.beginPath(); cc.moveTo(-470, -312); cc.quadraticCurveTo(-370, -336, -262, -318); cc.lineTo(-262, -300); cc.quadraticCurveTo(-370, -310, -472, -296); cc.closePath(); cc.moveTo(-380, -205); cc.lineTo(-365, -300); cc.moveTo(-300, -225); cc.lineTo(-315, -300); });
    for (const wx of [-WB, WB]) dashed(c, cc => { cc.beginPath(); cc.arc(wx, -WR, 56, 0, 7); });
    c.restore();
    for (const [qx, qy, d] of [[x - 365 * s, y - 380, 0], [x - WB * s, y - 230, 0.15], [x + WB * s, y - 230, 0.3]]) {
      const kq = back(P(t, T.lain + d, T.lain + d + 0.35));
      txt(c, '?', qx, qy + Math.sin(t * 4 + d * 9) * 8, { size: 90 * kq, col: RED });
    }
  }
  c.restore();
  const kK = life(t, T.kosong2, T.andthen, 0.35, 0.2);
  if (kK > 0) { c.save(); c.translate(540, 420); c.scale(kK, kK); txt(c, 'KERETA', 0, -60, { size: 96 }); txt(c, 'KOSONG', 0, 60, { size: 120, col: RED }); c.restore(); }
  const kP = life(t, T.pandai, T.andthen, 0.35, 0.2);
  if (kP > 0) chip(c, 'PANDAI-PANDAI KORANG', 540, 640, { sc: kP, size: 50, bg: WHITE, fg: INK, rot: 0.02 });
}

// ================================================================ BABAK 4 — tangan (IMG_3734) buka kereta sebenar
async function scene4(c, t) {
  const tl = t - (T.jadi - 0.15);
  const im = await footFrame(3734, tl, 1);
  drawCover(c, im, { s: 1.06 - 0.04 * P(t, T.jadi, T.s5) });
  grade(c, 0.12);
  const rev = out3(P(t, T.jadi - 0.05, T.jadi + 0.45));
  if (rev < 1) {   // kereta vektor masih kelihatan di luar bulatan yang membesar dari hujung jari
    c.save(); c.beginPath(); c.rect(0, 0, W, H); c.arc(0.44 * W, 0.64 * H, rev * 2300, 0, 7, true); c.clip('evenodd');
    scene3c(c, t);
    c.restore();
    c.save(); c.strokeStyle = `rgba(255,255,255,${1 - rev})`; c.lineWidth = 18; c.beginPath(); c.arc(0.44 * W, 0.64 * H, rev * 2300, 0, 7); c.stroke(); c.restore();
  }
  flash(c, t, T.jadi + 0.02, 0.35);
}

// ================================================================ jadual babak
const SCENES = [];
function scheduleScenes() {
  T.rim = Wd(0, 'rim'); T.besi = Wd(0, 'besi'); T.spk = Wd(0, 'speaker'); T.dua = Wd(0, '2'); T.radio = Wd(0, 'radio');
  T.takada = Wd(0, 'tak'); T.kosong = Wd(0, 'kosong'); T.bajet = Wd(0, 'mesti'); T.tunggu = Wd(0, 'kau');
  T.s1end = LS(1) - 0.15; T.s2 = T.s1end;
  T.rz = Wd(1, 'rz'); T.sz = Wd(1, 'sz'); T.rc = Wd(1, 'rc'); T.kertas = Wd(1, 'atas'); T.memang = Wd(1, 'memang'); T.skip = Wd(1, 'skip');
  T.s3 = LS(2) - 0.15;
  T.usik = Wd(2, 'usik'); T.sama = Wd(2, 'sama'); T.boxer = Wd(2, '2'); T.subaru = Wd(2, 'buat'); T.lsd = Wd(2, 'lsd');
  T.s3b = Wd(2, 'manual') - 0.15; T.auto = Wd(2, 'auto'); T.manual2 = Wd(2, 'manual', 1); T.so2 = Wd(2, 'basically') - 0.1;
  T.kosong2 = Wd(2, 'kosong'); T.lain = Wd(2, 'yang', 2); T.pandai = Wd(2, 'pandai');
  T.andthen = Wd(3, 'and'); T.jadi = Wd(3, 'jadilah'); T.s5 = Wd(3, 'rim') - 0.15;
  SCENES.push([0, T.s2, scene1], [T.s2, T.s3, scene2], [T.s3, T.s3b, scene3], [T.s3b, T.so2 - 0.15, scene3b], [T.so2 - 0.15, T.jadi - 0.15, scene3c], [T.jadi - 0.15, T.s5, scene4]);
  // SFX: [masa, nama, gain]
  const flipT = [T.kertas + 0.35, T.kertas + 0.95, T.memang, T.memang + 0.55];
  window.SFX = [
    [0.0, 'flashwhoosh', 0.9], [0.95, 'swoosh', 0.5], [T.kosong, 'pop', 0.9], [T.rim - 0.15, 'whoosh2', 0.7], [T.besi, 'click', 0.8],
    [T.spk, 'pop', 0.8], [T.dua, 'pop', 0.8], [T.radio, 'pop', 0.8], [T.takada, 'hit', 0.8], [T.bajet, 'swish', 0.7], [T.tunggu, 'tap', 0.8],
    [T.s2 - 0.05, 'glitch', 0.7], [T.s2, 'flash', 0.6], [T.rz, 'swoosh', 0.6], [T.sz, 'swoosh', 0.6], [T.rc, 'swoosh', 0.6],
    [T.kertas - 0.2, 'whoosh2', 0.6], ...flipT.map(x => [x, 'click', 0.8]), [T.skip, 'hit', 1.0], [T.s3 - 0.05, 'glitch', 0.7], [T.s3, 'shutter', 0.6],
    [T.usik, 'pop', 0.8], [T.sama, 'swoosh', 0.6], [T.boxer - 0.1, 'whoosh2', 0.7], [T.boxer, 'hit', 0.8], [T.subaru - 0.25, 'pop', 0.8], [T.subaru, 'pop', 0.8],
    [T.lsd, 'click', 0.9], [T.s3b - 0.05, 'glitch', 0.6], [T.s3b, 'flash', 0.5], [T.auto, 'hit', 0.8], [T.manual2, 'hit', 1.0],
    [T.so2 - 0.15, 'swoosh', 0.7], [T.kosong2, 'pop', 0.8], [T.lain, 'pop', 0.6], [T.lain + 0.15, 'pop', 0.6], [T.lain + 0.3, 'pop', 0.6], [T.pandai, 'tap', 0.8],
    [T.jadi - 1.25, 'riser', 0.9], [T.jadi, 'thunder', 0.8], [T.jadi, 'flash', 0.7],
  ];
  const gdt = (T.so2 - 0.6 - (T.s3b + 0.5)) / 6;
  for (let i = 0; i < 6; i++) window.SFX.push([T.s3b + 0.5 + i * gdt + 0.25, 'tap', 0.7]);
  SCENES.push([T.s5, DURATION, (c, t) => { studio(c, t); txt(c, 'BAHAGIAN SETERUSNYA', 540, 900, { size: 50, col: GREY }); }]);
}
function transition(c, t) {   // kilat + glitch antara babak
  for (const [a] of SCENES.slice(1)) {
    const k = 1 - Math.abs(t - a) / 0.12;
    if (k > 0) { c.fillStyle = `rgba(255,255,255,${0.7 * k})`; c.fillRect(0, 0, W, H); }
  }
}

window.renderFrame = async t => {
  ctx.setTransform(SC, 0, 0, SC, 0, 0);
  ctx.clearRect(0, 0, W, H);
  const sc = SCENES.find(([a, b]) => t >= a && t < b) || SCENES[SCENES.length - 1];
  // gegaran kecil + whip pada pertukaran babak
  const dt = t - sc[0], whip = sc[0] > 0 && dt < 0.22 ? (1 - dt / 0.22) : 0;
  ctx.save();
  if (whip > 0) { ctx.translate(540, 960); ctx.scale(1 + whip * 0.12, 1 + whip * 0.12); ctx.translate(-540 + whip * 60, -960); }
  await sc[2](ctx, t);
  ctx.restore();
  transition(ctx, t);
  vignette(ctx);
  captions(ctx, t);
  grain(ctx, t);
};

window.ready = (async () => {
  VT = await (await fetch('vo_timing.json')).json();
  DURATION = VT.lines[VT.lines.length - 1].end + 2.2;
  window.DURATION = DURATION;
  CAPS = buildCaps();
  await Promise.all(['92px Euro', '40px F1', '76px Mont'].map(f => document.fonts.load(f)));
  scheduleScenes();
})();
