class_name Hud
extends CanvasLayer
## All 2D UI: hour cards, inscriptions, charge pip, stats, pause, title & level select.

signal menu_action(action: String, arg: int)

var serif: SystemFont
var serif_italic: SystemFont
var root: Control
var fade: ColorRect
var card: Control
var card_numeral: Label
var card_hour: Label
var card_place: Label
var card_motto: Label
var insc: Label
var insc_owner: Object
var pip: Control
var stats: Label
var pause_panel: Control
var title_panel: Control
var select_panel: Control
var complete_panel: Control
var complete_label: Label
var hint: Label
var _pip_charge := true
var _pip_on := false
var _pip_lit := true


func _ready() -> void:
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS
	serif = SystemFont.new()
	serif.font_names = PackedStringArray(["Palatino Linotype", "Book Antiqua", "Georgia", "Times New Roman", "serif"])
	serif_italic = SystemFont.new()
	serif_italic.font_names = serif.font_names
	serif_italic.font_italic = true
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	_build_stats()
	_build_pip()
	_build_insc()
	_build_card()
	_build_hint()
	_build_complete()
	_build_pause()
	_build_title()
	_build_select()
	fade = ColorRect.new()
	fade.color = Color(0.02, 0.02, 0.04, 1.0)
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(fade)


func _label(text: String, size: int, italic := false, color := Color(1, 0.97, 0.9)) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", serif_italic if italic else serif)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.55))
	l.add_theme_constant_override("shadow_offset_x", 2)
	l.add_theme_constant_override("shadow_offset_y", 2)
	l.add_theme_constant_override("shadow_outline_size", 6)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func _build_stats() -> void:
	stats = _label("", 20, false, Color(1, 0.96, 0.88, 0.85))
	stats.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	stats.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	stats.position = Vector2(-340, 16)
	stats.size = Vector2(320, 60)
	root.add_child(stats)


func _build_pip() -> void:
	pip = Control.new()
	pip.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	pip.position = Vector2(-20, -70)
	pip.size = Vector2(40, 40)
	pip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pip.draw.connect(_draw_pip)
	root.add_child(pip)


func _draw_pip() -> void:
	if not _pip_on:
		return
	var c := Vector2(20, 20)
	var gold := Color(1.0, 0.8, 0.35)
	if not _pip_lit:
		# eclipsed: in shade, no shadow, no Cast
		pip.draw_circle(c, 11, Color(0.08, 0.08, 0.14, 0.9))
		pip.draw_arc(c, 13, 0, TAU, 32, Color(1.0, 0.8, 0.35, 0.5), 2.0)
		return
	if _pip_charge:
		pip.draw_circle(c, 11, gold)
		for i in 8:
			var a := TAU * i / 8.0
			pip.draw_line(c + Vector2(cos(a), sin(a)) * 14, c + Vector2(cos(a), sin(a)) * 19, gold, 2.0)
	else:
		pip.draw_arc(c, 11, 0, TAU, 32, Color(0.7, 0.75, 0.85, 0.7), 2.0)


func set_pip(visible_on: bool, charged: bool, lit := true) -> void:
	if visible_on != _pip_on or charged != _pip_charge or lit != _pip_lit:
		_pip_on = visible_on
		_pip_charge = charged
		_pip_lit = lit
		pip.queue_redraw()


func _build_insc() -> void:
	insc = _label("", 26, true, Color(1, 0.95, 0.85))
	insc.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	insc.position = Vector2(-600, -190)
	insc.size = Vector2(1200, 100)
	insc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	insc.modulate.a = 0.0
	root.add_child(insc)


func show_inscription(t: String, owner: Object) -> void:
	insc_owner = owner
	insc.text = t
	create_tween().tween_property(insc, "modulate:a", 1.0, 0.6)


func hide_inscription(owner: Object) -> void:
	if owner != insc_owner:
		return
	insc_owner = null
	create_tween().tween_property(insc, "modulate:a", 0.0, 0.8)


func _build_hint() -> void:
	hint = _label("", 22, false, Color(1, 0.95, 0.85, 0.9))
	hint.set_anchors_preset(Control.PRESET_CENTER_TOP)
	hint.position = Vector2(-600, 90)
	hint.size = Vector2(1200, 60)
	hint.modulate.a = 0.0
	root.add_child(hint)


