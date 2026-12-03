---
name: blender-3d-explainer
description: >-
  Build 3D Blender 5.2 explainer videos, narrated visual walkthroughs, spatial demonstrations, and interactive
  Three.js 3D scenes. Covers end-to-end script-to-scene synchronization (paired with gemini-tts-video),
  procedural 3D stage & explainer asset generation in Blender Python (bmesh), smooth Catmull-Rom camera paths,
  keyframed animation sequences (pop-ins, highlights, cutaways, data flows, style swaps), Cycles OptiX GPU rendering,
  ffmpeg MP4 encoding, and Draco GLB + Three.js interactive web previews.
  ALWAYS trigger this skill whenever the user asks to: make a 3D explainer video in Blender ("فيديو شرح 3D",
  "اشرحها في بلندر", "اعمل سيناريو 3D", "blender explainer"), build a 3D environment/stage to explain an idea or
  concept, write explainer scripts for a 3D project, reuse or modify your existing .blend scenes,
  or hand off 3D work between Claude and Gemini (Antigravity). Works identically for both Claude and Antigravity
  from ~/.claude/skills/blender-3d-explainer/.
---

# Blender 3D Explainer Video & Asset Pipeline

Shared engineering blueprint for **Claude** and **Gemini (Antigravity)** to collaborate on:
1. **Narrated 3D Explainer Videos** built programmatically in Blender 5.2 LTS (Cycles OptiX GPU) and synced frame-for-frame to Egyptian Arabic or English voice-overs.
2. **Interactive web models** of the same scenes (Draco GLB + Three.js on GitHub Pages).

---

## Quick Orientation (Read Before Touching Anything)

| Resource | Path | When to Read |
|---|---|---|
| **Blender 5.2 Code & Animation Patterns** | [references/blender52-patterns.md](references/blender52-patterns.md) | Whenever writing Blender Python scripts (OptiX GPU setup, Blender 5.2 API differences, Catmull-Rom camera paths, animation primitives, Draco GLB export). |
| **Voice-to-Frame Sync Planner** | [scripts/storyboard_to_blender_plan.py](scripts/storyboard_to_blender_plan.py) | Run to convert `lines.json` (from `gemini-tts-video`) or a beat sheet into exact Blender frame numbers (`shot_plan.json`). |

### Environment
- **Blender binary:** `blender` on your `PATH` (tested with **Blender 5.2.2 LTS**). Run headless via `blender -b --python-exit-code 1 -P script.py`.
- **GPU:** an NVIDIA card: use **Cycles + OptiX GPU + OptiX Denoiser + AgX Filmic** (without one, fall back to Eevee or Cycles CPU).
- **Python PIL rule:** Blender's bundled Python does **not** ship Pillow (`PIL`). Always generate 2D textures, callout cards, UI screens, or Arabic/English labels using **system `python3`** (with Pillow) first, save PNGs to `textures/`, then pack them inside Blender.
- **Workspace root:** one folder per project, e.g. `~/videos/explainers/<slug>/`.

---

## Core Architecture: 6-Stage Explainer Video Pipeline

Follow the **Voice-First, 3D-Second** rule (aligned with `~/.claude/skills/gemini-tts-video/SKILL.md`): never stretch or freeze 3D footage to fit speech.

```
1. Script & Beat Sheet  ──►  2. Voice-Over & Timing  ──►  3. Frame-Exact Shot Plan
   (<slug>_voice.json)          (gemini-tts-video →           (storyboard_to_blender_plan.py
                                 vo.wav + lines.json)          → shot_plan.json)
                                                                      │
6. Interactive 3D (opt) ◄──  5. Render, QA & Mix     ◄──  4. Build & Animate in Blender 5.2
   (Draco GLB + Three.js        (Cycles OptiX PNGs →          (Stage + Explainer Props +
    + GitHub Pages)              Contact Sheet → ffmpeg        Catmull-Rom Cam + Keyframes)
                                 MP4 + -16 LUFS Audio)
```

---

### Stage 1 — Script & Beat Sheet (`<slug>_voice.json` + `<slug>_beats.json`)
Write one visual beat per spoken line. Keep each beat atomic (1 clear concept = 1 camera move + 1 3D visual action).

