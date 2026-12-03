---
name: "system-explainer-video"
description: "Make a 16:9 desktop explainer video for a system, its architecture, a SaaS product, dashboard or platform: one Egyptian Gemini-TTS voice-over, animated architecture diagrams, real app footage, code, clay motion graphics on the cream Notebook palette, rendered with HyperFrames."
---

# System explainer video

Makes one **desktop video (1920×1080, 30 fps, MP4)** that explains a system. Typical subjects:

- its architecture and how a request flows through it
- a SaaS product
- a dashboard
- a frontend
- an education platform

There is **one narrator voice**: Egyptian colloquial Arabic, made with Google Gemini TTS.

The video is code:

- an HTML stage with a deterministic `render(t)`
- rendered by **HyperFrames** (`scripts/hf_wrap.py`)
- the narrator's voice mixed in with ffmpeg and added as the composition's audio

## Owner's defaults

**Format**

- One video only: **16:9 desktop**.
- One narrator, the same voice in every scene. Default voice **Mako**, model `gemini-3.8-flash-tts`.

**Language**

- Narration is **Egyptian colloquial Arabic**.
- Technical terms stay in English the way Egyptian engineers say them: API, cache, queue, database, deploy…

**Look**

- Clay style on the **Notebook palette** (`references/notebook-palette.md`): cream paper `#F3EEE4` with a faint dot grid, clay cards `#FBF8F2`, ink `#1A1714`, one accent `#E2572B`, highlighter `#FFD84D`. A storyboard `brand` may only change the accent.
- **Tajawal** font: 500 / 700 / 800, from `@fontsource/tajawal`.
- **Remix Icon** for every icon, from the `remixicon` npm package. **No emoji as icons.**

**Sound and claims**

- **No background music.** Voice only, plus optional soft whooshes on cuts.
- No "free" claims, and no claims the system doesn't really meet.

**Length**

- 60–180 s.
- One idea per scene.
- Each voice line is 1–2 sentences, about 3–8 s.

**Safety**

- Never film real customer data, secrets or tokens. Use demo or seed data.
- Never print API keys.

## Scene types

The stage supports six scene types:

| type | use it for |
|---|---|
| `title` | opening: logo, name, one-line promise, a few tiles (the main parts of the system) |
| `diagram` | **architecture.** Boxes (services, DBs, queues, clients) appear, arrows draw, then a request **flows** step by step: the active arrow glows, a packet travels along it, and a numbered caption shows each step. Steps can be synced to narration lines. |
| `shot` | real footage of the app (desktop screen frame, or phone frame) + 1–3 side points |
| `bullets` | 2–6 cards: why / benefits / tech choices / trade-offs |
| `code` | a code snippet with lines highlighted in sync with the narration |
| `outro` | logo, recap tiles, link |

A common order:

1. title
2. problem / overview (bullets)
3. architecture (diagram)
4. one or two request flows (diagram)
5. features in the real UI (shot × 2–4)
6. key code (code)
7. why it scales / lessons (bullets)
8. outro

## Folder

```
explainer/
  stage.html  hf_wrap.py  build.py  tts.py  tour.mjs
  storyboard.json  lines.json  tour.json
  fonts/        tajawal-arabic-{500,700,800}-normal.woff2, inter-latin-700-normal.woff2
  remixicon.css remixicon.woff2   (from node_modules/remixicon/fonts; in the css keep only the woff2 src)
  img/logo.png  (512 px)
  clips/<id>/0000.jpg …   vo/   audio/   hf/   (hf/ = the generated HyperFrames project)
```

- Fonts are local only. Never load Google Fonts in the renderer.
- Add `explainer/*.mp4`, `hf/`, `clips/` to `.gitignore`.

## Step 1: understand the system, then write the storyboard

Read the code, the README and the infra config (docker-compose, k8s, terraform, env names) before writing anything. Build a real map of:

- clients
- gateways
- services
- data stores
- queues and workers
- external APIs
- CDN or cache
- auth

Ask the owner only what the code can't tell you:

- the audience (devs or clients)
- which flows to show
- the app URL and a demo login
- the CTA or link

Then write `storyboard.json`.

**`vo`** is the id of a narration line, or a list of ids played back to back.

**Diagram coordinates** are in the 1920×1080 canvas:

- Keep nodes between x 150–1770 and y 250–900. The title is at the top and the step caption at the bottom.
- Leave at least 380 px between node centres horizontally and 200 px vertically.
- **RTL reading order:** put the user or client on the **right**, and the data stores and back-office on the **left**.

