class_name Player
extends CharacterBody2D
## A playable character. The node is named after its owner's peer id and that
## peer has authority over it: it reads input and moves locally, and a
## MultiplayerSynchronizer sends position, facing and action to the others.
## Offline there is one peer (id 1), so the same code path runs.

const SPEED := 150.0
const ARRIVE_RADIUS := 4.0

var peer_id := 1
var character: Dictionary = {}
var sprite: CharacterSprite

## Replicated state.
@export var facing := 0:
	set(v):
		facing = v
		if sprite: sprite.set_facing(v)
@export var action := "idle":
	set(v):
		action = v
		if sprite: sprite.play(v)
@export var action_serial := 0:  ## bumps so one-shot actions replay remotely
	set(v):
		if v != action_serial and sprite and not is_multiplayer_authority():
			sprite.play(action, true)
		action_serial = v

var _click_target: Variant = null
var _name_label: Label
var _camera: Camera2D


static func create(id: int, char_data: Dictionary, at: Vector2) -> Player:
	var p := Player.new()
	p.peer_id = id
	p.name = str(id)
	p.character = char_data
	p.position = at
	return p


func _ready() -> void:
	set_multiplayer_authority(peer_id)
	motion_mode = CharacterBody2D.MOTION_MODE_FLOATING
	var shape := CollisionShape2D.new()
	var capsule := CapsuleShape2D.new()
	capsule.radius = 12.0
	capsule.height = 24.0
	shape.shape = capsule
	shape.rotation = PI / 2.0
	add_child(shape)

	sprite = CharacterSprite.new()
	sprite.set_appearance(character)
	sprite.set_facing(facing)
	sprite.action_finished.connect(_on_action_finished)
	add_child(sprite)

	_name_label = Label.new()
	_name_label.text = character.get("name", "")
	_name_label.add_theme_font_size_override("font_size", 12)
	_name_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	_name_label.add_theme_constant_override("outline_size", 4)
	_name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_name_label.size = Vector2(160, 16)
	_name_label.position = Vector2(-80, 2)
	_name_label.visible = Settings.get_value("player_name_tags")
	add_child(_name_label)
	Settings.changed.connect(func(): _name_label.visible = Settings.get_value("player_name_tags"))

	_add_synchronizer()
	if is_multiplayer_authority():
		_camera = Camera2D.new()
		_camera.position_smoothing_enabled = true
		_camera.position_smoothing_speed = 10.0
		_camera.offset = Vector2(0, -40)
		_camera.zoom = Vector2(2, 2)
		add_child(_camera)
		_camera.make_current()


func _add_synchronizer() -> void:
	var cfg := SceneReplicationConfig.new()
	for prop in [":position", ":facing", ":action", ":action_serial"]:
		var path := NodePath("." + prop)
		cfg.add_property(path)
		cfg.property_set_spawn(path, true)
		cfg.property_set_replication_mode(path,
			SceneReplicationConfig.REPLICATION_MODE_ALWAYS if prop == ":position"
			else SceneReplicationConfig.REPLICATION_MODE_ON_CHANGE)
	var sync := MultiplayerSynchronizer.new()
	sync.name = "Sync"
	sync.replication_config = cfg
	add_child(sync)


func _draw() -> void:
	# Blob shadow under the feet (the art has no cast shadow).
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.42))
	draw_circle(Vector2.ZERO, 22.0, Color(0, 0, 0, 0.35))


func _unhandled_input(event: InputEvent) -> void:
	if not is_multiplayer_authority():
		return
	if event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_LEFT:
				_click_target = get_global_mouse_position()
			MOUSE_BUTTON_WHEEL_UP:
				_zoom(1)
			MOUSE_BUTTON_WHEEL_DOWN:
				_zoom(-1)
	elif event.is_action_pressed("zoom_in"):
		_zoom(1)
	elif event.is_action_pressed("zoom_out"):
		_zoom(-1)


func _zoom(step: int) -> void:
	if _camera:
		var z := clampf(_camera.zoom.x + step, 1.0, 4.0)
		_camera.zoom = Vector2(z, z)


func _physics_process(_delta: float) -> void:
	if not is_multiplayer_authority():
		return
	if sprite.is_busy():
		velocity = Vector2.ZERO
		return
	if Input.is_action_just_pressed("attack"):
		_do_action("attack")
		return
	if Input.is_action_just_pressed("skill"):
		_do_action("skill")
		return

	var dir := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if dir != Vector2.ZERO:
		_click_target = null
	elif _click_target != null:
		var to: Vector2 = _click_target - global_position
		if to.length() <= ARRIVE_RADIUS:
			_click_target = null
		else:
			dir = to.normalized()

	velocity = dir * SPEED
	move_and_slide()
	if _click_target != null and get_slide_collision_count() > 0 and get_real_velocity().length() < 5.0:
		_click_target = null  # blocked by a wall, stop trying

	if dir != Vector2.ZERO:
		facing = CharacterSprite.vector_to_dir8(dir)
		action = "walk"
	else:
		action = "idle"


func _do_action(a: String) -> void:
	_click_target = null
	velocity = Vector2.ZERO
	action = a
	action_serial += 1
	sprite.play(a, true)


func _on_action_finished(_a: String) -> void:
	if is_multiplayer_authority() and action != "dead":
		action = "idle"


func get_save_state() -> Dictionary:
	return {"x": position.x, "y": position.y, "facing": facing}
