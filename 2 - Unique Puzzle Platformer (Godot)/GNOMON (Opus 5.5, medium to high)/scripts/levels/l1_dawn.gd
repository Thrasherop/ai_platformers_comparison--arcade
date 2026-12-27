extends LevelBase
var R := {}
## I. DAWN - The Ridge.
## Sun 14 deg, low behind you: shadows stretch far ahead. Teaches: Cast, cast off edges,
## jump-to-aim, shade blocks casting, precise pillar descent, (optional) rising-cast chains.


func setup() -> void:
	music_mode = "dawn"
	kill_y = -27.0
	E.sun_elev = 14.0
	E.sun_az = -12.0
	E.sun_color = Color(1.0, 0.76, 0.52)
	E.sun_energy = 2.0
	E.sky_top = Color(0.3, 0.38, 0.68)
	E.sky_horizon = Color(1.0, 0.74, 0.6)
	E.ground_horizon = Color(0.85, 0.62, 0.55)
	E.ground_bottom = Color(0.2, 0.16, 0.22)
	E.ambient = Color(0.62, 0.55, 0.72)
	E.ambient_energy = 0.55
	E.fog_color = Color(0.98, 0.72, 0.62)
	E.fog_density = 0.0035
	E.vfog = 0.018
	E.vfog_albedo = Color(1.0, 0.86, 0.75)
	E.exposure = 1.0
	STYLES.rock.top = Color(0.6, 0.62, 0.34)


