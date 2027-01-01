extends Node3D
var lvl: Level
var pl: Player
var skin: Comma
var cam: Cam
var hud: Hud
var mode := "boot"
var jq := false
var kq := false
var mouse := Vector2.ZERO
var args := {}
var hits := 0
var hitstop := 0.0
var t0 := 0.0
var d0 := 0
var auto: Array = []       ## scripted input for screenshots: [t0,t1,action]
var clock := 0.0
var log_t := 0.0
var throws := 0              ## good throws so far: the hints stop once the player has it
var tip_t := 0.0; var tip_s := ""
var keep_name := "left mouse"   ## whichever button this player keeps with

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for s in OS.get_cmdline_user_args():
		var kv := s.split("="); args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	randomize()
	Look.use("day")
	hud = Hud.new(); add_child(hud); hud.act.connect(_act)
	_cfg()
	if args.has("level"): start_level(int(args.level), int(args.get("cp", "0")), true)
	else: go_title()

func _cfg() -> void:
	if DisplayServer.get_name() == "headless": return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if Game.cfg.full and not args.has("win") else DisplayServer.WINDOW_MODE_WINDOWED)

func _unload() -> void:
	if lvl: lvl.queue_free(); lvl = null
	pl = null; skin = null; cam = null
	Sfx.riding(false)

func _load(i: int) -> void:
	_unload()
	lvl = load("res://src/levels/%s.gd" % ("title" if i == 0 else "l%d" % i)).new()
	lvl.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(lvl); lvl.start(i)
	pl = Player.new(); pl.level = lvl; lvl.add_child(pl)
	skin = Comma.new(); lvl.add_child(skin); skin.setup(pl)
	cam = Cam.new(); lvl.add_child(cam); cam.setup(pl); cam.make_current()
	hud.refresh_font()
	pl.died.connect(_died)
	pl.jumped.connect(func(): Sfx.play("jump", null, -6))
	pl.landed.connect(func(s): Sfx.play("land", null, clampf(-22 + s, -16, -3)))
	pl.kept.connect(func(): Sfx.play("keep", null, -3); hitstop = .055; cam.shake = .5)
	pl.grabbed.connect(func(): Sfx.play("grab", null, -4))
	pl.let_go.connect(_let_go)
	pl.let_go.connect(func(j): if j: Sfx.play("letgo", null, -3, clampf(.8 + pl.vel.y * .018, .8, 1.5)); cam.shake = .25)
	lvl.checkpoint.connect(_check); lvl.finished.connect(_done); lvl.word_got.connect(_word)

func go_title() -> void:
	mode = "title"; get_tree().paused = false
	_load(0)
	pl.place(lvl.spawn_pos(0)); pl.frozen = true; skin.yaw = .5
	hud.stats(0, 0, 0, false); hud.cap_text = ""; hud.cap.text = ""; hud.hide_card(.1)
	hud.hint("", Vector2.ZERO); hud.title_menu(); _mouse(Input.MOUSE_MODE_VISIBLE)
	Sfx.song("m0"); hud.fade_to(0, 1.0)

func start_level(i: int, cp := 0, quick := false, had_t := 0.0, had_d := 0) -> void:
	mode = "card"; hud.clear_menu(); get_tree().paused = false; _mouse(Input.MOUSE_MODE_CAPTURED)
	if not quick: await hud.fade_to(1, .5)
	_load(i)
	hud.stats(Game.crossings, _words(i), lvl.words.size())
	for k in lvl.words.size():
		if Game.words.has("%d:%d" % [i, k]): lvl.words[k].got = true; lvl.words[k].node.visible = false
	Sfx.song("m%d" % i, "rain" if i == 5 else ("wind" if i == 3 else ""))
	lvl.cur_cp = clampi(cp, 0, lvl.cps.size() - 1)
	for k in lvl.cur_cp + 1: _raise(k)
	pl.place(lvl.spawn_pos(lvl.cur_cp)); cam.snap(lvl.cps[lvl.cur_cp].yaw); skin.yaw = lvl.cps[lvl.cur_cp].yaw + PI
	t0 = had_t; d0 = Game.crossings - had_d
	_mark()
	Game.unlocked = maxi(Game.unlocked, i)
	if not args.has("level"): Game.save_all()
	if not quick:
		hud.show_card("DRAFT %s" % ["", "ONE", "TWO", "THREE", "FOUR", "FIVE", ""][i] if i < 6 else "", lvl.title, "")
		await get_tree().create_timer(1.7).timeout
		hud.hide_card(); 
	hud.fade_to(0, .7 if not quick else .05)
	mode = "play"
	hud.say(lvl.cps[lvl.cur_cp].text)

