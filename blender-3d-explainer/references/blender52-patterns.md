# Blender 5.2 LTS & Explainer Animation Patterns

Verified production patterns for **Blender 5.2.2 LTS** on an **NVIDIA RTX laptop GPU (OptiX)**.

---

## 1. Blender 5.2 API Gotchas (Avoid Breaking Scripts!)

1. **Compositor Setup (Blender 5.x):**
   - `scene.use_nodes` is deprecated/replaced by `scene.compositing_node_group`.
   - `CompositorNodeGlare` uses **socket inputs**, NOT legacy object attributes:
     ```python
     glare = nt.nodes.new("CompositorNodeGlare")
     glare.inputs["Type"].default_value = "Fog Glow"
     glare.inputs["Threshold"].default_value = 1.2
     glare.inputs["Strength"].default_value = 0.35
     glare.inputs["Size"].default_value = 7
     ```
2. **No Pillow (`PIL`) Inside Blender's Python:**
   - Generate all 2D textures (UI screens, Arabic/English callout cards, diagrams, charts, labels) in a separate script run with **system `python3`** (which has Pillow 10.2.0), save PNGs into `textures/`, then load & pack (`img.pack()`) inside Blender.
3. **Hiding Parent Empties in Blender vs Three.js:**
   - Setting `parent.hide_render = True` in Blender does **NOT** hide child meshes! Always hide recursively when toggling variant groups during Cycles renders:
     ```python
     def set_tree_hide(root_name, hide, frame=None):
         root = bpy.data.objects.get(root_name)
         if not root:
             return
         for obj in [root, *root.children_recursive]:
             obj.hide_render = hide
             obj.hide_viewport = hide
             if frame is not None:
                 obj.keyframe_insert(data_path="hide_render", frame=frame)
                 obj.keyframe_insert(data_path="hide_viewport", frame=frame)
     ```
4. **Coordinate Mapping (Blender Z-up → Three.js Y-up GLB):**
   - With `export_yup=True`, Blender `(x, y, z)` becomes Three.js `(x, z, -y)`.
   - Local wall-mounted groups: author with back wall flush at local `Y = 0` facing `-Y` into the room so `rotZ = 0` snaps to Back Wall (`+Y`), `rotZ = pi` snaps to Front Wall (`-Y`), and `rotZ = +pi/2` snaps to Left Wall (`-X`).
5. **Single-Image Textures on Planes (Rugs, Posters, Callouts):**
   - Use explicit `0..1` UV coordinates (`add_uv_plane`) instead of box-projection tiling to avoid center seams.

---

## 2. Fast Cinematic Cycles OptiX Configuration

```python
def configure_cycles_optix(scene, res_x=1280, res_y=720, fps=24, samples=32):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = (dev.type == "OPTIX")

    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.032
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPTIX"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 5
    scene.cycles.transparent_max_bounces = 6
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 4.0
    scene.cycles.use_animated_seed = True

    scene.view_settings.view_transform = "AgX"
    scene.render.use_persistent_data = True
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 15
```

- **Performance guideline (entry-level RTX laptop GPU):**
  - Verification still (`1024×768`, 48 samples): ~8–11 s
  - 720p animation (`1280×720`, 28–32 samples, persistent data): ~1.5–2.2 s/frame
  - Vertical reel (`1080×1920`, 28 samples): ~2.5–3.5 s/frame
  - For ultra-fast draft/motion-graphic explainers, switch `scene.render.engine = 'BLENDER_EEVEE_NEXT'` (0.15 s/frame) to check timing before final Cycles pass.

---

## 3. Smooth Camera Paths (Catmull-Rom + Smootherstep + Auto DoF)

```python
from mathutils import Vector

def smootherstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)

def catmull_rom(pts, u):
    n = len(pts) - 1
    if n == 0 or u <= 0.0:
        return pts[0].copy()
    if u >= 1.0:
        return pts[-1].copy()
    scaled = u * n
    i = min(int(scaled), n - 1)
    t = scaled - i
    p0 = pts[max(0, i - 1)]
    p1 = pts[i]
    p2 = pts[min(n, i + 1)]
    p3 = pts[min(n, i + 2)]
    t2, t3 = t * t, t * t * t
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * t
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
    )

def aim_camera(cam_obj, target_vec, update_dof=True):
    direction = target_vec - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if update_dof and cam_obj.data.dof.use_dof:
        cam_obj.data.dof.focus_distance = max(0.25, direction.length)
```

---

## 4. Explainer Animation Primitives (Synced to `shot_plan.json`)

### A. Pop-In Reveal (Elastic Overshoot)
```python
def animate_pop_in(obj, start_frame, duration=12, final_scale=(1.0, 1.0, 1.0)):
    sx, sy, sz = final_scale
    obj.scale = (0.001, 0.001, 0.001)
    obj.keyframe_insert("scale", frame=max(1, start_frame - 1))
    obj.scale = (sx * 1.08, sy * 1.08, sz * 1.08)
    obj.keyframe_insert("scale", frame=start_frame + int(duration * 0.68))
    obj.scale = (sx, sy, sz)
    obj.keyframe_insert("scale", frame=start_frame + duration)
```

### B. Glowing Highlight Pulse (Call Attention to an Object)
```python
def animate_emission_pulse(mat, start_frame, peak=5.0, rest=0.4, hold=24):
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    sock = bsdf.inputs["Emission Strength"]
    sock.default_value = rest
    sock.keyframe_insert("default_value", frame=max(1, start_frame - 1))
    sock.default_value = peak
    sock.keyframe_insert("default_value", frame=start_frame + 6)
    sock.default_value = peak * 0.85
    sock.keyframe_insert("default_value", frame=start_frame + 6 + hold)
    sock.default_value = rest
    sock.keyframe_insert("default_value", frame=start_frame + 16 + hold)
```

### C. Animated 3D Data Flow / Sightline Arrow (Curve Bevel Draw-On)
```python
def animate_curve_draw(curve_obj, start_frame, duration=20):
    cd = curve_obj.data
    cd.bevel_factor_start = 0.0
    cd.bevel_factor_end = 0.0
    cd.keyframe_insert("bevel_factor_end", frame=max(1, start_frame - 1))
    cd.bevel_factor_end = 1.0
    cd.keyframe_insert("bevel_factor_end", frame=start_frame + duration)
```

### D. Floating 3D Explainer Callout Card (Always Crisp on Camera)
Create a PNG via system Python (Pillow) with dark glass rounded box + accent border + bold text, then mount it on `add_uv_plane(..., mat=make_img_mat(..., emission_strength=1.4))` hovering `0.25–0.40 m` above the explained object, and trigger it with `animate_pop_in` at `beat["visual_start_frame"]`.

---

## 5. Draco GLB Export (For Interactive Three.js Viewers)

```python
bpy.ops.export_scene.gltf(
    filepath=GLB_OUT,
    export_format="GLB",
    export_yup=True,
    export_apply=False,
    export_materials="EXPORT",
    export_texcoords=True,
    export_normals=True,
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=6,
    export_lights=False,
    export_cameras=False,
)
```
- Remove temporary Cycles preview lights & cameras before exporting so Three.js controls all real-time lights cleanly.
- Always test generated Three.js HTML files with `node --check` on the extracted `<script type="module">` block and verify all `getElementById(...)` IDs exist in the markup.
