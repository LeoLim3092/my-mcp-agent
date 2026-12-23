extends Node
## Session networking. Offline play uses Godot's OfflineMultiplayerPeer, so the
## game runs through the same multiplayer API (authority, spawner, synchronizer)
## that co-op will use. Turning co-op on later means calling host() or join()
## instead of start_offline(); the world and player code stay the same.
##
## Co-op model (planned): one player hosts (listen server, peer id 1), up to 5
## more join over ENet (UDP). Each client owns its own player's movement; the
## host owns enemies, loot and combat results. For play over the internet
## without port forwarding, swap ENet for a relay or Steam/WebRTC peer here.

signal player_registered(peer_id: int, character: Dictionary)
signal player_unregistered(peer_id: int)
signal connection_failed(reason: String)
signal session_ended

enum Mode { NONE, OFFLINE, HOST, CLIENT }

const MAX_PLAYERS := 6
const DEFAULT_PORT := 24860

var mode: Mode = Mode.NONE
## peer id -> sanitized character dictionary, kept identical on every peer.
var players: Dictionary = {}
var local_character: Dictionary = {}


func _ready() -> void:
	multiplayer.peer_connected.connect(_on_peer_connected)
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	multiplayer.connected_to_server.connect(_on_connected_to_server)
	multiplayer.connection_failed.connect(func(): _fail("Could not reach the host."))
	multiplayer.server_disconnected.connect(_on_server_disconnected)


func is_offline() -> bool:
	return mode == Mode.OFFLINE


func is_coop() -> bool:
	return mode == Mode.HOST or mode == Mode.CLIENT


func mode_label() -> String:
	match mode:
		Mode.OFFLINE: return "OFFLINE"
		Mode.HOST: return "CO-OP HOST %d/%d" % [players.size(), MAX_PLAYERS]
		Mode.CLIENT: return "CO-OP %d/%d" % [players.size(), MAX_PLAYERS]
	return ""


func start_offline(character: Dictionary) -> void:
	stop()
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()
	mode = Mode.OFFLINE
	local_character = Catalog.sanitize(character)
	players = {1: local_character}
	player_registered.emit(1, local_character)


## Host a co-op session. Not exposed in the menu yet.
func host(character: Dictionary, port: int = DEFAULT_PORT) -> Error:
	stop()
	var peer := ENetMultiplayerPeer.new()
	var err := peer.create_server(port, MAX_PLAYERS - 1)
	if err != OK:
		_fail("Could not open port %d (%s)." % [port, error_string(err)])
		return err
	multiplayer.multiplayer_peer = peer
	mode = Mode.HOST
	local_character = Catalog.sanitize(character)
	players = {1: local_character}
	player_registered.emit(1, local_character)
	return OK


## Join a co-op session. Not exposed in the menu yet.
func join(character: Dictionary, address: String, port: int = DEFAULT_PORT) -> Error:
	stop()
	var peer := ENetMultiplayerPeer.new()
	var err := peer.create_client(address, port)
	if err != OK:
		_fail("Could not start connection (%s)." % error_string(err))
		return err
	multiplayer.multiplayer_peer = peer
	mode = Mode.CLIENT
	local_character = Catalog.sanitize(character)
	return OK


func stop() -> void:
	var had_session := mode != Mode.NONE
	if multiplayer.multiplayer_peer != null and not (multiplayer.multiplayer_peer is OfflineMultiplayerPeer):
		multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()
	mode = Mode.NONE
	players.clear()
	if had_session:
		session_ended.emit()


func _on_connected_to_server() -> void:
	_register_with_host.rpc_id(1, local_character)


func _on_peer_connected(_id: int) -> void:
	# The host sends the roster to the newcomer once it registers.
	pass


func _on_peer_disconnected(id: int) -> void:
	if players.erase(id):
		player_unregistered.emit(id)


func _on_server_disconnected() -> void:
	stop()
	_fail("Disconnected from host.")


func _fail(reason: String) -> void:
	push_warning("Net: " + reason)
	connection_failed.emit(reason)


## Client -> host: here is my character. The host validates it.
@rpc("any_peer", "reliable")
func _register_with_host(character: Dictionary) -> void:
	if not multiplayer.is_server():
		return
	var id := multiplayer.get_remote_sender_id()
	if players.size() >= MAX_PLAYERS:
		multiplayer.multiplayer_peer.disconnect_peer(id)
		return
	var clean := Catalog.sanitize(character)
	players[id] = clean
	_sync_roster.rpc(players)
	player_registered.emit(id, clean)


## Host -> everyone: the full roster.
@rpc("authority", "reliable")
func _sync_roster(roster: Dictionary) -> void:
	for id in roster.keys():
		var clean := Catalog.sanitize(roster[id])
		var is_new := not players.has(id)
		players[int(id)] = clean
		if is_new:
			player_registered.emit(int(id), clean)