```json
[
  {
    "id": "hook",
    "text": "تخيل لو أوضتك كلها تتحول لاستوديو تصوير من غير ما تكسر حيطة واحدة",
    "shot_type": "wide_glide",
    "focus_target": "DeskSetup_Root",
    "action": "pop_in_style1",
    "overlay_card": "استوديو بدون تكسير"
  }
]
```

**Script rules:**
- Match what is on screen at the exact moment it appears (never mention a prop or highlight before it enters frame).
- Keep the hook line ≤ 1.5 s so the opening 3D reveal hits immediately.
- For Egyptian Arabic: natural spoken colloquial, no tashkeel, spell technical terms clearly.

---

### Stage 2 — Voice-Over & Line Timings (Optional if silent visual)
Use the **`gemini-tts-video`** skill (`~/.claude/skills/gemini-tts-video/SKILL.md`):
- Record ONE take in Google AI Studio (`Charon` voice) → clean silences → run `voice.py` to produce `vo.wav` and `lines.json` (`[{"id", "start", "end", "text"}, ...]`).
- **Audio rules:** Voice at `-16 LUFS`, optional subtle SFX/whooshes ≥ 16 LU below voice, **no background music**.

---

### Stage 3 — Script-to-Scene Synchronization (`shot_plan.json`)
Run the bundled deterministic planner to convert `lines.json` (or manual durations in `beats.json`) into exact Blender frame numbers with `-0.10 s` visual lead time (every visual change begins 0.1 s *before* its spoken line):

```bash
python3 ~/.claude/skills/blender-3d-explainer/scripts/storyboard_to_blender_plan.py \
  --beats <dir>/beats.json \
  --lines <dir>/lines.json \
  --fps 24 \
  --lead 0.10 \
  --tail 1.30 \
  --out <dir>/shot_plan.json
```

Use `--fps 24` (or `30`) for cinematic Cycles OptiX renders (on an entry-level RTX laptop GPU: ~0.07 s/frame at 1280×720, 28–32 samples), or `--fps 60` for Eevee / crisp motion-graphics cuts.

---

### Stage 4 — Build 3D Environment, Explainer Props & Animation Sequences
Read [references/blender52-patterns.md](references/blender52-patterns.md) for copy-pasteable Blender 5.2 code.

1. **Choose or Build the 3D Stage:**
   - **Reuse an existing scene:** Load one of your `.blend` rooms and append explainer props.
   - **Build a custom 3D explainer stage:** Construct a clean architectural room, desk studio, abstract architectural diorama, or floating technical stage using pure `bmesh` + packed Pillow textures.
   - **Naming convention:** Group every logical unit under a named Empty root (`<Unit>_Root`, e.g., `DeskSetup_Root`, `Explainer_Diagram_Root`, `Step01_Callout_Root`) so both Blender animation loops and Three.js can animate/toggle them cleanly.

2. **Generate 2D Explainer Textures (System Python + Pillow first):**
   - Render crisp screen UIs, Arabic/English callout cards (use `arabic-reshaper` + `python-bidi` if available, or pre-rendered PNGs), diagrams, and glowing neon labels into `textures/`.
   - Apply them to UV planes with `Emission Strength` (1.2–3.5) so they stay readable under cinematic lighting.

3. **Standard Explainer Animation Primitives (keyframe from `shot_plan.json`):**
   - **`pop_in`**: Scale `0.001 → 1.08 → 1.0` over 10–14 frames (overshoot ease-out) right at `beat.visual_start_frame`.
   - **`rise_fade` / `drop_in`**: Translate Z `-0.25 → 0` with `smootherstep` while scaling `0.01 → 1.0`.
   - **`highlight_pulse`**: Animate a material's `Emission Strength` (`0.0 → 4.5 → 1.2`) or toggle a spotlight/halo ring around the explained object.
   - **`path_flow`**: Animate glowing spheres or bevel-factor (`bevel_factor_end: 0.0 → 1.0`) along a 3D `CURVE` spline to visualize connections, data flow, or sightlines (e.g., camera-to-subject sightline or light bounce!).
   - **`style_swap`**: Toggle visibility (`hide_render = True/False`) cleanly on frame boundaries between variant roots (`Style1_*`, `Style2_*`, `Style3_*`) accompanied by a camera wipe or flash.
   - **`cutaway`**: Slide or hide a front wall / roof panel (`Wall_Front`, `Ceiling`) for dollhouse top-down explanations.

