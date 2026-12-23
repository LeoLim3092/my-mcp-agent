class_name CharacterSprite
extends Node2D
## Draws a character from the art pipeline's layered sheets (see
## res://data/character_manifest.json), RO-style: 5 rendered directions (S, SW,
## W, NW, N) with SE, E and NE mirrored, six actions, and the pivot (64, 116) on
## this node's origin, which is the character's ground point.
##
## Body-region sheets: 128 px cells, column = frame, row = action row + dir.
## Head sheets (face, hair, earrings, hat): column = dir, row = head pose,
## shifted by the frame's head_offset. Hats erase hair through a hair mask.
## Layer order follows the manifest's draw_order and per-frame weapon/orb rules.

signal action_finished(action: String)

const CELL := 128
const PIVOT := Vector2(64, 116)
const DIR_NAMES := ["s", "sw", "w", "nw", "n"]
## 8-way facing (S, SW, W, NW, N, NE, E, SE) -> [rendered dir, mirrored].
const DIR8 := [[0, false], [1, false], [2, false], [3, false], [4, false], [3, true], [2, true], [1, true]]
const HEAD_SLOTS := ["face", "hair", "earrings", "hat"]
const HIDDEN_BY_OUTFIT := ["feet", "bottom", "top", "gloves"]
const MASK_SHADER := preload("res://shaders/hair_mask.gdshader")

var action := "idle"
var facing := 0  ## 0..7, see DIR8
var frame := 0
var character: Dictionary = {}

var _time := 0.0
var _finished := false
var _layers: Dictionary = {}  ## layer key -> {sprite, region: "body"/"head", path}
var _order_sig := ""
var _hair_material: ShaderMaterial
var _mask_tex: Texture2D


func _actions() -> Dictionary:
	return Catalog.manifest.get("actions", {})


## Apply a sanitized character dictionary (see Catalog.sanitize).
func set_appearance(c: Dictionary) -> void:
	character = c
	for key in _layers:
		_layers[key]["sprite"].queue_free()
	_layers.clear()
	_order_sig = ""
	var cls: String = c.get("class", "warrior")
	var sex: String = c.get("sex", "m")
	var parts: Dictionary = c.get("parts", {})
	var has_outfit := parts.has("outfit")
	var hat_info := Catalog.item_info(cls, sex, "hat", parts.get("hat", "")) if parts.has("hat") else {}

	# Fixed per-class layers.
	for slot in ["body", "weapon", "orb"]:
		var items := Catalog.slot_items(cls, sex, slot)
		if items.size() > 0:
			_add_layer(slot, "body", Catalog.item_info(cls, sex, slot, items[0]).get("sheet", ""))
	# Chosen parts.
	for slot in parts:
		if has_outfit and slot in HIDDEN_BY_OUTFIT:
			continue
		var info := Catalog.item_info(cls, sex, slot, parts[slot])
		if info.is_empty():
			continue
		var path: String = info.get("sheet", "")
		if slot == "hair" and hat_info.get("covers_crown", false):
			path = info.get("under_hat_sheet", path)
		_add_layer(slot, "head" if slot in HEAD_SLOTS else "body", path)
		if slot == "top" and info.has("over_sheet"):
			_add_layer("top_over", "body", info["over_sheet"])

	_mask_tex = Catalog.sheet(hat_info.get("hair_mask", "")) if not hat_info.is_empty() else null
	if _layers.has("hair"):
		_hair_material = ShaderMaterial.new()
		_hair_material.shader = MASK_SHADER
		var hair_sprite: Sprite2D = _layers["hair"]["sprite"]
		hair_sprite.material = _hair_material
		_hair_material.set_shader_parameter("use_mask", _mask_tex != null)
		_hair_material.set_shader_parameter("hair_sheet_size", hair_sprite.texture.get_size())
		if _mask_tex:
			_hair_material.set_shader_parameter("mask_tex", _mask_tex)
			_hair_material.set_shader_parameter("mask_sheet_size", _mask_tex.get_size())
	_refresh()


func _add_layer(key: String, region: String, path: String) -> void:
	var tex := Catalog.sheet(path)
	if tex == null:
		return
	var s := Sprite2D.new()
	s.name = key
	s.centered = false
	s.offset = -PIVOT
	s.region_enabled = true
	s.texture = tex
	add_child(s)
	_layers[key] = {"sprite": s, "region": region, "path": path}


