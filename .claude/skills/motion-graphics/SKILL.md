---
name: motion-graphics
description: Create premium motion graphics videos (logo reveals, intros, title cards, kinetic typography, animated explainers, promo clips, TikTok/Reels/Shorts graphics) as code and render them to MP4 up to 4K. Use when the user asks for a motion graphic, animation, animated video, intro/outro, logo animation, text animation, or says "buat motion graphic", "animasi", "video intro". Works from a text prompt plus optional logo/images; always shows a numbered storyboard and waits for "go" before rendering.
---

# Motion Graphics

Turn a short description (and optionally a logo or images) into a finished motion-graphics MP4.
The animation is an HTML page animated with GSAP on one paused timeline. A renderer seeks that
timeline frame by frame in headless Chromium and pipes the frames to ffmpeg. No video model and
no external service: everything runs on this machine.

**Talk to the user in the language they write in** (often Bahasa Melayu). Keep messages short and
non-technical: the user may be on a phone and does not need to see code.

Files in this skill (paths relative to this SKILL.md):
- `scripts/new.mjs`: creates `motion/<slug>/` from the template
- `scripts/render.mjs`: renders stills (for checking) or the MP4
- `template/index.html`: starter composition showing every pattern below
- `vendor/gsap.min.js`: GSAP 3.12.5, copied into each project

Requirements: Node 18+, ffmpeg, and Playwright with Chromium (`require('playwright')` must work).
If one is missing, tell the user which, and install Playwright with `npm i -D playwright && npx playwright install chromium` only if they agree.

## Workflow

### 1. Brief (one message, only what is missing)
Collect these. Use the default in brackets for anything the user did not say; do not ask about it.
- What it is for and the main message (required: ask if absent)
- Format [9:16, 1080×1920 for TikTok/Reels/Shorts]. Others: 4:5 1080×1350, 1:1 1080×1080, 16:9 1920×1080
- Length [6–10 s]
- On-screen text, exactly as it should appear [write it yourself from the message, keep it short]
- Brand: name, colours, font [derive a palette from the logo if given, else pick one that suits the subject]
- Logo or images [none: use a typographic mark]. Attached files: copy them into `motion/<slug>/assets/`
- Style references or mood [clean, premium, confident]
- Music file [none: silent video]

If the user already gave enough, skip straight to the storyboard.

### 2. Storyboard: then STOP and wait
Show a numbered table in the user's language. One row per scene, times in seconds:

| # | Masa | Apa yang nampak | Teks | Gerakan |
|---|------|-----------------|------|---------|
| 1 | 0.0–1.8 | Logo di tengah, cahaya oren | — | Logo "pop" masuk, gelang cahaya mengembang |
| 2 | 1.6–3.2 | Logo naik ke atas, tajuk muncul | "Make it move." | Perkataan naik satu per satu |

Below it list: format and size, total length, colours, font. Then end with:
**"Taip *go* untuk render, atau bagitahu apa yang nak diubah."**

Do not write the composition until the user says go (or clearly approves). If they ask for changes,
show the updated storyboard and wait again.

