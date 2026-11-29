#!/usr/bin/env node
// Create a new motion-graphics project from the template.
//
// Usage:
//   node new.mjs <slug> [--size 1080x1920] [--fps 30] [--root motion]
//
// Creates <root>/<slug>/ with index.html (the composition), gsap.min.js and assets/.
// Common sizes: 1080x1920 (TikTok/Reels/Shorts 9:16), 1080x1350 (IG feed 4:5),
//               1080x1080 (square), 1920x1080 (YouTube 16:9).

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const skillDir = path.resolve(here, '..');
const argv = process.argv.slice(2);
const slug = argv.find((a) => !a.startsWith('--'));
const opt = (name, def) => { const i = argv.indexOf(`--${name}`); return i >= 0 ? argv[i + 1] : def; };

if (!slug || !/^[a-z0-9][a-z0-9-]*$/.test(slug)) {
  console.error('Usage: node new.mjs <slug> [--size 1080x1920] [--fps 30] [--root motion]   (slug: lowercase letters, digits, hyphens)');
  process.exit(1);
}
const [width, height] = opt('size', '1080x1920').split('x').map(Number);
const fps = Number(opt('fps', 30));
if (!width || !height) { console.error('--size must look like 1080x1920'); process.exit(1); }

const dir = path.resolve(opt('root', 'motion'), slug);
if (fs.existsSync(path.join(dir, 'index.html'))) {
  console.error(`${dir}/index.html already exists. Edit it, or choose another slug.`);
  process.exit(1);
}
fs.mkdirSync(path.join(dir, 'assets'), { recursive: true });
const html = fs.readFileSync(path.join(skillDir, 'template', 'index.html'), 'utf8')
  .replaceAll('__WIDTH__', String(width))
  .replaceAll('__HEIGHT__', String(height))
  .replaceAll('__FPS__', String(fps));
fs.writeFileSync(path.join(dir, 'index.html'), html);
fs.copyFileSync(path.join(skillDir, 'vendor', 'gsap.min.js'), path.join(dir, 'gsap.min.js'));

// Keep rendered files out of git.
const ignore = path.join(path.dirname(dir), '.gitignore');
if (!fs.existsSync(ignore)) fs.writeFileSync(ignore, '*/out/\n');

console.log(`Created ${dir}`);
console.log(`  index.html   ${width}x${height} @ ${fps}fps (starter composition: replace its scenes)`);
console.log('  assets/      put logos, images and fonts here');
