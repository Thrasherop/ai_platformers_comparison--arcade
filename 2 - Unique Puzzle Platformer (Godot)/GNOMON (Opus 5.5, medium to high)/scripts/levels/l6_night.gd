extends LevelBase
## VI. NIGHT - Lantern Night & the Bell Tower.
## The moon is weak; lanterns own your shadow. Every lamp throws it radially away from itself:
## step back from a low lantern and your shadow grows. Swinging lanterns sweep it; the
## lighthouse lights you for a heartbeat each turn; lamps beneath grate balconies throw it UP
## through paper canopies. The climb ends at the Great Dial.

var R := {}


func setup() -> void:
	music_mode = "night"
	kill_y = -9.0
	E.sun_elev = 58.0
	E.sun_az = 30.0
	E.sun_color = Color(0.55, 0.65, 1.0)
	E.sun_energy = 0.35
	E.sky_top = Color(0.02, 0.03, 0.09)
	E.sky_horizon = Color(0.1, 0.12, 0.25)
	E.ground_horizon = Color(0.06, 0.07, 0.12)
	E.ground_bottom = Color(0.02, 0.02, 0.04)
	E.ambient = Color(0.3, 0.35, 0.6)
	E.ambient_energy = 0.35
	E.fog_color = Color(0.12, 0.14, 0.25)
	E.fog_density = 0.006
	E.vfog = 0.02
	E.vfog_albedo = Color(0.9, 0.85, 1.0)
	E.vfog_anis = 0.4
	E.glow = 1.0
	E.sky_energy = 0.6
	E.shadow_dist = 90.0


func post_setup() -> void:
	light_system.sun_strength = 0.35


func lamp_land(feet: Vector3, lamp_pos: Vector3, target_y: float, lift := 0.0) -> Vector3:
	var c := feet + Vector3.UP * (Player.CENTER_H + lift)
	var d := (c - lamp_pos).normalized()
	var p := c + d * ((target_y - c.y) / d.y)
	p.y = target_y
	return p


func bollard(pos: Vector3, h: float, rng := 11.0, energy := 3.0) -> Lamp:
	pillar(Vector3(pos.x, pos.y + h - 0.35, pos.z), 0.12, h - 0.35, "dark", 8)
	return lamp(Vector3(pos.x, pos.y + h, pos.z), rng, energy, {"real_shadow": true})


func deco_lantern(pos: Vector3, c := Color(1.0, 0.6, 0.3)) -> void:
	var lan: Node3D = model("res://assets/models/lantern.glb", pos, randf_range(0.35, 0.5), randf() * 360.0, false)
	var o := OmniLight3D.new()
	o.light_color = c
	o.light_energy = 1.2
	o.omni_range = 4.0
	o.position = pos
	deco.add_child(o)


func string_of_lanterns(a: Vector3, b: Vector3, n: int) -> void:
	for i in n:
		var t := (i + 0.5) / n
		var p := a.lerp(b, t) - Vector3(0, sin(t * PI) * 0.8, 0)
		var colors := [Color(1.0, 0.55, 0.25), Color(1.0, 0.35, 0.3), Color(1.0, 0.8, 0.4)]
		deco_lantern(p, colors[i % 3])


func water(top: Vector3, size: Vector2) -> void:
	var b := gloom(top, Vector3(size.x, 1.0, size.y))
	var mi: MeshInstance3D = b.get_child(1)
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/water.gdshader")
	sm.set_shader_parameter("deep", Color(0.01, 0.02, 0.05))
	sm.set_shader_parameter("shallow", Color(0.1, 0.12, 0.25))
	sm.set_shader_parameter("noise_tex", Fx.noise_tex())
	mi.material_override = sm


