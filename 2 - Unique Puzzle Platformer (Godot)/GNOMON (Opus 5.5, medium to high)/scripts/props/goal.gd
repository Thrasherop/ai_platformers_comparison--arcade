class_name Goal
extends Area3D
## The level's end: a great dial. Touching it keeps the hour.

signal reached
var done := false


func _ready() -> void:
	collision_layer = LightSystem.L_TRIGGER
	collision_mask = LightSystem.L_PLAYER
	var cs := CollisionShape3D.new()
	var s := CylinderShape3D.new()
	s.radius = 3.3
	s.height = 3.0
	cs.shape = s
	cs.position.y = 1.5
	add_child(cs)
	var m: Node3D = (load("res://assets/models/greatdial.glb") as PackedScene).instantiate()
	m.position.y = -0.24   # sunk into the floor: walk straight onto the dial
	add_child(m)
	# pillar of warm light to read the goal from afar
	var pillar := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 1.6
	cm.bottom_radius = 2.2
	cm.height = 60.0
	cm.cap_top = false
	cm.cap_bottom = false
	pillar.mesh = cm
	pillar.position.y = 30.0
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/beam_outer.gdshader")
	mat.set_shader_parameter("intensity", 0.22)
	mat.set_shader_parameter("noise_tex", Fx.noise_tex())
	pillar.material_override = mat
	pillar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(pillar)
	var l := OmniLight3D.new()
	l.light_color = Color(1, 0.8, 0.5)
	l.light_energy = 2.0
	l.omni_range = 8.0
	l.position.y = 2.0
	add_child(l)
	body_entered.connect(_on_body)


func _on_body(b: Node) -> void:
	if b is Player and not done and (b as Player).alive:
		done = true
		reached.emit()
