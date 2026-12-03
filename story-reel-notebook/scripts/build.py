#!/usr/bin/env python3
"""story-reel-notebook: one config (story.json) → a HyperFrames project (index.html + assets).

    python3 build.py story.json            → <out>/index.html, <out>/assets/*, <out>/fonts/*
    cd <out> && npx -y hyperframes@0.9.56 lint && npx -y hyperframes@0.9.56 snapshot --at … && … render

story.json (all times in that source's own seconds; see assets/story.example.json):
  out          project folder to write (default: next to story.json, "story/")
  sources      {key: {file, words?, start?, length?, gain?}}  start/length trim the asset copy
  presenter    key of the talking-head source;  cam: {cx, win}  face centre x and window width in it
  parts        [[source, from, to, layout]]  layout: face | screen | talk  (speech kept at 1×, gaps > gap trimmed)
  screenCrop   [[cx,cy,cw],[cx,cy,cw]]  the crop that eases over all `screen` parts
  broll        [[from, to, kind, srcStart, crop0, crop1]] by PRESENTER time, shown in the top card in talk layout
               kind: a source key (video) | "still:<source>@<seconds>" | "image:<path>" (art on a dark card)
  labels       [[presenterTime, text, mark]]  mark: arrow-r | cross | underline | circle-r | circle | none
  stickies     [["face"|"screen"|presenterTime, html]]
  fix          {"heard": "shown"} caption word fixes;  gap  pause trim (default 0.32)
"""
import html, json, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
CFGP = Path(sys.argv[1]).resolve()
C = json.loads(CFGP.read_text())
OUT = Path(C.get('out') or CFGP.parent / 'story')
if not OUT.is_absolute(): OUT = CFGP.parent / OUT
(OUT / 'assets').mkdir(parents=True, exist_ok=True); (OUT / 'fonts').mkdir(exist_ok=True)
SR, FPS = 48000, 30
GAP, PAD_IN, PAD_OUT = C.get('gap', .32), .07, .12
FIX = C.get('fix', {})
SRC = C['sources']; P = C['presenter']
rel = lambda f: (CFGP.parent / f) if not Path(f).is_absolute() else Path(f)
WORDS = {k: json.loads(rel(v['words']).read_text()) for k, v in SRC.items() if v.get('words')}

# fonts + assets (H.264 30 fps copies; footage muted, the voice is mixed below)
for f in (HERE / 'fonts').glob('*.woff2'):
    shutil.copy2(f, OUT / 'fonts' / f.name)
for k, v in SRC.items():
    dst = OUT / 'assets' / f'{k}.mp4'
    if dst.exists() and dst.stat().st_mtime > rel(v['file']).stat().st_mtime and not '--fresh' in sys.argv: continue
    cmd = ['ffmpeg', '-v', 'error', '-y'] + (['-ss', str(v['start'])] if v.get('start') else []) + (['-t', str(v['length'])] if v.get('length') else [])
    subprocess.run(cmd + ['-i', str(rel(v['file'])), '-an', '-c:v', 'libx264', '-crf', '20', '-preset', 'fast', '-r', '30', '-g', '30', '-pix_fmt', 'yuv420p', str(dst)], check=True)
off = lambda k: SRC[k].get('start', 0)

def load(path, ch=1):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', str(ch), '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)

def segments(words, a, b):
    ws = [w for w in words if w['s'] >= a - .05 and w['e'] <= b + .05]
    if not ws: return [(a, b)]
    segs, s0 = [], max(a, ws[0]['s'] - PAD_IN)
    for w, nxt in zip(ws, ws[1:] + [None]):
        if nxt is None or nxt['s'] - w['e'] > GAP:
            segs.append((s0, min(b, w['e'] + PAD_OUT) if nxt is None else w['e'] + PAD_OUT))
            if nxt is not None: s0 = nxt['s'] - PAD_IN
    return segs

# ── the cut ──
spans, t = [], 0.0
for src, a, b, m in C['parts']:
    for s, e in segments(WORDS.get(src, []), a, b):
        d = round((e - s) * FPS) / FPS
        spans.append({'src': src, 's': s, 'e': s + d, 'm': m, 't0': t, 'd': d}); t += d
TOTAL = round(t, 3)
SCR = [sp for sp in spans if sp['m'] == 'screen']
HOOK_END = max([sp['t0'] + sp['d'] for sp in spans if sp['m'] in ('face', 'screen') and all(x['m'] != 'talk' for x in spans[:spans.index(sp)])] or [0])

def out_t(x, src=P, layout='talk'):
    for sp in spans:
        if sp['src'] == src and sp['m'] == layout and x < sp['e']:
            return round(sp['t0'] + max(0.0, x - sp['s']), 3)
    return TOTAL