func build() -> void:
	seed(66)
	light_system.sun_strength = 0.35
	# ---------------------------------------------------------------- A. the quay and the bollard lanterns
	R.Q0 = block(Vector3(0, 0, -1), Vector3(10, 4, 18), "cobble")          # z 8 .. -10
	spawn(Vector3(0, 0, 5), 0)
	var l1 := bollard(Vector3(0, 0, -3.0), 1.2)
	R.e1 = Vector3(0, 0, -9.6)
	var p1 := lamp_land(R.e1, l1.global_position if l1.is_inside_tree() else Vector3(0, 1.2, -3.0), -0.5)
	R.Q1 = block(Vector3(0, -0.5, p1.z - 3.0), Vector3(8, 4, 10), "cobble")  # z p1+2 .. p1-8
	plaque(Vector3(3.0, 0, 4.0), "Even the dark keeps time, by borrowed light.\nTonight is Lantern Night. Every door has hung one out for you.", 3.2)
	hint_zone(Vector3(0, 0.5, -6.5), 3.0, "The moon is weak. A lantern owns your shadow, and throws it away from itself.", 6.0)
	hint_zone(Vector3(0, 0.5, -9.0), 1.6, "Step away from the lantern and your shadow grows.", 4.0)
	string_of_lanterns(Vector3(-5, 5, 4), Vector3(5, 5, -8), 7)

	# A2: a lantern off to the side: aim your shadow by where you stand
	var q1_end := p1.z - 8.0
	var l2 := bollard(Vector3(-3.2, -0.5, q1_end + 3.0), 1.3)
	R.e2 = Vector3(-0.8, -0.5, q1_end + 0.4)
	var p2 := lamp_land(R.e2, Vector3(-3.2, 0.8, q1_end + 3.0), -1.0)
	R.Q2 = block(Vector3(p2.x + 0.5, -1.0, p2.z - 3.0), Vector3(7, 4, 9), "cobble")
	checkpoint(Vector3(p2.x + 2.6, -1.0, p2.z - 1.0), 0)
	water(Vector3(0, -6.8, -60), Vector2(90, 170))

	# ---------------------------------------------------------------- B. the lamplighter's cart
	# A lantern on a cart rolls along a knee-high rail behind you. It is nearly level with you,
	# so your shadow is long; as it rolls, your shadow sweeps. Jump, and you rise above the
	# lamp: your shadow flies up into the night. Stay low.
	var q2_end := p2.z - 7.5
	var gx := p2.x + 0.5
	R.e3 = Vector3(gx, -1.0, q2_end + 0.4)

	var rail_z := q2_end + 3.0
	var lamp_y := -1.0 + Player.CENTER_H + 0.14
	deco_box(Vector3(gx, -0.85, rail_z), Vector3(10, 0.3, 0.25), "iron")
	var cart := Mover.new()
	cart.points = [Vector3(-3.6, 0, 0), Vector3(3.6, 0, 0)]
	cart.period = 5.0
	cart.pause_ends = 0.15
	cart.collision_layer = 0
	cart.collision_mask = 0
	cart.position = Vector3(gx, lamp_y, rail_z)
	add_child(cart)
	var cl := Lamp.new()
	cl.light_range = 16.0
	cl.energy = 3.4
	cl.zone = AABB(Vector3(gx - 6, -3, q2_end - 2), Vector3(12, 6, 8))
	cart.add_child(cl)
	var cart_body := MeshInstance3D.new()
	var cbm := BoxMesh.new()
	cbm.size = Vector3(0.9, 0.35, 0.6)
	cart_body.mesh = cbm
	cart_body.material_override = mat("wood")
	cart_body.position = Vector3(0, -0.4, 0)
	cart.add_child(cart_body)
	R.CART = cart
	var p3 := lamp_land(R.e3, Vector3(gx, lamp_y, rail_z), -1.5)
	R.Q3 = block(Vector3(gx, -1.5, p3.z - 2.5), Vector3(4, 4, 8), "cobble")
	hint_zone(R.e3 + Vector3(0, 0.5, 1.6), 2.2, "The lamplighter's cart rolls behind you, and your shadow sweeps.  Stay low.", 6.0)
	checkpoint(Vector3(gx + 1.2, -1.5, p3.z - 3.5), 0)
	# optional Stray Minute: a mooring post out in the canal, off to one side
	var side_lamp := Vector3(gx + 3.6, lamp_y, rail_z)
	var pm := lamp_land(R.e3, side_lamp, -1.3)
	pillar(Vector3(pm.x, -1.3, pm.z), 0.55, 6.0, "wood", 8)
	minute(Vector3(pm.x, -0.2, pm.z))
	# a real swinging lantern over the canal, for the look of it
	var sw := lamp(Vector3(gx - 5.0, 5.0, q2_end - 3.0), 4.0, 0.1, {"swing_amp": 0.5, "swing_period": 3.4, "swing_axis": Vector3(0, 0, 1), "swing_len": 3.0})
	sw.zone = AABB(Vector3(-999, -999, -999), Vector3(0.1, 0.1, 0.1))

	# ---------------------------------------------------------------- C. rooftops under the lighthouse
	var q3_end := p3.z - 6.5
	var bx := gx
	var beacon_pos := Vector3(bx + 34.0, 12.0, q3_end + 40.0)
	var zone := AABB(Vector3(bx - 20, -10, q3_end - 50), Vector3(40, 30, 52))
	var bl := lamp(beacon_pos, 120.0, 7.0, {"sweep_speed": deg_to_rad(60.0), "cone_deg": 12.0, "visual": "beacon", "color": Color(1.0, 0.95, 0.8), "zone": zone})
	R.BEACON = bl
	pillar(Vector3(beacon_pos.x, 11.0, beacon_pos.z), 2.2, 22.0, "marble", 16)
	deco_box(Vector3(beacon_pos.x, 13.2, beacon_pos.z), Vector3(3.4, 2.4, 3.4), "slate")
	hint_zone(Vector3(bx, -1.0, q3_end + 2.0), 3.0, "The lighthouse turns.  When its beam finds you, your shadow is thrown across the roofs.", 6.0)
	var e := Vector3(bx, -1.5, q3_end + 0.4)
	R.roofs = []
	R.roof_edges = []
	var ty := -1.5
	for k in 3:
		ty -= 0.8
		var p := lamp_land(e, beacon_pos, ty)
		var rb := block(Vector3(p.x, ty, p.z - 1.0), Vector3(5, 10, 6), "tile")
		deco_box(Vector3(p.x, ty - 5.5, p.z - 1.0), Vector3(4.8, 10.8, 5.8), ["rose", "ochre", "sky"][k], 0.0, ty - 0.3)
		R.roofs.append(rb)
		R.roof_edges.append(e)
		# next stand spot: the far corner of this roof, lined up so the beam throws you onward
		e = Vector3(p.x, ty, p.z - 3.6)
		if k == 1:
			checkpoint(Vector3(p.x + 1.8, ty, p.z + 0.5), 0)

	# ---------------------------------------------------------------- D. the bell tower
	var land := lamp_land(e, beacon_pos, ty - 0.8)
	var floor_y: float = ty - 0.8
	var tz: float = land.z - 3.5
	var tx: float = land.x
	R.base_e = e
	R.TB = block(Vector3(tx, floor_y, tz), Vector3(10, 6, 12), "stone")    # forecourt z tz+6 .. tz-6
	checkpoint(Vector3(tx + 3.5, floor_y, tz + 4.0), 0)
	hint_zone(Vector3(tx, floor_y + 0.5, tz + 1.0), 3.0, "A lantern beneath the grate throws your shadow up.  Climb.", 6.0)
	block(Vector3(tx, floor_y + 16.0, tz - 6.5), Vector3(12, 22, 1), "stone")
	block(Vector3(tx - 6.5, floor_y + 16.0, tz - 2.0), Vector3(1, 22, 10), "stone")
	block(Vector3(tx + 6.5, floor_y + 16.0, tz - 2.0), Vector3(1, 22, 10), "stone")
	R.stages = []
	var gy := floor_y + 0.6
	var s_side := 1.0
	for k in 4:
		var gxk := tx + s_side * 1.8
		var gcz := tz - 2.0
		var gr := grate(Vector3(gxk, gy, gcz), Vector3(3.0, 0.3, 3.0))
		if k == 0:
			for cx in [-1.3, 1.3]:
				for cz in [-1.3, 1.3]:
					pillar(Vector3(gxk + cx, gy - 0.3, gcz + cz), 0.12, 0.3, "dark", 6)
		var lp := lamp(Vector3(gxk, gy - 0.85 if k > 0 else floor_y + 0.22, gcz), 6.0, 3.5, {"visual": "lantern"})
		var cy := gy + 3.0
		var cn := canopy(Vector3(gxk, cy, gcz), 3.0, 3.0, Color(1.0, 0.85, 0.6))
		R.stages.append({"grate": gr, "canopy": cn, "stand": Vector3(gxk, gy, gcz)})
		# plank from this canopy across to the next grate (same height, other side)
		block(Vector3(tx, cy, gcz + 1.2), Vector3(0.9, 0.3, 0.6), "wood")
		block(Vector3(tx, cy, gcz), Vector3(0.62, 0.3, 3.0), "wood")
		gy = cy
		s_side = -s_side
	# the top floor sits where the next grate would be
	var top_y: float = gy
	R.top_y = top_y
	R.TOP = block(Vector3(tx + s_side * 2.6, top_y, tz - 2.0), Vector3(4.6, 1.0, 9.0), "marble")
	goal(Vector3(tx + s_side * 2.6, top_y, tz - 2.0))
	var bell := MeshInstance3D.new()
	var bm := CylinderMesh.new()
	bm.top_radius = 0.6
	bm.bottom_radius = 1.2
	bm.height = 1.6
	bell.mesh = bm
	bell.material_override = mat("brass")
	bell.position = Vector3(tx, top_y + 5.5, tz - 2.0)
	deco.add_child(bell)
	block(Vector3(tx, top_y + 6.6, tz - 2.0), Vector3(14, 0.4, 12), "stone")
	var tzv := tz

	# ---------------------------------------------------------------- scenery: the town at night
	for i in 40:
		var zz := randf_range(10, tzv - 30.0)
		var sx := -1.0 if i % 2 == 0 else 1.0
		house(Vector3(sx * randf_range(12, 40), -4.0, zz), Vector3(randf_range(6, 10), randf_range(8, 22), randf_range(6, 9)), randf_range(-15, 15))
		if randf() < 0.6:
			deco_lantern(Vector3(sx * randf_range(10, 14), randf_range(1.0, 5.0), zz))
	hills(Vector3(0, -4, -40), 260, 22, Color(0.08, 0.09, 0.16), 30, 80, 61)
	# stars
	var stars := CPUParticles3D.new()
	stars.amount = 400
	stars.lifetime = 1000.0
	stars.preprocess = 1.0
	stars.explosiveness = 1.0
	stars.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE_SURFACE
	stars.emission_sphere_radius = 400.0
	stars.gravity = Vector3.ZERO
	stars.initial_velocity_max = 0.0
	var qm := QuadMesh.new()
	qm.size = Vector2(1.2, 1.2)
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	sm.albedo_color = Color(0.9, 0.92, 1.0)
	qm.material = sm
	stars.mesh = qm
	stars.position = Vector3(0, 0, -40)
	deco.add_child(stars)
	# the moon
	var moon := MeshInstance3D.new()
	var mm := SphereMesh.new()
	mm.radius = 14.0
	mm.height = 28.0
	moon.mesh = mm
	var moon_m := StandardMaterial3D.new()
	moon_m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	moon_m.albedo_color = Color(0.95, 0.95, 1.0)
	moon.material_override = moon_m
	moon.position = -light_system.sun_dir * 380.0 + Vector3(0, 0, -40)
	moon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	deco.add_child(moon)
	if OS.get_cmdline_user_args().has("--points"):
		_debug_points.call_deferred()


