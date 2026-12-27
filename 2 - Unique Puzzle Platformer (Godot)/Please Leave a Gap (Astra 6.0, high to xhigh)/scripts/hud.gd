class_name GapHUD
extends Control

var game: Node
var font: Font
var buttons: Array[Button] = []
const CREAM := Color("f4ead3")
const DIM := Color("b4cdcc")
const MINT := Color("9de4c7")
const CORAL := Color("f39a7d")
const GOLD := Color("f3cc86")
const INK := Color("17343f")

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	font = ThemeDB.fallback_font

func rebuild_buttons() -> void:
	for button in buttons: button.queue_free()
	buttons.clear()
	match game.mode:
		"menu":
			button("CONTINUE NOTEBOOK" if not game.notebook.is_empty() else "OPEN THE FIRST REQUEST", Rect2(72, 480, 450, 48), func(): game.begin())
			for i in 5:
				var index := i
				button("%02d   %s%s" % [i+1, PuzzleSpec.TITLES[i], "  ✓" if i in game.solved_rooms else ""], Rect2(655, 260+i*65, 550, 50), func(): game.open_room(index))
		"letter": button("ENTER THE ROOM   /   ENTER", Rect2(405, 568, 470, 48), func(): game.set_mode("play"))
		"pause":
			button("RESUME", Rect2(435, 240, 410, 46), func(): game.set_mode("play"))
			button("MUSIC: " + ("ON" if game.sound.music_enabled else "OFF"), Rect2(435, 298, 410, 46), func(): game.sound.toggle_music(); rebuild_buttons())
			button("MOVEMENT: " + ("TAP TO TOGGLE" if game.player.toggle_movement else "HOLD KEYS"), Rect2(435, 356, 410, 46), func(): game.player.toggle_movement = not game.player.toggle_movement; rebuild_buttons())
			button("RESTART THIS ROOM", Rect2(435, 414, 410, 46), func(): game.restart_room())
			button("CHOOSE A REQUEST", Rect2(435, 472, 410, 46), func(): game.save_game(); game.set_mode("menu"))
		"solved":
			button("NEXT REQUEST   /   ENTER", Rect2(405, 460, 470, 48), func(): game.open_room((game.room+1)%5))
			button("CHOOSE A REQUEST", Rect2(405, 522, 470, 46), func(): game.set_mode("menu"))
		"play":
			button("HIDE HINT" if game.hint_visible else "H  HINT", Rect2(1138, 24, 114, 36), func():
				if game.hint_visible: game.hint_visible = false; rebuild_buttons()
				else: game.hint())
			if game.room == 3:
				button("F  STEP", Rect2(32, 466, 125, 36), func(): game.interact())
				button("G  RUN / PAUSE", Rect2(165, 466, 180, 36), func():
					if game.published:
						if not game.printing: game.rewind_printer()
						game.print_auto = not game.print_auto)

func button(text: String, rect: Rect2, action: Callable) -> void:
	var b := Button.new()
	b.text = text; b.position = rect.position; b.size = rect.size
	b.add_theme_font_size_override("font_size", 18)
	b.add_theme_color_override("font_color", CREAM)
	var style := StyleBoxFlat.new()
	style.bg_color = INK.lightened(0.06)
	style.border_color = MINT.darkened(0.3)
	style.set_border_width_all(1); style.set_corner_radius_all(4)
	b.add_theme_stylebox_override("normal", style)
	var hover := style.duplicate()
	hover.bg_color = INK.lightened(0.2)
	b.add_theme_stylebox_override("hover", hover)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(action)
	add_child(b); buttons.append(b)

func text(at: Vector2, value: String, size_ := 20, color := CREAM) -> void:
	draw_string(font, at, value, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, color)

func paragraph(at: Vector2, value: String, width: float, size_ := 18, color := CREAM) -> float:
	var y := at.y
	for raw in value.split("\n"):
		var line := ""
		for word in raw.split(" "):
			var next := word if line.is_empty() else line + " " + word
			if font.get_string_size(next, HORIZONTAL_ALIGNMENT_LEFT, -1, size_).x > width and not line.is_empty():
				text(Vector2(at.x, y), line, size_, color); y += size_+7; line = word
			else: line = next
		text(Vector2(at.x, y), line, size_, color); y += size_+7
	return y

func panel(rect: Rect2, alpha := 0.94) -> void:
	draw_style_box(panel_style(alpha), rect)

func panel_style(alpha: float) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(INK, alpha)
	style.set_corner_radius_all(5)
	return style

