extends LevelBase
## III. NOON - The Cistern.
## Sun 86 deg: the shadow hides under your feet. New: grates (light passes, you don't),
## skylit shafts in a dark cistern (shade everywhere else), mirror beams (a local "dawn"),
## a ferry you drop onto through a grate, and the Sun Well: a floor mirror throws light UP,
## so your shadow climbs through paper canopies to the sky.

var R := {}


func setup() -> void:
	music_mode = "noon"
	kill_y = -19.4
	E.sun_elev = 86.0
	E.sun_az = 0.0
	E.sun_color = Color(1.0, 0.97, 0.9)
	E.sun_energy = 1.7
	E.sky_top = Color(0.12, 0.3, 0.75)
	E.sky_horizon = Color(0.6, 0.78, 0.95)
	E.ground_horizon = Color(0.6, 0.62, 0.66)
	E.ground_bottom = Color(0.1, 0.1, 0.12)
	E.ambient = Color(0.45, 0.55, 0.7)
	E.ambient_energy = 0.28
	E.fog_color = Color(0.55, 0.62, 0.7)
	E.fog_density = 0.006
	E.vfog = 0.03
	E.vfog_albedo = Color(1.0, 0.97, 0.9)
	E.vfog_anis = 0.2
	E.exposure = 0.9
	E.sun_angular = 0.3
	cam_distance = 7.0


## Solid ceiling slab over [x0,x1]x[z1,z0] with rectangular skylights.
## holes: Rect2(x, z_max, w, d) extending toward -z. grated: whether the hole gets a grate.
func ceiling(y_top: float, x0: float, x1: float, z0: float, z1: float, holes: Array, grated: Array, cell := 2.0) -> void:
	var z := z0
	while z > z1 + 0.01:
		var x := x0
		var run_start := x0
		var in_run := false
		while x < x1 - 0.01:
			var cx := x + cell * 0.5
			var cz := z - cell * 0.5
			var hole := false
			for h in holes:
				var r: Rect2 = h
				if cx > r.position.x and cx < r.position.x + r.size.x and cz < r.position.y and cz > r.position.y - r.size.y:
					hole = true
			if not hole and not in_run:
				run_start = x
				in_run = true
			if hole and in_run:
				block(Vector3((run_start + x) * 0.5, y_top, cz), Vector3(x - run_start, 1.2, cell), "stone")
				in_run = false
			x += cell
		if in_run:
			block(Vector3((run_start + x1) * 0.5, y_top, z - cell * 0.5), Vector3(x1 - run_start, 1.2, cell), "stone")
		z -= cell
	for i in holes.size():
		if grated[i]:
			var r: Rect2 = holes[i]
			grate(Vector3(r.position.x + r.size.x * 0.5, y_top, r.position.y - r.size.y * 0.5), Vector3(r.size.x, 0.25, r.size.y))


func column(x: float, z: float, y0: float, y1: float) -> void:
	pillar(Vector3(x, y1, z), 0.45, y1 - y0, "marble", 10)
	deco_box(Vector3(x, y1 - 0.25, z), Vector3(1.2, 0.5, 1.2), "marble")


func water(top: Vector3, size: Vector2) -> void:
	var b := gloom(top, Vector3(size.x, 1.0, size.y))
	var mi: MeshInstance3D = b.get_child(1)
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/water.gdshader")
	sm.set_shader_parameter("deep", Color(0.02, 0.08, 0.1))
	sm.set_shader_parameter("shallow", Color(0.1, 0.3, 0.32))
	sm.set_shader_parameter("noise_tex", Fx.noise_tex())
	mi.material_override = sm


func beam_land(feet: Vector3, dir: Vector3, target_y: float, lift := 0.0) -> Vector3:
	var c := feet + Vector3.UP * (Player.CENTER_H + lift)
	dir = dir.normalized()
	var p := c + dir * ((target_y - c.y) / dir.y)
	p.y = target_y
	return p