```json
{
  "brand": { "logo": "img/logo.png", "accent": "#E2572B", "dark": "#1A1714", "flow": "#E2572B" },
  "scenes": [
    { "id": "title", "type": "title", "vo": "n1", "title": "منصة بداية", "sub": "إزاي السيستم شغال من جوه",
      "tiles": [{ "icon": "server", "text": "API" }, { "icon": "database-2", "text": "Database" }, { "icon": "stack", "text": "Queue" }] },
    { "id": "arch", "type": "diagram", "vo": ["n2", "n3", "n4"], "title": "معمارية السيستم", "icon": "node-tree", "sub": "طلب واحد من البداية للنهاية",
      "nodes": [
        { "id": "u",   "label": "المستخدم", "icon": "user-3",     "tech": "Browser",     "x": 1650, "y": 560 },
        { "id": "fe",  "label": "الواجهة",   "icon": "window-2",   "tech": "Next.js",     "x": 1250, "y": 560 },
        { "id": "api", "label": "السيرفر",   "icon": "server",     "tech": "Laravel API", "x": 850,  "y": 560 },
        { "id": "db",  "label": "قاعدة البيانات", "icon": "database-2", "tech": "MySQL",   "x": 420,  "y": 380 },
        { "id": "q",   "label": "الطابور",    "icon": "stack",      "tech": "Redis Queue", "x": 420,  "y": 760 },
        { "id": "w",   "label": "العامل",     "icon": "settings-5", "tech": "Worker",      "x": 150,  "y": 760 } ],
      "edges": [ { "from": "u", "to": "fe", "label": "HTTPS" }, { "from": "fe", "to": "api", "label": "REST" },
                 { "from": "api", "to": "db", "label": "SQL" }, { "from": "api", "to": "q", "label": "job" }, { "from": "q", "to": "w" } ],
      "flow": [ { "from": "u", "to": "fe", "text": "المستخدم يفتح الكورس", "vo": "n2" },
                { "from": "fe", "to": "api", "text": "الواجهة تطلب البيانات" },
                { "from": "api", "to": "db", "text": "السيرفر يقرا من الداتابيز", "vo": "n3" },
                { "from": "api", "to": "q", "text": "ويحط الشغل التقيل في الطابور", "vo": "n4" },
                { "from": "q", "to": "w", "text": "والعامل يخلصه في الخلفية" } ] },
    { "id": "ui", "type": "shot", "vo": "n5", "clip": "dash", "fps": 15, "frame": "screen", "title": "لوحة التحكم", "icon": "dashboard",
      "points": [{ "icon": "bar-chart-box", "text": "أرقام اليوم لحظة بلحظة" }, { "icon": "filter-3", "text": "فلترة بالكورس والمدرّس" }] },
    { "id": "code", "type": "code", "vo": ["n6", "n7"], "title": "مثال من الكود", "icon": "code-s-slash",
      "code": "Route::post('/enroll', function (Request $r) {\n    $enrollment = Enrollment::create($r->validated());\n    SendWelcomeEmail::dispatch($enrollment);\n    return response()->json($enrollment, 201);\n});",
      "highlight": [{ "lines": [2, 2], "vo": "n6" }, { "lines": [3, 3], "vo": "n7" }] },
    { "id": "why", "type": "bullets", "vo": "n8", "title": "ليه كده؟", "icon": "lightbulb-flash",
      "items": [{ "icon": "speed-up", "text": "سرعة", "sub": "الشغل التقيل بره الطلب" }, { "icon": "expand-diagonal", "text": "توسّع", "sub": "نزوّد عمال حسب الضغط" }] },
    { "id": "outro", "type": "outro", "vo": "n9", "title": "منصة بداية", "sub": "…", "tiles": [{ "icon": "github", "text": "الكود" }], "url": "example.com" }
  ]
}
```

Rules for the fields:

- **Icons:** give the bare Remix name, e.g. `server` → `ri-server-line`. Full names like `ri-play-fill` also work.
- **Node labels:** Arabic in `label`, the technology in `tech` (it renders LTR). Don't write «الـ API» in a label: the mixed direction renders badly. Use «السيرفر» plus `tech: "API"`.
- **Edge fine-tuning:** `curve` (±px) bends an edge; `lx` / `ly` move its label.
- **Flow timing:**
  - A flow step with `"vo": "n3"` starts when that line starts.
  - Steps without a time are spread between the timed ones.
  - With no times at all, the steps are spread over the scene.
  - A step never starts before the diagram has drawn.
- **Shot `frame`:** `screen` for 16:9 desktop UI footage, `phone` for a mobile UI clip (540×1170).
- **Scene timing:** `min` (default 3.5 s), `pre` (0.4 s before the voice starts) and `post` (0.7 s; 1.5 s for the outro) tune a scene's length.

## Step 2: narration (TTS, one voice)

1. Write `lines.json` with every `vo` id, in story order.
2. Run `tts.py`. It gives `vo/<id>.wav` and `vo/durations.json`.

`lines.json`:

```json
[ { "id": "n1", "text": "النهارده هنشوف منصة بداية شغالة إزاي من جوه.", "style": "warm, confident intro" },
  { "id": "n2", "text": "أول ما المستخدم يفتح الكورس، الواجهة بتبعت طلب للسيرفر.", "style": "clear, explaining" } ]
```

Writing tips:

- One idea per line.
- Write numbers the way they are spoken.
- English terms in Latin letters are fine («API», «cache»). The model reads them the way an Egyptian engineer would.

