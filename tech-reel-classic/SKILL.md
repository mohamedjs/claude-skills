---
name: "tech-reel-classic"
description: "Turn a raw vertical talking-head recording into an edited tech explainer reel: cleaned voice, cut filler, keyword captions, motion graphics on top, speaker cutout with head popping out of a card. Cream Notebook palette, rendered with HyperFrames."
---

# Tech reel maker ("Database Internals" reel style)

Input: a vertical selfie video (1080x1920) of the user explaining a tech concept in Egyptian Arabic with English technical terms. Output: a 9:16 reel saved to `~/videos/reels/<series>/` (and under 30 MB when it must be sent in chat). No background music, ever; only transition SFX.

The user can switch steps off in his message ("الصوت كويس متعملش RNNoise", "متضغطوش", "متقصّش", "عايز 16:9 كمان"). Always follow his message over these defaults.

The reference look: an Instagram-style explainer on the **Notebook palette** (`references/notebook-palette.md`: cream paper `#F3EEE4` with a faint dot grid, ink `#1A1714`, accent `#E2572B`, highlighter `#FFD84D`, warm shadows). Cream background, a visual on top, a big bold keyword under it, the speaker below inside a card whose top edge sits BEHIND his head (head pops out onto the cream paper). Every few seconds the layout jumps: he fills the whole screen with a huge stylized word over him, or he disappears and the code/diagram fills the screen. The rhythm of these jumps IS the style; never make a static split-screen.

## First frame = the hook (non-negotiable for tech reels)
People decide in the first second. If the reel opens on his face and the text arrives later, they are gone.
- **Frame 0 already shows the hook card**: a `❓ سؤال انترفيو` badge plus the hook's on-screen line with the wrong or surprising number (e.g. `1000 +200 −300 = 700 ⁉️`). No fade-in, no pop, no spring entrance, no intro logo, no black or empty frame before it. Render it at rest from frame 0. Only later elements animate in.
- Take the card text from the script's 📱 line (the script you wrote for the reel). With no script, build it from his first sentence and confirm the wording with him before rendering.
- Cut every lead-in (breath, silence, "السلام عليكم", "النهارده هنتكلم عن") so his first hook word is spoken within 0.0-0.2 s. Speak-fast energy: no pause between the hook sentences.
- Keep the card on screen for the whole hook line (about 3 s). When the concept line starts, swap it for the concept keyword.
- Layout: `full` mode, card in the upper-middle above his head line, big and high-contrast, never covered by the head. The badge and the number both stay readable at phone size.
- Frame 0 doubles as the cover. Check it: render a still of frame 0 and Read it before the full render. If the badge or number is missing, or anything is mid-animation, fix it first.
- Applies to every tech/backend reel. Skip it only when he says so, or for the "الشغل الحقيقي مع AI" reels.

## Text actions (the text must DO something, not just appear)
The 📱 lines of the scripts carry action tags. Implement each in the HTML engine, timed to the word he says it on:
- `[type]`: typewriter with a caret (code, commands, prompts).
- `[strike→X]`: a red line crosses the wrong value (0.3 s), it dims, and X pops in green beside it.
- `[mark]`: a yellow highlighter sweeps behind the key phrase (0.35 s).
- `[stamp]`: a bordered verdict (❌ غلط / ✅ صح / FREE / PAUSED) slams in at 2.6x, rotated -8°, and settles.
- `[pulse]`: text already on screen throbs twice (the frame-0 hook number).
- `[count]`: a number runs up (a bill, a size, a row count).
- `[shake]`: 0.5 s horizontal shake (an error or a crash).
At least one action every 4-6 s, never two on one beat. The hook card stays at rest on frame 0; its first action is a pulse or strike on the number at 0.4-0.8 s. Target length: 50 s or less unless he says otherwise.

