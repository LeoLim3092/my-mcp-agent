extends Node2D
## The play area. The host (offline: the only peer) spawns one Player per
## registered peer through a MultiplayerSpawner, so the same scene works for
## offline play and for co-op later.

const AREA := Rect2(-1200, -800, 2400, 1600)
const TILE := 64
const SPAWN := Vector2(0, 0)

var _entities: Node2D
var _players: Node2D
var _spawner: MultiplayerSpawner
var _hud: Hud


func _ready() -> void:
	Game.world = self
	add_child(Ground.new(AREA, TILE))

	_entities = Node2D.new()
	_entities.name = "Entities"
	_entities.y_sort_enabled = true
	add_child(_entities)
	_players = Node2D.new()
	_players.name = "Players"
	_players.y_sort_enabled = true
	_entities.add_child(_players)
	_build_walls()
	_build_props()

	_spawner = MultiplayerSpawner.new()
	_spawner.name = "PlayerSpawner"
	_spawner.spawn_function = _spawn_player
	add_child(_spawner)
	_spawner.spawn_path = _spawner.get_path_to(_players)

	_hud = Hud.new()
	add_child(_hud)

	if multiplayer.is_server():
		Net.player_registered.connect(_on_player_registered)
		Net.player_unregistered.connect(_on_player_unregistered)
		for id in Net.players:
			_on_player_registered(id, Net.players[id])


func _exit_tree() -> void:
	if Game.world == self:
		Game.world = null


func _on_player_registered(id: int, character: Dictionary) -> void:
	if _players.has_node(str(id)):
		return
	var at := SPAWN + Vector2(48 * (_players.get_child_count() % 3), 40 * (_players.get_child_count() / 3))
	var facing := 0
	if id == multiplayer.get_unique_id() and not Game.pending_world.is_empty():
		at = Vector2(float(Game.pending_world.get("x", at.x)), float(Game.pending_world.get("y", at.y)))
		facing = int(Game.pending_world.get("facing", 0))
	at = at.clamp(AREA.position + Vector2(40, 60), AREA.end - Vector2(40, 40))
	_spawner.spawn({"id": id, "character": character, "x": at.x, "y": at.y, "facing": facing})


func _on_player_unregistered(id: int) -> void:
	var p := _players.get_node_or_null(str(id))
	if p:
		p.queue_free()


func _spawn_player(data: Variant) -> Node:
	var p := Player.create(int(data["id"]), Catalog.sanitize(data["character"]), Vector2(data["x"], data["y"]))
	p.facing = int(data.get("facing", 0))
	if p.peer_id == multiplayer.get_unique_id():
		p.ready.connect(func(): _hud.bind_player(p))
	return p


func local_player() -> Player:
	return _players.get_node_or_null(str(multiplayer.get_unique_id())) as Player


func get_save_state() -> Dictionary:
	var p := local_player()
	var state := {"map": "outpost"}
	if p:
		state.merge(p.get_save_state())
	return state


func _build_walls() -> void:
	var t := 40.0
	var r := AREA
	for rect in [
		Rect2(r.position.x - t, r.position.y - t, r.size.x + 2 * t, t),
		Rect2(r.position.x - t, r.end.y, r.size.x + 2 * t, t),
		Rect2(r.position.x - t, r.position.y, t, r.size.y),
		Rect2(r.end.x, r.position.y, t, r.size.y),
	]:
		_add_static(rect.get_center(), rect.size)


func _build_props() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1337
	var placed := 0
	while placed < 26:
		var pos := Vector2(rng.randf_range(AREA.position.x + 80, AREA.end.x - 80), rng.randf_range(AREA.position.y + 100, AREA.end.y - 60))
		if pos.distance_to(SPAWN) < 220:
			continue
		var prop := Prop.new(rng.randi() % 3, rng.randi())
		prop.position = pos.snapped(Vector2(8, 8))
		_entities.add_child(prop)
		placed += 1


func _add_static(center: Vector2, size: Vector2) -> void:
	var body := StaticBody2D.new()
	body.position = center
	var cs := CollisionShape2D.new()
	var rs := RectangleShape2D.new()
	rs.size = size
	cs.shape = rs
	body.add_child(cs)
	add_child(body)


## Procedural sci-fi floor until map art exists.
class Ground extends Node2D:
	var area: Rect2
	var tile: int

	func _init(a: Rect2, t: int) -> void:
		area = a
		tile = t
		z_index = -10

	func _draw() -> void:
		draw_rect(area.grow(600), Color("#07090e"))
		var rng := RandomNumberGenerator.new()
		rng.seed = 42
		var x := area.position.x
		while x < area.end.x:
			var y := area.position.y
			while y < area.end.y:
				var shade := 0.11 + rng.randf() * 0.025
				draw_rect(Rect2(x, y, tile, tile), Color(shade, shade + 0.01, shade + 0.035))
				draw_rect(Rect2(x, y, tile, tile), Color(0.22, 0.25, 0.32), false, 1.0)
				if rng.randf() < 0.06:
					draw_rect(Rect2(x + 8, y + 8, tile - 16, tile - 16), Color(1.0, 0.48, 0.0, 0.08))
				y += tile
			x += tile
		draw_rect(area, Color(1.0, 0.48, 0.0, 0.6), false, 3.0)
		# Landing pad at the spawn point.
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.6))
		draw_arc(Vector2.ZERO, 150, 0, TAU, 64, Color(1.0, 0.48, 0.0, 0.45), 3.0)
		draw_arc(Vector2.ZERO, 120, 0, TAU, 64, Color(1.0, 0.48, 0.0, 0.2), 2.0)


## Placeholder obstacles (crate, console, pylon) with collision.
class Prop extends StaticBody2D:
	var kind: int
	var seed_value: int

	func _init(k: int, s: int) -> void:
		kind = k
		seed_value = s

	func _ready() -> void:
		var cs := CollisionShape2D.new()
		var rs := RectangleShape2D.new()
		rs.size = [Vector2(48, 20), Vector2(56, 18), Vector2(24, 16)][kind]
		cs.shape = rs
		cs.position = Vector2(0, -rs.size.y * 0.5)
		add_child(cs)

	func _draw() -> void:
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.4))
		draw_circle(Vector2.ZERO, 30.0, Color(0, 0, 0, 0.3))
		draw_set_transform(Vector2.ZERO)
		match kind:
			0:  # supply crate
				draw_rect(Rect2(-24, -44, 48, 44), Color("#4c525e"))
				draw_rect(Rect2(-24, -56, 48, 14), Color("#6e7480"))
				draw_rect(Rect2(-24, -44, 48, 44), Color("#1c1a22"), false, 2.0)
				draw_rect(Rect2(-18, -30, 36, 4), Color("#ff7a00"))
			1:  # console
				draw_rect(Rect2(-28, -34, 56, 34), Color("#30343e"))
				draw_rect(Rect2(-24, -58, 48, 26), Color("#1a2030"))
				draw_rect(Rect2(-20, -54, 40, 18), Color(0.13, 0.83, 0.93, 0.7))
				draw_rect(Rect2(-28, -34, 56, 34), Color("#1c1a22"), false, 2.0)
			2:  # pylon
				draw_rect(Rect2(-10, -86, 20, 86), Color("#4c525e"))
				draw_rect(Rect2(-12, -96, 24, 12), Color("#7c8794"))
				draw_rect(Rect2(-3, -80, 6, 60), Color("#ff7a00"))
				draw_rect(Rect2(-10, -86, 20, 86), Color("#1c1a22"), false, 2.0)
