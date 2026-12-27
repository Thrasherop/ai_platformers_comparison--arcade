class_name Mark
extends Node3D
## A Noon Mark (Book II): a brass inlay pressed by the gnomon's SHADOW, never its feet.
## Touched on a tick when the centre ray of the shadow lands inside the mark's thin box, at
## least 0.9 m from the feet, and not on water. Grey (invalid) shadows press it too.
## Local frame: +Y is the surface normal; the box is size.x (x) by size.y (z) by 0.3 (y).
## Stepped by NoonBase.tick (never by itself), so the bot's rewind stays deterministic.

var size := Vector2(1.2, 1.2)
var mode := "latch"            # "latch": stays on once filled | "held": on only while touched
var fill_time := 0.3           # latch: seconds of touch to fill (drains at 1/s)
var grace := 0.15              # held: seconds before it lets go
var targets: Array = []        # [[Mechanism, state], ...]
var radio := ""                # latching one mark of a group un-latches the others
var sun_only := false          # counts only under the true sun
var glyph := ""

var fill := 0.0
var latched := false
var active := false
var held_t := 1.0
var touched := false

var _mat: StandardMaterial3D
var _label: Label3D
var _light: OmniLight3D
var _t := 0.0


func _ready() -> void:
	add_to_group("mark")
	_mat = StandardMaterial3D.new()
	_mat.metallic = 1.0
	_mat.roughness = 0.3
	_mat.emission_enabled = true
	if mode == "held":
		_mat.albedo_color = Color(0.78, 0.8, 0.84)
		_mat.emission = Color(0.75, 0.85, 1.0)
		# silver frame with a hollow centre
		var b := minf(0.16, minf(size.x, size.y) * 0.2)
		for r in [Rect2(-size.x * 0.5, -size.y * 0.5, size.x, b), Rect2(-size.x * 0.5, size.y * 0.5 - b, size.x, b),
				Rect2(-size.x * 0.5, -size.y * 0.5 + b, b, size.y - 2 * b), Rect2(size.x * 0.5 - b, -size.y * 0.5 + b, b, size.y - 2 * b)]:
			_plate(r, 0.03)
		# a brass line down the middle, so a narrow strip still reads as one piece
		if minf(size.x, size.y) > 0.5:
			var c := Rect2(-size.x * 0.5 + b, -0.03, size.x - 2 * b, 0.06) if size.x >= size.y else Rect2(-0.03, -size.y * 0.5 + b, 0.06, size.y - 2 * b)
			_plate(c, 0.02)
	else:
		_mat.albedo_color = Color(0.82, 0.6, 0.3)
		_mat.emission = Color(1.0, 0.72, 0.36)
		_plate(Rect2(-size.x * 0.5, -size.y * 0.5, size.x, size.y), 0.03)
	if glyph != "":
		_label = Label3D.new()
		_label.text = glyph
		_label.font_size = 96
		_label.pixel_size = clampf(minf(size.x, size.y) * 0.006, 0.0025, 0.007)
		_label.modulate = Color(0.16, 0.1, 0.05) if mode == "latch" else Color(0.85, 0.9, 1.0)
		_label.outline_size = 0
		_label.double_sided = false
		_label.shaded = false
		# lie on the surface, text "up" toward local -Z
		_label.transform = Transform3D(Basis(Vector3(1, 0, 0), Vector3(0, 0, -1), Vector3(0, 1, 0)), Vector3(0, 0.045, 0))
		add_child(_label)
	_light = OmniLight3D.new()
	_light.light_color = Color(1.0, 0.75, 0.4) if mode == "latch" else Color(0.7, 0.85, 1.0)
	_light.light_energy = 0.0
	_light.omni_range = 2.2 + maxf(size.x, size.y) * 0.5
	_light.position = Vector3(0, 0.4, 0)
	add_child(_light)


func _plate(r: Rect2, h: float) -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(r.size.x, h, r.size.y)
	mi.mesh = bm
	mi.material_override = _mat
	mi.position = Vector3(r.get_center().x, h * 0.5 + 0.004, r.get_center().y)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


func is_on() -> bool:
	return latched if mode == "latch" else active


## Is the shadow's centre ray on this mark right now?
func touch_test(p: Player) -> bool:
	if p == null or not p.alive:
		return false
	var sh := p.shadow
	if sh.is_empty() or sh.get("aim") == null:
		return false
	if sh.get("aim_kind", "") == "hazard":
		return false
	if sun_only and p.light.get("kind", "") != "sun":
		return false
	var aim: Vector3 = sh.aim
	if aim.distance_to(p.global_position) < LightSystem.MIN_CAST_DIST:
		return false
	var l := global_transform.affine_inverse() * aim
	return absf(l.x) <= size.x * 0.5 and absf(l.y) <= 0.15 and absf(l.z) <= size.y * 0.5


func step(dt: float, p: Player) -> void:
	touched = touch_test(p)
	if mode == "latch":
		if latched:
			return
		fill = clampf(fill + (dt / fill_time if touched else -dt), 0.0, 1.0)
		if fill >= 1.0:
			latch()
	else:
		if touched:
			held_t = 0.0
			if not active:
				active = true
				Sfx.play("ui_move", -6.0, 1.3)
		else:
			held_t += dt
			if active and held_t > grace:
				active = false
				Sfx.play("deny", -14.0, 1.6)


func latch() -> void:
	latched = true
	fill = 1.0
	if radio != "":
		for m in get_tree().get_nodes_in_group("mark"):
			if m != self and m.radio == radio and m.latched:
				m.latched = false
				m.fill = 0.0
	for t in targets:
		(t[0] as Mechanism).set_state(t[1])
	Sfx.play("checkpoint", -6.0, 1.5)
	Fx.burst(global_position + global_basis.y * 0.3, Color(1.0, 0.8, 0.45), 18, 2.5)


func snapshot(at_rest: bool) -> Array:
	if at_rest:
		return [1.0 if latched else 0.0, latched, false, 1.0]
	return [fill, latched, active, held_t]


func restore(s: Array) -> void:
	fill = s[0]
	latched = s[1]
	active = s[2]
	held_t = s[3]


func _process(delta: float) -> void:
	_t += delta
	var e: float
	if mode == "latch":
		if latched:
			e = 2.4 + 0.25 * sin(_t * 2.0)
		else:
			e = 0.12 + fill * 2.2 + (0.9 if touched else 0.0)
	else:
		e = (1.6 + 0.9 * sin(_t * 9.0)) if active else (0.1 + (0.9 if touched else 0.0))
	_mat.emission_energy_multiplier = e
	_light.light_energy = clampf((e - 0.3) * 0.6, 0.0, 1.6)