**Voice-over: read `references/voice-over.md`** and use `scripts/tts.py` (copy it into the work folder).
- Emotion tags such as `[laughs]` and `[sighs]` go in `lines.json`.
- Auto fallback order: ElevenLabs → OpenRouter → Gemini API → a manual script for Gemini TTS in the browser.
- **The Gemini end glitch is cut from every take.** Takes made by hand go through `--clean-only`.

**Network:** if the sandbox can't reach the TTS APIs, run `tts.py` on the owner's computer or give them the
one command, and continue once `vo/durations.json` exists. Don't download or run local TTS models.

**Test first.** Run `--only n1` and listen to its last second. Then generate the rest.

If the voice name is rejected, list the voices the model supports and pick a warm male one. Use the same voice for the whole video.

**Re-take a line:** delete its WAV, adjust `style` or the wording, then run `--only <id>`.

## Step 3: timing + audio (`build.py`)

```python
#!/usr/bin/env python3
"""storyboard.json + vo/durations.json → timing.json and audio/mix.wav.     python3 build.py storyboard.json vo/
A scene's "vo" is one line id or a list of ids (played one after another, 0.25 s apart).
Scene length = max(min, pre + voice + post) (defaults min 3.5, pre 0.4, post 0.7; outro post 1.5).
Diagram flow steps / code highlights may say {"vo": "n5"}: they then start when that line starts.
Voice only, no music (+ sfx/whoosh.wav on every cut if that file exists)."""
import json, subprocess, sys
from pathlib import Path

GAP = 0.25
sb = json.loads(Path(sys.argv[1]).read_text())
vo = Path(sys.argv[2]); durs = json.loads((vo / 'durations.json').read_text())
t, cues = 0.0, []
for s in sb['scenes']:
    pre = s.get('pre', 0.4)
    post = s.get('post', 1.5 if s.get('type') == 'outro' else 0.7)
    ids = s['vo'] if isinstance(s.get('vo'), list) else ([s['vo']] if s.get('vo') else [])
    off, at = pre, {}
    for v in ids:
        if v not in durs: sys.exit(f'missing voice line {v} (scene {s["id"]})')
        at[v] = off; cues.append((vo / f'{v}.wav', t + off)); off += durs[v] + GAP
    if ids: off -= GAP
    s['start'] = round(t, 3); s['dur'] = round(max(s.get('min', 3.5), off + post), 3)
    for steps in (s.get('flow', []), s.get('highlight', [])):
        for step in steps:
            if step.get('vo') in at: step['at'] = round(at[step['vo']], 3)
        known = [i for i, st in enumerate(steps) if 'at' in st]
        if known:   # steps without a time: spread them between the timed ones (and up to the scene end)
            end = max(s.get('min', 3.5), off + post) - post
            for a, b in zip(known, known[1:] + [len(steps)]):
                tb = steps[b]['at'] if b < len(steps) else end
                for k in range(a + 1, b): steps[k]['at'] = round(steps[a]['at'] + (tb - steps[a]['at']) * (k - a) / (b - a), 3)
    t += s['dur']
sb['total'] = round(t, 3)
Path('timing.json').write_text(json.dumps(sb, ensure_ascii=False, indent=1))
for s in sb['scenes']:
    extra = f'  clip {s["clip"]} needs ≥ {int(s["dur"] * s.get("fps", 15)) + 2} frames' if s.get('type') == 'shot' else ''
    print(f'{s["id"]:<12} {s["type"]:<8} {s["start"]:6.2f}s  {s["dur"]:5.2f}s{extra}')
print('total', sb['total'], 's')

Path('audio').mkdir(exist_ok=True)
cmd = ['ffmpeg', '-y', '-loglevel', 'error']
for f, _ in cues: cmd += ['-i', str(f)]
whoosh = Path('sfx/whoosh.wav')
cuts = [s['start'] for s in sb['scenes'][1:]] if whoosh.exists() else []
for _ in cuts: cmd += ['-i', str(whoosh)]
parts = [f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(st * 1000)}|{int(st * 1000)}[a{i}]' for i, (_, st) in enumerate(cues)]
n = len(cues)
parts += [f'[{n + j}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.35,adelay={int(max(0, c - .15) * 1000)}|{int(max(0, c - .15) * 1000)}[w{j}]' for j, c in enumerate(cuts)]
ins = ''.join(f'[a{i}]' for i in range(n)) + ''.join(f'[w{j}]' for j in range(len(cuts)))
fc = ';'.join(parts) + f';{ins}amix=inputs={n + len(cuts)}:normalize=0,apad,atrim=0:{sb["total"]},loudnorm=I=-16:TP=-1.5[out]'
subprocess.run(cmd + ['-filter_complex', fc, '-map', '[out]', '-ar', '48000', 'audio/mix.wav'], check=True)
print('audio/mix.wav')
```

## Step 4: footage of the real app (`tour.mjs`)

**Before you start**

- Run the app locally, or use a staging URL, with demo data.
- Each clip is one feature, filmed in real time (Playwright `recordVideo`) with a fake cursor that glides to each target.
- `login` steps run once and are not filmed.
- Hide cookie banners and dev overlays with an `eval` step.

