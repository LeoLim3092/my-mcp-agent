class_name UITheme
extends RefCounted
## Shared look for every menu: dark sci-fi panels with an orange accent.

const BG := Color("#0d1018")
const PANEL := Color("#151a26")
const PANEL_LIGHT := Color("#1f2636")
const LINE := Color("#30384a")
const ACCENT := Color("#ff7a00")
const TEXT := Color("#e6e9ef")
const MUTED := Color("#8a93a6")

static var _theme: Theme


static func get_theme() -> Theme:
	if _theme == null:
		_theme = _build()
	return _theme


static func box(bg: Color, border: Color = LINE, width: int = 1, radius: int = 4, pad: int = 10) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(width)
	s.set_corner_radius_all(radius)
	s.set_content_margin_all(pad)
	return s


static func _build() -> Theme:
	var t := Theme.new()
	t.default_font_size = 16
	for c in ["Label", "Button", "CheckBox", "CheckButton", "LineEdit", "OptionButton"]:
		t.set_color("font_color", c, TEXT)
	t.set_color("font_hover_color", "Button", Color.WHITE)
	t.set_color("font_pressed_color", "Button", ACCENT)
	t.set_color("font_disabled_color", "Button", Color(MUTED, 0.6))
	t.set_stylebox("normal", "Button", box(PANEL_LIGHT, LINE, 1, 3, 8))
	t.set_stylebox("hover", "Button", box(Color("#2a3346"), ACCENT, 1, 3, 8))
	t.set_stylebox("pressed", "Button", box(Color("#33241a"), ACCENT, 2, 3, 8))
	t.set_stylebox("disabled", "Button", box(Color(PANEL, 0.6), Color(LINE, 0.5), 1, 3, 8))
	t.set_stylebox("focus", "Button", box(Color(0, 0, 0, 0), ACCENT, 2, 3, 8))
	t.set_stylebox("panel", "PanelContainer", box(Color(PANEL, 0.94), LINE, 1, 6, 18))
	t.set_stylebox("panel", "Panel", box(Color(PANEL, 0.94), LINE, 1, 6, 18))
	t.set_stylebox("normal", "LineEdit", box(Color("#0f131c"), LINE, 1, 3, 8))
	t.set_stylebox("focus", "LineEdit", box(Color("#0f131c"), ACCENT, 1, 3, 8))
	t.set_stylebox("normal", "OptionButton", box(PANEL_LIGHT, LINE, 1, 3, 8))
	t.set_stylebox("hover", "OptionButton", box(Color("#2a3346"), ACCENT, 1, 3, 8))
	t.set_stylebox("disabled", "OptionButton", box(Color(PANEL, 0.6), Color(LINE, 0.5), 1, 3, 8))
	t.set_stylebox("slider", "HSlider", box(Color("#0f131c"), LINE, 1, 2, 3))
	t.set_stylebox("grabber_area", "HSlider", box(Color(ACCENT, 0.7), Color(0, 0, 0, 0), 0, 2, 3))
	t.set_stylebox("grabber_area_highlight", "HSlider", box(ACCENT, Color(0, 0, 0, 0), 0, 2, 3))
	t.set_stylebox("background", "ProgressBar", box(Color("#0f131c"), LINE, 1, 2, 0))
	t.set_stylebox("fill", "ProgressBar", box(ACCENT, Color(0, 0, 0, 0), 0, 2, 0))
	t.set_type_variation("Title", "Label")
	t.set_font_size("font_size", "Title", 44)
	t.set_color("font_color", "Title", Color.WHITE)
	t.set_type_variation("Heading", "Label")
	t.set_font_size("font_size", "Heading", 22)
	t.set_color("font_color", "Heading", ACCENT)
	t.set_type_variation("Muted", "Label")
	t.set_font_size("font_size", "Muted", 14)
	t.set_color("font_color", "Muted", MUTED)
	t.set_type_variation("BigButton", "Button")
	t.set_font_size("font_size", "BigButton", 20)
	return t


static func label(text: String, variation: String = "") -> Label:
	var l := Label.new()
	l.text = text
	if variation != "":
		l.theme_type_variation = variation
	return l


static func button(text: String, on_press: Callable, variation: String = "") -> Button:
	var b := Button.new()
	b.text = text
	if variation != "":
		b.theme_type_variation = variation
	b.pressed.connect(on_press)
	return b
