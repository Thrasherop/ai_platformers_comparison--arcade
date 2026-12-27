class_name CameraRig
extends Node3D
## Third-person orbit camera. Mouse / right stick / arrow keys. Smooth follow that
## swoops after casts but never loses the player.

var target: Player
var yaw := 0.0
var pitch := deg_to_rad(-20.0)
var distance := 7.5
var height := 1.1
var yaw_speed := 2.6
var pitch_speed := 1.8
var mouse_k := 0.0026
var auto_pitch := true
var shake := 0.0

var spring: SpringArm3D
var cam: Camera3D
var _focus := Vector3.ZERO
var _last_input := 0.0


func _ready() -> void:
	spring = SpringArm3D.new()
	spring.collision_mask = LightSystem.L_WORLD | LightSystem.L_CAMERA
	var sph := SphereShape3D.new()
	sph.radius = 0.25
	spring.shape = sph
	spring.margin = 0.1
	add_child(spring)
	cam = Camera3D.new()
	cam.fov = 62.0
	cam.near = 0.08
	cam.far = 900.0
	spring.add_child(cam)
	cam.current = true


func snap(to_yaw = null) -> void:
	if to_yaw != null:
		yaw = to_yaw
	if target:
		_focus = target.global_position + Vector3.UP * height
	global_position = _focus
	_apply()


func get_yaw() -> float:
	return yaw


func _unhandled_input(event: InputEvent) -> void:
	if Game.paused:
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var m := event as InputEventMouseMotion
		# grabbing the mouse can deliver one huge warp delta: ignore implausible jumps
		if m.relative.length() > 180.0:
			return
		yaw -=m.relative.x * mouse_k * Game.mouse_sens
		pitch -= m.relative.y * mouse_k * Game.mouse_sens * (-1.0 if Game.cam_invert_y else 1.0)
		_last_input = 0.0


func _process(delta: float) -> void:
	if target == null:
		return
	_last_input += delta
	var h := Input.get_axis("cam_left", "cam_right")
	var v := Input.get_axis("cam_down", "cam_up")
	if absf(h) > 0.01 or absf(v) > 0.01:
		_last_input = 0.0
	yaw -= h * yaw_speed * delta
	pitch += v * pitch_speed * delta * (-1.0 if Game.cam_invert_y else 1.0)
	pitch = clampf(pitch, deg_to_rad(-72), deg_to_rad(30))
	if Input.is_action_just_pressed("recenter"):
		var tw := create_tween()
		tw.tween_property(self, "yaw", target.facing_yaw, 0.25).set_trans(Tween.TRANS_SINE)

	var goal := target.global_position + Vector3.UP * height
	var hv := Vector3(target.velocity.x, 0, target.velocity.z)
	goal += hv * 0.08
	# horizontal follow is tight, vertical is softer while grounded jumps happen
	var kh := 1.0 - exp(-10.0 * delta)
	var dy := goal.y - _focus.y
	var kv_rate := 5.0 if absf(dy) < 3.0 else 12.0
	var kv := 1.0 - exp(-kv_rate * delta)
	_focus.x = lerpf(_focus.x, goal.x, kh)
	_focus.z = lerpf(_focus.z, goal.z, kh)
	_focus.y = lerpf(_focus.y, goal.y, kv)
	global_position = _focus
	shake = maxf(shake - delta * 3.0, 0.0)
	RenderingServer.global_shader_parameter_set("occl_dist", cam.global_position.distance_to(target.center()))
	_apply()


func _apply() -> void:
	rotation = Vector3(pitch, yaw, 0)
	spring.spring_length = distance
	if shake > 0.0:
		cam.h_offset = randf_range(-1, 1) * shake * 0.15
		cam.v_offset = randf_range(-1, 1) * shake * 0.15
	else:
		cam.h_offset = 0.0
		cam.v_offset = 0.0