**Clip length**

- Make `seconds` ≥ the scene length that `build.py` prints.
- If a clip has fewer frames than the scene needs, its last frame is held.

```js
// node tour.mjs tour.json  → clips/<id>/0000.jpg … (15 fps)
// tour.json: { "url": "http://localhost:5173", "viewport": "desktop" | "phone", "fps": 15,
//   "login": [steps…],
//   "clips": [ { "id": "dash", "seconds": 8, "skip": 0.6, "steps": [
//       { "goto": "/dashboard" }, { "wait": 800 }, { "move": "#revenue" }, { "click": "text=التقارير" },
//       { "type": ["input[name=q]", "أحمد"] }, { "scroll": 600 }, { "hover": ".row:nth-child(2)" }, { "eval": "…js…" } ] } ] }
import { chromium } from 'playwright';   // npm i playwright (or import from "$(npm root -g)/playwright/index.mjs")
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';

const tour = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const phone = tour.viewport === 'phone';
// recordVideo films CSS pixels (deviceScaleFactor is ignored), so the viewport is the video size
const size = phone ? { width: 540, height: 1170 } : { width: 1440, height: 810 };
const fps = tour.fps || 15;
const b = await chromium.launch();

const CURSOR = `(() => { if (document.getElementById('__cur')) return;
  const c = document.createElement('div'); c.id = '__cur';
  c.style.cssText = 'position:fixed;left:0;top:0;width:28px;height:28px;margin:-14px 0 0 -14px;border-radius:50%;background:rgba(255,197,77,.9);box-shadow:0 0 0 6px rgba(255,197,77,.35),0 6px 14px rgba(0,0,0,.35);z-index:2147483647;pointer-events:none;transition:transform .12s';
  document.documentElement.appendChild(c); window.__curXY = [innerWidth / 2, innerHeight / 2];
  c.style.left = innerWidth / 2 + 'px'; c.style.top = innerHeight / 2 + 'px'; })()`;

async function glide(p, sel) {
  const box = await p.locator(sel).first().boundingBox(); if (!box) return null;
  const to = [box.x + box.width / 2, box.y + box.height / 2];
  await p.evaluate(async ([x, y]) => {
    const c = document.getElementById('__cur'), [x0, y0] = window.__curXY, t0 = performance.now(), D = 650;
    await new Promise(res => { const f = now => { const k = Math.min(1, (now - t0) / D), e = 1 - Math.pow(1 - k, 3);
      c.style.left = x0 + (x - x0) * e + 'px'; c.style.top = y0 + (y - y0) * e + 'px'; k < 1 ? requestAnimationFrame(f) : res(); }; requestAnimationFrame(f); });
    window.__curXY = [x, y];
  }, to);
  return to;
}
const tap = p => p.evaluate(() => { const c = document.getElementById('__cur'); c.style.transform = 'scale(.7)'; setTimeout(() => (c.style.transform = ''), 160); });

async function run(p, steps) {
  for (const s of steps) {
    if (s.goto) { await p.goto(new URL(s.goto, tour.url).href, { waitUntil: 'networkidle' }); await p.evaluate(CURSOR); }
    if (s.wait) await p.waitForTimeout(s.wait);
    if (s.move) await glide(p, s.move);
    if (s.hover) { await glide(p, s.hover); await p.hover(s.hover); }
    if (s.click) { await glide(p, s.click); await tap(p); await p.click(s.click); await p.waitForTimeout(400); }
    if (s.type) { await glide(p, s.type[0]); await tap(p); await p.click(s.type[0]); await p.keyboard.type(s.type[1], { delay: 70 }); }
    if (s.scroll) { await p.mouse.wheel(0, s.scroll); await p.waitForTimeout(700); }
    if (s.eval) await p.evaluate(s.eval);
  }
}

const state = 'tour_state.json';
if (tour.login) {
  const c = await b.newContext({ viewport: size, isMobile: phone, hasTouch: phone });
  const p = await c.newPage(); await run(p, tour.login); await c.storageState({ path: state }); await c.close();
}
fs.mkdirSync('raw', { recursive: true });
for (const clip of tour.clips) {
  const ctx = await b.newContext({ viewport: size, isMobile: phone, hasTouch: phone,
    storageState: fs.existsSync(state) ? state : undefined, recordVideo: { dir: 'raw', size } });
  const p = await ctx.newPage();
  await p.goto(tour.url, { waitUntil: 'networkidle' }); await p.evaluate(CURSOR);
  const t0 = Date.now(); await run(p, clip.steps);
  const left = clip.seconds * 1000 - (Date.now() - t0); if (left > 0) await p.waitForTimeout(left);
  const v = p.video(); await ctx.close();
  const webm = await v.path();
  const dir = `clips/${clip.id}`; fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-ss', String(clip.skip ?? 0.6), '-i', webm, '-t', String(clip.seconds),
    '-vf', `fps=${fps}`, '-q:v', '2', '-start_number', '0', `${dir}/%04d.jpg`]);
  console.log(clip.id, fs.readdirSync(dir).length, 'frames');
}
await b.close();
```

