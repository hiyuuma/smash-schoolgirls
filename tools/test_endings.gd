extends SceneTree
## 最終QA: 97エンディング検証。`godot --headless -s tools/test_endings.gd`
## game_state.ending_event() の分岐を 24人×4種（true / r / f / open）＋ normal で検証する。
## あわせて各エンディングIDが story に実在すること、TRUE条件の境界も確認する。

const Cast = preload("res://scripts/data/cast.gd")

var pass_count := 0
var fail_count := 0
var fails: Array[String] = []

func _check(label: String, got: String, want: String) -> void:
	if got == want:
		pass_count += 1
		print("PASS ", label, " -> ", got)
	else:
		fail_count += 1
		fails.append("%s: got=%s want=%s" % [label, got, want])
		print("FAIL ", label, " -> got=", got, " want=", want)

func _check_true(label: String, ok: bool) -> void:
	if ok:
		pass_count += 1
		print("PASS ", label)
	else:
		fail_count += 1
		fails.append(label)
		print("FAIL ", label)

func _reset() -> Node:
	var g: Node = root.get_node("/root/Game")
	g.new_game(401)
	return g

func _set_rel(g: Node, h: String, b: float, t: float) -> void:
	g.heroines[h].bond = b
	g.heroines[h].trust = t

func _run() -> void:
	await process_frame
	await process_frame
	_check_true("heroines == 24", Cast.HEROINES.size() == 24)

	# --- normal: ルート未選択 ---
	var g := _reset()
	_check("normal (no route)", g.ending_event(), "end_normal")
	_check_true("story exists end_normal", g.event_story_exists("end_normal"))

	# --- 24人 × 4種 ---
	for h: String in Cast.HEROINES:
		# open: ルート選択済みだが couple / friend_pact / TRUE条件なし
		g = _reset()
		g.route = h + "_r"
		_set_rel(g, h, 50.0, 50.0)
		g.results["T"] = "t0"
		_check(h + " open", g.ending_event(), h + "_end_open")
		_check_true("story exists " + h + "_end_open", g.event_story_exists(h + "_end_open"))

		# r: couple フラグ
		g = _reset()
		g.route = h + "_r"
		_set_rel(g, h, 70.0, 60.0)
		g.results["T"] = "t0"
		g.set_flag("couple_" + h, true)
		_check(h + " r (couple)", g.ending_event(), h + "_end_r")
		_check_true("story exists " + h + "_end_r", g.event_story_exists(h + "_end_r"))

		# f: 友情ルート + friend_pact
		g = _reset()
		g.route = h + "_f"
		_set_rel(g, h, 70.0, 70.0)
		g.results["T"] = "t0"
		g.set_flag("friend_pact", true)
		_check(h + " f (friend_pact)", g.ending_event(), h + "_end_f")
		_check_true("story exists " + h + "_end_f", g.event_story_exists(h + "_end_f"))

		# true: d1視聴 + bond>=82 + trust>=78 + 夏結果 t2/t3
		g = _reset()
		g.route = h + "_r"
		_set_rel(g, h, 90.0, 85.0)
		g.seen[h + "_d1"] = 300
		g.results["T"] = "t2"
		_check(h + " true", g.ending_event(), h + "_end_true")
		_check_true("story exists " + h + "_end_true", g.event_story_exists(h + "_end_true"))

	# --- TRUE条件の境界・フォールバック（代表: sakura） ---
	# 境界ちょうど（bond 82 / trust 78 / t3）で TRUE
	g = _reset()
	g.route = "sakura_r"
	_set_rel(g, "sakura", 82.0, 78.0)
	g.seen["sakura_d1"] = 300
	g.results["T"] = "t3"
	_check("sakura true boundary", g.ending_event(), "sakura_end_true")
	# bond が 1 不足すると couple へ落ちる
	g.set_flag("couple_sakura", true)
	_set_rel(g, "sakura", 81.0, 78.0)
	_check("sakura true bond-1 -> r", g.ending_event(), "sakura_end_r")
	# 夏結果 t1 では TRUE にならない
	_set_rel(g, "sakura", 90.0, 85.0)
	g.results["T"] = "t1"
	_check("sakura true T=t1 -> r", g.ending_event(), "sakura_end_r")
	# d1 未視聴では TRUE にならない
	g.results["T"] = "t2"
	g.seen.erase("sakura_d1")
	_check("sakura true no-d1 -> r", g.ending_event(), "sakura_end_r")
	# friend_pact は恋愛ルートでは f にならない（mode=f が必要）
	g = _reset()
	g.route = "sakura_r"
	_set_rel(g, "sakura", 70.0, 70.0)
	g.set_flag("friend_pact", true)
	_check("sakura friend_pact on r route -> open", g.ending_event(), "sakura_end_open")
	# couple フラグは他人のものでは発火しない
	g = _reset()
	g.route = "sakura_r"
	_set_rel(g, "sakura", 70.0, 70.0)
	g.set_flag("couple_akane", true)
	_check("sakura couple of other -> open", g.ending_event(), "sakura_end_open")

	print("ENDINGS TEST: %d PASS, %d FAIL" % [pass_count, fail_count])
	if fail_count == 0:
		print("ENDINGS TEST OK")
		quit(0)
	else:
		print("ENDINGS TEST FAILED: ", fails)
		quit(1)

func _initialize() -> void:
	_run.call_deferred()
