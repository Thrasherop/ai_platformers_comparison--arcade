class_name Hud
extends CanvasLayer
signal act(what: String, arg: int)

var root: Control
var cap: Label; var cap_strike: ColorRect; var cap_t := 0.0; var cap_text := ""; var cap_n := 0
var count: Label; var wcount: Label
var card: Control; var c1: Label; var c2: Label; var c3: Label
var fade: ColorRect
var menu: VBoxContainer
var menu_bg: ColorRect
var kind := ""
var toast: Label
var strip: Panel
var tip: Label               ## a word beside the comma, while the player is still learning

func _ready() -> void:
	layer = 10; process_mode = Node.PROCESS_MODE_ALWAYS
	root = Control.new(); root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root)
	cap = _lab(34, HORIZONTAL_ALIGNMENT_CENTER); _anchor(cap, 0.08, .84, .92, .97); cap.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; cap.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var sb := StyleBoxFlat.new(); sb.bg_color = Color("f8f1e2", .93); sb.set_corner_radius_all(3); sb.content_margin_left = 22; sb.content_margin_right = 22; sb.content_margin_top = 4; sb.content_margin_bottom = 6; sb.shadow_color = Color(0, 0, 0, .18); sb.shadow_size = 5
	strip = Panel.new(); strip.add_theme_stylebox_override("panel", sb); strip.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(strip); root.move_child(strip, 0); strip.visible = false
	cap.add_theme_constant_override("outline_size", 0)
	cap_strike = ColorRect.new(); cap_strike.color = Color("c8301f"); cap_strike.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(cap_strike); cap_strike.visible = false
	count = _lab(26, HORIZONTAL_ALIGNMENT_RIGHT); _anchor(count, .6, .02, .98, .08)
	wcount = _lab(26, HORIZONTAL_ALIGNMENT_LEFT); _anchor(wcount, .02, .02, .5, .08)
	toast = _lab(40, HORIZONTAL_ALIGNMENT_CENTER); _anchor(toast, .1, .14, .9, .22); toast.modulate.a = 0
	tip = _lab(38, HORIZONTAL_ALIGNMENT_LEFT); tip.add_theme_constant_override("outline_size", 14)
	fade = ColorRect.new(); fade.color = Color("f4ecda"); fade.set_anchors_preset(Control.PRESET_FULL_RECT); fade.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(fade)
	card = Control.new(); card.set_anchors_preset(Control.PRESET_FULL_RECT); card.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(card)
	c1 = _lab(30, HORIZONTAL_ALIGNMENT_CENTER, card); _anchor(c1, .1, .3, .9, .37)
	c2 = _lab(76, HORIZONTAL_ALIGNMENT_CENTER, card, true); _anchor(c2, .04, .38, .96, .54)
	c3 = _lab(30, HORIZONTAL_ALIGNMENT_CENTER, card); _anchor(c3, .15, .57, .85, .8); c3.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	for l in [c1, c2, c3]: l.add_theme_constant_override("outline_size", 0); l.add_theme_color_override("font_color", Color("1b2236"))
	card.modulate.a = 0
	menu_bg = ColorRect.new(); menu_bg.color = Color("f4ecda", .9); _anchor(menu_bg, 0, 0, .36, 1); menu_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(menu_bg); menu_bg.visible = false
	menu = VBoxContainer.new(); root.add_child(menu); _anchor(menu, .05, .12, .33, .95); menu.add_theme_constant_override("separation", 6)

func _anchor(c: Control, a: float, b: float, x: float, y: float) -> void:
	c.anchor_left = a; c.anchor_top = b; c.anchor_right = x; c.anchor_bottom = y; c.offset_left = 0; c.offset_top = 0; c.offset_right = 0; c.offset_bottom = 0

func _lab(sz: int, al: int, par: Control = null, serif := false) -> Label:
	var l := Label.new(); l.horizontal_alignment = al; l.add_theme_font_size_override("font_size", sz); l.add_theme_font_override("font", Look.font(serif))
	l.add_theme_color_override("font_color", Color("1b2236")); l.add_theme_color_override("font_outline_color", Color("f8f1e2")); l.add_theme_constant_override("outline_size", 10)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	(par if par else root).add_child(l)
	return l