**Other kinds of footage**

- **No running app?** Use one screenshot as a still clip: `clips/<id>/0000.jpg` with `frames: 1`. The stage adds a slow zoom.
- **WebGL / 3D apps:** add a capture mode to the app:
  1. Use `frameloop="never"` with `preserveDrawingBuffer: true`.
  2. Expose `window.__advance(n)`, which calls R3F `advance(t += 1/30)`. `t` is in seconds.
  3. Screenshot after each step. Real-time recording of WebGL in software rendering is choppy.

## Step 5: stage (`stage.html`, 1920×1080)

```html
<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<title>explainer stage (16:9)</title>
<link rel="stylesheet" href="remixicon.css">
<style>
@font-face { font-family: Taj; src: url(fonts/tajawal-arabic-500-normal.woff2); font-weight: 500; }
@font-face { font-family: Taj; src: url(fonts/tajawal-arabic-700-normal.woff2); font-weight: 700; }
@font-face { font-family: Taj; src: url(fonts/tajawal-arabic-800-normal.woff2); font-weight: 800; }
@font-face { font-family: Taj; src: url(fonts/inter-latin-700-normal.woff2); font-weight: 700; unicode-range: U+0000-00FF; }
:root { --bg: #F3EEE4; --card: #FBF8F2; --ink: #1A1714; --dim: #6B6358; --accent: #E2572B; --dark: #1A1714; --ok: #2F8F5B; --flow: #E2572B; --hl: #FFD84D;
  --clay: 0 26px 46px -18px rgba(70, 50, 25, .32), inset -12px -14px 22px rgba(120, 100, 70, .16), inset 12px 14px 22px rgba(255, 255, 255, .95); }
* { box-sizing: border-box; margin: 0; }
html, body { background: #000; overflow: hidden; }
#stage { position: relative; width: 1920px; height: 1080px; overflow: hidden; font-family: Taj, sans-serif; color: var(--ink); }
#bg { position: absolute; inset: 0; background-color: var(--bg); background-image: radial-gradient(rgba(26, 23, 20, .12) 2px, transparent 2.3px); background-size: 56px 56px; background-position: 28px 28px; }
#pattern { display: none; position: absolute; inset: 0; opacity: 0; background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 120 120'%3E%3Cg fill='none' stroke='%23a0622a' stroke-width='3'%3E%3Crect x='30' y='30' width='60' height='60'/%3E%3Crect x='30' y='30' width='60' height='60' transform='rotate(45 60 60)'/%3E%3C/g%3E%3C/svg%3E"); }
.layer { position: absolute; inset: 0; display: none; }
.ri { line-height: 1; }
.head { position: absolute; top: 56px; right: 90px; left: 90px; display: flex; align-items: center; gap: 22px; }
.head .ri { font-size: 64px; color: var(--accent); }
.head b { font-weight: 800; font-size: 64px; white-space: nowrap; }
.head small { font-weight: 700; font-size: 34px; color: var(--dim); margin-right: 18px; white-space: nowrap; }
.frame { position: absolute; overflow: hidden; background: #000; border-radius: 36px;
  box-shadow: 0 0 0 14px var(--card), 0 0 0 16px rgba(26, 23, 20, .10), 0 46px 76px -24px rgba(70, 50, 25, .38); }
.frame img { width: 100%; height: 100%; object-fit: cover; display: block; }
.frame.screen { left: 90px; top: 190px; width: 1280px; height: 720px; }
.frame.phone { left: 300px; top: 180px; width: 450px; height: 800px; border-radius: 48px; }
.side { position: absolute; right: 90px; top: 230px; width: 420px; display: flex; flex-direction: column; gap: 22px; }
.phone ~ .side { width: 860px; right: 160px; }
.pt { display: flex; gap: 16px; align-items: flex-start; background: var(--card); box-shadow: var(--clay); border-radius: 30px; padding: 22px 26px 26px; font-weight: 800; font-size: 32px; line-height: 1.45; }
.pt .ri { font-size: 40px; color: var(--ok); margin-top: 2px; }
.logo { position: absolute; left: 50%; top: 150px; width: 1700px; transform: translateX(-50%); display: flex; flex-direction: column; align-items: center; text-align: center; }
.logo img { width: 240px; height: 240px; border-radius: 60px; box-shadow: 0 34px 56px -20px rgba(26, 23, 20, .32); }
.logo h1 { font-weight: 800; font-size: 120px; line-height: 1.2; margin-top: 26px; white-space: nowrap; }
.logo p { font-weight: 700; font-size: 44px; color: var(--dim); margin-top: 6px; }
.tiles { position: absolute; left: 50%; top: 760px; width: 1800px; transform: translateX(-50%); display: flex; gap: 24px; justify-content: center; }
.tile { min-width: 190px; display: flex; flex-direction: column; align-items: center; gap: 10px; background: var(--card); box-shadow: var(--clay); border-radius: 34px; padding: 22px 22px 18px; font-weight: 800; font-size: 30px; white-space: nowrap; }
.tile .ri { font-size: 56px; color: var(--accent); }
.url { position: absolute; left: 50%; top: 950px; transform: translateX(-50%); direction: ltr; font-weight: 700; font-size: 36px; background: var(--dark); color: #fff; padding: 16px 38px 20px; border-radius: 999px; white-space: nowrap; }
.url .ri { color: var(--accent); margin-right: 14px; vertical-align: -5px; }
.grid { position: absolute; top: 230px; right: 90px; left: 90px; display: grid; grid-template-columns: 1fr 1fr; gap: 28px; }
.card { display: flex; gap: 22px; align-items: center; background: var(--card); box-shadow: var(--clay); border-radius: 36px; padding: 30px 34px 34px; }
.card .ri { font-size: 62px; color: var(--accent); flex: none; }
.card b { display: block; font-weight: 800; font-size: 42px; }
.card small { display: block; font-weight: 700; font-size: 29px; color: var(--dim); margin-top: 4px; line-height: 1.4; }
.dia { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }
.dia svg { position: absolute; inset: 0; overflow: visible; }
.dia path.e { fill: none; stroke: #CFC6B4; stroke-width: 5; stroke-linecap: round; }
.dia path.e.on { stroke: var(--flow); stroke-width: 7; }
.dia .elab { font: 700 26px Taj, sans-serif; fill: var(--dim); }
.dia .elab.on { fill: var(--flow); }
.dia circle.pk { fill: var(--flow); filter: drop-shadow(0 0 8px rgba(226, 87, 43, .55)); }
.node { position: absolute; transform: translate(-50%, -50%); display: flex; flex-direction: column; align-items: center; gap: 8px; background: var(--card); box-shadow: var(--clay); border-radius: 30px; padding: 20px 26px 22px; min-width: 210px; text-align: center; }
.node .ri { font-size: 58px; color: var(--dark); }
.node b { font-weight: 800; font-size: 32px; white-space: nowrap; }
.node small { font-weight: 700; font-size: 23px; color: var(--dim); white-space: nowrap; direction: ltr; }
.node.on { box-shadow: 0 0 0 6px var(--flow), var(--clay); }
.node.on .ri { color: var(--flow); }
.node.grp { background: rgba(255, 255, 255, .45); box-shadow: inset 0 0 0 3px rgba(26, 23, 20, .12); border-radius: 40px; padding: 14px 24px; }
.cap2 { position: absolute; left: 50%; bottom: 46px; transform: translateX(-50%); background: var(--dark); color: #fff; border-radius: 999px; padding: 14px 36px 18px; font-weight: 800; font-size: 34px; white-space: nowrap; }
.cap2 .n { display: inline-block; background: var(--flow); color: #fff; border-radius: 999px; min-width: 50px; text-align: center; margin-left: 14px; padding: 0 10px; }
.code { position: absolute; left: 90px; right: 90px; top: 200px; bottom: 90px; background: #1F1B17; color: #F3EEE4; border-radius: 30px; padding: 40px 50px; direction: ltr; text-align: left; font: 600 30px/1.6 ui-monospace, Menlo, Consolas, monospace; box-shadow: 0 36px 56px -24px rgba(26, 23, 20, .45); white-space: pre; overflow: hidden; }
.code span { display: block; margin: 0 -50px; padding: 0 50px; }
.code .hl { background: rgba(255, 216, 77, .18); box-shadow: inset 6px 0 0 var(--hl); }
.code .dim { opacity: .4; }
</style>
</head>
<body>
<div id="stage"><div id="bg"></div><div id="pattern"></div><div id="layers"></div></div>
<script>
const T = window.TIMING, B = T.brand || {};
for (const [k, v] of Object.entries({ accent: B.accent, dark: B.dark, flow: B.flow })) if (v) document.documentElement.style.setProperty('--' + k, v);
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = x => 1 - Math.pow(1 - clamp(x), 3);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const ri = n => n ? `<i class="ri ${n.startsWith('ri-') ? n : 'ri-' + n + '-line'}"></i>` : '';
const head = s => s.title ? `<div class="head a0">${ri(s.icon)}<b>${esc(s.title)}</b>${s.sub ? `<small>${esc(s.sub)}</small>` : ''}</div>` : '';
const L = document.getElementById('layers');

function edgePath(a, b, curve = 0) {   // node a → node b, trimmed to start/end near the box edges
  const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1, ux = dx / len, uy = dy / len;
  const ta = Math.min(150, len * .3), tb = Math.min(150, len * .3);
  const x1 = a.x + ux * ta * (Math.abs(ux) > .5 ? 1 : .55), y1 = a.y + uy * ta * (Math.abs(uy) > .5 ? .62 : .4);
  const x2 = b.x - ux * tb * (Math.abs(ux) > .5 ? 1 : .55), y2 = b.y - uy * tb * (Math.abs(uy) > .5 ? .62 : .4);
  const mx = (x1 + x2) / 2 - uy * curve, my = (y1 + y2) / 2 + ux * curve;
  return `M${x1},${y1} Q${mx},${my} ${x2},${y2}`;
}

for (const s of T.scenes) {
  const el = document.createElement('div'); el.className = 'layer'; el.id = 'S-' + s.id;
  if (s.type === 'title' || s.type === 'outro') el.innerHTML = `<div class="logo a0">${B.logo ? `<img src="${B.logo}">` : ''}<h1>${esc(s.title)}</h1><p>${esc(s.sub)}</p></div>
    <div class="tiles">${(s.tiles || []).map((t, i) => `<div class="tile a${i + 1}">${ri(t.icon)}${esc(t.text)}</div>`).join('')}</div>
    ${s.url ? `<div class="url a9">${ri('global')}${esc(s.url)}</div>` : ''}`;
  if (s.type === 'shot') el.innerHTML = `${head(s)}<div class="frame ${s.frame || 'screen'}"><img></div>
    <div class="side">${(s.points || []).map((p, i) => `<div class="pt a${i + 1}">${ri(p.icon || 'checkbox-circle')}<span>${esc(p.text)}</span></div>`).join('')}</div>`;
  if (s.type === 'bullets') el.innerHTML = `${head(s)}<div class="grid">${(s.items || []).map((t, i) => `<div class="card a${i + 1}">${ri(t.icon)}<div><b>${esc(t.text)}</b>${t.sub ? `<small>${esc(t.sub)}</small>` : ''}</div></div>`).join('')}</div>`;
  if (s.type === 'code') el.innerHTML = `${head(s)}<div class="code">${s.code.split('\n').map((ln, i) => `<span data-l="${i + 1}">${esc(ln) || ' '}</span>`).join('')}</div>`;
  if (s.type === 'diagram') {
    const N = Object.fromEntries(s.nodes.map(n => [n.id, n]));
    const edges = s.edges.map((e, i) => `<path class="e" id="${s.id}-e${i}" d="${edgePath(N[e.from], N[e.to], e.curve || 0)}"/>` +
      (e.label ? `<text class="elab" id="${s.id}-l${i}" text-anchor="middle" x="${(N[e.from].x + N[e.to].x) / 2 + (e.lx || 0)}" y="${(N[e.from].y + N[e.to].y) / 2 - 16 + (e.ly || 0)}">${esc(e.label)}</text>` : '')).join('');
    el.innerHTML = `${head(s)}<div class="dia"><svg viewBox="0 0 1920 1080">${edges}<circle class="pk" r="13" cx="-99" cy="-99"/></svg>
      ${s.nodes.map(n => `<div class="node ${n.group ? 'grp' : ''}" id="${s.id}-n-${n.id}" style="left:${n.x}px;top:${n.y}px">${ri(n.icon)}<b>${esc(n.label)}</b>${n.tech ? `<small>${esc(n.tech)}</small>` : ''}</div>`).join('')}
      </div><div class="cap2" style="opacity:0"></div>`;
  }
  L.append(el);
}

let lastSrc = '';
async function render(t) {
  const s = T.scenes.find(x => t >= x.start && t < x.start + x.dur) || T.scenes[T.scenes.length - 1];
  const lt = t - s.start, fade = clamp((s.dur - lt) / .3);
  for (const el of L.children) el.style.display = el.id === 'S-' + s.id ? 'block' : 'none';
  const el = document.getElementById('S-' + s.id);
  el.querySelectorAll('[class*=" a"], [class^="a"]').forEach(n => {   // staggered entrances .a0 .a1 … every 0.3 s, .a9 last
    const m = n.className.match(/\ba(\d)\b/); if (!m) return;
    const d = m[1] === '9' ? 2 : (+m[1]) * .3, k = ease((lt - d) / .5);
    const base = n.matches('.logo, .tiles, .url') ? 'translateX(-50%) ' : '';
    n.style.opacity = Math.min(k, fade); n.style.transform = `${base}translateY(${(1 - k) * 40}px)`;
  });
  if (s.type === 'shot') {
    const f = el.querySelector('.frame'), img = f.querySelector('img');
    const i = Math.min((s.frames || 1) - 1, Math.floor(lt * (s.fps || 15)));
    const src = `clips/${s.clip}/${String(i).padStart(4, '0')}.jpg`;
    if (src !== lastSrc) { img.src = src; lastSrc = src; await img.decode().catch(() => {}); }
    const k = ease(lt / .55); f.style.opacity = fade; f.style.transform = `scale(${(.94 + .06 * k) * (1 + .025 * lt / s.dur)})`;
  }
  if (s.type === 'code') {   // highlight: [{ at: seconds, lines: [from, to] }, …]
    const cur = [...(s.highlight || [])].reverse().find(h => lt >= h.at);
    el.querySelectorAll('.code span').forEach(sp => { const n = +sp.dataset.l, on = cur && n >= cur.lines[0] && n <= cur.lines[1];
      sp.className = on ? 'hl' : (cur ? 'dim' : ''); });
    const c = el.querySelector('.code'); const k = ease((lt - .2) / .5); c.style.opacity = Math.min(k, fade); c.style.transform = `translateY(${(1 - k) * 30}px)`;
  }
  if (s.type === 'diagram') {   // nodes pop in, edges draw, then the flow steps light up with a travelling packet
    s.nodes.forEach((n, i) => { const k = ease((lt - .3 - i * .22) / .45), d = document.getElementById(`${s.id}-n-${n.id}`);
      d.style.opacity = Math.min(k, fade); d.style.transform = `translate(-50%, -50%) scale(${.7 + .3 * k})`; d.classList.remove('on'); });
    const tEdges = .3 + s.nodes.length * .22 + .2;
    s.edges.forEach((e, i) => { const p = document.getElementById(`${s.id}-e${i}`), L2 = p.getTotalLength(), k = ease((lt - tEdges - i * .12) / .5);
      p.style.strokeDasharray = L2; p.style.strokeDashoffset = L2 * (1 - k); p.style.opacity = fade; p.classList.remove('on');
      const lb = document.getElementById(`${s.id}-l${i}`); if (lb) { lb.style.opacity = Math.min(k, fade); lb.classList.remove('on'); } });
    const flow = s.flow || [], t0 = tEdges + s.edges.length * .12 + .5, span = Math.max(.8, (s.dur - t0 - .6) / Math.max(1, flow.length));
    const pk = el.querySelector('circle.pk'), cap = el.querySelector('.cap2');
    pk.setAttribute('cx', -99); cap.style.opacity = 0;
    flow.forEach((f, i) => {
      const at = Math.max(f.at ?? (t0 + i * span), t0 + i * .5), next = Math.max(flow[i + 1]?.at ?? (at + span), t0 + (i + 1) * .5);   // never before the diagram is drawn
      if (lt < at || lt >= next) return;
      const k = clamp((lt - at) / Math.min(1.1, (next - at) * .7));
      const ei = s.edges.findIndex(e => e.from === f.from && e.to === f.to);
      document.getElementById(`${s.id}-n-${f.from}`).classList.add('on');
      if (k >= 1) document.getElementById(`${s.id}-n-${f.to}`).classList.add('on');
      if (ei >= 0) {
        const p = document.getElementById(`${s.id}-e${ei}`); p.classList.add('on');
        const lb = document.getElementById(`${s.id}-l${ei}`); if (lb) lb.classList.add('on');
        const pt = p.getPointAtLength(p.getTotalLength() * ease(k)); pk.setAttribute('cx', pt.x); pk.setAttribute('cy', pt.y);
      }
      if (f.text) { cap.innerHTML = `<span class="n">${i + 1}</span>${esc(f.text)}`; cap.style.opacity = Math.min(1, (lt - at) / .3) * fade; }
    });
  }
}
window.render = render;
</script>
</body>
</html>
```

