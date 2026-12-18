extends Node
## Headless test suite. Run from the repo root:
##   godot --headless --path game res://tests/test_runner.tscn
## Exits with code 0 when every test passes, 1 otherwise.

var _failures := 0
var _passes := 0
var _current := ""


func _ready() -> void:
	SaveSystem.save_dir = "user://test_saves"
	SaveSystem.delete_save()
	for m in get_method_list():
		var n: String = m["name"]
		if n.begins_with("test_"):
			_current = n
			var before := _failures
			await call(n)
			if _failures == before:
				_passes += 1
				print("  ok   ", n)
	SaveSystem.delete_save()
	print("\n%d passed, %d failed" % [_passes, _failures])
	get_tree().quit(1 if _failures > 0 else 0)


func check(cond: bool, msg: String) -> void:
	if not cond:
		_failures += 1
		printerr("  FAIL ", _current, ": ", msg)


func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


# --- Unit tests -------------------------------------------------------------------

func test_direction_mapping() -> void:
	var cases := {Vector2(0, 1): 0, Vector2(-1, 1): 1, Vector2(-1, 0): 2, Vector2(-1, -1): 3,
		Vector2(0, -1): 4, Vector2(1, -1): 5, Vector2(1, 0): 6, Vector2(1, 1): 7}
	for v in cases:
		check(CharacterSprite.vector_to_dir8(v) == cases[v], "dir for %s" % v)
	check(CharacterSprite.vector_to_dir8(Vector2.ZERO) == -1, "zero vector")


func test_sheet_regions_and_mirroring() -> void:
	var s := CharacterSprite.new()
	add_child(s)
	s.set_appearance(Catalog.default_character())
	var body: Sprite2D = s.get_child(0)
	check(body.texture != null and body.texture.get_size() == Vector2(1024, 3840), "body sheet loaded")
	s.play("walk")
	s.set_facing(6)  # E = mirrored W
	check(body.region_rect == Rect2(0, (1 * 5 + 2) * 128, 128, 128), "walk/E row")
	check(body.flip_h, "E is mirrored")
	s.set_facing(4)
	check(not body.flip_h and body.region_rect.position.y == (5 + 4) * 128, "walk/N row")
	check(body.offset == -CharacterSprite.PIVOT, "pivot offset")
	s.play("attack")
	await get_tree().create_timer(0.7).timeout
	check(not s.is_busy() and s.frame == 5, "attack finishes on last frame")
	s.queue_free()


func test_catalog_sanitize() -> void:
	var dirty := {"name": "  A very long name that goes on  ", "sex": "x", "class": "hacker",
		"accent": "cyan", "trim": "nope", "parts": {"hair": "nonexistent"}, "level": 99999}
	var c := Catalog.sanitize(dirty)
	check(c["name"].length() <= 16, "name clipped")
	check(c["sex"] == "m" and c["class"] == "warrior", "unknown ids fall back")
	check(c["accent"] == "cyan", "valid accent kept")
	check(c["trim"] == "red", "invalid trim reset")
	check(c["parts"].is_empty(), "unknown part dropped")
	check(c["level"] == 999, "level clamped")
	check(Catalog.sanitize("garbage")["class"] == "warrior", "non-dict input")
	check(Catalog.body_texture("mage", "f") != null, "mage borrows warrior body until art lands")


func test_save_roundtrip() -> void:
	SaveSystem.delete_save()
	check(not SaveSystem.has_save(), "no save at start")
	check(SaveSystem.load_game().is_empty(), "load without save is empty")
	var c := Catalog.sanitize({"name": "Nyra", "sex": "f", "class": "ranger", "accent": "lime", "trim": "steel"})
	check(SaveSystem.save_game(c, {"x": 12.5, "y": -40.0, "facing": 3}), "save ok")
	var loaded := SaveSystem.load_game()
	check(loaded["character"] == c, "character round-trips")
	check(is_equal_approx(float(loaded["world"]["x"]), 12.5) and int(loaded["world"]["facing"]) == 3, "world round-trips")
	SaveSystem.delete_save()


