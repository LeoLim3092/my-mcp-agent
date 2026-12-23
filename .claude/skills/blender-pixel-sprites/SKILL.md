---
name: blender-pixel-sprites
description: Make layered pixel art character sprites by modeling low-poly 3D in Blender and rendering through the run_blender_script MCP tool. Use for any sprite, sprite sheet or style test. Game-specific values come from the game's record and art spec.
---

# Blender pixel sprites (3D to 2D pipeline)

Use this skill to turn low-poly Blender models into crisp pixel art sprites seen
from a fixed camera, in several facing directions. This skill is the method only.
Every game-specific value (cell size, character height, pivot, camera pitch,
directions, palette, classes, animations, file names and folders) comes from the
game's record and the art spec it links:

```
python3 scripts/game_meta.py show CODE --type decision --type art-direction --type protocol
```

Read the spec first. The code below uses these names for the spec's values; the
numbers shown are examples only, so replace them with the spec's:

```python
CELL = 64             # sprite cell size in px (spec)
HEIGHT_PX = 48        # character height in px (spec)
PIVOT = (32, 58)      # pixel where the standing point lands (spec)
PITCH = 30            # camera pitch in degrees below horizontal (spec)
DIRS = {"s": 0, "sw": -45, "w": -90, "nw": -135, "n": 180}  # rendered directions (spec)
```

Adapted from:
- coreway-labs/blender-sprite-render (MIT): headless ortho rendering at a fixed
  ortho scale and pixels-per-unit, so every asset shares one pixel scale.
- J. S. Abbott, "Creating 2D pixel art style isometric sprites from a 3D model in
  Blender" (ArtStation): ortho camera, filter size 0.01, Standard view transform,
  transparent film, hard toon banding.
- Common multi-direction sprite render scripts: rotate the model, not the camera.

Changed for this repo: the Abbott tutorial's toon shading (Shader to RGB) and the
compositor Pixelate trick need EEVEE or a GPU. Our sandbox has neither, so we use
Cycles on CPU with a Toon BSDF and do pixel cleanup in numpy.

## The tool and its limits

Every step is one call to `run_blender_script(script_content, blend_file=None)`.

- A fresh, headless, factory-startup Blender per call. Without `blend_file`, the
  default cube, light and camera exist: delete them first.
- 30 s wall time, 1 CPU thread, no GPU, 4 GiB memory, no network.
- Inputs: a read-only snapshot of `~/game_workspace` mounted at `/workspace`.
  Files published earlier are at `/workspace/assets/generated/<name>`.
- Outputs: write only to `/output`, and only `.blend`, `.png`, `.jpg`, `.glb`,
  `.gltf`, `.fbx` or `.bin`. One stray file (`.blend1`, `.json`, `.txt`) fails
  the whole call and publishes nothing.
- Return metadata by printing one line: `print("META:" + json.dumps({...}), flush=True)`.
- Only the first 100 KB of stdout comes back. Blender's `Fra:` render progress
  lines fill it fast, so render with `quiet_render()` (section 4) and print
  `META:` lines as you go, not only at the end.
- Store the palette as a PNG (`palette_master.png`, N x 1 px), not JSON.

If a call times out, halve the work (fewer frames) and retry once. Never raise
samples or resolution to fix a problem.

## 1. Studio scene (run once, save `studio.blend`)

```python
import bpy, math, json
from mathutils import Vector

bpy.context.preferences.filepaths.save_version = 0  # no .blend1 backups
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 16
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 2
sc.cycles.filter_width = 0.01          # crisp pixel edges, no AA blur
sc.render.threads_mode = 'FIXED'
sc.render.threads = 1
sc.render.resolution_x = sc.render.resolution_y = CELL
sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'   # no Filmic/AgX color shift
sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'

# Orthographic camera, PITCH degrees below horizontal, looking toward +Y.
cam_data = bpy.data.cameras.new("SpriteCam")
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 2.0              # starting guess; calibrate (section 2), then freeze
cam = bpy.data.objects.new("SpriteCam", cam_data)
sc.collection.objects.link(cam)
d, target_z = 10.0, 0.8                 # aim at the hips (here a ~1.6 unit tall model)
cam.location = (0, -d * math.cos(math.radians(PITCH)), target_z + d * math.sin(math.radians(PITCH)))
cam.rotation_euler = (math.radians(90 - PITCH), 0, 0)
sc.camera = cam

# Key light from the screen's upper left, plus a weak fill. No ground plane.
# Energy 2 with the two-band toon material below gives light, base and shadow.
# At energy 3 everything lit lands in one flat tone.
sun = bpy.data.objects.new("Key", bpy.data.lights.new("Key", 'SUN'))
sun.data.energy = 2.0
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
sc.collection.objects.link(sun)
sc.world = sc.world or bpy.data.worlds.new("World")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.37, 0.45, 1)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6

bpy.ops.wm.save_as_mainfile(filepath="/output/studio.blend", compress=True)
print("META:" + json.dumps({"ortho_scale": cam_data.ortho_scale}))
```

## 2. Calibration: scale first, then pivot

