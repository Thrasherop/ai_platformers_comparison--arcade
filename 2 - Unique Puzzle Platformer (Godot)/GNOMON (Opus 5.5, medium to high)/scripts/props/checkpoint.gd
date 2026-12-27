class_name Checkpoint
extends Area3D
## An hour-stone. Touch it to set your respawn point.

var yaw := 0.0
var active := false
var level: Node
var glow: OmniLight3D
var model: Node3D
var index := 0


func _ready() -> void:
	add_to_group("checkpoint")
	collision_layer = LightSystem.L_TRIGGER
	collision_mask = LightSystem.L_PLAYER
	var cs := CollisionShape3D.new()
	var s := CylinderShape3D.new()
	s.radius = 3.0
	s.height = 3.0
	cs.shape = s
	cs.position.y = 1.2
	add_child(cs)
	model = (load("res://assets/models/hourstone.glb") as PackedScene).instantiate()
	model.scale = Vector3.ONE * 0.8
	add_child(model)
	var body := StaticBody3D.new()
	body.collision_layer = LightSystem.L_WORLD
	var bcs := CollisionShape3D.new()
	var bs := CylinderShape3D.new()
	bs.radius = 0.3
	bs.height = 0.75
	bcs.shape = bs
	bcs.position.y = 0.375
	body.add_child(bcs)
	add_child(body)
	glow = OmniLight3D.new()
	glow.light_color = Color(1.0, 0.75, 0.4)
	glow.light_energy = 0.0
	glow.omni_range = 4.0
	glow.position.y = 1.2
	add_child(glow)
	body_entered.connect(_on_body)


func _on_body(b: Node) -> void:
	if b is Player and not active and index >= level.checkpoint_index:
		activate(true)


func spawn_point() -> Vector3:
	# beside the stone (never behind it, where walking forward runs into it), on solid ground
	var right := Vector3(cos(yaw), 0, -sin(yaw))
	var fwd := Vector3(-sin(yaw), 0, -cos(yaw))
	var space := get_world_3d().direct_space_state
	for off in [right * 1.3, -right * 1.3, fwd * 1.3, -fwd * 1.3]:
		var p: Vector3 = global_position + off
		var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.6, p + Vector3.DOWN * 0.4, LightSystem.L_WORLD)
		var hit := space.intersect_ray(q)
		if hit and absf(hit.position.y - global_position.y) < 0.2:
			return p + Vector3.UP * 0.05
	return global_position + right * 1.3 + Vector3.UP * 0.05


func activate(with_fx: bool) -> void:
	for c in get_tree().get_nodes_in_group("checkpoint"):
		if c != self and c.active:
			c.deactivate()
	active = true
	level.set_respawn(spawn_point(), yaw, index)
	if level.has_method("on_checkpoint"):
		level.on_checkpoint(index)   # Book II: remember the puzzle state R will restore
	if with_fx:
		Sfx.play("checkpoint", -5.0)
		Fx.burst(global_position + Vector3.UP * 1.0, Color(1.0, 0.8, 0.45), 24, 3.5)
	create_tween().tween_property(glow, "light_energy", 2.0, 0.6)


func deactivate() -> void:
	active = false
	create_tween().tween_property(glow, "light_energy", 0.0, 0.6)
