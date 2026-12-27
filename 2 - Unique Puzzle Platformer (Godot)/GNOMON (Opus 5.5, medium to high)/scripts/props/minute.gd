class_name Minute
extends Area3D
## A Stray Minute: optional collectible, a little brass minute-mark that ticks.

var id := ""
var collected_before := false
var spin: Node3D
var hand: MeshInstance3D
var _t := 0.0


func _ready() -> void:
	collision_layer = LightSystem.L_TRIGGER
	collision_mask = LightSystem.L_PLAYER
	var cs := CollisionShape3D.new()
	var s := SphereShape3D.new()
	s.radius = 0.7
	cs.shape = s
	add_child(cs)
	spin = Node3D.new()
	add_child(spin)
	var mat := StandardMaterial3D.new()
	mat.metallic = 1.0
	mat.roughness = 0.25
	mat.emission_enabled = true
	mat.emission_energy_multiplier = 0.8
	if collected_before:
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.albedo_color = Color(0.5, 0.6, 0.85, 0.45)
		mat.emission = Color(0.3, 0.4, 0.7)
	else:
		mat.albedo_color = Color(0.95, 0.7, 0.3)
		mat.emission = Color(1.0, 0.6, 0.2)
	var torus := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.28
	tm.outer_radius = 0.36
	torus.mesh = tm
	torus.rotation.x = PI / 2
	torus.material_override = mat
	spin.add_child(torus)
	hand = MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.05, 0.26, 0.05)
	hand.mesh = bm
	hand.material_override = mat
	var hp := Node3D.new()
	spin.add_child(hp)
	hp.add_child(hand)
	hand.position.y = 0.11
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.7, 0.35)
	l.light_energy = 0.8
	l.omni_range = 2.5
	add_child(l)
	body_entered.connect(_on_body)


func _process(delta: float) -> void:
	_t += delta
	spin.rotation.y += delta * 1.2
	spin.position.y = sin(_t * 1.7) * 0.1
	hand.get_parent().rotation.z = -floorf(_t) * TAU / 12.0


func _on_body(b: Node) -> void:
	if b is Player and (b as Player).alive:
		Sfx.play("minute", -3.0)
		Fx.burst(global_position, Color(1.0, 0.75, 0.35), 30, 4.0)
		Game.on_minute(id)
		queue_free()
