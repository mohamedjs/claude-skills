#!/usr/bin/env python3
"""Head pop-out cutouts: lifts him out of the frame so his head sits over the card edge on the paper.

usage: python3 cut.py MODEL.tflite FRAMES_DIR CUTS_DIR [--rows 640] [--keep keep.json]
  FRAMES_DIR  900x1600 source frames %05d.jpg (frame n = source time (n-1)/30)
  CUTS_DIR    writes RGBA WebP q85 cutouts, the top ROWS rows only, same numbers as the frames
  --keep      only frames inside KEEP (+0.2 s) are cut (saves time); default all
Prints the head-top row and the split values to put in reel.json ("split": {"it", "ct"}).
Model: selfie_segmentation.tflite from mediapipe==0.10.14 (see SKILL.md §3); runtime ai-edge-litert.
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from ai_edge_litert.interpreter import Interpreter

a = sys.argv[1:]
model, frames, cuts = Path(a[0]), Path(a[1]), Path(a[2])
rows = int(a[a.index('--rows') + 1]) if '--rows' in a else 640
keep = json.loads(Path(a[a.index('--keep') + 1]).read_text()) if '--keep' in a else None
cuts.mkdir(parents=True, exist_ok=True)
it = Interpreter(model_path=str(model)); it.allocate_tensors()
inp, out = it.get_input_details()[0], it.get_output_details()[0]
H, W = inp['shape'][1], inp['shape'][2]

def mask(img):
    x = np.asarray(img.convert('RGB').resize((W, H), Image.BILINEAR), dtype=np.float32) / 255.0
    it.set_tensor(inp['index'], x[None]); it.invoke()
    return it.get_tensor(out['index'])[0, :, :, 0]

def wanted(n):
    if keep is None: return True
    t = (n - 1) / 30
    return any(s - .2 <= t <= e + .2 for s, e in keep)

files = sorted(frames.glob('*.jpg'))
prev, tops, done = None, [], 0
for f in files:
    n = int(f.stem)
    if not wanted(n):
        prev = None; continue
    img = Image.open(f).convert('RGB')
    m = mask(img)
    m = m if prev is None else .55 * m + .45 * prev          # temporal smoothing between consecutive frames
    prev = m
    k = np.clip((m - .35) / .4, 0, 1); k = k * k * (3 - 2 * k)   # smoothstep
    a8 = Image.fromarray((k * 255).astype(np.uint8)).resize(img.size, Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))
    rgba = img.copy(); rgba.putalpha(a8)
    rgba.crop((0, 0, img.width, rows)).save(cuts / f'{f.stem}.webp', 'WEBP', quality=85)
    col = np.asarray(a8)[:rows]
    solid = np.where((col > 200).sum(1) > 20)[0]
    if len(solid): tops.append(int(solid[0]))
    done += 1
top = int(np.percentile(tops, 10)) if tops else 120
scale = 1080 / 900
print(json.dumps({'cutouts': done, 'headTop900': top, 'split': {'it': int(900 - top * scale), 'ct': 1000}}))
