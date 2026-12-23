# Catalog test assembly (spec pipeline step 5): one 128 px cell per part, the part
# stacked on the base body (S, idle 00 / upright), with the part name under it.
# Reads spr_* layers from /workspace/assets/generated, writes /output/catalog_<sex>.png.
import bpy, numpy as np, json, os, re

G = "/workspace/assets/generated"
SLOTS = ["outfit", "weapon", "top", "bottom", "gloves", "feet", "belt", "necklace",
         "face", "hair", "hat", "earrings"]
HEAD = {"face", "hair", "hat", "earrings"}
COLS, CELL, LABEL = 8, 128, 16

FONT = {  # 3x5 glyphs, rows top to bottom
 'a':"010101111101101",'b':"110101110101110",'c':"011100100100011",'d':"110101101101110",
 'e':"111100110100111",'f':"111100110100100",'g':"011100101101011",'h':"101101111101101",
 'i':"111010010010111",'j':"001001001101010",'k':"101101110101101",'l':"100100100100111",
 'm':"101111111101101",'n':"110101101101101",'o':"010101101101010",'p':"110101110100100",
 'q':"010101101110011",'r':"110101110101101",'s':"011100010001110",'t':"111010010010010",
 'u':"101101101101111",'v':"101101101101010",'w':"101101111111101",'x':"101101010101101",
 'y':"101101010010010",'z':"111001010100111",'_':"000000000000111",'/':"001001010100100",
 '0':"111101101101111",'1':"010110010010111",'2':"110001010100111",'3':"110001010001110",
 '4':"101101111001001",'5':"111100110001110",'6':"011100111101111",'7':"111001010010010",
 '8':"111101111101111",'9':"111101111001110",' ':"000000000000000",'-':"000000111000000"}

def load(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.flipud(np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4))
    bpy.data.images.remove(img)
    return a

def save(arr, path):
    h, w, _ = arr.shape
    img = bpy.data.images.new("out", w, h, alpha=True)
    img.pixels[:] = np.flipud(arr).ravel()
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()

def text(canvas, s, x, y, rgb):
    s = s[:31]
    for ch in s.lower():
        g = FONT.get(ch, FONT['-'])
        for i, b in enumerate(g):
            if b == '1':
                canvas[y + i // 3, x + i % 3, :3] = rgb
                canvas[y + i // 3, x + i % 3, 3] = 1.0
        x += 4

files = sorted(os.listdir(G))
meta = {}
for sex in ("m", "f"):
    body_name = f"spr_{sex}_body_base_idle_s_00.png"
    if body_name not in files:
        print("META:" + json.dumps({"sex": sex, "error": "missing " + body_name}))
        continue
    body = load(f"{G}/{body_name}")
    cells = [("body", "base", body_name)]
    for slot in SLOTS:
        if slot in HEAD:
            pat = re.compile(rf"^spr_{sex}_{slot}_(.+)_upright_s\.png$")
        else:
            pat = re.compile(rf"^spr_{sex}_{slot}_(.+)_idle_s_00\.png$")
        for f in files:
            m = pat.match(f)
            if m and not m.group(1).endswith("_uh"):
                cells.append((slot, m.group(1), f))
    rows = -(-len(cells) // COLS)
    H = rows * (CELL + LABEL)
    cat = np.zeros((H, COLS * CELL, 4), np.float32)
    counts = {}
    for n, (slot, item, f) in enumerate(cells):
        counts[slot] = counts.get(slot, 0) + 1
        y0, x0 = (n // COLS) * (CELL + LABEL), (n % COLS) * CELL
        cell = body.copy()
        if slot != "body":
            layer = load(f"{G}/{f}")
            opaque = layer[..., 3] >= 0.5
            cell[opaque] = layer[opaque]
        cat[y0:y0 + CELL, x0:x0 + CELL] = cell
        lab = cat[y0 + CELL:y0 + CELL + LABEL, x0:x0 + CELL]
        lab[..., :3] = 0.1; lab[..., 3] = 1.0
        text(cat, slot, x0 + 2, y0 + CELL + 2, (0.6, 0.65, 0.75))
        text(cat, item, x0 + 2, y0 + CELL + 9, (1.0, 1.0, 1.0))
    save(cat, f"/output/catalog_{sex}.png")
    meta[sex] = {"cells": len(cells), "per_slot": counts, "size": [COLS * CELL, H]}
print("META:" + json.dumps(meta))