func test_name_rules() -> void:
	var creator: Control = load("res://scenes/character_creator.tscn").instantiate()
	add_child(creator)
	await get_tree().process_frame
	var edit: LineEdit = creator._name_edit
	for case in [["", false], ["A", false], ["Kael", true], ["Kael-07 X", true], ["bad<name>", false], ["Ångström", true]]:
		edit.text = case[0]
		check(creator._validate() == case[1], "name '%s'" % case[0])
	edit.text = "x"
	creator._validate()
	check(creator._create_btn.disabled, "create disabled for invalid name")
	creator.queue_free()


# --- Integration: offline session, movement, collision, save ----------------------

func test_offline_world_movement_and_save() -> void:
	var c := Catalog.sanitize({"name": "Tester", "sex": "f", "class": "warrior", "accent": "cyan"})
	Net.start_offline(c)
	check(multiplayer.is_server() and multiplayer.get_unique_id() == 1, "offline peer is host")
	check(Net.players.size() == 1, "one registered player")
	Game.pending_world = {}
	var world: Node2D = load("res://scenes/world.tscn").instantiate()
	add_child(world)
	await frames(2)
	var p: Player = world.local_player()
	check(p != null, "local player spawned")
	if p == null:
		return
	check(p.is_multiplayer_authority(), "player owns itself")
	var start := p.position
	Input.action_press("move_right")
	await frames(30)
	check(p.position.x > start.x + 40, "moved right (%s)" % p.position)
	check(p.facing == 6 and p.action == "walk", "faces E and walks")
	Input.action_release("move_right")
	Input.action_press("move_up")
	Input.action_press("move_left")
	await frames(10)
	check(p.facing == 3, "diagonal faces NW (got %d)" % p.facing)
	Input.action_release("move_up")
	Input.action_release("move_left")
	await frames(2)
	check(p.action == "idle", "idle when released")

	Input.action_press("attack")
	await frames(2)
	Input.action_release("attack")
	check(p.action == "attack", "attack plays")
	var pos := p.position
	Input.action_press("move_down")
	await frames(10)
	check(p.position == pos, "cannot move while attacking")
	Input.action_release("move_down")
	await get_tree().create_timer(0.8).timeout
	check(p.action == "idle", "back to idle after attack")

	# Walls hold the player inside the area.
	p.position = Vector2(world.AREA.end.x - 30, 0)
	Input.action_press("move_right")
	await frames(40)
	Input.action_release("move_right")
	check(p.position.x <= world.AREA.end.x, "wall blocks (x=%f)" % p.position.x)

	# Click-to-move.
	p.position = Vector2.ZERO
	p._click_target = Vector2(100, 0)
	await frames(60)
	check(p.position.distance_to(Vector2(100, 0)) < 8.0, "click-to-move arrives (%s)" % p.position)

	check(Game.save_now(), "save during play")
	var saved := SaveSystem.load_game()
	check(saved["character"]["name"] == "Tester", "saved character")
	check(absf(float(saved["world"]["x"]) - p.position.x) < 0.01, "saved position")

	# Continue puts the player back where they saved.
	var saved_pos := p.position
	world.queue_free()
	await frames(2)
	Net.start_offline(saved["character"])
	Game.pending_world = saved["world"]
	var world2: Node2D = load("res://scenes/world.tscn").instantiate()
	add_child(world2)
	await frames(2)
	var p2: Player = world2.local_player()
	check(p2 != null and p2.position.distance_to(saved_pos) < 1.0, "continue restores position")
	world2.queue_free()
	Net.stop()
	SaveSystem.delete_save()


func test_coop_limits() -> void:
	check(Net.MAX_PLAYERS == 6, "co-op cap is 6")