## Where "Go on" picks up, with this level's own clock and crossings-out.
func _mark() -> void:
	if not lvl or lvl.idx < 1 or mode in ["title", "done"]: return
	Game.resume = {"level": lvl.idx, "cp": lvl.cur_cp, "t": t0, "d": Game.crossings - d0}

func _words(i: int) -> int:
	var n := 0
	for k in 3: if Game.words.has("%d:%d" % [i, k]): n += 1
	return n

func _raise(k: int) -> void:
	var f = lvl.cps[k].node
	if f: f.get_node("F").set_meta("on", true)

func _check(i: int) -> void:
	_raise(i); Sfx.play("checkpoint", null, -5); hud.say(lvl.cps[i].text)
	skin.puff(10, Look.c("accent"))
	_mark()
	if not args.has("level"): Game.save_all()

func _word(i: int) -> void:
	Sfx.play("word", null, -3); lvl.words[i].node.visible = false; skin.puff(16, Look.cross_col)
	Game.words["%d:%d" % [lvl.idx, i]] = lvl.words[i].text
	hud.pop("“%s”" % lvl.words[i].text); hud.stats(Game.crossings, _words(lvl.idx), lvl.words.size())
	if not args.has("level"): Game.save_all()

func _died() -> void:
	Game.crossings += 1; Game.add_arc(pl.tp)
	Sfx.play("die", null, -5); cam.shake = .9; Sfx.riding(false)
	hud.stats(Game.crossings, _words(lvl.idx), lvl.words.size())

func _respawn() -> void:
	lvl.reset_timed()
	if lvl.has_method("on_respawn"): lvl.on_respawn()
	pl.place(lvl.spawn_pos(lvl.cur_cp)); skin.revive(); cam.snap(lvl.cps[lvl.cur_cp].yaw)

func _done() -> void:
	mode = "done"; pl.frozen = true; pl.vel = Vector3.ZERO
	Sfx.play("checkpoint"); Sfx.riding(false)
	var i := lvl.idx
	var b: Dictionary = Game.best.get(str(i), {"t": 1e9, "d": 9999})
	Game.best[str(i)] = {"t": minf(b.t, t0), "d": mini(int(b.d), Game.crossings - d0)}
	Game.unlocked = maxi(Game.unlocked, i + 1)
	if i >= 6: _credits(); return
	Game.resume = {"level": i + 1, "cp": 0}
	if not args.has("level"): Game.save_all()
	await get_tree().create_timer(.5).timeout
	await hud.fade_to(1, .7)
	var m := int(t0) / 60; var s := int(t0) % 60
	hud.show_card("", lvl.title, "Not sent.\n\n%d:%02d     %d crossed out     %d of 3 unsaid" % [m, s, Game.crossings - d0, _words(i)], true)
	await get_tree().create_timer(3.6).timeout
	Sfx.play("crumple"); hud.hide_card(.5)
	await get_tree().create_timer(.9).timeout
	start_level(i + 1)

func _credits() -> void:
	Game.save_all()
	await get_tree().create_timer(1.0).timeout
	await hud.fade_to(1, 2.0)
	hud.show_card("", "Sent.", "%d crossings-out, all of them load-bearing.\n%d:%02d of trying.\n\nthank you for playing" % [Game.crossings, int(Game.time) / 60, int(Game.time) % 60])
	await get_tree().create_timer(9.0).timeout
	hud.hide_card(1.0); Game.resume = {"level": 0, "cp": 0}
	if not args.has("level"): Game.save_all()
	await get_tree().create_timer(1.0).timeout
	go_title()

