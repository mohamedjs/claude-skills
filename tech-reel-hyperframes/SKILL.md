---
name: "tech-reel-hyperframes"
description: "Turn a raw vertical talking-head tech video into an edited reel rendered with HyperFrames (this skill used to use Remotion; Remotion is retired): ffmpeg cuts, keyword captions, motion graphics with springs and scene transitions, text actions, sound effects, head pop-out card, on the cream Notebook palette."
---

# Tech reel maker, HyperFrames edition (formerly Remotion)

Same look and rhythm as `tech-reel-classic` ("DB Internals"-style tech reels). The frame engine is
**HyperFrames**: a deterministic page (`scripts/engine.js` + `scripts/style.css`) that HyperFrames seeks
frame by frame through `scripts/hf_wrap.py`, with the voice and every sound effect as native audio
clips. **Never use Remotion** (no React, no `@remotion/*`). ffmpeg still does everything around it:
probing, the mezzanine, loudness, cutting, the cutout input, splitting for delivery.

What this edition adds over `tech-reel-classic`:
- spring entrances (`pop`, `drop`) and colour blends (`good`, `bad`, `glow`…) computed per frame;
- scene transitions per visual (`data-enter="fade|slide|wipe|flip"`);
- text actions: type, strike → replace, highlighter mark, stamp, pulse, counters;
- subtle sound effects on mode jumps, visual entries and ✓/✗ moments.

Colours: the **Notebook palette** (`references/notebook-palette.md`): cream paper `#F3EEE4` with a faint
dot grid, ink `#1A1714`, accent `#E2572B`, highlighter `#FFD84D`, good `#2F8F5B`, bad `#D2452F`, warm
terminal `#1F1B17`. The layout, fonts and rhythm below stay exactly as they were.
HyperFrames rules and commands: `references/hyperframes.md`.

Input: a vertical selfie video (1080x1920 or similar), the user explaining a tech concept in Egyptian Arabic with English terms.
Target length: 50 s or less unless he says otherwise. Output: a 1080x1920 30 fps H.264 reel saved to `~/videos/reels/<series>/<topic>_reel.mp4`. Never `~/Downloads`. No background music, ever; only transition SFX.

## Standing preferences (follow his message over these)
- His audio is good: **no RNNoise**. Still run loudnorm.
- **Don't compress** to fit a size. If the file is over 30 MB, split it for chat delivery and join it back on his computer.
- Cut bad silences and bad talk carefully: stumbles, restarts, repeated sentences, meta-talk, rambling tails.
- Reply in Egyptian Arabic when he writes Arabic.

## First frame = the hook (non-negotiable for tech reels)
People decide in the first second. If the reel opens on his face and the text arrives later, they are gone.
- **Frame 0 already shows the hook card**: a `❓ سؤال انترفيو` badge plus the hook's on-screen line with the wrong or surprising number (e.g. `1000 +200 −300 = 700 ⁉️`). No fade-in, no pop, no spring entrance, no intro logo, no black or empty frame before it. Render it at rest from frame 0. Only later elements animate in.
- Take the card text from the script's 📱 line (the script you wrote for the reel). With no script, build it from his first sentence and confirm the wording with him before rendering.
- Cut every lead-in (breath, silence, "السلام عليكم", "النهارده هنتكلم عن") so his first hook word is spoken within 0.0-0.2 s. Speak-fast energy: no pause between the hook sentences.
- Keep the card on screen for the whole hook line (about 3 s). When the concept line starts, swap it for the concept keyword.
- Layout: `full` mode, card in the upper-middle above his head line, big and high-contrast, never covered by the head. The badge and the number both stay readable at phone size.
- Frame 0 doubles as the cover. Check it: render a still of frame 0 and Read it before the full render. If the badge or number is missing, or anything is mid-animation, fix it first.
- Applies to every tech/backend reel. Skip it only when he says so, or for the "الشغل الحقيقي مع AI" reels.

## 0. Get the file onto this workspace
- When the computer is linked, make a mezzanine on his machine first; staging a 160 MB original times out:
  `ffmpeg -i SRC -vf "scale=900:1600,fps=30" -c:v libx264 -crf 18 -preset fast -an -f segment -segment_time 40 -force_key_frames "expr:gte(t,n_forced*40)" -reset_timestamps 1 mez_%d.mp4`
  `ffmpeg -i SRC -vn -c:a copy audio_orig.m4a`
  Stage each segment (keep each under ~27 MB).
