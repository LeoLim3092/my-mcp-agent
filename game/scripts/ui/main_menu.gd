extends Control
## Title screen: Start Game, Continue, Settings, Exit.

var _menu: VBoxContainer
var _mode_menu: VBoxContainer
var _overlay: Control
var _showcase: CharacterSprite
var _turn_time := 0.0


func _ready() -> void:
	theme = UITheme.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(Backdrop.new())

	var root := MarginContainer.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		root.add_theme_constant_override("margin_" + side, 64)
	add_child(root)

	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 10)
	col.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	col.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	root.add_child(col)
	col.add_child(UITheme.label("NEON FRONTIER", "Title"))
	col.add_child(UITheme.label("working title  ·  sci-fi action RPG", "Muted"))
	var gap := Control.new()
	gap.custom_minimum_size.y = 24
	col.add_child(gap)

	_menu = VBoxContainer.new()
	_menu.add_theme_constant_override("separation", 10)
	_menu.custom_minimum_size.x = 300
	col.add_child(_menu)
	var start := _menu_button("Start Game", _show_modes)
	start.name = "StartGame"
	var cont := _menu_button("Continue", _on_continue)
	cont.name = "Continue"
	var save := SaveSystem.load_game()
	if save.is_empty():
		cont.disabled = true
		cont.tooltip_text = "No saved game yet."
	else:
		cont.text = "Continue  —  %s" % save["character"]["name"]
	_menu_button("Settings", _on_settings).name = "Settings"
	_menu_button("Exit", Game.quit_game).name = "Exit"

	_mode_menu = VBoxContainer.new()
	_mode_menu.add_theme_constant_override("separation", 10)
	_mode_menu.custom_minimum_size.x = 300
	_mode_menu.visible = false
	col.add_child(_mode_menu)
	_mode_menu.add_child(UITheme.label("Choose a mode", "Heading"))
	var offline := UITheme.button("Offline", Game.goto_creator, "BigButton")
	offline.name = "Offline"
	_mode_menu.add_child(offline)
	var coop := UITheme.button("Co-op  (up to %d players)" % Net.MAX_PLAYERS, func(): pass, "BigButton")
	coop.name = "Coop"
	coop.disabled = true
	coop.tooltip_text = "Online co-op is planned. The game already runs on the multiplayer API."
	_mode_menu.add_child(coop)
	_mode_menu.add_child(UITheme.label("Co-op is coming in a later build.", "Muted"))
	_mode_menu.add_child(UITheme.button("Back", _show_main))

	var version := UITheme.label("build 0.1  ·  offline", "Muted")
	version.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	version.position -= Vector2(16, 12)
	version.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	version.grow_vertical = Control.GROW_DIRECTION_BEGIN
	add_child(version)

	_showcase = CharacterSprite.new()
	var shown: Dictionary = save["character"] if not save.is_empty() else Catalog.default_character()
	_showcase.set_appearance(shown)
	_showcase.scale = Vector2(3, 3)
	add_child(_showcase)
	_place_showcase()
	resized.connect(_place_showcase)

	start.grab_focus.call_deferred()


func _menu_button(text: String, cb: Callable) -> Button:
	var b := UITheme.button(text, cb, "BigButton")
	_menu.add_child(b)
	return b


func _place_showcase() -> void:
	if _showcase:
		_showcase.position = Vector2(size.x * 0.72, size.y * 0.80)


func _process(delta: float) -> void:
	_turn_time += delta
	if _turn_time > 1.6:
		_turn_time = 0.0
		_showcase.set_facing(_showcase.facing + 1)


func _show_modes() -> void:
	_menu.visible = false
	_mode_menu.visible = true
	_mode_menu.get_node("Offline").grab_focus()


func _show_main() -> void:
	_mode_menu.visible = false
	_menu.visible = true
	_menu.get_node("StartGame").grab_focus()


func _on_continue() -> void:
	if not Game.continue_offline():
		_menu.get_node("Continue").disabled = true


func _on_settings() -> void:
	if is_instance_valid(_overlay):
		return
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.55)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overlay = Control.new()
	_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overlay.add_child(dim)
	_overlay.add_child(center)
	var panel := SettingsPanel.new()
	panel.closed.connect(func():
		_overlay.queue_free()
		_menu.get_node("Settings").grab_focus())
	center.add_child(panel)
	add_child(_overlay)


func _unhandled_input(event: InputEvent) -> void:
	if _mode_menu.visible and event.is_action_pressed("ui_cancel"):
		_show_main()
