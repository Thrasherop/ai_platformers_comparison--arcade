class_name NoonBase
extends LevelBase
## Book II (the noon puzzle levels): shared environment, room builders and placement math.
## The sun stands at 88 deg, a plumb line: every horizontal move comes from a mirror.
## Rules and room specs: docs/NOON_PUZZLES.md.
##
## Room-local building: set `org` to a room's origin, then slab / wall_x / wall_z / bars /
## paper_floor take room-local coordinates. Use at(v) for everything else (checkpoints,
## beams, plaques...), which is plain LevelBase API in world space.

const SUN_ELEV := 88.0
const PAPER := Color(1.0, 0.93, 0.8)

var org := Vector3.ZERO


func setup() -> void:
	music_mode = "undercroft"
	kill_y = -40.0
	E.sun_elev = SUN_ELEV
	E.sun_az = 0.0
	E.sun_color = Color(1.0, 0.96, 0.86)
	E.sun_energy = 1.6
	E.sky_top = Color(0.14, 0.32, 0.74)
	E.sky_horizon = Color(0.62, 0.78, 0.95)
	E.ground_horizon = Color(0.5, 0.52, 0.56)
	E.ground_bottom = Color(0.08, 0.08, 0.1)
	E.ambient = Color(0.42, 0.48, 0.62)
	E.ambient_energy = 0.3
	E.fog_color = Color(0.32, 0.36, 0.42)
	E.fog_density = 0.008
	E.fog_sky_affect = 0.0
	E.vfog = 0.022
	E.vfog_albedo = Color(1.0, 0.96, 0.88)
	E.vfog_anis = 0.35
	E.exposure = 0.95
	E.sun_angular = 0.3
	E.glow = 0.7
	cam_distance = 6.5


func at(v: Vector3) -> Vector3:
	return org + v


# ------------------------------------------------------------------ placement math
## Where a shadow thrown along `dir` from a player at `feet` (raised by `lift`) meets y = target_y.
func beam_land(feet: Vector3, dir: Vector3, target_y: float, lift := 0.0) -> Vector3:
	var c := feet + Vector3.UP * (Player.CENTER_H + lift)
	dir = dir.normalized()
	var p := c + dir * ((target_y - c.y) / dir.y)
	p.y = target_y
	return p


## Longest running jump (m) onto a landing `drop` metres lower (see MECHANICS.md).
static func jump_reach(drop: float) -> float:
	return 7.0 * (0.353 + sqrt(2.0 * (2.0 + drop) / 48.0))


## Design check: warn at build time if a gap could be crossed with a running jump.
func not_jumpable(gap: float, drop: float, what: String) -> bool:
	var reach := jump_reach(drop)
	if gap < reach + 0.3:
		push_warning("%s: a %.2f m gap is jumpable (reach %.2f m, needs +0.3 margin)" % [what, gap, reach])
		return false
	return true


## Routes mark screenshot points as ["#shot", name, {jump, at, yaw, pitch}]. They run only in
## a windowed bot run with --shots=DIR (the player's view of each decision point).
func with_shots(r: Array) -> Array:
	var shots: bool = Game.main != null and Game.main._args.has("shots")
	var out: Array = []
	for st in r:
		if st[0] == "#shot":
			if shots:
				out.append(["shot"] + st.slice(1))
		else:
			out.append(st)
	return out


## A one-shot hint that only shows if cond() is true when you walk in (e.g. "gate still shut").
func hint_if(pos: Vector3, radius: float, text: String, cond: Callable, dur := 6.0) -> void:
	var a := Area3D.new()
	a.collision_layer = LightSystem.L_TRIGGER
	a.collision_mask = LightSystem.L_PLAYER
	var cs := CollisionShape3D.new()
	var sp := SphereShape3D.new()
	sp.radius = radius
	cs.shape = sp
	a.add_child(cs)
	a.position = at(pos)
	add_child(a)
	a.body_entered.connect(func(b):
		if b is Player and not a.has_meta("done") and cond.call():
			a.set_meta("done", true)
			if Game.main and Game.main.hud:
				Game.main.hud.show_hint(text, dur))