func show_hint(t: String, dur := 4.0) -> void:
	hint.text = t
	var tw := create_tween()
	tw.tween_property(hint, "modulate:a", 1.0, 0.4)
	tw.tween_interval(dur)
	tw.tween_property(hint, "modulate:a", 0.0, 0.8)


func _build_card() -> void:
	card = VBoxContainer.new()
	card.set_anchors_preset(Control.PRESET_CENTER)
	card.position = Vector2(-500, -170)
	card.size = Vector2(1000, 300)
	card.alignment = BoxContainer.ALIGNMENT_CENTER
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card_numeral = _label("I", 96)
	card_hour = _label("Dawn", 44)
	card_place = _label("The Ridge", 28, true, Color(1, 0.9, 0.75))
	card_motto = _label("", 24, true, Color(0.95, 0.9, 0.82))
	card_motto.custom_minimum_size.y = 60
	for l in [card_numeral, card_hour, card_place, card_motto]:
		card.add_child(l)
	card.modulate.a = 0.0
	root.add_child(card)


func show_card(numeral: String, hour: String, place: String, motto: String, hold := 3.2) -> void:
	card_numeral.text = numeral
	card_hour.text = hour
	card_place.text = place
	card_motto.text = "“%s”" % motto if motto != "" else ""
	var tw := create_tween()
	tw.tween_property(card, "modulate:a", 1.0, 0.9)
	tw.tween_interval(hold)
	tw.tween_property(card, "modulate:a", 0.0, 1.2)


func fade_to(a: float, t := 0.6) -> Tween:
	var tw := create_tween()
	tw.tween_property(fade, "color:a", a, t)
	return tw


func _process(_d: float) -> void:
	var p: Player = Game.player if Game.player and is_instance_valid(Game.player) else null
	var in_game := p != null and Game.run_active
	set_pip(in_game and not Game.paused, p.charge if p else true, p.light.get("ok", false) if p else true)
	if in_game:
		var mins := Game.minutes_in(Game.level_index)
		var total: int = Game.level.minute_count if Game.level else 0
		var s := "%s   † %d" % [Game.fmt_time(Game.time_level), Game.deaths_level]
		if total > 0:
			s += "\n◌ %d / %d minutes" % [mins, total]
		stats.text = s
	else:
		stats.text = ""


# ------------------------------------------------------------------ menus
func _button(text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.add_theme_font_override("font", serif)
	b.add_theme_font_size_override("font_size", 30)
	b.flat = true
	b.add_theme_color_override("font_color", Color(1, 0.95, 0.85, 0.8))
	b.add_theme_color_override("font_hover_color", Color(1, 0.82, 0.45))
	b.add_theme_color_override("font_focus_color", Color(1, 0.82, 0.45))
	b.focus_mode = Control.FOCUS_ALL
	b.pressed.connect(func():
		Sfx.play("ui_select", -4.0)
		cb.call())
	b.focus_entered.connect(func(): Sfx.play("ui_move", -12.0))
	return b


func _panel_box() -> VBoxContainer:
	var v := VBoxContainer.new()
	v.set_anchors_preset(Control.PRESET_CENTER)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 8)
	return v


func _build_pause() -> void:
	pause_panel = Control.new()
	pause_panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	var bg := ColorRect.new()
	bg.color = Color(0.03, 0.03, 0.06, 0.6)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	pause_panel.add_child(bg)
	var v := _panel_box()
	v.position = Vector2(-300, -220)
	v.size = Vector2(600, 440)
	v.add_child(_label("Paused", 54))
	v.add_child(_button("Resume", func(): menu_action.emit("resume", 0)))
	v.add_child(_button("Return to hour-stone", func(): menu_action.emit("respawn", 0)))
	v.add_child(_button("Restart this hour", func(): menu_action.emit("restart", 0)))
	v.add_child(_button("Choose an hour", func(): menu_action.emit("select", 0)))
	v.add_child(_button("Title", func(): menu_action.emit("title", 0)))
	var help := _label("WASD move · Space jump · Shift / J / Right-click CAST · Mouse or arrows camera · C recenter · R retry", 18, true, Color(1, 0.95, 0.85, 0.7))
	help.custom_minimum_size.y = 50
	v.add_child(help)
	pause_panel.add_child(v)
	pause_panel.visible = false
	root.add_child(pause_panel)


