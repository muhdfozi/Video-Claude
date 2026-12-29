// Render scene.html -> MP4 (tanpa audio) untuk julat masa tertentu.
//   node projects/gr86/render.js preview 0 24.3      -> build/part_video.mp4 (720x1280)
//   node projects/gr86/render.js final               -> build/video.mp4 (1080x1920)
//   node projects/gr86/render.js stills 1.0 5.2 ...  -> build/stills/t<saat>.jpg (720x1280)
const http = require('http');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..', '..');
const PROJ = 'projects/gr86';
const mode = process.argv[2] || 'preview';
const args = process.argv.slice(3).map(parseFloat);
const FPS = 30;
const OW = mode === 'final' ? 1080 : 720;

const SCENE = process.env.SCENE || 'scene.html';
const MIME = { '.woff2': 'font/woff2', '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.ttf': 'font/ttf', '.jpg': 'image/jpeg', '.png': 'image/png' };
function serve() {
  return new Promise(res => {
    const srv = http.createServer((req, rsp) => {
      const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
      if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { rsp.writeHead(404); return rsp.end(); }
      rsp.writeHead(200, { 'Content-Type': MIME[path.extname(p).toLowerCase()] || 'application/octet-stream' });
      fs.createReadStream(p).pipe(rsp);
    });
    srv.listen(0, '127.0.0.1', () => res(srv));
  });
}

(async () => {
  const srv = await serve();
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: OW, height: Math.round(OW * 16 / 9) } });
  page.on('console', m => { if (m.type() === 'error') console.error('[page]', m.text()); });
  page.on('pageerror', e => console.error('[pageerror]', e.message));
  await page.goto(`http://127.0.0.1:${srv.address().port}/${PROJ}/${SCENE}?w=${OW}`);
  await page.evaluate(() => window.ready);
  const grab = (t, q) => page.evaluate(async ([t, q]) => { await window.renderFrame(t); return document.getElementById('c').toDataURL('image/jpeg', q); }, [t, q]);
  const outDir = path.join(ROOT, PROJ, 'build');
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(path.join(outDir, 'sfx.json'), JSON.stringify(await page.evaluate(() => window.SFX || [])));
  fs.writeFileSync(path.join(outDir, 'music_mute.json'), JSON.stringify(await page.evaluate(() => window.MUSIC_MUTE || [])));

  if (mode === 'stills') {
    const sd = path.join(outDir, 'stills'); fs.mkdirSync(sd, { recursive: true });
    for (const t of args) {
      const url = await grab(t, 0.9);
      fs.writeFileSync(path.join(sd, `t${t.toFixed(2).padStart(6, '0')}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
    }
    console.log('stills ->', sd);
  } else {
    const dur = await page.evaluate(() => window.DURATION);
    const t0 = args.length ? args[0] : 0, t1 = args.length > 1 ? args[1] : dur;
    const f0 = Math.round(t0 * FPS), f1 = Math.round(t1 * FPS);
    const out = path.join(outDir, mode === 'final' ? 'video.mp4' : 'part_video.mp4');
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
      '-c:v', 'libx264', '-preset', mode === 'final' ? 'slow' : 'veryfast', '-crf', mode === 'final' ? '16' : '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out],
      { stdio: ['pipe', 'inherit', 'inherit'] });
    const tS = Date.now();
    for (let f = f0; f < f1; f++) {
      const url = await grab(f / FPS, mode === 'final' ? 0.95 : 0.88);
      if (!ff.stdin.write(Buffer.from(url.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
      if ((f - f0) % 150 === 0) console.log(`frame ${f - f0}/${f1 - f0}  ${((Date.now() - tS) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
    console.log('video ->', out, `(${t0}s - ${t1}s)`);
  }
  await browser.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