func route() -> Array:
	var r: Array = [
		["goto", Vector3(1.5, 0, -3.0), 0.4],
		["goto", R.e1, 0.15],
		["cast", R.Q1],
		["goto", R.e2, 0.15],
		["cast", R.Q2],
		["expect_cp", 0],
		["goto", R.e3, 0.15],
		["wait_cast", R.Q3, 10.0],
		["expect_cp", 1],
	]
	for k in 3:
		r.append(["goto", R.roof_edges[k], 0.15])
		r.append(["wait_cast", R.roofs[k], 12.0])
		if k == 1:
			r.append(["expect_cp", 2])
	r.append(["goto", R.base_e, 0.15])
	r.append(["wait_cast", R.TB, 12.0])
	r.append(["expect_cp", 3])
	for k in 4:
		var st: Dictionary = R.stages[k]
		if k == 0:
			r.append(["goto", st.stand + Vector3(0, 0, 2.2), 0.2])
			r.append(["hold", {"move": Vector2(0, -1), "jump": true, "t": 0.3}])
		r.append(["goto", st.stand, 0.2])
		r.append(["wait_cast", st.canopy, 6.0])
		if k < 3:
			r.append(["goto", R.stages[k + 1].stand, 0.2])
	r.append(["goto", goal_node.global_position, 0.8])
	r.append(["expect_goal"])
	return r


func _debug_points() -> void:
	print("L6 roof_edges=", R.roof_edges, " base_e=", R.base_e)
	for s in R.stages:
		print("L6 stage stand=", s.stand)
	print("L6 goal=", goal_node.global_position)
