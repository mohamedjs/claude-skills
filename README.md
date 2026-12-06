# Claude Code skills

My Claude Code skills for making reels and videos, launching products, and splitting
work between Claude and Gemini. Each folder is one skill: copy it into
`~/.claude/skills/` and Claude Code picks it up.

| Skill | What it does |
|---|---|
| [`delegate`](delegate/) | Claude plans, a model in Google's Antigravity CLI (`agy`) builds, Claude reviews. Saves your Claude quota for thinking. Full setup guide (Linux, macOS, Windows/WSL) in [`delegate/README.md`](delegate/). |
| [`tech-reel-classic`](tech-reel-classic/) | Raw vertical talking-head video → edited tech reel: cleaned voice, cut filler, keyword captions, motion graphics, head popping out of the card. |
| [`tech-reel-hyperframes`](tech-reel-hyperframes/) | Same look as tech-reel-classic, with springs, scene transitions and text actions. |
| [`story-reel-notebook`](story-reel-notebook/) | Story / presenter reel: you talk to camera, the reel cuts to real screens on tilted paper cards. |
| [`gemini-tts-video`](gemini-tts-video/) | Voice-over video with a Gemini TTS voice recorded in Google AI Studio (no API key), timed line by line. |
| [`blender-3d-explainer`](blender-3d-explainer/) | 3D explainer videos built in Blender with Python, synced to a voice-over, plus Three.js web previews. |
| [`product-demo-video`](product-demo-video/) | 16:9 demo video filmed from the real running app with Playwright and a fake cursor. |
| [`system-explainer-video`](system-explainer-video/) | 16:9 explainer for a system or architecture: diagrams, code, real footage. |
| [`product-launch`](product-launch/) | Whole launch for a project: audit, Docker, run, demo video, voice script, landing page on GitHub Pages. |
| [`landing-notebook`](landing-notebook/) | Landing page in the Notebook design system (cream paper, paper cards, marker strokes), Arabic-first RTL. |
| [`implement-plan`](implement-plan/) | Not a Claude skill: the agy-side skill that `delegate` calls. Goes in agy's skills folder. |

The video skills share one look ("Notebook": cream paper, ink text, one orange marker
accent) and default to Egyptian Arabic narration with English technical terms. Change
`references/notebook-palette.md` in a skill to restyle it.

## Install

```bash
git clone https://github.com/mohamedjs/claude-skills
cd claude-skills
mkdir -p ~/.claude/skills
cp -r delegate tech-reel-classic story-reel-notebook ~/.claude/skills/   # pick the ones you want
```

For `delegate`, also put `implement-plan` where agy loads skills
(`~/.gemini/config/skills/` here) and make the helper executable:

```bash
mkdir -p ~/.gemini/config/skills && cp -r implement-plan ~/.gemini/config/skills/
chmod +x ~/.claude/skills/delegate/delegate.sh
```

## What the skills expect

- **Tools:** `ffmpeg`, Python 3, Node 18+. Video skills render with
  [HyperFrames](https://github.com/heygen-com/hyperframes) (installed by `npx`).
  `blender-3d-explainer` needs Blender 5.2 on your `PATH`. `delegate` needs the
  Antigravity CLI `agy`, signed in once: see [`delegate/README.md`](delegate/README.md).
- **Output folder:** the skills save to `~/videos/<category>/…`. Change the path in
  each `SKILL.md` if you keep videos elsewhere.
- **API keys** (only for the TTS / transcription scripts): set `GEMINI_API_KEY`,
  `ELEVENLABS_API_KEY` or `OPENROUTER_API_KEY`, or put them in
  `~/.config/claude-skills/keys.json` as `{"gemini": "...", "elevenlabs": "..."}`.
  `gemini-tts-video` needs no key: it records in AI Studio in the browser.
- **Head cut-out** (tech reels): set `MEDIAPIPE_DIR` to a folder with
  `selfie_segmentation.tflite` and a `venv` that has `ai-edge-litert`. The steps
  to get both are in `tech-reel-classic/SKILL.md`.
- **No music:** the video skills add no background music on purpose, only light
  transition sounds.

## License

MIT for the skills and scripts (see `LICENSE`). The fonts in `landing-notebook/assets/fonts`
and `story-reel-notebook/scripts/fonts` (Caveat, Inter, Marhey, Tajawal) are under the
SIL Open Font License 1.1, from Google Fonts / Fontsource.
