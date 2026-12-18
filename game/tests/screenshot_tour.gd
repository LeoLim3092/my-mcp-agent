extends Node
## Walks through menu -> creator -> world and saves screenshots. Needs a display:
##   xvfb-run godot --path game --rendering-driver opengl3 res://tests/screenshot_tour.tscn -- <out_dir>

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
	cr.character["accent"] = "cyan"
	cr.character["trim"] = "steel"
	cr._apply()
	cr._preview.set_facing(1)
	await wait(0.5)
	await shot("04_creator_f_cyan")
	cr.character["class"] = "mage"
	cr._apply()
	cr._preview.play("attack", true)
	await wait(0.15)
	await shot("05_creator_mage_placeholder")
	cr.character["class"] = "warrior"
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