func design_check(ok: bool, what: String) -> void:
	if not ok:
		push_warning("design check failed: " + what)


# ------------------------------------------------------------------ geometry
## An axis-aligned rectangle minus rectangular holes, as a list of covering rectangles.
static func rect_minus(outer: Rect2, holes: Array) -> Array:
	var cut: Array = []
	for h in holes:
		var c := (h as Rect2).intersection(outer)
		if c.has_area():
			cut.append(c)
	var ys := [outer.position.y, outer.end.y]
	for c in cut:
		ys.append((c as Rect2).position.y)
		ys.append((c as Rect2).end.y)
	ys.sort()
	var out: Array = []
	for i in ys.size() - 1:
		var y0: float = ys[i]
		var y1: float = ys[i + 1]
		if y1 - y0 < 0.001:
			continue
		var ym := (y0 + y1) * 0.5
		var spans: Array = []
		for c in cut:
			var r: Rect2 = c
			if ym > r.position.y and ym < r.end.y:
				spans.append(Vector2(r.position.x, r.end.x))
		spans.sort_custom(func(a, b): return a.x < b.x)
		var x := outer.position.x
		for s in spans:
			if s.x > x + 0.001:
				out.append(Rect2(x, y0, s.x - x, y1 - y0))
			x = maxf(x, s.y)
		if outer.end.x > x + 0.001:
			out.append(Rect2(x, y0, outer.end.x - x, y1 - y0))
	# merge strips that stack exactly (fewer bodies, fewer seams)
	var merged := true
	while merged:
		merged = false
		for i in out.size():
			for j in out.size():
				var a: Rect2 = out[i]
				var b: Rect2 = out[j]
				if i != j and absf(a.position.x - b.position.x) < 0.001 and absf(a.size.x - b.size.x) < 0.001 and absf(a.end.y - b.position.y) < 0.001:
					out[i] = Rect2(a.position.x, a.position.y, a.size.x, a.size.y + b.size.y)
					out.remove_at(j)
					merged = true
					break
			if merged:
				break
	return out


## Horizontal slab, top at y_top, over x0..x1 / z0..z1 (room-local), minus holes
## given as Rect2(x_min, z_min, width, depth).
func slab(y_top: float, thick: float, x0: float, x1: float, z0: float, z1: float, holes := [], style := "stone") -> void:
	for r in rect_minus(Rect2(x0, z0, x1 - x0, z1 - z0), holes):
		var c: Vector2 = (r as Rect2).get_center()
		block(at(Vector3(c.x, y_top, c.y)), Vector3(r.size.x, thick, r.size.y), style)


## Wall across X (its thickness runs z0..z1), spanning x0..x1 and y0..y1, with openings
## given as Rect2(x_min, y_min, width, height).
func wall_z(z0: float, z1: float, x0: float, x1: float, y0: float, y1: float, holes := [], style := "stone") -> void:
	for r in rect_minus(Rect2(x0, y0, x1 - x0, y1 - y0), holes):
		block(at(Vector3((r as Rect2).get_center().x, r.end.y, (z0 + z1) * 0.5)), Vector3(r.size.x, r.size.y, z1 - z0), style)


## Wall across Z (its thickness runs x0..x1), spanning z0..z1 and y0..y1, with openings
## given as Rect2(z_min, y_min, width, height).
func wall_x(x0: float, x1: float, z0: float, z1: float, y0: float, y1: float, holes := [], style := "stone") -> void:
	for r in rect_minus(Rect2(z0, y0, z1 - z0, y1 - y0), holes):
		block(at(Vector3((x0 + x1) * 0.5, r.end.y, (r as Rect2).get_center().x)), Vector3(x1 - x0, r.size.y, r.size.x), style)


