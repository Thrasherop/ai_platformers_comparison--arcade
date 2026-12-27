extends Node
## Headless route-bot. Plays each level's route() through the REAL player physics.
## For every timed cast it snapshots state, dry-runs the jump to measure the width of the
## valid-cast window (ms), rewinds, then executes the cast in the middle of that window.
## Usage: godot --headless --fixed-fps 120 --path . -- --bot=all   (or --bot=0,2)

const FPS := 120.0
const DT := 1.0 / 120.0

var levels: Array = []
var level: LevelBase
var p: Player
var report: Array[String] = []
var total_fail := 0
var min_window := 1e9
var frame := 0
var runup_f := 0

signal _tick


func _ready() -> void:
	process_physics_priority = -100
	var arg: String = Game.main._args.get("bot", "all")
	if arg == "all":
		for i in Game.LEVELS.size():
			levels.append(i)
	else:
		for s in arg.split(","):
			levels.append(int(s))
	_run.call_deferred()


func _physics_process(_d: float) -> void:
	frame += 1
	_tick.emit()


func _wait_frames(n: int) -> void:
	for i in n:
		await _tick
	# inputs set for this frame are consumed by the player after us (priority)


func _clear_pulses() -> void:
	p.bot_input["jump_pressed"] = false
	p.bot_input["cast_pressed"] = false


func log_line(s: String) -> void:
	print(s)
	report.append(s)


func _run() -> void:
	for li in levels:
		await _run_level(li)
	log_line("==== BOT SUMMARY: %d failures; tightest cast window %.0f ms ====" % [total_fail, min_window])
	var f := FileAccess.open("user://bot_report.txt", FileAccess.WRITE)
	if f:
		f.store_string("\n".join(report))
	get_tree().quit(1 if total_fail > 0 else 0)


func _run_level(li: int) -> void:
	var L: Dictionary = Game.LEVELS[li]
	if not ResourceLoader.exists(L.script):
		log_line("[L%d] missing script" % li)
		return
	Game.level_index = li
	level = load(L.script).new()
	Game.main.add_child(level)
	Game.main.level = level
	Game.on_level_started(li)
	p = level.player
	p.bot_input = {"move": Vector2.ZERO, "jump": false, "jump_pressed": false, "cast_pressed": false}
	await _wait_frames(10)
	var route: Array = level.route() if level.has_method("route") else []
	log_line("[L%d %s] route with %d steps" % [li, L.hour, route.size()])
	var deaths_before := Game.deaths_level
	var ok := true
	var step_i := 0
	for step in route:
		step_i += 1
		var res: String = await _do(step)
		var tag := "ok" if res.begins_with("ok") else "FAIL"
		log_line("  %02d %-12s %s %s" % [step_i, str(step[0]), tag, res.trim_prefix("ok")])
		if tag == "FAIL":
			ok = false
			total_fail += 1
			break
		if Game.deaths_level > deaths_before:
			log_line("  !! player died during step %d" % step_i)
			ok = false
			total_fail += 1
			break
	log_line("[L%d] %s  (sim time %.1fs)" % [li, "PASSED" if ok else "FAILED", level.level_time])
	level.queue_free()
	await level.tree_exited
	Game.level = null


# ------------------------------------------------------------------ snapshot / rewind
func _snap() -> Dictionary:
	var g := {}
	for n in get_tree().get_nodes_in_group("glint"):
		g[n] = n.visible
	return {"pos": p.global_position, "vel": p.velocity, "charge": p.charge, "chain": p.chain,
		"cd": p.cast_cd, "hang": p.hang_t, "jumping": p.jumping, "coyote": p.coyote_t,
		"t": level.level_time, "glints": g, "wof": p.was_on_floor, "yaw": p.facing_yaw,
		"deaths": Game.deaths_level, "tdeaths": Game.total_deaths,
		"puzzle": level.puzzle_snapshot(false) if level.has_method("puzzle_snapshot") else {}}


func _restore(s: Dictionary) -> void:
	if not p.alive:
		p.revive()
	Game.deaths_level = s.deaths
	Game.total_deaths = s.tdeaths
	p.global_position = s.pos
	p.velocity = s.vel
	p.charge = s.charge
	p.chain = s.chain
	p.cast_cd = s.cd
	p.hang_t = s.hang
	p.jumping = s.jumping
	p.coyote_t = s.coyote
	p.jump_buf = 0.0
	p.cast_buf = 0.0
	p.was_on_floor = s.wof
	level.level_time = s.t
	for n in s.glints:
		if is_instance_valid(n):
			n.visible = s.glints[n]
	if level.has_method("puzzle_restore"):
		level.puzzle_restore(s.puzzle)