func _act(w: String, a: int) -> void:
	match w:
		"new": Game.new_game(); start_level(1)
		"continue": start_level(int(Game.resume.level), int(Game.resume.cp), false, float(Game.resume.get("t", 0.0)), int(Game.resume.get("d", 0)))
		"level": start_level(a)
		"resume": _pause(false)
		"retry": _pause(false); if not pl.dead: pl.kill()
		"restart": start_level(lvl.idx)
		"title": _mark(); Game.save_all(); await hud.fade_to(1, .4); go_title()
		"cfg": _cfg()
		"quit": _mark(); Game.save_all(); get_tree().quit()

## Screenshot runs never touch the real pointer.
func _mouse(m: Input.MouseMode) -> void:
	if not args.has("shot"): Input.mouse_mode = m

func _pause(on: bool) -> void:
	get_tree().paused = on; mode = "pause" if on else "play"
	_mouse(Input.MOUSE_MODE_VISIBLE if on else Input.MOUSE_MODE_CAPTURED)
	jq = false; kq = false
	if on: hud.pause_menu(); Sfx.riding(false)
	else: hud.clear_menu()

func _input(e: InputEvent) -> void:
	if e.is_action_pressed("keep") and not e.is_echo():
		keep_name = "left mouse" if e is InputEventMouseButton else ("E" if e is InputEventKey and e.physical_keycode == KEY_E else ("Shift" if e is InputEventKey else "X"))
	elif e is InputEventJoypadButton: keep_name = "X"
	if e is InputEventKey and e.pressed and e.keycode == KEY_F11: Game.cfg.full = not Game.cfg.full; _cfg()
	if mode == "play":
		if e is InputEventMouseMotion and cam and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			var k: float = .0024 * float(Game.cfg.sens)
			cam.look(Vector2(e.relative.x, e.relative.y * (-1.0 if Game.cfg.invert else 1.0)) * k)
		if e.is_action_pressed("jump") and not e.is_echo(): jq = true
		if e.is_action_pressed("keep") and not e.is_echo(): kq = true
		if e.is_action_pressed("retry") and not e.is_echo() and not pl.dead: pl.kill()
		if e.is_action_pressed("pause"): _pause(true); get_viewport().set_input_as_handled()
	elif mode == "pause" and e.is_action_pressed("pause"): _pause(false); get_viewport().set_input_as_handled()

func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_CLOSE_REQUEST and not args.has("level"): _mark(); Game.save_all()
	if w == NOTIFICATION_APPLICATION_FOCUS_OUT and mode == "play" and not args.has("shot"): _pause(true)

func _physics_process(dt: float) -> void:
	if not lvl or get_tree().paused: return
	lvl.tick(dt)
	if mode == "title": return
	if mode == "play":
		var v := Input.get_vector("left", "right", "fwd", "back", .2)
		var k := Input.is_action_pressed("keep") or kq; var j := Input.is_action_pressed("jump") or jq
		for a in auto:
			if clock >= a[0] and clock < a[1]:
				match a[2]:
					"w": v.y = -1
					"s": v.y = 1
					"a": v.x = -1
					"d": v.x = 1
					"j": j = true
					"k": k = true
		clock += dt
		pl.i_move = Vector3(v.x, 0, v.y).rotated(Vector3.UP, cam.yaw)
		if lvl.idx == 6: pl.i_move *= .5   # no hurry
		pl.i_jump = j; pl.i_keep = k; jq = false; kq = false
		pl.endless = Game.cfg.endless
		if pl.endless: pl.ink = 1
		t0 += dt; Game.time += dt
		if pl.dead and pl.dead_t > .42: _respawn()
	pl.step(dt)
	if mode == "play": Sfx.riding(pl.line != null, pl.vel.length())
	log_t += dt
	if args.has("log") and log_t > .1:
		log_t = 0.0
		var f := FileAccess.open("user://play.log", FileAccess.READ_WRITE if FileAccess.file_exists("user://play.log") else FileAccess.WRITE)
		f.seek_end(); f.store_line("%.1f T%.2f d%d y%.0f L%d cp%d %s v%s g%s ink%d %s" % [t0, lvl.t, Game.crossings, rad_to_deg(cam.yaw), lvl.idx, lvl.cur_cp, "%.1f,%.1f,%.1f" % [pl.global_position.x, pl.global_position.y, pl.global_position.z], "%.0f,%.0f,%.0f" % [pl.vel.x, pl.vel.y, pl.vel.z], pl.ground.id if pl.grounded and pl.ground else "-", pl.ink, "RIDE" if pl.line else ("DEAD" if pl.dead else "")])

