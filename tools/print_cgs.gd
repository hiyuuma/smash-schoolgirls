extends SceneTree

func _init() -> void:
	var G = load("res://scripts/ui/gallery_screen.gd")
	print("CGS=", G.CGS)
	quit()
