#!/usr/bin/env node
// Render a motion-graphics composition (an HTML page exposing window.MG) to MP4,
// or to a contact sheet of stills for checking the layout before a full render.
//
// Usage:
//   node render.mjs motion/<slug>                       -> motion/<slug>/out/<slug>.mp4
//   node render.mjs motion/<slug> --scale 2             -> 2x resolution (1080x1920 becomes 2160x3840, 4K)
//   node render.mjs motion/<slug> --fps 60
//   node render.mjs motion/<slug> --audio music.mp3     -> mux an audio track (cut to the video length)
//   node render.mjs motion/<slug> --stills auto         -> 8 evenly spaced stills + out/sheet.jpg
//   node render.mjs motion/<slug> --stills 0.5,2,4.25   -> stills at those seconds + out/sheet.jpg
//   node render.mjs motion/<slug> --from 2 --to 4       -> render only part of the timeline
//   node render.mjs motion/<slug> --out path/to/file.mp4
//
// The page contract (see template/index.html):
//   window.MG = { width, height, fps, duration, seek(t) -> void|Promise, ready: Promise }

import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);
let chromium;
try {
  ({ chromium } = require('playwright'));
} catch {
  try {
    ({ chromium } = require(require.resolve('playwright', { paths: [process.cwd()] })));
  } catch {
    console.error('Playwright is not installed. Run: npm i -D playwright && npx playwright install chromium');
    process.exit(1);
  }
}

function parseArgs(argv) {
  const args = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const key = a.slice(2);
      const next = argv[i + 1];
      if (next === undefined || next.startsWith('--')) args[key] = true;
      else { args[key] = next; i++; }
    } else args._.push(a);
  }
  return args;
}

const args = parseArgs(process.argv.slice(2));
if (!args._[0]) {
  console.error('Usage: node render.mjs <composition dir or html> [--scale 2] [--fps 30] [--audio file] [--stills auto|t1,t2] [--from s] [--to s] [--out file.mp4]');
  process.exit(1);
}

let htmlPath = path.resolve(args._[0]);
if (fs.existsSync(htmlPath) && fs.statSync(htmlPath).isDirectory()) htmlPath = path.join(htmlPath, 'index.html');
if (!fs.existsSync(htmlPath)) { console.error(`Not found: ${htmlPath}`); process.exit(1); }
const projectDir = path.dirname(htmlPath);
const slug = path.basename(projectDir);
const outDir = path.join(projectDir, 'out');
fs.mkdirSync(outDir, { recursive: true });

const scale = Number(args.scale ?? 1);
const url = pathToFileURL(htmlPath).href;
// Set MG_CHROMIUM to a Chrome/Chromium binary if Playwright cannot find its own browser.
const launchOpts = process.env.MG_CHROMIUM ? { executablePath: process.env.MG_CHROMIUM } : {};
const browser = await chromium.launch(launchOpts);

async function openPage(viewport, dsf) {
  const page = await browser.newPage({ viewport, deviceScaleFactor: dsf });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('requestfailed', (r) => errors.push(`Failed to load ${r.url()}`));
  await page.goto(url, { waitUntil: 'load' });
  try {
    await page.waitForFunction(() => window.MG && typeof window.MG.seek === 'function', null, { timeout: 15000 });
  } catch {
    throw new Error(`window.MG was never defined.${errors.length ? ' Page errors:\n  ' + errors.join('\n  ') : ''}`);
  }
  await page.evaluate(() => window.MG.ready);
  return { page, errors };
}

