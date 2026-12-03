// Reel engine (HyperFrames edition of the old Remotion kit). Deterministic: window.seek(t) draws OUTPUT
// time t. Every authored time (data-s, data-at, caps, modes…) is in SOURCE seconds and goes through M(t).
// HyperFrames calls seek(t) on every frame through hf_wrap.py's clock; nothing here plays in real time.
const R = window.REEL, KEEP = R.keep;
function M(t) { let off = 0; for (const [s, e] of KEEP) { if (t < s) return off; if (t <= e) return off + (t - s); off += e - s; } return off; }
function Minv(t) { let off = 0; for (const [s, e] of KEEP) { const d = e - s; if (t <= off + d) return s + (t - off); off += d; } return KEEP[KEEP.length - 1][1]; }
const DUR = KEEP.reduce((a, [s, e]) => a + e - s, 0); window.DUR = DUR;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const easeOut = x => 1 - Math.pow(1 - clamp(x), 3);
// closed-form damped spring 0 → 1 (what Remotion's spring() gave), lt in seconds
function spring(lt, damping = 12, stiffness = 170, mass = .7) {
  if (lt <= 0) return 0;
  const w0 = Math.sqrt(stiffness / mass), z = damping / (2 * Math.sqrt(stiffness * mass));
  if (z >= 1) return 1 - Math.exp(-w0 * lt) * (1 + w0 * lt);
  const wd = w0 * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w0 * lt) * (Math.cos(wd * lt) + (z * w0 / wd) * Math.sin(wd * lt));
}
const mix = (a, b, p) => a + (b - a) * p;
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mixc = (a, b, p) => { const A = hex(a), B = hex(b); return `rgb(${A.map((v, i) => Math.round(mix(v, B[i], p))).join(',')})`; };
const isAr = s => /[؀-ۿ]/.test(s);

// Notebook palette (references/notebook-palette.md) for the colour effects
const BASE = { bg: '#ffffff', border: '#dcd3c2', color: '#1a1714' };
const FXC = { good: { bg: '#e3f1e7', border: '#2f8f5b', color: '#2f8f5b' }, bad: { bg: '#f8e1dc', border: '#d2452f', color: '#d2452f' },
  skip: { bg: '#f8e1dc', border: '#e9a898' }, take: { bg: '#d6ebdd', border: '#2f8f5b' }, glow: { bg: '#fff1bf', border: '#ffd84d' }, hl: { border: '#e2572b' } };
const FXK = ['good', 'bad', 'hl', 'dim', 'glow', 'take', 'skip', 'shake'];

// ---- visuals: <div class="vis" data-s data-e data-enter="fade|slide|wipe|flip"> ----
const visuals = [...document.querySelectorAll('.vis')].map(el => ({ el, s: M(+el.dataset.s), e: M(+el.dataset.e), enter: el.dataset.enter || 'fade', full: 'full' in el.dataset }));
const els = [...document.querySelectorAll('.vis [data-at], .vis [data-good], .vis [data-bad], .vis [data-hl], .vis [data-dim], .vis [data-glow], .vis [data-take], .vis [data-skip], .vis [data-shake]')]
  .map(el => {
    const cs = getComputedStyle(el), base = { bg: el.dataset.bg || BASE.bg, border: el.dataset.border || BASE.border, color: el.dataset.color || BASE.color };
    if (el.classList.contains('term')) Object.assign(base, { bg: '#1f1b17', border: '#e2572b', color: '#f3eee4' });
    const fx = FXK.filter(k => el.dataset[k] !== undefined).map(k => [k, M(+el.dataset[k])]).sort((a, b) => a[1] - b[1]);
    const act = ['pulse','mark','strike','stamp'].some(c => el.classList.contains(c));
    return { el, at: el.dataset.at !== undefined && !act ? M(+el.dataset.at) : null, anim: el.dataset.anim || 'pop', fx, base, colored: fx.some(([k]) => FXC[k]) };
  });
// text actions
const types = [...document.querySelectorAll('.type')].map(el => { const txt = Array.from(el.textContent); el.textContent = ''; return { el, txt, t0: M(+el.dataset.t0), t1: M(+el.dataset.t1) }; });
const strikes = [...document.querySelectorAll('.strike')].map(el => {
  const old = el.innerHTML; el.innerHTML = `<span class="s-old">${old}<span class="s-line"></span></span>` + (el.dataset.to ? `<span class="s-new">${el.dataset.to}</span>` : '');
  return { el, at: M(+el.dataset.at), old: el.querySelector('.s-old'), line: el.querySelector('.s-line'), nw: el.querySelector('.s-new') };
});
const marks = [...document.querySelectorAll('.mark')].map(el => ({ el, at: M(+el.dataset.at) }));
const stamps = [...document.querySelectorAll('.stamp')].map(el => ({ el, at: M(+el.dataset.at), rot: +(el.dataset.rot || -8) }));
const pulses = [...document.querySelectorAll('.pulse')].map(el => ({ el, at: M(+el.dataset.at), n: +(el.dataset.n || 2) }));
const counts = [...document.querySelectorAll('.count')].map(el => ({ el, t0: M(+el.dataset.t0), t1: M(+el.dataset.t1), from: +el.dataset.from, to: +el.dataset.to }));