## 0. Get the file
- If the file is on the linked computer and over 400 MB (iPhone .mov / 4K HEVC), staging fails. Ask the user to run:
  `ffmpeg -i IN.mov -vf "scale='if(gt(iw,ih),1920,-2)':'if(gt(iw,ih),-2,1920)',fps=30" -c:v libx264 -crf 26 -preset fast -c:a aac -b:a 192k IN_small.mp4`
  (Never crf 20 at full resolution: the file gets bigger than the original.)

## 1. Clean the voice (RNNoise) unless told not to
- Model from GitHub: `https://raw.githubusercontent.com/richardpl/arnndn-models/master/sh.rnnn`
- `ffmpeg -i SRC -vn -af "highpass=f=80,arnndn=m=sh.rnnn:mix=0.9,loudnorm=I=-15:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k clean.m4a`
- If RNNoise is skipped, still run loudnorm.

### Generated voice-over (no recording, a missing line, or a narrated reel)
Use `scripts/tts.py`, and read `references/voice-over.md` first.
- Write the script with emotion tags (`[laughs]`, `[sighs]`, `[whispers]`) that fit each line.
- Auto fallback order: ElevenLabs → OpenRouter → Gemini API.
- **The Gemini end glitch is cut from every take.**
- When every quota is out, it writes `vo/MANUAL_TTS.md` for Gemini TTS in the browser. Send that file to the user, then run `--clean-only` on the takes they download.
- One voice per reel, and no music.

## 2. Transcribe with timestamps
- HuggingFace and Google storage are blocked; GitHub releases work. `pip install --break-system-packages sherpa-onnx soundfile`
  - `https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-turbo.tar.bz2`
  - `https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/silero_vad.onnx`
- Silero VAD (min_silence 0.2-0.35 s, max_speech 6) then `OfflineRecognizer.from_whisper(..., language="ar")` per segment on the DENOISED 16 kHz mono audio (clearly better accuracy). Also re-decode merged ~10 s groups to read the meaning.
- Egyptian Arabic ASR is rough: use it for timing and structure only. Captions are keywords, never verbatim.

## 3. Decide the cuts
- Remove repeated explanations, meta-talk, hesitations, rambling tails. Target 60-100 s.
- KEEP = list of [start,end] source intervals; also shorten pauses > 0.42 s to 0.42 s (VAD-based).
- All timed elements are authored in SOURCE time and mapped through M(t) by the engine, so animations stay smooth across cuts.
- Numbers on screen must equal what the speaker SAYS (if he says 5,000 rows and a million records, never show 50,000 or a billion). If he makes a math slip, keep the visuals correct and neutral (do not print the wrong page number) and tell him.

## 4. Layout rhythm (the heart of the style)
Three modes, eased over 0.42 s:
- `full`: speaker fills the screen; ONE huge emphasis word over him (white, Instrument Serif italic for English / Aref Ruqaa for Arabic, text-shadow) at y~1230.
- `split`: visual on top (0-630 px), bold black keyword at y~628, speaker below in a rounded card (radius 58) that keeps part of his real room for natural lighting, with his head popping above the card edge onto the cream paper.
- `off`: speaker slides out; the visual (usually a terminal with the key code) scales 1.32 and fills the screen; keyword at y~1640.
When to use which:
- Open in `full` on the hook, with the hook card already on screen at frame 0 (see "First frame = the hook"). The emphasis word comes after the card.
- Each new idea: `full` for 2-4 s on its name ("Cursor", "Trade-offs", "المشكلة", "الحل؟"), then `split` with its visual.
- The single most important query/code of the reel: `off`.
- Close in `full` with the takeaway ("اختار حسب احتياجك", "الجزء 2").
- Never stay in one mode more than ~15 s; aim for a switch every 4-10 s.
Keyword captions: 1-3 words, 1-2.6 s each, appear on the beat they are said, pop 0.82->1 in 0.18 s; split mode uses Cairo 800 (Arabic) / Inter 900 (English) at ~90 px.
Visual vocabulary: dark terminal cards with orange border for code (keywords blue, numbers orange), white cards/tables in mono, pill chips for labels, cell grids that turn red (skipped) or green (returned), B-Tree drawings with an orange highlighted path, counters that count up, comparison tables with ✓/✗. Small tag top-left ("DB Internals · Topic n/m") and a thin orange progress bar at the top.

