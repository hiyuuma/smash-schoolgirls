extends RefCounted
## 画面なしで1イベントを実行する（ボット検証用）。chooser.call(event_id, options) -> int

static func run(game: Node, eid: String, chooser: Callable) -> Dictionary:
	var ev: Dictionary = game.story.get(eid, {})
	if ev.is_empty():
		return {"ok": false}
	var ops: Array = ev.ops
	var labels: Dictionary = ev.labels
	var pc := 0
	var steps := 0
	var cgs: Array = []
	while pc < ops.size() and steps < 5000:
		steps += 1
		var op: Array = ops[pc]
		pc += 1
		match str(op[0]):
			"choice":
				var opts: Array = op[1]
				var i: int = clampi(int(chooser.call(eid, opts)), 0, opts.size() - 1)
				var o: Dictionary = opts[i]
				for fx: Array in o.fx:
					game.apply_effect(fx)
				if str(o.goto) != "":
					var t0 := int(labels.get(str(o.goto), pc))
					if t0 != pc - 1:
						pc = t0
			"goto":
				var t1 := int(labels.get(str(op[1]), pc))
				if t1 != pc - 1:
					pc = t1
			"if":
				if game.check_cond(op[1]):
					var t2 := int(labels.get(str(op[2]), pc))
					if t2 != pc - 1:
						pc = t2
			"fx":
				game.apply_effect(op[1])
			"cg":
				cgs.append(str(op[1]))
			"end":
				pc = ops.size()
	game.mark_seen(eid)
	return {"ok": steps < 5000, "cgs": cgs}