# ── audio: the kept speech, butted together, plus a soft paper swish where the layout changes ──
voice = {k: load(rel(v['file'])) for k, v in SRC.items() if any(sp['src'] == k for sp in spans)}
pcm = []
for sp in spans:
    n = int(round(sp['d'] * SR)); i0 = int(sp['s'] * SR)
    seg = voice[sp['src']][i0:i0 + n].copy(); seg = np.pad(seg, (0, n - len(seg)))
    f = int(.01 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    pcm.append(seg * SRC[sp['src']].get('gain', 1))
pcm = np.concatenate(pcm)
rng = np.random.default_rng(7)                       # fixed seed: the same swish every build
sw = rng.standard_normal(int(.28 * SR)).astype(np.float32)
sw = np.convolve(sw, np.ones(18) / 18, 'same') * np.sin(np.linspace(0, np.pi, len(sw))) ** 2 * 900
changes = [sp['t0'] for k, sp in enumerate(spans) if k and spans[k - 1]['m'] != sp['m'] and sp['t0'] < HOOK_END + .1]
for x in changes:
    i = int((x - .12) * SR); pcm[i:i + len(sw)] += sw[:len(pcm) - i]
pcm = pcm * min(1.0, .9 * 32767 / np.abs(pcm).max())
raw = OUT / 'assets' / 'voice_raw.wav'
with wave.open(str(raw), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-af', 'highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=10:release=200,loudnorm=I=-14:TP=-1.5',
                '-ar', str(SR), '-ac', '2', str(OUT / 'assets' / 'voice.wav')], check=True)
raw.unlink()

# ── captions ──
cap = []
for sp in spans:
    for w in WORDS.get(sp['src'], []):
        if w['s'] >= sp['s'] - .02 and w['e'] <= sp['e'] + .02:
            word = FIX.get(w['w'], w['w'])
            if word: cap.append({'s': round(sp['t0'] + w['s'] - sp['s'], 3), 'e': round(sp['t0'] + w['e'] - sp['s'], 3), 'w': word})
phrases, cur = [], []
for w in cap:
    if cur and (w['s'] - cur[-1]['e'] > .4 or cur[-1]['w'][-1:] in '.؟?!:،' or len(cur) >= 4):
        phrases.append(cur); cur = []
    cur.append(w)
if cur: phrases.append(cur)

# ── top-card clips ──
def ease(p): return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
def lerp3(a, b, p): return [round(a[j] + (b[j] - a[j]) * p, 1) for j in range(3)]
stills = {}
def still(spec):
    if spec not in stills:
        k, at = spec.split('@'); name = f'still_{k}_{float(at):.2f}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(float(at)), '-i', str(rel(SRC[k]['file'])), '-frames:v', '1', '-q:v', '2', str(OUT / 'assets' / name)], check=True)
        stills[spec] = name
    return stills[spec]
top = []
scr_total = sum(sp['d'] for sp in SCR) or 1; scr_done = 0.0
for sp in spans:
    if sp['m'] == 'screen':
        c0, c1 = C.get('screenCrop', [[0, 0, 1920], [0, 0, 1920]])
        p0, p1 = ease(scr_done / scr_total), ease((scr_done + sp['d']) / scr_total); scr_done += sp['d']
        top.append({'kind': 'video', 'src': sp['src'], 'start': sp['t0'], 'dur': sp['d'], 'ms': round(sp['s'] - off(sp['src']), 3), 'c0': lerp3(c0, c1, p0), 'c1': lerp3(c0, c1, p1), 'big': True})
        continue
    if sp['m'] != 'talk': continue
    for b in C.get('broll', []):
        x0, x1 = max(sp['s'], b[0]), min(sp['e'], b[1])
        if x1 - x0 < 1 / FPS: continue
        it = {'start': round(sp['t0'] + x0 - sp['s'], 3), 'dur': round(x1 - x0, 3)}
        kind = b[2]
        if kind in SRC: it.update(kind='video', src=kind, ms=round(b[3] + (x0 - b[0]) - off(kind), 3))
        elif kind.startswith('still:'): it.update(kind='still', file=still(kind[6:]))
        elif kind.startswith('image:'):
            f = rel(kind[6:]); shutil.copy2(f, OUT / 'assets' / f.name); it.update(kind='art', file=f.name)
        if b[4]: it['c0'], it['c1'] = lerp3(b[4], b[5], ease((x0 - b[0]) / (b[1] - b[0]))), lerp3(b[4], b[5], ease((x1 - b[0]) / (b[1] - b[0])))
        top.append(it)

