class_name CharacterSprite
extends Node2D
## Draws a character from layered sprite sheets, RO-style: 5 rendered
## directions (S, SW, W, NW, N) with SE, E and NE mirrored, six actions, and the
## sprite's pivot (64, 116) on this node's origin (the character's ground point).
##
## Body sheets: 128 px cells, 8 columns (frames) x 30 rows (6 actions x 5 dirs).
## Head part sheets: 128 px cells, 5 columns (dirs) x 3 rows (upright, hurt,
## lying), placed by the per-frame head offset from the body's frame JSON.

signal action_finished(action: String)

const CELL := 128
const PIVOT := Vector2(64, 116)
const ACTIONS := ["idle", "walk", "attack", "skill", "hurt", "dead"]
const FRAME_COUNT := {"idle": 4, "walk": 8, "attack": 6, "skill": 4, "hurt": 2, "dead": 1}
const FPS := {"idle": 5.0, "walk": 11.0, "attack": 12.0, "skill": 8.0, "hurt": 8.0, "dead": 1.0}
const LOOPING := {"idle": true, "walk": true}
const DIR_NAMES := ["s", "sw", "w", "nw", "n"]
## 8-way facing (S, SW, W, NW, N, NE, E, SE) -> [rendered dir, mirrored].
const DIR8 := [[0, false], [1, false], [2, false], [3, false], [4, false], [3, true], [2, true], [1, true]]
const HEAD_POSES := ["upright", "hurt", "lying"]
const SOURCE_ACCENT := Color("#ff7a00")
const SOURCE_TRIM := [Color("#561c24"), Color("#862a30"), Color("#b23a3a")]
const SWAP_SHADER := preload("res://shaders/palette_swap.gdshader")

var action := "idle"
var facing := 0  ## 0..7, see DIR8
var frame := 0

var _time := 0.0
var _finished := false
var _body: Sprite2D
var _head_layers: Array[Sprite2D] = []
var _frame_meta: Dictionary = {}
var _material: ShaderMaterial


func _init() -> void:
	_material = ShaderMaterial.new()
	_material.shader = SWAP_SHADER
	_body = _make_layer()
	_body.material = _material


func _make_layer() -> Sprite2D:
	var s := Sprite2D.new()
	s.centered = false
	s.offset = -PIVOT
	s.region_enabled = true
	add_child(s)
	return s


## Apply a sanitized character dictionary (see Catalog.sanitize).
func set_appearance(character: Dictionary) -> void:
	var sex: String = character.get("sex", "m")
	var cls: String = character.get("class", "warrior")
	_body.texture = Catalog.body_texture(cls, sex)
	_frame_meta = Catalog.frame_meta(cls, sex)
	for layer in _head_layers:
		layer.queue_free()
	_head_layers.clear()
	# Head parts (hair, face, hat, earrings) get layers once their sheets exist.
	for slot in Catalog.part_slots():
		var item_id: String = character.get("parts", {}).get(slot["id"], "")
		if item_id == "" or slot.get("region") != "head":
			continue
		var item := Catalog.find(slot.get("items", []), item_id)
		var path: String = item.get("sheets", {}).get(sex, "")
		if path != "" and ResourceLoader.exists(path):
			var layer := _make_layer()
			layer.texture = load(path)
			_head_layers.append(layer)
	_set_colors(Catalog.accent_color(character.get("accent", "orange")), Catalog.trim_ramp(character.get("trim", "red")))
	_refresh()


func _set_colors(accent: Color, trim: PackedColorArray) -> void:
	var src := PackedVector3Array([_v3(SOURCE_ACCENT)])
	var dst := PackedVector3Array([_v3(accent)])
	for i in mini(SOURCE_TRIM.size(), trim.size()):
		src.append(_v3(SOURCE_TRIM[i]))
		dst.append(_v3(trim[i]))
	_material.set_shader_parameter("swap_count", src.size())
	_material.set_shader_parameter("src_colors", src)
	_material.set_shader_parameter("dst_colors", dst)


func _v3(c: Color) -> Vector3:
	return Vector3(c.r, c.g, c.b)


## White hit flash, 0..1.
func set_flash(amount: float) -> void:
	_material.set_shader_parameter("flash_color", Color(1, 1, 1, amount))


func play(new_action: String, restart: bool = false) -> void:
	if not FRAME_COUNT.has(new_action):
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
	return not LOOPING.has(action) and not _finished


func _process(delta: float) -> void:
	if _finished:
		return
	_time += delta
	var step: float = 1.0 / float(FPS[action])
	while _time >= step:
		_time -= step
		frame += 1
		if frame >= FRAME_COUNT[action]:
			if LOOPING.has(action):
				frame = 0
			else:
				frame = FRAME_COUNT[action] - 1
				_finished = true
				_refresh()
				action_finished.emit(action)
				return
		_refresh()


func _refresh() -> void:
	var rdir: int = DIR8[facing][0]
	var mirrored: bool = DIR8[facing][1]
	var row := ACTIONS.find(action) * DIR_NAMES.size() + rdir
	_body.region_rect = Rect2(frame * CELL, row * CELL, CELL, CELL)
	_body.flip_h = mirrored
	if _head_layers.is_empty():
		return
	var meta: Dictionary = _frame_meta.get("%s_%s_%02d" % [action, DIR_NAMES[rdir], frame], {})
	var off: Array = meta.get("head_offset", [0, 0])
	var pose := maxi(HEAD_POSES.find(str(meta.get("head_pose", "upright"))), 0)
	for layer in _head_layers:
		layer.region_rect = Rect2(rdir * CELL, pose * CELL, CELL, CELL)
		layer.flip_h = mirrored
		layer.position = Vector2(-off[0] if mirrored else off[0], off[1])