## Iron bars from a to b (room-local XZ), y0..y1. They stop the gnomon; light and shadows pass.
func bars(a: Vector3, b: Vector3, y0: float, y1: float) -> StaticBody3D:
	var d := Vector3(b.x - a.x, 0, b.z - a.z)
	var L := d.length()
	var h := y1 - y0
	var body := StaticBody3D.new()
	body.collision_layer = LightSystem.L_GRATE
	body.collision_mask = 0
	var mid := at((a + b) * 0.5)
	body.position = Vector3(mid.x, org.y + (y0 + y1) * 0.5, mid.z)
	body.rotation.y = atan2(-d.z, d.x)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(L, h, 0.16)
	cs.shape = bs
	body.add_child(cs)
	var rod := CylinderMesh.new()
	rod.top_radius = 0.035
	rod.bottom_radius = 0.035
	rod.height = h
	rod.radial_segments = 6
	rod.rings = 1
	var n := maxi(int(round(L / 0.24)), 1)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = rod
	mm.instance_count = n
	for i in n:
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(-L * 0.5 + (i + 0.5) * L / n, 0, 0)))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	mmi.material_override = mat("iron")
	body.add_child(mmi)
	var rails := [-h * 0.5 + 0.12, h * 0.5 - 0.12]
	var k := 2.2
	while -h * 0.5 + k < h * 0.5 - 0.6:
		rails.append(-h * 0.5 + k)
		k += 2.2
	for ry in rails:
		var rail := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(L, 0.07, 0.11)
		rail.mesh = bm
		rail.material_override = mat("iron")
		rail.position.y = ry
		body.add_child(rail)
	geo.add_child(body)
	return body


## An iron-grate ramp from a to b (room-local top centre line): you walk it; light and
## shadows pass through it.
func grate_ramp(a: Vector3, b: Vector3, w: float, t := 0.12) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = LightSystem.L_GRATE
	body.collision_mask = 0
	var d := at(b) - at(a)
	var fwd := d.normalized()
	var right := fwd.cross(Vector3.UP).normalized()
	var up := right.cross(fwd).normalized()
	body.transform = Transform3D(Basis(right, up, -fwd), (at(a) + at(b)) * 0.5 - up * t * 0.5)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(w, t, d.length())
	cs.shape = bs
	body.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = bs.size
	mi.mesh = bm
	mi.material_override = _grate_mat()
	body.add_child(mi)
	geo.add_child(body)
	return body


## Paper laid flush in a floor: it holds the gnomon up, but not its shadow.
func paper_floor(top: Vector3, w: float, d: float) -> CollisionObject3D:
	return canopy(at(top), w, d, PAPER)


## An invisible box the camera can't pass (it ignores light, shadows and the gnomon), e.g.
## across a barred mirror slot, so the camera never ends up inside the shaft behind it.
func cam_block(center: Vector3, size: Vector3) -> void:
	var b := StaticBody3D.new()
	b.collision_layer = LightSystem.L_CAMERA
	b.collision_mask = 0
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	b.add_child(cs)
	b.position = at(center)
	geo.add_child(b)


## Deco metalwork (no collision): "iron" or "brass".
func iron_box(center: Vector3, size: Vector3, metal := "iron") -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat(metal)
	mi.position = at(center)
	deco.add_child(mi)


# ------------------------------------------------------------------ light (visual)
var _mirror_mat: StandardMaterial3D
var _mirror_links: Array = []     # [material, beam, light]: plates that glow as their mirror warms
var _beam_on := {}


func _process(delta: float) -> void:
	super._process(delta)
	for ml in _mirror_links:
		var b: Beam = ml[1]
		var k := clampf(b.warm_t / maxf(b.warm, 0.01), 0.0, 1.0) if b.needs_sun else 1.0
		(ml[0] as StandardMaterial3D).emission_energy_multiplier = 0.1 + 1.3 * k
		if ml[2]:
			(ml[2] as OmniLight3D).light_energy = 0.2 + 1.6 * k

