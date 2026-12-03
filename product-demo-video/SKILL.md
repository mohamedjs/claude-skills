---
name: product-demo-video
description: Make a 16:9 product explainer or demo video from the REAL running product (a web app or a desktop/Electron app), filmed clip by clip with Playwright and a fake cursor, with one Arabic (Egyptian) or English voice-over from ElevenLabs, Gemini or OpenRouter TTS, clay motion graphics (title, bullets, architecture diagrams, code) on the cream Notebook palette, rendered with HyperFrames, and a real before/after demo when the product changes audio or video. Use this whenever the user wants a promo, demo, explainer, launch, landing-page or "how it works" video of their own app, product, tool or feature — "اعمل فيديو للأبلكيشن", "موشن جرافيك يشرح البرودكت", "video with actual product", "record the app and make a video" — even if they don't say "explainer" or name a tool. Prefer it over system-explainer-video when there is a real app to film.
---

# Product demo video, filmed from the real product

One 1920×1080, 30 fps MP4 that explains a product with **real footage of it running**, plus a small web copy for a landing page. It builds on the `system-explainer-video` approach. The stage is an HTML page with a deterministic `render(t)`. **HyperFrames** renders it (`scripts/hf_wrap.py`, see `references/hyperframes.md`); never Remotion and never a Playwright screenshot loop. The narration is mixed with ffmpeg and goes in as the composition's audio clip. On top of that, this skill knows how to film desktop apps and how to stage a real before/after. It also handles TTS quotas and checks every take.

Read `references/pitfalls.md` before you start. Every row in it cost a re-take once. Colours come from `references/notebook-palette.md`.

## Owner's defaults (ask only if the project says otherwise)

- 16:9, one narrator in one voice for the whole video, Egyptian colloquial Arabic, English technical terms kept in English.
- Clay style on the **Notebook palette**: cream paper `#F3EEE4` with a faint dot grid, cards `#FBF8F2`, ink `#1A1714`, one accent `#E2572B`, highlighter `#FFD84D` (all in `stage.html`; a storyboard `brand` may only change the accent). Tajawal 500/700/800 (+ Inter 700 for Latin), Remix Icon — no emoji as icons, fonts local only.
- No music. Voice plus real product sound where it *is* the point (a before/after demo).
- 60–180 s, one idea per scene, 1–2 sentences per line.
- No "free" claims, no claims the product doesn't meet. Film demo or seed data only; never real customer data, secrets or tokens.

## Folder (in the project, e.g. `video/`)

```
video/
  package.json            (assets/package.json: playwright for filming only, remixicon, @fontsource/tajawal, @fontsource/inter)
  stage.html tts.py build.py hf_wrap.py transcribe.py tour.mjs cdp.js make.sh   ← copy from scripts/
  storyboard.json lines.json tour.json                                                    ← you write these
  fonts/ remixicon.css remixicon.woff2 img/logo.png
  demo/   (input for a before/after demo)   clips/ vo/ audio/ hf/   (generated, git-ignored; hf/ is the HyperFrames project)
```

Setup, in that folder:

```bash
cp ~/.claude/skills/product-demo-video/scripts/* . && cp ~/.claude/skills/product-demo-video/assets/package.json .
npm install   # match playwright to a Chromium already in ~/.cache/ms-playwright if offline
mkdir -p fonts img && cp node_modules/@fontsource/tajawal/files/tajawal-arabic-{500,700,800}-normal.woff2 node_modules/@fontsource/inter/files/inter-latin-700-normal.woff2 fonts/
cp node_modules/remixicon/fonts/remixicon.{css,woff2} .   # then keep only the woff2 src in the @font-face
```

Git-ignore `node_modules/ hf/ clips/ raw/ vo/ audio/ *.mp4 timing.json tour_state.json`. HyperFrames itself runs through `npx -y hyperframes@0.9.56` (Node 22+, ffmpeg, Chrome; check with `npx -y hyperframes@0.9.56 doctor`).

