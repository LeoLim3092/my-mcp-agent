---
name: blender-pixel-sprites
description: Make RO-style pixel art character sprites by modeling low-poly 3D in Blender and rendering through the run_blender_script MCP tool. Use for any sprite, sprite sheet or style test for this game.
---

# Blender pixel sprites (3D to 2D pipeline)

Use this skill to turn low-poly Blender models into crisp pixel art sprites, with
8 facing directions and a fixed high camera like classic 2D MMOs. The art spec is
`docs/art/sci-fi-character-sprites.md`. Read it first: it sets sizes, palette,
classes, animations and file names. This skill covers how to do it.

Adapted from:
- coreway-labs/blender-sprite-render (MIT): headless ortho rendering at a fixed
  ortho scale and pixels-per-unit, so every asset shares one pixel scale.
- J. S. Abbott, "Creating 2D pixel art style isometric sprites from a 3D model in
  Blender" (ArtStation): ortho camera, filter size 0.01, Standard view transform,
  transparent film, hard toon banding.
- Common 8-direction sprite render scripts: rotate the model, not the camera.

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
- Return metadata by printing one line: `print("META:" + json.dumps({...}))`.
- Store the palette as a PNG (`palette_master.png`, 32 x 1 px), not JSON.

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
sc.render.resolution_x = sc.render.resolution_y = 128
sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'   # no Filmic/AgX color shift
sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'

# Orthographic camera, 40 degrees below horizontal, looking toward +Y.
PITCH = 40
cam_data = bpy.data.cameras.new("SpriteCam")
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 1.64             # calibrate once in the style test, then freeze
cam = bpy.data.objects.new("SpriteCam", cam_data)
sc.collection.objects.link(cam)
d, target_z = 10.0, 0.8                 # aim at the hips of a ~1.6 unit tall model
cam.location = (0, -d * math.cos(math.radians(PITCH)), target_z + d * math.sin(math.radians(PITCH)))
cam.rotation_euler = (math.radians(90 - PITCH), 0, 0)
sc.camera = cam

# Key light from the screen's upper left, plus a weak fill. No ground plane.
sun = bpy.data.objects.new("Key", bpy.data.lights.new("Key", 'SUN'))
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
sc.collection.objects.link(sun)
sc.world = sc.world or bpy.data.worlds.new("World")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.37, 0.45, 1)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6

bpy.ops.wm.save_as_mainfile(filepath="/output/studio.blend", compress=True)
print("META:" + json.dumps({"ortho_scale": cam_data.ortho_scale}))
```

## 2. Pivot calibration (feet at pixel 64, 116)

Model every character with its feet at the world origin, facing -Y (toward the
camera). Then shift the camera frame so the origin lands on the pivot pixel:

```python
from bpy_extras.object_utils import world_to_camera_view
def to_px(world_co):
    v = world_to_camera_view(sc, cam, Vector(world_co))
    return v.x * 128, (1 - v.y) * 128      # x right, y down, like image editors
px, py = to_px((0, 0, 0))
cam.data.shift_x += (px - 64) / 128
cam.data.shift_y += (116 - py) / 128
```

Then measure the head-top pixel with `to_px` and set `ortho_scale` so the model
is 96 px tall. Save these numbers in `studio.blend` and never change them again,
so every character shares one pixel scale.

## 3. Modeling rules for small sprites

- Build in code from primitives (cubes, cylinders, UV spheres with few segments),
  then use bevel and mirror modifiers. Apply modifiers before saving.
- Flat shading (`bpy.ops.object.shade_flat()`), one material per palette color.
- Exaggerate: a detail smaller than about 0.03 units (2 px) disappears. Make
  shoulders, weapons, helmets and hair larger than real life.
- Male and female are two shape keys on one base mesh. Set
  `key_blocks["female"].value = 1.0` before rendering a female set.
- Glow parts use an Emission shader at strength 2 to 4 in the class accent color.

Toon material (works in Cycles on CPU):

```python
def toon_mat(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    toon = nt.nodes.new("ShaderNodeBsdfToon")
    toon.component = 'DIFFUSE'
    toon.inputs["Color"].default_value = (*rgb, 1)
    toon.inputs["Size"].default_value = 0.6
    toon.inputs["Smooth"].default_value = 0.0   # hard light/shadow split
    nt.links.new(toon.outputs[0], out.inputs[0])
    return m
```

## 4. Rendering directions and frames

Rotate the character's root (armature or parent empty), never the camera.

```python
DIRS = {"s": 0, "sw": -45, "w": -90, "nw": -135, "n": 180}
root = bpy.data.objects["Root"]
def render(prefix, action, direction, frames):
    root.rotation_euler.z = math.radians(DIRS[direction])
    arm = bpy.data.objects["Armature"]
    arm.animation_data.action = bpy.data.actions[action]
    for i, f in enumerate(frames):
        sc.frame_set(f)
        sc.render.filepath = f"/output/raw_{prefix}_{action}_{direction}_{i:02d}.png"
        bpy.ops.render.render(write_still=True)
```

Only S, SW, W, NW and N are rendered. The game mirrors SW, W and NW for SE, E and
NE. Render at most one action in one direction per call. On Blender 4.4 or later,
if an assigned action does not play, also set `arm.animation_data.action_slot`
to the action's first slot.

## 4b. Layered parts (paper doll)

Each part (hair, face, top, hat and so on) is its own sprite layer. Keep parts in
their own `.blend` files (`part_<slot>_<item>.blend`), each with objects parented
to the shared armature from `base_body.blend`, so one pose drives everything.

To render one part as a layer, append it into the base body scene, hide every
other part, and make the body a holdout so it still covers what is behind it:

```python
def append_part(path):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = list(src.objects)
    for ob in dst.objects:
        sc.collection.objects.link(ob)
    return dst.objects

def render_layer(part_objs, body_objs, out_path):
    for ob in sc.objects:
        if ob.type == 'MESH':
            ob.hide_render = ob not in part_objs and ob not in body_objs
    for ob in body_objs:
        ob.is_holdout = True        # body occludes, but is not drawn
    sc.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    for ob in body_objs:
        ob.is_holdout = False
```

Render the body layer itself with every part hidden and no holdout. Head parts
(face, hair, hat, earrings) render only the 5 directions and 3 head poses. For
each body frame, print the `head_anchor` bone's head position in pixels with
`to_px`, so the orchestrator can write `anchors_<sex>.json`.

For the catalog test, stack layers in numpy in the spec's draw order: paste each
layer where its alpha is 1. Add a 128 px cell per part to the catalog strip.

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
    edge = np.zeros_like(alpha); src = np.zeros_like(rgb)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nb = np.roll(np.roll(alpha, dy, 0), dx, 1)
        nbc = np.roll(np.roll(out[..., :3], dy, 0), dx, 1)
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

Use a fixed grid so the game needs no metadata: 128 px cells, 8 columns (frames),
rows ordered by action, then direction (see the spec). Build the sheet as one
numpy array top-down, paste each `spr_*.png`, and save with `save_rgba`.

## 7. Self-check before reporting

Print a `META:` line per character with: frame count, colors used, min and max
alpha values, character height in px (S idle), foot row per frame, and any frame
whose opaque pixels touch the cell edge. A clean exit code is not proof of good
art. Say plainly when a person still needs to look at the sprites.
