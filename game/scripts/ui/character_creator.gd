extends Control
## Character creator: name, sex, class, colours and paper-doll parts, with a
## live preview that can turn and play every animation.

const NAME_MIN := 2
const NAME_MAX := 16
const RANDOM_NAMES := ["Kael", "Nyra", "Vex", "Orin", "Sable", "Juno", "Rook", "Tess", "Kade", "Lyra", "Dax", "Mira", "Zeph", "Ines", "Taro", "Wren"]

var character: Dictionary = Catalog.default_character()

var _preview: CharacterSprite
var _preview_box: Control
var _name_edit: LineEdit
var _name_hint: Label
var _class_blurb: Label
var _stats: GridContainer
var _art_note: Label
var _create_btn: Button
var _groups: Dictionary = {}  ## field -> {id: Button}
var _part_pickers: Dictionary = {}
var _anim_cycle := 0.0


func _ready() -> void:
	theme = UITheme.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(Backdrop.new())

	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 20)
	add_child(margin)
	var outer := VBoxContainer.new()
	outer.add_theme_constant_override("separation", 14)
	margin.add_child(outer)
	var title := UITheme.label("Create your character", "Title")
	title.add_theme_font_size_override("font_size", 30)
	outer.add_child(title)

	var body := HBoxContainer.new()
	body.add_theme_constant_override("separation", 20)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	outer.add_child(body)
	body.add_child(_build_preview())
	body.add_child(_build_form())

	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 12)
	outer.add_child(bar)
	bar.add_child(UITheme.button("Back", Game.goto_main_menu))
	bar.add_child(UITheme.button("Randomize", _randomize))
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(spacer)
	_create_btn = UITheme.button("Create & Play", _on_create, "BigButton")
	_create_btn.name = "Create"
	bar.add_child(_create_btn)

	_apply()
	_name_edit.grab_focus.call_deferred()


# --- Preview -----------------------------------------------------------------

func _build_preview() -> Control:
	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(440, 0)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	panel.add_child(v)

	_preview_box = Control.new()
	_preview_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_preview_box.clip_contents = true
	_preview_box.draw.connect(_draw_pedestal)
	v.add_child(_preview_box)
	_preview = CharacterSprite.new()
	_preview.scale = Vector2(3, 3)
	_preview_box.add_child(_preview)
	_preview_box.resized.connect(_layout_preview)

	var turn := HBoxContainer.new()
	turn.alignment = BoxContainer.ALIGNMENT_CENTER
	turn.add_child(UITheme.button("◀ Turn", func(): _preview.set_facing(_preview.facing - 1)))
	turn.add_child(UITheme.button("Turn ▶", func(): _preview.set_facing(_preview.facing + 1)))
	v.add_child(turn)

	var anims := HBoxContainer.new()
	anims.alignment = BoxContainer.ALIGNMENT_CENTER
	for a in ["idle", "walk", "attack", "skill", "hurt", "dead"]:
		anims.add_child(UITheme.button(a.capitalize(), func(): _preview.play(a, true)))
	v.add_child(anims)
	_art_note = UITheme.label("", "Muted")
	_art_note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_art_note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_art_note)
	return panel


## Largest whole-number scale that fits the 128 px cell, so pixels stay square.
func _layout_preview() -> void:
	var s := clampf(floorf((_preview_box.size.y - 28.0) / CharacterSprite.PIVOT.y), 1.0, 3.0)
	_preview.scale = Vector2(s, s)
	_preview.position = Vector2(_preview_box.size.x * 0.5, _preview_box.size.y - 28.0)


func _draw_pedestal() -> void:
	var c := Vector2(_preview_box.size.x * 0.5, _preview_box.size.y - 28.0)
	_preview_box.draw_set_transform(c, 0.0, Vector2(1.0, 0.35))
	_preview_box.draw_circle(Vector2.ZERO, 110.0, Color(UITheme.ACCENT, 0.08))
	_preview_box.draw_arc(Vector2.ZERO, 110.0, 0, TAU, 64, Color(UITheme.ACCENT, 0.6), 2.0)
	_preview_box.draw_circle(Vector2.ZERO, 60.0, Color(0, 0, 0, 0.35))


func _process(delta: float) -> void:
	# Return to idle after one-shot animations so the preview never freezes.
	if not _preview.is_busy() and _preview.action in ["attack", "skill", "hurt"]:
		_anim_cycle += delta
		if _anim_cycle > 0.6:
			_anim_cycle = 0.0
			_preview.play("idle")


# --- Form ----------------------------------------------------------------------

