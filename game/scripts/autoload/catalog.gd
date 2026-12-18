extends Node
## Character catalog: classes, sexes, colour options and part slots.
## Loaded from res://data/characters.json so new art needs no code change.

const DATA_PATH := "res://data/characters.json"
const FALLBACK_CLASS := "warrior"

var data: Dictionary = {}
var _textures: Dictionary = {}
var _frames: Dictionary = {}


func _ready() -> void:
	load_catalog()


func load_catalog(path: String = DATA_PATH) -> void:
	var text := FileAccess.get_file_as_string(path)
	var parsed: Variant = JSON.parse_string(text)
	if typeof(parsed) != TYPE_DICTIONARY:
		push_error("Catalog: could not parse %s" % path)
		data = {"sexes": [], "classes": [], "accents": [], "trims": [], "part_slots": []}
		return
	data = parsed


func sexes() -> Array: return data.get("sexes", [])
func classes() -> Array: return data.get("classes", [])
func accents() -> Array: return data.get("accents", [])
func trims() -> Array: return data.get("trims", [])
func part_slots() -> Array: return data.get("part_slots", [])


func find(list: Array, id: String) -> Dictionary:
	for entry in list:
		if entry.get("id") == id:
			return entry
	return {}


func get_class_info(id: String) -> Dictionary:
	return find(classes(), id)


func accent_color(id: String) -> Color:
	var a := find(accents(), id)
	return Color(a.get("color", "#ff7a00"))


func trim_ramp(id: String) -> PackedColorArray:
	var t := find(trims(), id)
	var out := PackedColorArray()
	for hex in t.get("ramp", ["#561c24", "#862a30", "#b23a3a"]):
		out.append(Color(hex))
	return out


## True when the class has its own sprite sheets for this sex.
func has_own_art(class_id: String, sex: String) -> bool:
	var c := get_class_info(class_id)
	return c.get("art_ready", false) and c.get("body", {}).has(sex)


## Body sheet for a class and sex. Classes still in production borrow the
## Warrior body so the game stays playable; the creator says so.
func body_texture(class_id: String, sex: String) -> Texture2D:
	var cls := class_id if has_own_art(class_id, sex) else FALLBACK_CLASS
	var path: String = get_class_info(cls).get("body", {}).get(sex, "")
	if path == "":
		return null
	if not _textures.has(path):
		_textures[path] = load(path)
	return _textures[path]


## Per-frame metadata (weapon draw order, head anchor/offset) for a body sheet.
func frame_meta(class_id: String, sex: String) -> Dictionary:
	var cls := class_id if has_own_art(class_id, sex) else FALLBACK_CLASS
	var path: String = get_class_info(cls).get("frames", {}).get(sex, "")
	if path == "":
		return {}
	if not _frames.has(path):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		_frames[path] = parsed if typeof(parsed) == TYPE_DICTIONARY else {}
	return _frames[path]


## A valid default character appearance.
func default_character() -> Dictionary:
	return {
		"name": "",
		"sex": "m",
		"class": FALLBACK_CLASS,
		"accent": "orange",
		"trim": "red",
		"parts": {},
		"level": 1,
	}


## Returns a copy of `c` with every field checked against the catalog, so a
## save file or a network peer can never inject unknown ids.
func sanitize(c: Variant) -> Dictionary:
	var out := default_character()
	if typeof(c) != TYPE_DICTIONARY:
		return out
	var n := str(c.get("name", "")).strip_edges().substr(0, 16)
	out["name"] = n
	if not find(sexes(), str(c.get("sex", ""))).is_empty():
		out["sex"] = str(c["sex"])
	if not find(classes(), str(c.get("class", ""))).is_empty():
		out["class"] = str(c["class"])
	if not find(accents(), str(c.get("accent", ""))).is_empty():
		out["accent"] = str(c["accent"])
	if not find(trims(), str(c.get("trim", ""))).is_empty():
		out["trim"] = str(c["trim"])
	var parts: Variant = c.get("parts", {})
	if typeof(parts) == TYPE_DICTIONARY:
		for slot in part_slots():
			var item := str(parts.get(slot["id"], ""))
			if item != "" and not find(slot.get("items", []), item).is_empty():
				out["parts"][slot["id"]] = item
	out["level"] = clampi(int(c.get("level", 1)), 1, 999)
	return out