# ------------------------------------------------------------------ actions
var cond_minspeed := 0.0

func _cond(target, radius: float) -> bool:
	var sh := p.shadow
	if not sh.get("valid", false) or not p.charge or p.cast_cd > 0.0:
		return false
	if cond_minspeed > 0.0 and Vector2(p.velocity.x, p.velocity.z).length() < cond_minspeed:
		return false
	if target is Node:
		return sh.get("collider") == target
	if target is Array:
		return sh.get("collider") in target
	if target is String:
		var col = sh.get("collider")
		return col is Node and (col as Node).is_in_group("cloth")
	return (sh.arrival as Vector3).distance_to(target) <= radius


func _do(step: Array) -> String:
	var op: String = step[0]
	match op:
		"goto":
			return await _goto(step[1], step[2] if step.size() > 2 else 0.25)
		"wait":
			p.bot_input.move = Vector2.ZERO
			await _wait_frames(int(float(step[1]) * FPS))
			return "ok"
		"land":
			return await _land()
		"cast":
			# immediate standing cast; must be valid now (after settling)
			p.bot_input.move = Vector2.ZERO
			await _wait_frames(6)
			var target = step[1]
			var radius: float = step[2] if step.size() > 2 else 1.0
			if not _cond(target, radius):
				return "shadow not on target (valid=%s kind=%s arrival=%s want %s)" % [p.shadow.get("valid", false), p.shadow.get("kind", "-"), p.shadow.get("arrival", p.shadow.get("point", "-")), target]
			p.bot_input.cast_pressed = true
			await _wait_frames(1)
			_clear_pulses()
			return await _land()
		"jump_cast", "run_jump_cast", "air_cast":
			return await _timed_cast(step)
		"expect_cp":
			for c in get_tree().get_nodes_in_group("checkpoint"):
				if c.index == int(step[1]):
					var to: Vector3 = c.global_position
					var away := (p.global_position - to)
					away.y = 0
					var r := await _goto(to + away.normalized() * 1.0, 0.4)
					if not r.begins_with("ok"):
						return r
			await _wait_frames(4)
			return "ok" if level.checkpoint_index >= int(step[1]) else "checkpoint %d not reached (at %d)" % [step[1], level.checkpoint_index]
		"expect_goal":
			await _wait_frames(8)
			return "ok" if level.goal_node and level.goal_node.done else "goal not reached"
		"expect_light":
			# [expect_light, kind]: who owns the shadow while standing here: sun / beam / lamp / none
			p.bot_input.move = Vector2.ZERO
			await _wait_frames(6)
			var kind: String = p.light.get("kind", "none") if p.light.get("ok", false) else "none"
			return "ok" if kind == step[1] else "light is %s, expected %s (at %s)" % [kind, step[1], _v(p.global_position)]
		"shot":
			# [shot, name, {jump: bool, at: s}]: save what the player sees (windowed runs with
			# --shots=DIR only), optionally at time `at` into a standing jump. Lands afterwards.
			var so: Dictionary = step[2] if step.size() > 2 else {}
			var jump: bool = so.get("jump", false)
			var at_f := int(float(so.get("at", 0.3)) * FPS) if jump else 12
			if so.has("yaw") and level.rig:
				level.rig.yaw = deg_to_rad(float(so["yaw"]))
				level.rig.pitch = deg_to_rad(float(so.get("pitch", -20.0)))
				level.rig.snap()
			for f in at_f:
				p.bot_input.move = Vector2.ZERO
				p.bot_input.jump = jump and f < int(0.5 * FPS)
				p.bot_input.jump_pressed = jump and f == 0
				await _wait_frames(1)
				_clear_pulses()
			if Game.main._args.has("shots") and DisplayServer.get_name() != "headless":
				Game.main.hud.fade.color.a = 0.0   # the bot never runs the level's fade-in
				await RenderingServer.frame_post_draw
				var path := "%s/%s.png" % [Game.main._args["shots"], step[1]]
				get_viewport().get_texture().get_image().save_png(path)
				await _wait_frames(1)   # resume inside a physics tick again, or the next input is lost
			p.bot_input.jump = false
			return await _land() if jump else "ok"
		"point":
			# [point, mark, timeout]: stand still until the mark is latched (or held on)
			p.bot_input.move = Vector2.ZERO
			var mk: Mark = step[1]
			for f in int(float(step[2] if step.size() > 2 else 3.0) * FPS):
				if mk.is_on():
					return "ok after %.2fs" % (f / FPS)
				await _wait_frames(1)
				if not p.alive:
					return "died while pointing"
			return "mark %s never came on (shadow %s at %s, aim %s)" % [mk.glyph, p.shadow.get("kind", "-"), p.shadow.get("point", "-"), p.shadow.get("aim", "-")]
		"expect_mark":
			await _wait_frames(2)
			var mk2: Mark = step[1]
			return "ok" if mk2.is_on() == bool(step[2]) else "mark %s is %s" % [mk2.glyph, "on" if mk2.is_on() else "off"]
		"expect_state", "wait_state":
			# [expect_state, mech, state] / [wait_state, mech, state or level, timeout]
			var me: Mechanism = step[1]
			var want = step[2]
			var tmax := int(float(step[3] if step.size() > 3 else 0.1) * FPS)
			if op == "expect_state":
				tmax = 3
			var still := 0
			for f in tmax:
				p.bot_input.move = Vector2.ZERO
				await _wait_frames(1)
				var ok2 := false
				if want is String:
					ok2 = me.state == want and not me.moving(level.level_time) if not me.continuous else (want == "low" and me.level <= me.level_min + 0.01)
				else:
					ok2 = absf(me.level - float(want)) < 0.35 and not me.holding
				still = still + 1 if ok2 else 0
				if Game.main._args.has("trace") and f % 10 == 0:
					log_line("        t%d %s moving %s light %s aim %s" % [f, me.state, me.moving(level.level_time), p.light.get("kind", "-"), p.shadow.get("aim", "-")])
				if still >= (8 if op == "wait_state" else 1):
					return "ok after %.2fs (level %.2f)" % [f / FPS, me.level] if me.continuous else "ok after %.2fs" % (f / FPS)
				if not p.alive:
					return "died while waiting"
			return "mechanism %s is %s (level %.2f), wanted %s" % [me.glyph, me.state, me.level, str(want)]
		"jump_press":
			# [jump_press, mark, {hold}]: a standing jump; the mark must come on during it
			var jo: Dictionary = step[2] if step.size() > 2 else {}
			var mk3: Mark = step[1]
			var hold_f := int(float(jo.get("hold", 0.5)) * FPS)
			var seen := mk3.is_on()
			for f in int(1.4 * FPS):
				p.bot_input.move = Vector2.ZERO
				p.bot_input.jump = f < hold_f
				p.bot_input.jump_pressed = f == 0
				await _wait_frames(1)
				_clear_pulses()
				seen = seen or mk3.is_on()
				if Game.main._args.has("trace") and f % 4 == 0:
					log_line("        f%d y %.2f light %s aim %s touched %s fill %.2f" % [f, p.global_position.y, p.light.get("kind", "-"), p.shadow.get("aim", "-"), mk3.touched, mk3.fill])
				if f > 10 and p.is_on_floor():
					break
			p.bot_input.jump = false
			var lr := await _land()
			if not seen:
				return "mark %s did not come on during the jump" % mk3.glyph
			return lr
		"walk_hold":
			# [walk_hold, [waypoints], beam_or_mark]: walk; fail if it ever goes dark / lets go
			var thing = step[2]
			for wp in step[1]:
				var frames := 0
				while true:
					var dd: Vector3 = wp - p.global_position
					dd.y = 0
					if dd.length() <= 0.15 and p.is_on_floor():
						break
					var k := clampf(dd.length() / 1.2, 0.12, 0.6)
					var d2 := dd.normalized() * k
					p.bot_input.move = Vector2(d2.x, d2.z)
					await _wait_frames(1)
					frames += 1
					var alive_ok: bool = (thing.active if thing is Beam else thing.is_on())
					if not alive_ok:
						p.bot_input.move = Vector2.ZERO
						return "went dark near %s (heading for %s; aim %s)" % [_v(p.global_position), _v(wp), p.shadow.get("aim", "-")]
					if frames > int(12.0 * FPS) or not p.alive:
						return "could not walk to %s" % _v(wp)
			p.bot_input.move = Vector2.ZERO
			await _wait_frames(6)
			return "ok"
		"respawn":
			# [respawn]: press R (a deliberate reset, not counted as a death) and land
			p.bot_input.move = Vector2.ZERO
			var d0 := Game.deaths_level
			var td0 := Game.total_deaths
			p.die()
			for f in int(2.0 * FPS):
				await _wait_frames(1)
				if p.alive:
					break
			Game.deaths_level = d0
			Game.total_deaths = td0
			if not p.alive:
				return "never respawned"
			return await _land()
		"expect_minute":
			# every Stray Minute in the level has been collected
			await _wait_frames(4)
			for n in level.get_children():
				if n is Minute and not n.is_queued_for_deletion():
					return "stray minute at %s not collected (at %s)" % [_v(n.global_position), _v(p.global_position)]
			return "ok"
		"hold":
			# [hold, {"move": Vector2, "jump": bool, "t": s}]
			var o: Dictionary = step[1]
			var n := int(float(o.get("t", 0.5)) * FPS)
			var move_f := int(float(o.get("move_t", o.get("t", 0.5))) * FPS)
			for f in n:
				p.bot_input.move = o.get("move", Vector2.ZERO) if f < move_f else Vector2.ZERO
				p.bot_input.jump = o.get("jump", false)
				if f == 0 and o.get("jump", false):
					p.bot_input.jump_pressed = true
				await _wait_frames(1)
				_clear_pulses()
			p.bot_input.jump = false
			p.bot_input.move = Vector2.ZERO
			return await _land()
		"expect_floor":
			await _wait_frames(2)
			for i in p.get_slide_collision_count():
				if p.get_slide_collision(i).get_collider() == step[1]:
					return "ok"
			var r := PhysicsRayQueryParameters3D.create(p.global_position + Vector3.UP * 0.3, p.global_position + Vector3.DOWN * 0.5, LightSystem.BODY_MASK, [p.get_rid()])
			var hit := p.get_world_3d().direct_space_state.intersect_ray(r)
			return "ok" if hit and hit.collider == step[1] else "not standing on expected body (at %s)" % _v(p.global_position)
		"wait_cast":
			# [wait_cast, target, timeout, opts{stand_x}] stand (optionally tracking the target's x)
			# until the shadow is on target, then cast.
			var target = step[1]
			var tmax := int(float(step[2]) * FPS)
			var o2: Dictionary = step[3] if step.size() > 3 else {}
			for f in tmax:
				if o2.get("stand_x", false) and target is Node3D:
					var dx: float = (target as Node3D).global_position.x - p.global_position.x
					p.bot_input.move = Vector2(clampf(dx * 1.5, -1.0, 1.0), 0.0) if absf(dx) > 0.3 else Vector2.ZERO
				if o2.has("track"):
					var tr: Array = o2["track"]
					var mid: Vector3 = ((tr[0] as Node3D).global_position + (tr[1] as Node3D).global_position) * 0.5
					var dd := mid - p.global_position
					dd.y = 0
					p.bot_input.move = Vector2(dd.x, dd.z).normalized() * clampf(dd.length() * 1.5, 0.0, 1.0) if dd.length() > 0.2 else Vector2.ZERO
				if Game.main._args.has("trace") and f % 30 == 0:
					var col = p.shadow.get("collider")
					log_line("        t%d light %s kind %s col %s pt %s" % [f, p.light.get("kind", "-"), p.shadow.get("kind", "-"), col.name if col else "-", p.shadow.get("point", "-")])
				if _cond(target, 1.0):
					var w0 := f
					p.bot_input.cast_pressed = true
					await _wait_frames(1)
					_clear_pulses()
					p.bot_input.move = Vector2.ZERO
					var lr := await _land()
					if not lr.begins_with("ok"):
						return lr
					return "ok after %.2fs %s" % [w0 / FPS, lr.trim_prefix("ok ")]
				await _wait_frames(1)
				if not p.alive:
					return "died while waiting"
			p.bot_input.move = Vector2.ZERO
			return "timed out waiting for shadow on target"
		"wait_until_z":
			var tmax2 := int(float(step[2]) * FPS)
			for f in tmax2:
				if p.global_position.z < float(step[1]):
					return "ok"
				await _wait_frames(1)
				if not p.alive:
					return "died while riding"
			return "never reached z %.1f (at %s)" % [step[1], _v(p.global_position)]
		"tp":
			p.global_position = step[1]
			p.velocity = Vector3.ZERO
			await _wait_frames(5)
			return "ok"
	return "unknown op"