## 5. Head pop-out cutout
- **Required, never skip.** Without the cutouts he sits inside the card and the reel loses its look: his head must pop out over the card edge onto the cream paper. Set `MEDIAPIPE_DIR` to a folder holding the model `$MEDIAPIPE_DIR/selfie_segmentation.tflite`, runtime venv `$MEDIAPIPE_DIR/venv` (ai-edge-litert). Run:
  `$MEDIAPIPE_DIR/venv/bin/python scripts/cut.py $MEDIAPIPE_DIR/selfie_segmentation.tflite WORK/frames WORK/cuts --rows 440 --keep WORK/keep.json`
  It prints `split` values for reel.json. Then put the head top about 100-180 px above the card top (`it + headTop*1.2 ≈ ct - 150`) and check a split-mode still: hair over the paper, never over the keyword.
  If the model or venv is missing, rebuild it with the steps below.
- MediaPipe selfie model from the old wheel (new mediapipe has no solutions; Google storage blocked):
  `pip download --no-deps mediapipe==0.10.14 --python-version 3.12 --platform manylinux_2_17_x86_64 --only-binary=:all: -d whl` then extract `mediapipe/modules/selfie_segmentation/selfie_segmentation.tflite` from the .whl zip. `pip install --break-system-packages ai-edge-litert`.
- seg.py:
```python
import numpy as np
from PIL import Image
from ai_edge_litert.interpreter import Interpreter
it=Interpreter(model_path='selfie_segmentation.tflite'); it.allocate_tensors()
inp=it.get_input_details()[0]; out=it.get_output_details()[0]; H,W=inp['shape'][1],inp['shape'][2]
def mask(img):
    x=np.asarray(img.convert('RGB').resize((W,H),Image.BILINEAR),dtype=np.float32)/255.0
    it.set_tensor(inp['index'],x[None]); it.invoke(); return it.get_tensor(out['index'])[0,:,:,0]
```
- cut.py: for every source frame inside KEEP (900x1600 JPEGs from step 6): m=0.55*m+0.45*prev (consecutive frames), m=smoothstep(clip((m-0.35)/0.4)), resize to frame size, GaussianBlur(1.5); save only the top 440 rows as RGBA WebP q85 (`cuts/00001.webp`...).

## 6. Assets and page
- Frames: `ffmpeg -i SRC -vf fps=30,scale=900:1600 -q:v 4 frames/%05d.jpg`
- Audio: atrim/concat of clean.m4a over KEEP, 15 ms fade in / 25 ms fade out per piece.
- Fonts via `npm pack @fontsource/inter @fontsource/cairo @fontsource/instrument-serif @fontsource/aref-ruqaa @fontsource/jetbrains-mono` (Google Fonts blocked). Copy into `site/fonts/`: inter-latin-800/900-normal, cairo-arabic-400/700/800-normal, instrument-serif-latin-400-italic, aref-ruqaa-arabic-700-normal, jetbrains-mono-latin-400/600-normal (.woff2).
- Page skeleton (one per reel; times in SOURCE seconds):
```html
<!doctype html><html lang="ar"><head><meta charset="utf-8"><link rel="stylesheet" href="style.css"></head><body>
<div id="tag">DB Internals · Topic 1/2</div>
<div id="visroot">
  <div class="vis" data-s="10.0" data-e="22.4">
    <div class="term a pop" data-at="12.3"><div class="dots"><i></i><i></i><i></i></div><span class="k">SELECT</span> * ...</div>
    <div class="chip a pop" data-at="17.4" data-good="18">...</div>
  </div>
</div>
<div id="cap"></div>
<div id="card"><img id="faceimg"></div><img id="cutimg"><div id="prog"></div>
<script>
window.REEL={frames:'frames',cuts:'cuts',nframes:N_FRAMES,keep:KEEP_JSON,
 modes:[[0,'full'],[10,'split'],[29,'full'],[33,'split'],[46.5,'full'],[49,'off'],[65.2,'full']],
 caps:[[2.3,'تخيل',1.2],[3.6,'مليون Record',2.4],[10.2,'Offset',1.5]]};
</script><script src="marks.js"></script><script src="engine.js"></script></body></html>
```
Animation classes on children: `a up|pop|fade|left|right|draw|drawr|drop|growx` with `data-at`; effects `data-hl|dim|bad|good|shake|skip|take|glow|slidey` with a time; counters `<span class="count" data-from data-to data-t0 data-t1>`.
**Marker strokes** (Notebook look, `scripts/marks.js`, copy it next to `engine.js`): `data-mark="circle|underline|box|cross|tick|arrow-r|arrow-l|arrow-d" data-mark-at="T"` on any element inside a `.vis`. A hand-drawn orange stroke draws on in ~0.5 s around / under / across it and stays while the visual shows. Use one on the thing he is pointing at in most visuals (circle the number, cross the wrong option, underline the keyword, arrow to the result); never more than two at once.

