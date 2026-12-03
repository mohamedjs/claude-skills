# Pitfalls hit in real runs, and the fix for each

## Narration (TTS)

| Symptom | Cause | Fix |
|---|---|---|
| One sentence comes back 20–28 s long, transcript looks right | Gemini TTS read the line, then kept producing non-speech | `tts.py` rejects takes longer than about 1.8× (characters ÷ 12) s and retries. Add "natural brisk conversational pace, no long pauses" to every `style` |
| `429 … GenerateRequestsPerDayPerProjectPerModel-FreeTier` value 10 | Gemini free tier: **10 TTS requests per day per model** | Group lines per scene into one request (the scene's `vo` is that one id; diagram/code steps get spread over it). Plan the whole script in ≤ 10 requests |
| `402 weight_exceeds_budget` (OpenRouter) | No credits | Use another provider; don't mix voices inside one video |
| ElevenLabs `402 paid_plan_required … library voices` | Free plans can't use **library/professional** voices via the API (all the Egyptian ones are library voices) | On free plans use a **premade** voice with `eleven_multilingual_v2`; it reads Arabic well. `Daniel` (onwK4e9ZLuTAKqWW03F9) transcribed cleanest |
| ElevenLabs `character_count == character_limit` | Monthly free quota (10 000 chars) used | Check `/v1/user/subscription` first. A full 3-minute script is about 1 500 characters |
| Transcript looks cut off (`على لين`) | `gemini-3.5-flash-lite` truncates sometimes | Re-check that one take with `STT_MODEL=gemini-3.8-flash`; a 503 there is transient |
| Mixed voices across scenes | Re-takes from a different provider | Regenerate every line with one provider into a fresh `vo/` folder; keep the old takes in another folder |

Keys: environment variable first (`ELEVENLABS_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`), then `~/.config/claude-skills/keys.json`. When the user pastes a key in chat, pass it as an env var on the command only; never write it to a file and never echo it.

## Footage

| Symptom | Cause | Fix |
|---|---|---|
| Meters read −120 dB / the "after" shot is empty | Real room noise with nobody talking: the product removes everything | Feed the product a **demo input**: a spoken line (TTS) mixed with noise, looped into a virtual device (`demo-mic.sh`) |
| The demo sounds unrealistic, the product only removes ~8 dB | Noise as loud as the speech | Aim for speech ~15 dB above the noise. Check with `cut_demo.py`: the noise-only part should drop a lot |
| The clean side shows a "clipping" warning | Demo input too hot for the gain chain | Lower the demo file 6 dB and record again; a real mic is quieter than a TTS file |
| The A→B switch lands at the wrong moment | Narration got longer after filming | Film the before/after clip **after** the narration exists; switch time = scene `pre` + every voice before it + 0.25 s gaps. `build.py` prints `vo_at` per scene |
| `pkill -f <pattern>` kills your own shell (exit 144) | The pattern is in your own command line | Keep the PID (`$!`) and kill that, or run test scripts from a file |
| Filming changes the user's real settings or login items | The app runs with the user's profile | Give every clip its own settings dir / test port / test flag (e.g. `MIC_STATE_DIR`, `PORT`, `MIC_CLEAN_TEST=1`) and restore any system default you change; check after each clip |
| Desktop app window is not the video size | Window frame / DPI | The tour sets the content size from Electron's main process; for a web app the viewport is the size |

## Stage / layout

| Symptom | Fix |
|---|---|
| Mixed Arabic + Latin text scrambles (`.deb أو AppImage`, `--cask …`, `وspectrogram`) | Never start or end an RTL line with Latin punctuation or a flag; put a space before Latin words after و; rephrase ("ملف deb أو AppImage") |
| An edge label hides under a node | Spread nodes ≥ 480 px apart when they carry long `tech` text; move the label with `ly: -46` |
| The video runs past 180 s | Merge or cut the weakest bullets scene before cutting product footage |
| Markdown tables break on `|` inside code | Write "or" instead |