4. **Camera Paths (Never Jittery, Never Linear):**
   - Define `pos_pts` (camera positions) and `tgt_pts` (look-at targets) as `Vector` lists per shot or across the whole sequence.
   - Evaluate with **Catmull-Rom spline + `smootherstep(u)`** per frame (`aim_camera(cam, target)`), keeping lens `22–35mm` for interiors and `35–50mm` for hero prop close-ups.
   - Enable physical DoF (`cdata.dof.use_dof = True`, `aperture_fstop = 2.8–4.0`) dynamically focused on `focus_distance = (target - cam.location).length`.

---

### Stage 5 — Render, Visual Verification & Final Encode
1. **Verify 2–3 key frames FIRST** (1024×768 JPEG, 32–48 samples) and inspect them visually with `read_file` before committing to a full frame sequence. Check for: wall clipping, backwards doors/normals, unreadable text, dark exposure, or occluded subjects.
2. **Full sequence render** with Cycles OptiX GPU (`use_persistent_data = True`, `use_adaptive_sampling = True`, `denoiser = 'OPTIX'`, `samples = 28–40`).
   - Output `1280×720` (16:9 horizontal explainer) or `1080×1920` (9:16 vertical reel).
3. **Contact-sheet QA** (pick 1 frame from the middle of each beat to verify timing & framing).
4. **Encode + Audio Mix (ffmpeg):**
   ```bash
   # Video-only master
   ffmpeg -y -framerate 24 -i frames/frame_%04d.png \
     -c:v libx264 -profile:v high -crf 16 -pix_fmt yuv420p -movflags +faststart out_silent.mp4

   # Mux with cleaned Gemini TTS voice-over (offset 0.05s, -16 LUFS voice, no music)
   ffmpeg -y -i out_silent.mp4 -itsoffset 0.05 -i vo.wav \
     -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 \
     -shortest -movflags +faststart out_final.mp4
   ```

---

### Stage 6 — Optional Interactive 3D Web Showcase (Three.js + GitHub Pages)
Whenever the user wants to explore, rotate, toggle styles, or drag furniture online from phone/desktop:
1. Export one **Draco-compressed GLB** (`export_yup=True`, `export_draco_mesh_compression_level=6`, `export_lights=False`, `export_cameras=False`) into your showcase site's `models/` folder.
2. Remember **Blender → Three.js coordinate conversion**: Blender `(x, y, z)` maps to Three.js `(x, z, -y)`!
3. Add or update an HTML5 ES-module Three.js viewer (using `OrbitControls`, `GLTFLoader`, `DRACOLoader`, `RoomEnvironment`) and verify JS syntax with `node --check` + DOM ID check before pushing to your GitHub Pages repo (keep `.nojekyll` in it).

---

## Claude ↔ Antigravity Collaboration Protocol

When both AIs work on the same 3D explainer project:
- **Shared state lives on disk** inside the project folder (e.g., `~/videos/explainers/<slug>/`):
  - `beats.json` — human + AI readable script, beats, camera intent, and visual actions
  - `vo.wav` + `lines.json` — recorded voice-over & measured timings
  - `shot_plan.json` — deterministic frame schedule produced by `storyboard_to_blender_plan.py`
  - `build_scene.py` — reproducible Blender 5.2 scene builder (never rely on manual GUI-only `.blend` edits!)
  - `render_explainer.py` — reads `shot_plan.json` and renders Cycles OptiX frames + encodes MP4
- **Role split:**
  - Either AI can draft the Egyptian Arabic/English script, `beats.json`, Pillow texture generators, `build_scene.py`, `render_explainer.py`, and Three.js viewers.
  - Always save scripts cleanly and verify renders visually before marking a beat complete so the other AI can pick up mid-pipeline with zero guesswork.
