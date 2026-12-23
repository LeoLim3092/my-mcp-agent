extends Node
## Character catalog. Game-side info (class names, stats, creator labels) comes
## from res://data/characters.json; every sprite sheet, part, draw order and
## per-frame rule comes from the art pipeline's manifest
## (res://data/character_manifest.json), so new art needs no code change.
##
## A character is plain data, the same in saves and over the network:
##   {name, sex, class, level, parts: {slot: item_id}}
## Body, weapon and (Mage) orb are fixed per class and never stored.

const DATA_PATH := "res://data/characters.json"
const DEFAULT_CLASS := "warrior"

var data: Dictionary = {}
var manifest: Dictionary = {}
var _pulse_cache: Dictionary = {}


func _ready() -> void:
	load_catalog()


func load_catalog(path: String = DATA_PATH) -> void:
	data = _read_json(path)
	manifest = _read_json(data.get("manifest", "res://data/character_manifest.json"))
	if data.is_empty() or manifest.is_empty():
		push_error("Catalog: could not load character data")


func _read_json(path: String) -> Dictionary:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if typeof(parsed) == TYPE_DICTIONARY else {}


func sexes() -> Array: return data.get("sexes", [])
func classes() -> Array: return data.get("classes", [])
func creator_slots() -> Array: return data.get("creator_slots", [])


func find(list: Array, id: String) -> Dictionary:
	for entry in list:
		if entry.get("id") == id:
			return entry
	return {}


func get_class_info(id: String) -> Dictionary:
	return find(classes(), id)


## Manifest entry for one class and sex: {default_loadout, parts, frames}.
func character_art(class_id: String, sex: String) -> Dictionary:
	return manifest.get("characters", {}).get(class_id, {}).get(sex, {})


## Item ids available in a slot for a class and sex, sorted.
func slot_items(class_id: String, sex: String, slot: String) -> Array:
	var ids: Array = character_art(class_id, sex).get("parts", {}).get(slot, {}).keys()
	ids.sort()
	return ids


## Manifest info for one item: {sheet, under_hat_sheet, over_sheet, hair_mask, covers_crown}.
func item_info(class_id: String, sex: String, slot: String, item: String) -> Dictionary:
	return character_art(class_id, sex).get("parts", {}).get(slot, {}).get(item, {})


func item_name(item_id: String) -> String:
	return item_id.replace("_", " ").capitalize()


func default_loadout(class_id: String, sex: String) -> Dictionary:
	return character_art(class_id, sex).get("default_loadout", {}).duplicate()


## Per-frame rules: weapon_draw, orb_draw, head_pose, head_offset.
func frame_info(class_id: String, sex: String, action: String, dir: String, frame: int) -> Dictionary:
	var frames: Array = character_art(class_id, sex).get("frames", {}).get(action, {}).get(dir, [])
	return frames[frame] if frame < frames.size() else {}


func sheet(path: String) -> Texture2D:
	if path == "":
		return null
	var res := path if path.begins_with("res://") else "res://" + path
	return load(res) if ResourceLoader.exists(res) else null


## True when a head sheet has pixels in the idle pulse rows (glowing parts).
func has_pulse_rows(path: String) -> bool:
	if not _pulse_cache.has(path):
		var tex := sheet(path)
		var pulse := false
		if tex:
			var img := tex.get_image()
			var cell: int = manifest.get("cell", [128, 128])[1]
			var top: int = manifest.get("head_sheet", {}).get("rows", {}).get("pulse0", 4) * cell
			if img and img.get_height() >= top + 2 * cell:
				pulse = not img.get_region(Rect2i(0, top, img.get_width(), 2 * cell)).is_invisible()
		_pulse_cache[path] = pulse
	return _pulse_cache[path]


## A new character with the class's default look.
func default_character(class_id: String = DEFAULT_CLASS, sex: String = "m") -> Dictionary:
	return {"name": "", "sex": sex, "class": class_id, "parts": default_loadout(class_id, sex), "level": 1}


## Returns a copy of `c` with every field checked against the catalog, so a
## save file or a network peer can never inject unknown ids or sheet paths.
func sanitize(c: Variant) -> Dictionary:
	var out := {"name": "", "sex": "m", "class": DEFAULT_CLASS, "parts": {}, "level": 1}
	if typeof(c) != TYPE_DICTIONARY:
		out["parts"] = default_loadout(out["class"], out["sex"])
		return out
	out["name"] = str(c.get("name", "")).strip_edges().substr(0, 16)
	if not find(sexes(), str(c.get("sex", ""))).is_empty():
		out["sex"] = str(c["sex"])
	if not find(classes(), str(c.get("class", ""))).is_empty() and not character_art(str(c["class"]), out["sex"]).is_empty():
		out["class"] = str(c["class"])
	var parts: Variant = c.get("parts", null)
	if typeof(parts) != TYPE_DICTIONARY:
		parts = default_loadout(out["class"], out["sex"])
	for slot in creator_slots():
		var item := str(parts.get(slot["id"], ""))
		if item != "" and not item_info(out["class"], out["sex"], slot["id"], item).is_empty():
			out["parts"][slot["id"]] = item
		elif not slot.get("optional", true):
			var choices := slot_items(out["class"], out["sex"], slot["id"])
			var fallback: String = default_loadout(out["class"], out["sex"]).get(slot["id"], choices[0] if choices.size() > 0 else "")
			if fallback != "":
				out["parts"][slot["id"]] = fallback
	out["level"] = clampi(int(c.get("level", 1)), 1, 999)
	return out