### engine.js (use as is)
```js
const R=window.REEL, KEEP=R.keep;
function M(t){let off=0;for(const[s,e]of KEEP){if(t<s)return off;if(t<=e)return off+(t-s);off+=e-s;}return off;}
function Minv(t){let off=0;for(const[s,e]of KEEP){const d=e-s;if(t<=off+d)return s+(t-off);off+=d;}return KEEP[KEEP.length-1][1];}
const DUR=KEEP.reduce((a,[s,e])=>a+e-s,0); window.DUR=DUR;
const EASE='cubic-bezier(.2,.8,.2,1)';
const TYPES={up:'.7s',pop:'.6s',fade:'.6s',draw:'.9s',drawr:'.9s',drop:'.7s',growx:'.9s',left:'.7s',right:'.7s'};
const FX={hl:'hlk .5s ease',dim:'dimk .5s ease',bad:'badk .4s ease',good:'goodk .4s ease',shake:'shake .5s ease',skip:'skipk .3s ease',take:'takek .35s ease',glow:'glowk .5s ease',slidey:'slidey 1.2s cubic-bezier(.5,0,.2,1)'};
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)); const ease=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
for(const el of document.querySelectorAll('[data-s]')){el.dataset.s=M(+el.dataset.s);el.dataset.e=M(+el.dataset.e);}
const visuals=[...document.querySelectorAll('.vis')].map(el=>({el,s:+el.dataset.s,e:+el.dataset.e}));
for(const v of visuals){for(const el of v.el.querySelectorAll('*')){const list=[];
 if(el.dataset.at!==undefined){const d=M(+el.dataset.at)-v.s;for(const c of el.classList)if(TYPES[c])list.push(`${c} ${TYPES[c]} ${c.startsWith('draw')?'ease-in-out':EASE} ${d}s both`);}
 const fx=[];for(const k in FX)if(el.dataset[k]!==undefined){const dd=M(+el.dataset[k])-v.s;fx.push([dd,`${FX[k]} ${dd}s forwards`]);}
 fx.sort((a,b)=>a[0]-b[0]);for(const f of fx)list.push(f[1]); if(list.length)el.style.animation=list.join(',');}}
const modes=R.modes.map(([t,m])=>[M(t),m]);
const caps=R.caps.map(([t,txt,dur])=>({t:M(t),txt,u:M(t)+(dur||1.5)})); for(let i=0;i<caps.length-1;i++)caps[i].u=Math.min(caps[i].u,caps[i+1].t);
const counts=[...document.querySelectorAll('.count')].map(el=>({el,t0:M(+el.dataset.t0),t1:M(+el.dataset.t1),from:+el.dataset.from,to:+el.dataset.to}));
const L={split:{it:700,ct:1090,r:58,vy:0,vs:1,vo:1},full:{it:0,ct:0,r:0,vy:0,vs:1,vo:0},off:{it:2300,ct:2700,r:58,vy:430,vs:1.32,vo:1}};
function layoutAt(t){let i=0;for(let k=0;k<modes.length;k++)if(modes[k][0]<=t)i=k;const cur=L[modes[i][1]],prev=i>0?L[modes[i-1][1]]:cur;const p=ease(clamp((t-modes[i][0])/0.42));const o={};for(const k in cur)o[k]=prev[k]+(cur[k]-prev[k])*p;o.mode=modes[i][1];return o;}
if(window.initMarks)initMarks(M);
const card=document.getElementById('card'),img=document.getElementById('faceimg'),cut=document.getElementById('cutimg');
const vis=document.getElementById('visroot'),capEl=document.getElementById('cap'),prog=document.getElementById('prog');
const isAr=s=>/[-ۿ]/.test(s);
window.seek=async function(t){const lo=layoutAt(t);
 card.style.top=lo.ct+'px';card.style.borderRadius=`${lo.r}px ${lo.r}px 0 0`;img.style.top=(lo.it-lo.ct)+'px';
 cut.style.top=lo.it+'px';cut.style.visibility=(lo.ct-lo.it>25)?'visible':'hidden';
 vis.style.opacity=lo.vo;vis.style.transform=`translateY(${lo.vy}px) scale(${lo.vs})`;
 const fr=Math.min(R.nframes,Math.max(1,Math.round(Minv(t)*30)+1)), n5=String(fr).padStart(5,'0');
 const src=`${R.frames}/${n5}.jpg`; if(img.getAttribute('src')!==src){img.setAttribute('src',src);try{await img.decode();}catch(e){}}
 const csrc=`${R.cuts}/${n5}.webp`; if(cut.getAttribute('src')!==csrc){cut.setAttribute('src',csrc);try{await cut.decode();}catch(e){cut.style.visibility='hidden';}}
 for(const v of visuals){const on=t>=v.s-0.01&&t<v.e+0.35;v.el.style.visibility=on?'visible':'hidden';if(!on)continue;
  const fin=clamp((t-v.s)/0.35),fout=clamp((v.e+0.35-t)/0.35);v.el.style.opacity=Math.min(fin,fout);v.el.style.transform=`translateY(${(1-fin)*30-(1-fout)*30}px)`;
  for(const a of v.el.getAnimations({subtree:true})){a.pause();a.currentTime=(t-v.s)*1000;}}
 let c=null;for(const k of caps)if(t>=k.t&&t<k.u)c=k;
 if(c){capEl.style.visibility='visible';const p=clamp((t-c.t)/0.18);capEl.style.transform=`translateX(-50%) scale(${0.82+0.18*ease(p)})`;capEl.style.opacity=p;
  if(capEl.dataset.txt!==c.txt){capEl.dataset.txt=c.txt;capEl.textContent=c.txt;}
  capEl.className=(lo.mode==='full'?'fullcap ':'splitcap ')+(isAr(c.txt)?'ar':'lat');
  capEl.style.top=lo.mode==='full'?'1230px':(lo.mode==='off'?'1640px':'628px');} else capEl.style.visibility='hidden';
 for(const k of counts){const p=clamp((t-k.t0)/(k.t1-k.t0));const e=1-Math.pow(1-p,3);k.el.textContent=Math.round(k.from+(k.to-k.from)*e).toLocaleString('en-US');}
 if(window.drawMarks)drawMarks(t);
 prog.style.width=(t/DUR*100)+'%'; return true;};
window.ready=document.fonts.ready.then(async()=>{await seek(0);return true;});
```

