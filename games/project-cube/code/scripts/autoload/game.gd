extends Node
## Game flow: scene changes, the current session and saving.

const MAIN_MENU := "res://scenes/main_menu.tscn"
const CREATOR := "res://scenes/character_creator.tscn"
const WORLD := "res://scenes/world.tscn"

## Where the next world load should put the local player ({} = spawn point).
var pending_world: Dictionary = {}
## Set by the world while it runs, so the pause menu can save.
var world: Node = null


func _ready() -> void:
	_setup_input()


func goto_main_menu() -> void:
	Net.stop()
	get_tree().paused = false
	get_tree().change_scene_to_file(MAIN_MENU)


func goto_creator() -> void:
	get_tree().change_scene_to_file(CREATOR)


func start_new_offline(character: Dictionary) -> void:
	Net.start_offline(character)
	pending_world = {}
	get_tree().change_scene_to_file(WORLD)
	# Save right away so Continue works even if the game is closed.
	save_now.call_deferred()


func continue_offline() -> bool:
	var save := SaveSystem.load_game()
	if save.is_empty():
		return false
	Net.start_offline(save["character"])
	pending_world = save["world"]
	get_tree().change_scene_to_file(WORLD)
	return true


func save_now() -> bool:
	if not Net.is_offline() and Net.mode != Net.Mode.HOST:
		return false
	var state: Dictionary = world.get_save_state() if is_instance_valid(world) else pending_world
	return SaveSystem.save_game(Net.local_character, state)


func quit_game() -> void:
	if is_instance_valid(world):
		save_now()
	get_tree().quit()


func _setup_input() -> void:
	var keys := {
		"move_up": [KEY_W, KEY_UP],
		"move_down": [KEY_S, KEY_DOWN],
		"move_left": [KEY_A, KEY_LEFT],
		"move_right": [KEY_D, KEY_RIGHT],
		"attack": [KEY_SPACE, KEY_J],
		"skill": [KEY_K],
		"pause": [KEY_ESCAPE],
		"zoom_in": [KEY_EQUAL, KEY_KP_ADD],
		"zoom_out": [KEY_MINUS, KEY_KP_SUBTRACT],
	}
	for action in keys:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		for k in keys[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(action, ev)
	var pads := {
		"attack": JOY_BUTTON_A, "skill": JOY_BUTTON_X, "pause": JOY_BUTTON_START,
	}
	for action in pads:
		var jb := InputEventJoypadButton.new()
		jb.button_index = pads[action]
		InputMap.action_add_event(action, jb)
	var axes := {
		"move_left": [JOY_AXIS_LEFT_X, -1.0], "move_right": [JOY_AXIS_LEFT_X, 1.0],
		"move_up": [JOY_AXIS_LEFT_Y, -1.0], "move_down": [JOY_AXIS_LEFT_Y, 1.0],
	}
	for action in axes:
		var jm := InputEventJoypadMotion.new()
		jm.axis = axes[action][0]
		jm.axis_value = axes[action][1]
		InputMap.action_add_event(action, jm)
		InputMap.action_set_deadzone(action, 0.3)