- Frames: extract per segment with `-start_number i*1200+1` so the numbering is global:
  `ffmpeg -i mez_i.mp4 -q:v 3 -start_number $((i*1200+1)) frames/%05d.jpg`. Frame n is source time (n-1)/30.
- Audio: `ffmpeg -i audio_orig.m4a -af loudnorm=I=-15:TP=-1.5:LRA=11 -ar 48000 norm.m4a`, plus a 16 kHz mono wav for ASR.

## 1. Transcribe (timing and structure only)
- `pip install --break-system-packages sherpa-onnx soundfile`. HuggingFace and Google storage are blocked; GitHub releases work:
  - `https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-turbo.tar.bz2`
  - `https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/silero_vad.onnx`
- Run Silero VAD (min_silence 0.2-0.35 s, max_speech 6), then `OfflineRecognizer.from_whisper(..., language="ar")` per segment. Also re-decode merged ~10 s groups to read the meaning.
- Egyptian ASR is rough. Captions are keywords, never verbatim.

### Generated voice-over (no recording, a missing line, or a narrated reel)
Use `scripts/tts.py`, and read `references/voice-over.md` first.
- Write the script with emotion tags (`[laughs]`, `[sighs]`, `[whispers]`) that fit each line.
- Auto fallback order: ElevenLabs → OpenRouter → Gemini API.
- **The Gemini end glitch is cut from every take.** Never use a raw Gemini take.
- When every quota is out, it writes `vo/MANUAL_TTS.md` for Gemini TTS in the browser. Send that file to the user, then run `--clean-only` on the takes they download.
- Put the cleaned `vo/*.wav` on the timeline in place of `audio_cut.m4a`. One voice per reel, and no music.

## 2. Decide the cuts
- KEEP is a list of `[start,end]` intervals in source seconds, built from the VAD segments, minus the bad takes.
  - For each repeated sentence, keep the cleanest take.
  - Shorten pauses over 0.42 s to 0.42 s (pad 0.21 s on each side).
- Verify every join by re-decoding a window across it. A word must not be clipped and a stumble must not survive.
- Cut the audio with atrim/concat over KEEP, with a 15 ms fade in and 25 ms fade out per piece, giving `audio_cut.m4a`.
- When he asks to remove an OUTPUT time (for example "remove 0:42-0:43"):
  1. map it back with Minv;
  2. check that moment with energy and ASR before removing it;
  3. subtract it from KEEP and re-render.
- Numbers on screen must equal what he SAYS. If he slips in the math, keep the visual correct and neutral, and tell him.

## 3. Head cutout (MediaPipe selfie)
- **Required, never skip.** Without the cutouts he sits inside the card and the reel loses its look: his head must pop out over the card edge onto the cream paper. Set `MEDIAPIPE_DIR` to a folder holding the model `$MEDIAPIPE_DIR/selfie_segmentation.tflite`, runtime venv `$MEDIAPIPE_DIR/venv` (ai-edge-litert). Run:
  `$MEDIAPIPE_DIR/venv/bin/python scripts/cut.py $MEDIAPIPE_DIR/selfie_segmentation.tflite WORK/frames WORK/cuts --rows 640 --keep WORK/keep.json`
  It prints `split` values for reel.json. Then put the head top about 100-180 px above the card top (`it + headTop*1.2 ≈ ct - 150`) and check a split-mode still: hair over the paper, never over the keyword.
  If the model or venv is missing, rebuild it with the steps below.
- Get the model from the old wheel, since new mediapipe has no solutions:
  `pip download --no-deps mediapipe==0.10.14 --python-version 3.12 --platform manylinux_2_17_x86_64 --only-binary=:all: -d whl`
  Then unzip `mediapipe/modules/selfie_segmentation/selfie_segmentation.tflite` and run `pip install --break-system-packages ai-edge-litert`.
