extends Node3D

const SAVE_PATH := "user://puzzle_notebook_v2.json"
var mode := "menu"
var room := 0
var stage := 0
var spec: Dictionary
var world: PuzzleWorld
var player: Surveyor
var camera: Camera3D
var environment: Environment
var hud: GapHUD
var sound: GapSound
var ribbon: InkRibbon
var preview: InkRibbon
var points: Array[Vector3] = []
var plan: Array[Vector3] = []
var published_path: Array[Vector3] = []
var repair_path: Array[Vector3] = []
var drawing := false
var published := false
var published_stage := 0
var ink_used := 0.0
var preview_dirty := false
var preview_clock := 0.0
var yaw := 0.0
var pitch := 0.65
var overview := false
var side_view := false
var camera_snap := true
var checkpoint := Vector3.ZERO
var toast_message := ""
var toast_timer := 0.0
var hint_level := 0
var hint_visible := false
var seconds := 0.0
var solved_rooms: Array[int] = []
var falls := 0
var attempts := 0
var b_reached := false
var ball_state := "ready"
var ball_distance := 0.0
var light_state: Array[bool] = [false, false, true]
var settle_timer := 0.0
var balance_angle := 0.0
var print_points: Array[Vector3] = []
var print_cursor := 0
var printing := false
var print_auto := false
var print_failure := ""
var print_wait := 0.0
var print_clock := 0.0
var released: Array[bool] = [false, false]
var caught: Array[bool] = [false, false]
var event_log: Array[String] = []
var notebook: Dictionary = {}
var qa_mode := false
var save_disabled := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	qa_mode = "--qa" in OS.get_cmdline_user_args()
	save_disabled = qa_mode
	setup_input()
	environment = Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("d1e1de")
	environment.ambient_light_energy = 0.40
	environment.tonemap_mode = Environment.TONE_MAPPER_ACES
	environment.tonemap_exposure = 0.85
	environment.tonemap_white = 6.0
	environment.fog_enabled = true
	environment.fog_density = 0.003
	var env := WorldEnvironment.new()
	env.environment = environment
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -32, 0)
	sun.light_color = Color("ffe4be")
	sun.light_energy = 1.0
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 100
	add_child(sun)
	sound = GapSound.new()
	add_child(sound)
	player = Surveyor.new()
	player.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(player)
	player.jumped.connect(func(): sound.play("jump"))
	player.landed.connect(func(_strength): sound.play("land"))
	camera = Camera3D.new()
	camera.fov = 58
	camera.far = 300
	add_child(camera)
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = GapHUD.new()
	hud.game = self
	layer.add_child(hud)
	read_save()
	load_room(0)
	set_mode("menu")
	if qa_mode:
		var suite: Node = load("res://tests/game_qa.gd").new()
		suite.game = self
		add_child(suite)