Model every character with its feet at the world origin, facing -Y (toward the
camera). Calibrate in this order, because changing `ortho_scale` moves the pivot:

```python
from bpy_extras.object_utils import world_to_camera_view
def to_px(world_co):
    v = world_to_camera_view(sc, cam, Vector(world_co))
    return v.x * CELL, (1 - v.y) * CELL    # x right, y down, like image editors

# 1) Scale. Measure the real silhouette, not the model's height: the 40 degree
#    pitch adds the body's depth, so 1.6 units tall is NOT 1.6 units on screen.
body = bpy.data.objects["Body"]
ys = [to_px(body.matrix_world @ v.co)[1] for v in body.data.vertices]
height_px = max(ys) - min(ys)
cam.data.ortho_scale *= height_px / HEIGHT_PX
# 2) Pivot. Only after the scale is final.
cam.data.shift_x = cam.data.shift_y = 0
px, py = to_px((0, 0, 0))
cam.data.shift_x = (px - PIVOT[0]) / CELL
cam.data.shift_y = (PIVOT[1] - py) / CELL
print("META:" + json.dumps({"ortho_scale": cam.data.ortho_scale,
      "shift": [cam.data.shift_x, cam.data.shift_y]}), flush=True)
```

Repeat once to confirm the height is HEIGHT_PX, then save `studio.blend` and never
change these numbers again. Every part file must use the camera from
`studio.blend`. Delete any other camera before saving a part file.

## 3. Modeling rules for small sprites

- Build in code from primitives (cubes, cylinders, UV spheres with few segments),
  then use bevel and mirror modifiers. Apply modifiers before saving.
- Flat shading (`bpy.ops.object.shade_flat()`), one material per palette color.
- Exaggerate: a detail smaller than about 0.03 units (2 px) disappears. Make
  shoulders, weapons, helmets and hair larger than real life.
- Body variants (for example two body types) are shape keys on one base mesh
  (code below). Set the variant's key to 1.0 before rendering that variant.
- Glow parts use an Emission shader at strength 1.0, with the accent's palette
  color converted to linear (`srgb_to_linear`). Higher strength clips the color
  off its palette value.
- All material colors are set in linear space. Convert palette hex values with
  `srgb_to_linear`, or the render comes out lighter than the palette.

```python
def srgb_to_linear(hex_rgb):
    c = [int(hex_rgb[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

# Shape keys that actually move vertices. Check the delta: a key whose
# max delta is 0 does nothing, a bug that has slipped past review before.
def add_shape_key(obj, name, move):        # move(co) -> new co, in object space
    if not obj.data.shape_keys:
        obj.shape_key_add(name="Basis")
    key = obj.shape_key_add(name=name, from_mix=False)
    for kv, v in zip(key.data, obj.data.vertices):
        kv.co = move(v.co.copy())
    delta = max((kv.co - v.co).length for kv, v in zip(key.data, obj.data.vertices))
    assert delta > 0.01, f"shape key {name} moves nothing (max delta {delta})"
    print("META:" + json.dumps({"shape_key": name, "max_delta": round(delta, 4)}), flush=True)
    return key
```

Toon material (works in Cycles on CPU). Two toon bands mixed half and half give
the spec's 3 tones: lit by both, lit by one, lit by neither.

```python
def toon_mat(name, hex_rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.5
    for i, size in ((1, 0.9), (2, 0.35)):          # wide band, narrow band
        toon = nt.nodes.new("ShaderNodeBsdfToon")
        toon.component = 'DIFFUSE'
        toon.inputs["Color"].default_value = (*srgb_to_linear(hex_rgb), 1)
        toon.inputs["Size"].default_value = size
        toon.inputs["Smooth"].default_value = 0.0  # hard band edges
        nt.links.new(toon.outputs[0], mix.inputs[i])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m
```

Check the tones in the style test: count the distinct colors per material in
the raw render. Expect 3. Tune the two `Size` values, never the light energy per
character.

## 4. Rendering directions and frames

Rotate the character's root (armature or parent empty), never the camera.

```python
import os, sys
def quiet_render():
    # Send Blender's C-level "Fra:" progress lines to /dev/null during the render,
    # so they don't use up the 100 KB of stdout the tool returns.
    sys.stdout.flush()
    saved, null = os.dup(1), os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 1)
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        os.dup2(saved, 1); os.close(null); os.close(saved)

root = bpy.data.objects["Root"]
def render(prefix, action, direction, frames):
    root.rotation_euler.z = math.radians(DIRS[direction])
    arm = bpy.data.objects["Armature"]
    arm.animation_data.action = bpy.data.actions[action]
    for i, f in enumerate(frames):
        sc.frame_set(f)
        sc.render.filepath = f"/output/raw_{prefix}_{action}_{direction}_{i:02d}.png"
        quiet_render()
        print("META:" + json.dumps({"frame": sc.render.filepath}), flush=True)
```

Render only the directions the spec lists. If the spec mirrors directions in
the engine (for example rendering west-facing and mirroring for east-facing),
never render the mirrored ones. Render at most one action in one direction per call. On Blender 4.4 or later,
if an assigned action does not play, also set `arm.animation_data.action_slot`
to the action's first slot.

