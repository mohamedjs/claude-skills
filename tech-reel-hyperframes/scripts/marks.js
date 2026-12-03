// Hand-drawn marker strokes (Notebook look). Put data-mark on any element inside a .vis:
//   data-mark="circle|underline|box|cross|tick|arrow-l|arrow-r|arrow-d"   data-mark-at="SOURCE seconds"
//   optional data-mark-color (default the marker orange #E2572B)
// The stroke draws on in ~0.5 s and stays while the visual is on screen. Deterministic: call
// window.drawMarks(t) from seek(t) with OUTPUT time; M() maps source → output.
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  // shapes in a 100×100 box; the box is the element's size plus a margin, so strokes overshoot a little
  const SHAPES = {
    circle: ['M 52 4 C 82 3 99 22 97 50 C 95 80 72 97 46 96 C 18 94 2 74 4 48 C 6 22 26 6 58 8'],
    underline: ['M 2 88 C 30 93 66 91 98 84'],
    box: ['M 3 6 L 97 4 L 96 95 L 4 96 Z'],
    cross: ['M 8 10 C 35 38 62 64 92 90', 'M 92 8 C 66 36 36 64 8 92'],
    tick: ['M 12 54 L 40 82 L 92 14'],
    'arrow-r': ['M 2 50 C 30 30 60 34 92 50', 'M 92 50 L 74 34', 'M 92 50 L 72 64'],
    'arrow-l': ['M 98 50 C 70 30 40 34 8 50', 'M 8 50 L 26 34', 'M 8 50 L 28 64'],
    'arrow-d': ['M 50 2 C 34 30 36 60 50 92', 'M 50 92 L 34 72', 'M 50 92 L 66 74'],
  };
  const MARGIN = { circle: [.18, .38], box: [.08, .16], underline: [.04, 0], cross: [.05, .08], tick: [.05, .08] };
  const list = [];
  window.initMarks = function (M) {
    for (const el of document.querySelectorAll('.vis [data-mark]')) {
      const shape = el.dataset.mark, d = SHAPES[shape]; if (!d) continue;
      if (getComputedStyle(el).position === 'static') el.style.position = 'relative';
      const [mx, my] = MARGIN[shape] || [0, 0];
      const svg = document.createElementNS(NS, 'svg');
      Object.assign(svg.style, { position: 'absolute', overflow: 'visible', pointerEvents: 'none', zIndex: 3 });
      const paths = d.map(() => { const p = document.createElementNS(NS, 'path');
        Object.assign(p.style, { fill: 'none', stroke: el.dataset.markColor || '#E2572B', strokeWidth: '6', strokeLinecap: 'round', strokeLinejoin: 'round', opacity: 0 });
        svg.appendChild(p); return p; });
      el.appendChild(svg);
      list.push({ el, shape, d, mx, my, svg, at: M(+el.dataset.markAt), paths, key: '' });
    }
  };
  // measured on every frame from the element's current size (its text may still be counting or typing),
  // so the stroke fits what is on screen; the shape is scaled to pixels so it draws as one line
  function fit(m) {
    const ow = m.el.offsetWidth, oh = m.el.offsetHeight, key = ow + 'x' + oh; if (key === m.key) return; m.key = key;
    const W = ow * (1 + 2 * m.mx), H = m.shape === 'underline' ? oh * .4 : oh * (1 + 2 * m.my);
    m.svg.setAttribute('viewBox', `0 0 ${W} ${H}`); m.svg.setAttribute('width', W); m.svg.setAttribute('height', H);
    m.svg.style.left = `${-m.mx * ow}px`; m.svg.style.top = m.shape === 'underline' ? `${oh * .78}px` : `${-m.my * oh}px`;
    m.paths.forEach((p, i) => { let n = 0; p.setAttribute('d', m.d[i].replace(/-?\d+(\.\d+)?/g, v => ((n++ % 2 ? H : W) * (+v) / 100).toFixed(1)));
      p._L = p.getTotalLength() + 2; p.style.strokeDasharray = `${p._L} ${p._L}`; });
  }
  window.drawMarks = function (t) {
    for (const m of list) {
      if (t < m.at - .02) { m.paths.forEach(p => { p.style.opacity = 0; }); continue; }
      fit(m);
      m.paths.forEach((p, i) => {
        const k = Math.max(0, Math.min(1, (t - m.at - i * .18) / (i ? .16 : .5))), e = 1 - Math.pow(1 - k, 3);
        p.style.strokeDashoffset = p._L * (1 - e); p.style.opacity = k > 0 ? 1 : 0;
      });
    }
  };
})();
