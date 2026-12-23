extends SceneTree
## Opens every game screen at one window size, saves a screenshot of each and
## measures the controls. Run from the repo root, one process per window size:
##   godot --path game --script <abs path to this file> -- <out_dir> <W>x<H>
## Prints one line per finding, writes <out_dir>/<W>x<H>/findings.json, and exits
## with 1 when there is at least one ERROR.

const MIN_FONT := 14
const MIN_TARGET := 32.0
const MIN_CONTRAST := 4.5
const LONG_NAME := "WWWWWWWWWWWWWWWW"  # 16 of the widest letter, the longest legal name

var out_dir := "/tmp/ui_audit"
var size_text := "1280x720"
var findings: Array[Dictionary] = []
var seen := {}
var screens := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		out_dir = args[0]
	if args.size() > 1:
		size_text = args[1]
	_run.call_deferred()


func _run() -> void:
	var wh := size_text.split("x")
	if wh.size() != 2 or int(wh[0]) <= 0 or int(wh[1]) <= 0:
		push_error("Window size must look like 1280x720, got: " + size_text)
		quit(2)
		return
	out_dir = out_dir.path_join(size_text)
	DirAccess.make_dir_recursive_absolute(out_dir)
	root.mode = Window.MODE_WINDOWED
	root.size = Vector2i(int(wh[0]), int(wh[1]))

	var game := root.get_node("Game")
	var saves := root.get_node("SaveSystem")
	var catalog := root.get_node("Catalog")
	# Never touch the player's real save.
	saves.save_dir = "user://ui_audit_saves_" + size_text
	saves.delete_save()

	change_scene_to_file(game.MAIN_MENU)
	await _wait(0.5)
	var menu := current_scene
	await _screen("main_menu", menu)
	menu._show_modes()
	await _wait(0.2)
	await _screen("mode_select", menu)
	menu._show_main()
	menu._on_settings()
	await _wait(0.2)
	await _screen("settings", menu._overlay)

	game.goto_creator()
	await _wait(0.5)
	var creator := current_scene
	creator._name_edit.text = LONG_NAME
	creator._apply()
	await _wait(0.2)
	await _screen("creator", creator)

	var hero: Dictionary = catalog.default_character()
	hero["name"] = LONG_NAME
	game.start_new_offline(catalog.sanitize(hero))
	await _wait(0.6)
	var hud: Node = game.world._hud
	await _screen("hud", hud._root, false)
	hud.open_pause()
	await _wait(0.2)
	await _screen("pause", hud._pause)
	var settings: Array = hud._pause.find_children("*", "Button", true, false).filter(
		func(b): return b.text == "Settings")
	if settings.size() > 0:
		settings[0].pressed.emit()
		await _wait(0.2)
		await _screen("pause_settings", hud._pause)
	hud.close_pause()

	game.save_now()
	game.goto_main_menu()
	await _wait(0.5)
	await _screen("main_menu_continue", current_scene)
	saves.delete_save()

	var errors := findings.filter(func(f): return f.level == "ERROR").size()
	var file := FileAccess.open(out_dir.path_join("findings.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(findings, "  "))
	file.close()
	print("AUDIT %s: %d screens, %d errors, %d warnings" % [
		size_text, screens, errors, findings.size() - errors])
	quit(1 if errors > 0 else 0)


func _wait(sec: float) -> void:
	await create_timer(sec, true, false, true).timeout


## `ui` is the topmost layer on screen: for an overlay, pass the overlay itself,
## so that focus leaking to the screen behind it is reported.
func _screen(screen: String, ui: Node, needs_focus := true) -> void:
	screens += 1
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out_dir.path_join(screen + ".png"))
	var view := root.get_visible_rect()
	var targets: Array[Control] = []
	for n in ui.find_children("*", "Control", true, false):
		var c := n as Control
		if not c.is_visible_in_tree():
			continue
		var text := _text_of(c)
		var target := _is_target(c)
		if target:
			targets.append(c)
		if text == "" and not target:
			continue
		var box := c.get_global_rect()
		if not _in_scroll(c) and not view.grow(1.0).encloses(box):
			_add(screen, "ERROR", "offscreen", c, "rect %s is outside view %s" % [box, view.size])
		if target and (box.size.x < MIN_TARGET or box.size.y < MIN_TARGET) and not c is Slider:
			_add(screen, "WARN", "small_target", c, "%dx%d, minimum is %d" % [box.size.x, box.size.y, MIN_TARGET])
		if text != "":
			_check_text(screen, c, text)
	if needs_focus:
		_check_focus(screen, ui, targets)


func _check_text(screen: String, c: Control, text: String) -> void:
	var font := c.get_theme_font("font")
	var px := c.get_theme_font_size("font_size")
	if px < MIN_FONT:
		_add(screen, "ERROR", "small_font", c, "%d px, minimum is %d" % [px, MIN_FONT])
	var wraps: bool = c is Label and c.autowrap_mode != TextServer.AUTOWRAP_OFF
	if not wraps:
		var need := font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		if need > c.size.x + 1.0:
			_add(screen, "ERROR", "clipped_text", c, "text needs %d px, control is %d px" % [need, c.size.x])
	if c is BaseButton and c.disabled:
		return  # disabled text is exempt
	var bg := _background(c)
	var ratio := _contrast(_over(c.get_theme_color("font_color"), bg), bg)
	if ratio < MIN_CONTRAST:
		_add(screen, "ERROR", "low_contrast", c, "%.1f:1, minimum is %.1f:1" % [ratio, MIN_CONTRAST])


## Walks keyboard/gamepad focus (Tab, Shift+Tab and the four directions).
func _check_focus(screen: String, ui: Node, targets: Array[Control]) -> void:
	var start := root.gui_get_focus_owner()
	if start == null:
		_add(screen, "ERROR", "no_initial_focus", ui, "nothing is focused when the screen opens")
		return
	if not ui.is_ancestor_of(start):
		_add(screen, "ERROR", "focus_behind", start, "focus is behind the overlay when it opens")
	var reached := {start: true}
	var queue: Array[Control] = [start]
	while not queue.is_empty():
		var c: Control = queue.pop_front()
		var next: Array = [c.find_next_valid_focus(), c.find_prev_valid_focus()]
		for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
			next.append(c.find_valid_focus_neighbor(side))
		for n in next:
			if n == null or reached.has(n):
				continue
			reached[n] = true
			if ui.is_ancestor_of(n):
				queue.append(n)
			else:
				_add(screen, "ERROR", "focus_escapes", n, "reachable behind the overlay from %s" % _label(c))
	for t in targets:
		if not reached.has(t) and not (t is BaseButton and t.disabled):
			_add(screen, "ERROR", "focus_unreachable", t, "keyboard and gamepad cannot reach it")


func _is_target(c: Control) -> bool:
	return c is BaseButton or c is Slider or c is LineEdit


func _text_of(c: Control) -> String:
	if c is Label or c is Button:
		return c.text
	return ""


func _in_scroll(c: Node) -> bool:
	var p := c.get_parent()
	while p:
		if p is ScrollContainer:
			return true
		p = p.get_parent()
	return false


## Colour behind a control's text: its own and its ancestors' flat style boxes,
## composited over the window background. Artwork behind the UI is not measured.
func _background(c: Control) -> Color:
	var layers: Array[Color] = []
	var n: Node = c
	while n is Control:
		var sb: StyleBox = null
		if n is Button:
			sb = n.get_theme_stylebox("pressed" if n.button_pressed else "normal")
		elif n is Panel or n is PanelContainer:
			sb = n.get_theme_stylebox("panel")
		if sb is StyleBoxFlat:
			layers.append(sb.bg_color)
		n = n.get_parent()
	var out := Color("#0d1018")
	for i in range(layers.size() - 1, -1, -1):
		out = _over(layers[i], out)
	return out


func _over(top: Color, under: Color) -> Color:
	return Color(under.lerp(Color(top, 1.0), top.a), 1.0)


func _contrast(a: Color, b: Color) -> float:
	var la := _luminance(a)
	var lb := _luminance(b)
	return (maxf(la, lb) + 0.05) / (minf(la, lb) + 0.05)


func _luminance(c: Color) -> float:
	var l := c.srgb_to_linear()
	return 0.2126 * l.r + 0.7152 * l.g + 0.0722 * l.b


func _label(n: Node) -> String:
	var text := _text_of(n) if n is Control else ""
	return "%s \"%s\"" % [n.get_class(), text.left(30)] if text != "" else "%s %s" % [n.get_class(), n.name]


func _add(screen: String, level: String, rule: String, n: Node, detail: String) -> void:
	var line := "%s %s %s: %s - %s" % [level, screen, rule, _label(n), detail]
	if seen.has(line):
		return
	seen[line] = true
	findings.append({"level": level, "screen": screen, "rule": rule, "control": _label(n), "detail": detail})
	print(line)
