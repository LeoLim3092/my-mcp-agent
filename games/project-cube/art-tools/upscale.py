# Viewing helper only (not part of the pipeline): nearest-neighbor upscale of PNGs
# for visual review, over a checkerboard so transparency is visible.
# usage: blender -b --factory-startup --python upscale.py -- <out_dir> <scale> <png> [<png> ...]
import bpy, sys, os, numpy as np
argv = sys.argv[sys.argv.index("--") + 1:]
out_dir, scale, paths = argv[0], int(argv[1]), argv[2:]
for p in paths:
    img = bpy.data.images.load(p)
    w, h = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    big = a.repeat(scale, 0).repeat(scale, 1)
    H, W = big.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    chk = np.where(((yy // 8) + (xx // 8)) % 2 == 0, 0.85, 0.7)[..., None]
    al = big[..., 3:4]
    rgb = big[..., :3] * al + chk * (1 - al)
    outa = np.concatenate([rgb, np.ones_like(al)], -1)
    o = bpy.data.images.new("o", W, H, alpha=True)
    o.pixels[:] = outa.ravel()
    name = os.path.splitext(os.path.basename(p))[0] + f"_x{scale}.png"
    o.filepath_raw = os.path.join(out_dir, name); o.file_format = 'PNG'; o.save()
    print("wrote", o.filepath_raw)
