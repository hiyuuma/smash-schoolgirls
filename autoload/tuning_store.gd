extends Node
## チューニング値ストア。
## 既定値は res://config/tuning.json（読み取り専用）。
## ユーザー上書きは user://tuning_overrides.json に保存し、起動時に既定値へ重ねる。

signal value_changed(id: String, requested: Variant, active: Variant)

const DEFAULTS_PATH := "res://config/tuning.json"
const OVERRIDES_PATH := "user://tuning_overrides.json"

var _defaults: Dictionary = {}
var _overrides: Dictionary = {}
var _loaded := false

func _ready() -> void:
	_ensure_loaded()

func get_value(id: String, fallback: Variant = null) -> Variant:
	_ensure_loaded()
	if _overrides.has(id):
		return _overrides[id]
	return _defaults.get(id, fallback)

func set_value(id: String, value: Variant) -> void:
	_ensure_loaded()
	if not _defaults.has(id):
		push_warning("TuningStore: unknown id " + id)
		return
	var previous: Variant = get_value(id)
	var active: Variant = _sanitize(id, value)
	if active == null:
		push_warning("TuningStore: rejected value for " + id)
		return
	_overrides[id] = active
	_save_overrides()
	if active != previous:
		value_changed.emit(id, value, active)

func reset_all() -> void:
	_ensure_loaded()
	var old := _overrides.duplicate()
	_overrides.clear()
	if FileAccess.file_exists(OVERRIDES_PATH):
		DirAccess.remove_absolute(OVERRIDES_PATH)
	for id: String in old:
		var active: Variant = _defaults.get(id)
		if active != old[id]:
			value_changed.emit(id, active, active)

func _ensure_loaded() -> void:
	if _loaded:
		return
	_loaded = true
	var parsed: Variant = _parse_json_file(DEFAULTS_PATH)
	if parsed is Dictionary:
		_defaults = parsed
	_load_overrides()

func _load_overrides() -> void:
	if not FileAccess.file_exists(OVERRIDES_PATH):
		return
	var parsed: Variant = _parse_json_file(OVERRIDES_PATH)
	if not parsed is Dictionary:
		push_warning("TuningStore: overrides file is corrupt, using defaults")
		return
	for id: String in parsed:
		if not _defaults.has(id):
			continue
		var v: Variant = _sanitize(id, parsed[id])
		if v != null:
			_overrides[id] = v

func _parse_json_file(path: String) -> Variant:
	var j := JSON.new()
	if j.parse(FileAccess.get_file_as_string(path)) != OK:
		return null
	return j.data

func _save_overrides() -> void:
	var f := FileAccess.open(OVERRIDES_PATH, FileAccess.WRITE)
	if f == null:
		push_error("TuningStore: cannot write " + OVERRIDES_PATH)
		return
	f.store_string(JSON.stringify(_overrides, "  "))
	f.close()

func _sanitize(id: String, value: Variant) -> Variant:
	var base: Variant = _defaults[id]
	if base is bool:
		return value if value is bool else null
	if base is float or base is int:
		if not (value is float or value is int):
			return null
		var clamp_range := _clamp_range(id)
		var v := float(value)
		if clamp_range.size() == 2:
			v = clampf(v, clamp_range[0], clamp_range[1])
		return v
	return value if typeof(value) == typeof(base) else null

func _clamp_range(id: String) -> Array:
	if id.begins_with("audio.") and id.ends_with(".volume_db"):
		return [-60.0, 0.0]
	match id:
		"ui.text_speed":
			return [5.0, 200.0]
		"gameplay.growth", "gameplay.rival_growth", "gameplay.bond_gain":
			return [0.1, 5.0]
		"gameplay.confess_bond", "gameplay.confess_trust", "gameplay.skill_bond", "gameplay.skill_trust":
			return [0.0, 100.0]
	return []