- seg.py:
```python
import numpy as np
from PIL import Image
from ai_edge_litert.interpreter import Interpreter
it=Interpreter(model_path='selfie_segmentation.tflite'); it.allocate_tensors()
inp=it.get_input_details()[0]; out=it.get_output_details()[0]; H,W=inp['shape'][1],inp['shape'][2]
def mask(img):
    x=np.asarray(img.convert('RGB').resize((W,H),Image.BILINEAR),dtype=np.float32)/255.0
    it.set_tensor(inp['index'],x[None]); it.invoke(); return it.get_tensor(out['index'])[0,:,:,0]
```
- For every source frame inside KEEP:
  1. get the mask;
  2. smooth it with `m=0.55*m+0.45*prev`, then `smoothstep(clip((m-0.35)/0.4))`;
  3. resize it to 900x1600 and apply GaussianBlur(1.5);
  4. save only the **top 640 rows** as RGBA WebP q85 to `cuts/%05d.webp`, named by the source frame number.
- Find the head top in split mode (the first row where the mask is solid). Set `split.it = 900 - headTop*1.2` and `split.ct = 1000`, so the hair pops above the card edge and never covers the keyword at y≈628.

## 4. HyperFrames project (set up once per reel)
Work folder (in the scratchpad or `~/videos/tools/<topic>/`):
```
WORK/
  reel.json  visuals.html  reel.css(optional)      ← you write these (§5)
  frames/%05d.jpg  cuts/%05d.webp  audio_cut.m4a     ← from §0–§3 (SOURCE frame numbering)
  fonts/  sfx/                                       ← below
```
- Engine files live in the skill: `scripts/engine.js`, `scripts/marks.js`, `scripts/style.css`, `scripts/hf_wrap.py`, `scripts/hf_build.py`. `hf_build.py` copies them into WORK every run, so edit them in the skill, not in WORK.
- HyperFrames runs through `npx -y hyperframes@0.9.56` (Node 22+, ffmpeg, Chrome: check with `npx -y hyperframes@0.9.56 doctor`).
- **Fonts** (local only): `npm pack @fontsource/inter @fontsource/cairo @fontsource/instrument-serif @fontsource/aref-ruqaa @fontsource/jetbrains-mono` and copy into `WORK/fonts/`:
  - inter-latin-800/900-normal
  - cairo-arabic-400/700/800-normal
  - instrument-serif-latin-400-italic
  - aref-ruqaa-arabic-700-normal
  - jetbrains-mono-latin-400/600-normal
- **Sound effects** in `WORK/sfx/*.wav` (48 kHz stereo):
  - Kenney "Interface Sounds" (CC0), through the soundcn repo:
    `git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/kapishdima/soundcn.git`, then
    `git show HEAD:assets/kenney_interface-sounds/<name>.ogg > x.ogg` for click_002, confirmation_001, confirmation_002, error_004, maximize_006, minimize_006, switch_002, drop_002, glass_002, select_003, pluck_001.
    Convert each with `ffmpeg -i x.ogg -ar 48000 -ac 2 name.wav`.
  - Synthesize the two the build adds automatically:
    `ffmpeg -f lavfi -i "anoisesrc=d=0.55:c=pink:a=0.6" -af "highpass=f=300,lowpass=f=5000,afade=t=in:d=0.3:curve=exp,afade=t=out:st=0.3:d=0.25,volume=1.6" -ar 48000 -ac 2 whoosh.wav`
    `ffmpeg -f lavfi -i "sine=f=880:d=0.09" -f lavfi -i "sine=f=1320:d=0.09" -filter_complex "[0][1]amix=2,afade=t=out:st=0.02:d=0.07,volume=0.8" -ar 48000 -ac 2 pop.wav`
- `python3 ~/.claude/skills/tech-reel-hyperframes/scripts/hf_build.py WORK [--snapshot t1,t2,… [--src]] [--render out.mp4]` writes `WORK/reel.html` (tag, visuals, card, cutout, caption, progress bar, `window.REEL`), computes every sound effect in OUTPUT time, and hands it all to `hf_wrap.py`, which builds `WORK/hf/` (the HyperFrames project) and lints, snapshots or renders it.

## 5. Author the reel (per video)
Write three files in WORK. Every time in them is in **SOURCE seconds**; the engine maps them through M(t), so the animations stay right across cuts.

**reel.json**
```json
{"tag":"DB Internals · Topic",
 "keep":[[2.83,7.48],[7.48,16.66]],
 "split":{"it":520,"ct":1000},
 "modes":[[0,"full"],[7.5,"split"],[16.9,"full"],[56.2,"off"]],
 "caps":[[4.0,"Hash Index",2.6],[8.2,"قوة الـ Hash",1.8]],
 "sfx":[[15.0,"confirmation_001",0.15],[122.0,"error_004",0.2]],
 "autoSfx":true}
```
- `caps`: 1-3 words each, 1-2.6 s, on the beat they are said. Arabic is detected automatically and switches the font.
- `autoSfx` adds three sounds by itself:
  - a whoosh at 0.22 on every jump to `off`;
  - a whoosh at 0.10 on every jump to `full`;
  - a pop at 0.08 on every visual entry.
