# One-take voice-over (Gemini TTS, recorded by the user)

The user records the whole narration **once** in Google AI Studio and sends one WAV. You cut it.

## The file to give them: `video/VOICE_OVER_ONE_TAKE.md`

1. Steps:
   - Open https://aistudio.google.com/generate-speech.
   - Choose **Single speaker**, Flash TTS, voice **Mako** (or the project's voice).
   - Paste the style box and the script, generate once, and download.
2. **Style instructions** (one block):
   - Who's speaking: a young, energetic Egyptian narrator who loves the app.
   - Language: Egyptian colloquial Arabic.
   - Tone: bright, amazed, smiling; fast upbeat pace; never flat or newsreader.
   - English tech terms said the way Egyptian engineers say them; list the product's terms.
   - Perform `[bracketed]` tags, never read them.
   - "Between two paragraphs, take a clear pause of about one and a half seconds. Inside a paragraph, no long pauses. Stop after the last paragraph."
3. **Script:** every line from `lines.json`, one paragraph each, in order, blank line between, at most one emotion tag per paragraph.

Write the lines from the storyboard after the silent draft exists, so each paragraph fits its scene. No Latin word at the very start of an Arabic paragraph.

## Cutting the take

```bash
mkdir -p vo_src && cp <upload>.wav vo_src/full.wav     # keep the original untouched
python3 tts.py --clean-only vo_src/                     # removes Gemini's end glitch (writes a cleaned copy)
python3 scripts/split_take.py probe                     # silences → candidate cuts, transcribed, aligned to lines.json
python3 scripts/split_take.py cut '<json map id→[start,end]>'   # writes vo/<id>.wav
python3 transcribe.py lines.json vo/                    # verify every cut against its line
```

- Pauses rarely map 1:1 to paragraphs: the narrator also pauses *inside* paragraphs. Align by cumulative character count, then confirm with the transcript of each piece.
- Use output seeking: `ffmpeg -i src -ss A -to B`. Input seeking with `-to` gave empty files.
- STT 503s happen: retry, fall back to another Gemini model, run Python with `-u`.
- Then: `python3 build.py storyboard.json vo/` → frame counts → render → mux (`draft.sh vo/ out.mp4`).
