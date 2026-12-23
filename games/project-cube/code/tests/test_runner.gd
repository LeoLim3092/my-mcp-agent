extends Node
## Headless test suite. Run from the repo root:
##   godot --headless --path games/project-cube/code res://tests/test_runner.tscn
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


func _layer(s: CharacterSprite, key: String) -> Sprite2D:
	return s._layers[key]["sprite"] if s._layers.has(key) else null


func test_sheet_regions_and_mirroring() -> void:
	var s := CharacterSprite.new()
	add_child(s)
	s.set_appearance(Catalog.default_character("warrior", "m"))
	var body := _layer(s, "body")
	check(body != null and body.texture.get_size() == Vector2(1024, 3840), "body sheet loaded")
	for key in ["outfit", "face", "hair", "hat", "weapon"]:
		check(_layer(s, key) != null, "default warrior has %s layer" % key)
	check(_layer(s, "top") == null, "outfit hides top")
	s.play("walk")
	s.set_facing(6)  # E = mirrored W
	check(body.region_rect == Rect2(0, (5 + 2) * 128, 128, 128), "walk/E row")
	check(body.flip_h and _layer(s, "hair").flip_h, "E is mirrored on every layer")
	s.set_facing(4)
	check(not body.flip_h and body.region_rect.position.y == (5 + 4) * 128, "walk/N row")
	check(body.offset == -CharacterSprite.PIVOT, "pivot offset")
	var hair := _layer(s, "hair")
	check(hair.region_rect.position == Vector2(4 * 128, 0), "head part uses dir column, pose row")
	check(_layers_path(s, "hair").ends_with("_uh.png"), "helmet covers crown -> under-hat hair")
	# Weapon on the back: behind in S, in front in N.
	s.play("idle")
	s.set_facing(0)
	check(s.get_child(0) == _layer(s, "weapon"), "S idle: weapon drawn first")
	s.set_facing(4)
	check(s.get_child(s.get_child_count() - 1) == _layer(s, "weapon"), "N idle: weapon drawn last")
	s.play("attack")
	await get_tree().create_timer(0.8).timeout
	check(not s.is_busy() and s.frame == 5, "attack finishes on last frame")
	s.queue_free()


func _layers_path(s: CharacterSprite, key: String) -> String:
	return s._layers[key]["path"] if s._layers.has(key) else ""


func test_every_class_and_part_loads() -> void:
	for cls in ["warrior", "mage", "ranger"]:
		for sex in ["m", "f"]:
			var art := Catalog.character_art(cls, sex)
			check(not art.is_empty(), "%s/%s in manifest" % [cls, sex])
			for slot in art.get("parts", {}):
				for item in art["parts"][slot]:
					var info: Dictionary = art["parts"][slot][item]
					for k in ["sheet", "under_hat_sheet", "over_sheet", "hair_mask"]:
						if info.has(k) and Catalog.sheet(info[k]) == null:
							check(false, "missing %s %s" % [k, info[k]])
	var mage := CharacterSprite.new()
	add_child(mage)
	mage.set_appearance(Catalog.default_character("mage", "f"))
	check(_layer(mage, "orb") != null and _layer(mage, "weapon") != null, "mage has orb and staff")
	mage.queue_free()


func test_clothing_layers_and_hair_mask() -> void:
	var s := CharacterSprite.new()
	add_child(s)
	s.set_appearance(Catalog.sanitize({"sex": "f", "class": "ranger", "parts": {
		"face": "freckled", "hair": "twin_tails", "hat": "headset_band", "top": "crew_tee",
		"bottom": "cargo_pants", "gloves": "tactical", "feet": "sneakers", "belt": "utility_belt"}}))
	for key in ["top", "top_over", "bottom", "gloves", "feet", "belt"]:
		check(_layer(s, key) != null, "clothing layer %s" % key)
	check(not _layers_path(s, "hair").ends_with("_uh.png"), "open headset keeps full hair")
	check(_layer(s, "hair").material != null and s._mask_tex != null, "hat applies hair mask")
	var order := s.layer_order({"weapon_draw": "last"})
	check(order.find("top_over") == order.find("belt") + 1, "sleeves drawn right after belt")
	check(order.find("hat") > order.find("hair"), "hat over hair")
	s.queue_free()


func test_catalog_sanitize() -> void:
	var dirty := {"name": "  A very long name that goes on  ", "sex": "x", "class": "hacker",
		"parts": {"hair": "nonexistent", "face": "res://evil.png", "hat": "beanie"}, "level": 99999}
	var c := Catalog.sanitize(dirty)
	check(c["name"].length() <= 16, "name clipped")
	check(c["sex"] == "m" and c["class"] == "warrior", "unknown ids fall back")
	check(not c["parts"].has("hair"), "unknown hair dropped")
	check(c["parts"]["face"] == "determined", "required face falls back to default")
	check(c["parts"]["hat"] == "beanie", "valid hat kept")
	check(c["level"] == 999, "level clamped")
	check(Catalog.sanitize("garbage")["parts"].has("outfit"), "non-dict input gets default look")
	check(Catalog.sanitize({"class": "mage", "sex": "f"})["parts"] == Catalog.default_loadout("mage", "f"), "missing parts -> defaults")


func test_save_roundtrip() -> void:
	SaveSystem.delete_save()
	check(not SaveSystem.has_save(), "no save at start")
	check(SaveSystem.load_game().is_empty(), "load without save is empty")
	var c := Catalog.sanitize({"name": "Nyra", "sex": "f", "class": "ranger", "parts": {"face": "cool", "hair": "bob", "top": "zip_jacket"}})
	check(SaveSystem.save_game(c, {"x": 12.5, "y": -40.0, "facing": 3}), "save ok")
	var loaded := SaveSystem.load_game()
	check(loaded["character"] == c, "character round-trips")
	check(is_equal_approx(float(loaded["world"]["x"]), 12.5) and int(loaded["world"]["facing"]) == 3, "world round-trips")
	# Version 1 saves (before part sheets) load with the class's default look.
	DirAccess.make_dir_recursive_absolute(SaveSystem.save_dir)
	var f := FileAccess.open(SaveSystem.save_dir + "/continue.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"version": 1, "character": {"name": "Old", "sex": "m", "class": "mage", "accent": "cyan", "parts": {}}, "world": {}}))
	f.close()
	check(SaveSystem.load_game()["character"]["parts"] == Catalog.default_loadout("mage", "m"), "v1 save migrates")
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
	var c := Catalog.sanitize({"name": "Tester", "sex": "f", "class": "warrior"})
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
