# Voice-over (TTS) — shared by every video skill

Script: `scripts/tts.py` (same file in tech-reel-classic, tech-reel-hyperframes, product-demo-video,
system-explainer-video). Copy it into the video's work folder and run it from there.

## lines.json — with emotion tags

```json
[ { "id": "n1", "text": "[laughs] يا جماعة، النهارده هنشوف حاجة هتفرق معاكم جدًا.", "style": "warm, excited, natural brisk pace" },
  { "id": "n2", "text": "[sighs] كلنا عانينا من المشكلة دي.", "style": "relatable, a bit tired" },
  { "id": "n3", "text": "[whispers] وده بقى السر.", "style": "playful, secretive" } ]
```

Write the tags yourself, from what each line means. Use them sparingly: at most one tag per line,
and not on every line. Good tags: `[laughs]` `[chuckles]` `[sighs]` `[whispers]` `[excited]`
`[surprised]` `[pause]` `[serious]`. Put the tag where the emotion happens: usually at the start,
sometimes in the middle (`… وبعدين [pause] خلصت`).
Gemini performs the tags. For ElevenLabs/OpenRouter, `tts.py` strips them so they're never read aloud.
`style` sets the overall tone, and the tag sets the moment.

## Run

```bash
python3 tts.py lines.json vo/ --only n1     # test one line first (auto provider), then listen
python3 tts.py lines.json vo/               # the rest
```

`--provider auto` (the default) tries **ElevenLabs → OpenRouter → Gemini API**. It skips any provider
with no key. When a provider runs out of quota (or 402/429 or a bad key) it moves to the next one. Takes
already made move to `vo/_partial_<provider>/`, and the next provider **redoes every line**, so the
video keeps one voice. Force one provider with `--provider gemini|openrouter|elevenlabs`.

Keys: `ELEVENLABS_API_KEY` / `OPENROUTER_API_KEY` / `GEMINI_API_KEY`, or `~/.config/claude-skills/keys.json`.
If the user pastes a key in chat, pass it only in that one command's environment. Never write or print it.

## The Gemini end glitch — always removed

Gemini TTS often ends a take with a short garbled blip or noise after the last word, and sometimes
~20 s of non-speech. `tts.py` cleans **every** take, from every provider:
- It cuts everything after the last real speech.
- It drops a short burst (< 0.4 s) that comes after a pause (≥ 0.3 s) at the end. That burst is the glitch.
- It keeps 120 ms of tail and fades the last 60 ms out, so there's no click.

It prints `✓ gemini n1 4.9s → 4.6s` (raw → cleaned). After a full run, still listen to the last
second of a few takes, or transcribe them. If a real short final word ever gets cut, re-take that line.
Takes made by hand in the browser go through the same cleaning with `--clean-only`.

## When every quota is out → manual script for Gemini TTS in the browser

`tts.py` writes `vo/MANUAL_TTS.md` and exits with code 3 (or run `--manual` to skip the APIs). Give the
user that file (SendUserFile). It contains:
1. The link: https://aistudio.google.com/generate-speech (single speaker, Flash TTS, voice **Mako**
   for every line).
2. The **style instructions**, pasted once.
3. Each line with its id, tone and emotion tags, ready to paste one by one.

The user downloads each take as `vo/<id>.wav` (mp3/ogg also accepted), then:

```bash
python3 tts.py lines.json vo/ --clean-only   # removes the end glitch, converts to 24 kHz mono, writes durations.json
```

It lists any id still missing. Continue the video pipeline once `vo/durations.json` covers every line.

## Rules

- One narrator voice for the whole video. Never mix providers across lines.
- **No music, ever.** Voice-over plus light transition SFX only (whoosh/swoosh, UI clicks).