func _process(dt: float) -> void:
	hitstop = maxf(0, hitstop - dt / maxf(Engine.time_scale, .01))
	Engine.time_scale = (.12 if hitstop > 0 else 1.0) * float(Game.cfg.speed)
	if pl and lvl:
		for l in pl.all_lines(): l.glow = lerpf(l.glow, 1.0 if l == pl.near_line and not pl.line else 0.0, .25)
		if is_instance_valid(Look.sea): Look.sea.material_override.set_shader_parameter("pl", pl.global_position)
	if mode == "title" and cam: _title_cam(dt)
	if pl and cam and mode != "title": _tips(dt)
	if args.has("shot"): _shots(dt)

func _title_cam(dt: float) -> void:
	hits += 1
	var a := .16 + sin(hits * .0025) * .1
	cam.focus = Vector3(0, 0, 0); cam.set_process(false)
	cam.global_position = Vector3(-4.5 + a * 6, 10.5, 15.5); cam.look_at(Vector3(-3.2, .6, 0)); cam.fov = 46

# --- screenshot helper:  -- level=1 cp=2 shot=path t=2.0,3.5 in=0-1:w,0.4-0.8:j view=yaw,pitch,dist
var _st := 0.0; var _si := 0
## Say why a throw was weak, until the player clearly has it.
func _let_go(_thrown: bool) -> void:
	if pl.last_q < 0.0: return
	if pl.last_q > 1.5: tip_s = "held on past the top"; tip_t = 1.6
	elif pl.last_q < .7: tip_s = "too soon! hold again"; tip_t = 1.4
	else:
		throws += 1
		if throws <= 3: tip_s = "yes!"; tip_t = .7
	pl.last_q = -1.0

func _tips(dt: float) -> void:
	tip_t -= dt
	skin.teach = throws < 5
	var s := ""; var hot := false
	if pl.line and pl.no_fall: tip_s = "fall first, then hold"; tip_t = 1.4
	if mode == "play" and lvl.idx >= 1 and skin.teach and not pl.dead:
		if pl.line and pl.top_s >= 0.0:
			hot = pl.climbed() > .8 and pl.lift > 0.0
			s = "let go!" if hot else ("hold" if pl.lift > 0.0 else "")
		elif tip_t > 0.0: s = tip_s
		elif (lvl.idx > 1 or lvl.cur_cp >= 1) and not pl.grounded and pl.ink > 0 and pl.vel.y < -6.0 and pl.dep < pl.tp.size() and pl.tp[pl.dep].y - pl.global_position.y > 2.5:
			s = "hold " + keep_name
	hud.hint(s, cam.unproject_position(pl.global_position + Vector3.UP * .8) if s != "" else Vector2.ZERO, hot)

func _shots(dt: float) -> void:
	if auto.is_empty() and args.has("in"):
		for s in args["in"].split(","):
			var q: PackedStringArray = s.split(":"); var r := q[0].split("-"); auto.append([float(r[0]), float(r[1]), q[1]])
	if args.has("view") and cam:
		var v: PackedStringArray = args.view.split(","); cam.yaw = deg_to_rad(float(v[0])); cam.pitch = deg_to_rad(float(v[1])); cam.dist = float(v[2]); cam.cur_d = cam.dist
	_st += dt
	var ts: PackedStringArray = args.get("t", "2").split(",")
	if _st > float(ts[_si]):
		get_viewport().get_texture().get_image().save_png("%s_%d.png" % [args.shot, _si]); _si += 1
		if _si >= ts.size(): get_tree().quit()
