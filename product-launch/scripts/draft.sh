#!/usr/bin/env bash
# Draft or final render.  bash draft.sh vo_draft/ draft.mp4   (silent, estimated timing)
#                         bash draft.sh vo/ mindspace.mp4      (with the real voice-over)
set -euo pipefail
cd "$(dirname "$0")"
VO=${1:-vo_draft/}; OUT=${2:-draft.mp4}
python3 build.py storyboard.json "$VO"
python3 - <<'PY'
import json, os
T = json.load(open('timing.json'))
for s in T['scenes']:
    if s.get('type') == 'shot': s['frames'] = len(os.listdir(f"clips/{s['clip']}"))
json.dump(T, open('timing.json', 'w'), ensure_ascii=False, indent=1)
PY
curl -s -o /dev/null localhost:4180/stage.html || { python3 -m http.server 4180 --bind 127.0.0.1 > /dev/null 2>&1 & sleep 1; }
node render.mjs
ffmpeg -y -loglevel error -framerate 30 -i out/%05d.jpg -i audio/mix.wav -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
