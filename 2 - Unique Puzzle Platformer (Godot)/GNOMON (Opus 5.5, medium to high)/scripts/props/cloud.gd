class_name Cloud
extends AnimatableBody3D
## A drifting cloud. It blocks sunlight (layer "cloud") but nothing collides with it.
## Moves along +X (local velocity) and wraps inside [wrap_min, wrap_max] on that axis.

var velocity_x := 3.0
var wrap_min := -80.0
var wrap_max := 80.0
var start_x := 0.0
var size := Vector3(14, 3, 10)


func _ready() -> void:
	collision_layer = LightSystem.L_CLOUD
	collision_mask = 0
	sync_to_physics = false
	start_x = position.x
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	add_child(cs)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(1, 1, 1)
	mat.roughness = 1.0
	mat.rim_enabled = true
	mat.rim = 0.6
	mat.backlight_enabled = true
	mat.backlight = Color(0.6, 0.6, 0.65)
	var rng := RandomNumberGenerator.new()
	rng.seed = int(absf(position.z * 13.0 + position.x * 7.0)) + 1
	for i in 7:
		var m := MeshInstance3D.new()
		var sm := SphereMesh.new()
		var r := rng.randf_range(0.28, 0.42) * minf(size.x, size.z)
		sm.radius = r
		sm.height = r * 2.0
		sm.radial_segments = 16
		sm.rings = 8
		m.mesh = sm
		m.material_override = mat
		m.position = Vector3(rng.randf_range(-0.35, 0.35) * size.x, rng.randf_range(-0.2, 0.3) * size.y, rng.randf_range(-0.3, 0.3) * size.z)
		m.scale = Vector3(1.0, size.y / (r * 2.0) * 1.2, 1.0)
		add_child(m)


func _physics_process(_d: float) -> void:
	var t: float = Game.level.level_time if Game.level else 0.0
	var span := wrap_max - wrap_min
	position.x = wrap_min + fposmod(start_x - wrap_min + velocity_x * t, span)
