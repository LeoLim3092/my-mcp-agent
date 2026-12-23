extends RefCounted
## The screens of this game that the UI audit checks. Add every new screen here.
## Run it with the command in ui-style-guide.md.

const LONG_NAME := "WWWWWWWWWWWWWWWW"  # 16 of the widest letter, the longest legal name


func run(audit) -> void:
	audit.background = Color("#0d1018")  # UITheme.BG
	var game: Node = audit.root.get_node("Game")
	var saves: Node = audit.root.get_node("SaveSystem")
	var catalog: Node = audit.root.get_node("Catalog")
	# Never touch the player's real save. One folder per size, since sizes run together.
	saves.save_dir = "user://ui_audit_saves_" + audit.size_text
	saves.delete_save()

	audit.change_scene_to_file(game.MAIN_MENU)
	await audit.wait(0.5)
	var menu: Node = audit.current_scene
	await audit.shot("main_menu", menu)
	menu._show_modes()
	await audit.wait(0.2)
	await audit.shot("mode_select", menu)
	menu._show_main()
	menu._on_settings()
	await audit.wait(0.2)
	await audit.shot("settings", menu._overlay)

	game.goto_creator()
	await audit.wait(0.5)
	var creator: Node = audit.current_scene
	creator._name_edit.text = LONG_NAME
	creator._apply()
	await audit.wait(0.2)
	await audit.shot("creator", creator)

	var hero: Dictionary = catalog.default_character()
	hero["name"] = LONG_NAME
	game.start_new_offline(catalog.sanitize(hero))
	await audit.wait(0.6)
	var hud: Node = game.world._hud
	await audit.shot("hud", hud._root, false)
	hud.open_pause()
	await audit.wait(0.2)
	await audit.shot("pause", hud._pause)
	for button in hud._pause.find_children("*", "Button", true, false):
		if button.text == "Settings":
			button.pressed.emit()
			await audit.wait(0.2)
			await audit.shot("pause_settings", hud._pause)
			break
	hud.close_pause()

	game.save_now()
	game.goto_main_menu()
	await audit.wait(0.5)
	await audit.shot("main_menu_continue", audit.current_scene)
	saves.delete_save()
