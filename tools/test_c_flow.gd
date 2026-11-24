extends SceneTree
## 一時検証: flow._end_day() の pending_report を翌朝の hub が表示するか。

var main: Control
var step := 0
var t := 0.0
var out_dir := "/tmp/c_pending"

func _initialize() -> void:
	if OS.get_environment("SHOT_DIR") != "":
		out_dir = OS.get_environment("SHOT_DIR")
	DirAccess.make_dir_recursive_absolute(out_dir)
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)

func _process(delta: float) -> bool:
	t += delta
	if t < (2.2 if step == 0 else 1.8):
		return false
	t = 0.0
	var g: Node = main.game
	match step:
		0:
			g.new_game(777)
			g.day = 47
			g.slot = "done"
			g.team = 58.0
			g.heroines.sakura.bond = 58.0
			g.heroines.sakura.trust = 52.0
			g.heroines.akane.bond = 34.0
			g.heroines.fuko.bond = 44.0
			g.seen["sakura_c1"] = 1
			g.seen["sakura_c2"] = 30
			g.seen["akane_c1"] = 40
			g.seen["fuko_c1"] = 20
			main.flow._end_day()
			print("PENDING=", g.meta.get("pending_report", {}).keys())
			var h: Control = load("res://scripts/ui/hub_screen.gd").new()
			h.setup(main, {})
			main.set_screen(h)
		1:
			var img: Image = root.get_viewport().get_texture().get_image()
			img.save_png("%s/pending_report.png" % out_dir)
			print("PENDING_AFTER=", g.meta.get("pending_report", {}))
			quit(0)
	step += 1
	return false