### style.css (use as is)
```css
@font-face{font-family:Cairo;src:url(fonts/cairo-arabic-400-normal.woff2);font-weight:400;unicode-range:U+0600-06FF,U+FE70-FEFF}
@font-face{font-family:Cairo;src:url(fonts/cairo-arabic-700-normal.woff2);font-weight:700;unicode-range:U+0600-06FF,U+FE70-FEFF}
@font-face{font-family:Cairo;src:url(fonts/cairo-arabic-800-normal.woff2);font-weight:800;unicode-range:U+0600-06FF,U+FE70-FEFF}
@font-face{font-family:Inter;src:url(fonts/inter-latin-800-normal.woff2);font-weight:800}
@font-face{font-family:Inter;src:url(fonts/inter-latin-900-normal.woff2);font-weight:900}
@font-face{font-family:Serif;src:url(fonts/instrument-serif-latin-400-italic.woff2);font-style:italic}
@font-face{font-family:Ruqaa;src:url(fonts/aref-ruqaa-arabic-700-normal.woff2);font-weight:700}
@font-face{font-family:Mono;src:url(fonts/jetbrains-mono-latin-400-normal.woff2);font-weight:400}
@font-face{font-family:Mono;src:url(fonts/jetbrains-mono-latin-600-normal.woff2);font-weight:600}
:root{--bg:#F3EEE4;--paper2:#EAE3D5;--ink:#1A1714;--mute:#6B6358;--line:#DCD3C2;--orange:#E2572B;--red:#D2452F;--green:#2F8F5B;--blue:#1A1714;--term:#1F1B17;--hl:#FFD84D}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1920px;overflow:hidden;background-color:var(--bg);background-image:radial-gradient(rgba(26,23,20,.12) 2px,transparent 2.3px);background-size:44px 44px;color:var(--ink);font-family:Inter,Cairo,sans-serif}
.ar{font-family:Cairo,Inter;direction:rtl} .mono{font-family:Mono,monospace}
#visroot{position:absolute;left:0;top:0;width:1080px;height:630px;transform-origin:50% 0}
.vis{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:70px 56px 20px;visibility:hidden}
.vis > *{zoom:1.35}
#card{position:absolute;left:0;width:1080px;bottom:-400px;overflow:hidden;z-index:2;box-shadow:0 -6px 40px rgba(70,50,25,.16)}
#faceimg{position:absolute;left:0;width:1080px;height:1920px;object-fit:cover;display:block}
#cutimg{position:absolute;left:0;width:1080px;height:528px;z-index:4;pointer-events:none}
#cap{position:absolute;left:50%;z-index:6;white-space:nowrap;transform-origin:50% 50%;visibility:hidden}
.splitcap{font-weight:900;font-size:92px;letter-spacing:-2px;color:var(--ink)}
.splitcap.ar{font-weight:800;font-size:90px;letter-spacing:0}
.fullcap{color:#fff;text-shadow:0 4px 30px #000a,0 2px 6px #0008;font-size:132px}
.fullcap.lat{font-family:Serif;font-style:italic;letter-spacing:-2px}
.fullcap.ar{font-family:Ruqaa;font-weight:700;font-size:118px}
#tag{position:absolute;top:30px;left:40px;z-index:7;font-family:Inter;font-weight:800;font-size:22px;color:var(--mute);letter-spacing:2px;text-transform:uppercase}
#prog{position:absolute;left:0;top:0;height:6px;background:var(--orange);z-index:7}
.term{background:var(--term);border:7px solid var(--orange);border-radius:30px;padding:22px 30px 26px;color:#F3EEE4;font-family:Mono;box-shadow:0 20px 50px rgba(70,50,25,.25)}
.term .dots{display:flex;gap:10px;margin-bottom:16px}.term .dots i{width:15px;height:15px;border-radius:50%}
.term .dots i:nth-child(1){background:#ff5f57}.term .dots i:nth-child(2){background:#febc2e}.term .dots i:nth-child(3){background:#28c840}
.k{color:#F2B35E}.n{color:#FFD84D}.c{color:#8F8676}
.card{background:#fff;border:2px solid var(--line);border-radius:24px;padding:20px 26px;box-shadow:0 10px 30px rgba(70,50,25,.08)}
.chip{display:inline-flex;align-items:center;gap:10px;padding:10px 22px;border-radius:999px;border:2px solid var(--line);background:#fff;font-weight:800;font-size:28px}
.row{display:flex;gap:18px;align-items:center;justify-content:center}.col{display:flex;flex-direction:column;gap:14px;align-items:center}
.small{font-size:22px;color:var(--mute)}.title{font-weight:900;font-size:58px;letter-spacing:-1.5px;text-align:center}.title.ar{font-weight:800}
table.t{border-collapse:separate;border-spacing:0;font-family:Mono;font-size:26px;background:#fff;border:2px solid var(--line);border-radius:18px;overflow:hidden}
table.t th{background:var(--paper2);padding:10px 22px;text-align:left;color:var(--mute)}table.t td{padding:8px 22px;border-top:1px solid #E6DECF}
.grid{display:grid;gap:6px}.grid i{display:block;height:30px;border-radius:6px;background:#fff;border:2px solid var(--line)}
@keyframes up{from{opacity:0;transform:translateY(34px)}to{opacity:1;transform:none}}
@keyframes pop{0%{opacity:0;transform:scale(.5)}70%{opacity:1;transform:scale(1.06)}100%{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes left{from{opacity:0;transform:translateX(-60px)}to{opacity:1;transform:none}}
@keyframes right{from{opacity:0;transform:translateX(60px)}to{opacity:1;transform:none}}
@keyframes draw{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
@keyframes drawr{from{clip-path:inset(0 0 0 100%)}to{clip-path:inset(0 0 0 0)}}
@keyframes drop{0%{opacity:0;transform:translateY(-50px)}70%{opacity:1;transform:translateY(5px)}100%{opacity:1;transform:none}}
@keyframes growx{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes hlk{to{border-color:var(--orange);box-shadow:0 0 0 5px #E2572B33}}
@keyframes dimk{to{opacity:.25}}
@keyframes badk{to{background:#F8E1DC;border-color:var(--red);color:var(--red)}}
@keyframes goodk{to{background:#E3F1E7;border-color:var(--green);color:var(--green)}}
@keyframes skipk{to{background:#F8E1DC;border-color:#E9A898}}
@keyframes takek{to{background:#D6EBDD;border-color:var(--green)}}
@keyframes glowk{to{background:#FFF1BF;border-color:var(--hl)}}
@keyframes shake{0%,100%{translate:0}25%{translate:-10px}50%{translate:9px}75%{translate:-5px}}
@keyframes slidey{from{translate:0 0}to{translate:0 var(--sy)}}
```

