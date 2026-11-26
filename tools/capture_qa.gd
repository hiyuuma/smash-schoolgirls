extends SceneTree
## 最終QA用キャプチャ: タイトル／物語（新背景＋新立ち絵）／設定画面を撮る。
## Xvfb 下で --resolution を変えて実行し、/tmp/shots_qa/*.png に保存する。

var main: Control
var _step := 0
var _t := 0.0

func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute("/tmp/shots_qa")
	var scene: PackedScene = load("res://scenes/main.tscn")
	main = scene.instantiate()
	root.add_child(main)

func _shot(name_id: String) -> void:
	var img: Image = root.get_viewport().get_texture().get_image()
	img.save_png("/tmp/shots_qa/%s.png" % name_id)
	print("saved ", name_id)

func _advance_story(times: int) -> void:
	var s: Control = main.current_screen
	if s != null and s.has_method("_on_click"):
		for i in times:
			s._on_click()

func _process(delta: float) -> bool:
	_t += delta
	if _t < (3.0 if _step == 0 else 2.2):
		return false
	_t = 0.0
	match _step:
		0:
			_shot("01_title")
			main.play_event("com_01")
		1:
			_advance_story(3)
		2:
			_shot("02_story_clubroom")
			main.play_event("renka_c1")
		3:
			_advance_story(3)
		4:
			_shot("03_story_renka")
			main.open_screen("res://scripts/ui/settings_screen.gd")
		5:
			_shot("04_settings")
			quit(0)
	_step += 1
	return false
