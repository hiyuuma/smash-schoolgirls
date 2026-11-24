# STUB (Phase 0 reconstruction)
extends RefCounted

const Cast = preload("res://scripts/data/cast.gd")

static func has(id: String) -> bool:
	return Cast.has_sprite(id)

static func sprite_path(id: String, expression: String, outfit: String = "uniform") -> String:
	return Cast.sprite_path(id, expression, outfit)

static func display_name(id: String) -> String:
	return Cast.display_name(id)

static func color_of(id: String) -> Color:
	return Cast.color_of(id)
