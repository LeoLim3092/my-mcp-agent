class_name Hud
extends CanvasLayer
## In-game HUD (character card, mode, controls hint) and the pause menu.

var _root: Control
var _name: Label
var _sub: Label
var _hp: ProgressBar
var _en: ProgressBar
var _mode: Label
var _fps: Label
var _toast: Label
var _pause: Control
var _player: Player


func _ready() -> void:
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS
	_root = Control.new()
	_root.theme = UITheme.get_theme()
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)

	var card := PanelContainer.new()
	card.position = Vector2(16, 16)
	card.custom_minimum_size = Vector2(260, 0)
	card.add_theme_stylebox_override("panel", UITheme.box(Color(UITheme.PANEL, 0.85), UITheme.LINE, 1, 4, 10))
	_root.add_child(card)
	var v := VBoxContainer.new()
	card.add_child(v)
	_name = UITheme.label("", "Heading")
	v.add_child(_name)
	_sub = UITheme.label("", "Muted")
	v.add_child(_sub)
	_hp = _bar(Color("#e5484d"))
	v.add_child(_hp)
	_en = _bar(Color("#22d3ee"))
	v.add_child(_en)

	_mode = UITheme.label("", "Muted")
	_mode.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_mode.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_mode.position += Vector2(-16, 16)
	_root.add_child(_mode)
	_fps = UITheme.label("", "Muted")
	_fps.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_fps.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_fps.position += Vector2(-16, 36)
	_root.add_child(_fps)

	var hint := UITheme.label("WASD / click to move   ·   Space attack   ·   K skill   ·   wheel zoom   ·   Esc menu", "Muted")
	hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	hint.grow_horizontal = Control.GROW_DIRECTION_BOTH
	hint.grow_vertical = Control.GROW_DIRECTION_BEGIN
	hint.position.y -= 12
	_root.add_child(hint)

	_toast = UITheme.label("")
	_toast.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_toast.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_toast.position.y += 24
	_toast.modulate.a = 0.0
	_root.add_child(_toast)


func _bar(color: Color) -> ProgressBar:
	var b := ProgressBar.new()
	b.custom_minimum_size = Vector2(0, 10)
	b.show_percentage = false
	b.value = 100
	b.add_theme_stylebox_override("fill", UITheme.box(color, Color(0, 0, 0, 0), 0, 2, 0))
	return b


func bind_player(p: Player) -> void:
	_player = p
	var c := p.character
	var cls := Catalog.get_class_info(c["class"])
	_name.text = c["name"]
	_sub.text = "Lv %d  %s  ·  %s" % [c["level"], cls.get("name", ""), cls.get("main_stat", "")]
	var stats: Dictionary = cls.get("base_stats", {})
	_hp.max_value = stats.get("HP", 100)
	_hp.value = _hp.max_value
	_en.max_value = stats.get("EN", 50)
	_en.value = _en.max_value


func _process(_d: float) -> void:
	_mode.text = Net.mode_label()
	_fps.visible = Settings.get_value("show_fps")
	_fps.text = "%d FPS" % Engine.get_frames_per_second()


func toast(text: String) -> void:
	_toast.text = text
	var tw := create_tween()
	tw.tween_property(_toast, "modulate:a", 1.0, 0.15)
	tw.tween_interval(1.4)
	tw.tween_property(_toast, "modulate:a", 0.0, 0.4)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		if is_instance_valid(_pause):
			close_pause()
		else:
			open_pause()


func open_pause() -> void:
	# Offline the world stops; in co-op others keep playing, so only the menu shows.
	if Net.is_offline():
		get_tree().paused = true
	_pause = Control.new()
	_pause.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause.theme = UITheme.get_theme()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.55)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause.add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause.add_child(center)
	_root.add_child(_pause)
	_show_pause_menu(center)


func _show_pause_menu(center: CenterContainer) -> void:
	for c in center.get_children():
		c.queue_free()
	var panel := PanelContainer.new()
	panel.custom_minimum_size.x = 320
	center.add_child(panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	panel.add_child(v)
	v.add_child(UITheme.label("Paused" if Net.is_offline() else "Menu", "Heading"))
	var resume := UITheme.button("Resume", close_pause, "BigButton")
	resume.name = "Resume"
	v.add_child(resume)
	v.add_child(UITheme.button("Save Game", func():
		toast("Game saved." if Game.save_now() else "Could not save."), "BigButton"))
	v.add_child(UITheme.button("Settings", func():
		for c in center.get_children():
			c.queue_free()
		var s := SettingsPanel.new()
		s.closed.connect(func(): _show_pause_menu(center))
		center.add_child(s), "BigButton"))
	v.add_child(UITheme.button("Main Menu", func():
		Game.save_now()
		Game.goto_main_menu(), "BigButton"))
	v.add_child(UITheme.button("Exit Game", Game.quit_game, "BigButton"))
	resume.grab_focus.call_deferred()


func close_pause() -> void:
	if is_instance_valid(_pause):
		_pause.queue_free()
	_pause = null
	get_tree().paused = false