### 3. Build
1. `node <skill>/scripts/new.mjs <slug> --size <WxH>` (run from the repo root; `<skill>` is this skill's directory, e.g. `.claude/skills/motion-graphics`).
2. Edit `motion/<slug>/index.html`. Replace the template's scenes with the storyboard's. Keep one
   `// SCENE n (start–end s): ...` comment per storyboard row so changes map back to the table.
3. Follow the contract and the craft rules below.

### 4. Check before the full render
Run `node <skill>/scripts/render.mjs motion/<slug> --stills <t1,t2,...>` with one time per scene,
each taken when that scene is fully on screen. Read `motion/<slug>/out/sheet.jpg` and check:
text fits and is not clipped, nothing overlaps by accident, text stays in the safe zone, contrast is
readable, the logo is sharp, and each scene matches the storyboard. Fix what you find, then
re-check once. Also fix anything printed under "Page warnings" (a failed font or image load means
the render will not look as designed).

### 5. Render and deliver
- Default: `node <skill>/scripts/render.mjs motion/<slug>` → `motion/<slug>/out/<slug>.mp4` (1080p-class, fast).
- 4K on request: add `--scale 2` (1080×1920 becomes 2160×3840). About 4× slower.
- Music: add `--audio path/to/file.mp3`; it is cut to the video length.
- 60 fps on request: `--fps 60`.

Deliver the MP4 to the user. If a `SendUserFile` tool exists (cloud or phone sessions), send the file
with it so it reaches their phone; otherwise give the full path. Say how long it is, the resolution,
and that they can import it into CapCut or post it directly. Rendered files live in `out/`, which is
git-ignored: do not commit videos. Commit the `motion/<slug>/` source only if the user asks.

### 6. Revisions
Change only what the user asked for, keep everything else identical, re-render, send again.
Mention which scene numbers changed.

## Composition contract (the renderer depends on this)
The page must define, after building the timeline:
```js
window.MG = {
  width, height, fps, duration,          // duration = tl.duration(), in seconds
  seek(t) { tl.seek(t, false); drawFx(t); },  // must fully determine the frame for time t
  ready: Promise.all([document.fonts.ready, ...images.decode()]),
};
```
- Everything visible must be a pure function of `t`. Use ONE paused GSAP timeline (`gsap.timeline({paused:true})`) with absolute positions in seconds.
- **Never** use CSS `animation`/`transition`, `setTimeout`, `setInterval`, `requestAnimationFrame` loops, or `Date.now()` to drive the picture: the renderer will not see them. (The template's preview loop only runs outside the renderer.)
- **Never** use `Math.random()`: use the template's seeded `rng(seed)`.
- Canvas effects (particles, lines, noise) are drawn inside `seek` from `t` alone, sized with `devicePixelRatio` like the template so 4K stays sharp.
- The viewport is exactly the frame, so `vw`, `vh`, `vmin` are frame units. Size type in `vmin`.
- Assets load by relative path (`assets/logo.svg`). Google Fonts load from the `<link>`; keep a local fallback (`Inter`) in every font stack.
- Avoid large `filter: blur()` and `backdrop-filter`: they are very slow at 4K. Use gradients for glows. Small blurs on exiting text are fine.
- `<video>` footage is not supported by the renderer; this skill makes graphics, not edits of filmed clips. For cutting the user's own footage, suggest CapCut and offer the graphic as an overlay or intro.

## Craft rules: what makes it look premium
**Timing**
- Entrances 0.5–0.9 s, exits 0.3–0.6 s (exits faster than entrances).
- Hold readable text on screen for at least 0.3 s per word + 1 s.
- Overlap scenes by 0.2–0.4 s so nothing waits on an empty frame; never a blank frame mid-video.
- End with a 0.6–1.0 s hold on the final frame.
- Hook in the first 0.5 s: something already moving on frame one (glow, particles, logo).

**Easing**
- Never linear for UI or type. Entrances `power3.out`/`power4.out`/`expo.out`; playful pops `back.out(1.7)`; moves between two places `power3.inOut`; exits `power2.in`.
- Stagger words or items by 0.06–0.12 s. Stagger letters only for very short words.

**Motion vocabulary** (combine 2–3, not all): masked word rise (template `splitWords`), scale-pop with ring pulse, highlight wipe behind a keyword, slide + blur-out exits, counter/number roll (tween a proxy object and write `textContent` in `onUpdate`), line draw (`stroke-dashoffset` on SVG paths), card stack/flip in 3D (`rotateY` with `perspective` on the parent), camera push (slow `scale` 1 → 1.06 on the whole stage).

**Layout and type**
- One idea per scene. At most two text sizes per scene.
- 9:16 safe zone: keep text and logos away from the top ~140 px, bottom ~440 px and right ~150 px (TikTok/Reels UI). Open `index.html?guides` to see the zones; check them in the stills.
- Minimum text size about 4.5 vmin for body, 9 vmin+ for headlines on 9:16.
- Display type: tight tracking (−0.03 to −0.05 em), line-height ~0.95. Body: normal tracking, line-height ~1.25.
- Contrast: body text must read clearly on its background; put text on the accent colour only with the `--accent-ink` colour.

**Colour**
- Set the brand tokens at the top of `:root` first; use only tokens in the CSS.
- One accent colour, used for at most ~15% of the frame. Neutrals should lean slightly toward the accent's hue.
- Logo given: sample its main colour for `--accent`. Logo with a white box background on a dark video: tell the user and ask for a transparent PNG or SVG.

## Troubleshooting
- `window.MG was never defined`: a script error; the renderer prints the page errors. Fix and re-run.
- Font looks like a fallback: the Google Fonts request failed (no network). Use a font installed locally (`fc-list`), or put a `.woff2` in `assets/` and load it with `@font-face`.
- Render is slow: use the default scale for drafts, `--scale 2` only for the final; remove big blurs.
- Video looks choppy: lengthen the eases or add stagger; for very fast motion use `--fps 60`.