## Layer keys in back-to-front order for one frame.
func layer_order(info: Dictionary) -> Array:
	var stack: Array = []
	for slot in Catalog.manifest.get("draw_order", []):
		if slot == "weapon" or (slot == "orb" and info.get("orb_draw", "") == "first"):
			continue
		if _layers.has(slot):
			stack.append(slot)
		if slot == "belt" and _layers.has("top_over"):
			stack.append("top_over")
	if _layers.has("orb") and info.get("orb_draw", "") == "first":
		stack.push_front("orb")
	if _layers.has("weapon"):
		if info.get("weapon_draw", "first") == "first":
			stack.push_front("weapon")
		else:
			stack.append("weapon")
	return stack


## Hit flash (0..1).
func set_flash(amount: float) -> void:
	modulate = Color(1, 1, 1).lerp(Color(2.5, 2.5, 2.5), amount)


func play(new_action: String, restart: bool = false) -> void:
	if not _actions().has(new_action):
		return
	if new_action == action and not restart:
		return
	action = new_action
	frame = 0
	_time = 0.0
	_finished = false
	_refresh()


func set_facing(dir8: int) -> void:
	dir8 = posmod(dir8, 8)
	if dir8 != facing:
		facing = dir8
		_refresh()


## Maps a movement vector to an 8-way facing index (screen space, +y is down).
static func vector_to_dir8(v: Vector2) -> int:
	if v.length_squared() < 0.0001:
		return -1
	return posmod(roundi(atan2(-v.x, v.y) / (PI / 4.0)), 8)


func is_busy() -> bool:
	return not _actions().get(action, {}).get("loop", true) and not _finished


func _process(delta: float) -> void:
	var a: Dictionary = _actions().get(action, {})
	if _finished or a.is_empty():
		return
	_time += delta
	var step: float = 1.0 / float(a.get("fps", 8))
	while _time >= step:
		_time -= step
		frame += 1
		if frame >= int(a["frames"]):
			if a.get("loop", false):
				frame = 0
			else:
				frame = int(a["frames"]) - 1
				_finished = true
				_refresh()
				action_finished.emit(action)
				return
		_refresh()


func _head_row(path: String, pose: String) -> int:
	var rows: Dictionary = Catalog.manifest.get("head_sheet", {}).get("rows", {})
	if action == "hurt" and frame == 0 and pose == "hurt":
		return rows.get("hurt_flash", 1)
	if action == "idle" and pose == "upright" and Catalog.has_pulse_rows(path):
		return rows.get("pulse0", 0) if frame == 0 else (rows.get("pulse1", 0) if frame % 2 == 1 else rows.get("upright", 0))
	return rows.get(pose, 0)


func _refresh() -> void:
	if _layers.is_empty():
		return
	var rdir: int = DIR8[facing][0]
	var mirrored: bool = DIR8[facing][1]
	var a: Dictionary = _actions().get(action, {})
	var body_row: int = int(a.get("first_row", 0)) + rdir
	var info := Catalog.frame_info(character.get("class", ""), character.get("sex", ""), action, DIR_NAMES[rdir], frame)
	var off: Array = info.get("head_offset", [0, 0])
	var pose: String = info.get("head_pose", "upright")
	var head_pos := Vector2(-off[0] if mirrored else off[0], off[1])

	for key in _layers:
		var layer: Dictionary = _layers[key]
		var s: Sprite2D = layer["sprite"]
		s.flip_h = mirrored
		if layer["region"] == "body":
			s.region_rect = Rect2(frame * CELL, body_row * CELL, CELL, CELL)
			s.position = Vector2.ZERO
		else:
			var row := _head_row(layer["path"], pose)
			s.region_rect = Rect2(rdir * CELL, row * CELL, CELL, CELL)
			s.position = head_pos
			if key == "hair" and _mask_tex:
				var mask_rows: Dictionary = Catalog.manifest.get("hair_mask", {}).get("rows", {})
				_hair_material.set_shader_parameter("hair_cell_origin", s.region_rect.position)
				_hair_material.set_shader_parameter("mask_cell_origin", Vector2(rdir * CELL, int(mask_rows.get(pose, 0)) * CELL))

	var order := layer_order(info)
	var sig := ",".join(order)
	if sig != _order_sig:
		_order_sig = sig
		for i in order.size():
			move_child(_layers[order[i]]["sprite"], i)
