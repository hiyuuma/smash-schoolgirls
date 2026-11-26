extends SceneTree
## 最終QA: セーブ移行検証。`godot --headless -s tools/test_save_migration.gd`
## 3人版・4人版時代の旧形式セーブ（対象が不足し、一部キーが欠けた game dict）を
## 現行 GameState.from_dict に読み込ませ、不足分の初期化と既存値の保持を確認する。

const Cast = preload("res://scripts/data/cast.gd")

var pass_count := 0
var fail_count := 0
var fails: Array[String] = []

func _check(label: String, ok: bool) -> void:
	if ok:
		pass_count += 1
		print("PASS ", label)
	else:
		fail_count += 1
		fails.append(label)
		print("FAIL ", label)

func _initialize() -> void:
	await process_frame
	await process_frame
	var gs: Node = root.get_node_or_null("/root/Game")
	_check("Game autoload exists", gs != null)
	if gs == null:
		_finish()
		return
	# 4人版（E工程）相当の旧セーブ: 対象は sakura/akane/fuko/yui のみ、
	# heroine エントリも bond だけを持つ部分形式。plan/lineup/fuko_work 等は欠落。
	var old_save := {
		"v": 1,
		"seed": 42,
		"day": 120,
		"slot": "evening",
		"players": {},
		"rivals": {"chikane": 12.0},
		"heroines": {
			"sakura": {"bond": 66.0, "trust": 51.0, "last_day": 100, "chat_i": 2},
			"akane": {"bond": 30.0},
			"fuko": {"bond": 25.0, "trust": 20.0},
			"yui": {"bond": 40.0, "trust": 33.0, "last_day": 90, "chat_i": 1},
		},
		"flags": {"summer_fixed": true},
		"seen": {"sakura_r1": true},
		"route": "sakura:r",
		"coach_skill": 12.0,
		"team": 55.0,
	}
	gs.from_dict(old_save)
	# 全24対象が揃うこと
	var heroines: Dictionary = gs.heroines
	_check("all 24 heroines present after migration", heroines.size() == Cast.HEROINES.size())
	for h in Cast.HEROINES:
		_check("heroine entry complete: " + h, heroines.has(h) and (heroines[h] as Dictionary).has("bond") and (heroines[h] as Dictionary).has("trust") and (heroines[h] as Dictionary).has("last_day") and (heroines[h] as Dictionary).has("chat_i"))
	# 既存値が保持されること
	_check("sakura bond preserved", absf(float(gs.bond("sakura")) - 66.0) < 0.01)
	_check("sakura trust preserved", absf(float(gs.trust("sakura")) - 51.0) < 0.01)
	_check("akane bond preserved", absf(float(gs.bond("akane")) - 30.0) < 0.01)
	_check("akane trust filled with initial", absf(float(gs.trust("akane")) - float(Cast.initial_trust("akane"))) < 0.01)
	_check("new heroine mio initialized", absf(float(gs.bond("mio")) - float(Cast.initial_bond("mio"))) < 0.01)
	# ライバルの不足分が初期化され、既存値が残ること
	_check("rival chikane preserved", absf(float(gs.rivals.get("chikane", -1.0)) - 12.0) < 0.01)
	for r in Cast.RIVAL_TARGETS:
		_check("rival present: " + r, gs.rivals.has(r))
	# その他の状態が保持・既定化されること
	_check("day preserved", int(gs.day) == 120)
	_check("route preserved", str(gs.route) == "sakura:r")
	_check("flag preserved", bool(gs.flag("summer_fixed")))
	_check("team preserved", absf(float(gs.team) - 55.0) < 0.01)
	# 移行後に再保存→再読込しても壊れないこと（往復）
	var roundtrip: Dictionary = gs.to_dict()
	gs.from_dict(roundtrip)
	_check("roundtrip keeps 24 heroines", (gs.heroines as Dictionary).size() == Cast.HEROINES.size())
	_check("roundtrip keeps sakura bond", absf(float(gs.bond("sakura")) - 66.0) < 0.01)
	_finish()

func _finish() -> void:
	print("RESULT pass=%d fail=%d" % [pass_count, fail_count])
	for f in fails:
		print("FAILED: ", f)
	quit(1 if fail_count > 0 else 0)