func _goto(to: Vector3, tol: float) -> String:
	var frames := 0
	while frames < int(12.0 * FPS):
		var d := to - p.global_position
		d.y = 0
		if d.length() <= tol and p.is_on_floor():
			p.bot_input.move = Vector2.ZERO
			# settle
			await _wait_frames(12)
			return "ok"
		var k := clampf(d.length() / 1.2, 0.12, 1.0)
		var dir := d.normalized() * k
		p.bot_input.move = Vector2(dir.x, dir.z)
		await _wait_frames(1)
		frames += 1
		if not p.alive:
			return "died while walking"
	return "timeout walking to %s (at %s)" % [to, p.global_position]


func _land() -> String:
	var frames := 0
	await _wait_frames(2)
	while frames < int(6.0 * FPS):
		if p.is_on_floor() and p.velocity.y <= 0.01:
			await _wait_frames(30)
			if not p.alive:
				return "died after landing"
			return "ok landed at %s" % _v(p.global_position)
		if not p.alive:
			return "died in air"
		await _wait_frames(1)
		frames += 1
	return "never landed"


## step: [op, target, (radius), opts]
## ops: jump_cast (standing jump), run_jump_cast (run-up then jump, holding "move"),
##      air_cast (already airborne; cast when the shadow is on target).
## opts: hold (jump hold s), move (Vector2), pick (early/middle/late), runup (s), minspeed,
##       retry (attempts, waiting 0.1 s between for moving things), verify (body that must be
##       landed on: the bot then measures the TRUE success window by replaying every 2nd frame).
func _timed_cast(step: Array) -> String:
	var op: String = step[0]
	var target = step[1]
	var radius: float = step[2] if step.size() > 2 and not (step[2] is Dictionary) else 1.0
	var o: Dictionary = {}
	for x in step:
		if x is Dictionary:
			o = x
	var hold: float = o.get("hold", 0.5)
	var move: Vector2 = o.get("move", Vector2.ZERO)
	var pick: String = o.get("pick", "middle")
	runup_f = int(float(o.get("runup", 0.0)) * FPS)
	var max_f := int(float(o.get("max", 1.6)) * FPS) + runup_f
	var tries := int(o.get("retry", 1))
	var verify = o.get("verify", null)
	if op != "air_cast":
		await _wait_frames(4)
	for attempt in tries:
		var snap := _snap()
		cond_minspeed = float(o.get("minspeed", 0.0))
		# ---- dry run: where is the shadow valid?
		var windows: Array = []
		var cur_start := -1
		var best_y := -1e9
		var best_y_f := -1
		_resync()
		for f in max_f:
			_drive(op, f, hold, move)
			await _wait_frames(1)
			_clear_pulses()
			var c := _cond(target, radius)
			if Game.main._args.has("trace") and f % 4 == 0:
				var col = p.shadow.get("collider")
				var cl := ""
				for cn in get_tree().get_nodes_in_group("cloth"):
					if absf(cn.global_position.z - p.global_position.z) < 6.0:
						cl += _v(cn.global_position) + " "
				log_line("        f%d pos %s kind %s col %s valid %s | cloth %s" % [f, _v(p.global_position), p.shadow.get("kind", "-"), col.name if col else "-", p.shadow.get("valid", false), cl])
			if c and (p.shadow.arrival as Vector3).y > best_y:
				best_y = (p.shadow.arrival as Vector3).y
				best_y_f = f
			if c and cur_start < 0:
				cur_start = f
			elif not c and cur_start >= 0:
				windows.append([cur_start, f - 1])
				cur_start = -1
			if (f > 5 + runup_f and p.is_on_floor() and op != "air_cast") or not p.alive:
				break
		if cur_start >= 0:
			windows.append([cur_start, max_f - 1])
		cond_minspeed = 0.0
		var cast_f := -1
		var width_ms := 0.0
		var note := ""
		if not windows.is_empty():
			if verify != null:
				# ---- replay every 2nd frame of every window; keep the frames that truly succeed
				var succ: Array = []
				for w in windows:
					var f := int(w[0])
					while f <= int(w[1]):
						_restore(snap)
						_resync()
						await _replay(op, f, hold, move)
						if await _outcome(verify, move):
							succ.append(f)
						f += 2
				if not succ.is_empty():
					var best_a := int(succ[0])
					var best_b := int(succ[0])
					var a := int(succ[0])
					for i in range(1, succ.size()):
						if int(succ[i]) - int(succ[i - 1]) > 2:
							a = int(succ[i])
						if int(succ[i]) - a > best_b - best_a:
							best_a = a
							best_b = int(succ[i])
					cast_f = (best_a + best_b) / 2
					width_ms = (best_b - best_a + 2) * 1000.0 / FPS
					note = " TRUE success window"
			else:
				var w: Array = windows[0]
				width_ms = (int(w[1]) - int(w[0]) + 1) * 1000.0 / FPS
				match pick:
					"middle": cast_f = (int(w[0]) + int(w[1])) / 2
					"late": cast_f = int(w[1])
					"highest": cast_f = best_y_f
					_: cast_f = int(w[0])
		_restore(snap)
		p.bot_input.move = Vector2.ZERO
		p.bot_input.jump = false
		if cast_f < 0:
			if attempt < tries - 1 and op != "air_cast":
				_resync()
				await _wait_frames(12)
				continue
			return "no %s window (valid windows %s; shadow kind=%s at %s)" % ["successful" if verify != null else "valid", str(windows), p.shadow.get("kind", "-"), p.shadow.get("arrival", p.shadow.get("point", "-"))]
		min_window = minf(min_window, width_ms)
		# ---- the real run
		_resync()
		await _replay(op, cast_f, hold, move)
		if Game.main._args.has("verbose"):
			log_line("      cast frame %d windows %s -> at %s vel %s" % [cast_f, str(windows), _v(p.global_position), _v(p.velocity)])
		p.bot_input.move = move if op != "jump_cast" else Vector2.ZERO
		var land: String = await _land() if not o.get("no_land", false) else "ok"
		p.bot_input.jump = false
		p.bot_input.move = Vector2.ZERO
		if not land.begins_with("ok"):
			return land
		return "ok%s %.0f ms%s -> %s" % [note if note != "" else " window", width_ms, "" if windows.size() < 2 else " (%d windows)" % windows.size(), land.trim_prefix("ok ")]
	return "unreachable"


