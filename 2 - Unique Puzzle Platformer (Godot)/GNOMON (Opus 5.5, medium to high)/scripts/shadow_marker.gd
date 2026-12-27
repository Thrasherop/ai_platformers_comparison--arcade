class_name ShadowMarker
extends Node3D
## Visualises the player's cast shadow: a silhouette decal projected along the real
## light direction plus a crisp landing ring whose colour encodes cast state.

const C_READY := Color(1.0, 0.78, 0.32)
const C_EMPTY := Color(0.55, 0.62, 0.75)
const C_BAD := Color(0.45, 0.45, 0.45)
const C_HAZARD := Color(1.0, 0.22, 0.18)

var decal: Decal
var ring: MeshInstance3D
var dot: MeshInstance3D
var ray_line: MeshInstance3D
var ring_mat: StandardMaterial3D
var line_mat: StandardMaterial3D
var imesh: ImmediateMesh
var _t := 0.0


static func silhouette_image(w := 96, h := 128, outline := false) -> Image:
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	# triangle: vertical edge on the left, hypotenuse down to the right. y=0 top.
	var ax := 0.18 * w
	var bx := 0.86 * w
	var top := 0.06 * h
	var bot := 0.94 * h
	var eye := Vector2(0.33 * w, 0.3 * h)
	for y in h:
		for x in w:
			var fy := (y - top) / (bot - top)             # 0 top, 1 bottom
			var right := ax + (bx - ax) * fy
			var inside_d := minf(minf(x - ax, right - x), minf(y - top, bot - y))
			var a := clampf(inside_d / 2.5, 0.0, 1.0)
			if fy < 0.0 or fy > 1.0:
				a = 0.0
			var ed := Vector2(x, y).distance_to(eye) - 0.075 * w
			if ed < 0.0:
				a = 0.0 if not outline else a
			elif ed < 2.0:
				a *= ed / 2.0
			if outline:
				a = a * clampf(1.0 - inside_d / 4.0, 0.0, 1.0)
			img.set_pixel(x, y, Color(1, 1, 1, a))
	return img


func _ready() -> void:
	top_level = true
	decal = Decal.new()
	decal.size = Vector3(0.9, 2.5, 1.2)
	decal.texture_albedo = ImageTexture.create_from_image(silhouette_image())
	decal.modulate = Color(0.02, 0.02, 0.05, 0.8)
	decal.albedo_mix = 1.0
	decal.upper_fade = 0.15
	decal.lower_fade = 0.15
	decal.cull_mask = 1
	add_child(decal)

	ring = MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.34
	tm.outer_radius = 0.43
	tm.rings = 32
	tm.ring_segments = 6
	ring.mesh = tm
	ring.scale = Vector3(1, 0.25, 1)
	ring_mat = StandardMaterial3D.new()
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.albedo_color = C_READY
	ring_mat.emission_enabled = true
	ring_mat.emission = C_READY
	ring_mat.emission_energy_multiplier = 2.0
	ring_mat.no_depth_test = false
	ring_mat.render_priority = 2
	ring.material_override = ring_mat
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ring)

	dot = MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.07
	sm.height = 0.14
	dot.mesh = sm
	dot.material_override = ring_mat
	dot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(dot)

	imesh = ImmediateMesh.new()
	ray_line = MeshInstance3D.new()
	ray_line.mesh = imesh
	line_mat = StandardMaterial3D.new()
	line_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	line_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	line_mat.vertex_color_use_as_albedo = true
	ray_line.material_override = line_mat
	ray_line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ray_line)


