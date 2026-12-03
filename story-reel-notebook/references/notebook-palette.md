# Notebook palette (shared by all the video skills)

One colour system for every video skill. Each skill keeps its **own design system**: layouts, shapes,
fonts, motion and rhythm. Only the colours below change.

## Tokens

| Token | Hex | Use |
|---|---|---|
| `--paper` (bg) | `#F3EEE4` | the background: warm cream, never pure white |
| `--paper-2` | `#EAE3D5` | table headers, second surface, pressed states |
| dot grid | `rgba(26,23,20,.12)` dots, 2 px, every 44–56 px | texture on the paper (CSS `radial-gradient`, static) |
| `--card` | `#FFFFFF` (reels) / `#FBF8F2` (clay cards) | cards, chips, boxes, caption strips |
| `--ink` | `#1A1714` | all text, dark pills, node icons |
| `--mute` (dim) | `#6B6358` | secondary text, tags, labels |
| `--line` | `#DCD3C2` | borders, dividers, idle edges (`#CFC6B4` for diagram edges) |
| `--marker` | `#E2572B` | the one accent: arrows, highlights, flow, progress bar, terminal border, active node |
| `--hl` | `#FFD84D` | highlighter yellow: spoken word, code highlight, sticky notes, "glow" |
| `--good` | `#2F8F5B` | ✓, success, "take" |
| `--bad` | `#D2452F` | ✗, errors, "skip", strike-through |
| `--term` | `#1F1B17` | code / terminal cards (text `#F3EEE4`; keywords `#F2B35E`, numbers `#FFD84D`, comments `#8F8676`) |
| shadow | `rgba(70,50,25,.18)` soft, `rgba(70,50,25,.32)` deep | warm shadows only, never pure black |

Tints for state fills: good `#E3F1E7`, bad `#F8E1DC`, hl `#FFF1BF`, marker `#FBE3D8`.

## Rules

- The background is the cream paper (with the dot grid) in every layout that shows a background.
  Footage keeps its own colours. His purple room light stays as filmed: it is the warm contrast.
- One accent (`--marker`) plus the highlighter (`--hl`). No blue, no neon, no glow, no gradients on text.
- Text on paper is `--ink`. Text over footage (a full-screen word over his face) stays white with a
  soft dark shadow, or sits on a white card/strip.
- Product brand colours (a `brand` block in a storyboard) may replace `--marker` only. Paper and ink stay.
- **Tech reels (tech-reel-classic, tech-reel-hyperframes):** he stays exactly as filmed. His real room (purple
  light, lamp) fills the rounded card, his head pops out over the card's top edge onto the cream paper,
  and the keyword and visual sit above him. What changes is only around him: cream paper with dots,
  ink text, orange marker strokes that draw on (`data-mark`, see the skill), the yellow highlighter.
- **Story reels (story-reel-notebook):** the other reel style. He sits inside a tilted white paper card
  (no cutout, by design), screens on paper cards above him, sticky notes, handwritten labels, marker strokes.
- Hand-drawn touches (marker strokes, a white paper caption strip, a yellow sticky note) belong to the
  reels. Don't add them to the clay explainers unless asked.
- **Landing pages (landing-notebook):** the same paper, ink, marker and highlighter on the web: paper cards with tape,
  sticky notes, handwritten section labels, marker strokes that draw on scroll, a warm "night paper" dark theme.