func _build_form() -> Control:
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	panel.add_child(scroll)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 10)
	scroll.add_child(v)

	v.add_child(UITheme.label("Name", "Heading"))
	var name_row := HBoxContainer.new()
	_name_edit = LineEdit.new()
	_name_edit.name = "NameEdit"
	_name_edit.placeholder_text = "Enter a name"
	_name_edit.max_length = NAME_MAX
	_name_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_name_edit.text_changed.connect(func(t: String):
		character["name"] = t
		_validate())
	_name_edit.text_submitted.connect(func(_t): _on_create())
	name_row.add_child(_name_edit)
	name_row.add_child(UITheme.button("Random", func():
		_name_edit.text = RANDOM_NAMES.pick_random()
		character["name"] = _name_edit.text
		_validate()))
	v.add_child(name_row)
	_name_hint = UITheme.label("", "Muted")
	v.add_child(_name_hint)

	v.add_child(UITheme.label("Body", "Heading"))
	v.add_child(_choice_row("sex", Catalog.sexes()))

	v.add_child(UITheme.label("Class", "Heading"))
	v.add_child(_choice_row("class", Catalog.classes()))
	_class_blurb = UITheme.label("")
	_class_blurb.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_class_blurb)
	_stats = GridContainer.new()
	_stats.columns = 6
	_stats.add_theme_constant_override("h_separation", 18)
	v.add_child(_stats)

	v.add_child(UITheme.label("Accent glow", "Heading"))
	v.add_child(_swatch_row("accent", Catalog.accents(), func(e): return Color(e["color"])))
	v.add_child(UITheme.label("Armor trim", "Heading"))
	v.add_child(_swatch_row("trim", Catalog.trims(), func(e): return Color(e["ramp"][1])))

	v.add_child(UITheme.label("Parts", "Heading"))
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 12)
	for slot in Catalog.part_slots():
		grid.add_child(UITheme.label(slot["name"]))
		var pick := OptionButton.new()
		pick.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var items: Array = slot.get("items", [])
		if items.is_empty():
			pick.add_item("Coming with the next art drop")
			pick.disabled = true
		else:
			pick.add_item("None")
			for item in items:
				pick.add_item(item.get("name", item["id"]))
			pick.item_selected.connect(func(i: int):
				if i == 0:
					character["parts"].erase(slot["id"])
				else:
					character["parts"][slot["id"]] = items[i - 1]["id"]
				_apply())
		_part_pickers[slot["id"]] = pick
		grid.add_child(pick)
	v.add_child(grid)
	return panel


func _choice_row(field: String, entries: Array) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	var group := ButtonGroup.new()
	_groups[field] = {}
	for e in entries:
		var b := Button.new()
		b.text = e["name"]
		b.toggle_mode = true
		b.button_group = group
		b.custom_minimum_size.x = 110
		b.pressed.connect(func():
			character[field] = e["id"]
			_apply())
		_groups[field][e["id"]] = b
		h.add_child(b)
	return h


func _swatch_row(field: String, entries: Array, color_of: Callable) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	var group := ButtonGroup.new()
	_groups[field] = {}
	for e in entries:
		var b := Button.new()
		b.toggle_mode = true
		b.button_group = group
		b.tooltip_text = e["name"]
		b.custom_minimum_size = Vector2(44, 32)
		var col: Color = color_of.call(e)
		b.add_theme_stylebox_override("normal", UITheme.box(col, UITheme.LINE, 2, 3, 4))
		b.add_theme_stylebox_override("hover", UITheme.box(col, Color.WHITE, 2, 3, 4))
		b.add_theme_stylebox_override("pressed", UITheme.box(col, Color.WHITE, 4, 3, 4))
		b.add_theme_stylebox_override("focus", UITheme.box(Color(0, 0, 0, 0), Color.WHITE, 1, 3, 4))
		b.pressed.connect(func():
			character[field] = e["id"]
			_apply())
		_groups[field][e["id"]] = b
		h.add_child(b)
	var name_label := UITheme.label("", "Muted")
	name_label.name = "Selected"
	h.add_child(name_label)
	return h


# --- State ---------------------------------------------------------------------

func _apply() -> void:
	character = Catalog.sanitize(character)
	for field in _groups:
		for id in _groups[field]:
			_groups[field][id].set_pressed_no_signal(id == character[field])
		var btn: Button = _groups[field].get(character[field])
		if btn:
			var sel := btn.get_parent().get_node_or_null("Selected")
			if sel:
				sel.text = btn.tooltip_text
	var cls := Catalog.get_class_info(character["class"])
	_class_blurb.text = cls.get("blurb", "")
	for c in _stats.get_children():
		c.queue_free()
	var stats: Dictionary = cls.get("base_stats", {})
	for key in stats:
		var cell := UITheme.label("%s  %d" % [key, stats[key]])
		if key == cls.get("main_stat"):
			cell.add_theme_color_override("font_color", UITheme.ACCENT)
		_stats.add_child(cell)
	if Catalog.has_own_art(character["class"], character["sex"]):
		_art_note.text = ""
	else:
		_art_note.text = "%s art is still in production. The preview and game use the Warrior body until it lands; your choice is saved." % cls.get("name", "")
	_preview.set_appearance(character)
	_validate()


func _validate() -> bool:
	var n := _name_edit.text.strip_edges()
	var ok := true
	var msg := "%d–%d characters: letters, numbers, spaces, - and _." % [NAME_MIN, NAME_MAX]
	if n.length() < NAME_MIN:
		ok = false
	else:
		var re := RegEx.create_from_string("^[\\p{L}\\p{N} _-]+$")
		if re.search(n) == null:
			ok = false
			msg = "Use only letters, numbers, spaces, - and _."
	_name_hint.text = msg
	_name_hint.add_theme_color_override("font_color", UITheme.MUTED if ok or n.is_empty() else Color("#ff6b6b"))
	_create_btn.disabled = not ok
	return ok


func _randomize() -> void:
	character["sex"] = Catalog.sexes().pick_random()["id"]
	character["class"] = Catalog.classes().pick_random()["id"]
	character["accent"] = Catalog.accents().pick_random()["id"]
	character["trim"] = Catalog.trims().pick_random()["id"]
	if _name_edit.text.strip_edges().is_empty():
		_name_edit.text = RANDOM_NAMES.pick_random()
		character["name"] = _name_edit.text
	_preview.set_facing(randi() % 8)
	_apply()


func _on_create() -> void:
	if not _validate():
		_name_edit.grab_focus()
		return
	character["name"] = _name_edit.text.strip_edges()
	Game.start_new_offline(Catalog.sanitize(character))