## Step 1 — Understand the product, then plan the story

Read the README, the UI code and the run scripts, then run the app yourself. Find:

- what problem it solves and how to show that in five seconds
- the 4–6 screens that matter
- how it installs per OS
- its architecture, which becomes the diagram scenes
- how to run it **isolated**: a test port, its own settings folder, and a test flag so filming doesn't touch the user's real data, login items or system defaults

Ask the owner only for what the code can't tell you: the audience, the call to action or link, and which voice.

Typical order: title → problem (bullets) → **before/after demo (shot)** → install (bullets) → 3–6 feature shots → architecture (1–2 diagrams) → code layout or a key snippet → outro with the URL. See `assets/storyboard.example.json` for a full one. The scene fields are below.

Scene types:

- `title` / `outro`: `title`, `sub`, `tiles`, `url`.
- `bullets`: `items[{icon,text,sub}]`.
- `shot`: `clip`, `fps`, `frame: screen|phone`, `points`, `marks`. Marks are timed badges on the footage, such as "before" and "after": `[{vo, text, icon, color}]`.
- `diagram`: `nodes[{id,label,icon,tech,x,y}]`, `edges[{from,to,label,curve,lx,ly}]`, `flow[{from,to,text,vo}]`. Use the RTL layout: the user on the right, data on the left. Keep nodes 380–480 px apart and within x 150–1770, y 250–900.
- `code`: `code` and `highlight[{lines,vo}]`.

`vo` is one line id or a list of ids. Timing comes from the voice: `pre` 0.4 s, a 0.25 s gap between lines, `post` 0.7 s (1.5 s on the outro), and `min` 3.5 s.

## Step 2 — Narration

Write `lines.json` (`[{id, text, style}]`). Add "natural brisk conversational pace, no long pauses" to every style.

**Read `references/voice-over.md` first.** It covers emotion tags in `lines.json`, the auto
fallback (ElevenLabs → OpenRouter → Gemini API → manual browser script), the Gemini end-glitch
cleaning that runs on every take, and `--clean-only` for takes made by hand.

| Provider | Run | Free-tier reality |
|---|---|---|
| ElevenLabs | `--provider elevenlabs --voice <id>` (model `eleven_multilingual_v2`) | 10 000 chars/month. **Library voices (all the Egyptian ones) are blocked for free accounts** → use a premade voice; `Daniel` `onwK4e9ZLuTAKqWW03F9` reads Egyptian Arabic clearly |
| Gemini | `--provider gemini` (voice Mako, `gemini-3.8-flash-tts`) | **10 requests/day**; ends takes with a glitch / non-speech → always cleaned |
| OpenRouter | `--provider openrouter` | needs credits |
| Manual | `--manual`, or automatic when all are out | writes `vo/MANUAL_TTS.md` for Gemini TTS in the browser |

Check the quota first. For ElevenLabs that's `GET /v1/user/subscription`. For Gemini it's one tiny request, where a 429 names the quota. Then:

1. Test one line: `python3 tts.py lines.json vo/ --only n1` (auto provider).
2. Check it: `python3 transcribe.py lines.json vo/ n1`. It transcribes with Gemini and prints the take next to the script.
3. Generate the rest. With a request cap, give a diagram or code scene **one** grouped line and let its steps spread over it.
4. Transcribe every take. Re-take any whose words drift or whose length is way off. To re-take, delete the WAV and run `--only`.

Use one provider for the whole video. If you have to switch, regenerate every line into a fresh `vo/`.

When the user pastes a key in chat, put it in the environment of that one command (`ELEVENLABS_API_KEY='…' python3 tts.py …`). Never write it to a file or print it.

## Step 3 — A real before/after (when the product changes sound or picture)

A demo is only convincing if the product actually processed it. For audio (on Linux with PipeWire or PulseAudio):