- `sfx`: add manual ones only for real ✓/✗ moments (`confirmation_001` for good, `error_004` for bad), at 0.15-0.2 volume.
- Keep every effect well under the voice, and never more than one every ~2 s. Set `autoSfx:false` if he says the sounds are too much.

**reel.css** (optional): per-reel CSS (tables, slots, grids).

**visuals.html**: one `<div class="vis">` per scene, `data-s` / `data-e` in source seconds, optional `data-enter`:
```html
<div class="vis" data-s="7.5" data-e="16.9">
  <div class="col">
    <div class="box a" data-at="10.4" data-anim="pop">users · <span class="count" data-from="0" data-to="1000000" data-t0="10.6" data-t1="11.8"></span> rows</div>
    <div class="term a" data-at="12.8" data-anim="up"><div class="dots"><i></i><i></i><i></i></div><span class="k">WHERE</span> id = <span class="n">1000000</span></div>
    <span class="chip a" data-at="15.0" data-good="15.3">1 step ✓</span>
  </div>
</div>
<div class="vis" data-s="26.3" data-e="39.8" data-enter="slide">
  <div class="row"><div class="box a" data-at="30.6" data-anim="left">value</div><span class="arw a" data-at="31.4" data-anim="fade">→</span><div class="box a" data-at="35" data-anim="right">number</div></div>
</div>
```
**Building blocks** (classes):

| Class | What it is |
|---|---|
| any element with `data-at` | enters at that time; `data-anim` sets the style |
| `chip` | Pill label. |
| `box` | White bordered box. |
| `card` | White card. |
| `term` | Dark warm code card (`#1F1B17`) with an orange border; add `<div class="dots"><i></i><i></i><i></i></div>`. |
| `k` / `n` / `c` | Keyword (amber), number (yellow) and comment colouring inside `term`. |
| `count` | `data-from data-to data-t0 data-t1`: counts up between t0 and t1. |
| `arw` | Arrow glyph in the accent colour (give it `data-at` + `data-anim="fade"`). |
| `row` / `col` | Flex layouts. |

**Entry styles (`data-anim`):** `pop` (spring, default), `up`, `fade`, `left`, `right`, `drop` (spring), `draw`, `drawr`, `growx`.

**Effects at a time:** `data-good`, `data-bad`, `data-hl`, `data-dim`, `data-glow`, `data-take`, `data-skip`, `data-shake`. Colours blend from white / line / ink (a `term` starts from its dark colours). Override the start colours with `data-bg`, `data-border`, `data-color`.

**Marker strokes** (`scripts/marks.js`, loaded by `hf_build.py`): `data-mark="circle|underline|box|cross|tick|arrow-r|arrow-l|arrow-d" data-mark-at="T"` on any element inside a `.vis`. A hand-drawn orange stroke draws on in ~0.5 s around / under / across it (re-measured every frame, so it fits text that is still counting or typing) and stays while the visual shows. Use one on the thing he is pointing at in most visuals; never more than two at once.

**Text actions (the text must DO something, not just appear):**

| Script tag | Markup | Use it for |
|---|---|---|
| `[type]` | `<span class="type" data-t0 data-t1>text</span>` | code, a command or a prompt being typed |
| `[strike→X]` | `<span class="strike" data-at data-to="X">wrong</span>` | a wrong number, price or belief crossed out and replaced |
| `[mark]` | `<span class="mark" data-at>phrase</span>` | the one phrase of the line that matters |
| `[stamp]` | `<span class="stamp" data-at data-rot="-8">❌ غلط</span>` (`class="stamp ok"` for green) | a verdict: ❌ / ✅ / FREE / PAUSED |
| `[pulse]` | `<span class="pulse" data-at data-n="2">700</span>` | drawing the eye to text that is already on screen (frame-0 hook number) |
| `[count]` | `<span class="count" data-from data-to data-t0 data-t1></span>` | a bill, a size or a row count running up |
| `[shake]` | `data-shake="t"` on any element | an error, a crash, a rejected request |

