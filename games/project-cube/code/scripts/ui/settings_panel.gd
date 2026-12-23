class_name SettingsPanel
extends PanelContainer
## Settings overlay, used by the main menu and the in-game pause menu.

signal closed


func _ready() -> void:
	theme = UITheme.get_theme()
	process_mode = Node.PROCESS_MODE_ALWAYS
	custom_minimum_size = Vector2(460, 0)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	add_child(v)
	v.add_child(UITheme.label("Settings", "Heading"))

	v.add_child(UITheme.label("Audio", "Muted"))
	for entry in [["Master volume", "master_volume"], ["Music", "music_volume"], ["Sound effects", "sfx_volume"]]:
		v.add_child(_slider_row(entry[0], entry[1]))

	v.add_child(UITheme.label("Display", "Muted"))
	v.add_child(_toggle("Fullscreen", "fullscreen"))
	v.add_child(_toggle("V-Sync", "vsync"))
	v.add_child(_toggle("Show FPS", "show_fps"))
	v.add_child(_toggle("Show player names", "player_name_tags"))

	v.add_child(UITheme.label("Controls", "Muted"))
	var controls := UITheme.label(
		"Move: WASD / arrow keys / left stick, or left-click the ground\n" +
		"Attack: Space or J (pad A)    Skill: K (pad X)\n" +
		"Zoom: mouse wheel or + / -    Menu: Esc (pad Start)")
	controls.add_theme_font_size_override("font_size", 14)
	v.add_child(controls)

	var back := UITheme.button("Back", _close)
	back.name = "Back"
	v.add_child(back)
	back.grab_focus.call_deferred()


func _slider_row(text: String, key: String) -> HBoxContainer:
	var h := HBoxContainer.new()
	var l := UITheme.label(text)
	l.custom_minimum_size.x = 160
	h.add_child(l)
	var s := HSlider.new()
	s.min_value = 0.0
	s.max_value = 1.0
	s.step = 0.05
	s.value = Settings.get_value(key)
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var pct := UITheme.label("%d%%" % roundi(s.value * 100))
	pct.custom_minimum_size.x = 48
	s.value_changed.connect(func(val: float):
		Settings.set_value(key, val)
		pct.text = "%d%%" % roundi(val * 100))
	h.add_child(s)
	h.add_child(pct)
	return h


func _toggle(text: String, key: String) -> CheckButton:
	var c := CheckButton.new()
	c.text = text
	c.button_pressed = Settings.get_value(key)
	c.toggled.connect(func(on: bool): Settings.set_value(key, on))
	return c


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_close()


func _close() -> void:
	closed.emit()
	queue_free()
