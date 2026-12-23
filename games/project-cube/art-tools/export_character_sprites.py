"""Export the finished character part sheets and write games/project-cube/art/export/manifest.json.

Usage: python3 games/project-cube/art-tools/export_character_sprites.py <folder with the part sheets>

Copies sheet_<sex>_<class>_<slot>_<item>.png and mask_<sex>_<class>_hat_<item>.png to
assets/sprites/characters/<class>/<sex>/ and lists every file in the manifest. Then it
rebuilds frames from the manifest alone, so a missing file or rule fails here and not
in the game. Paths in the manifest start at the game's folder. Standard library only.
"""

import json
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "sprites" / "characters"
TABLES = ROOT / "art" / "test-output"
MANIFEST = ROOT / "art" / "export" / "manifest.json"
CELL = 128
CLASSES = ["warrior", "mage", "ranger"]
SEXES = ["m", "f"]
DIRS = ["s", "sw", "w", "nw", "n"]
ACTIONS = [  # name, frames, loop, frames per second
    ("idle", 4, True, 4), ("walk", 8, True, 10), ("attack", 6, False, 10),
    ("skill", 4, False, 6), ("hurt", 2, False, 5), ("dead", 1, False, 1),
]
HEAD_ROWS = {"upright": 0, "hurt": 1, "lying": 2, "hurt_flash": 3, "pulse0": 4, "pulse1": 5}
HEAD_SLOTS = ["face", "hair", "hat", "earrings"]
SLOTS = ["body", "outfit", "feet", "bottom", "top", "belt", "gloves", "necklace",
         "face", "hair", "earrings", "hat", "orb", "weapon"]
DEFAULTS = {
    ("warrior", "m"): {"outfit": "warrior", "face": "determined", "hair": "messy_medium", "hat": "warrior_helmet"},
    ("warrior", "f"): {"outfit": "warrior", "face": "bright", "hair": "high_ponytail", "hat": "warrior_helmet"},
    ("mage", "m"): {"outfit": "mage", "face": "visor_eye", "hair": "slick_back"},
    ("mage", "f"): {"outfit": "mage", "face": "cool", "hair": "side_ponytail"},
    ("ranger", "m"): {"outfit": "ranger", "face": "scarred", "hair": "side_part", "hat": "ranger_hood"},
    ("ranger", "f"): {"outfit": "ranger", "face": "freckled", "hair": "pixie", "hat": "ranger_hood"},
}


# Sets whose default look was improved after its animation frames were approved:
# the female Warrior's ponytail was remodeled, so her hair differs from those frames.
TOLERANCE = {("warrior", "f"): 600}


def covers_crown(hat: str, sex: str) -> bool:
    return hat in ("cap_visor", "beanie", "warrior_helmet") or (hat == "ranger_hood" and sex == "m")


def collect(source: Path) -> dict:
    characters = {}
    for cls in CLASSES:
        characters[cls] = {}
        for sex in SEXES:
            target = OUT / cls / sex
            target.mkdir(parents=True, exist_ok=True)
            parts = {slot: {} for slot in SLOTS}
            prefix = f"sheet_{sex}_{cls}_"
            for file in sorted(source.glob(prefix + "*.png")):
                slot, item = file.stem[len(prefix):].split("_", 1)
                (target / f"{slot}_{item}.png").write_bytes(file.read_bytes())
                path = (target / f"{slot}_{item}.png").relative_to(ROOT).as_posix()
                if item.endswith("_over"):
                    parts[slot].setdefault(item[:-5], {})["over_sheet"] = path
                elif slot == "hair" and item.endswith("_uh"):
                    parts[slot].setdefault(item[:-3], {})["under_hat_sheet"] = path
                else:
                    parts[slot].setdefault(item, {})["sheet"] = path
            for hat, entry in parts["hat"].items():
                mask = source / f"mask_{sex}_{cls}_hat_{hat}.png"
                (target / f"hat_{hat}_mask.png").write_bytes(mask.read_bytes())
                entry["hair_mask"] = (target / f"hat_{hat}_mask.png").relative_to(ROOT).as_posix()
                entry["covers_crown"] = covers_crown(hat, sex)
            for hair, entry in parts["hair"].items():
                assert set(entry) == {"sheet", "under_hat_sheet"}, (cls, sex, hair, entry)
            table = json.loads((TABLES / f"anim_{cls}_{sex}.json").read_text())
            frames = {}
            for action, count, _, _ in ACTIONS:
                frames[action] = {}
                for direction in DIRS:
                    row = []
                    for i in range(count):
                        src = table[f"{action}_{direction}_{i:02d}"]
                        out = {k: src[k] for k in ("weapon", "weapon_draw", "head_pose", "head_anchor", "head_offset")}
                        if cls == "mage":
                            out["orb_draw"] = src["orb_draw"]
                        row.append(out)
                    frames[action][direction] = row
            characters[cls][sex] = {
                "default_loadout": DEFAULTS[cls, sex],
                "parts": {slot: items for slot, items in parts.items() if items},
                "frames": frames,
            }
    return characters