## A brass mirror plate at `pos` (room-local), tilted to turn the falling sun into `out_dir`,
## with a visible shaft of sunlight dropping onto it from sky_y. Pass `lit_by` (a needs_sun
## beam) and the plate glows only as that mirror warms (and no shaft is drawn).
func mirror(pos: Vector3, out_dir: Vector3, size: Vector2, sky_y := 0.0, lit_by: Beam = null) -> void:
	var n := (out_dir.normalized() - light_system.sun_dir).normalized()
	var x := Vector3.UP.cross(n)
	x = Vector3.RIGHT if x.length() < 0.01 else x.normalized()
	var y := n.cross(x).normalized()
	if _mirror_mat == null:
		_mirror_mat = StandardMaterial3D.new()
		_mirror_mat.albedo_color = Color(0.9, 0.72, 0.42)
		_mirror_mat.metallic = 1.0
		_mirror_mat.roughness = 0.12
		_mirror_mat.emission_enabled = true
		_mirror_mat.emission = Color(1.0, 0.82, 0.5)
		_mirror_mat.emission_energy_multiplier = 1.1
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(size.x, size.y, 0.06)
	mi.mesh = bm
	mi.material_override = _mirror_mat
	mi.transform = Transform3D(Basis(x, y, n), at(pos))
	deco.add_child(mi)
	var own_light: OmniLight3D = null
	if lit_by:
		var m2: StandardMaterial3D = _mirror_mat.duplicate()
		mi.material_override = m2
		_mirror_links.append([m2, lit_by, null])
	var frame := MeshInstance3D.new()
	var fm := BoxMesh.new()
	fm.size = Vector3(size.x + 0.16, size.y + 0.16, 0.05)
	frame.mesh = fm
	frame.material_override = mat("iron")
	frame.transform = Transform3D(Basis(x, y, n), at(pos) - n * 0.04)
	deco.add_child(frame)
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.85, 0.6)
	l.light_energy = 1.6
	l.omni_range = 3.0 + size.x
	l.position = at(pos) + out_dir.normalized() * 0.8
	deco.add_child(l)
	if lit_by:
		_mirror_links[_mirror_links.size() - 1][2] = l
		return
	if sky_y > pos.y:
		sun_shaft(Vector3(pos.x, sky_y, pos.z), pos + Vector3.UP * 0.2, minf(size.x, size.y) * 0.45)


## A decorative column of falling sunlight (no gameplay), top to bottom, room-local.
func sun_shaft(top: Vector3, bottom: Vector3, radius: float, intensity := 0.1) -> void:
	var a := at(top)
	var b := at(bottom)
	var L := a.distance_to(b)
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = radius
	cm.bottom_radius = radius
	cm.height = L
	cm.cap_top = false
	cm.cap_bottom = false
	cm.radial_segments = 20
	mi.mesh = cm
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/beam.gdshader")
	sm.set_shader_parameter("intensity", intensity)
	sm.set_shader_parameter("color", Color(1.0, 0.94, 0.8))
	sm.set_shader_parameter("noise_tex", Fx.noise_tex())
	mi.material_override = sm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.transform = Transform3D(ShadowMarker._basis_from_up((a - b).normalized()), (a + b) * 0.5)
	deco.add_child(mi)


## Mirror light that stone cuts (Book II beams are all `occlude`).
func mirror_beam(origin: Vector3, dir: Vector3, length: float, radius: float) -> Beam:
	var b := beam(at(origin), dir, length, radius, false)
	b.occlude = true
	return b


## Soft warm bounce light (decoration only: the light system ignores it).
func fill(pos: Vector3, energy := 1.0, rng := 8.0, color := Color(1.0, 0.86, 0.66)) -> void:
	var l := OmniLight3D.new()
	l.light_color = color
	l.light_energy = energy
	l.omni_range = rng
	l.position = at(pos)
	l.shadow_enabled = false
	deco.add_child(l)


## Still, dark cistern water: a hazard that catches shadows (red) and drowns.
func water(top: Vector3, size: Vector2) -> CollisionObject3D:
	var b := gloom(at(top), Vector3(size.x, 1.0, size.y))
	var mi: MeshInstance3D = b.get_child(1)
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/water.gdshader")
	sm.set_shader_parameter("deep", Color(0.02, 0.07, 0.09))
	sm.set_shader_parameter("shallow", Color(0.1, 0.28, 0.3))
	sm.set_shader_parameter("noise_tex", Fx.noise_tex())
	mi.material_override = sm
	return b


# ================================================================== puzzle state (Book II systems)
# Marks, mechanisms, floats and sun-fed mirrors are stepped here, once per physics tick and in
# a fixed order (marks read the shadow, then mechanisms move, then floats, then mirrors warm),
# so the route-bot's snapshot/rewind stays exact. Checkpoints snapshot the lot; R restores it.
var marks: Array = []
var mechs: Array = []
var floats: Array = []
var sun_beams: Array = []
var _cp_snap := {}


