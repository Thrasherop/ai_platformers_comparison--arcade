extends LevelBase
## IV. AFTERNOON - Cloudbreak Aqueduct.
## Sun 40 deg: a standing cast reaches less far than a jump, so the afternoon is about
## MOMENTUM: run, jump, cast near the apex and carry your speed across the broken spans.
## New: drifting clouds put you in shade (no shadow, no cast); a water-wheel of gondolas.

var R := {}
var segs: Array = []   # [body, top_y, z_start, z_end]


func setup() -> void:
	music_mode = "afternoon"
	kill_y = -30.0
	E.sun_elev = 40.0
	E.sun_az = 0.0
	E.sun_color = Color(1.0, 0.86, 0.62)
	E.sun_energy = 2.2
	E.sky_top = Color(0.28, 0.45, 0.78)
	E.sky_horizon = Color(0.88, 0.85, 0.78)
	E.ground_horizon = Color(0.72, 0.7, 0.6)
	E.ground_bottom = Color(0.3, 0.3, 0.25)
	E.ambient = Color(0.65, 0.65, 0.72)
	E.ambient_energy = 0.55
	E.fog_color = Color(0.9, 0.84, 0.72)
	E.fog_density = 0.0026
	E.vfog = 0.012
	E.vfog_albedo = Color(1.0, 0.93, 0.8)
	E.shadow_dist = 170.0


## One span of aqueduct: channel deck from z0 down to z1 at height y, with arches beneath.
func span(z0: float, z1: float, y: float, arches := true) -> CollisionObject3D:
	var L := z0 - z1
	var b := block(Vector3(0, y, (z0 + z1) * 0.5), Vector3(4.4, 1.6, L), "stone")
	water_strip(Vector3(0, y + 0.02, (z0 + z1) * 0.5), Vector2(1.4, L - 0.4), 0.06)
	if arches:
		var n := maxi(1, int(L / 6.0))
		for i in n + 1:
			var z := z0 - i * (L / n)
			if i > 0 and i < n:
				pillar(Vector3(0, y - 1.6, z), 0.9, 40.0 + y, "stone", 8)
			else:
				var zz := z - 0.9 if i == 0 else z + 0.9
				deco_box(Vector3(0, (y - 1.6 - 36.0) * 0.5, zz), Vector3(4.0, y - 1.6 + 36.0, 1.8), "stone", 0.0, y - 1.6)
	segs.append([b, y, z0, z1])
	return b


func gondola_wheel(center: Vector3, radius: float, count: int, period: float) -> Array:
	var out: Array = []
	for i in count:
		var g := block(center, Vector3(2.8, 0.5, 2.8), "wood", 0, {"mode": "wheel", "axis": Vector3.RIGHT, "radius": radius, "period": period, "phase": float(i) / count})
		out.append(g)
		# hanging frame (visual, rides with the gondola)
		var post := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.05
		cm.bottom_radius = 0.05
		cm.height = 2.2
		post.mesh = cm
		post.material_override = mat("iron")
		post.position = Vector3(0, 1.1, 0)
		g.add_child(post)
	# hub and spokes (visual)
	var hub := MeshInstance3D.new()
	var hm := CylinderMesh.new()
	hm.top_radius = 0.7
	hm.bottom_radius = 0.7
	hm.height = 1.0
	hub.mesh = hm
	hub.material_override = mat("iron")
	hub.rotation.z = PI / 2
	hub.position = center + Vector3(3.2, 0, 0)
	deco.add_child(hub)
	var ring := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = radius - 0.15
	tm.outer_radius = radius + 0.15
	tm.rings = 48
	ring.mesh = tm
	ring.material_override = mat("wood")
	ring.rotation.z = PI / 2
	ring.position = center + Vector3(3.2, 0, 0)
	deco.add_child(ring)
	return out


func cloud_over(z_ground: float, x0: float, size := Vector3(16, 3, 14), vx := 3.5, alt := 26.0) -> void:
	# a cloud at altitude alt shades the ground displaced along the sun direction
	var d := light_system.sun_dir
	var t := alt / -d.y
	var off := Vector3(d.x, 0, d.z) * t
	cloud(Vector3(x0, alt, z_ground) - off, size, vx, -75.0, 75.0)


