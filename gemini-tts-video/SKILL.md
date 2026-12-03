---
name: gemini-tts-video
description: >-
  Make a video narrated with a Gemini TTS voice: write the script, record ONE take in Google AI Studio's
  "generate speech" page in the browser (no API key, no credits), download it, find each line's timing,
  then cut or render the picture to the voice and mix it with no music. Use it for any voice-over video:
  Blender "how it was built" reels, game or story reels, product demos, explainers, in Arabic (Egyptian) or English.
  Triggers: "بصوت Gemini TTS", "voice-over", "اعمل فيديو بصوت", "narrate this video", "صوت يشرح اللي بيحصل".
  Works the same for Claude and for Gemini (Antigravity), which both load this skill from ~/.claude/skills.
---

# Video with a Gemini TTS voice-over

The rule: **voice first, picture second.** Record the whole script in one take, measure when each line is
spoken, then make every scene or part appear about 0.1 s before its line. Never squeeze a voice over an old cut
and never stretch, freeze or repeat footage to fit.

## 1. Script — `<name>_voice.json`
`[{"id": "hook", "text": "..."}, ...]` with one line per scene or part, in screen order.
- Say exactly what is on screen at that moment. Don't name a colour before the colours appear.
- The first line must fit the opening shot, so keep it short (under about 1.5 s).
- Use words that can't be misheard: in English "merchant" (a speech check heard "trader" as "traitor").
- Arabic: write natural Egyptian colloquial with no diacritics, and spell names the way they should be said.
- Ask the owner which language to use if the request doesn't say.

## 2. Record in AI Studio (browser)
1. Use a Chrome that is signed in to Google (Claude: the built-in browser or Claude in Chrome; another
   agent: Chrome started with `--remote-debugging-port`, e.g. 9222). Open **one** new tab at `https://aistudio.google.com/generate-speech`.
2. Single speaker. Model: the newest free **Gemini Flash TTS**, which was "Gemini 3.8 Flash TTS" on 2026-12-02.
   Voice: **Charon** for every video in a series; use the same voice for the whole video.
3. Style instructions, one sentence:
   - English: "One friendly narrator ... natural, clear, warm and confident, steady relaxed pace, short pause between sentences. Read only the script, word for word."
   - Arabic: "راوي مصري ودود بيتكلم عامية مصرية طبيعية وواضحة، بهدوء وثقة، ووقفة قصيرة بين الجمل. اقرا النص بالظبط كلمة كلمة."
4. Paste the script text, one line per row, with nothing else. Run it, then use the page's own **Download** button.
   Copy the file from the download folder to `<outdir>/vo_raw.<ext>` and leave the original.
5. Allowed: typing the script and style, and downloading the take. **Stop and tell the owner** if a password, 2FA,
   CAPTCHA, terms to accept, API key or project creation, billing, or a quota limit comes up. Close only your tab.
6. If a line is misread, generate the whole take again, three takes at most, and keep the best one.

## 3. Clean the take and measure the lines
```bash
ffmpeg -i <outdir>/vo_raw.wav -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-45dB" -ac 1 -ar 24000 <outdir>/vo.wav
python3 ~/.claude/skills/gemini-tts-video/scripts/voice.py <name>_voice.json <outdir> --lang ar   # or en
```
`lines.json` gives each line's `start` and `end` in `vo.wav`. Read the "heard" text. Every line must be heard, in
order, with no extra or repeated words. If an edge shows CHECK, fix it from the silences, not by guessing.

## 4. Cut the picture to the voice
- Put the voice at a small offset (0.05 s). Then `T(line) = offset + start`.
- A scene or part starts at `T(line) - 0.10`, rounded to a whole frame at 60 fps.
- Render or record the footage to those lengths: Blender stage frame counts, game shot seconds, screen recordings.
  Every frame must be a real new frame; no frozen, repeated or slowed frames.
- The video ends 1.2–1.5 s after the last line. Text cards follow the same times and never overlap.

## 5. Mix
- Voice clearly on top: about -16 LUFS on its own.
- Background (rain, birds, game sound) at least 16 LU below the voice. Light whooshes on cuts are fine.
- **No music, ever.**
- Final: -16 LUFS integrated (±1), true peak ≤ -1.5 dBTP, 48 kHz stereo AAC 192k. Use a fixed gain and a limiter, not
  loudnorm on the final mix (it pumps the background up in pauses).

## 6. Check before showing anyone
- Both files decode, and fps, size and length are right.
- Loudness and peak are right.
- Rendered frames match the expected count, and there are no repeated frames where things move.
- A contact sheet has one frame from the middle of each line. Cards are readable and don't cover a face.
- Run `voice.py` again on the FINAL video's audio. Each line's start minus its scene start should be about 0.1 s.
- Send the phone copy (under 25 MB) to the owner. **Publish only after they approve.** For YouTube and Facebook
  rules (hashtags, audience), check the project notes.

