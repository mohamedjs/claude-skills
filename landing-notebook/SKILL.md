---
name: landing-notebook
description: "Build or restyle a product landing page in the Notebook design system, the same look as his videos (story-reel-notebook, tech reels): cream dotted paper, white paper cards with tape, ink text, one marker-orange accent, highlighter-yellow sweeps, yellow sticky notes, handwritten labels (Marhey/Caveat), and orange marker strokes that draw on as you scroll. Static HTML/CSS/JS, Arabic-first RTL with an English toggle, light + 'night paper' dark, ready for GitHub Pages. Use for 'اعمل لاندينج'، 'landing page'، 'صفحة للبروجكت'، 'غيّر شكل اللاندينج لستايلي', a product/portfolio/launch page, or when product-launch reaches its landing step."
---

# Landing page, Notebook style

The web version of the Notebook look used by the video skills (story-reel-notebook, tech reels). Colours
are the shared `references/notebook-palette.md`; this skill adds the web components. Reply in Egyptian
Arabic when the user writes Arabic.

## The look (keep it)

- **Paper:** `--paper #F3EEE4` with a 48 px dot grid, never pure white. Text `--ink #1A1714`, secondary `--mute`.
- **One accent:** `--marker #E2572B` (primary buttons, strokes, step numbers, icons in strips). Plus the
  highlighter `--hl #FFD84D` (sweep behind one or two key words, sticky notes, badges). No blue, neon, glow,
  glass, or gradient text. A product brand colour may replace `--marker` only.
- **Paper cards:** white, corners 6 px, warm shadow, optional tape strips (`<i class="tape tl|tr|top">`),
  a faint tilt (−1.5°…+1.5°) that straightens on hover. Media sits in a `.paper-frame` (white border).
- **Dark renders** (holograms, glowing art) sit on a `.plate` (dark `--term`) inside a paper frame, like a
  photo taped to the page. Footage and screenshots keep their own colours.
- **Handwriting** (`.hand`, `.kick`): section labels on a white tab turned −2°, small notes ("say “hi”"),
  captions under photos. One handwritten touch per section at most; headings stay in Ink (Tajawal/Inter 800).
- **Buttons:** ink border + hard 3 px ink offset shadow (paper-cut look); primary = marker fill.
- **Marker strokes** (`marks.js`): `data-mark="circle|circle-r|underline|scribble|box|cross|tick|arrow-r|arrow-l|arrow-d"`
  draws on the first time the element is in view (`data-mark-delay` ms). Use 3–6 on a page: circle the step
  numbers, underline the closing line, an arrow from a handwritten note to the main button, ✗ on a "before".
- **Highlighter:** `<em class="hl">word</em>` sweeps in on view (one per heading, at most).
- **Sticky note:** `.sticky` (+ `.r` for the other tilt), with `<i class="tape top"></i>`: a quote, a
  chat reply, the closing question. Never more than two in one viewport.
- **Night paper** (dark): same system, warm dark `#1C1915`; follows the OS, `data-theme="dark|light"` on
  `<html>` forces one. The highlighter keeps dark ink on yellow in both themes.

## Steps

1. **Read first.** If the project has a site, read all of it (HTML, CSS, JS, build script) and keep its
   structure, copy, i18n and logic (download detection, tabs…): restyle, don't rewrite. Otherwise copy
   `assets/starter/` to `site/`. Never put secrets on the page; check images/videos for tokens.
2. **Drop in the system:** copy `assets/notebook.css`, `assets/marks.js` and `assets/fonts/*` next to the
   page; link `notebook.css` before the page's own CSS and load `marks.js` with `defer`; add
   `class="no-js"` to `<html>`; `theme-color` `#F3EEE4`. Add the font licences (all OFL) to the site's NOTICE.
3. **Page CSS = only the product's pieces** (hero art, bento, galleries…) using the tokens; no hex outside
   `:root` except plate gradients. Class names from notebook.css: `.nav .nav-in .brand .links .nav-actions
   .btn(.primary .big .sm .ghost .block) .icon-btn .seg .tabs .kick(.l) .hand .hl .u .card(.soft) .tape
   .paper-frame .plate .sticky(.r) .pill .dot .chips .badge .feats .feat .ico .flow .step .num .cmd .copy
   .code .ticks .faq .foot .section .sub .lead .hint .row .wrap`.
4. **i18n:** Arabic-first RTL with an English toggle (starter `site.js`): strings in a dictionary,
   `data-i18n` / `data-i18n-html`. After any DOM text change call `window.nbScan?.(); window.nbRefit?.()`
   so new `.hl` spans animate and strokes re-fit. **Never put `data-mark` on an element whose text is
   replaced by i18n** (the stroke is a child and gets wiped): wrap it, `<span data-mark="underline"><span data-i18n="…">`.
5. **Check** in the browser pane (serve the built folder with `python3 -m http.server`): desktop 1280 and
   375 px, Arabic and English, light and dark (`resize_window` colorScheme). At 375 px
   `document.documentElement.scrollWidth === clientWidth`. Strokes and sweeps animate (≈1 s): wait before a
   screenshot. Look at every section, not just the hero.
6. **Deploy** only on his yes: for a plain static site use `assets/pages-static.yml`; with a build step
   use the product-launch skill's `assets/pages-workflow.yml` and its `references/landing-page.md` (repo
   visibility, secret scan, live-URL checks).

## Files

- `assets/notebook.css`: tokens (light + night paper), fonts, every component above.
- `assets/marks.js`: marker strokes + highlighter on scroll; `window.nbScan()`, `window.nbRefit()`.
- `assets/fonts/`: Tajawal Arabic 500/800, Inter 400/800, Marhey (Arabic hand), Caveat (Latin hand).
  Every script uses the same weight ranges (400–600, 700–900); mixing ranges makes Chrome skip a face.
- `assets/starter/`: a complete one-page skeleton (hero with sticky + framed visual, video, 3 steps,
  features, FAQ, final call, footer) with AR/EN and theme toggle. Replace copy and media.
- `assets/pages-static.yml`: GitHub Pages workflow that uploads `site/` as is.
- `references/notebook-palette.md`: the shared colour system (same file in every video skill).