func update_from(p: Player, delta: float) -> void:
	_t += delta
	var sh := p.shadow
	imesh.clear_surfaces()
	if not p.alive or sh.is_empty():
		visible = false
		return
	if sh.get("kind", "none") == "none" or not sh.has("point"):
		# the shadow falls into nothing: still show which way the light throws it
		visible = true
		decal.visible = false
		ring.visible = false
		dot.visible = false
		var ld: Vector3 = p.light.get("dir", Vector3.DOWN)
		var f0 := p.center()
		imesh.surface_begin(Mesh.PRIMITIVE_LINES, line_mat)
		for i in 10:
			if i % 2 == 1:
				continue
			imesh.surface_set_color(Color(C_BAD, 0.35 * (1.0 - i / 10.0)))
			imesh.surface_add_vertex(f0 + ld * (i * 0.6))
			imesh.surface_set_color(Color(C_BAD, 0.35 * (1.0 - (i + 1) / 10.0)))
			imesh.surface_add_vertex(f0 + ld * ((i + 1) * 0.6))
		imesh.surface_end()
		return
	decal.visible = true
	ring.visible = true
	visible = true
	var pt: Vector3 = sh.point
	var n: Vector3 = sh.normal
	var valid: bool = sh.get("valid", false)
	var dir: Vector3 = p.light.dir
	var col: Color
	if sh.kind == "hazard":
		col = C_HAZARD
	elif not valid:
		col = C_BAD
	elif p.charge:
		col = C_READY
	else:
		col = C_EMPTY
	var land: Vector3 = sh.arrival if valid else pt
	# ring sits on the surface, aligned to its normal
	var up := n if valid and sh.kind != "cloth" else n
	if valid and sh.kind == "cloth":
		up = Vector3.UP
	var b := _basis_from_up(up)
	var pulse := 1.0 + (0.08 * sin(_t * 9.0) if valid and p.charge else 0.0)
	var ring_pos := land + up * 0.04 if valid else pt + n * 0.04
	if valid and sh.kind == "cloth" and absf(n.y) > LightSystem.FLOOR_NORMAL:
		# flat paper: the arrival is on its far side, hidden by the paper. Mark the spot on
		# the side the shadow comes from (the top if you'll drop through, the underside if
		# you'll rise onto it).
		ring_pos = pt + Vector3.UP * (0.04 if dir.y < 0.0 else -0.04)
	ring.global_transform = Transform3D(b.scaled(Vector3(pulse, 0.25, pulse)), ring_pos)
	dot.global_position = ring_pos
	dot.visible = valid
	var a := 0.95 if valid else 0.45
	ring_mat.albedo_color = Color(col, a)
	ring_mat.emission = col
	ring_mat.emission_energy_multiplier = 2.5 if (valid and p.charge) else 0.6
	# silhouette decal: project along the light
	var y_axis := -dir
	var tex_up := Vector3.UP - dir * Vector3.UP.dot(dir)
	if tex_up.length() < 0.05:
		tex_up = Vector3(-sin(p.facing_yaw), 0, -cos(p.facing_yaw))
	tex_up = tex_up.normalized()
	var z_axis := -tex_up
	var x_axis := y_axis.cross(z_axis).normalized()
	z_axis = x_axis.cross(y_axis).normalized()
	# Decal center: push back toward the light so the projection box straddles the surface.
	var dpos := pt - dir * 0.2
	decal.global_transform = Transform3D(Basis(x_axis, y_axis, z_axis), dpos)
	decal.modulate = Color(0.02, 0.02, 0.06, 0.78 if p.light.kind != "lamp" else 0.7)
	# faint light-ray line from player to shadow (helps aiming, especially at low sun)
	var c0 := Color(col, 0.0)
	var c1 := Color(col, 0.28 if valid else 0.1)
	if valid and pt.y < p.global_position.y - 2.5:
		# the shadow lies far below (through a grate, say), usually out of frame: let the
		# thread show from the gnomon down, so "it's down there" reads at a glance
		c0 = Color(col, 0.5)
		c1 = Color(col, 0.6)
	imesh.surface_begin(Mesh.PRIMITIVE_LINES, line_mat)
	var from := p.center()
	var segs := 24
	for i in segs:
		if i % 2 == 1:
			continue
		var t0 := float(i) / segs
		var t1 := float(i + 1) / segs
		imesh.surface_set_color(c0.lerp(c1, t0))
		imesh.surface_add_vertex(from.lerp(pt, t0))
		imesh.surface_set_color(c0.lerp(c1, t1))
		imesh.surface_add_vertex(from.lerp(pt, t1))
	imesh.surface_end()


static func _basis_from_up(up: Vector3) -> Basis:
	up = up.normalized()
	var ref := Vector3.FORWARD if absf(up.dot(Vector3.FORWARD)) < 0.95 else Vector3.RIGHT
	var x := ref.cross(up).normalized()
	var z := x.cross(up).normalized()
	return Basis(x, up, z)
