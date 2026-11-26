extends SceneTree
## TuningStore 永続化の検証。`godot --headless -s tools/test_tuning.gd`

const OVERRIDES := "user://tuning_overrides.json"
const SCRIPT := "res://autoload/tuning_store.gd"

var pass_count := 0
var fail_count := 0

func _check(name: String, ok: bool) -> void:
	if ok:
		pass_count += 1
		print("PASS ", name)
	else:
		fail_count += 1
		printerr("FAIL ", name)

func _fresh_store() -> Node:
	var s: Node = load(SCRIPT).new()
	root.add_child(s) # _ready() で既定値+上書きを読む
	return s

func _initialize() -> void:
	if FileAccess.file_exists(OVERRIDES):
		DirAccess.remove_absolute(OVERRIDES)
	var ts: Node = root.get_node_or_null("TuningStore")
	_check("autoload exists", ts != null)

	# (a) set_value → 再インスタンス化後も get_value で返る
	var events: Array = []
	ts.value_changed.connect(func(id: String, req: Variant, act: Variant) -> void: events.append([id, req, act]))
	ts.set_value("audio.master.volume_db", -12.0)
	_check("set/get same session", float(ts.get_value("audio.master.volume_db")) == -12.0)
	var ts2 := _fresh_store()
	_check("persisted across instances", float(ts2.get_value("audio.master.volume_db")) == -12.0)
	ts2.queue_free()
	_check("value_changed emitted", events.size() == 1 and events[0][0] == "audio.master.volume_db" and events[0][2] == -12.0)

	# (b) 範囲外クランプ
	ts.set_value("audio.master.volume_db", 10.0)
	_check("clamp volume high", float(ts.get_value("audio.master.volume_db")) == 0.0)
	ts.set_value("audio.master.volume_db", -100.0)
	_check("clamp volume low", float(ts.get_value("audio.master.volume_db")) == -60.0)
	ts.set_value("ui.text_speed", 999.0)
	_check("clamp text_speed", float(ts.get_value("ui.text_speed")) == 200.0)
	ts.set_value("gameplay.growth", 0.0)
	_check("clamp growth", float(ts.get_value("gameplay.growth")) == 0.1)
	ts.set_value("gameplay.confess_bond", 150.0)
	_check("clamp confess_bond", float(ts.get_value("gameplay.confess_bond")) == 100.0)
	# bool キーに非 bool は拒否
	ts.set_value("audio.master.muted", "yes")
	_check("bool rejects string", ts.get_value("audio.master.muted") == false)
	ts.set_value("audio.master.muted", true)
	_check("bool accepts bool", ts.get_value("audio.master.muted") == true)
	# 数値キーに非数値は拒否
	ts.set_value("ui.text_speed", "fast")
	_check("float rejects string", float(ts.get_value("ui.text_speed")) == 200.0)

	# (c) 未知 id は保存しない
	var n_before: int = JSON.parse_string(FileAccess.get_file_as_string(OVERRIDES)).size()
	ts.set_value("bogus.id", 1.0)
	_check("unknown id fallback", ts.get_value("bogus.id", "fb") == "fb")
	var n_after: int = JSON.parse_string(FileAccess.get_file_as_string(OVERRIDES)).size()
	_check("unknown id not persisted", n_after == n_before)

	# (d) 壊れた上書きファイルでも既定値で起動
	var f := FileAccess.open(OVERRIDES, FileAccess.WRITE)
	f.store_string("{not valid json!!!")
	f.close()
	var ts3 := _fresh_store()
	_check("corrupt file -> defaults", float(ts3.get_value("ui.text_speed")) == 55.0)
	ts3.queue_free()
	# 型違い（配列）も無視
	f = FileAccess.open(OVERRIDES, FileAccess.WRITE)
	f.store_string("[1,2,3]")
	f.close()
	var ts4 := _fresh_store()
	_check("array file -> defaults", float(ts4.get_value("ui.text_speed")) == 55.0)
	ts4.queue_free()
	# 未知キー・型違いキー混じりの辞書は既知の正当キーのみ採用
	f = FileAccess.open(OVERRIDES, FileAccess.WRITE)
	f.store_string(JSON.stringify({"ui.text_speed": 30.0, "bogus": 1, "gameplay.growth": "x", "audio.master.muted": "y"}))
	f.close()
	var ts5 := _fresh_store()
	_check("mixed file keeps valid", float(ts5.get_value("ui.text_speed")) == 30.0 and ts5.get_value("audio.master.muted") == false)
	ts5.queue_free()

	# (e) reset_all で既定値に戻る
	var ts6 := _fresh_store()
	ts6.set_value("gameplay.bond_gain", 2.0)
	ts6.reset_all()
	_check("reset_all restores default", float(ts6.get_value("gameplay.bond_gain")) == 1.0 and float(ts6.get_value("ui.text_speed")) == 55.0)
	_check("reset_all deletes file", not FileAccess.file_exists(OVERRIDES))
	ts6.queue_free()

	# 後始末: 上書きを消して自動ロードへ影響させない
	if FileAccess.file_exists(OVERRIDES):
		DirAccess.remove_absolute(OVERRIDES)

	print("TUNING TEST: %d PASS, %d FAIL" % [pass_count, fail_count])
	if fail_count == 0:
		print("TUNING TEST OK")
	quit(0 if fail_count == 0 else 1)
