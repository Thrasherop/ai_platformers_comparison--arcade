class_name Surveyor
extends CharacterBody3D

signal jumped
signal landed(strength: float)

const SPEED := 7.2
const ACCEL := 60.0
const AIR_ACCEL := 31.0
const JUMP_SPEED := 9.8
const GRAVITY := 25.0
var enabled := true
var drafting := false
var camera_yaw := 0.0
var coyote := 0.0
var jump_buffer := 0.0
var was_grounded := false
var visual: Node3D
var body_mesh: MeshInstance3D
var left_leg: Node3D
var right_leg: Node3D
var bob_time := 0.0
var qa_direction := Vector2.ZERO
var qa_jump := false
var qa_mode := false
var steps := 0.0
var toggle_movement := false
var toggled_direction := Vector2.ZERO
var jump_held := false
var full_jump := false
var jump_cut := false
var air_time := 0.0
var draft_bounds := Rect2(-36, -16, 16, 48)
var clamp_draft := true

func _ready() -> void:
	name = "Surveyor"
	collision_layer = 2
	collision_mask = 1
	floor_snap_length = 0.3
	floor_max_angle = deg_to_rad(49)
	safe_margin = 0.025
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.29
	capsule.height = 1.48
	var col := CollisionShape3D.new()
	col.shape = capsule
	col.position.y = 0.76
	add_child(col)
	visual = Node3D.new()
	add_child(visual)
	var coat := mat(Color("f17e62"))
	var dark := mat(Color("203e49"))
	var cream := mat(Color("ffebc5"))
	body_mesh = piece(visual, Vector3(0, 0.86, 0), Vector3(0.65, 0.68, 0.43), coat)
	piece(visual, Vector3(0, 1.42, 0), Vector3(0.48, 0.43, 0.45), cream)
	piece(visual, Vector3(0, 1.68, 0.02), Vector3(0.66, 0.10, 0.62), dark)
	piece(visual, Vector3(0, 1.76, 0.02), Vector3(0.42, 0.15, 0.39), dark)
	piece(visual, Vector3(-0.12, 1.44, -0.235), Vector3(0.055, 0.07, 0.022), dark)
	piece(visual, Vector3(0.12, 1.44, -0.235), Vector3(0.055, 0.07, 0.022), dark)
	piece(visual, Vector3(0, 0.89, 0.30), Vector3(0.47, 0.44, 0.23), dark)
	piece(visual, Vector3(0, 0.90, 0.435), Vector3(0.32, 0.10, 0.04), cream)
	piece(visual, Vector3(-0.40, 0.81, 0), Vector3(0.16, 0.53, 0.18), coat)
	piece(visual, Vector3(0.40, 0.81, 0), Vector3(0.16, 0.53, 0.18), coat)
	left_leg = Node3D.new()
	left_leg.position = Vector3(-0.19, 0.49, 0)
	visual.add_child(left_leg)
	piece(left_leg, Vector3(0, -0.22, 0), Vector3(0.20, 0.47, 0.24), dark)
	right_leg = Node3D.new()
	right_leg.position = Vector3(0.19, 0.49, 0)
	visual.add_child(right_leg)
	piece(right_leg, Vector3(0, -0.22, 0), Vector3(0.20, 0.47, 0.24), dark)
	var shadow := MeshInstance3D.new()
	var disk := CylinderMesh.new()
	disk.top_radius = 0.4
	disk.bottom_radius = 0.4
	disk.height = 0.012
	shadow.mesh = disk
	shadow.material_override = mat(Color(0.10, 0.20, 0.23, 0.32))
	shadow.position.y = 0.025
	add_child(shadow)

static func mat(color: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.82
	if color.a < 1.0:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m

static func piece(parent: Node3D, pos: Vector3, size: Vector3, material: Material) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	m.mesh = box
	m.material_override = material
	m.position = pos
	parent.add_child(m)
	return m

func _physics_process(delta: float) -> void:
	if not enabled:
		return
	var input := qa_direction if qa_mode else (toggled_direction if toggle_movement else Input.get_vector("left", "right", "forward", "back"))
	var jumping := qa_jump if qa_mode else Input.is_action_just_pressed("jump")
	if jumping:
		jump_buffer = 0.13
	else:
		jump_buffer -= delta
	if is_on_floor():
		coyote = 0.11
		air_time = 0
	else:
		coyote -= delta
		air_time += delta
	var dir := Vector3(input.x, 0, input.y).rotated(Vector3.UP, camera_yaw)
	var speed := 2.8 if drafting else (3.0 if Input.is_action_pressed("careful") else SPEED)
	var accel := ACCEL if is_on_floor() else AIR_ACCEL
	velocity.x = move_toward(velocity.x, dir.x * speed, accel * delta)
	velocity.z = move_toward(velocity.z, dir.z * speed, accel * delta)
	if not is_on_floor():
		velocity.y -= GRAVITY * (1.3 if velocity.y < 0 else 1.0) * delta
	if not drafting and jump_buffer > 0 and coyote > 0:
		velocity.y = JUMP_SPEED
		jump_buffer = 0
		coyote = 0
		jump_cut = false
		jumped.emit()
	if not qa_mode and not jump_held and not full_jump and not jump_cut and air_time > 0.065 and velocity.y > 3.5:
		velocity.y *= 0.52
		jump_cut = true
	var down_speed := velocity.y
	move_and_slide()
	if drafting and clamp_draft:
		position.x = clampf(position.x, draft_bounds.position.x, draft_bounds.end.x)
		position.z = clampf(position.z, draft_bounds.position.y, draft_bounds.end.y)
	if is_on_floor() and not was_grounded:
		landed.emit(absf(down_speed))
	was_grounded = is_on_floor()
	if dir.length_squared() > 0.01:
		visual.rotation.y = lerp_angle(visual.rotation.y, atan2(-dir.x, -dir.z), 15 * delta)
	var planar_speed := Vector2(velocity.x, velocity.z).length()
	bob_time += delta * planar_speed * 2.6
	left_leg.rotation.x = sin(bob_time) * 0.55 * minf(planar_speed / 4, 1) if is_on_floor() else -0.35
	right_leg.rotation.x = -left_leg.rotation.x
	visual.position.y = absf(sin(bob_time)) * 0.045 if is_on_floor() else 0.02
	visual.rotation.z = lerpf(visual.rotation.z, -dir.x * 0.06, delta * 10)

func reset_at(pos: Vector3) -> void:
	position = pos
	velocity = Vector3.ZERO
	coyote = 0
	jump_buffer = 0
	was_grounded = false
	toggled_direction = Vector2.ZERO
	jump_held = false
	full_jump = false
	jump_cut = false

func request_jump(complete_arc := false) -> void:
	jump_buffer = 0.13
	full_jump = complete_arc
	jump_held = not complete_arc

func release_jump() -> void:
	jump_held = false
