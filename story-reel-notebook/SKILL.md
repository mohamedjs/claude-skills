---
name: story-reel-notebook
description: "Make a vertical story / presenter reel in the Notebook style: he tells a story to camera (a webcam or phone take) and the reel cuts between him and real screens (screen recordings, app footage, images) on tilted paper cards over cream paper, with hand-drawn orange marker strokes that draw on, yellow sticky notes, handwritten labels and highlighter captions. Hook-first cut, ≤60 s, no music, rendered with HyperFrames. Use it for 'احكي قصة'، 'ريل بقصة'، 'أنا بتكلم وورايا الشاشة', story / behind-the-scenes / 'what happened with Claude' reels, or when he says the Notebook / Lura-story style. Not for tech explainers (tech-reel-classic / tech-reel-hyperframes)."
---

# Story reel, Notebook style

A reel style built from a real story reel (a product-launch story, Nov 2026). Its config is
`assets/story.example.json`. Keep the look as it is: don't add blue, glow, neon, or
the tech-reel head pop-out. In this style he sits **inside** a tilted paper card, by design.

Output: 1080×1920, 30 fps MP4 in `~/videos/reels/<series>/<topic>/`. No music, ever;
only a soft paper swish on the layout changes. Colours: `references/notebook-palette.md`.
Engine: HyperFrames, native composition (`references/hyperframes.md`). Reply in Egyptian Arabic.

## The look (keep it)

- **Paper:** cream `#F3EEE4` with a faint dot grid. Ink `#1A1714`, marker `#E2572B`, highlighter `#FFD84D`.
- **Three layouts**, switched with a 0.55 s ease (cards move, tilt, resize):
  - `face`: his take fills a big tilted white paper card (the hook);
  - `screen`: a screen alone fills the big card (the payoff shown early);
  - `talk`: the screen on top (tilted −1.2°), him below (tilted +1°), the caption strip between them.
- **Paper cards:** white border, warm shadow, tape strips on the corners. Each new shot slides into the top card.
- **Handwritten labels** (Marhey / Caveat) on a white tab at the top right, one per beat ("كلامي مع Claude").
- **Marker strokes** draw on with each label: `arrow-r`, `cross` (✗ over a bad result), `underline`, `circle-r`, `circle`.
- **Sticky notes** (yellow, taped): the hook line, the "here it is" line, and the closing question.
- **Captions:** a white paper strip, ≤4 words, the spoken word gets a yellow highlighter sweep.

## Story rules (what made the first reel work)

1. **Cold open on the most surprising line**, him full card, with the sticky note saying it in words
   («هدّدت Claude إني هبدّله بـ Gemini»). 3 s at most.
2. **Show the payoff for ~3 s** (`screen` layout + sticky «فعمل لي ده»), so they know where it goes.
3. **Then the story from the start**, `talk` layout, a screen for every beat he names. Cut repeats,
   fillers, stutters; keep the second time he says the key line short (it was already the hook).
4. **End on a question** to the viewer, sticky «حصلك قبل كده؟ قولّي في الكومنتات».
5. 35–50 s, never over 60. Every 4–6 s something changes: a new shot, a label + stroke, a sticky.

## Steps

1. **Sources.** Find the takes (`find ~ -name …`), `ffprobe` each, look at a contact sheet
   of each screen recording to find the moments worth showing (`ffmpeg -vf fps=1,…,tile`).
   Never show tokens, keys, private chats or names in a sidebar: crop to the content column.
2. **Words.** `ELEVENLABS_API_KEY=… python3 scripts/words.py take.mp4 data/cam_words.json` for him
   and for any screen take with a voice (`--from/--to` for a part). The key only in the command's env.
3. **Plan the cut** in `story.json` (copy `assets/story.example.json`): `parts` from the word times
   (speech stays 1×; pauses over `gap` are trimmed), `broll` windows by HIS time with a crop that eases
   (crop = `[cx, cy, cw]` in the 1920×1080 source; the top card shows cw × 0.83·cw), `labels` with a
   stroke each, `stickies`, `fix` for misheard words (MCB→MCP…), `cam.cx` = his face centre x.
   A screen frame worth freezing: `still:<source>@<seconds>`. Art (a render, a logo): `image:<path>`.
4. **Build:** `python3 ~/.claude/skills/story-reel-notebook/scripts/build.py story.json` → `<out>/index.html`
   + assets (H.264 copies, the mixed voice, stills, fonts).
5. **Look:** `cd <out> && npx -y hyperframes@0.9.56 lint` (0 errors) and
   `npx -y hyperframes@0.9.56 snapshot --at <one moment per beat> --no-end -o ../snaps`, then Read
   the contact sheet. Check: two caption strips never overlap, stickies don't cover the subject, strokes
   sit on the right thing, the hook frame reads at phone size. Send him the sheet before the render
   when the colours or layout are new.
6. **Render** in the background: `npx -y hyperframes@0.9.56 render --quality high --output …mp4`
   (43 s ≈ 3 min here). `ffprobe` duration + streams, `volumedetect` not silent. Over 30 MB, a phone
   copy with `-crf 22 -preset slow -c:a copy` for SendUserFile.
7. **Deliver** next to earlier versions (`…-v2.mp4`, never overwrite), sources in `sources/`.
   Tell him in one line which beat is weakest.

## Files

- `scripts/build.py`: config → HyperFrames project (cut, audio mix + swish, captions, clips, labels, stickies).
- `scripts/template.html`: the look and all motion (GSAP timeline); edit colours/sizes here.
- `scripts/words.py`: Scribe word timestamps. `scripts/fonts/`: Tajawal, Inter, Marhey, Caveat.
- `assets/story.example.json`: a full example config (swap the file paths for your own takes).
