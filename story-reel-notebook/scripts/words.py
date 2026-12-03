#!/usr/bin/env python3
"""Word timestamps for a source (ElevenLabs Scribe v2) → [{w, s, e}] in that file's seconds.

    ELEVENLABS_API_KEY=… python3 words.py IN.mp4 OUT.json [--from 95 --to 157]
The key comes from the environment only (never write it to a file). --from/--to transcribe a part;
times are written back in the full file's seconds. Prints the text grouped by pauses, to plan cuts.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

a = sys.argv[1:]
src, out = a[0], Path(a[1])
t0 = float(a[a.index('--from') + 1]) if '--from' in a else 0.0
t1 = float(a[a.index('--to') + 1]) if '--to' in a else None
key = os.environ.get('ELEVENLABS_API_KEY') or sys.exit('set ELEVENLABS_API_KEY for this one command')
with tempfile.TemporaryDirectory() as d:
    wav = Path(d) / 'a.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t0)] + (['-t', str(t1 - t0)] if t1 else []) +
                   ['-i', src, '-ac', '1', '-ar', '16000', str(wav)], check=True)
    r = subprocess.run(['curl', '-s', 'https://api.elevenlabs.io/v1/speech-to-text', '-H', 'xi-api-key: ' + key,
                        '-F', 'model_id=scribe_v2', '-F', 'tag_audio_events=false', '-F', f'file=@{wav}'],
                       capture_output=True, text=True).stdout
d = json.loads(r)
if 'words' not in d: sys.exit(r[:400])
ws = [{'w': w['text'], 's': round(w['start'] + t0, 2), 'e': round(w['end'] + t0, 2)} for w in d['words'] if w.get('type') == 'word']
out.write_text(json.dumps(ws, ensure_ascii=False))
line, last = [], 0
for w in ws:
    if w['s'] - last > .6 and line: print(' '.join(line)); line = []
    if not line: line.append(f"[{w['s']:.2f}]")
    line.append(w['w']); last = w['e']
print(' '.join(line), f'[{last:.2f}]'); print(len(ws), 'words →', out)
