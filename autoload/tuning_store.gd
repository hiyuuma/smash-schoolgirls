# STUB: packaged defaults only. Writes and persistence are pending.
extends Node

signal value_changed(id: String, requested: Variant, active: Variant)

var _defaults: Dictionary = {}

func _ready() -> void:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://config/tuning.json"))
	if parsed is Dictionary:
		_defaults = parsed

func get_value(id: String, fallback: Variant = null) -> Variant:
	return _defaults.get(id, fallback)

func set_value(id: String, _value: Variant) -> void:
	push_warning("Tuning persistence unavailable for " + id)