// ---- layout modes ----
const modes = R.modes.map(([t, m]) => [M(t), m]);
const SP = R.split || { it: 700, ct: 1090 };
const L = { split: { it: SP.it, ct: SP.ct, r: 58, vy: 0, vs: 1, vo: 1 }, full: { it: 0, ct: 0, r: 0, vy: 0, vs: 1, vo: 0 }, off: { it: 2300, ct: 2700, r: 58, vy: 430, vs: 1.32, vo: 1 } };
function layoutAt(t) { let i = 0; for (let k = 0; k < modes.length; k++) if (modes[k][0] <= t) i = k;
  const cur = L[modes[i][1]], prev = i > 0 ? L[modes[i - 1][1]] : cur, p = ease(clamp((t - modes[i][0]) / .42)), o = {};
  for (const k in cur) o[k] = prev[k] + (cur[k] - prev[k]) * p; o.mode = modes[i][1]; return o; }
const caps = R.caps.map(([t, txt, d]) => ({ t: M(t), txt, u: M(t) + (d || 1.5) })); for (let i = 0; i < caps.length - 1; i++) caps[i].u = Math.min(caps[i].u, caps[i + 1].t);
if (window.initMarks) window.initMarks(M);
const $ = id => document.getElementById(id);
const card = $('card'), img = $('faceimg'), cut = $('cutimg'), vis = $('visroot'), capEl = $('cap'), prog = $('prog');

