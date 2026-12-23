extends Node
## Walks through menu -> creator -> world and saves screenshots. Needs a display:
##   xvfb-run godot --path games/project-cube/code --rendering-driver opengl3 res://tests/screenshot_tour.tscn -- <out_dir>

var out_dir := "user://tour"


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		out_dir = args[0]
	DirAccess.make_dir_recursive_absolute(out_dir)
	SaveSystem.save_dir = "user://tour_saves"
	SaveSystem.delete_save()
	_run.call_deferred()


func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out_dir, name])
	print("shot ", name)


## One sheet with every class and sex in their default look, all 8 directions.
func shot_classes() -> void:
	var holder := Node2D.new()
	var bg := ColorRect.new()
	bg.color = Color("#151a26")
	bg.size = Vector2(1280, 720)
	holder.add_child(bg)
	var y := 0
	for cls in ["warrior", "mage", "ranger"]:
		for sex in ["m", "f"]:
			var c := Catalog.default_character(cls, sex)
			for d in 8:
				var s := CharacterSprite.new()
				s.set_appearance(c)
				s.set_facing(d)
				s.position = Vector2(80 + d * 150, 112 + y * 116)
				holder.add_child(s)
			y += 1
	var layer := CanvasLayer.new()
	layer.layer = 50
	layer.add_child(holder)
	get_tree().root.add_child(layer)
	await wait(0.3)
	await shot("05b_all_classes")
	layer.queue_free()


func wait(sec: float) -> void:
	await get_tree().create_timer(sec, true, false, true).timeout


func _run() -> void:
	# Detach from current_scene so scene changes do not free the tour.
	get_tree().current_scene = null
	get_tree().change_scene_to_file(Game.MAIN_MENU)
	await wait(0.6)
	await shot("01_main_menu")
	var menu := get_tree().current_scene
	menu._show_modes()
	await wait(0.2)
	await shot("02_mode_select")
	menu._on_settings()
	await wait(0.2)
	await shot("03_settings")

	Game.goto_creator()
	await wait(0.4)
	var cr := get_tree().current_scene
	cr._name_edit.text = "Nyra"
	cr.character["name"] = "Nyra"
	cr.character["sex"] = "f"
	cr.character["parts"] = {"face": "fierce", "hair": "twin_tails", "hat": "headset_band", "earrings": "hoops", "top": "zip_jacket", "bottom": "utility_skirt", "gloves": "fingerless", "feet": "sneakers", "belt": "utility_belt", "necklace": "glowing_collar"}
	cr._apply()
	cr._preview.set_facing(1)
	await wait(0.5)
	await shot("04_creator_custom")
	cr.character["class"] = "mage"
	cr.character["parts"] = Catalog.default_loadout("mage", "f")
	cr._apply()
	cr._preview.play("attack", true)
	await wait(0.15)
	await shot("05_creator_mage")
	await shot_classes()
	cr.character["class"] = "ranger"
	cr.character["sex"] = "m"
	cr.character["parts"] = Catalog.default_loadout("ranger", "m")
	cr._apply()
	cr._on_create()
	await wait(0.6)
	await shot("06_world_spawn")

	Input.action_press("move_right")
	Input.action_press("move_down")
	await wait(0.9)
	await shot("07_world_walk_se")
	Input.action_release("move_right")
	Input.action_release("move_down")
	Input.action_press("move_up")
	await wait(1.6)
	Input.action_release("move_up")
	await wait(0.1)
	Input.action_press("attack")
	await wait(0.2)
	Input.action_release("attack")
	await shot("08_world_attack_n")
	await wait(0.8)
	Input.action_press("move_left")
	await wait(1.6)
	Input.action_release("move_left")
	await wait(0.3)
	await shot("09_world_props")
	Game.world.get_node("Hud").open_pause() if Game.world.has_node("Hud") else Game.world._hud.open_pause()
	await wait(0.2)
	await shot("10_pause_menu")
	Game.world._hud.close_pause()
	Game.save_now()
	Game.goto_main_menu()
	await wait(0.5)
	await shot("11_main_menu_continue")
	SaveSystem.delete_save()
	get_tree().quit()