func build() -> void:
	seed(33)
	# ---------------------------------------------------------------- A. the noon piazza
	R.P = block(Vector3(0, 0, 2), Vector3(16, 1.2, 16), "cobble")          # z 10 .. -6
	spawn(Vector3(0, 0, 7), 0)
	block(Vector3(-5, 0, -8), Vector3(6, 1.2, 4), "cobble")
	block(Vector3(5, 0, -8), Vector3(6, 1.2, 4), "cobble")
	R.G0 = grate(Vector3(0, 0, -8), Vector3(4, 0.3, 4))
	block(Vector3(0, 14, -12), Vector3(20, 14, 4), "ochre")                # town hall facade
	block(Vector3(-9, 6, 2), Vector3(2, 7, 16), "rose")
	block(Vector3(9, 6, 2), Vector3(2, 7, 16), "sky")
	for i in 4:
		pot(Vector3(-6.5 + i * 4.3, 0, 9.0))
	deco_box(Vector3(-4.5, 0.5, 3.0), Vector3(3, 1.0, 3), "marble")        # fountain basin
	pillar(Vector3(-4.5, 2.2, 3.0), 0.25, 2.2, "marble")
	plaque(Vector3(3.5, 0, 5.0), "At noon the shadow hides beneath the feet.\nLook down. Look through.", 3.0)
	hint_zone(Vector3(0, 0.5, -4.5), 2.5, "On solid ground your shadow has nowhere to go.  Stand on the grate.", 5.0)

	# ---------------------------------------------------------------- B. W1 and the mirror beam
	R.W1 = block(Vector3(0, -7, -13), Vector3(6, 3, 14), "stone")         # z -6 .. -20
	checkpoint(Vector3(2.0, -7, -12.5), 0)
	R.W1b = block(Vector3(0, -7, -21.5), Vector3(4, 3, 3), "stone")       # mirror balcony z -20 .. -23
	var bdir := Vector3(0, -0.2, -1).normalized()
	beam(Vector3(0, -6.9, -20.3), bdir, 16.0, 1.6, false)
	var m := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(2.8, 2.8, 0.08)
	m.mesh = bm
	m.material_override = mat("brass")
	m.position = Vector3(0, -3.6, -21.6)
	m.rotation.x = deg_to_rad(-50)
	deco.add_child(m)
	hint_zone(Vector3(0, -6.5, -21.0), 2.0, "A mirror bends the noon sun sideways.  Inside its beam, your shadow follows the beam.", 6.0)
	R.e_beam = Vector3(0, -7, -21.6)
	var w2 := beam_land(R.e_beam, bdir, -10.0)
	R.W2 = block(Vector3(0, -10, w2.z - 2.0), Vector3(5, 3, 10), "stone")   # z w2+3 .. w2-7
	var w2_end := w2.z - 7.0

	# ---------------------------------------------------------------- C. the ferry grate
	var gz := w2_end - 1.5
	R.G2 = grate(Vector3(0, -10, gz), Vector3(1.6, 0.3, 3.0))
	checkpoint(Vector3(1.7, -10, w2.z - 1.0), 0)
	hint_zone(Vector3(0, -9.5, gz + 1.0), 2.0, "The ferry passes beneath.  Wait for it.", 5.0)
	R.FERRY = block(Vector3(0, -17.5, gz), Vector3(3.2, 1.0, 3.8), "wood", 0,
		{"points": [Vector3(0, 0, 3.0), Vector3(0, 0, -22.0)], "period": 11.0, "pause": 0.4, "phase": 0.5})
	R.ferry_end_z = gz - 22.0

	# ---------------------------------------------------------------- D. landing under S3
	var lz: float = R.ferry_end_z - 5.6
	R.L = block(Vector3(0, -17.5, lz), Vector3(8, 3, 7), "stone")          # z lz+3.5 .. lz-3.5
	checkpoint(Vector3(2.8, -17.5, lz + 1.5), 0)
	# the ferry dock: two warm lanterns mark where to step off (decorative light, not a shadow source)
	for sx in [-1.9, 1.9]:
		pillar(Vector3(sx, -16.3, lz + 3.2), 0.1, 1.2, "dark", 6)
		model("res://assets/models/lantern.glb", Vector3(sx, -15.9, lz + 3.2), 0.45, 0.0, false)
		var dl := OmniLight3D.new()
		dl.light_color = Color(1.0, 0.62, 0.3)
		dl.light_energy = 2.5
		dl.omni_range = 6.0
		dl.position = Vector3(sx, -15.9, lz + 3.2)
		deco.add_child(dl)
	plaque(Vector3(-3.0, -17.5, lz - 1.0), "Carved into the cistern wall:\nWE KEPT THE WATER.  THE SUN KEPT THE HOURS.  NEITHER WAS LATE.", 3.0)

	# ---------------------------------------------------------------- E. the turning mirror
	# A mirror on a slowly turning post: its beam sweeps round like a lighthouse at noon.
	# Stand at the pivot and cast when your shadow swings onto the well's floor.
	var wz := lz - 17.5
	R.wz = wz
	R.e_turn = Vector3(0, -17.5, lz - 3.0)
	var turn_dir := Vector3(0, -0.076, -1).normalized()
	R.TURN = beam(R.e_turn + Vector3(0, 0.6, 0), turn_dir, 18.0, 1.5, false, 0.9)
	R.TURN.sweep_arc = deg_to_rad(70.0)
	var tm := MeshInstance3D.new()
	var tbm := CylinderMesh.new()
	tbm.top_radius = 0.9
	tbm.bottom_radius = 0.9
	tbm.height = 0.08
	tm.mesh = tbm
	tm.material_override = mat("brass")
	tm.position = R.e_turn + Vector3(0, 0.04, 0)
	deco.add_child(tm)
	hint_zone(R.e_turn + Vector3(0, 0.5, 1.5), 2.5, "A swinging mirror.  Stand on the brass disc and cast as your shadow swings across the well.", 6.0)
	R.WB = block(Vector3(0, -18.0, wz), Vector3(10, 3, 10), "stone")       # well base z wz+5 .. wz-5

	# ---------------------------------------------------------------- F. the Sun Well: a spiral of paper
	var up_beam := beam(Vector3(0, -17.95, wz), Vector3.UP, 22.0, 4.2)
	up_beam.shadow_range = 4.5   # scattered light: a crisp shadow only reaches the next canopy
	hint_zone(Vector3(0, -17.5, wz + 3.5), 3.0, "A mirror in the floor throws the light UP.  Your shadow climbs — find where each canopy overlaps the next.", 7.0)
	var cano: Array = []
	var cy := -15.0
	for k in 7:
		var ang := k * PI * 0.5
		var cpos := Vector3(cos(ang) * 1.5, cy, wz + sin(ang) * 1.5)
		var motion := {}
		if k == 2 or k == 5:
			var tang := Vector3(-sin(ang), 0, cos(ang))
			motion = {"points": [tang * -0.9, tang * 0.9], "period": 4.2, "pause": 0.3, "phase": 0.2 * k}
		cano.append(canopy(cpos, 2.4, 2.4, Color(1.0, 0.9, 0.72), motion))
		cy += 2.9
	R.CAN = cano
	R.top_y = cy - 2.9
	checkpoint(Vector3(-3.5, -18.0, wz + 3.0), 0)
	# surface terrace around the well mouth (the mouth spans z wz+6 .. wz-4)
	R.T = block(Vector3(0, 1.0, wz - 10.0), Vector3(16, 4, 12), "tile")    # z wz-4 .. wz-16
	R.TW = block(Vector3(-10, 1.0, wz - 5.0), Vector3(8, 4, 22), "tile")    # x -14..-6, z wz+6 .. wz-16
	block(Vector3(10, 1.0, wz - 5.0), Vector3(8, 4, 22), "tile")
	block(Vector3(0, 1.0, wz + 8.0), Vector3(28, 4, 4), "tile")            # behind the mouth
	goal(Vector3(-3.0, 1.0, wz - 10.0))
	# optional Stray Minute: a small canopy off the spiral, reached by a jump from canopy 4
	canopy(Vector3(3.7, -1.6, wz - 2.3), 1.4, 1.4, Color(1.0, 0.85, 0.6))
	minute(Vector3(3.7, -0.6, wz - 2.3))

	# ---------------------------------------------------------------- the cistern shell
	var z_end := wz - 8.0
	var holes := [
		Rect2(-2.0, -19.0, 4.0, 4.0),              # S1 over the mirror balcony
		Rect2(-3.0, gz + 3.0, 6.0, 6.0),           # S2 over the ferry grate
		Rect2(-4.0, lz + 3.0, 8.0, 6.0),           # S3 over the landing
		Rect2(-6.0, wz + 6.0, 12.0, 10.0),         # the Sun Well mouth (open)
	]
	ceiling(-0.6, -14.0, 14.0, -10.0, z_end, holes, [true, true, true, false])
	block(Vector3(-15, 0, (z_end - 10.0) * 0.5), Vector3(2, 22, absf(z_end) + 2.0), "stone")
	block(Vector3(15, 0, (z_end - 10.0) * 0.5), Vector3(2, 22, absf(z_end) + 2.0), "stone")
	block(Vector3(0, 0, z_end - 1.0), Vector3(32, 22, 2), "stone")
	water(Vector3(0, -19.6, (z_end - 8.0) * 0.5), Vector2(30, absf(z_end) + 4.0))
	var zz := -14.0
	while zz > z_end:
		for xx in [-11.0, -6.5, 6.5, 11.0]:
			if not (zz < wz + 8.0 and zz > wz - 8.0 and absf(xx) < 8.0):
				column(xx, zz, -20.0, -1.2)
		zz -= 8.0

	# ---------------------------------------------------------------- scenery (surface)
	for i in 16:
		var a := TAU * i / 16.0
		house(Vector3(cos(a) * 45, -2, sin(a) * 45 - 40), Vector3(8, randf_range(10, 20), 7), rad_to_deg(-a))
	tower_landmark(Vector3(-30, 0, -170), 1.8)
	hills(Vector3(0, -30, -60), 280, 22, Color(0.55, 0.62, 0.72), 30, 90, 31)