func show_pause(on: bool) -> void:
	pause_panel.visible = on
	if on:
		(pause_panel.get_child(1).get_child(1) as Button).grab_focus()


func _build_title() -> void:
	title_panel = Control.new()
	title_panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	var v := _panel_box()
	v.position = Vector2(-400, -60)
	v.size = Vector2(800, 520)
	var t := _label("GNOMON", 120)
	t.add_theme_constant_override("shadow_outline_size", 12)
	v.add_child(t)
	v.add_child(_label("wherever your shadow falls, you may follow", 28, true, Color(1, 0.9, 0.72)))
	var sp := Control.new()
	sp.custom_minimum_size.y = 40
	v.add_child(sp)
	v.add_child(_button("Begin the day", func(): menu_action.emit("begin", 0)))
	v.add_child(_button("Choose an hour", func(): menu_action.emit("select", 0)))
	v.add_child(_button("Quit", func(): menu_action.emit("quit", 0)))
	title_panel.add_child(v)
	title_panel.visible = false
	root.add_child(title_panel)


func show_title(on: bool) -> void:
	title_panel.visible = on
	if on:
		var v := title_panel.get_child(0)
		(v.get_child(3) as Button).grab_focus()


func _build_select() -> void:
	select_panel = Control.new()
	select_panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	var bg := ColorRect.new()
	bg.color = Color(0.03, 0.03, 0.06, 0.55)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	select_panel.add_child(bg)
	select_panel.visible = false
	root.add_child(select_panel)


func show_select(on: bool) -> void:
	select_panel.visible = on
	if not on:
		return
	for c in select_panel.get_children():
		if c is VBoxContainer:
			c.queue_free()
	var v := _panel_box()
	v.position = Vector2(-450, -330)
	v.size = Vector2(900, 660)
	v.add_child(_label("The Hours", 54))
	var first: Button = null
	var book := 0
	for i in Game.LEVELS.size():
		var L: Dictionary = Game.LEVELS[i]
		if L.get("book", 1) != book:
			book = L.get("book", 1)
			if book > 1:
				v.add_child(_label(Game.BOOKS.get(book, ""), 24, true, Color(1, 0.88, 0.62, 0.85)))
		var txt: String = L.get("select", "%s · %s — %s" % [L.numeral, L.hour, L.place])
		if i < Game.unlocked:
			var b: Dictionary = Game.best.get(i, {})
			if not b.is_empty():
				txt += "   (%s, %d falls)" % [Game.fmt_time(b.time), b.deaths]
			var idx := i
			var btn := _button(txt, func(): menu_action.emit("level", idx))
			btn.add_theme_font_size_override("font_size", 26)
			v.add_child(btn)
			if first == null:
				first = btn
		else:
			v.add_child(_label("%s · ???" % L.numeral, 26, false, Color(1, 1, 1, 0.3)))
	var back := _button("Back", func(): menu_action.emit("back", 0))
	v.add_child(back)
	select_panel.add_child(v)
	if first:
		first.grab_focus()


func _build_complete() -> void:
	complete_panel = VBoxContainer.new()
	complete_panel.set_anchors_preset(Control.PRESET_CENTER)
	complete_panel.position = Vector2(-500, -140)
	complete_panel.size = Vector2(1000, 280)
	complete_panel.alignment = BoxContainer.ALIGNMENT_CENTER
	complete_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	complete_label = _label("", 30, true)
	complete_panel.add_child(complete_label)
	complete_panel.modulate.a = 0.0
	root.add_child(complete_panel)


func show_complete(text: String, hold := 3.0) -> void:
	complete_label.text = text
	var tw := create_tween()
	tw.tween_property(complete_panel, "modulate:a", 1.0, 0.8)
	tw.tween_interval(hold)
	tw.tween_property(complete_panel, "modulate:a", 0.0, 0.8)