func _ready() -> void:
	super._ready()
	_cp_snap = puzzle_snapshot(true)


func tick(dt: float) -> void:
	for m in marks:
		(m as Mark).step(dt, player)
	for mc in mechs:
		var me: Mechanism = mc
		var hold := false
		var want := me.rest_state
		for m in marks:
			if m.mode == "held" and m.active:
				for t in m.targets:
					if t[0] == me:
						hold = true
						want = t[1]
		if not me.continuous and me.rest_state != "":
			me.set_state(want)
		me.step(dt, hold)
	for f in floats:
		_apply_float(f)
	for b in sun_beams:
		var was: bool = b.active
		(b as Beam).update_sun(dt, light_system.sun_dir)
		if b.active and not was:
			Sfx.play("glint", -8.0, 0.8)


## A path of held brass on a wall facing +Z at z = wall_z (room-local): one held mark per
## segment of `pts` (Vector2 x, y), `band` either side, overlapping at the joints.
func brass_path(pts: Array, wall_z: float, band: float, targets: Array, glyph := "") -> Array:
	var out: Array = []
	for i in pts.size() - 1:
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		var d := (b - a).normalized()
		var c := (a + b) * 0.5
		var perp := Vector3(-d.y, d.x, 0)
		out.append(mark(Vector3(c.x, c.y, wall_z), Vector3.BACK, Vector2(a.distance_to(b) + band * 2.0, band * 2.0), targets,
			{"mode": "held", "up": perp, "glyph": glyph if i == 0 else ""}))
	return out


func on_checkpoint(_i: int) -> void:
	_cp_snap = puzzle_snapshot(true)


func reset_dynamic() -> void:
	puzzle_restore(_cp_snap)


## at_rest: mechanisms settled in their states, beams cold (checkpoints). Otherwise exact (bot).
func puzzle_snapshot(at_rest := false) -> Dictionary:
	var s := {"marks": [], "mechs": [], "beams": []}
	for m in marks:
		s.marks.append(m.snapshot(at_rest))
	for m in mechs:
		s.mechs.append(m.snapshot(at_rest))
	for b in sun_beams:
		s.beams.append(0.0 if at_rest else b.warm_t)
	return s


func puzzle_restore(s: Dictionary) -> void:
	if s.is_empty():
		return
	for i in marks.size():
		marks[i].restore(s.marks[i])
	for i in mechs.size():
		mechs[i].restore(s.mechs[i])
		mechs[i].step(0.0, false)
	for f in floats:
		_apply_float(f)
	for i in sun_beams.size():
		sun_beams[i].warm_t = s.beams[i]
		sun_beams[i].update_sun(0.0, light_system.sun_dir)


# ------------------------------------------------------------------ builders
## A Noon Mark on a surface. pos is room-local (or local to opts.parent), n the surface
## normal. opts: mode ("latch"/"held"), glyph, radio, sun_only, up (glyph's up direction),
## parent (a body to ride on, e.g. a float's deck).
func mark(pos: Vector3, n: Vector3, size: Vector2, targets := [], opts := {}) -> Mark:
	var m := Mark.new()
	m.size = size
	m.targets = targets
	m.mode = opts.get("mode", "latch")
	m.glyph = opts.get("glyph", "")
	m.radio = opts.get("radio", "")
	m.sun_only = opts.get("sun_only", false)
	n = n.normalized()
	var hint: Vector3 = opts.get("up", Vector3.FORWARD if absf(n.y) > 0.7 else Vector3.UP)
	var z := -(hint - n * hint.dot(n)).normalized()
	var x := n.cross(z).normalized()
	var parent: Node3D = opts.get("parent", null)
	if parent:
		m.transform = Transform3D(Basis(x, n, z), pos)
		parent.add_child(m)
	else:
		m.transform = Transform3D(Basis(x, n, z), at(pos))
		add_child(m)
	marks.append(m)
	return m


