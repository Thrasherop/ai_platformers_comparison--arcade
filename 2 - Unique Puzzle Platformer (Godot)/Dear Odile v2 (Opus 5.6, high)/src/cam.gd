class_name Cam
extends Camera3D
var pl: Player
var yaw := 0.0
var pitch := -0.36
var dist := 9.0
var focus := Vector3.ZERO
var shake := 0.0
var kick := 0.0
var cur_d := 9.0

func setup(p: Player) -> void:
	pl = p; top_level = true; far = 600; near = .08; fov = 68
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(Look.post_quad())

func snap(y: float) -> void:
	yaw = y; pitch = -0.36
	focus = pl.global_position + Vector3.UP * 1.3

func look(rel: Vector2) -> void:
	yaw -= rel.x; pitch = clampf(pitch - rel.y, -1.35, .75)

func _process(dt: float) -> void:
	var st := Vector2(Input.get_axis("cam_left", "cam_right"), Input.get_axis("cam_up", "cam_down"))
	if get_tree().paused: return
	yaw -= st.x * 2.6 * dt; pitch = clampf(pitch - st.y * 1.7 * dt * (-1.0 if Game.cfg.invert else 1.0), -1.35, .75)
	var t := pl.get_global_transform_interpolated().origin + Vector3.UP * 1.3
	var a := 1 - exp(-20 * dt); var v := 1 - exp(-(9.0 if not pl.grounded else 12.0) * dt)
	if pl.dead: a = 0; v = 0
	focus.x = lerpf(focus.x, t.x, a); focus.z = lerpf(focus.z, t.z, a); focus.y = lerpf(focus.y, t.y, v)
	focus.y = clampf(focus.y, t.y - 2.8, t.y + 2.8)
	var b := Basis.from_euler(Vector3(pitch, yaw, 0))
	var sp := pl.vel.length()
	var want := dist + clampf((sp - 9) * .11, 0, 2.6)
	var q := PhysicsRayQueryParameters3D.create(focus, focus + b.z * (want + .4), 1)
	var h := get_world_3d().direct_space_state.intersect_ray(q)
	if h: want = maxf(1.6, focus.distance_to(h.position) - .4)
	cur_d = lerpf(cur_d, want, 1 - exp(-(24.0 if want < cur_d else 4.0) * dt))
	shake = move_toward(shake, 0, dt * 1.6)
	var j := Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * shake * .22 * float(Game.cfg.shake)
	global_transform = Transform3D(b, focus + b.z * cur_d + b * j)
	fov = lerpf(fov, 68 + clampf((sp - 9) * .55, 0, 14), 1 - exp(-5 * dt))
