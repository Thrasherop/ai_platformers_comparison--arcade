class_name Comma
extends Node3D
## How the player looks: squash, lean, trail, landing shadow, puffs.

var pl: Player
var body: Node3D
var mats: Array[ShaderMaterial] = []
var sq := 0.0; var sqv := 0.0
var yaw := 0.0
var lean := Vector2.ZERO
var trail: Array[MeshInstance3D] = []
var trail_mat: ShaderMaterial
var copy_mat: ShaderMaterial
var shadow: MeshInstance3D
var ring: MeshInstance3D
var hop := 0.0
var inkc := 1.0
var full := Color(); var empty := Color()
var ghost := false
var teach := true                 ## show the bead, the dots and the cap; off once the player has it
var bead: MeshInstance3D          ## the top of your line: let go here
var dots: Array[MeshInstance3D] = []
var cap: MeshInstance3D           ## how high it will throw you

func setup(p: Player) -> void:
	pl = p; top_level = true
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	body = Look.model("comma"); add_child(body)
	full = Look.c("ink") if Look.ink_emit == 0.0 else Color("f4f6ff"); empty = Look.c("fog").lerp(Look.c("ink"), .35)
	if ghost: full = Look.pale(); empty = full
	for m in body.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var sm = m.mesh.surface_get_material(i)
			if sm and sm.resource_name == "ink":
				var im := Look.paper_mat(full); m.set_surface_override_material(i, im); mats.append(im)
			elif Look.ink_emit > 0.0:
				var bm := StandardMaterial3D.new(); bm.albedo_color = Color("0a0c22"); m.set_surface_override_material(i, bm)
	trail_mat = ShaderMaterial.new(); trail_mat.shader = preload("res://shaders/ink.gdshader"); trail_mat.set_shader_parameter("total", 1000.0)
	copy_mat = trail_mat.duplicate(); copy_mat.set_shader_parameter("col", Look.copy_col); copy_mat.set_shader_parameter("emit", Look.ink_emit * .6)
	shadow = _disc(.42, Look.c("ink"), .5); ring = _disc(.62, Look.c("accent"), .9, true)
	_make_marks()
	pl.landed.connect(func(s): sqv = -clampf(s * .35, 1.5, 9.0); puff(int(clampf(s * .5, 3, 12))))
	pl.jumped.connect(func(): sqv = 6.0; puff(4))
	pl.kept.connect(func(): sqv = 8.0; puff(8, Look.c("accent")))
	pl.let_go.connect(func(j): if j: sqv = 9.0; puff(clampi(int(pl.vel.y * .9), 6, 26), Look.c("accent")))
	pl.died.connect(func(): puff(26, Look.cross_col); body.visible = false)

func _disc(r: float, c: Color, a: float, hollow := false) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	if hollow:
		var t := TorusMesh.new(); t.inner_radius = r - .05; t.outer_radius = r; m.mesh = t
	else:
		var d := CylinderMesh.new(); d.top_radius = r; d.bottom_radius = r; d.height = .01; m.mesh = d
	var s := StandardMaterial3D.new(); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.albedo_color = Color(c, a); s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.disable_fog = true
	m.material_override = s; m.top_level = true; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(m)
	return m

func puff(n: int, col := Color(0, 0, 0, 0)) -> void:
	var g := CPUParticles3D.new()
	g.emitting = false; g.one_shot = true; g.explosiveness = .95; g.amount = n; g.lifetime = .45
	var b := BoxMesh.new(); b.size = Vector3.ONE * .11; g.mesh = b
	var m := StandardMaterial3D.new(); m.albedo_color = col if col.a > 0 else Look.c("ink").lerp(Look.c("paper"), .3); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	g.material_override = m
	g.direction = Vector3.UP; g.spread = 80; g.initial_velocity_min = 1.5; g.initial_velocity_max = 5.5; g.gravity = Vector3(0, -12, 0); g.scale_amount_min = .4; g.scale_amount_max = 1.3
	g.angular_velocity_min = -300; g.angular_velocity_max = 300
	pl.level.add_child(g); g.global_position = pl.global_position + Vector3.UP * .3; g.emitting = true
	get_tree().create_timer(1.0).timeout.connect(g.queue_free)

func revive() -> void:
	body.visible = true; sq = -.5; sqv = 5.0