func mech(glyph := "", states := {}, state := "", travel := 1.2) -> Mechanism:
	var m := Mechanism.new()
	m.glyph = glyph
	m.states = states
	m.state = state
	m.travel_time = travel
	add_child(m)
	mechs.append(m)
	return m


## A moving box body driven by `m` (top-centred at `top`, room-local). glyph_face: the
## outward normal of the face that carries the mechanism's glyph (ZERO for none).
func mech_block(m: Mechanism, top: Vector3, size: Vector3, style := "stone", glyph_face := Vector3.ZERO, layer := LightSystem.L_WORLD) -> AnimatableBody3D:
	var b := AnimatableBody3D.new()
	b.sync_to_physics = true
	b.collision_layer = layer
	b.collision_mask = 0
	b.position = at(top) - Vector3(0, size.y * 0.5, 0)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	b.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = _moving_mat(style)
	mi.set_instance_shader_parameter("top_y", 1000.0)
	b.add_child(mi)
	if glyph_face != Vector3.ZERO and m.glyph != "":
		glyph_on(b, m.glyph, glyph_face, size)
	geo.add_child(b)
	m.add_body(b)
	return b


## Engrave a glyph on the face of a box body (face = outward axis-aligned normal).
func glyph_on(b: Node3D, text: String, face: Vector3, size: Vector3) -> void:
	var l := Label3D.new()
	l.text = text
	l.font_size = 96
	l.pixel_size = 0.006
	l.modulate = Color(1.0, 0.78, 0.4)
	l.outline_size = 8
	l.outline_modulate = Color(0.1, 0.06, 0.03)
	l.shaded = false
	l.double_sided = false
	var fz := face.normalized()
	var up := Vector3.FORWARD if absf(fz.y) > 0.7 else Vector3.UP
	var fy := (up - fz * up.dot(fz)).normalized()
	var fx := fy.cross(fz).normalized()
	var off := Vector3(fz.x * (size.x * 0.5 + 0.02), fz.y * (size.y * 0.5 + 0.02), fz.z * (size.z * 0.5 + 0.02))
	l.transform = Transform3D(Basis(fx, fy, fz), off)
	b.add_child(l)


## A gate: a stone slab that slides up (by `rise`) when opened.
func gate(glyph: String, top: Vector3, size: Vector3, rise: float, glyph_face := Vector3.BACK, travel := 1.2) -> Mechanism:
	var m := mech(glyph, {"closed": Vector3.ZERO, "open": Vector3(0, rise, 0)}, "closed", travel)
	mech_block(m, top, size, "slate", glyph_face)
	return m


## A lift: a pillar that rises by `rise` (its top flush with the floor when down).
func lift(glyph: String, top: Vector3, size: Vector3, rise: float, travel := 1.4, style := "marble") -> Mechanism:
	var m := mech(glyph, {"down": Vector3.ZERO, "up": Vector3(0, rise, 0)}, "down", travel)
	mech_block(m, top, size, style, Vector3.UP)
	return m


