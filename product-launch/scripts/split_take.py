#!/usr/bin/env python3
"""One-take voice-over → per-line takes.
  python3 split_take.py vo/full.wav probe              cut at every pause, transcribe each piece (Gemini), print
  python3 split_take.py vo/full.wav cut '<json map>'   write vo/<id>.wav; map = {"n1": [0], "n2": [1, 2], …} (piece indexes)
Pieces are cut at the middle of each pause (silencedetect -38 dB, ≥ 0.45 s). Never prints a key."""
import base64, json, re, subprocess, sys, urllib.request, os
from pathlib import Path
from tts import key

src, mode = Path(sys.argv[1]), sys.argv[2]
out = Path('vo')
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(src), '-af', 'silencedetect=noise=-38dB:d=0.45', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', log)]
ends = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', log)]
total = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(src)],
                             capture_output=True, text=True).stdout)
# speech pieces: [prev silence end, next silence start]
bounds, t = [], 0.0
for s, e in zip(starts, ends):
    if s > t + 0.05: bounds.append((t, s))
    t = e
if t < total - 0.05: bounds.append((t, total))
tmp = out / '_pieces'; tmp.mkdir(exist_ok=True)

def cut(a, b, dst):
    a = max(0, a - 0.06); b = min(total, b + 0.12)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(src), '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-ar', '24000', '-ac', '1', str(dst)], check=True)

if mode == 'probe':
    k = key('gemini') or sys.exit('no gemini key')
    model = os.environ.get('STT_MODEL', 'gemini-3.8-flash')
    for i, (a, b) in enumerate(bounds):
        f = tmp / f'{i:02d}.wav'; cut(a, b, f)
        body = {'contents': [{'parts': [{'inlineData': {'mimeType': 'audio/wav', 'data': base64.b64encode(f.read_bytes()).decode()}},
                {'text': 'Transcribe this Egyptian Arabic audio exactly, word for word, English terms in Latin letters. Output only the transcript.'}]}]}
        req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                     data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'x-goog-api-key': k})
        txt = '?'
        for attempt in range(5):
            try:
                mdl = model if attempt < 3 else 'gemini-3.5-flash'
                req.full_url = f'https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent'
                with urllib.request.urlopen(req, timeout=120) as r:
                    txt = json.loads(r.read())['candidates'][0]['content']['parts'][0]['text'].strip(); break
            except Exception as e:
                __import__('time').sleep(3 * (attempt + 1)); txt = f'(error {e})'
        print(f'{i:02d}  {a:6.2f}–{b:6.2f}  {txt}')
elif mode == 'cut':
    m = json.loads(sys.argv[3])
    for lid, idx in m.items():
        a, b = bounds[idx[0]][0], bounds[idx[-1]][1]
        cut(a, b, out / f'{lid}.wav'); print(f'{lid}: {a:.2f}–{b:.2f}  ({b - a:.2f} s)')