1. Make the input. Have TTS say one natural sentence, then mix it with noise in ffmpeg (fan: brown noise low-passed; hiss: pink noise high-passed; hum at 100 Hz; keyboard: short decaying bursts). Put the speech about **15 dB above the noise**, then `alimiter`.
2. Create a virtual mic: `scripts/demo-mic.sh up`. It sets up a null sink `demo_spk` and a remapped source `demo_mic`. Then loop the file into it with `play`.
3. Point the product at `demo_mic`, in a throwaway settings dir. Record the product's input and output at the same time with `parec`, then cut the same span from both with `scripts/cut_demo.py ref.wav before.full.wav after.full.wav vo/demo_before.wav vo/demo_after.wav`. It prints levels. If the noise-only part barely drops, fix the mix and record again.
4. Put `demo_before` / `demo_after` in the demo scene's `vo` list between narration lines, and add `marks` on those ids.
5. Film the same setup with the UI showing A (before), then switching to B (after) at the moment the "after" audio starts. Film this clip **after** the narration exists, using the `vo_at` that `build.py` prints.
6. Run `demo-mic.sh down`. Check the system default device is what it was.

For video or image products, apply the same idea: feed a known input and film both sides.

`assets/record-demo.example.sh` is a complete example of steps 2–3 for a mic app.

## Step 4 — Film the product (`tour.mjs`)

`tour.json` has either `"url"` (a web app, filmed in Chromium) or `"electron": {cwd, args, env}` (a desktop app, filmed with Playwright's `_electron`). Each clip has:

- `seconds`, ≥ the scene length that `build.py` prints
- `steps`, which are filmed: `move` / `click` / `hover` / `type` / `scroll` / `wait` / `eval`
- optional `setup` steps that run before filming starts (open a tab, start something, pick devices)
- optional `before` / `after` shell commands, for demo devices
- an optional per-clip `env` for a mode, e.g. showing another OS's screen if the app supports an override

Run it with `node tour.mjs tour.json [clip …]`. Re-film single clips by name. Look at two or three frames of each clip (`clips/<id>/NNNN.jpg`). Check that the right thing is visible and that there are no spinners, empty states or warnings the product shouldn't show. A shot that shows a warning about the product's own output is worse than no shot.

For still images, such as landing-page screenshots, use `cdp.js` against an app started with `--remote-debugging-port`. `Page.captureScreenshot` gives clean, window-chrome-free PNGs.

## Step 5 — Timing, preview, render

```bash
python3 build.py storyboard.json vo/        # timing.json + audio/mix.wav; prints each scene's length and frames needed
# fill shot frame counts into timing.json (make.sh does it)
W="--page stage.html --out hf --size 1920x1080 --duration $(python3 -c 'import json;print(json.load(open("timing.json"))["total"])') \
   --audio audio/mix.wav --data timing.json=TIMING --fn render --copy fonts img clips remixicon.css remixicon.woff2"
python3 hf_wrap.py $W --snapshot 2,8,15,30        # hf/snapshots/*.png + contact-sheet.jpg: LOOK at them (a still per scene middle and per diagram step)
python3 hf_wrap.py $W --render explainer.mp4      # HyperFrames render — run it in the background
```

In the preview, check:

- Mixed RTL/LTR text: no Latin punctuation at the start or end of an Arabic line.
- Labels hidden under nodes.
- Captions that match what the voice says at that moment.
- Icons rendering as empty boxes.

Fix the storyboard, then preview again. Previewing is cheap and a full render is not.

`make.sh` runs the whole chain: narration → transcripts → build → HyperFrames snapshots → HyperFrames render → mp4. With `WEB_OUT=…` it also makes a 1280p copy and a poster for a landing page.

## Step 6 — QA and deliver

- `ffprobe` the MP4: its length should match `timing.json`'s `total`, and no voice line should be cut.
- Scrub a few frames from each scene in the final file.
- Put the web copy next to the landing page and show it there only if the file exists. A 404 should hide the section.
- Send the MP4 to the user. Say in one line which part is weakest, and offer to fix it.
- Commit the video sources (storyboard, lines, tour, scripts, demo input), not the generated media.