func _draw() -> void:
	if not is_instance_valid(game.world) or font == null: return
	match game.mode:
		"menu":
			panel(Rect2(40, 115, 1200, 565), 0.94)
			text(Vector2(72, 176), "A SMALL OFFICE FOR IMPOSSIBLE CROSSINGS", 17, MINT)
			text(Vector2(72, 264), "Please Leave", 55)
			text(Vector2(72, 327), "a Gap", 55)
			paragraph(Vector2(75, 385), "Walk a drawing into existence.\nFive requests about what a bridge can do.", 475, 22, DIM)
			text(Vector2(655, 221), "FIVE ROOMS / ANY ORDER", 19, MINT)
			paragraph(Vector2(75, 583), "WASD moves. E records and publishes.\nEach room has three optional hints. Progress saves automatically.", 475, 18, DIM)
		"letter":
			panel(Rect2(240, 148, 800, 500))
			text(Vector2(282, 203), "REQUEST %02d   /   %s" % [game.room+1, game.spec.tag], 17, MINT)
			paragraph(Vector2(282, 262), game.spec.title, 715, 32)
			paragraph(Vector2(282, 342), game.spec.letter, 715, 23)
			paragraph(Vector2(282, 490), game.spec.rule, 715, 18, DIM)
		"pause":
			panel(Rect2(380, 135, 520, 440))
			text(Vector2(435, 194), "THE NOTEBOOK IS OPEN", 26)
			text(Vector2(435, 554), "ESC resumes. Published work is saved.", 17, DIM)
		"solved":
			panel(Rect2(265, 195, 750, 420))
			text(Vector2(310, 254), "REQUEST FILED", 18, MINT)
			paragraph(Vector2(310, 318), game.spec.title, 660, 32)
			paragraph(Vector2(310, 396), ["The detour was doing the lifting.", "The missing floor finished the delivery.", "Darkness and light found room together.", "The same lines became a different sequence of events.", "Your drawing taught you how to draw the crossing."][game.room], 650, 22, DIM)
		"play": draw_play()

func draw_play() -> void:
	panel(Rect2(20, 16, 1098, 66))
	text(Vector2(38, 45), "%02d  /  %s" % [game.room+1, game.spec.title], 24)
	text(Vector2(39, 69), game.spec.tag, 13, MINT)
	panel(Rect2(20, 100, 340, 354 if game.room == 3 else 190))
	text(Vector2(36, 130), "RECORDING" if game.drawing else "ROOM INSTRUMENTS", 16, MINT)
	var y := 160.0
	var route: Array[Vector3] = game.candidate() if game.drawing else game.published_path
	match game.room:
		0:
			var moment := PuzzleRules.moment(game.projected_route() if game.drawing else game.plan)
			text(Vector2(36, y), "Moment about axle: %+.0f" % moment, 19)
			text(Vector2(36, y+29), "Will settle: " + ("RAISED" if moment >= 115 else "LEVEL" if moment >= 0 else "LOWERED"), 19, MINT if moment >= 115 else GOLD)
			paragraph(Vector2(36, y+61), "Farther material pulls harder.\nThe gold exit needs the raised stop.", 305, 16, DIM)
		1:
			text(Vector2(36, y), "Printer: " + ("B → EXIT" if game.stage == 1 else "A → BALCONY B"), 19)
			text(Vector2(36, y+29), "Courier: " + game.ball_state.to_upper(), 19, GOLD)
			paragraph(Vector2(36, y+60), "Balcony B: " + ("REACHED" if game.b_reached else "not reached") + "\nF releases / recalls the courier.", 310, 16, DIM)
		2:
			var light := PuzzleRules.light_state(route)
			for i in 3:
				text(Vector2(36, y+i*29), ["Collection A shaded", "Collection B shaded", "Tree receives light"][i] + ("  ✓" if light[i] else "  ×"), 18, MINT if light[i] else CORAL)
			text(Vector2(36, y+109), "F: side view  /  Height records too", 15, DIM)
		3:
			text(Vector2(36, y), "Printer: " + ("RUNNING" if game.print_auto else "PAUSED" if game.printing else "STOPPED"), 19, GOLD)
			for i in 2:
				text(Vector2(36, y+30+i*29), "%s: %s" % ["A" if i == 0 else "B", "CAUGHT" if game.caught[i] else "FALLING" if game.released[i] else "SUSPENDED"], 18, MINT if game.caught[i] else DIM)
			var log_y := y+111
			for i in range(maxi(0, game.event_log.size()-3), game.event_log.size()):
				log_y = paragraph(Vector2(36, log_y), game.event_log[i], 300, 15, DIM) + 6
		4:
			text(Vector2(36, y), "Recording: " + ("THE REPAIRED MODEL" if game.stage == 1 else "THE TEMPORARY REPAIR"), 16, GOLD)
			paragraph(Vector2(36, y+31), "F walks the model into a new drawing.\nBACKSPACE revises its repair.\nThe enlarged copy must clear the pillar.", 304, 16, DIM)
	if game.drawing:
		panel(Rect2(923, 100, 337, 353))
		text(Vector2(940, 128), "THE WORLD / LIVE PLAN", 16, MINT)
		draw_map(route)
		text(Vector2(940, 413), "Ink: %.1f / %.0f m" % [game.ink_used, PuzzleSpec.limit(game.room, game.stage)], 19, GOLD)
		text(Vector2(940, 438), "E publish   R restart   TAB inspect", 15, DIM)
	if game.hint_visible:
		panel(Rect2(380, 102, 520, 153))
		text(Vector2(399, 128), "OPTIONAL HINT %d / 3  ·  %s" % [game.hint_level+1,"H closes" if game.hint_level==2 else "H reveals more"], 15, GOLD)
		paragraph(Vector2(399, 158), game.spec.hints[game.hint_level], 480, 18)
	if game.toast_timer > 0:
		panel(Rect2(188, 632, 904, 78))
		paragraph(Vector2(208, 661), game.toast_message, 861, 18)
	panel(Rect2(20, 724, 1240, 58))
	text(Vector2(38, 748), "WASD move  ·  SHIFT precise walk  ·  SPACE jump  ·  E record / publish  ·  BACKSPACE redraw  ·  R retry", 17)
	text(Vector2(38, 772), "F interact  ·  TAB overview  ·  RMB orbit  ·  Q / C rotate  ·  V reset view  ·  H hint  ·  ESC notebook", 16, DIM)
	if game.objective_met():
		panel(Rect2(400, 94, 560, 35))
		text(Vector2(418, 118), "REQUEST SATISFIED — WALK THROUGH THE EXIT", 16, MINT)

