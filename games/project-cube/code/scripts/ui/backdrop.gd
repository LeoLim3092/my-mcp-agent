class_name Backdrop
extends Control
## Animated menu background: a receding neon floor grid and drifting stars.

var _t := 0.0
var _stars: Array = []


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i in 90:
		_stars.append([rng.randf(), rng.randf() * 0.55, rng.randf_range(0.3, 1.0)])


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	var w := size.x
	var h := size.y
	draw_rect(Rect2(Vector2.ZERO, size), UITheme.BG)
	var horizon := h * 0.58
	for s in _stars:
		var x := fposmod(s[0] * w - _t * 6.0 * s[2], w)
		var a: float = 0.35 + 0.35 * sin(_t * 1.5 + s[0] * 40.0)
		draw_rect(Rect2(x, s[1] * h, 2, 2), Color(0.8, 0.85, 1.0, a * s[2]))
	draw_rect(Rect2(0, horizon, w, h - horizon), Color("#0a0d14"))
	var glow := Color(UITheme.ACCENT, 0.18)
	# Horizontal lines rushing toward the viewer.
	for i in 14:
		var k := fposmod(float(i) / 14.0 + _t * 0.05, 1.0)
		var y := horizon + (h - horizon) * k * k
		draw_line(Vector2(0, y), Vector2(w, y), Color(glow, 0.05 + 0.25 * k), 1.0)
	# Vertical lines converging on the horizon.
	var cx := w * 0.5
	for i in range(-16, 17):
		var bx := cx + i * w * 0.09
		draw_line(Vector2(cx + i * 6.0, horizon), Vector2(bx, h), Color(glow, 0.22), 1.0)
	draw_line(Vector2(0, horizon), Vector2(w, horizon), Color(UITheme.ACCENT, 0.5), 2.0)
