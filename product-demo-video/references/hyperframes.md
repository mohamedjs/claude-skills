# Rendering with HyperFrames (replaces the Playwright frame loop and Remotion)

All of these video skills render with **HyperFrames** (`hyperframes@0.9.56`, Apache-2.0,
github.com/heygen-com/hyperframes). Never Remotion, never a hand-rolled Playwright screenshot loop.
(Playwright is still fine for *filming* a product in `tour.mjs`.)

Needs Node 22+, ffmpeg and Chrome: `npx -y hyperframes@0.9.56 doctor` (whisper/Kokoro/MusicGen
checks failing is fine, we don't use them).

## Two ways to use it

### A. Keep the skill's own stage: `scripts/hf_wrap.py` (default)
Every skill already has a deterministic page with `render(t)` (explainers) or `seek(t)` (reels).
`hf_wrap.py` copies it into a HyperFrames project, inlines its data, puts the page inside the root
composition, adds the voice track as an `<audio>` clip, and adds a GSAP "clock" whose
function-based property calls your function on every frame HyperFrames seeks. Async image decodes
inside `render(t)` are awaited (tested: frame N of a jpg sequence lands on the right time).

```bash
python3 hf_wrap.py --page stage.html --out hf --size 1920x1080 --duration "$(jq .total timing.json)" \
  --audio audio/mix.wav --data timing.json=TIMING --fn render \
  --copy fonts img clips remixicon.css remixicon.woff2 \
  --snapshot 3,12,40        # PNGs in hf/snapshots/ + contact-sheet.jpg: LOOK at them
python3 hf_wrap.py … --render explainer.mp4 --quality high
```

### B. Write a native composition (new or custom videos)
When the video is mostly real footage (talking head, screen recordings), write `index.html`
directly: `<video class="clip">` per cut with `data-media-start`, cards animated with GSAP. The
story-reel-notebook skill is the reference (`scripts/build.py` writes `story/index.html` from
`scripts/template.html`).

## The contract (lint enforces it)

- Root: `<div id="root" data-composition-id="main" data-start="0" data-duration="T" data-width data-height>`.
- Timed elements: `class="clip"` + `data-start` + `data-duration` (seconds).
- Every `<video>` and `<audio>` with `data-start` needs a unique **`id`**, or it renders frozen / silent.
- A timed `<video>` must not sit inside another timed element: time the video, leave its wrapper untimed.
- Media: `data-media-start` = trim point in the file; footage is `muted`; voice = one `<audio data-has-audio="true">`;
  sound effects = more `<audio>` clips with `data-volume`.
- One paused GSAP timeline registered as `window.__timelines["main"]`; tweens with explicit positions.
  Animate transforms (`x`, `y`, `scale`, `rotation`, `opacity`), not `top`/`left` (lint flags them).
- Deterministic only: no `Date.now()`, no `Math.random()` (seeded noise is fine), no network data.
- Fonts live in the project (`fonts/*.woff2`); paths are relative to the project folder.

## Commands (run in the project folder)

```bash
npx -y hyperframes@0.9.56 lint                       # must be 0 errors
npx -y hyperframes@0.9.56 snapshot --at 1,5,12 --no-end -o snaps   # stills + contact sheet
npx -y hyperframes@0.9.56 render --quality high --output out.mp4   # 30 fps, size from the root
```

Run long renders in the background. A 43 s 1080×1920 reel took about 3 minutes here.

## Delivery checks

`ffprobe` the MP4: duration = timeline total, one video + one audio stream, `volumedetect` not silent.
Over 30 MB, make a phone copy (`-crf 22 -preset slow -c:a copy`) for SendUserFile and keep the full one.
