#!/usr/bin/env python3
"""Find where every script line starts and ends in ONE voice-over take, so the picture can be cut to the voice.
   python3 voice.py <script.json> <outdir> [--lang en|ar] [--model NAME]
   script.json: [{"id": "hook", "text": "..."}, ...]   the take: <outdir>/vo.wav (any format ffmpeg reads, renamed vo.wav)
   -> <outdir>/lines.json [{id, text, start, end}] in seconds, and prints what was heard.
   English uses faster-whisper small.en; Arabic uses large-v3-turbo (downloaded on first run).
   Never calls a TTS service: the take comes from Gemini TTS in AI Studio (see SKILL.md)."""
import difflib, json, re, subprocess, sys
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

a = sys.argv[1:]
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
src, out = Path(a[0]), Path(a[1]); lang = opt('--lang', 'en')
model = opt('--model', 'small.en' if lang == 'en' else 'mobiuslabsgmbh/faster-whisper-large-v3-turbo')
L = json.loads(src.read_text()); wav = out / 'vo.wav'

def norm(t):
    t = t.lower().replace('colour', 'color')
    t = re.sub('[ً-ْـ]', '', t)                       # Arabic marks and tatweel
    t = re.sub('[إأآا]', 'ا', t).replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'[^a-z0-9ء-ي]', '', t)

pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(wav), '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
seg, _ = WhisperModel(model, device='cpu', compute_type='int8').transcribe(x, language=lang, word_timestamps=True, beam_size=5,
                                                                          initial_prompt=' '.join(l['text'] for l in L)[:600])
heard = [w for s in seg for w in s.words]
want = [(i, norm(w)) for i, l in enumerate(L) for w in l['text'].split() if norm(w)]
m = difflib.SequenceMatcher(None, [w for _, w in want], [norm(w.word) for w in heard], autojunk=False)
hit = {b.a + k: heard[b.b + k] for b in m.get_matching_blocks() for k in range(b.size)}
print('heard:', ''.join(w.word for w in heard).strip())
print(f'matched {len(hit)}/{len(want)} words, {len(x) / 16000:.2f} s  (unmatched words are fine if the edges of each line matched)')
# silences in the take (10 ms frames under -45 dBFS for at least 0.12 s): line edges snap to them
r = np.sqrt(np.mean(x[:len(x) // 160 * 160].reshape(-1, 160) ** 2, axis=1)) < 10 ** (-45 / 20)
gaps, s0 = [], None
for k, q in enumerate(list(r) + [False]):
    if q and s0 is None: s0 = k
    if not q and s0 is not None:
        if k - s0 >= 12: gaps.append((s0 / 100, k / 100))
        s0 = None
for i, l in enumerate(L):
    ix = [k for k, (j, _) in enumerate(want) if j == i]; got = [hit[k] for k in ix if k in hit]
    if not got: sys.exit(f'line {l["id"]} not heard at all: check the take')
    if ix[0] not in hit or ix[-1] not in hit: print('CHECK the edges of', l['id'], '(use the silences around it)')
    l['start'], l['end'] = round(float(got[0].start), 3), round(float(got[-1].end), 3)
    if i:                                     # the silence between this line and the one before it
        p = L[i - 1]; near = [g for g in gaps if g[1] > p['end'] - 0.15 and g[0] < l['start'] + 0.35]
        if near:
            g = min(near, key=lambda g: abs(g[1] - l['start']))
            l['start'] = round(g[1] - 0.02, 3); p['end'] = round(min(max(p['end'], g[0] + 0.02), l['start']), 3)
    print(f"{l['start']:6.2f} {l['end']:6.2f}  {l['id']:8s} {l['text']}")
(out / 'lines.json').write_text(json.dumps(L, ensure_ascii=False, indent=1))