func refresh_font() -> void:
	for l in [cap, count, wcount, toast, tip, c1, c3]: l.add_theme_font_override("font", Look.font(false))
	c2.add_theme_font_override("font", Look.font(true))

func say(t: String) -> void:
	cap_text = t; cap_t = 0.0; cap_n = 0; cap.text = ""; cap.modulate.a = 1; cap_strike.visible = false

func pop(t: String) -> void:
	toast.text = t
	var tw := create_tween(); tw.tween_property(toast, "modulate:a", 1.0, .2); tw.tween_interval(1.8); tw.tween_property(toast, "modulate:a", 0.0, .6)

func hint(t: String, at: Vector2, hot := false) -> void:
	tip.text = t; tip.visible = t != ""
	tip.position = at + Vector2(64, -34)
	tip.add_theme_color_override("font_color", Color("c8301f") if hot else Color("1b2236"))

func stats(cross: int, got: int, total: int, on := true) -> void:
	count.text = ("%d crossed out" % cross) if on and cross > 0 else ""
	wcount.text = ("unsaid  " + "●".repeat(got) + "○".repeat(total - got)) if on and total > 0 else ""

func _process(dt: float) -> void:
	if cap_text != "":
		cap_t += dt
		var struck := cap_text.begins_with("~"); var s := cap_text.trim_prefix("~")
		var n := mini(s.length(), int(cap_t * 38))
		if n != cap_n:
			cap_n = n; cap.text = s.substr(0, n)
			if n % 3 == 0: Sfx.play("type", null, -14)
		var hold := s.length() / 38.0
		if struck and cap_t > hold + 1.5:
			var w := minf(cap.get_theme_font("font").get_string_size(s, HORIZONTAL_ALIGNMENT_CENTER, -1, 34).x, cap.size.x)
			cap_strike.visible = true; var k := clampf((cap_t - hold - 1.5) * 3.0, 0, 1)
			cap_strike.position = cap.position + Vector2((cap.size.x - w) * .5 - 8, cap.size.y * .5); cap_strike.size = Vector2((w + 16) * k, 4)
			cap_strike.modulate.a = cap.modulate.a
		var fw := minf(cap.get_theme_font("font").get_string_size(s, HORIZONTAL_ALIGNMENT_CENTER, -1, 34).x, cap.size.x) + 70
		strip.visible = true; strip.modulate.a = cap.modulate.a; strip.size = Vector2(fw, 62); strip.position = cap.position + (cap.size - strip.size) * .5
		if cap_t > hold + 5.0:
			cap.modulate.a = move_toward(cap.modulate.a, 0, dt * 1.5)
			if cap.modulate.a <= 0: cap_text = ""; cap_strike.visible = false; strip.visible = false

func fade_to(a: float, d: float) -> Signal:
	var tw := create_tween(); tw.tween_property(fade, "color:a", a, d)
	return tw.finished

func show_card(a: String, b: String, c: String, struck := false) -> void:
	c1.text = a; c2.text = b; c3.text = c
	var old := card.get_node_or_null("S"); if old: old.free()
	var tw := create_tween(); tw.tween_property(card, "modulate:a", 1.0, .35)
	if struck:
		var r := ColorRect.new(); r.name = "S"; r.color = Color("c8301f"); card.add_child(r); r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		await get_tree().process_frame
		var w := minf(c2.get_theme_font("font").get_string_size(b, HORIZONTAL_ALIGNMENT_CENTER, -1, 76).x, c2.size.x)
		r.position = c2.position + Vector2((c2.size.x - w) * .5 - 20, c2.size.y * .52); r.size = Vector2(0, 8); r.rotation = -.012
		tw.tween_interval(.5); tw.tween_callback(func(): Sfx.play("die", null, -8)); tw.tween_property(r, "size:x", w + 40, .3)

func hide_card(d := .4) -> void:
	create_tween().tween_property(card, "modulate:a", 0.0, d)