## 7. Render
- Before the full render, take 6-10 stills with `hf_wrap.py … --snapshot t1,t2,…` (Read `hf/snapshots/contact-sheet.jpg`) and check: the head never covers the keyword (move the image/card down if it does), nothing wider than 1080 px (`.vis > *` has zoom 1.35, so keep inner widths around 700 px), Arabic/English bidi reads right, numbers match the speech.
- Render with **HyperFrames** (never Remotion, never a Playwright screenshot loop): copy `scripts/hf_wrap.py` next to the page and run
  `python3 hf_wrap.py --page reel.html --out hf --size 1080x1920 --duration $DUR --fn seek --audio audio_cut.m4a --copy style.css engine.js marks.js fonts frames cuts --render out.mp4`
  (`$DUR` = the KEEP sum). The page keeps `window.REEL` inline; HyperFrames drives `seek(t)` frame by frame and muxes the voice. Use `--snapshot 0,4.2,12.5,…` (output seconds) for the contact sheet in the step above. See `references/hyperframes.md`. Run the render in the background.
- To fit chat delivery (30 MiB): 2-pass at ~3.1 Mbps for 70 s or ~2.15 Mbps for 100 s. Skip if the user says size is fine (then only save to his folder).
- Never `pkill -f` with a pattern that also matches your own shell command.

## 8. Deliver
- SendUserFile (30 MiB limit), then device_commit_files into his folder (e.g. `Videos/db_series/`).
- Summary in Egyptian Arabic: what was cut, what the visuals show, any factual slip in the speech, and a clear post / don't post verdict.
- Titles/descriptions on request: Arabic with English terms, a hook-question title, emoji bullets, hashtags. YouTube descriptions cannot contain `<` or `>`: use full-width `＞` / `＜` or words.