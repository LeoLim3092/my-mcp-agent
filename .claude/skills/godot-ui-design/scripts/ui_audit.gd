extends SceneTree
## Measures and screenshots a game's screens at one window size. It knows nothing
## about any game: the game's own screens file opens each screen and calls shot().
## Normally started by run_ui_audit.sh. By hand, one process per window size:
##   godot --path <project> --script <this file> -- <out_dir> <W>x<H> <screens.gd>
## Prints one line per finding, writes <out_dir>/<W>x<H>/findings.json, and exits
## with 1 when there is at least one ERROR, or 2 when the audit could not run.
##
## The screens file is a script with one function:
##   extends RefCounted
##   func run(audit) -> void:
##       audit.change_scene_to_file("res://title.tscn")
##       await audit.wait(0.5)
##       await audit.shot("title", audit.current_scene)

## Limits. A game's screens file may change them to match its style guide.
var min_font := 14
var min_target := 32.0
var min_contrast := 4.5
## Colour behind the UI where no panel covers it.
var background := Color.BLACK

var out_dir := ""
var size_text := ""
var findings: Array[Dictionary] = []
var seen := {}
var screens := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 3:
		push_error("Usage: -- <out_dir> <W>x<H> <screens.gd>")
		quit(2)
		return
	size_text = args[1]
	var wh := size_text.split("x")
	if wh.size() != 2 or int(wh[0]) <= 0 or int(wh[1]) <= 0:
		push_error("Window size must look like 1280x720, got: " + size_text)
		quit(2)
		return
	var script := load(args[2]) as GDScript
	if script == null or not script.can_instantiate():
		push_error("Cannot load the screens file: " + args[2])
		quit(2)
		return
	out_dir = args[0].path_join(size_text)
	DirAccess.make_dir_recursive_absolute(out_dir)
	root.mode = Window.MODE_WINDOWED
	root.size = Vector2i(int(wh[0]), int(wh[1]))

	await script.new().run(self)
	if screens == 0:
		push_error("The screens file checked no screens: " + args[2])
		quit(2)
		return

	var errors := findings.filter(func(f): return f.level == "ERROR").size()
	var file := FileAccess.open(out_dir.path_join("findings.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(findings, "  "))
	file.close()
	print("AUDIT %s: %d screens, %d errors, %d warnings" % [
		size_text, screens, errors, findings.size() - errors])
	quit(1 if errors > 0 else 0)


## Waits in real time, also while the game is paused.
func wait(sec: float) -> void:
	await create_timer(sec, true, false, true).timeout


## Screenshots and checks one screen. `ui` is the topmost layer: for an overlay,
## pass the overlay itself, so that focus leaking to the screen behind it is reported.
## Use needs_focus = false for a HUD that only shows information.
func shot(screen: String, ui: Node, needs_focus := true) -> void:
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
		if target and (box.size.x < min_target or box.size.y < min_target) and not c is Slider:
			_add(screen, "WARN", "small_target", c, "%dx%d, minimum is %d" % [box.size.x, box.size.y, min_target])
		if text != "":
			_check_text(screen, c, text)
	if needs_focus:
		_check_focus(screen, ui, targets)


func _check_text(screen: String, c: Control, text: String) -> void:
	var font := c.get_theme_font("font")
	var px := c.get_theme_font_size("font_size")
	if px < min_font:
		_add(screen, "ERROR", "small_font", c, "%d px, minimum is %d" % [px, min_font])
	var wraps: bool = c is Label and c.autowrap_mode != TextServer.AUTOWRAP_OFF
	if not wraps:
		var need := font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		if need > c.size.x + 1.0:
			_add(screen, "ERROR", "clipped_text", c, "text needs %d px, control is %d px" % [need, c.size.x])
	if c is BaseButton and c.disabled:
		return  # disabled text is exempt
	var bg := _background(c)
	var ratio := _contrast(_over(c.get_theme_color("font_color"), bg), bg)
	if ratio < min_contrast:
		_add(screen, "ERROR", "low_contrast", c, "%.1f:1, minimum is %.1f:1" % [ratio, min_contrast])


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
	var out := background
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
