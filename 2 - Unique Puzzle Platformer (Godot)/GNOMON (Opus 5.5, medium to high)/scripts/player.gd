class_name Player
extends CharacterBody3D
## The gnomon. Kinematic controller: run, jump, CAST (teleport into own shadow).

signal cast_performed(from: Vector3, to: Vector3, kind: String)
signal died
signal respawned

# --- movement tuning (see DESIGN.md §4)
const RUN_SPEED := 7.0
const ACCEL_GROUND := 70.0
const DECEL_GROUND := 90.0
const ACCEL_AIR := 42.0
const DECEL_AIR := 16.0
const GRAVITY_UP := 32.0
const GRAVITY_DOWN := 48.0
const MAX_FALL := 24.0
const JUMP_HEIGHT := 2.0
const JUMP_CUT := 0.45
const COYOTE := 0.11
const JUMP_BUFFER := 0.13
const CAST_BUFFER := 0.08
const CAST_COOLDOWN := 0.22
const CAST_HANG := 0.1
const RADIUS := 0.3
const HEIGHT := 1.1
const CENTER_H := 0.55
const BOUNCE_LOW := 12.0
const BOUNCE_HIGH := 16.5

var jump_velocity := sqrt(2.0 * GRAVITY_UP * JUMP_HEIGHT)

# --- state
var alive := true
var frozen := false
var charge := true
var chain := 0
var cast_cd := 0.0
var coyote_t := 0.0
var jump_buf := 0.0
var cast_buf := 0.0
var hang_t := 0.0
var jumping := false
var was_on_floor := true
var fall_speed_peak := 0.0
var step_dist := 0.0
var step_i := 0
var anim_phase := 0.0
var facing_yaw := 0.0
var air_time := 0.0
var bounce_pending := false
var death_serial := 0

var light: Dictionary = {}
var shadow: Dictionary = {}

# injected
var level: Node
var cam_yaw_provider: Callable  # returns camera yaw (radians)
var bot_input := {}             # QA harness can drive inputs: {"move": Vector2, "jump": bool, "jump_pressed": bool, "cast_pressed": bool}

var model: Node3D
var leg_l: Node3D
var leg_r: Node3D
var body_pivot: Node3D
var squash := Vector3.ONE


func _ready() -> void:
	collision_layer = LightSystem.L_PLAYER
	collision_mask = LightSystem.BODY_MASK
	floor_snap_length = 0.25
	floor_max_angle = deg_to_rad(48)
	platform_on_leave = CharacterBody3D.PLATFORM_ON_LEAVE_ADD_VELOCITY
	safe_margin = 0.02
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = RADIUS
	cap.height = HEIGHT
	cs.shape = cap
	cs.position.y = CENTER_H
	add_child(cs)
	_build_model()