- The 📱 lines of the scripts carry these tags. Build each tagged line with its markup, timed to the word he says it on.
- At least one text action every 4-6 s, and never two on the same beat. Plain `pop` entries do not count as an action.
- The hook card is still at rest on frame 0 ("First frame = the hook"). Its first action is a `[pulse]` or `[strike→]` on the number at 0.4-0.8 s, never an entrance: put the hook card in a `.vis` with `data-s` = the first KEEP start, `data-full` (keeps it visible above his face in `full` mode) and `data-enter="none"` (at rest, no fade-in), and no `data-at` on the card itself. Counters take `data-group="off"` to drop the thousands comma (`1100`, not `1,100`).
- Each action gets one sound at most (`confirmation_001` / `error_004` for stamp and strike, nothing for mark and pulse).

**Layout and styling:**
- The `.vis > *` rule zooms visuals by 1.35, so keep inner widths around 700 px. Nothing may end up wider than 1080 px.
- Visual area: in split mode the visual sits in the top 630 px, and it may overflow below 630 (the card hides it). In off mode it scales 1.32 and moves down 430 px.
- Two chips that replace each other in the same spot: stack them in a CSS grid with `grid-area: 1/1`, with the later one at `z-index: 2`, and `data-dim` the first.

**`data-enter` (scene transition, 10 frames):**
- `fade` is the default; `slide`, `wipe` and `flip` are also available.
- Visuals have no background, so never use push or zoom transitions: two transparent scenes overlap and look broken.

## 6. Layout rhythm (the heart of the style)
There are three modes, eased over 0.42 s:
- **`full`:** he fills the screen, with one huge white word over him at y=1230. English uses Instrument Serif italic; Arabic uses Aref Ruqaa.
- **`split`:** the visual is on top, a bold keyword at y=628, and he is in a rounded card below with his head popping over the card edge.
- **`off`:** he slides out and the main code or diagram fills the screen, with the keyword at y=1640.

When to use each:
- Open in `full` on the hook, with the hook card already on screen at frame 0 (see "First frame = the hook").
- For each new idea, go `full` for 2-4 s on its name, then `split` with its visual.
- Use `off` for the single most important code or diagram.
- Close in `full` on the takeaway.
- Switch every 4-10 s; never hold one mode for more than ~15 s.

Visual vocabulary:
- dark terminal cards for code;
- white cards and tables in mono;
- pill chips for labels;
- cells that turn red (skip) or green (take);
- counters that count up;
- ✓/✗ comparison chips.

## 7. Check, then render
- Contact sheet: `python3 …/hf_build.py WORK --snapshot 2,10.2,30,61.5,88,120 --src` (source seconds), then Read `WORK/hf/snapshots/contact-sheet.jpg`. Check that:
  - the head never covers the keyword;
  - nothing is clipped or wider than the frame;
  - Arabic and English bidi read right;
  - transitions look clean mid-way (also check 3-6 frames after a visual's `s`);
  - numbers match the speech.
- Frame 0 is the cover: include `0` in the snapshot list and Read it before the full render.
- Full render: `python3 …/hf_build.py WORK --render out/<name>.mp4` in the background (an 8 s test reel took about a minute here; a 50 s reel takes a few minutes), and wait for the notification.
  - Verify with `ffprobe` (duration equals the KEEP sum, one video and one audio stream) and `volumedetect` (not silent), then decode to null.
- Never `pkill -f` with a pattern that also matches your own shell command; use the task stop tool.

## 8. Deliver
- Over 30 MB: split it with `ffmpeg -i out.mp4 -c copy -f segment -segment_time 55 -reset_timestamps 1 /mnt/user-data/outputs/<name>_part_%d.mp4`.
- Send the parts with SendUserFile (display attach), then device_commit_files by **fileUuid** into `~/Downloads/reel_work/<topic>/` (a stagedPath commit can fail with HTTP 400).
- Join them on his computer with `ffmpeg -f concat -safe 0 -i list.txt -c copy -movflags +faststart ~/videos/reels/<series>/<topic>_reel.mp4`, then verify by decoding to null.
- Summary in his language:
  - what was cut;
  - what the visuals show;
  - any factual slip in the speech;
  - a clear post / don't-post verdict.
- Titles and descriptions on request: copyable code blocks, a hook line first, Arabic with English terms, ≤5 hashtags on Instagram.