extends LevelBase
## V. DUSK - The Long Shadow.
## The sun sinks as you travel west: elevation falls from 24 deg to 3.5 deg with distance.
## Shadow reach grows until a single cast crosses a whole canal, and at the end a 10 cm
## change in height moves your shadow by more than a metre. Hop control becomes aiming.
## The first lanterns come on as you arrive.

var R := {}
var plats: Array = []      # each: {"body", "top", "front", "back", "x", "step"}
const Z_SPAN := 190.0
const ELEV_A := 24.0
const ELEV_B := 3.5


func elev_at(z: float) -> float:
	var k := clampf(-z / Z_SPAN, 0.0, 1.0)
	return lerpf(ELEV_A, ELEV_B, k * (0.6 + 0.4 * k))


func setup() -> void:
	music_mode = "dusk"
	kill_y = -24.0
	E.sun_elev = ELEV_A
	E.sun_az = 0.0
	E.sun_color = Color(1.0, 0.62, 0.38)
	E.sun_energy = 2.2
	E.sky_top = Color(0.26, 0.24, 0.5)
	E.sky_horizon = Color(1.0, 0.55, 0.38)
	E.ground_horizon = Color(0.7, 0.42, 0.4)
	E.ground_bottom = Color(0.14, 0.1, 0.16)
	E.ambient = Color(0.55, 0.45, 0.65)
	E.ambient_energy = 0.5
	E.fog_color = Color(0.95, 0.55, 0.45)
	E.fog_density = 0.003
	E.vfog = 0.016
	E.vfog_albedo = Color(1.0, 0.75, 0.6)
	E.shadow_dist = 200.0


func land_at(feet: Vector3, target_y: float, lift: float) -> Vector3:
	set_sun_angles(elev_at(feet.z), 0.0)
	return shadow_land(feet, target_y, lift)


func roof(center: Vector3, size: Vector3, style := "tile") -> CollisionObject3D:
	var b := block(center, Vector3(size.x, size.y + 14.0, size.z), style)
	# the house body under the roof: pastel walls
	var wall_style: String = ["ochre", "rose", "sky", "stucco", "plaster"][plats.size() % 5]
	deco_box(center - Vector3(0, (size.y + 14.0) * 0.5 + 0.05, 0), Vector3(size.x - 0.1, size.y + 13.8, size.z - 0.1), wall_style, 0.0, center.y - 0.3)
	return b


func build() -> void:
	seed(55)
	# ---------------------------------------------------------------- the rooftop chain
	# step: [kind, drop, lift, length, width, extra]
	var steps := [
		["stand", 3.5, 0.0, 9.0, 6.0, "street"],
		["jump", 1.5, 1.4, 8.0, 6.0, "chimney"],
		["stand", 2.5, 0.0, 8.0, 5.0, ""],
		["jump", 1.0, 1.3, 7.0, 5.0, "cp"],
		["stand", 2.1, 0.0, 6.0, 4.0, "chimney"],
		["jump", 0.5, 1.2, 6.0, 4.0, ""],
		["stand", 1.5, 0.0, 5.0, 4.0, "cp"],
		["jump", 0.0, 1.3, 5.0, 3.5, "chimney"],
		["stand", 1.2, 0.0, 4.0, 3.5, ""],
		["hop", 0.3, 0.9, 4.0, 3.0, "cp"],
		["jump", 0.3, 1.9, 3.5, 3.0, ""],
		["hop", 0.3, 1.2, 3.0, 2.8, ""],
		["hop", 0.0, 1.0, 3.0, 2.8, "cp"],
		["stand", 0.8, 0.0, 14.0, 12.0, "goal"],
	]
	var top := 0.0
	var start := roof(Vector3(0, top, -2.0), Vector3(8, 1.0, 16))        # z 6 .. -10
	spawn(Vector3(0, 0, 3.5), 0)
	plats.append({"body": start, "top": top, "front": 6.0, "back": -10.0, "x": 0.0, "step": []})
	plaque(Vector3(-2.5, 0, 4.0), "As the sun sinks, the shadow reaches.\nWalk west, toward the evening.", 3.0)
	hint_zone(Vector3(0, 0.5, -6.0), 3.0, "The further west you go, the lower the sun, and the further your shadow falls.", 6.0)
	var cp_i := 0
	for i in steps.size():
		var st: Array = steps[i]
		var prev: Dictionary = plats[plats.size() - 1]
		var edge := Vector3(prev.x, prev.top, prev.back + 0.45)
		var ty: float = prev.top - float(st[1])
		var p := land_at(edge, ty, float(st[2]))
		var L: float = st[3]
		var W: float = st[4]
		var jump_reach := 7.0 * (0.353 + sqrt(2.0 * (2.0 + float(st[1])) / 48.0))
		var front := minf(p.z + L * 0.35, edge.z - jump_reach - 0.9)
		var back := front - L
		if p.z < back + 0.6:
			back = p.z - 0.6 - L * 0.3
		if st[5] == "goal":
			front = minf(p.z + 3.0, edge.z - jump_reach - 0.9)
			back = p.z - 11.0
		var body := roof(Vector3(p.x, ty, (front + back) * 0.5), Vector3(W, 1.0, front - back))
		# sanity: the gap must be longer than a running jump can cover
		var gap := edge.z - front
		if gap < jump_reach + 0.3 or p.z > front:
			push_warning("L5 step %d: gap %.1f m, reach %.1f, landing %.1f front %.1f" % [i, gap, jump_reach, p.z, front])
		plats.append({"body": body, "top": ty, "front": front, "back": back, "x": p.x, "step": st, "edge_from": edge, "land": p})
		match st[5]:
			"chimney":
				# a chimney on the previous roof throws a long shade stripe across part of its edge
				var cz: float = edge.z + 3.0
				block(Vector3(prev.x - 1.6, prev.top + 1.6, cz), Vector3(0.9, 1.6, 0.9), "terracotta")
			"cp":
				checkpoint(Vector3(p.x + W * 0.5 - 0.7, ty, front - 1.2), 0)
			"street":
				pass
			"goal":
				goal(Vector3(p.x, ty, back + 5.0))
				R.goal_top = ty
	# canals of the lower town (hazard) all along the route
	var last: Dictionary = plats[plats.size() - 1]
	canal(Vector3(0, -22.0, (6.0 + last.back) * 0.5), Vector2(80, absf(last.back) + 20.0))
	# ---------------------------------------------------------------- the lamplighter (first lanterns)
	var gp: Dictionary = plats[plats.size() - 1]
	for k in 3:
		var lp := lamp(Vector3(gp.x - 4.5 + k * 4.5, gp.top + 3.2, gp.back + 8.0 - k * 1.5), 7.0, 2.2)
		lp.lit = false
		R["lamp%d" % k] = lp
	plaque(Vector3(gp.x + 4.0, gp.top, gp.front - 2.0), "The lamplighter's ladder leans against the wall.\nTonight the lamps will do the sun's work.", 3.0)
	# optional Stray Minute: a lone chimney-top far off the line, only for a perfect long cast
	var mz: float = (plats[6].back + plats[7].front) * 0.5
	pillar(Vector3(plats[6].x + 5.5, plats[6].top - 1.2, mz), 0.6, 20.0, "terracotta", 8)
	minute(Vector3(plats[6].x + 5.5, plats[6].top - 0.1, mz))
	# ---------------------------------------------------------------- scenery: the lower town
	for i in 50:
		var zz := randf_range(20, last.back - 20.0)
		var sx := -1.0 if i % 2 == 0 else 1.0
		house(Vector3(sx * randf_range(10, 40), -22.0, zz), Vector3(randf_range(6, 10), randf_range(8, 22), randf_range(6, 9)), randf_range(-15, 15))
	tower_landmark(Vector3(-25, -22, last.back - 90.0), 2.2)
	hills(Vector3(0, -22, last.back * 0.5), 320, 26, Color(0.45, 0.32, 0.45), 30, 80, 51)
	set_sun_angles(elev_at(0.0), 0.0)


