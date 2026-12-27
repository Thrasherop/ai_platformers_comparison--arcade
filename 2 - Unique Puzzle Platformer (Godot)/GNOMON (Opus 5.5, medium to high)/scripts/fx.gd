class_name Fx
extends RefCounted
## Shared visual helpers: one-shot particle bursts, cached noise texture.

static var _noise: NoiseTexture2D
static var _particle_mat: StandardMaterial3D
static var _ink_mat: StandardMaterial3D


static func noise_tex() -> NoiseTexture2D:
	if _noise == null:
		var n := FastNoiseLite.new()
		n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		n.frequency = 0.012
		n.fractal_octaves = 4
		_noise = NoiseTexture2D.new()
		_noise.width = 256
		_noise.height = 256
		_noise.seamless = true
		_noise.noise = n
		_noise.generate_mipmaps = true
	return _noise


static func _root() -> Node:
	var ml := Engine.get_main_loop() as SceneTree
	if Game.level and Game.level.is_inside_tree():
		return Game.level
	return ml.current_scene


static func burst(pos: Vector3, color: Color, amount := 16, speed := 3.0, ink := false) -> void:
	var root := _root()
	if root == null:
		return
	var p := CPUParticles3D.new()
	p.one_shot = true
	p.emitting = false
	p.amount = amount
	p.lifetime = 0.7
	p.explosiveness = 0.95
	p.direction = Vector3.UP
	p.spread = 180.0
	p.initial_velocity_min = speed * 0.4
	p.initial_velocity_max = speed
	p.gravity = Vector3(0, -2.0 if not ink else 1.5, 0)
	p.damping_min = 2.0
	p.damping_max = 4.0
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.2
	var curve := Curve.new()
	curve.add_point(Vector2(0, 1))
	curve.add_point(Vector2(1, 0))
	p.scale_amount_curve = curve
	var m := QuadMesh.new()
	m.size = Vector2(0.14, 0.14)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.vertex_color_use_as_albedo = true
	if not ink:
		mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.material = mat
	p.mesh = m
	p.color = color
	root.add_child(p)
	p.global_position = pos
	p.emitting = true
	p.finished.connect(p.queue_free)


## Ink-smoke burst used for Cast departure/arrival.
static func ink(pos: Vector3) -> void:
	burst(pos + Vector3.UP * 0.5, Color(0.06, 0.05, 0.1, 0.85), 26, 3.2, true)
	burst(pos + Vector3.UP * 0.5, Color(1.0, 0.75, 0.4, 0.8), 10, 4.0, false)
