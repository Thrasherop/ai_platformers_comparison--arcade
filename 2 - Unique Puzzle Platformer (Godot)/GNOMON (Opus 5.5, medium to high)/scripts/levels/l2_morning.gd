extends LevelBase
## II. MORNING - The Laundry Terraces.
## Sun 32 deg. New: cloth. Your shadow lands on sheets and you step out on the far side,
## keeping your momentum. Sheets slide on pulley lines; awnings bounce (hold jump = higher).
## Finale: a chain through a washing line strung across the ravine.

var R := {}
const SHEET_COLORS := [Color(0.98, 0.97, 0.94), Color(1.0, 0.78, 0.35), Color(0.55, 0.75, 0.98), Color(0.98, 0.55, 0.55), Color(0.6, 0.9, 0.75)]


func setup() -> void:
	music_mode = "morning"
	kill_y = -30.0
	E.sun_elev = 32.0
	E.sun_az = 8.0
	E.sun_color = Color(1.0, 0.93, 0.8)
	E.sun_energy = 2.1
	E.sky_top = Color(0.22, 0.45, 0.85)
	E.sky_horizon = Color(0.72, 0.84, 0.95)
	E.ground_horizon = Color(0.75, 0.8, 0.85)
	E.ground_bottom = Color(0.3, 0.3, 0.35)
	E.ambient = Color(0.62, 0.7, 0.88)
	E.ambient_energy = 0.7
	E.fog_color = Color(0.78, 0.86, 0.96)
	E.fog_density = 0.0028
	E.vfog = 0.01
	E.vfog_albedo = Color(1, 0.97, 0.92)


func sheet(x: float, z: float, y_bot: float, y_top: float, w: float, ci := 0, motion := {}, stripes := 0.0) -> CollisionObject3D:
	var c: Color = SHEET_COLORS[ci % SHEET_COLORS.size()]
	return cloth(Vector3(x, (y_bot + y_top) * 0.5, z), Vector3(w, y_top - y_bot, 0.06), c, Vector3.ZERO, motion, stripes, Color(0.25, 0.42, 0.78))


func rope(x0: float, x1: float, y: float, z: float) -> void:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.025
	cm.bottom_radius = 0.025
	cm.height = absf(x1 - x0)
	mi.mesh = cm
	mi.material_override = mat("wood")
	mi.rotation.z = PI / 2
	mi.position = Vector3((x0 + x1) * 0.5, y, z)
	deco.add_child(mi)


func awning(top: Vector3, w: float, d: float, stripes := 3.0) -> CollisionObject3D:
	var a := cloth(top - Vector3(0, 0.04, 0), Vector3(w, d, 0.08), Color(0.95, 0.92, 0.85), Vector3(90, 0, 0), {}, stripes, Color(0.8, 0.25, 0.2))
	a.add_to_group("bouncy")
	for sx in [-1, 1]:
		deco_box(Vector3(top.x + sx * w * 0.5, top.y - 1.2, top.z + d * 0.5), Vector3(0.08, 2.4, 0.08), "wood")
	return a


## Row of solid townhouses flanking the path (keeps you in the street and frames the view).
func street_walls(z0: float, z1: float, y_base: float, x_in: float, h: float) -> void:
	var z := z0
	var i := 0
	while z > z1:
		var dz := randf_range(5.0, 8.0)
		var hh := h + randf_range(-1.5, 2.5)
		for sx in [-1.0, 1.0]:
			var style: String = ["stucco", "ochre", "rose", "sky", "plaster"][(i * 3 + int(sx) + 7) % 5]
			block(Vector3(sx * (x_in + 2.5), y_base + hh, z - dz * 0.5), Vector3(5, hh + 20, dz - 0.2), style)
			# shutters
			var sh := MeshInstance3D.new()
			var bm := BoxMesh.new()
			bm.size = Vector3(0.06, 1.2, 0.9)
			sh.mesh = bm
			var m := StandardMaterial3D.new()
			m.albedo_color = [Color(0.2, 0.4, 0.7), Color(0.25, 0.55, 0.5), Color(0.75, 0.55, 0.2)][i % 3]
			sh.material_override = m
			sh.position = Vector3(sx * x_in - sx * 0.03, y_base + hh - 1.6, z - dz * 0.5)
			deco.add_child(sh)
			if randf() < 0.45:
				bougainvillea(Vector3(sx * x_in - sx * 0.25, y_base + hh - 0.3, z - dz * randf_range(0.2, 0.8)), 1.1, 8)
		z -= dz
		i += 1