func map_point(p: Vector3) -> Vector2:
	var offset := Vector3(30, 0, 0) if game.room == 4 and game.stage == 1 else Vector3.ZERO
	return Vector2(1079+(p.x-offset.x)*5.0, 223+p.z*4.2)

func draw_map(route: Array[Vector3]) -> void:
	# North is upward. Move the origin down to leave room for the entire crossing.
	var shift := Vector2(0, 109)
	for z in range(-40, 17, 4): draw_line(Vector2(938, 332+z*4.2), Vector2(1244, 332+z*4.2), Color(0.5, 0.7, 0.7, 0.10))
	for x in range(-24, 29, 4): draw_line(Vector2(1079+x*5, 146), Vector2(1079+x*5, 392), Color(0.5, 0.7, 0.7, 0.10))
	if not (game.room == 4 and game.stage == 0):
		for wall in PuzzleSpec.walls(game.room):
			var p := map_point(wall.center)+shift
			var size_ := Vector2(wall.size.x*5, maxf(3,wall.size.z*4.2))
			var rect := Rect2(p-size_*0.5, size_).intersection(Rect2(938, 146, 307, 247))
			draw_rect(rect, Color(CORAL, 0.35))
	for i in range(1, route.size()):
		draw_line(map_point(route[i-1])+shift, map_point(route[i])+shift, GOLD if route[i].y > 3.5 else MINT, 3, true)
	var start := PuzzleSpec.origin(game.room, game.stage)
	var end := PuzzleSpec.endpoint(game.room, game.stage)
	draw_circle(map_point(start)+shift, 5, MINT)
	draw_circle(map_point(end)+shift, 5, GOLD)
	var targets: Array[Vector3] = []
	if game.room == 1 and game.stage == 0: targets = [Vector3(8, 0, -16)]
	if game.room == 2: targets = [Vector3(-5, 0, -8), Vector3(5, 0, -20), Vector3(0, 0, -14)]
	if game.room == 3: targets = [Vector3(-8, 0, -8), Vector3(9, 0, -21), Vector3(0, 0, -8), Vector3(0, 0, -21)]
	for i in targets.size():
		var p := map_point(targets[i])+shift
		draw_arc(p, 6, 0, TAU, 20, CORAL, 2, true)
		text(p+Vector2(8, -4), ["A", "B", "T", "R"][i] if game.room == 2 else ["CA", "CB", "RA", "RB"][i] if game.room == 3 else "ALCOVE", 11, GOLD)