def build(source: Path) -> dict:
    rows, actions = 0, {}
    for name, count, loop, fps in ACTIONS:
        actions[name] = {"first_row": rows, "frames": count, "loop": loop, "fps": fps}
        rows += len(DIRS)
    return {
        "version": 1,
        "cell": [CELL, CELL],
        "pivot": [64, 116],
        "directions": DIRS,
        "mirrored_directions": {"se": "sw", "e": "w", "ne": "nw"},
        "actions": actions,
        "body_sheet": {
            "slots": [s for s in SLOTS if s not in HEAD_SLOTS],
            "size": [1024, 3840],
            "cell_rule": "column = frame, row = actions[action].first_row + index of direction",
        },
        "head_sheet": {
            "slots": HEAD_SLOTS,
            "size": [640, 768],
            "rows": HEAD_ROWS,
            "cell_rule": "column = index of direction, row = rows[head_pose]; then shift by head_offset px",
            "row_overrides": "hurt frame 0: hurt_flash. idle frame 0: pulse0, idle frames 1 and 3: pulse1, only when the sheet has pixels in the pulse rows.",
        },
        "hair_mask": {"size": [640, 384], "rows": {"upright": 0, "hurt": 1, "lying": 2},
                      "rule": "erase hair pixels where the mask is opaque; shift the mask by the same head_offset"},
        "draw_order": SLOTS,
        "draw_rules": [
            "weapon: drawn before everything when weapon_draw is first, after everything when it is last",
            "orb (Mage only): when orb_draw is first, drawn behind the finished stack without the weapon; otherwise in its place in draw_order",
            "top: when it has an over_sheet (sleeves), draw that sheet again right after the belt",
            "an equipped outfit hides feet, bottom, top and gloves",
            "hair: use under_hat_sheet when the equipped hat has covers_crown true, otherwise sheet",
            "mirrored directions: flip the finished 128 px stack horizontally around x = 64",
        ],
        "weapon_rule": "each class has one weapon sheet; it already holds the back-carried weapon in idle, walk, hurt and dead and the hand-held one in attack and skill",
        "characters": collect(source),
    }


def read_png(path: Path) -> tuple[int, int, bytearray]:
    data = path.read_bytes()
    pos, packed, width, height = 8, b"", 0, 0
    while pos < len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + size]
        if kind == b"IHDR":
            width, height, depth, color = struct.unpack(">IIBB", body[:10])
            assert (depth, color, body[12]) == (8, 6, 0), path
        elif kind == b"IDAT":
            packed += body
        pos += size + 12
    raw, stride = zlib.decompress(packed), width * 4
    out, prev = bytearray(), bytearray(stride)
    for y in range(height):
        start = y * (stride + 1)
        mode, line = raw[start], bytearray(raw[start + 1:start + 1 + stride])
        for x in range(stride if mode else 0):
            a = line[x - 4] if x > 3 else 0
            b, c = prev[x], prev[x - 4] if x > 3 else 0
            if mode == 1:
                add = a
            elif mode == 2:
                add = b
            elif mode == 3:
                add = (a + b) // 2
            else:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                add = a if pa <= pb and pa <= pc else b if pb <= pc else c
            line[x] = (line[x] + add) & 255
        out += line
        prev = line
    return width, height, out


