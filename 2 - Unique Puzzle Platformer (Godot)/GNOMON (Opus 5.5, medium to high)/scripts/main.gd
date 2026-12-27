extends Node
## Top-level flow: title -> levels -> ending. Owns the HUD and the current level.

var hud: Hud
var level: LevelBase
var _transitioning := false
var _in_title := false
var _args := {}


func _ready() -> void:
	Game.main = self
	process_mode = Node.PROCESS_MODE_ALWAYS   # so Esc can also UNpause; levels are pausable
	hud = Hud.new()
	add_child(hud)
	hud.menu_action.connect(_on_menu)
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=")
		_args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	if _args.has("bot"):
		Game.bot_mode = true
		var bot: Node = load("res://scripts/qa/route_bot.gd").new()
		add_child(bot)
		return
	if _args.has("level"):
		start_level(int(_args["level"]))
	else:
		show_title()
	if _args.has("shot"):
		_debug_shots()
	if _args.has("probe"):
		_debug_probe()


## Debug: --probe=x,y,z teleports the player there and prints the light/shadow result.
func _debug_probe() -> void:
	await get_tree().create_timer(2.5).timeout
	var v: PackedStringArray = _args["probe"].split(",")
	Game.player.global_position = Vector3(float(v[0]), float(v[1]), float(v[2]))
	for i in 20:
		await get_tree().physics_frame
	var sh: Dictionary = Game.player.shadow
	var col = sh.get("collider")
	print("PROBE light=", Game.player.light.get("kind", "-"), " dir=", Game.player.light.get("dir", "-"),
		" kind=", sh.get("kind", "-"), " point=", sh.get("point", "-"), " arrival=", sh.get("arrival", "-"),
		" collider=", col.name if col else "-", " at ", (col as Node3D).global_position if col else "-")
	get_tree().quit()


## Debug: --shot=path.png [--delay=s] [--tp=x,y,z] [--yaw=deg] [--pitch=deg] [--dist=m] [--hold=action]
func _debug_shots() -> void:
	await get_tree().create_timer(float(_args.get("delay", "3.0"))).timeout
	if _args.has("tp") and Game.player:
		var v: PackedStringArray = _args["tp"].split(",")
		Game.player.global_position = Vector3(float(v[0]), float(v[1]), float(v[2]))
		Game.player.velocity = Vector3.ZERO
	if level and level.rig:
		if _args.has("yaw"):
			level.rig.yaw = deg_to_rad(float(_args["yaw"]))
		if _args.has("pitch"):
			level.rig.pitch = deg_to_rad(float(_args["pitch"]))
		if _args.has("dist"):
			level.rig.distance = float(_args["dist"])
		level.rig.snap()
	if _args.has("hold"):
		for a in _args["hold"].split("+"):
			Input.action_press(a)
	await get_tree().create_timer(float(_args.get("settle", "1.5"))).timeout
	var shots: PackedStringArray = _args["shot"].split(";")
	for i in shots.size():
		var img := get_viewport().get_texture().get_image()
		img.save_png(shots[i])
		print("SHOT ", shots[i])
		if i < shots.size() - 1:
			await get_tree().create_timer(float(_args.get("interval", "0.5"))).timeout
	get_tree().quit()


func _clear_level() -> void:
	if level and is_instance_valid(level):
		level.queue_free()
		await level.tree_exited
	level = null
	Game.level = null
	Game.player = null


func show_title() -> void:
	_in_title = true
	Game.run_active = false
	get_tree().paused = false
	Game.paused = false
	await _clear_level()
	level = load("res://scripts/levels/title.gd").new()
	level.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(level)
	Music.set_mode("title")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	hud.show_pause(false)
	hud.show_select(false)
	hud.show_title(true)
	hud.fade_to(0.0, 1.5)


func start_level(i: int) -> void:
	if _transitioning:
		return
	_transitioning = true
	_in_title = false
	hud.show_title(false)
	hud.show_select(false)
	hud.show_pause(false)
	get_tree().paused = false
	Game.paused = false
	await hud.fade_to(1.0, 0.5).finished
	await _clear_level()
	var L: Dictionary = Game.LEVELS[i]
	Game.level_index = i
	level = load(L.script).new()
	level.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(level)
	Game.on_level_started(i)
	Music.set_mode(level.music_mode)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	get_viewport().gui_release_focus()
	# playtest convenience: --cp=N starts at hour-stone N (used only under the latency exception)
	if _args.has("cp") and i == int(_args.get("level", "-1")):
		for c in get_tree().get_nodes_in_group("checkpoint"):
			if c.index == int(_args["cp"]):
				c.activate(false)
				level.player.respawn()
	hud.show_card(L.numeral, L.hour, L.place, L.motto)
	await hud.fade_to(0.0, 1.0).finished
	_transitioning = false


func on_goal_reached() -> void:
	if _transitioning or Game.bot_mode:
		return
	var p := Game.player as Player
	if p:
		p.frozen = true
	Sfx.play("goal", 0.0)
	Game.on_level_finished()
	var L: Dictionary = Game.LEVELS[Game.level_index]
	var mins := Game.minutes_in(Game.level_index)
	var txt: String = L.get("done", "The hour of %s is kept." % L.hour)
	txt += "\n%s  ·  %d falls" % [Game.fmt_time(Game.time_level), Game.deaths_level]
	if level.minute_count > 0:
		txt += "  ·  %d / %d stray minutes" % [mins, level.minute_count]
	hud.show_complete(txt, 2.6)
	await get_tree().create_timer(4.0).timeout
	# books play through on their own; the Day ends with the epilogue
	var book: int = L.get("book", 1)
	var nxt := Game.level_index + 1
	if nxt < Game.LEVELS.size() and Game.LEVELS[nxt].get("book", 1) == book:
		start_level(nxt)
	elif book == 1:
		play_ending()
	else:
		show_title()


func play_ending() -> void:
	_transitioning = true
	await hud.fade_to(1.0, 1.2).finished
	await _clear_level()
	level = load("res://scripts/levels/ending.gd").new()
	level.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(level)
	Music.set_mode("ending")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	await hud.fade_to(0.0, 2.0).finished
	_transitioning = false


func _input(event: InputEvent) -> void:
	# read pause here (not unhandled) so a focused menu button can never swallow it
	if event.is_action_pressed("pause") and not _in_title and not _transitioning and level and level.has_player:
		_set_paused(not get_tree().paused)
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and not get_tree().paused and not _in_title and level and level.has_player:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _set_paused(on: bool) -> void:
	get_tree().paused = on
	Game.paused = on
	hud.show_pause(on)
	hud.show_select(false)
	if not on:
		get_viewport().gui_release_focus()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if on else Input.MOUSE_MODE_CAPTURED


func _on_menu(action: String, arg: int) -> void:
	match action:
		"resume":
			_set_paused(false)
		"respawn":
			_set_paused(false)
			if Game.player:
				Game.player.die()
		"restart":
			_set_paused(false)
			start_level(Game.level_index)
		"select":
			hud.show_pause(false)
			hud.show_title(false)
			hud.show_select(true)
		"back":
			hud.show_select(false)
			if _in_title:
				hud.show_title(true)
			else:
				hud.show_pause(true)
		"level":
			start_level(arg)
		"begin":
			start_level(0)
		"title":
			show_title()
		"quit":
			get_tree().quit()