func route() -> Array:
	var r := [
		["goto", Vector3(0, 0, -8.0)],
		["cast", R.W1],
		["expect_cp", 0],
		["goto", R.e_beam],
		["cast", R.W2],
		["expect_cp", 1],
		["goto", Vector3(0, -10, R.G2.global_position.z)],
		["wait_cast", R.FERRY, 14.0],
		["wait_until_z", R.ferry_end_z + 0.3, 15.0],
		["goto", Vector3(0, -17.5, R.ferry_end_z - 5.0)],
		["expect_cp", 2],
		["goto", R.e_turn, 0.12],
		["wait_cast", R.WB, 12.0],
		["expect_cp", 3],
	]
	for k in 7:
		var prev: Node3D = R.CAN[k - 1] if k > 0 else R.CAN[0]
		r.append(["wait_cast", R.CAN[k], 10.0, {"track": [prev, R.CAN[k]]}])
	r.append(["goto", Vector3(-2.4, R.top_y, R.wz), 0.2])
	r.append(["hold", {"move": Vector2(-1, 0), "jump": true, "t": 0.9}])
	r.append(["expect_floor", R.TW])
	r.append(["goto", Vector3(-7.5, 1.0, R.wz - 7.0), 0.3])
	r.append(["goto", goal_node.global_position + Vector3(0, 0, 2.7), 0.3])
	r.append(["expect_goal"])
	return r
