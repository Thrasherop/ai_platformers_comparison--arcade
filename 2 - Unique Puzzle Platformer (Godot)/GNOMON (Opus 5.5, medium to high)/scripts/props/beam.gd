class_name Beam
extends Node3D
## Sunlight bent by a brass mirror: a cylinder of light with its own direction.
## Inside it, the beam owns your shadow.
## Book II options (all off by default): `occlude` (stone cuts it), `shape = "box"` (a sheet
## of light, half_w across and half_h up), `needs_sun` (only shines once its mirror has been
## in sunlight for `warm` seconds; goes dark the moment it's shaded).

var dir := Vector3.UP
var length := 12.0
var radius := 1.4
var strength := 2.0
var active := true
var shadow_range := 42.0      # how far this light throws a crisp shadow
var show_mirror := true
var sweep_speed := 0.0        # rad/s around +Y: a turning mirror
var sweep_arc := 0.0          # >0: swing back and forth +-arc (radians) instead of a full turn
var base_dir := Vector3.ZERO
var occlude := false          # Book II: stone cuts the beam (both the light and the visible shaft)
var lit_length := -1.0        # occlude: distance to the first thing that stops the light
var shape := "cylinder"       # "cylinder" | "box"
var half_w := 1.0             # box: half width (along dir x UP)
var half_h := 1.0             # box: half height (perpendicular to dir and the width)
var needs_sun := false
var warm := 0.4
var warm_t := 0.0
var sun_probe := Vector3.ZERO # needs_sun: offset from the origin of the point that must see the sky
var shaft: MeshInstance3D
var _mat: ShaderMaterial
var _base_intensity := 0.3


func _ready() -> void:
	add_to_group("beam")
	dir = dir.normalized()
	base_dir = dir
	# visual shaft
	shaft = MeshInstance3D.new()
	_mat = ShaderMaterial.new()
	if shape == "box":
		var bx := BoxMesh.new()
		bx.size = Vector3(half_w * 2.0, length, half_h * 2.0)
		shaft.mesh = bx
		_mat.shader = load("res://shaders/beam_sheet.gdshader")
		_mat.set_shader_parameter("beam_length", length)
		_base_intensity = 0.1
	else:
		var cm := CylinderMesh.new()
		cm.top_radius = radius
		cm.bottom_radius = radius
		cm.height = length
		cm.cap_top = false
		cm.cap_bottom = false
		cm.radial_segments = 24
		shaft.mesh = cm
		_mat.shader = load("res://shaders/beam.gdshader")
		_base_intensity = clampf(0.45 / radius, 0.06, 0.3)
	_mat.set_shader_parameter("intensity", _base_intensity)
	_mat.set_shader_parameter("color", Color(1.0, 0.9, 0.6))
	_mat.set_shader_parameter("noise_tex", Fx.noise_tex())
	shaft.material_override = _mat
	shaft.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(shaft)
	_place_shaft(length)
	if needs_sun:
		active = false
		_mat.set_shader_parameter("intensity", 0.0)
	if not show_mirror:
		return
	# brass mirror disc at the source
	var b := ShadowMarker._basis_from_up(dir)
	var mirror := MeshInstance3D.new()
	var mm := CylinderMesh.new()
	mm.top_radius = radius * 1.05
	mm.bottom_radius = radius * 1.1
	mm.height = 0.12
	mirror.mesh = mm
	var bm := StandardMaterial3D.new()
	bm.albedo_color = Color(0.85, 0.65, 0.35)
	bm.metallic = 1.0
	bm.roughness = 0.08
	bm.emission_enabled = true
	bm.emission = Color(1.0, 0.8, 0.5)
	bm.emission_energy_multiplier = 0.35
	mirror.material_override = bm
	mirror.transform = Transform3D(b, dir * 0.06)
	add_child(mirror)
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.85, 0.6)
	l.light_energy = 1.5
	l.omni_range = radius * 3.0
	l.position = dir * 1.0
	add_child(l)


## Cross-section axes: right = dir x UP, up = right x dir.
func axes() -> Array:
	var r := dir.cross(Vector3.UP)
	if r.length() < 0.01:
		r = dir.cross(Vector3.FORWARD)
	r = r.normalized()
	return [r, r.cross(dir).normalized()]


func _place_shaft(d: float) -> void:
	var b: Basis
	if shape == "box":
		var ax := axes()
		b = Basis(ax[0], dir, ax[1])
	else:
		b = ShadowMarker._basis_from_up(dir)
	shaft.transform = Transform3D(Basis(b.x, b.y * (d / length), b.z), dir * d * 0.5)


func _physics_process(_d: float) -> void:
	if sweep_speed != 0.0:
		var t: float = Game.level.level_time if Game.level else 0.0
		var ang := sin(t * sweep_speed) * sweep_arc if sweep_arc > 0.0 else t * sweep_speed
		dir = base_dir.rotated(Vector3.UP, ang)
		_place_shaft(length)
	if occlude:
		_trim_shaft()


## occlude: end the visible shaft where the light meets stone (grates and paper let it on).
func _trim_shaft() -> void:
	var from := global_position
	var q := PhysicsRayQueryParameters3D.create(from, from + dir * length, LightSystem.LIGHT_MASK)
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	var d := length if hit.is_empty() else from.distance_to(hit.position)
	if absf(d - lit_length) < 0.01:
		return
	lit_length = d
	_place_shaft(d)


## needs_sun: called once per physics tick by the level (deterministic).
func update_sun(dt: float, sun_dir: Vector3) -> void:
	if not needs_sun:
		return
	var p := global_position + sun_probe
	var q := PhysicsRayQueryParameters3D.create(p, p - sun_dir * 400.0, LightSystem.LIGHT_MASK)
	var lit := get_world_3d().direct_space_state.intersect_ray(q).is_empty()
	warm_t = warm_t + dt if lit else 0.0
	active = lit and warm_t >= warm
	_mat.set_shader_parameter("intensity", _base_intensity * clampf(warm_t / warm, 0.0, 1.0))


func beam_dir() -> Vector3:
	return dir


func contains(p: Vector3) -> bool:
	var o := global_position
	var d := p - o
	var t := d.dot(dir)
	if t < (-radius if sweep_speed != 0.0 else -0.2) or t > length:
		return false
	if shape == "box":
		var ax := axes()
		if absf(d.dot(ax[0])) > half_w or absf(d.dot(ax[1])) > half_h:
			return false
	else:
		var radial := (d - dir * t).length()
		if radial > radius:
			return false
	if occlude and t > 0.05:
		# lit only if nothing solid stands between the point and the mirror's plane
		var q := PhysicsRayQueryParameters3D.create(p, p - dir * t, LightSystem.LIGHT_MASK)
		if not get_world_3d().direct_space_state.intersect_ray(q).is_empty():
			return false
	return true