func _process(dt: float) -> void:
	var pos := pl.get_global_transform_interpolated().origin
	global_position = pos
	var hv := Vector3(pl.vel.x, 0, pl.vel.z)
	if hv.length() > .8: yaw = lerp_angle(yaw, atan2(hv.x, hv.z), 1 - exp(-16 * dt))
	sqv += (-sq * 260.0 - sqv * 17.0) * dt; sq = clampf(sq + sqv * dt, -.5, .6)
	var s := sq + (clampf(absf(pl.vel.y) * .011, 0, .28) if not pl.grounded else 0.0)
	hop = hop + dt * hv.length() * 1.5 if pl.grounded and hv.length() > 1 else 0.0
	body.position.y = absf(sin(hop)) * .22 + .06
	var fw := hv.length() / 9.0
	lean = lean.lerp(Vector2(clampf(fw, 0, 1.6) * .22, 0), 1 - exp(-10 * dt))
	if pl.line: lean.x = lerpf(lean.x, -.5, 1 - exp(-12 * dt))
	body.scale = Vector3(1 - s * .45, 1 + s, 1 - s * .45)
	rotation = Vector3(lean.x, yaw, sin(hop) * .07)
	inkc = move_toward(inkc, 1.0 if pl.ink > 0 else 0.0, dt * 7)
	for m in mats:
		m.set_shader_parameter("base", empty.lerp(full, inkc)); m.set_shader_parameter("emit", (.5 if Look.ink_emit > 0 else .0) * inkc)
	# landing marker
	var sp := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(pos + Vector3.UP * .4, pos + Vector3.DOWN * 60, 1)
	var h := sp.intersect_ray(q)
	var has := not h.is_empty() and not pl.dead
	shadow.visible = has; ring.visible = has and not pl.grounded
	if has:
		var y: float = h.position.y; var d := pos.y - y
		shadow.global_position = Vector3(pos.x, y + .02, pos.z); ring.global_position = Vector3(pos.x, y + .04, pos.z)
		shadow.scale = Vector3.ONE * clampf(1.1 - d * .03, .5, 1.1); ring.scale = Vector3.ONE * (1.0 + clampf(d * .03, 0, .6))
	_trail(); _marks(dt)

## A bead at the top of the line, and dots up to the height it will throw you.
func _make_marks() -> void:
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Look.c("accent"); m.disable_fog = true
	var mk := func(mesh: Mesh) -> MeshInstance3D:
		var i := MeshInstance3D.new(); i.mesh = mesh; i.material_override = m; i.top_level = true; i.visible = false
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(i); return i
	var s := SphereMesh.new(); s.radius = .24; s.height = .48; s.radial_segments = 12; s.rings = 6; bead = mk.call(s)
	var d := SphereMesh.new(); d.radius = .07; d.height = .14; d.radial_segments = 6; d.rings = 3
	for k in 22: dots.append(mk.call(d))
	var t := TorusMesh.new(); t.inner_radius = .42; t.outer_radius = .54; cap = mk.call(t)

func _marks(dt: float) -> void:
	var at := Vector3.ZERO; var v := 0.0
	if not teach: pass
	elif pl.line and pl.top_s >= 0.0 and (pl.top_s - pl.ls) * pl.ldir > -.001:
		at = pl.line.pos_at(pl.top_s, pl.lxi); v = pl.throw_v
	elif not pl.line and not pl.grounded and not pl.dead and pl.ink > 0 and pl.vel.y < -4.0:
		at = pl.tp[pl.dep] if pl.dep < pl.tp.size() else Vector3.ZERO
		for k in range(pl.dep, pl.tp.size()): if pl.tp[k].y > at.y: at = pl.tp[k]
		if pl.t_anchor: at += pl.t_anchor.global_position
		if at.y - global_position.y > 1.6: v = Player.throw_of(-pl.vel.y)
	bead.visible = v > 0.0; cap.visible = bead.visible
	for d in dots: d.visible = false
	if v <= 0.0: return
	var h := v * v / (2.0 * Player.G_UP)
	var near := clampf(1.0 - bead.global_position.distance_to(global_position + Vector3.UP * .5) / 5.0, 0, 1) if pl.line else 0.0
	bead.global_position = at; bead.scale = Vector3.ONE * (1.0 + near * 1.1)
	cap.global_position = at + Vector3.UP * h
	for k in mini(dots.size(), int(h / .55)):
		dots[k].visible = true; dots[k].global_position = at + Vector3.UP * (.55 * (k + 1))

func _trail() -> void:
	var on := not pl.grounded and not pl.dead and pl.tp.size() - pl.dep > 2
	for t in trail: t.visible = false
	if not on: return
	var p := pl.tp.slice(pl.dep); var s := pl.ts.slice(pl.dep)
	p.append(global_position + Vector3.UP * .5 - (pl.t_anchor.global_position if pl.t_anchor else Vector3.ZERO)); s.append(pl.vel.length())
	var cum := PackedFloat32Array(); var L := 0.0
	for i in p.size():
		if i > 0: L += p[i].distance_to(p[i - 1])
		cum.append(L)
	var m := InkLine.build_tube(p, s, cum, 5, .8 if pl.ink > 0 else .22)
	trail_mat.set_shader_parameter("col", (full if ghost else (Look.ink_col if pl.ink > 0 else empty))); trail_mat.set_shader_parameter("emit", Look.ink_emit * .7 * float(pl.ink > 0))
	var off := pl.t_anchor.global_position if pl.t_anchor else Vector3.ZERO
	var xs: Array = [Transform3D.IDENTITY]
	if pl.ink > 0: xs.append_array(pl.level.copies(pl.tp[pl.dep] + off))
	while trail.size() < xs.size():
		var mi := MeshInstance3D.new(); mi.top_level = true; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		mi.material_override = trail_mat if trail.is_empty() else copy_mat; add_child(mi); trail.append(mi)
	for i in xs.size():
		trail[i].visible = true; trail[i].mesh = m; trail[i].global_transform = xs[i] * Transform3D(Basis.IDENTITY, off)
