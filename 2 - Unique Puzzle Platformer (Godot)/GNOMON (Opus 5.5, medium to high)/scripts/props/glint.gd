class_name Glint
extends Area3D
## A mote of sunlight. Touching it refreshes your Cast (only consumed if you need it).

const RESPAWN := 2.4

var core: MeshInstance3D
var halo: MeshInstance3D
var light: OmniLight3D
var _t := randf() * 10.0
var radius := 0.65


func _ready() -> void:
	collision_layer = LightSystem.L_TRIGGER
	collision_mask = LightSystem.L_PLAYER
	monitoring = true
	var cs := CollisionShape3D.new()
	var s := SphereShape3D.new()
	s.radius = radius
	cs.shape = s
	add_child(cs)
	var sh: Shader = load("res://shaders/glint.gdshader")
	core = MeshInstance3D.new()
	var m := SphereMesh.new()
	m.radius = 0.16
	m.height = 0.32
	core.mesh = m
	var cm := ShaderMaterial.new()
	cm.shader = sh
	cm.set_shader_parameter("strength", 2.0)
	core.material_override = cm
	core.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(core)
	halo = MeshInstance3D.new()
	var hm := SphereMesh.new()
	hm.radius = 0.42
	hm.height = 0.84
	halo.mesh = hm
	var hmat := ShaderMaterial.new()
	hmat.shader = sh
	hmat.set_shader_parameter("strength", 0.35)
	halo.material_override = hmat
	halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(halo)
	light = OmniLight3D.new()
	light.light_color = Color(1.0, 0.82, 0.45)
	light.light_energy = 1.2
	light.omni_range = 3.0
	add_child(light)
	add_to_group("glint")


func _process(delta: float) -> void:
	_t += delta
	core.position.y = sin(_t * 2.0) * 0.08
	halo.position.y = core.position.y
	halo.scale = Vector3.ONE * (1.0 + sin(_t * 5.0) * 0.08)


func _physics_process(_d: float) -> void:
	if not visible:
		return
	for b in get_overlapping_bodies():
		# re-check the real distance: on the frame of a Cast the physics overlap is still stale
		if b is Player and (b as Player).alive and (b as Player).center().distance_to(global_position) < radius + 0.55 and (b as Player).refill():
			_consume()
			return


func _consume() -> void:
	visible = false
	Sfx.play("glint", -4.0)
	Music.glint_note()
	Fx.burst(global_position, Color(1.0, 0.85, 0.4), 18, 3.0)
	get_tree().create_timer(RESPAWN, false).timeout.connect(reset)


func reset() -> void:
	if is_inside_tree():
		visible = true
