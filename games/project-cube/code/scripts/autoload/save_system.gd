extends Node
## Saves the offline game to user://saves/. One "continue" slot holds the last
## played character and where they stood. The format is plain JSON with a
## version field so it can migrate, and the same character dictionary is what a
## co-op client will send to the host when it joins.

const SAVE_DIR := "user://saves"
const CONTINUE_SLOT := "continue"
const FORMAT_VERSION := 2  ## 2: parts from the art manifest

var save_dir := SAVE_DIR


func _slot_path(slot: String) -> String:
	return "%s/%s.json" % [save_dir, slot]


func has_save(slot: String = CONTINUE_SLOT) -> bool:
	return FileAccess.file_exists(_slot_path(slot))


func save_game(character: Dictionary, world: Dictionary, slot: String = CONTINUE_SLOT) -> bool:
	DirAccess.make_dir_recursive_absolute(save_dir)
	var payload := {
		"version": FORMAT_VERSION,
		"saved_at": Time.get_datetime_string_from_system(true),
		"character": character,
		"world": world,
	}
	var tmp := _slot_path(slot) + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		push_error("SaveSystem: cannot write %s" % tmp)
		return false
	f.store_string(JSON.stringify(payload, "  "))
	f.close()
	# Replace atomically so a crash mid-write never corrupts the old save.
	return DirAccess.rename_absolute(tmp, _slot_path(slot)) == OK


## Returns {} when there is no usable save.
func load_game(slot: String = CONTINUE_SLOT) -> Dictionary:
	if not has_save(slot):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(_slot_path(slot)))
	if typeof(parsed) != TYPE_DICTIONARY or int(parsed.get("version", 0)) > FORMAT_VERSION:
		return {}
	var world: Variant = parsed.get("world", {})
	var character: Variant = parsed.get("character", {})
	# Version 1 saves predate part sheets: give them their class's default look.
	if int(parsed.get("version", 0)) < 2 and typeof(character) == TYPE_DICTIONARY:
		character.erase("parts")
	return {
		"character": Catalog.sanitize(character),
		"world": world if typeof(world) == TYPE_DICTIONARY else {},
		"saved_at": str(parsed.get("saved_at", "")),
	}


func delete_save(slot: String = CONTINUE_SLOT) -> void:
	if has_save(slot):
		DirAccess.remove_absolute(_slot_path(slot))