func _build_model() -> void:
	body_pivot = Node3D.new()
	body_pivot.name = "Pivot"
	add_child(body_pivot)
	var scene: PackedScene = load("res://assets/models/gnomon.glb")
	model = scene.instantiate()
	model.rotation.y = PI
	body_pivot.add_child(model)
	leg_l = model.find_child("LegL", true, false)
	leg_r = model.find_child("LegR", true, false)
	for mi in model.find_children("*", "MeshInstance3D", true, false):
		(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# little eye glow: light passes through the pinhole
	var eye := OmniLight3D.new()
	eye.light_color = Color(1.0, 0.85, 0.55)
	eye.light_energy = 0.4
	eye.omni_range = 1.2
	eye.position = Vector3(0.17, 0.84, 0)
	eye.shadow_enabled = false
	body_pivot.add_child(eye)


func center() -> Vector3:
	return global_position + Vector3.UP * CENTER_H


func _input_vec() -> Vector2:
	if Game.bot_mode and bot_input.has("move"):
		return bot_input.move
	return Input.get_vector("move_left", "move_right", "move_forward", "move_back")


func _jump_pressed() -> bool:
	if Game.bot_mode:
		return bot_input.get("jump_pressed", false)
	return Input.is_action_just_pressed("jump")


func _jump_held() -> bool:
	if Game.bot_mode:
		return bot_input.get("jump", false)
	return Input.is_action_pressed("jump")


func _cast_pressed() -> bool:
	if Game.bot_mode:
		return bot_input.get("cast_pressed", false)
	return Input.is_action_just_pressed("cast")


func _physics_process(delta: float) -> void:
	if not alive or frozen:
		if frozen and alive:
			velocity = Vector3.ZERO
		return
	var ls: LightSystem = level.light_system
	var excl := [get_rid()]

	# ---- timers
	cast_cd = maxf(cast_cd - delta, 0.0)
	jump_buf = maxf(jump_buf - delta, 0.0)
	coyote_t = maxf(coyote_t - delta, 0.0)
	hang_t = maxf(hang_t - delta, 0.0)
	var cast_buf_before := cast_buf
	cast_buf = maxf(cast_buf - delta, 0.0)

	if _jump_pressed():
		jump_buf = JUMP_BUFFER
	if _cast_pressed():
		cast_buf = CAST_BUFFER

	var on_floor := is_on_floor()
	if on_floor:
		coyote_t = COYOTE
		air_time = 0.0
		if cast_cd <= 0.0 and not charge:
			charge = true
		if cast_cd <= 0.0:
			chain = 0
	else:
		air_time += delta

	# ---- light & shadow (computed every tick; also drives the marker)
	light = ls.dominant_light(center(), excl)
	if light.get("ok", false):
		shadow = ls.project(center(), light.dir, global_position, excl, light.get("range", LightSystem.MAX_RANGE))
	else:
		shadow = {}

	# ---- cast
	if cast_buf > 0.0:
		if charge and cast_cd <= 0.0 and shadow.get("valid", false):
			_do_cast()
			cast_buf = 0.0
			on_floor = false
	elif cast_buf_before > 0.0:
		Sfx.play("deny", -6.0)  # buffered press expired without a valid cast
		Game.log_event("DENY at %s charge=%s cd=%.2f light=%s shadow=%s" % [_v3(global_position), charge, cast_cd, light.get("kind", "none"), shadow.get("kind", "-")])

	# ---- horizontal movement (camera relative)
	var iv := _input_vec()
	var yaw: float = 0.0 if Game.bot_mode else (cam_yaw_provider.call() if cam_yaw_provider.is_valid() else 0.0)
	var wish := Vector3(iv.x, 0, iv.y).rotated(Vector3.UP, yaw)
	if wish.length() > 1.0:
		wish = wish.normalized()
	var hv := Vector3(velocity.x, 0, velocity.z)
	var target := wish * RUN_SPEED
	var accel: float
	if on_floor:
		accel = ACCEL_GROUND if wish.length() > 0.05 else DECEL_GROUND
	else:
		accel = ACCEL_AIR if wish.length() > 0.05 else DECEL_AIR
	# allow keeping extra momentum (from casts / platforms) in the air when pushing same way
	if not on_floor and hv.length() > RUN_SPEED and wish.dot(hv.normalized()) > 0.3:
		target = wish.normalized() * hv.length()
		accel = ACCEL_AIR * 0.6
	hv = hv.move_toward(target, accel * delta)
	velocity.x = hv.x
	velocity.z = hv.z

	# ---- awning bounce (resolved from last frame's floor contact)
	if bounce_pending:
		bounce_pending = false
		var high := jump_buf > 0.0 or _jump_held()
		velocity.y = BOUNCE_HIGH if high else BOUNCE_LOW
		jump_buf = 0.0
		coyote_t = 0.0
		jumping = false
		on_floor = false
		squash = Vector3(0.7, 1.4, 0.7)
		Sfx.play("cloth", -3.0, 1.3 if high else 1.0)

	# ---- jump
	if jump_buf > 0.0 and (on_floor or coyote_t > 0.0):
		velocity.y = jump_velocity
		jump_buf = 0.0
		coyote_t = 0.0
		jumping = true
		on_floor = false
		squash = Vector3(0.8, 1.25, 0.8)
		Sfx.play("jump", -4.0)
		Game.log_event("JUMP at %s vel %s" % [_v3(global_position), _v3(velocity)])
	if jumping and not _jump_held() and velocity.y > 0.0:
		velocity.y *= JUMP_CUT
		jumping = false
	if velocity.y <= 0.0:
		jumping = false

	# ---- gravity
	if not on_floor:
		var g := GRAVITY_UP if velocity.y > 0.0 else GRAVITY_DOWN
		if hang_t > 0.0:
			g *= 0.25
		velocity.y = maxf(velocity.y - g * delta, -MAX_FALL)
		fall_speed_peak = maxf(fall_speed_peak, -velocity.y)

	move_and_slide()

	# ---- post-move checks
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		var col := c.get_collider()
		if col and col is Node and (col as Node).is_in_group("hazard"):
			die()
			return
		if col and col is Node and (col as Node).is_in_group("bouncy") and c.get_normal().y > 0.7:
			bounce_pending = true
	if global_position.y < level.kill_y:
		die()
		return

	var now_floor := is_on_floor()
	if now_floor and not was_on_floor:
		_on_land()
	was_on_floor = now_floor
	if now_floor:
		fall_speed_peak = 0.0
		_footsteps(delta)

	if Input.is_action_just_pressed("respawn") and not Game.bot_mode:
		die()


func _do_cast() -> void:
	var from := global_position
	var kind: String = shadow.get("kind", "floor")
	global_position = shadow.arrival
	velocity.y = maxf(velocity.y, 0.0)
	hang_t = CAST_HANG
	jumping = false
	charge = false
	cast_cd = CAST_COOLDOWN
	coyote_t = 0.0
	chain += 1
	squash = Vector3(1.35, 0.6, 1.35)
	Sfx.play("cast", -3.0)
	if kind == "cloth":
		Sfx.play("cloth", -4.0)
	Music.cast_note(chain - 1)
	cast_performed.emit(from, global_position, kind)
	Game.log_event("CAST %s from %s to %s vel %s" % [kind, _v3(from), _v3(global_position), _v3(velocity)])


func refill() -> bool:
	if charge:
		return false
	charge = true
	Game.log_event("GLINT at %s" % _v3(global_position))
	return true


func _on_land() -> void:
	var impact := clampf(fall_speed_peak / MAX_FALL, 0.0, 1.0)
	squash = Vector3(1.0 + 0.35 * impact, 1.0 - 0.35 * impact, 1.0 + 0.35 * impact)
	if impact > 0.15:
		Sfx.play("land", lerpf(-16.0, -4.0, impact))
	fall_speed_peak = 0.0


func _footsteps(delta: float) -> void:
	var sp := Vector2(velocity.x, velocity.z).length()
	if sp < 1.0:
		return
	step_dist += sp * delta
	if step_dist > 0.55:
		step_dist = 0.0
		step_i = 1 - step_i
		Sfx.play("step%d" % step_i, -20.0, 1.0, 0.1)


func _process(delta: float) -> void:
	if model == null:
		return
	# facing
	var hv := Vector2(velocity.x, velocity.z)
	if hv.length() > 0.6 and alive:
		var target_yaw := atan2(-hv.x, -hv.y)
		facing_yaw = lerp_angle(facing_yaw, target_yaw, 1.0 - exp(-16.0 * delta))
	body_pivot.rotation.y = facing_yaw
	# squash & stretch recovery
	squash = squash.lerp(Vector3.ONE, 1.0 - exp(-12.0 * delta))
	body_pivot.scale = squash
	# legs
	var sp := hv.length()
	if is_on_floor() and sp > 0.5:
		anim_phase += delta * sp * 2.6
		var sw := sin(anim_phase) * clampf(sp / RUN_SPEED, 0.2, 1.0) * 0.9
		if leg_l: leg_l.rotation.x = sw
		if leg_r: leg_r.rotation.x = -sw
		model.position.y = absf(sin(anim_phase)) * 0.05
		model.rotation.z = sin(anim_phase) * 0.06
	elif not is_on_floor():
		var tuck := clampf(velocity.y / 10.0, -1.0, 1.0)
		if leg_l: leg_l.rotation.x = lerpf(leg_l.rotation.x, 0.5 + tuck * 0.3, 0.2)
		if leg_r: leg_r.rotation.x = lerpf(leg_r.rotation.x, -0.3 + tuck * 0.3, 0.2)
		model.position.y = lerpf(model.position.y, 0.0, 0.2)
		model.rotation.z = lerpf(model.rotation.z, 0.0, 0.2)
	else:
		if leg_l: leg_l.rotation.x = lerpf(leg_l.rotation.x, 0.0, 0.25)
		if leg_r: leg_r.rotation.x = lerpf(leg_r.rotation.x, 0.0, 0.25)
		model.position.y = lerpf(model.position.y, 0.0, 0.25)
		model.rotation.z = lerpf(model.rotation.z, 0.0, 0.25)


func die() -> void:
	if not alive:
		return
	alive = false
	Game.log_event("DIED at %s vel %s" % [_v3(global_position), _v3(velocity)])
	velocity = Vector3.ZERO
	model.visible = false
	Sfx.play("death", -2.0)
	Game.on_player_died()
	died.emit()
	death_serial += 1
	var my_serial := death_serial
	await get_tree().create_timer(0.42, false).timeout
	if my_serial == death_serial and not alive:
		respawn()


## Used by the QA bot's rewind: undo a death without respawning.
func revive() -> void:
	death_serial += 1
	alive = true
	model.visible = true


func respawn() -> void:
	var t: Transform3D = level.respawn_transform
	global_position = t.origin
	velocity = Vector3.ZERO
	facing_yaw = t.basis.get_euler().y
	charge = true
	chain = 0
	cast_cd = 0.0
	jump_buf = 0.0
	cast_buf = 0.0
	alive = true
	was_on_floor = true
	model.visible = true
	squash = Vector3(0.6, 1.4, 0.6)
	Sfx.play("respawn", -6.0)
	level.on_respawn()
	respawned.emit()


static func _v3(v: Vector3) -> String:
	return "(%.1f,%.1f,%.1f)" % [v.x, v.y, v.z]