func canal(top: Vector3, size: Vector2) -> void:
	var b := gloom(top, Vector3(size.x, 1.0, size.y))
	var mi: MeshInstance3D = b.get_child(1)
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/water.gdshader")
	sm.set_shader_parameter("deep", Color(0.08, 0.06, 0.15))
	sm.set_shader_parameter("shallow", Color(0.5, 0.3, 0.35))
	sm.set_shader_parameter("noise_tex", Fx.noise_tex())
	mi.material_override = sm


var _lamps_on := false

func tick(_delta: float) -> void:
	if player == null:
		return
	var z := player.global_position.z
	var el := elev_at(z)
	set_sun_angles(el, 0.0)
	var k := clampf(-z / Z_SPAN, 0.0, 1.0)
	sun.light_color = Color(1.0, lerpf(0.66, 0.42, k), lerpf(0.42, 0.25, k))
	sun.light_energy = lerpf(2.2, 1.5, k)
	sky_mat.sky_top_color = Color(0.26, 0.24, 0.5).lerp(Color(0.12, 0.1, 0.3), k)
	sky_mat.sky_horizon_color = Color(1.0, 0.55, 0.38).lerp(Color(0.95, 0.35, 0.3), k)
	if not _lamps_on and k > 0.93:
		_lamps_on = true
		for i in 3:
			var lp: Lamp = R["lamp%d" % i]
			get_tree().create_timer(0.5 + i * 0.6, false).timeout.connect(func():
				if is_instance_valid(lp):
					lp.lit = true
					Sfx.play("checkpoint", -14.0, 1.5 + i * 0.25))


func route() -> Array:
	var r: Array = []
	for i in range(1, plats.size()):
		var pl: Dictionary = plats[i]
		var st: Array = pl.step
		var e: Vector3 = pl.edge_from
		r.append(["goto", e, 0.15])
		match st[0]:
			"stand":
				r.append(["cast", pl.body])
			"jump":
				r.append(["jump_cast", pl.body, {"hold": 0.5, "verify": pl.body}])
			"hop":
				r.append(["jump_cast", pl.body, {"hold": _hold_for(st[2]), "verify": pl.body}])
		if st[5] == "cp":
			r.append(["expect_cp", _cp_index(i)])
	r.append(["goto", goal_node.global_position + Vector3(0, 0, 2.7), 0.3])
	r.append(["expect_goal"])
	return r


func _cp_index(plat_i: int) -> int:
	var n := -1
	for i in range(1, plat_i + 1):
		if plats[i].step[5] == "cp":
			n += 1
	return n


## Approximate jump-hold time that produces an apex of height h (variable jump cut).
static func _hold_for(h: float) -> float:
	# with hold time t_h the release cuts vy to 45%; search numerically
	var best := 0.0
	var best_err := 1e9
	var t := 0.0
	while t < 0.36:
		var vy := 11.3137 - 32.0 * t
		var y := 11.3137 * t - 16.0 * t * t
		var apex := y + (vy * 0.45) * (vy * 0.45) / 64.0
		if absf(apex - h) < best_err:
			best_err = absf(apex - h)
			best = t
		t += 1.0 / 120.0
	return best
