#!/usr/bin/env python3
"""Build and render one reel with HyperFrames (replaces the old Remotion project).

usage: python3 hf_build.py WORK [--snapshot 0,4.2,…] [--src] [--render OUT.mp4]
WORK must contain:
  reel.json        {tag, keep, modes, caps, sfx?, autoSfx?, split?}   (times in SOURCE seconds)
  visuals.html     the <div class="vis" data-s data-e data-enter> blocks (see SKILL.md §5)
  frames/%05d.jpg  900x1600 source frames at 30 fps (frame n = source time (n-1)/30)
  cuts/%05d.webp   head cutouts per SOURCE frame (missing ones are hidden)
  audio_cut.m4a    voice already cut over KEEP (or audio.wav)
  fonts/  sfx/*.wav   (see SKILL.md §4)
--snapshot times are OUTPUT seconds, or SOURCE seconds with --src.
"""
import hashlib, json, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
args = sys.argv[1:]
work = Path(args[0]).resolve()
opt = lambda k: args[args.index(k) + 1] if k in args else None
reel = json.loads((work / 'reel.json').read_text())
keep = reel['keep']
DUR = round(sum(e - s for s, e in keep), 3)

def M(t):
    off = 0.0
    for s, e in keep:
        if t < s: return off
        if t <= e: return off + (t - s)
        off += e - s
    return off


# The face and the head cutout are rendered as two real video tracks (face.mp4, cut.webm with alpha),
# built from the exact source frame of every OUTPUT frame. HyperFrames seeks video frame-accurately;
# swapping <img> sources per frame let it capture before the image had loaded (lag, then a jump).
def build_layers():
    N = int(round(DUR * 30))
    seq = []
    for n in range(N):
        t, T = n / 30, 0.0
        for s_, e_ in keep:
            if t < T + (e_ - s_) or (s_, e_) == tuple(keep[-1]):
                seq.append(int(round((s_ + min(t - T, e_ - s_)) * 30)) + 1); break
            T += e_ - s_
    nf = len(list((work / 'frames').glob('*.jpg')))
    seq = [min(max(1, x), nf) for x in seq]
    key = hashlib.sha1(json.dumps(seq).encode()).hexdigest()
    lay = work / 'layers'; meta = lay / 'meta.json'
    if (work / 'face.mp4').exists() and (work / 'cut.webm').exists() and meta.exists() and json.loads(meta.read_text()).get('key') == key:
        return
    import shutil
    from PIL import Image
    shutil.rmtree(lay, ignore_errors=True); (lay / 'f').mkdir(parents=True); (lay / 'c').mkdir()
    blank = lay / 'blank.webp'
    first = next(iter(sorted((work / 'cuts').glob('*.webp'))), None)
    size = Image.open(first).size if first else (900, 640)
    Image.new('RGBA', size, (0, 0, 0, 0)).save(blank, lossless=True)
    for i, fr in enumerate(seq, 1):
        os.symlink(work / 'frames' / f'{fr:05d}.jpg', lay / 'f' / f'{i:05d}.jpg')
        c = work / 'cuts' / f'{fr:05d}.webp'
        os.symlink(c if c.exists() else blank, lay / 'c' / f'{i:05d}.webp')
    ff = ['ffmpeg', '-v', 'error', '-y', '-framerate', '30']
    subprocess.run(ff + ['-i', str(lay / 'f' / '%05d.jpg'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '16',
                         '-pix_fmt', 'yuv420p', '-g', '15', '-movflags', '+faststart', str(work / 'face.mp4')], check=True)
    subprocess.run(ff + ['-i', str(lay / 'c' / '%05d.webp'), '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0',
                         '-crf', '24', '-g', '15', '-row-mt', '1', '-deadline', 'good', '-cpu-used', '4', str(work / 'cut.webm')], check=True)
    meta.write_text(json.dumps({'key': key, 'frames': N}))
    print(f'layers: face.mp4 + cut.webm, {N} frames')

build_layers()

visuals = (work / 'visuals.html').read_text()
reel_js = dict(reel, frames='frames', cuts='cuts', nframes=len(list((work / 'frames').glob('*.jpg'))))
page = f'''<!doctype html><html lang="ar"><head><meta charset="utf-8"><link rel="stylesheet" href="style.css">
<link rel="stylesheet" href="reel.css"></head><body>
<div id="tag">{reel.get('tag', '')}</div>
<div id="visroot">{visuals}</div>
<div id="cap"></div>
<div id="card"><video id="faceimg" class="clip" src="face.mp4" data-start="0" data-duration="{DUR:.3f}" muted playsinline></video></div><video id="cutimg" class="clip" src="cut.webm" data-start="0" data-duration="{DUR:.3f}" muted playsinline></video><div id="prog"></div>
<script>window.REEL = {json.dumps(reel_js, ensure_ascii=False)};</script><script src="marks.js"></script><script src="engine.js"></script></body></html>'''
(work / 'reel.html').write_text(page)
for f in ('engine.js', 'marks.js', 'style.css', 'hf_wrap.py'):
    (work / f).write_bytes((HERE / f).read_bytes())
if not (work / 'reel.css').exists():
    (work / 'reel.css').write_text('')

# sound effects in OUTPUT time: manual ones + whoosh on mode jumps + a soft pop on each visual entry
sfx = [(M(s), n, v if v is not None else .3) for s, n, *rest in reel.get('sfx', []) for v in [rest[0] if rest else None]]
if reel.get('autoSfx', True):
    for k, (s, m) in enumerate(reel['modes']):
        if k and m in ('off', 'full'): sfx.append((M(s), 'whoosh', .22 if m == 'off' else .10))
    for s in re.findall(r'class="vis[^"]*"[^>]*data-s="([\d.]+)"|data-s="([\d.]+)"[^>]*class="vis', visuals):
        sfx.append((M(float(s[0] or s[1])), 'pop', .08))
sfx = sorted((round(t, 3), n, v) for t, n, v in sfx if 0 <= t < DUR - .2 and (work / 'sfx' / f'{n}.wav').exists())
audio = 'audio.wav' if (work / 'audio.wav').exists() else 'audio_cut.m4a'
cmd = ['python3', str(work / 'hf_wrap.py'), '--page', str(work / 'reel.html'), '--out', str(work / 'hf'), '--size', '1080x1920',
       '--duration', str(DUR), '--fn', 'seek', '--audio', audio,
       '--copy', 'style.css', 'reel.css', 'engine.js', 'marks.js', 'face.mp4', 'cut.webm', *(['fonts'] if (work / 'fonts').exists() else [])]
for t, n, v in sfx:
    cmd += ['--sfx', f'{t}:sfx/{n}.wav:{v}']
snap = opt('--snapshot')
if snap:
    ts = [float(x) for x in snap.split(',') if x]
    cmd += ['--snapshot', ','.join(f'{(M(x) if "--src" in args else x):.2f}' for x in ts)]
if opt('--render'):
    cmd += ['--render', str(Path(opt('--render')).resolve())]
print(f'reel {DUR}s, {len(sfx)} sound effects')
sys.exit(subprocess.run(cmd).returncode)