## Refresh the body's floor/wall contact state after a teleport (rewind).
func _resync() -> void:
	var v := p.velocity
	p.velocity = Vector3.ZERO
	p.move_and_slide()
	p.velocity = v
	p.was_on_floor = p.is_on_floor()


func _replay(op: String, cast_f: int, hold: float, move: Vector2) -> void:
	for f in cast_f + 1:
		_drive(op, f, hold, move)
		if f == cast_f:
			p.bot_input.cast_pressed = true
		await _wait_frames(1)
		_clear_pulses()


func _outcome(verify, move: Vector2) -> bool:
	p.bot_input.jump = false
	p.bot_input.move = move
	for i in int(4.0 * FPS):
		await _wait_frames(1)
		if not p.alive:
			p.bot_input.move = Vector2.ZERO
			return false
		if p.is_on_floor() and p.velocity.y <= 0.01:
			p.bot_input.move = Vector2.ZERO
			if verify is bool:
				return true
			var r := PhysicsRayQueryParameters3D.create(p.global_position + Vector3.UP * 0.3, p.global_position + Vector3.DOWN * 0.6, LightSystem.BODY_MASK, [p.get_rid()])
			var hit := p.get_world_3d().direct_space_state.intersect_ray(r)
			return hit and hit.collider == verify
	p.bot_input.move = Vector2.ZERO
	return false


func _drive(op: String, f: int, hold: float, move: Vector2) -> void:
	if op == "air_cast":
		p.bot_input.move = move
		return
	var jf := f - runup_f
	if jf == 0:
		p.bot_input.jump_pressed = true
	p.bot_input.jump = jf >= 0 and jf < int(hold * FPS)
	p.bot_input.move = move if op == "run_jump_cast" else Vector2.ZERO


static func _v(v: Vector3) -> String:
	return "(%.1f, %.1f, %.1f)" % [v.x, v.y, v.z]