**Fill in `frames` for every shot** after capturing:

```bash
python3 - <<'EOF'
import json, os
T = json.load(open('timing.json'))
for s in T['scenes']:
    if s.get('type') == 'shot': s['frames'] = len(os.listdir(f"clips/{s['clip']}"))
json.dump(T, open('timing.json', 'w'), ensure_ascii=False, indent=1)
EOF
```

**Flows that go backwards:** a flow step's `from` / `to` must match an edge in the same direction. For a reply that goes back, add a second edge in the other direction with `curve: 40`, so the two arrows don't overlap.

## Step 6: render + export (HyperFrames)

Render with **HyperFrames**, never Remotion and never a Playwright screenshot loop. `scripts/hf_wrap.py`
(copy it into `explainer/`) wraps `stage.html` into a HyperFrames project: it inlines `timing.json` as
`window.TIMING`, adds `audio/mix.wav` as the audio clip and drives `render(t)` from a GSAP clock.
Details and the composition rules: `references/hyperframes.md`.

```bash
W="--page stage.html --out hf --size 1920x1080 --duration $(python3 -c 'import json;print(json.load(open("timing.json"))["total"])') \
   --audio audio/mix.wav --data timing.json=TIMING --fn render --copy fonts img clips remixicon.css remixicon.woff2"
python3 hf_wrap.py $W --snapshot 3,12,25,40          # previews (Step 7): hf/snapshots/contact-sheet.jpg
python3 hf_wrap.py $W --render explainer.mp4         # the MP4, voice included; run it in the background
```

A 32 s 1080p explainer renders in about 2–3 minutes. Run long renders in the background and wait for the notification.

## Step 7: QA, then deliver

**Preview before the full render.** Run `hf_wrap.py … --snapshot` with the middle of every scene plus one moment per flow step, then Read `hf/snapshots/contact-sheet.jpg`. Look at every image.

Check:

- **Text:** nothing overflows or overlaps, especially node labels, edge labels and the step caption; the Arabic letters join correctly; icons aren't empty boxes.
- **Diagram:** every flow step lands on the right arrow, and the narration says the same thing at the same moment as the caption.
- **Footage:** no real personal data, no secrets, no loading spinners.
- **Audio:** no voice line is cut, and the final MP4 length matches the audio (`ffprobe`).

**Deliver**

- Send the MP4.
- Save it in the project's `explainer/` folder.
- Say in one line which part is weakest, and offer to fix it.