try {
  // Probe the composition for its size and timing.
  const probe = await openPage({ width: 1080, height: 1920 }, 1);
  const meta = await probe.page.evaluate(() => ({
    width: window.MG.width, height: window.MG.height, fps: window.MG.fps, duration: window.MG.duration,
  }));
  await probe.page.close();
  if (!meta.width || !meta.height || !meta.duration) throw new Error(`window.MG needs width, height and duration. Got ${JSON.stringify(meta)}`);

  const fps = Number(args.fps ?? meta.fps ?? 30);
  const from = Number(args.from ?? 0);
  const to = Math.min(Number(args.to ?? meta.duration), meta.duration);
  const { page, errors } = await openPage({ width: meta.width, height: meta.height }, scale);
  const seek = (t) => page.evaluate(async (t) => { await window.MG.seek(t); }, t);
  const outW = Math.round(meta.width * scale), outH = Math.round(meta.height * scale);

  if (args.stills) {
    const times = args.stills === true || args.stills === 'auto'
      ? Array.from({ length: 8 }, (_, i) => +(from + ((to - from) * (i + 0.5)) / 8).toFixed(2))
      : String(args.stills).split(',').map(Number).filter((n) => !Number.isNaN(n));
    for (const f of fs.readdirSync(outDir)) if (/^still_\d+\.jpg$/.test(f)) fs.rmSync(path.join(outDir, f));
    for (let i = 0; i < times.length; i++) {
      await seek(times[i]);
      await page.screenshot({ path: path.join(outDir, `still_${String(i + 1).padStart(2, '0')}.jpg`), type: 'jpeg', quality: 90 });
    }
    const cols = Math.min(times.length, 4), rows = Math.ceil(times.length / cols);
    const sheet = path.join(outDir, 'sheet.jpg');
    await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(outDir, 'still_%02d.jpg'),
      '-vf', `scale=360:-1,tile=${cols}x${rows}:padding=8:color=0x222222`, '-frames:v', '1', sheet]);
    console.log(`Stills (${outW}x${outH}) at: ${times.map((t, i) => `#${i + 1}=${t}s`).join('  ')}`);
    console.log(`Contact sheet: ${sheet}`);
  } else {
    const out = path.resolve(args.out ?? path.join(outDir, `${slug}${scale > 1 ? `-${outW}x${outH}` : ''}.mp4`));
    const frames = Math.max(1, Math.round((to - from) * fps));
    const ffArgs = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-'];
    if (args.audio) ffArgs.push('-i', path.resolve(String(args.audio)));
    ffArgs.push('-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', scale > 1 ? '16' : '18', '-preset', 'medium',
      '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2');
    if (args.audio) ffArgs.push('-c:a', 'aac', '-b:a', '192k', '-shortest');
    ffArgs.push('-movflags', '+faststart', out);
    const ff = spawn('ffmpeg', ffArgs, { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = new Promise((res, rej) => ff.on('close', (c) => (c === 0 ? res() : rej(new Error(`ffmpeg exited with ${c}`)))));
    // Capture through CDP: faster than page.screenshot. The clip's scale must equal --scale,
    // or CDP returns CSS-pixel frames (1080x1920) even on a 2x page.
    const cdp = await page.context().newCDPSession(page);
    const clip = { x: 0, y: 0, width: meta.width, height: meta.height, scale };
    const capture = async () => {
      const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 95, optimizeForSpeed: true, clip });
      return Buffer.from(data, 'base64');
    };
    const started = Date.now();
    for (let i = 0; i < frames; i++) {
      await seek(from + i / fps);
      const buf = await capture();
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
      if (i % fps === 0 || i === frames - 1) {
        process.stdout.write(`\rFrame ${i + 1}/${frames}  (${((Date.now() - started) / 1000).toFixed(0)}s)`);
      }
    }
    ff.stdin.end();
    await done;
    const mb = (fs.statSync(out).size / 1e6).toFixed(1);
    console.log(`\nRendered ${frames} frames, ${(to - from).toFixed(2)}s at ${fps}fps, ${outW}x${outH}, ${mb} MB`);
    console.log(`Video: ${out}`);
  }
  if (errors.length) console.warn(`Page warnings:\n  ${[...new Set(errors)].join('\n  ')}`);
} catch (e) {
  console.error(`Render failed: ${e.message}`);
  process.exitCode = 1;
} finally {
  await browser.close();
}

function run(cmd, cmdArgs) {
  return new Promise((res, rej) => {
    const p = spawn(cmd, cmdArgs, { stdio: 'inherit' });
    p.on('close', (c) => (c === 0 ? res() : rej(new Error(`${cmd} exited with ${c}`))));
  });
}
