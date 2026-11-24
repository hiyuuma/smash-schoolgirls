# STUB (Phase 0 reconstruction)
extends Node

signal value_changed(id: String, requested: Variant, active: Variant)

func get_value(_id: String, fallback: Variant = null) -> Variant:
	return fallback

func set_value(id: String, _value: Variant) -> void:
	push_warning("Phase 0: tuning write unavailable for " + id)