func setup_input() -> void:
	var bindings := {"forward": [KEY_W, KEY_UP], "back": [KEY_S, KEY_DOWN], "left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "jump": [KEY_SPACE], "careful": [KEY_SHIFT]}
	for action in bindings:
		if not InputMap.has_action(action): InputMap.add_action(action)
		for key in bindings[action]:
			var event := InputEventKey.new()
			event.physical_keycode = key
			InputMap.action_add_event(action, event)
			var logical := InputEventKey.new()
			logical.keycode = key
			InputMap.action_add_event(action, logical)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		yaw -= event.relative.x * 0.006
		pitch = clampf(pitch + event.relative.y * 0.004, 0.15, 1.25)
	if not event is InputEventKey: return
	var key: int = event.keycode if event.keycode else event.physical_keycode
	if key == KEY_SPACE and not event.pressed:
		player.release_jump()
		return
	if not event.pressed or event.echo: return
	if key == KEY_ENTER:
		if mode == "menu": begin()
		elif mode == "letter": set_mode("play")
		elif mode == "solved": open_room((room + 1) % 5)
		return
	if key == KEY_ESCAPE:
		if mode == "play": save_game(); set_mode("pause")
		elif mode == "pause": set_mode("play")
		elif mode == "letter": set_mode("play")
		return
	if mode != "play": return
	if player.toggle_movement:
		var direction := Vector2.ZERO
		if key in [KEY_W, KEY_UP]: direction = Vector2(0, -1)
		if key in [KEY_S, KEY_DOWN]: direction = Vector2(0, 1)
		if key in [KEY_A, KEY_LEFT]: direction = Vector2(-1, 0)
		if key in [KEY_D, KEY_RIGHT]: direction = Vector2(1, 0)
		if direction != Vector2.ZERO:
			player.toggled_direction = Vector2.ZERO if player.toggled_direction == direction else direction
	match key:
		KEY_SPACE: player.request_jump(false)
		KEY_J: player.request_jump(true)
		KEY_E:
			if drawing: publish()
			elif room == 4 and not repair_path.is_empty(): start_model_record()
			else:
				if room == 1 and b_reached: stage = 1
				start_drawing()
		KEY_BACKSPACE:
			if room == 4: stage = 0
			start_drawing()
		KEY_R:
			if drawing: start_model_record() if room == 4 and stage == 1 else start_drawing()
			elif room == 3 and published: rewind_printer()
			else: retry()
		KEY_F: interact()
		KEY_G:
			if room == 3 and published:
				if not printing: rewind_printer()
				print_auto = not print_auto
		KEY_H: hint()
		KEY_N: restart_room()
		KEY_TAB: overview = not overview
		KEY_V: yaw = 0; pitch = 0.65; overview = false; side_view = false
		KEY_Q: yaw += PI / 4
		KEY_C: yaw -= PI / 4

func load_room(index: int) -> void:
	clear_preview()
	remove_ink()
	if is_instance_valid(world): remove_child(world); world.queue_free()
	room = clampi(index, 0, 4)
	stage = 0
	spec = PuzzleSpec.spec(room)
	world = PuzzleWorld.new()
	world.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(world)
	world.build(room)
	points.clear(); plan.clear(); published_path.clear(); repair_path.clear()
	drawing = false; published = false; published_stage = 0
	ink_used = 0; b_reached = false; ball_state = "ready"; ball_distance = 0
	light_state = [false, false, true]
	settle_timer = 0; balance_angle = 0
	printing = false; print_auto = false; print_failure = ""; print_cursor = 0; print_wait = 0
	released = [false, false]; caught = [false, false]; event_log.clear()
	hint_visible = false; hint_level = 0; side_view = false; overview = false
	checkpoint = PuzzleSpec.BOARD + Vector3(0, 0.15, 3)
	player.drafting = false
	player.clamp_draft = true
	player.draft_bounds = Rect2(-35.5, 2.04, 15, 18.96)
	player.reset_at(checkpoint)
	yaw = 0; pitch = 0.65; camera_snap = true
	environment.background_color = PuzzleSpec.COLORS[room].darkened(0.08)
	environment.fog_light_color = environment.background_color
	sound.district_music(room)

func open_room(index: int) -> void:
	load_room(index)
	set_mode("letter")
	save_game()

func begin() -> void:
	if notebook.is_empty(): open_room(0)
	else: restore_notebook(notebook.duplicate(true)); set_mode("play")

func set_mode(value: String) -> void:
	mode = value
	get_tree().paused = mode != "play"
	player.enabled = mode == "play" and not printing and settle_timer <= 0
	player.toggled_direction = Vector2.ZERO
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	hud.rebuild_buttons()

func _physics_process(delta: float) -> void:
	if mode != "play": return
	seconds += delta
	player.camera_yaw = 0 if drawing or overview else yaw
	if settle_timer > 0:
		settle_timer = maxf(0, settle_timer - delta)
		if is_instance_valid(ribbon): ribbon.rotation.x = lerpf(0, balance_angle, smoothstep(0, 1, 1 - settle_timer / 1.3))
		world.pointer.rotation.x = ribbon.rotation.x
		if settle_timer == 0: player.enabled = true; save_game()
	if drawing and player.is_on_floor(): record_point()
	if player.position.y < -8: falls += 1; retry()
	if room == 1:
		update_courier(delta)
		if published and published_stage == 0 and not drawing and not b_reached and player.is_on_floor() and player.position.distance_to(Vector3(14, 0, -21.5)) < 3:
			b_reached = true
			checkpoint = Vector3(14, 0.15, -22)
			toast("Balcony B reached. E drafts its onward route. Your first bridge remains until you publish.")
			save_game()
	if room == 3: update_printer(delta)
	var open := objective_met()
	world.set_gate(open)
	if open and player.is_on_floor() and player.position.distance_to(world.gate.position) < 1.25: finish_room()

func _process(delta: float) -> void:
	toast_timer = maxf(0, toast_timer - delta)
	preview_clock -= delta
	if drawing and preview_dirty and preview_clock <= 0: refresh_preview(); preview_clock = 0.13
	update_camera(delta)
	if is_instance_valid(hud): hud.queue_redraw()

func start_drawing() -> void:
	printing = false; print_auto = false; settle_timer = 0
	drawing = true; points = [Vector3.ZERO]; ink_used = 0
	player.drafting = true; player.clamp_draft = true; player.enabled = true
	player.reset_at(PuzzleSpec.BOARD + Vector3(0, 0.10, 0))
	world.board_end.position = PuzzleSpec.BOARD + PuzzleSpec.unproject(PuzzleSpec.endpoint(room, stage), room, stage) + Vector3(0, 0.1, 0)
	yaw = 0; overview = false; side_view = false
	refresh_preview()
	sound.play("record")
	toast("Walk from mint to gold. E publishes; R restarts this drawing. TAB inspects the world.")

func start_model_record() -> void:
	if repair_path.is_empty(): toast("Publish a repair for the model first."); return
	if published_stage == 1:
		install_ink(repair_path)
		published_path = repair_path.duplicate()
		published_stage = 0
	stage = 1; drawing = true; points = [Vector3.ZERO]; ink_used = 0
	player.drafting = true; player.clamp_draft = false; player.enabled = true
	player.reset_at(Vector3(0, 0.12, 0))
	yaw = 0; overview = false; side_view = false
	refresh_preview()
	toast("Recording the model. Walk the complete climb and descent. Publish on the far permanent landing.")

func record_point() -> void:
	# Record the walked surface, not capsule clearance or recovery jitter.
	var foot := player.position
	var ray := PhysicsRayQueryParameters3D.create(foot+Vector3(0,0.16,0),foot-Vector3(0,0.45,0),1)
	var floor_hit := get_world_3d().direct_space_state.intersect_ray(ray)
	if not floor_hit.is_empty(): foot.y = floor_hit.position.y
	var p := foot if room == 4 and stage == 1 else foot - PuzzleSpec.BOARD
	if absf(p.y) < 0.005: p.y = 0
	if room != 2 and not (room == 4 and stage == 1): p.y = 0
	if Vector2(points[-1].x-p.x,points[-1].z-p.z).length() < 0.10: return
	var length := PuzzleSpec.project(points[-1], room, stage).distance_to(PuzzleSpec.project(p, room, stage))
	if ink_used + length > PuzzleSpec.limit(room, stage):
		player.reset_at(points[-1] + (Vector3.ZERO if room == 4 and stage == 1 else PuzzleSpec.BOARD) + Vector3(0, 0.04, 0))
		toast("Ink budget reached. R restarts the drawing; retracing still uses the printer's time.")
		return
	points.append(p); ink_used += length; preview_dirty = true

func projected_route() -> Array[Vector3]:
	var route: Array[Vector3] = []
	for p in points: route.append(PuzzleSpec.project(p, room, stage))
	return route

func candidate() -> Array[Vector3]:
	var route := projected_route()
	return PuzzleRules.settled(route) if room == 0 else route

func refresh_preview() -> void:
	clear_preview()
	preview = InkRibbon.new()
	add_child(preview)
	preview.build(candidate(), false)
	preview_dirty = false

func clear_preview() -> void:
	if is_instance_valid(preview): preview.retire()
	preview = null

func remove_ink() -> void:
	if is_instance_valid(ribbon): ribbon.retire()
	ribbon = null

func install_ink(route: Array[Vector3]) -> void:
	remove_ink()
	ribbon = InkRibbon.new()
	add_child(ribbon)
	ribbon.build(route)

func publish() -> bool:
	if not drawing or points.size() < 2: return false
	var raw := projected_route()
	var end := PuzzleSpec.endpoint(room, stage)
	if raw[-1].distance_to(end) > 1.15: toast("Finish at the gold endpoint before publishing."); return false
	if PuzzleRules.length_of(raw) + raw[-1].distance_to(end) > PuzzleSpec.limit(room, stage) + 0.10: toast("The final join exceeds the ink budget."); return false
	if raw[-1].distance_to(end) > 0.01: raw.append(end)
	for i in range(1, raw.size()):
		var d := raw[i] - raw[i-1]
		if absf(d.y) > Vector2(d.x, d.z).length() * 1.15 + 0.10: toast("That recording contains an unwalkable drop. Follow the ramps."); return false
	var route := PuzzleRules.settled(raw) if room == 0 else raw
	if not (room == 4 and stage == 0) and PuzzleRules.blocked(route, PuzzleSpec.walls(room), true):
		toast("The preview meets solid architecture or lacks headroom. Adjust the route before publishing.")
		return false
	if room == 1 and stage == 1 and not b_reached: toast("Reach balcony B on your first bridge to use its printer."); return false
	attempts += 1
	drawing = false; player.drafting = false; clear_preview()
	plan = raw; published = true; published_stage = stage; published_path = route
	if room == 0:
		install_ink(raw)
		balance_angle = PuzzleRules.angle_for(raw)
		settle_timer = 1.3; player.enabled = false
	elif room == 3: rewind_printer()
	else: install_ink(route)
	if room == 1 and ball_state == "held":
		world.ball.freeze = false; world.ball.sleeping = false
		world.ball.linear_velocity = Vector3.ZERO
		ball_state = "falling"
	if room == 2: update_lights()
	if room == 4 and stage == 0: repair_path = route.duplicate()
	checkpoint = (Vector3.ZERO if room == 4 and stage == 0 else PuzzleSpec.origin(room, stage)) + Vector3(0, 0.15, 0.3)
	player.reset_at(checkpoint)
	overview = false
	sound.play("publish")
	toast("Published. F operates this room. BACKSPACE starts a replacement; R retries without losing your work.")
	save_game()
	return true

func interact() -> void:
	if drawing:
		if room == 2: side_view = not side_view; overview = false
		return
	match room:
		0: overview = not overview
		1:
			if published and published_stage == 1 and ball_state != "plate":
				stage = 0; world.ball.freeze = true; world.ball.position = Vector3(0,2.6,0); ball_state = "ready"
				start_drawing(); toast("Courier recalled to A. Redraw its delivery route; balcony B stays available."); return
			if not published or published_stage != 0: toast("Publish the delivery route before releasing its courier."); return
			world.ball.freeze = true; world.ball.position = Vector3(0, 2.6, 0)
			world.ball.linear_velocity = Vector3.ZERO
			ball_distance = 0; ball_state = "rolling"
			toast("Courier released. F recalls it for another attempt.")
		2: side_view = not side_view
		3:
			if not published: toast("Publish a drawing before operating the printer."); return
			if not printing: rewind_printer()
			print_auto = false
			advance_print(4)
		4: start_model_record()

func update_courier(delta: float) -> void:
	if ball_state == "rolling" and published_path.size() >= 2:
		ball_distance += delta * 3.3
		var distance := ball_distance
		for i in range(1, published_path.size()):
			var a := published_path[i-1]
			var b := published_path[i]
			var length := a.distance_to(b)
			if distance <= length:
				world.ball.position = a.lerp(b, distance / maxf(length, 0.001)) + Vector3(0, 0.43, 0)
				if Vector2(world.ball.position.x-8, world.ball.position.z+16).length() < 0.75 and PuzzleRules.supports(published_path, Vector3(8, 0, -16)):
					ball_state = "held"; world.ball.position = Vector3(8, 0.43, -16)
					toast("Courier held above the lock by your ink. Reach B to replace that drawing."); save_game()
				return
			distance -= length
		ball_state = "missed"; world.ball.freeze = false
		world.ball.linear_velocity = Vector3(0, 0, -1)
		toast("The route missed the alcove. F recalls the courier; BACKSPACE redraws.")
	elif ball_state == "falling":
		var p := world.ball.position
		if p.y > -4.1 and p.y < -3.2 and Vector2(p.x-8, p.z+16).length() < 1:
			ball_state = "plate"; sound.play("seal"); toast("Removing the floor delivered the courier. The exit is open."); save_game()
		elif p.y < -8: ball_state = "missed"

func update_lights() -> void:
	light_state = PuzzleRules.light_state(published_path)
	for i in 3:
		world.receivers[i].material_override = world.mint if light_state[i] else world.coral

func rewind_printer() -> void:
	if plan.size() < 2: return
	clear_preview(); remove_ink()
	print_points = PuzzleRules.sampled(plan, 0.32)
	print_cursor = 1; printing = true; print_auto = false; print_wait = 0; print_clock = 0
	print_failure = ""; released = [false, false]; caught = [false, false]
	event_log = ["Printer rewound. F steps; G runs or pauses."]
	published_path = [print_points[0]]
	for i in 2:
		world.weights[i].freeze = true
		world.weights[i].position = world.balls_origin[i]
		world.weights[i].linear_velocity = Vector3.ZERO
	world.set_door(false)
	player.enabled = false
	preview = InkRibbon.new(); add_child(preview); preview.build(plan, false)
	toast("Printer ready. F advances one step. G runs / pauses. R rewinds the same plan.")

func advance_print(count: int) -> void:
	if not printing or print_wait > 0: return
	for step in count:
		if print_cursor >= print_points.size():
			printing = false; print_auto = false; player.enabled = true; clear_preview()
			event_log.append("Construction complete. Both weights must be supported.")
			save_game(); return
		var head := print_points[print_cursor]
		if not caught[0] and absf(head.z + 14) < 0.75 and absf(head.x - 6) < 2.5:
			fail_print("The printer reached the closed shutter before A's weight was caught."); return
		print_cursor += 1
		published_path.assign(print_points.slice(0, print_cursor))
		install_ink(published_path)
		for i in 2:
			var trigger := Vector3(0, 0, -8 if i == 0 else -21)
			if not released[i] and head.distance_to(trigger) < 0.85:
				released[i] = true; world.weights[i].freeze = false; world.weights[i].sleeping = false
				print_wait = 1.0
				event_log.append("%s released. The printer waits for its landing." % ("A" if i == 0 else "B"))
				return

func update_printer(delta: float) -> void:
	if not published or not printing: return
	print_wait = maxf(0, print_wait - delta)
	for i in 2:
		if not released[i] or caught[i]: continue
		var ball := world.weights[i]
		if ball.position.y > 0.2 and ball.position.y < 0.8 and absf(ball.linear_velocity.y) < 1:
			caught[i] = true
			event_log.append("%s caught. %s" % ["A" if i == 0 else "B", "The shutter is open." if i == 0 else "The exit is unlocked."])
			if i == 0: world.set_door(true)
			sound.play("seal")
		elif ball.position.y < -2.5:
			fail_print("%s fell: its catcher did not exist when the weight arrived." % ("A" if i == 0 else "B")); return
	if print_auto and print_wait <= 0:
		print_clock -= delta
		if print_clock <= 0: advance_print(2); print_clock = 0.085

func fail_print(reason: String) -> void:
	printing = false; print_auto = false; print_failure = reason; player.enabled = true
	event_log.append(reason); toast(reason + " R rewinds; BACKSPACE changes the drawing.")
	sound.play("error")

func objective_met() -> bool:
	if not published or drawing: return false
	match room:
		0: return balance_angle > 0.2 and settle_timer <= 0
		1: return ball_state == "plate" and published_stage == 1
		2: return light_state[0] and light_state[1] and light_state[2]
		3: return caught[0] and caught[1] and not printing and print_failure.is_empty()
		4: return published_stage == 1
	return false

func retry() -> void:
	if drawing:
		if room == 4 and stage == 1: start_model_record()
		else: start_drawing()
	else: player.reset_at(checkpoint)
	sound.play("fall")

func finish_room() -> void:
	if room not in solved_rooms: solved_rooms.append(room)
	sound.play("finish"); set_mode("solved"); save_game()

func restart_room() -> void:
	load_room(room); set_mode("play"); save_game()

func hint() -> void:
	if hint_visible and hint_level == 2: hint_visible = false
	elif hint_visible: hint_level += 1
	else: hint_visible = true
	hud.rebuild_buttons()

func toast(message: String) -> void:
	toast_message = message; toast_timer = 7

func update_camera(delta: float) -> void:
	if not is_instance_valid(player): return
	var focus := player.position + Vector3(0, 0.9, 0)
	var target: Vector3
	if mode == "menu":
		focus = Vector3(-5, 0, -5); target = Vector3(35, 34, 42)
	elif overview or printing or mode in ["letter", "solved"]:
		focus = Vector3(10 if room == 4 else 0, 1, -11); target = focus + Vector3(20, 40, 39)
	elif side_view:
		focus = Vector3(0, 4, -14); target = focus + Vector3(31, 5, 16)
	elif drawing and not (room == 4 and stage == 1):
		focus = PuzzleSpec.BOARD + Vector3(0, 0.5, -2.5); target = focus + Vector3(0, 22, 19)
	else:
		target = focus + Vector3(sin(yaw)*cos(pitch), sin(pitch), cos(yaw)*cos(pitch))*14
		var ray := PhysicsRayQueryParameters3D.create(focus, target, 1)
		var hit := get_world_3d().direct_space_state.intersect_ray(ray)
		if not hit.is_empty(): target = hit.position + (focus-hit.position).normalized()*0.5
	camera.position = target if camera_snap else camera.position.lerp(target, 1-exp(-delta*8))
	camera.look_at(focus)
	camera_snap = false

func snapshot() -> Dictionary:
	var balls: Array = []
	var bodies: Array[RigidBody3D] = world.weights.duplicate()
	if is_instance_valid(world.ball): bodies.append(world.ball)
	for ball in bodies: balls.append({"position": PuzzleRules.encode([ball.position]), "velocity": PuzzleRules.encode([ball.linear_velocity]), "frozen": ball.freeze})
	return {
		"version": 2, "room": room, "stage": stage,
		"published": published, "published_stage": published_stage,
		"plan": PuzzleRules.encode(plan), "path": PuzzleRules.encode(published_path),
		"repair": PuzzleRules.encode(repair_path), "checkpoint": PuzzleRules.encode([checkpoint]),
		"b_reached": b_reached, "ball_state": ball_state, "ball_distance": ball_distance, "balls": balls,
		"cursor": print_cursor, "printing": printing, "print_wait": print_wait, "print_failure": print_failure,
		"released": released.duplicate(), "caught": caught.duplicate(),
		"solved": solved_rooms.duplicate(), "seconds": seconds, "falls": falls, "attempts": attempts,
		"music": sound.music_enabled}

func save_game() -> void:
	if save_disabled: return
	notebook = snapshot()
	var file := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if file: file.store_string(JSON.stringify(notebook))

func read_save() -> void:
	if qa_mode or not FileAccess.file_exists(SAVE_PATH): return
	var value = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if value is Dictionary and value.get("version") == 2:
		notebook = value
		for i in value.get("solved", []):
			if int(i) in range(5) and int(i) not in solved_rooms: solved_rooms.append(int(i))
		if not value.get("music", true): sound.toggle_music()

func restore_notebook(data: Dictionary) -> void:
	load_room(clampi(int(data.get("room", 0)), 0, 4))
	stage = clampi(int(data.get("stage", 0)), 0, 1)
	published = bool(data.get("published", false)); published_stage = int(data.get("published_stage", 0))
	plan = PuzzleRules.decode(data.get("plan", [])); published_path = PuzzleRules.decode(data.get("path", [])); repair_path = PuzzleRules.decode(data.get("repair", []))
	if published_path.size() >= 2: install_ink(published_path)
	var cp := PuzzleRules.decode(data.get("checkpoint", []))
	if not cp.is_empty(): checkpoint = cp[0]
	player.reset_at(checkpoint)
	b_reached = bool(data.get("b_reached", false)); ball_state = str(data.get("ball_state", "ready")); ball_distance = float(data.get("ball_distance", 0))
	if room == 0 and published:
		balance_angle = PuzzleRules.angle_for(plan); world.pointer.rotation.x = balance_angle
	if room == 2 and published: update_lights()
	if room == 3 and published:
		print_points = PuzzleRules.sampled(plan, 0.32)
		print_cursor = clampi(int(data.get("cursor", 0)), 0, print_points.size())
		printing = bool(data.get("printing", false)); print_failure = str(data.get("print_failure", ""))
		print_wait = clampf(float(data.get("print_wait",0)),0,1)
		for i in 2:
			released[i] = bool(data.get("released", [false, false])[i]); caught[i] = bool(data.get("caught", [false, false])[i])
		world.set_door(caught[0]); event_log = ["Restored. F steps; G resumes the printer."]
		if printing:
			preview = InkRibbon.new(); add_child(preview); preview.build(plan, false)
	var bodies: Array[RigidBody3D] = world.weights.duplicate()
	if is_instance_valid(world.ball): bodies.append(world.ball)
	var saved_balls: Array = data.get("balls", [])
	for i in mini(bodies.size(), saved_balls.size()):
		var pos := PuzzleRules.decode(saved_balls[i].get("position", []))
		var velocity := PuzzleRules.decode(saved_balls[i].get("velocity", []))
		if not pos.is_empty(): bodies[i].position = pos[0]
		bodies[i].freeze = bool(saved_balls[i].get("frozen", true))
		if not velocity.is_empty(): bodies[i].linear_velocity = velocity[0]
	seconds = float(data.get("seconds", 0)); falls = int(data.get("falls", 0)); attempts = int(data.get("attempts", 0))
	solved_rooms.clear()
	for i in data.get("solved", []):
		if int(i) in range(5) and int(i) not in solved_rooms: solved_rooms.append(int(i))
	world.set_gate(objective_met())

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		if is_instance_valid(world) and mode != "menu": save_game()
		get_tree().quit()