labels = [{'at': out_t(x), 'to': out_t(nx) if nx is not None else TOTAL, 'text': txt, 'mark': mk}
          for (x, txt, mk), nx in zip(C.get('labels', []), [l[0] for l in C.get('labels', [])[1:]] + [None])]
first_screen = SCR[0]['t0'] if SCR else HOOK_END
stickies = []
for key, txt in C.get('stickies', []):
    if key == 'face': stickies.append({'at': 0, 'to': first_screen, 'html': txt, 'pos': 'face'})
    elif key == 'screen': stickies.append({'at': first_screen, 'to': HOOK_END, 'html': txt, 'pos': 'screen'})
    else: stickies.append({'at': out_t(key), 'to': TOTAL, 'html': txt, 'pos': 'end'})
modes = [{'at': round(sp['t0'], 3), 'm': sp['m']} for k, sp in enumerate(spans) if k == 0 or spans[k - 1]['m'] != sp['m']]
cuts = [round(sp['t0'], 3) for sp in spans[1:]]

# ── HTML ──
def clip(tag, cls, start, dur, extra='', inner=''):
    return f'<{tag} class="clip {cls}" data-start="{start:.3f}" data-duration="{dur:.3f}" {extra}>{inner}</{tag}>'
cam_clips = ''.join(clip('video', 'cam', sp['t0'], sp['d'], f'id="cam{k}" src="assets/{P}.mp4" data-media-start="{sp["s"] - off(P):.3f}" muted playsinline')
                    for k, sp in enumerate(spans) if sp['src'] == P and sp['m'] != 'screen')
top_clips = []
for k, it in enumerate(top):
    if it['kind'] == 'video':
        media = clip('video', 'media', it['start'], it['dur'], f'id="v{k}" src="assets/{it["src"]}.mp4" data-media-start="{it["ms"]:.3f}" muted playsinline')
    elif it['kind'] == 'still':
        media = clip('img', 'media', it['start'], it['dur'], f'id="v{k}" src="assets/{it["file"]}" alt=""')
    else:
        media = clip('div', 'art', it['start'], it['dur'], f'id="v{k}"', f'<img src="assets/{it["file"]}" alt="">')
    top_clips.append(f'<div class="shot" id="shot{k}">{media}</div>')
ends = [min(TOTAL, ph[-1]['e'] + .3, phrases[k + 1][0]['s'] - .06) if k + 1 < len(phrases) else min(TOTAL, ph[-1]['e'] + .3) for k, ph in enumerate(phrases)]
cap_html = ''.join(clip('div', 'phrase', ph[0]['s'] - .05, ends[k] - (ph[0]['s'] - .05), f'id="ph{k}"',
                        '<span class="strip">' + ' '.join(f'<span class="w{" en" if any(c.isascii() and c.isalnum() for c in w["w"]) else ""}" id="w{k}_{j}"><i></i>{html.escape(w["w"])}</span>'
                                                         for j, w in enumerate(ph)) + '</span>')
                   for k, ph in enumerate(phrases))
label_html = ''.join(clip('div', 'label', l['at'], l['to'] - l['at'], f'id="lb{k}"', f'<span>{html.escape(l["text"])}</span>') for k, l in enumerate(labels) if l['text'])
sticky_html = ''.join(clip('div', f'sticky s-{s["pos"]}', s['at'], s['to'] - s['at'], f'id="st{k}"', f'<div class="tape"></div><p>{s["html"]}</p>') for k, s in enumerate(stickies))
cam = {'w': 1920, 'h': 1080, 'cx': 960, 'win': 1215, **C.get('cam', {})}
DATA = {'total': TOTAL, 'faceEnd': first_screen, 'hookEnd': HOOK_END, 'top': top, 'modes': modes, 'cuts': cuts, 'labels': labels,
        'stickies': stickies, 'cam': cam, 'phrases': [[[w['s'], w['e']] for w in ph] for ph in phrases]}
page = (HERE / 'template.html').read_text()
page = page.replace('{{TOTAL}}', f'{TOTAL:.3f}').replace('{{CAM}}', cam_clips).replace('{{TOP}}', ''.join(top_clips)) \
           .replace('{{CAPTIONS}}', cap_html).replace('{{LABELS}}', label_html).replace('{{STICKIES}}', sticky_html) \
           .replace('{{DATA}}', json.dumps(DATA, ensure_ascii=False))
(OUT / 'index.html').write_text(page)
print(f'{OUT}/index.html  total {TOTAL:.2f}s, hook {HOOK_END:.2f}s, {len(spans)} spans, {len(top)} top clips, {len(phrases)} phrases')
print('labels', [(l['at'], l['text']) for l in labels])