func build() -> void:
	seed(22)
	# ---------------------------------------------------------------- A. rooftop start, the laundry wall
	R.A = block(Vector3(0, 0, -2), Vector3(8, 10, 16), "tile")
	spawn(Vector3(0, 0, 3.5), 0)
	street_walls(6.0, -30.0, 0.0, 4.0, 5.0)
	R.S1 = sheet(0, -6.0, 0.35, 3.2, 8.2, 0)
	rope(-4.2, 4.2, 3.25, -6.0)
	plaque(Vector3(2.8, 0, 2.0), "Chalk on the wall, in a child's hand:\nTHE SHEETS ARE NOT WALLS. THE SUN KNOWS.", 3.0)
	hint_zone(Vector3(0, 0.5, -4.2), 2.2, "Your shadow lands on the sheet.  Cast — and step out the other side.", 5.0)

	# ---------------------------------------------------------------- B. sheet over a gap: run at it
	R.B = block(Vector3(0, -2, -21.5), Vector3(8, 12, 13), "tile")    # z -15 .. -28
	R.S2 = sheet(0, -12.5, -2.3, 2.4, 8.2, 1)
	rope(-4.2, 4.2, 2.45, -12.5)
	hint_zone(Vector3(0, 0.5, -8.5), 2.0, "You keep your momentum through a Cast.  Run at the sheet, jump, and step through.", 6.0)
	checkpoint(Vector3(2.4, -2, -17.0), 0)
	water_pool(Vector3(0, -14, -25), Vector2(14, 60))

	# ---------------------------------------------------------------- C. sliding sheets on a pulley line
	street_walls(-30.0, -52.0, -4.0, 5.0, 6.0)
	for i in 3:
		var sx := -4.0 + i * 4.0
		sheet(sx, -31.0, -2.8, 0.8, 2.8, i + 2, {"points": [Vector3(-2.0, 0, 0), Vector3(2.0, 0, 0)], "period": 4.0, "phase": 0.0, "pause": 0.2}, 2.5 if i == 1 else 0.0)
	rope(-7.0, 7.0, 0.85, -31.0)
	for gx in [-2.2, 0.0, 2.2]:
		glint(Vector3(gx, -1.6, -33.6), 0.8)
	R.C = block(Vector3(0, -3.6, -42.75), Vector3(10, 12, 14.5), "tile")   # z -35.5 .. -50
	hint_zone(Vector3(0, -1.5, -26.5), 2.5, "Wait for a sheet. Jump, step through it, and let a glint of sunlight carry you on.", 6.0)
	checkpoint(Vector3(3.2, -3.6, -38.5), 0)

	# ---------------------------------------------------------------- D. the awning and the house
	R.W = block(Vector3(0, -0.5, -54.0), Vector3(13, 14, 8), "stucco")    # house: roof z -50 .. -58
	R.AW = awning(Vector3(0, -3.1, -48.6), 4.0, 2.4)
	hint_zone(Vector3(0, -3.5, -45.0), 2.5, "Awnings bounce.  Hold jump as you land to bounce higher.", 5.0)
	R.alley = block(Vector3(0, -7, -67.0), Vector3(6, 12, 18), "cobble")   # z -58 .. -76
	block(Vector3(-4.0, -3.5, -67.0), Vector3(2, 12, 18), "stucco")
	block(Vector3(4.0, -3.5, -67.0), Vector3(2, 12, 18), "stucco")
	R.AW2 = awning(Vector3(0, -4.0, -61.5), 5.6, 5.0, 5.0)
	plaque(Vector3(-2.2, -7, -70.0), "SIGNORA BRUNI'S LAUNDRY.\nSheets pressed while you wait.  Shadows free of charge.", 3.0)
	checkpoint(Vector3(1.0, -7, -72.0), 0)
	# a drying awning on the roof "closer to the sun": high bounce reaches the Stray Minute
	awning(Vector3(-3.5, 0.0, -55.5), 2.4, 2.0, 2.0)
	minute(Vector3(-3.5, 4.3, -55.0))

	# ---------------------------------------------------------------- D2. the drying yard
	# Drop into the yard. An awning bounces you up to a roof whose edge is hung with a sheet:
	# land on the ledge, then cast through the sheet onto the roof.
	R.Y = block(Vector3(0, -9, -81.0), Vector3(8, 12, 10), "tile")            # yard z -76 .. -86
	block(Vector3(-5.0, -3.0, -81.0), Vector3(2, 12, 10), "ochre")
	block(Vector3(5.0, -3.0, -81.0), Vector3(2, 12, 10), "rose")
	R.AW3 = awning(Vector3(0, -8.5, -84.3), 4.0, 2.4, 4.0)
	R.RT = block(Vector3(0, -5.0, -91.6), Vector3(12, 14, 10.8), "stucco")    # roof z -86.2 .. -97
	R.S6 = sheet(0, -86.7, -5.0, -1.4, 10.0, 4)
	rope(-6, 6, -1.35, -86.7)
	hint_zone(Vector3(0, -8.5, -79.0), 2.5, "Bounce, land on the ledge, and step through.", 5.0)
	checkpoint(Vector3(3.8, -5.0, -91.0), 0)
	plaque(Vector3(-3.5, -5.0, -93.0), "Hung out by Signora Bruni at dawn:
FOUR SHEETS, TWO TABLECLOTHS, ONE CURTAIN WITH A HOLE IN IT.", 3.0)

	# ---------------------------------------------------------------- E. the great washing line
	var oz := -21.0
	var oy := 2.0
	R.wl_start = Vector3(0, -5.0, -96.0)
	R.S3 = sheet(0, -80.0 + oz, -10.0 + oy, -4.5 + oy, 7.0, 0)
	rope(-6, 6, -4.45 + oy, -80.0 + oz)
	for gx in [-2.4, 0.0, 2.4]:
		glint(Vector3(gx, -6.0 + oy, -81.4 + oz), 0.9)
		glint(Vector3(gx, -7.7 + oy, -81.4 + oz), 0.9)
	R.S4 = sheet(0.2, -85.0 + oz, -12.5 + oy, -6.5 + oy, 7.0, 3, {}, 2.0)
	rope(-6, 6, -6.45 + oy, -85.0 + oz)
	for gx in [-2.2, 0.2, 2.6]:
		glint(Vector3(gx, -8.5 + oy, -86.4 + oz), 0.9)
		glint(Vector3(gx, -10.2 + oy, -86.4 + oz), 0.9)
	R.S5 = sheet(0.4, -90.0 + oz, -15.0 + oy, -9.0 + oy, 7.0, 1)
	rope(-6, 6, -8.95 + oy, -90.0 + oz)
	R.F = block(Vector3(0, -16 + oy, -103.0 + oz), Vector3(14, 12, 20), "tile")  # z -93 .. -113 (+oz)
	goal(Vector3(0, -16 + oy, -106.0 + oz))
	hint_zone(Vector3(0, -4.5, -94.0), 2.5, "Run. Jump. Through, and through, and through.", 5.0)
	water_pool(Vector3(0, -24, -100), Vector2(40, 90))

	# ---------------------------------------------------------------- scenery
	for i in 22:
		var zz := -randf_range(-10, 140)
		var sx := -1.0 if i % 2 == 0 else 1.0
		house(Vector3(sx * randf_range(14, 40), -22 + randf_range(-4, 4), zz), Vector3(randf_range(6, 10), randf_range(10, 22), randf_range(6, 9)), randf_range(-10, 10))
	tower_landmark(Vector3(40, -30, -330), 2.0)
	hills(Vector3(0, -40, -100), 300, 24, Color(0.5, 0.6, 0.7), 40, 100, 21)
	sea(-45, Color(0.1, 0.3, 0.5), Color(0.3, 0.6, 0.75))


func water_pool(top: Vector3, size: Vector2) -> void:
	# a fountain pool: bronze sinks. Hazard.
	var b := gloom(top, Vector3(size.x, 1.0, size.y))
	var mi: MeshInstance3D = b.get_child(1)
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/water.gdshader")
	sm.set_shader_parameter("deep", Color(0.05, 0.25, 0.35))
	sm.set_shader_parameter("shallow", Color(0.25, 0.6, 0.65))
	sm.set_shader_parameter("noise_tex", Fx.noise_tex())
	mi.material_override = sm


func route() -> Array:
	return [
		["goto", Vector3(0, 0, -5.55)],
		["cast", R.S1],
		["goto", Vector3(0, 0, -8.0)],
		["run_jump_cast", R.S2, {"move": Vector2(0, -1), "runup": 0.3, "verify": R.B}],
		["expect_cp", 0],
		["goto", Vector3(0, -2, -26.5)],
		["run_jump_cast", "sheets", {"move": Vector2(0, -1), "pick": "middle", "runup": 0.3, "no_land": true, "minspeed": 5.0, "retry": 45}],
		["air_cast", R.C, {"verify": R.C}],
		["expect_cp", 1],
		["goto", Vector3(0, -3.6, -46.0)],
		["hold", {"move": Vector2(0, -1), "jump": true, "t": 1.3}],
		["expect_floor", R.W],
		["goto", Vector3(0, -0.5, -57.5)],
		["cast", R.AW2],
		["expect_cp", 2],
		["goto", Vector3(0, -9, -79.5), 0.3],
		["goto", Vector3(0, -9, -82.0), 0.15],
		["hold", {"move": Vector2(0, -1), "jump": true, "t": 1.5}],
		["cast", R.S6],
		["expect_cp", 3],
		["goto", R.wl_start, 0.2],
		["run_jump_cast", R.S3, {"move": Vector2(0, -1), "pick": "highest", "runup": 0.3, "no_land": true, "minspeed": 5.0}],
		["air_cast", R.S4, {"move": Vector2(0, -1), "pick": "highest", "no_land": true, "minspeed": 4.0}],
		["air_cast", R.S5, {"move": Vector2(0, -1), "pick": "highest", "no_land": true, "minspeed": 4.0}],
		["hold", {"move": Vector2(0, -1), "t": 0.8}],
		["expect_floor", R.F],
		["goto", goal_node.global_position + Vector3(0, 0, 2.5), 1.0],
		["expect_goal"],
	]