func build() -> void:
	# ---------------------------------------------------------------- A. the ridge top
	block(Vector3(0, 0, -4), Vector3(10, 10, 16), "rock")
	spawn(Vector3(0, 0, 1.5), 0)
	plaque(Vector3(-2.2, 0, 1.0), "Engraved on your base:\nPROPERTY OF THE GREAT DIAL OF CADRAN.  IF FOUND, PLEASE RETURN TO THE BELL TOWER.", 3.2)
	hint_zone(Vector3(0, 0.5, -3), 3.0, "Your shadow stretches ahead of you.   [Shift / J / Right-click]  CAST — step into it.", 6.0)
	hint_zone(Vector3(0, 0.5, -9.5), 3.2, "Walk to the edge. Watch where your shadow falls.", 5.0)
	for p in [Vector3(-4, 0, 3), Vector3(4.2, 0, -1), Vector3(-4.3, 0, -8)]:
		tree(p, 0.8)
	block(Vector3(3.5, 0.6, 2.5), Vector3(1.4, 1.2, 1.6), "rock", 20)

	# ---------------------------------------------------------------- B. first cast off the edge
	var e1 := Vector3(0, 0, -11.6)
	var b := shadow_land(e1, -3)
	R.e1 = e1; R.b = b
	R.B = block(Vector3(b.x + 1.0, -3, b.z + 0.5), Vector3(11, 10, 10), "rock")
	var b_end := b.z + 0.5 - 5.0
	plaque(Vector3(b.x - 2.5, -3, b.z + 2.5), "The storm carried you up here in the night.\nThe town is far below. The sun is only just awake.", 3.5)

	# ---------------------------------------------------------------- C. jump to aim
	var e2 := Vector3(b.x + 0.5, -3, b_end + 0.3)
	hint_zone(e2 + Vector3(0, 0.5, 1.5), 3.0, "Too far to reach standing.  JUMP — the higher you are, the further your shadow falls.", 6.0)
	var c := shadow_land(e2, -3, 1.4)
	R.e2 = e2; R.c = c
	var c_start := e2.z - 6.3
	var c_len := 15.5
	var c_cx := c.x + 0.5
	R.C = block(Vector3(c_cx, -3, c_start - c_len * 0.5), Vector3(10, 10, c_len), "rock")
	checkpoint(Vector3(c_cx - 3.0, -3, c_start - 2.0), 0)
	# gloom river far below (red shadows over it)
	gloom(Vector3(20, -28, -120), Vector3(90, 2, 330))

	# ---------------------------------------------------------------- D. shade
	var c_end := c_start - c_len
	var boulder_z := c_end + 8.0
	block(Vector3(c_cx + 0.3, -0.7, boulder_z), Vector3(5.2, 2.3, 2.6), "rock", 4)
	plaque(Vector3(c_cx + 4.3, -3, boulder_z + 3.5), "No light, no shadow.\nNo shadow, no way forward.", 3.5)
	var e3 := Vector3(c_cx - 3.9, -3, c_end + 0.3)
	var d := shadow_land(e3, -6.5)
	R.e3 = e3; R.d = d
	var d_len := 8.0
	R.D = block(Vector3(d.x, -6.5, d.z - 1.5), Vector3(4, 10, d_len), "rock")
	var d_end := d.z - 1.5 - d_len * 0.5
	checkpoint(Vector3(d.x + 1.0, -6.5, d.z + 1.5), 0)

	# ---------------------------------------------------------------- E. the pillar descent
	hint_zone(Vector3(d.x, -6, d_end + 2.0), 3.0, "Line yourself up. Your shadow is wider than it looks, but not by much.", 5.0)
	var e4 := Vector3(d.x, -6.5, d_end + 0.4)
	var p1 := shadow_land(e4, -8.5)
	R.P1 = pillar(Vector3(p1.x, -8.5, p1.z), 1.0, 18, "rock", 7)
	var p2 := shadow_land(p1, -11.0)
	R.P2 = pillar(Vector3(p2.x, -11.0, p2.z), 1.0, 18, "rock", 7)
	# P3: same height as P2, far: needs a jump; a shorter hop that peaks right on it is easiest.
	var p3 := shadow_land(p2, -11.0, 1.5)
	R.P3 = block(Vector3(p3.x, -11.0, p3.z), Vector3(2.2, 18, 3.2), "rock", 0)
	hint_zone(p2 + Vector3(0, 0.5, 0), 1.5, "A short hop peaks exactly where you need it.  Tap, don't hold.", 5.0)
	var p4 := shadow_land(p3, -14.0)
	R.e4 = e4; R.p1 = p1; R.p2 = p2; R.p3 = p3; R.p4 = p4
	R.P4 = block(Vector3(p4.x, -14.0, p4.z - 1.0), Vector3(5, 18, 6), "rock")
	checkpoint(Vector3(p4.x + 1.2, -14.0, p4.z - 0.5), 0)

	# ---------------------------------------------------------------- E2. the Needles
	# A hop onto a needle; then cast EARLY in a jump onto a lower needle, rise through the
	# glint above it, and cast again from the top of that rise.
	var en := Vector3(p4.x, -14.0, p4.z - 3.6)
	var n1 := shadow_land(en, -15.5, 0.9)
	R.en = en; R.n1 = n1
	if OS.get_cmdline_user_args().has("--points"):
		print("L1 en=", en, " n1=", n1)
		(func(): print("L1 n3=", R.n3, " e5=", R.e5, " p5=", R.p5, " g=", R.g)).call_deferred()
	R.N1 = pillar(Vector3(n1.x, -15.5, n1.z), 0.8, 22, "rock", 7)
	hint_zone(en + Vector3(0, 0.5, 1.0), 2.0, "A little hop is enough.", 4.0)
	var n2 := shadow_land(n1, -16.5, 0.6)
	R.n2 = n2
	R.N2 = pillar(Vector3(n2.x, -16.5, n2.z), 0.8, 22, "rock", 7)
	glint(Vector3(n2.x, -16.5 + 1.35, n2.z), 0.75)
	hint_zone(Vector3(n1.x, -15.0, n1.z), 1.6, "Press Jump and Cast together to cast early: you keep rising.  Catch the glint, cast again.", 6.0)
	var n3 := shadow_land(Vector3(n2.x, -16.5, n2.z), -18.0, 1.6)
	R.n3 = n3
	R.N3 = block(Vector3(n3.x + 0.8, -18.0, n3.z - 2.2), Vector3(6, 20, 8), "rock")
	checkpoint(Vector3(n3.x + 2.0, -18.0, n3.z - 3.4), 0)
	plaque(Vector3(n3.x - 1.4, -18.0, n3.z - 3.5), "A shepherd's mark scratched into the rock:
SEVEN SHADOWS TO THE VALLEY.  COUNT THEM IF YOU CAN.", 3.0)

	# ---------------------------------------------------------------- F. the col: rising cast chain
	var e5 := Vector3(n3.x, -18.0, n3.z - 5.9)
	var p5 := shadow_land(e5, -20.5, 0.5)
	R.P5 = pillar(Vector3(p5.x, -20.5, p5.z), 0.8, 20, "rock", 8)
	glint(Vector3(p5.x, -20.5 + 1.3, p5.z))
	hint_zone(e5 + Vector3(0, 0.5, 1.0), 2.5, "Cast while rising and you keep rising.  Glints of sunlight restore your Cast.", 6.0)
	var g := shadow_land(Vector3(p5.x, -20.5, p5.z), -24.0, 1.4)
	R.e5 = e5; R.p5 = p5; R.g = g
	R.G = block(Vector3(g.x, -24, g.z - 5.0), Vector3(18, 12, 18), "rock")
	goal(Vector3(g.x, -24, g.z - 8.0))
	plaque(Vector3(g.x - 5, -24, g.z - 2.0), "From here the path goes down into town.
The bell tower is waiting for its hour.", 4.0)
	# optional Stray Minute: far off the col, off a tall spire, needs the rising chain
	var spire := shadow_land(Vector3(p5.x, -20.5, p5.z), -21.5, 2.6)
	pillar(Vector3(spire.x - 3.2, -21.5, spire.z + 2.0), 0.9, 20, "rock", 7)
	minute(Vector3(spire.x - 3.2, -20.3, spire.z + 2.0))
	glint(Vector3(p5.x - 1.8, -20.5 + 2.8, p5.z))

	# ---------------------------------------------------------------- scenery
	sea(-60, Color(0.12, 0.16, 0.3), Color(0.5, 0.45, 0.6))
	hills(Vector3(0, -60, -120), 330, 26, Color(0.5, 0.42, 0.55), 40, 110, 11)
	tower_landmark(Vector3(70, -70, -470), 2.2)
	for i in 14:
		house(Vector3(40 + (i % 5) * 11, -70, -420 - int(i / 5) * 12), Vector3(8, 10 + (i % 3) * 4, 7), (i * 23) % 40 - 20)
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for i in 30:
		var z := -rng.randf_range(10, 220)
		var side := -1.0 if i % 2 == 0 else 1.0
		var x := side * rng.randf_range(16, 40) + 8.0
		var h := rng.randf_range(10, 40)
		deco_box(Vector3(x, -28 + h * 0.5, z), Vector3(rng.randf_range(3, 8), h, rng.randf_range(3, 8)), "rock", rng.randf() * 90.0, -28 + h)
		if rng.randf() < 0.5:
			tree(Vector3(x, -28 + h, z), 0.9)


func route() -> Array:
	var goal_pos: Vector3 = goal_node.global_position
	return [
		["goto", R.e1],
		["cast", R.B],
		["goto", R.e2],
		["jump_cast", R.C],
		["expect_cp", 0],
		["goto", R.e3],
		["cast", R.D],
		["expect_cp", 1],
		["goto", R.e4],
		["cast", R.P1],
		["goto", R.p1, 0.15],
		["cast", R.P2],
		["goto", R.p2, 0.15],
		["jump_cast", R.P3],
		["goto", R.p3, 0.2],
		["cast", R.P4],
		["expect_cp", 2],
		["goto", R.en, 0.15],
		["jump_cast", R.N1, {"hold": 0.06, "verify": R.N1}],
		["goto", R.n1, 0.15],
		["jump_cast", R.N2, {"pick": "early", "no_land": true}],
		["air_cast", R.N3, {"pick": "highest"}],
		["expect_cp", 3],
		["goto", R.e5, 0.15],
		["jump_cast", R.P5, {"pick": "early", "no_land": true}],
		["air_cast", R.G],
		["goto", goal_pos + Vector3(0, 0, 2.7), 0.3],
		["expect_goal"],
	]