func build() -> void:
	seed(44)
	# ---------------------------------------------------------------- A. the hill station
	block(Vector3(0, 0, 12), Vector3(14, 6, 10), "tile")
	spawn(Vector3(0, 0, 13), 0)
	R.A = span(7.0, -12.0, 0.0, false)
	plaque(Vector3(-4.0, 0, 14.0), "Aqueduct of the Hours.  Water once ran here fast enough to turn the mill wheels of Cadran.\nStay out of the channel.", 3.0)
	hint_zone(Vector3(0, 0.5, -3.0), 3.0, "The afternoon sun is higher. Casting alone won't reach far.  RUN, jump, and cast near the top of your jump.", 7.0)
	house(Vector3(-5, 0, 12), Vector3(3.5, 4, 4), 0)

	# ---------------------------------------------------------------- B, C: broken spans (run-jump-cast)
	R.B = span(-18.5, -30.0, -1.5)
	R.C = span(-36.5, -47.0, -3.0)
	checkpoint(Vector3(1.2, -1.5, -21.0), 0)
	cloud_over(-25.0, -40.0, Vector3(18, 3, 16), 3.2)
	cloud_over(-42.0, 10.0, Vector3(16, 3, 14), 3.2)
	hint_zone(Vector3(0, -1.0, -26.0), 3.0, "Clouds steal your shadow.  Wait for the sun.", 5.0)

	# ---------------------------------------------------------------- D. the water-wheel
	checkpoint(Vector3(1.2, -3.0, -40.0), 0)
	var wc := Vector3(0, -4.2, -55.5)
	R.WHEEL = gondola_wheel(wc, 5.2, 4, 12.0)
	R.D = span(-64.0, -76.0, -4.5)
	hint_zone(Vector3(0, -2.5, -45.5), 2.5, "Ride the wheel.  Step off when you're level with the far side.", 5.0)
	plaque(Vector3(1.8, -4.5, -66.0), "The mill wheel still turns, though the mill has gone.\nSome things keep time out of habit.", 3.0)
	# optional Stray Minute: on a lone ruined arch off to the side
	pillar(Vector3(7.5, -9.0, -60.0), 1.2, 30.0, "stone", 8)
	minute(Vector3(7.5, -7.9, -60.0))

	# ---------------------------------------------------------------- E-H. the cloud race
	checkpoint(Vector3(1.2, -4.5, -70.0), 0)
	R.E = span(-82.5, -90.0, -6.0)
	R.F = span(-96.5, -103.0, -7.5)
	R.G = span(-109.5, -116.0, -9.0)
	R.H = block(Vector3(0, -10.5, -130.0), Vector3(16, 3, 16), "tile")   # the castellum, z -122 .. -138
	pillar(Vector3(0, -13.5, -130.0), 6.0, 30.0, "stone", 12)
	goal(Vector3(0, -10.5, -132.0))
	hint_zone(Vector3(0, -4.0, -74.0), 3.0, "A long gap in the clouds is coming.  Don't stop.", 5.0)
	cloud_over(-90.0, -30.0, Vector3(22, 3, 30), 4.0)
	cloud_over(-104.0, 35.0, Vector3(22, 3, 30), 4.0)

	# ---------------------------------------------------------------- scenery
	water_strip(Vector3(-6, -35.5, -60), Vector2(14, 400), 0.02)
	block(Vector3(0, -36.0, -60), Vector3(160, 4, 400), "moss")
	for i in 40:
		tree(Vector3(randf_range(-60, 60), -36.0, randf_range(-200, 40)), randf_range(1.2, 2.0))
	for i in 10:
		var zz := randf_range(-160, 0)
		cloud(Vector3(randf_range(-70, 70), randf_range(34, 48), zz - 60.0), Vector3(randf_range(14, 26), 4, randf_range(12, 20)), randf_range(2.5, 4.5), -90.0, 90.0)
	tower_landmark(Vector3(35, -36, -330), 2.2)
	for i in 10:
		house(Vector3(20 + (i % 4) * 10, -36, -300 - int(i / 4) * 12), Vector3(8, 12 + (i % 3) * 4, 7), (i * 17) % 30 - 15)
	hills(Vector3(0, -36, -80), 300, 24, Color(0.55, 0.58, 0.5), 30, 90, 41)


func route() -> Array:
	return [
		["goto", Vector3(0, 0, -8.0)],
		["run_jump_cast", R.B, {"move": Vector2(0, -1), "runup": 0.5, "verify": R.B, "retry": 60}],
		["expect_cp", 0],
		["goto", Vector3(0, -1.5, -26.0)],
		["run_jump_cast", R.C, {"move": Vector2(0, -1), "runup": 0.5, "verify": R.C, "retry": 60}],
		["expect_cp", 1],
		["goto", Vector3(0, -3.0, -46.2)],
		["wait_cast", R.WHEEL, 20.0],
		["wait_until_z", -60.5, 14.0],
		["hold", {"move": Vector2(0, -1), "jump": true, "t": 0.6}],
		["expect_floor", R.D],
		["expect_cp", 2],
		["goto", Vector3(0, -4.5, -72.0)],
		["run_jump_cast", R.E, {"move": Vector2(0, -1), "runup": 0.5, "verify": R.E, "retry": 60}],
		["goto", Vector3(0, -6.0, -86.5)],
		["run_jump_cast", R.F, {"move": Vector2(0, -1), "runup": 0.5, "verify": R.F, "retry": 60}],
		["goto", Vector3(0, -7.5, -99.5)],
		["run_jump_cast", R.G, {"move": Vector2(0, -1), "runup": 0.5, "verify": R.G, "retry": 60}],
		["goto", Vector3(0, -9.0, -112.5)],
		["run_jump_cast", R.H, {"move": Vector2(0, -1), "runup": 0.5, "verify": R.H, "retry": 60}],
		["goto", goal_node.global_position + Vector3(0, 0, 2.7), 0.3],
		["expect_goal"],
	]