## Water that a mechanism raises and lowers (a hazard: it drowns, catches shadows red,
## lets light through). `top` is its surface at offset 0 (room-local).
func mech_water(m: Mechanism, top: Vector3, size: Vector2, depth := 8.0) -> AnimatableBody3D:
	var b := AnimatableBody3D.new()
	b.sync_to_physics = true
	b.collision_layer = LightSystem.L_HAZARD
	b.collision_mask = 0
	b.add_to_group("hazard")
	b.position = at(top) - Vector3(0, depth * 0.5, 0)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(size.x, depth, size.y)
	cs.shape = bs
	b.add_child(cs)
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = size
	mi.mesh = pm
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/water.gdshader")
	sm.set_shader_parameter("deep", Color(0.02, 0.07, 0.09))
	sm.set_shader_parameter("shallow", Color(0.12, 0.3, 0.32))
	sm.set_shader_parameter("noise_tex", Fx.noise_tex())
	mi.material_override = sm
	mi.position = Vector3(0, depth * 0.5, 0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	b.add_child(mi)
	var side := MeshInstance3D.new()
	var sb := BoxMesh.new()
	sb.size = Vector3(size.x - 0.02, depth - 0.02, size.y - 0.02)
	side.mesh = sb
	var wm := StandardMaterial3D.new()
	wm.albedo_color = Color(0.05, 0.16, 0.18, 0.75)
	wm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	wm.roughness = 0.1
	side.material_override = wm
	side.position = Vector3(0, -0.01, 0)
	side.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	b.add_child(side)
	geo.add_child(b)
	m.add_body(b)
	return b


## A float: a wooden deck (size x size) with a grate well in the middle, riding the water of
## body `i` of mechanism `m`. Its deck sits at max(water + 0.3, rest_y). Returns the deck body
## (parent marks to it). center / rest_y / w0 are room-local; w0 = water surface at offset 0.
func float_(m: Mechanism, i: int, w0: float, center: Vector3, rest_y: float, size := 4.6, well := 1.6) -> AnimatableBody3D:
	var deck := AnimatableBody3D.new()
	deck.sync_to_physics = true
	deck.collision_layer = LightSystem.L_WORLD
	deck.collision_mask = 0
	var t := 0.4
	var side := (size - well) * 0.5
	for r in [Rect2(-size * 0.5, -size * 0.5, size, side), Rect2(-size * 0.5, well * 0.5, size, side),
			Rect2(-size * 0.5, -well * 0.5, side, well), Rect2(well * 0.5, -well * 0.5, side, well)]:
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(r.size.x, t, r.size.y)
		cs.shape = bs
		cs.position = Vector3(r.get_center().x, -t * 0.5, r.get_center().y)
		deck.add_child(cs)
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = bs.size
		mi.mesh = bm
		mi.material_override = _moving_mat("wood")
		mi.set_instance_shader_parameter("top_y", 1000.0)
		mi.position = cs.position
		deck.add_child(mi)
	var gw := AnimatableBody3D.new()
	gw.sync_to_physics = true
	gw.collision_layer = LightSystem.L_GRATE
	gw.collision_mask = 0
	var gcs := CollisionShape3D.new()
	var gbs := BoxShape3D.new()
	gbs.size = Vector3(well, 0.2, well)
	gcs.shape = gbs
	gcs.position = Vector3(0, -0.1, 0)
	gw.add_child(gcs)
	var gmi := MeshInstance3D.new()
	var gbm := BoxMesh.new()
	gbm.size = gbs.size
	gmi.mesh = gbm
	gmi.material_override = _grate_mat()
	gmi.position = gcs.position
	gw.add_child(gmi)
	geo.add_child(deck)
	geo.add_child(gw)
	var c := at(center)
	var f := {"deck": deck, "well": gw, "m": m, "i": i, "w0": org.y + w0, "rest": org.y + rest_y, "x": c.x, "z": c.z}
	floats.append(f)
	_apply_float(f)
	return deck


func _apply_float(f: Dictionary) -> void:
	var w: float = f.w0 + (f.m as Mechanism).lift_of(f.i)
	var y := maxf(w + 0.3, f.rest)
	var p := Vector3(f.x, y, f.z)
	(f.deck as Node3D).position = p
	(f.well as Node3D).position = p


## A mirror that only shines while its probe point sees the sky (a shutter can cover it).
## box: (half_w, half_h) for a sheet of light instead of a cylinder.
func sun_mirror_beam(origin: Vector3, dir: Vector3, length: float, radius: float, probe := Vector3.ZERO, box := Vector2.ZERO) -> Beam:
	var b := Beam.new()
	b.show_mirror = false
	b.dir = dir
	b.length = length
	b.radius = radius
	b.occlude = true
	b.needs_sun = true
	b.sun_probe = probe
	if box != Vector2.ZERO:
		b.shape = "box"
		b.half_w = box.x
		b.half_h = box.y
	b.position = at(origin)
	add_child(b)
	sun_beams.append(b)
	return b


## An always-on box (sheet) beam.
func sheet_beam(origin: Vector3, dir: Vector3, length: float, half_w: float, half_h: float) -> Beam:
	var b := Beam.new()
	b.show_mirror = false
	b.dir = dir
	b.length = length
	b.radius = maxf(half_w, half_h)
	b.occlude = true
	b.shape = "box"
	b.half_w = half_w
	b.half_h = half_h
	b.position = at(origin)
	add_child(b)
	return b