const _imgs = new Map();
async function loadImg(url) {
  let im = _imgs.get(url);
  if (!im) { im = new Image(); im.decoding = 'sync'; im.src = url; _imgs.set(url, im); if (_imgs.size > 90) _imgs.delete(_imgs.keys().next().value); }
  for (let i = 0; i < 3; i++) { try { await im.decode(); return true; } catch (e) {
    if (im.complete && im.naturalWidth) return true;
    await new Promise(r => setTimeout(r, 30)); im = new Image(); im.src = url + (i ? '' : ''); _imgs.set(url, im); } }
  return im.complete && im.naturalWidth > 0;
}
window.seek = async function (t) {
  const lo = layoutAt(t);
  card.style.top = lo.ct + 'px'; card.style.borderRadius = `${lo.r}px ${lo.r}px 0 0`; img.style.top = (lo.it - lo.ct) + 'px';
  cut.style.top = lo.it + 'px'; cut.style.opacity = (lo.ct - lo.it > 25) ? 1 : 0;
  const fullOn = visuals.some(v => v.full && t >= v.s - .01 && t < v.e + .35); vis.style.opacity = fullOn ? 1 : lo.vo; vis.style.zIndex = fullOn ? 5 : ''; vis.style.transform = `translateY(${lo.vy}px) scale(${lo.vs})`;
  const fr = Math.min(R.nframes, Math.max(1, Math.round(Minv(t) * 30) + 1)), n5 = String(fr).padStart(5, '0');
  // face + cutout: real <video> clips that HyperFrames seeks frame-accurately (image fallback kept for old projects)
  if (img.tagName === 'IMG') {
    const fr = Math.min(R.nframes, Math.max(1, Math.round(Minv(t) * 30) + 1)), n5 = String(fr).padStart(5, '0');
    const src = `${R.frames}/${n5}.jpg`, csrc = `${R.cuts}/${n5}.webp`;
    const [okF, okC] = await Promise.all([loadImg(src), loadImg(csrc)]);
    if (okF && img.getAttribute('src') !== src) { img.setAttribute('src', src); try { await img.decode(); } catch (e) {} }
    if (okC) { if (cut.getAttribute('src') !== csrc) { cut.setAttribute('src', csrc); try { await cut.decode(); } catch (e) {} } }
    else cut.style.visibility = 'hidden';
  }

  // visuals with their scene transition (10 frames)
  for (const v of visuals) {
    const on = t >= v.s - .01 && t < v.e + .35; v.el.style.visibility = on ? 'visible' : 'hidden'; if (!on) continue;
    const fin = clamp((t - v.s) / .33), fout = clamp((v.e + .35 - t) / .35), k = easeOut(fin);
    let tr = '', clip = 'none', op = Math.min(1, fout);
    if (v.enter === 'slide') tr = `translateX(${(1 - k) * 1080}px)`;
    else if (v.enter === 'wipe') clip = `inset(0 ${(1 - k) * 100}% 0 0)`;
    else if (v.enter === 'none') { /* at rest from its first frame */ }
    else if (v.enter === 'flip') tr = `perspective(1600px) rotateY(${(1 - k) * 90}deg)`;
    else { op = Math.min(fin, fout); tr = `translateY(${(1 - fin) * 30 - (1 - fout) * 30}px)`; }
    v.el.style.opacity = op; v.el.style.transform = tr; v.el.style.clipPath = clip;
  }
  // element entries + colour / emphasis effects
  for (const x of els) {
    const s = x.el.style, tr = [];
    if (x.at !== null) {
      const lt = t - x.at, e = easeOut(lt / .65);
      s.opacity = ''; s.clipPath = '';
      if (x.anim === 'pop') { s.opacity = clamp(lt / .15); tr.push(`scale(${mix(.5, 1, spring(lt))})`); }
      else if (x.anim === 'drop') { s.opacity = clamp(lt / .15); tr.push(`translateY(${mix(-50, 0, spring(lt, 11, 100, 1))}px)`); }
      else if (x.anim === 'up') { s.opacity = e; tr.push(`translateY(${(1 - e) * 34}px)`); }
      else if (x.anim === 'left') { s.opacity = e; tr.push(`translateX(${(1 - e) * -60}px)`); }
      else if (x.anim === 'right') { s.opacity = e; tr.push(`translateX(${(1 - e) * 60}px)`); }
      else if (x.anim === 'fade') s.opacity = e;
      else if (x.anim === 'draw') s.clipPath = `inset(0 ${(1 - easeOut(lt / .9)) * 100}% 0 0)`;
      else if (x.anim === 'drawr') s.clipPath = `inset(0 0 0 ${(1 - easeOut(lt / .9)) * 100}%)`;
      else if (x.anim === 'growx') { tr.push(`scaleX(${easeOut(lt / .9)})`); s.transformOrigin = '0 50%'; }
    }
    let bg = x.base.bg, border = x.base.border, color = x.base.color, touched = false, glowSh = '';
    for (const [k, at] of x.fx) {
      const p = clamp((t - at) / .4); if (p <= 0) continue; touched = true;
      if (k === 'dim') { s.opacity = (s.opacity === '' ? 1 : +s.opacity) * mix(1, .25, p); continue; }
      if (k === 'shake') { const lt = t - at; if (lt < .5) tr.push(`translateX(${Math.sin(lt * 40) * 10 * (1 - lt / .5)}px)`); continue; }
      const c = FXC[k]; if (c.bg) bg = mixc(bg.startsWith('#') ? bg : BASE.bg, c.bg, p); if (c.border) border = mixc(border.startsWith('#') ? border : BASE.border, c.border, p);
      if (c.color) color = mixc(color.startsWith('#') ? color : BASE.color, c.color, p);
      if (k === 'hl') glowSh = `0 0 0 ${5 * p}px #e2572b33`;
    }
    if (touched && x.colored) { s.background = bg; s.borderColor = border; s.color = color; if (glowSh) s.boxShadow = glowSh; }
    s.transform = tr.join(' ');
  }
  // text actions
  for (const k of types) { const p = clamp((t - k.t0) / Math.max(.01, k.t1 - k.t0)); k.el.innerHTML = k.txt.slice(0, Math.round(k.txt.length * p)).join('') + `<span style="opacity:${p > 0 && p < 1 ? 1 : 0}">▌</span>`; }
  for (const k of strikes) { const lt = t - k.at, p = easeOut(lt / .3); k.old.style.opacity = mix(1, .45, p); k.line.style.transform = `scaleX(${p})`;
    if (k.nw) { k.nw.style.opacity = clamp((lt - .3) / .12); k.nw.style.transform = `scale(${mix(.4, 1, spring(lt - .3, 11, 180, .7))})`; } }
  for (const k of marks) k.el.style.backgroundSize = `${easeOut((t - k.at) / .35) * 100}% 62%`;
  for (const k of stamps) { const lt = t - k.at; k.el.style.opacity = clamp(lt / .08); k.el.style.transform = `rotate(${k.rot}deg) scale(${mix(2.6, 1, spring(lt, 9, 220, .6))})`; }
  for (const k of pulses) { const lt = t - k.at; k.el.style.transform = `scale(${lt > 0 && lt < k.n * .4 ? 1 + .14 * Math.abs(Math.sin(lt / .4 * Math.PI)) : 1})`; }
  for (const k of counts) { const p = clamp((t - k.t0) / Math.max(.01, k.t1 - k.t0)); k.el.textContent = Math.round(k.from + (k.to - k.from) * (1 - Math.pow(1 - p, 3))).toLocaleString('en-US', { useGrouping: k.el.dataset.group !== 'off' }); }

  // keyword caption: spring pop
  let c = null; for (const k of caps) if (t >= k.t && t < k.u) c = k;
  if (c) { capEl.style.visibility = 'visible'; const lt = t - c.t; capEl.style.opacity = clamp(lt / .12);
    capEl.style.transform = `translateX(-50%) scale(${mix(.82, 1, spring(lt, 13, 220, .6))})`;
    if (capEl.dataset.txt !== c.txt) { capEl.dataset.txt = c.txt; capEl.textContent = c.txt; }
    capEl.className = (lo.mode === 'full' ? 'fullcap ' : 'splitcap ') + (isAr(c.txt) ? 'ar' : 'lat');
    capEl.style.top = lo.mode === 'full' ? '1230px' : (lo.mode === 'off' ? '1640px' : '628px'); }
  else capEl.style.visibility = 'hidden';
  if (window.drawMarks) window.drawMarks(t);
  prog.style.width = (t / DUR * 100) + '%';
  return true;
};
window.ready = document.fonts.ready.then(async () => { await seek(0); return true; });