# ------------------------------------------------------------ menus
func _btn(t: String, cb: Callable, sz := 34) -> Button:
	var b := Button.new(); b.text = t; b.flat = true; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.add_theme_font_override("font", Look.font(false)); b.add_theme_font_size_override("font_size", sz)
	for k in ["font_color", "font_pressed_color"]: b.add_theme_color_override(k, Color("1b2236"))
	for k in ["font_hover_color", "font_focus_color", "font_hover_pressed_color"]: b.add_theme_color_override(k, Color("c8301f"))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.pressed.connect(func(): Sfx.play("ui"); cb.call()); b.focus_entered.connect(func(): Sfx.play("type", null, -8)); b.mouse_entered.connect(b.grab_focus)
	menu.add_child(b)
	return b

func _head(t: String, sz := 44) -> void:
	var l := _lab(sz, HORIZONTAL_ALIGNMENT_LEFT, menu, sz > 40); l.add_theme_constant_override("outline_size", 0); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART

	l.text = t

func clear_menu() -> void:
	for c in menu.get_children(): menu.remove_child(c); c.queue_free()
	menu_bg.visible = false; kind = ""

func title_menu() -> void:
	clear_menu(); kind = "title"; menu_bg.visible = false
	var sp := Control.new(); sp.custom_minimum_size.y = 250; menu.add_child(sp)
	var first: Button
	if int(Game.resume.level) >= 1: first = _btn("Go on", func(): act.emit("continue", 0), 42)
	var n := _btn("Start a new letter", func(): act.emit("new", 0), 42 if not first else 34)
	if Game.unlocked > 1: _btn("Drafts", drafts_menu)
	_btn("Settings", func(): settings_menu("title")); _btn("Put the pen down", func(): act.emit("quit", 0))
	(first if first else n).grab_focus()

func drafts_menu() -> void:
	clear_menu(); kind = "drafts"; menu_bg.visible = true; _head("Drafts")
	var T := Game.TITLES
	for i in range(1, mini(Game.unlocked, 6) + 1):
		var w := 0
		for k in 3: if Game.words.has("%d:%d" % [i, k]): w += 1
		var b := _btn("%s  %s" % [T[i], "●".repeat(w) + "○".repeat(3 - w) if i < 6 else ""], func(): act.emit("level", i), 28)
		if i == 1: b.grab_focus()
	_btn("Back", title_menu)

func pause_menu() -> void:
	clear_menu(); kind = "pause"; menu_bg.visible = true; _head("Pause for breath")
	_btn("Carry on", func(): act.emit("resume", 0)).grab_focus()
	_btn("Back to the last mark", func(): act.emit("retry", 0)); _btn("Start this draft again", func(): act.emit("restart", 0))
	_btn("Settings", func(): settings_menu("pause")); _btn("Leave it for tonight", func(): act.emit("title", 0))
	_head("\nMove  W A S D\nLook  mouse or arrows\nJump  Space or Ctrl\nKeep  hold left mouse, Shift or E\nRetry  R", 24)

func settings_menu(back: String) -> void:
	clear_menu(); kind = "settings"; menu_bg.visible = true; _head("Settings")
	var c := Game.cfg
	var again := func(): Game.save_all(); Sfx.volumes(); act.emit("cfg", 0); settings_menu(back)
	var cyc := func(k: String, opts: Array, name: String):
		_btn("%s   %s" % [name, name_of(c[k])], func(): c[k] = opts[(near(opts, c[k]) + 1) % opts.size()]; again.call(), 28)
	cyc.call("sens", [.4, .6, .8, 1.0, 1.3, 1.6, 2.0], "Mouse speed"); cyc.call("invert", [false, true], "Invert look")
	cyc.call("music", [0.0, .25, .5, .7, 1.0], "Music"); cyc.call("fx", [0.0, .25, .5, .8, 1.0], "Sounds")
	cyc.call("shake", [false, true], "Camera shake"); cyc.call("full", [false, true], "Fullscreen")
	_head("\nIf you'd like it kinder", 26)
	cyc.call("speed", [1.0, .9, .8, .7], "Game speed"); cyc.call("endless", [false, true], "Endless ink")
	_btn("Back", title_menu if back == "title" else pause_menu).grab_focus()

func near(o: Array, v) -> int:
	for i in o.size(): if str(o[i]) == str(v) or (v is float and o[i] is float and absf(o[i] - v) < .01): return i
	return 0
func name_of(v) -> String: return ("on" if v else "off") if v is bool else "%d%%" % roundi(v * 100)
