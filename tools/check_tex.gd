extends SceneTree

func _initialize() -> void:
	for p: String in ["res://assets/cg/cg_sakura_d.webp", "res://assets/cg/cg_akane_d.webp", "res://assets/cg/cg_fuko_d.webp"]:
		print(p, " exists=", ResourceLoader.exists(p), " load=", load(p))
	quit(0)