## 4b. Layered parts (paper doll)

Each part (hair, face, top, hat and so on) is its own sprite layer, stored in its
own file `part_<slot>_<item>.blend`. One convention for every part file:

- It holds **only the part's mesh objects**: no camera, no light, no body, no
  armature.
- Geometry is in **world space at the rest pose**, modeled on the base body.
- It is bound by **vertex groups named after the armature's bones plus an Armature
  modifier**, never by `Object.parent`. `bpy.data.libraries.write` follows
  parents, so a parented part would drag the armature and body into its file.

Save a part file like this:

```python
def save_part(objs, path):
    for ob in objs:
        mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
    bpy.data.libraries.write(path, set(objs), fake_user=True)
```

Load it into the base body scene and bind it to that scene's armature:

```python
def append_part(path, armature):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = [n for n in src.objects]
    meshes = []
    for ob in dst.objects:
        if ob is None or ob.type != 'MESH':
            continue                      # ignore anything that is not part geometry
        sc.collection.objects.link(ob)
        mod = next((m for m in ob.modifiers if m.type == 'ARMATURE'), None) \
              or ob.modifiers.new("Armature", 'ARMATURE')
        mod.object = armature             # rebind to this scene's rig
        meshes.append(ob)
    for ob in list(dst.objects):          # drop any stray non-mesh data
        if ob is not None and ob not in meshes and ob.users == 0:
            bpy.data.objects.remove(ob)
    return meshes

def render_layer(part_objs, body_objs, out_path):
    for ob in sc.objects:
        if ob.type == 'MESH':
            ob.hide_render = ob not in part_objs and ob not in body_objs
    for ob in body_objs:
        ob.is_holdout = True        # body occludes, but is not drawn
    sc.render.filepath = out_path
    quiet_render()
    for ob in body_objs:
        ob.is_holdout = False
```

Render the body layer itself with every part hidden and no holdout. If the spec
renders head parts (for example face, hair, headgear) separately on a head
anchor, render them only in the directions and head poses the spec lists. For
each body frame, print the `head_anchor` bone's head position in pixels with
`to_px`, so the orchestrator can write the spec's anchor file per body variant.

For the catalog test, stack layers in numpy in the spec's draw order: paste each
layer where its alpha is 1. Add one CELL-sized cell per part to the catalog strip.

## 5. Pixel pass in numpy (separate call)

Blender stores image rows bottom to top. Flip to top-down to work, and flip back
before saving.

```python
import bpy, numpy as np

def load_rgba(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    return np.flipud(a)

def save_rgba(arr, path):
    h, w, _ = arr.shape
    img = bpy.data.images.new("out", w, h, alpha=True)
    img.pixels[:] = np.flipud(arr).ravel()
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()

def pixel_pass(arr, palette, outline_factor=0.45):
    # palette: (N, 3) floats 0..1, read from palette_master.png
    alpha = arr[..., 3] >= 0.5
    rgb = arr[..., :3]
    d = ((rgb[..., None, :] - palette[None, None]) ** 2).sum(-1)
    snapped = palette[d.argmin(-1)]
    out = np.zeros_like(arr)
    out[..., :3] = np.where(alpha[..., None], snapped, 0)
    out[..., 3] = alpha.astype(np.float32)
    # 1 px outline: transparent pixels touching an opaque 4-neighbor.
    # Shift with zero padding, not np.roll, which wraps pixels to the far edge.
    def shift(a, dy, dx):
        out_a = np.zeros_like(a)
        h, w = a.shape[:2]
        out_a[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = \
            a[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
        return out_a
    edge = np.zeros_like(alpha); src = np.zeros_like(rgb)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nb = shift(alpha, dy, dx)
        nbc = shift(out[..., :3], dy, dx)
        new = nb & ~alpha & ~edge
        src[new] = nbc[new]; edge |= new
    dark = src * outline_factor
    d2 = ((dark[..., None, :] - palette[None, None]) ** 2).sum(-1)
    out[..., :3] = np.where(edge[..., None], palette[d2.argmin(-1)], out[..., :3])
    out[..., 3] = np.where(edge, 1.0, out[..., 3])
    return out
```

Read raw renders from `/workspace/assets/generated/raw_*.png` and write finals to
`/output/spr_*.png`. Read the files back once and check that colors round-trip
exactly (8-bit PNG). If they drift, convert with `np.round(x * 255) / 255` first.

## 6. Sprite sheets

Use a fixed grid so the game needs no metadata: CELL-sized cells, one column per frame,
rows ordered by action, then direction (see the spec). Build the sheet as one
numpy array top-down, paste each `spr_*.png`, and save with `save_rgba`.

## 7. Self-check before reporting

Print a `META:` line per part with: frame count, colors used, min and max
alpha values, height in px (S idle), foot row per frame, any frame whose opaque
pixels touch the cell edge, and the max delta of every shape key. A clean exit code is not proof of good
art. Say plainly when a person still needs to look at the sprites.