class Stacker:
    """Draws one frame using nothing but the manifest."""

    def __init__(self, manifest: dict):
        self.m, self.cache = manifest, {}

    def pixels(self, path: str, column: int, row: int, offset=(0, 0)) -> dict:
        if path not in self.cache:
            self.cache[path] = read_png(ROOT / path)
        width, _, data = self.cache[path]
        out = {}
        for y in range(CELL):
            base = ((row * CELL + y) * width + column * CELL) * 4
            for x in range(CELL):
                if data[base + x * 4 + 3] > 127:
                    nx, ny = x + offset[0], y + offset[1]
                    if 0 <= nx < CELL and 0 <= ny < CELL:
                        out[nx, ny] = tuple(data[base + x * 4:base + x * 4 + 3])
        return out

    def frame(self, cls: str, sex: str, loadout: dict, action: str, direction: str, i: int) -> dict:
        char = self.m["characters"][cls][sex]
        info, col = char["frames"][action][direction][i], self.m["directions"].index(direction)
        body_row = self.m["actions"][action]["first_row"] + col
        rows = self.m["head_sheet"]["rows"]
        worn = {"body": "base", "weapon": cls, **loadout}
        if cls == "mage":
            worn["orb"] = "mage"
        if "outfit" in worn:
            for slot in ("feet", "bottom", "top", "gloves"):
                worn.pop(slot, None)
        hat = char["parts"]["hat"][worn["hat"]] if "hat" in worn else None

        def head(path):
            row = rows[info["head_pose"]]
            if action == "hurt" and i == 0:
                row = rows["hurt_flash"]
            elif action == "idle" and i != 2:
                pulse = rows["pulse0" if i == 0 else "pulse1"]
                if any(self.pixels(path, c, rows["pulse0"]) for c in range(len(DIRS))):
                    row = pulse
            return self.pixels(path, col, row, info["head_offset"])

        stack = {}
        weapon = self.pixels(char["parts"]["weapon"][cls]["sheet"], i, body_row)
        if info["weapon_draw"] == "first":
            stack.update(weapon)
        for slot in self.m["draw_order"]:
            if slot not in worn or slot == "weapon":
                continue
            entry = char["parts"][slot][worn[slot]]
            if slot == "hair":
                layer = head(entry["under_hat_sheet" if hat and hat["covers_crown"] else "sheet"])
                if hat:
                    erase = self.pixels(hat["hair_mask"], col, rows[info["head_pose"]], info["head_offset"])
                    layer = {k: v for k, v in layer.items() if k not in erase}
            elif slot in HEAD_SLOTS:
                layer = head(entry["sheet"])
            else:
                layer = self.pixels(entry["sheet"], i, body_row)
            if slot == "orb" and info["orb_draw"] == "first":
                layer = {k: v for k, v in layer.items() if k not in stack}
            stack.update(layer)
            if slot == "belt" and "top" in worn:
                over = char["parts"]["top"][worn["top"]].get("over_sheet")
                if over:
                    stack.update(self.pixels(over, i, body_row))
        if info["weapon_draw"] == "last":
            stack.update(weapon)
        return stack


def check(manifest: dict, source: Path) -> None:
    stacker = Stacker(manifest)
    samples = [("idle", "s", 0), ("walk", "nw", 3), ("attack", "w", 2), ("skill", "sw", 2), ("hurt", "n", 0), ("dead", "nw", 0)]
    for cls in CLASSES:
        for sex in SEXES:
            worst = []
            for action, direction, i in samples:
                got = stacker.frame(cls, sex, DEFAULTS[cls, sex], action, direction, i)
                path = source.parent / f"anim_{cls}_{sex}" / f"stack_{action}_{direction}_{i:02d}.png"
                _, _, data = read_png(path)
                want = {(n % CELL, n // CELL): tuple(data[n * 4:n * 4 + 3]) for n in range(CELL * CELL) if data[n * 4 + 3] > 127}
                diff = sum(got.get(k) != want.get(k) for k in got.keys() | want.keys())
                worst.append(diff)
            print(f"{cls}_{sex}: pixels that differ from the approved frames {worst}")
            assert max(worst) <= TOLERANCE.get((cls, sex), 120), "the manifest does not rebuild the approved character"


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    result = build(folder)
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    counts = {f"{c}_{s}": sum(len(v) for v in result["characters"][c][s]["parts"].values()) for c in CLASSES for s in SEXES}
    print("parts per set", counts, "manifest bytes", MANIFEST.stat().st_size)
    check(result, folder)
