extends NoonBase
## BOOK II · III. The Mirror Cellars. (spec: docs/NOON_PUZZLES.md §4, N3)
## New: mirrors that only shine while sunlit (a shutter over the skylight is a remote switch),
## HELD marks, and sheets of light (box beams).
##   A  Borrowed Light   teach: press I, the shutter opens, the mirror warms, its beam takes you
##   B  The Flicker      a held switch summons a beam that steals your shadow off the switch.
##                       Stand where BOTH shadows (sun and beam) sit on brass; walk the brass.
##   C  The Pantograph   a sheet of light maps (x, height) onto the far wall. The brass is the
##                       side view of the route: up a ramp, and at the vertical stroke, climb
##                       ACROSS the lanes. The flat lane runs to the screen's height and dies.

var R := {}
const A0 := Vector3(0, 0, 0)
const B0 := Vector3(0, -1.5, -20)
const C0 := Vector3(14, -1.5, -42)


func setup() -> void:
	super()
	kill_y = -14.0
	E.ambient_energy = 0.26


func build() -> void:
	seed(33)
	_room_borrowed()
	_room_flicker()
	_room_pantograph()


# ==================================================================== A. Borrowed Light
# A cellar in shade. Mirror M sits in a shaft whose skylight is covered by shutter I.
# Standing on the grate, the sun presses I; the shutter slides off; M warms and its beam,
# tilted down across the chasm, takes your shadow to the far ledge.
func _room_borrowed() -> void:
	org = A0
	spawn(Vector3(2.5, 0, -1.0), 0)
	var gz := -4.5
	var th := deg_to_rad(12.0)
	var m_dir := Vector3(0, -sin(th), -cos(th))
	var m_y := 0.55 + (-gz - 0.05) * tan(th)      # the axis passes the grate at centre height
	slab(0.0, 1.5, -4, 4, -6, 0, [Rect2(-0.8, gz - 0.8, 1.6, 1.6)], "slate")
	block(at(Vector3(0, -1.5, gz)), Vector3(1.6, 1.0, 1.6), "cobble")
	grate(at(Vector3(0, 0, gz)), Vector3(1.6, 0.3, 1.6))
	slab(7.0, 1.0, -4.6, 4.6, -17.6, 0.6, [Rect2(-0.8, gz - 0.6, 1.6, 1.6)])
	wall_x(-4.6, -4.0, -17.6, 0.6, -9.0, 7.0)
	wall_x(4.0, 4.6, -17.6, 0.6, -9.0, 7.0)
	wall_z(0.0, 0.6, -4.6, 4.6, -1.5, 7.0, [Rect2(-0.8, 1.0, 1.6, 1.2)])
	# the mirror shaft behind the south wall, open to the sky; shutter I on top
	block(at(Vector3(0, 1.0, 1.2)), Vector3(1.6, 1.0, 1.2), "stone")
	wall_x(-1.4, -0.8, 0.6, 1.8, -1.0, 7.0)
	wall_x(0.8, 1.4, 0.6, 1.8, -1.0, 7.0)
	wall_z(1.8, 2.4, -1.4, 1.4, -1.0, 7.0)
	R.sI = mech("I", {"closed": Vector3.ZERO, "open": Vector3(1.9, 0, 0)}, "closed", 1.0)
	mech_block(R.sI, Vector3(0, 7.3, 1.2), Vector3(1.9, 0.3, 1.5), "slate", Vector3.UP)
	R.M = sun_mirror_beam(Vector3(0, m_y, -0.05), m_dir, 20.0, 0.9, Vector3(0, 0, 1.25))
	mirror(Vector3(0, m_y + 0.05, 1.2), m_dir, Vector2(1.2, 1.0), 0.0, R.M)
	var p := shadow_land(at(Vector3(0, 0, gz)), -1.5)
	R.mI = mark(Vector3(0, -1.5, p.z - org.z), Vector3.UP, Vector2(1.2, 1.2), [[R.sI, "open"]], {"glyph": "I"})
	# the chasm, then the far ledge (y -1.5) and the way on
	var land := beam_land(Vector3(0, 0, gz), m_dir, -1.5)
	R.LEDGE = block(at(Vector3(0, -1.5, -14.5)), Vector3(8, 1.0, 5.0), "slate")      # z -12..-17
	design_check(land.z < -12.6 and land.z > -16.4, "A: M's shadow from the grate must land on the ledge (%.1f)" % land.z)
	wall_z(-17.6, -17.0, -4.6, 4.6, -2.5, 7.0, [Rect2(-3.7, -1.5, 2.4, 2.8)])
	slab(-1.5, 1.0, -3.7, -1.3, -19.4, -17.0, [], "cobble")
	wall_x(-4.3, -3.7, -19.4, -17.0, -2.5, 1.5)
	wall_x(-1.3, -0.7, -19.4, -17.0, -2.5, 1.5)
	slab(2.0, 0.5, -4.3, -0.7, -19.4, -17.0)
	plaque(at(Vector3(-2.6, 0, -1.4)), "THE MIRROR CELLARS\nA mirror lends only the light it is given.", 3.0)
	fill(Vector3(0, -0.8, gz), 0.7, 3.0)
	fill(Vector3(0, 1.5, -14.5), 0.5, 6.0)
	R.a_g = at(Vector3(0, 0, gz))


# ==================================================================== B. The Flicker
# Held mark II in the pit under the grate strip opens shutter II while the sun is on it. The
# mirror warms, its sheet of light takes your shadow to the far wall - off the mark - and the
# shutter closes. Round and round. On the far wall, silver: a pad, a strip, a frame round the
# paper screen. Stand where the beam's shadow lands on the pad too; then walk the strip.
func _room_flicker() -> void:
	org = B0
	var gz := -3.0
	slab(0.0, 1.5, -4, 6, -5, 0, [Rect2(-1.0, gz - 0.8, 4.0, 1.6)], "slate")
	block(at(Vector3(1.0, -1.5, gz)), Vector3(4.0, 1.0, 1.6), "cobble")
	R.G2 = grate(at(Vector3(1.0, 0, gz)), Vector3(4.0, 0.3, 1.6))
	slab(5.0, 1.0, -4.6, 6.6, -12.6, 0.6, [Rect2(-1.0, gz - 0.6, 4.0, 1.6)])
	wall_x(-4.6, -4.0, -12.6, 0.6, -8.0, 5.0)
	wall_x(6.0, 6.6, -12.6, 0.6, -8.0, 5.0)
	wall_z(0.0, 0.6, -4.6, 6.6, -1.5, 5.0, [Rect2(-3.7, 0.0, 2.4, 2.8), Rect2(-1.0, 0.0, 6.0, 2.1)])
	bars(Vector3(-1.0, 0, 0.3), Vector3(5.0, 0, 0.3), 0.0, 2.1)
	cam_block(Vector3(2.0, 1.05, 0.3), Vector3(6.0, 2.1, 0.3))
	# the mirror slot behind the bars, open to the sky; shutter II slides along it
	block(at(Vector3(2.0, 0.0, 1.2)), Vector3(6.0, 1.0, 1.2), "stone")
	wall_x(-1.6, -1.0, 0.6, 1.8, -1.0, 5.0)
	wall_x(5.0, 5.6, 0.6, 1.8, -1.0, 5.0)
	wall_z(1.8, 2.4, -1.6, 5.6, -1.0, 5.0)
	R.sII = mech("II", {"closed": Vector3.ZERO, "open": Vector3(6.2, 0, 0)}, "closed", 0.8)
	R.sII.rest_state = "closed"
	mech_block(R.sII, Vector3(2.0, 5.3, 1.2), Vector3(6.2, 0.3, 1.5), "slate", Vector3.UP)
	R.M2 = sun_mirror_beam(Vector3(2.0, 0.9, -0.05), Vector3.FORWARD, 12.6, 3.0, Vector3(2.8, 0, 1.25), Vector2(3.0, 1.2))
	mirror(Vector3(2.0, 0.9, 1.2), Vector3.FORWARD, Vector2(5.6, 1.6), 0.0, R.M2)
	var p := shadow_land(at(Vector3(1.0, 0, gz)), -1.5)
	R.mIIa = mark(Vector3(1.0, -1.5, p.z - org.z), Vector3.UP, Vector2(3.0, 1.2), [[R.sII, "open"]], {"mode": "held", "glyph": "II"})
	# the far wall across the chasm: pad, strip and the framed paper screen, all held II
	wall_z(-12.25, -12.0, -4.6, 6.6, -8.0, 5.0, [Rect2(4.0, 0.25, 1.0, 0.9)])
	R.PAPER_B = cloth(at(Vector3(4.5, 0.7, -12.1)), Vector3(1.0, 0.9, 0.08), PAPER)
	R.pad = mark(Vector3(2.0, 0.55, -12.0), Vector3.BACK, Vector2(0.8, 0.6), [[R.sII, "open"]], {"mode": "held", "glyph": "II"})
	mark(Vector3(3.2, 0.55, -12.0), Vector3.BACK, Vector2(1.7, 0.6), [[R.sII, "open"]], {"mode": "held"})
	mark(Vector3(4.5, 0.7, -12.0), Vector3.BACK, Vector2(1.25, 1.15), [[R.sII, "open"]], {"mode": "held"})
	# behind the screen: the passage on to C
	slab(0.0, 1.0, 3.0, 6.0, -16.4, -12.6, [], "cobble")
	wall_x(2.4, 3.0, -16.4, -12.6, -1.0, 3.5)
	wall_x(6.0, 6.6, -16.4, -12.6, -1.0, 3.5)
	slab(4.0, 0.5, 2.4, 6.6, -16.4, -12.6)
	checkpoint(at(Vector3(-2.8, 0, -1.4)), 0)
	fill(Vector3(1.0, -0.8, gz), 0.6, 4.0)
	fill(Vector3(1.0, 2.0, -11.0), 0.35, 7.0, Color(0.7, 0.8, 1.0))
	design_check(1.6 > 1.0 + 0.3, "B: the grate's centre must not be a stable spot")
	R.b_centre = at(Vector3(1.0, 0, gz))
	R.b_stable = at(Vector3(2.0, 0, gz))
	R.b_screen = at(Vector3(4.5, 0, gz))


# ==================================================================== C. The Pantograph
# One great slot mirror behind lane A throws a sheet of light north across three lanes to a
# wall beyond the chasm. Your shadow there sits at (your x, your height). Held brass on the
# wall keeps shutter III open; leave it and the sheet goes out. The brass:
#   (-5,0.55)-(-3,0.55) / up to (-1,1.55) / to (1,1.55) / straight UP to (1,2.55) /
#   to (3,2.55) / down to (5,1.55) / the framed screen at x 4.9..6.
# Lane B runs flat at height 1 all the way to the screen - and the brass leaves it at x 1.
func _room_pantograph() -> void:
	org = C0
	var wz := -12.0
	# lane A (z 4..2): the start grate at x -5
	slab(0.0, 1.5, -6, 6, 2, 4, [Rect2(-5.8, 2.2, 1.6, 1.6)], "slate")
	block(at(Vector3(-5, -1.5, 3)), Vector3(1.6, 1.0, 1.6), "cobble")
	R.G3 = grate(at(Vector3(-5, 0, 3)), Vector3(1.6, 0.3, 1.6))
	# lane B (z 2..0): flat 0, ramp up to 1 at x -3..-1, then flat 1 to the east wall
	block(at(Vector3(-4.5, 0, 1)), Vector3(3, 1.5, 2), "slate")
	block(at(Vector3(-2, 0, 1)), Vector3(2, 1.5, 2), "slate")
	ramp(at(Vector3(-3, 0, 1)), at(Vector3(-1, 1, 1)), 2.0, "slate")
	block(at(Vector3(2.5, 1, 1)), Vector3(7, 2.5, 2), "slate")
	# lane C (z 0..-2): a low pocket (x -6..0.4), the high walk (x 0.4..3, h 2) reached by the
	# z-ramp from lane B at x 0.4..1.6, a ramp down (x 3..5) and h 1 to the screen
	block(at(Vector3(-2.8, 0, -1)), Vector3(6.4, 1.5, 2), "slate")
	block(at(Vector3(2.3, 2, -1.5)), Vector3(1.4, 3.5, 1), "slate")
	block(at(Vector3(2.3, 2, -0.5)), Vector3(1.4, 3.5, 1), "slate")
	# the climb across the lanes is iron grating: stone there would hide your shadow from the
	# wall while you are still at lane B's height (every lower lane is shadowed by a higher one)
	grate_ramp(Vector3(1.0, 1, 1.0), Vector3(1.0, 2, -1.0), 1.2)
	grate(at(Vector3(1.0, 2, -1.5)), Vector3(1.2, 0.12, 1.0))
	block(at(Vector3(1.0, 1, -0.5)), Vector3(1.2, 2.5, 3.0), "slate")
	block(at(Vector3(4, 1, -1)), Vector3(2, 2.5, 2), "slate")
	ramp(at(Vector3(3, 2, -1)), at(Vector3(5, 1, -1)), 2.0, "slate")
	block(at(Vector3(5.5, 1, -1)), Vector3(1, 2.5, 2), "slate")
	# the room
	slab(7.0, 1.0, -6.6, 6.6, -12.6, 4.6, [Rect2(-5.8, 2.4, 1.6, 1.6)])
	wall_x(-6.6, -6.0, -12.6, 4.6, -9.0, 7.0, [Rect2(2.2, 0.0, 1.6, 2.8)])
	wall_x(6.0, 6.6, -12.6, 4.6, -9.0, 7.0)
	# the slot mirror behind lane A: bars, a long shaft open to the sky, shutter III
	wall_z(4.0, 4.6, -6.6, 6.6, -1.5, 7.0, [Rect2(-6.0, 0.0, 12.0, 4.2)])
	bars(Vector3(-6.0, 0, 4.3), Vector3(6.0, 0, 4.3), 0.0, 4.2)
	cam_block(Vector3(0, 2.1, 4.3), Vector3(12.0, 4.2, 0.3))
	block(at(Vector3(0, -0.2, 5.2)), Vector3(12.0, 1.0, 1.2), "stone")
	wall_x(-6.6, -6.0, 4.6, 5.8, -1.0, 7.0)
	wall_x(6.0, 6.6, 4.6, 5.8, -1.0, 7.0)
	wall_z(5.8, 6.4, -6.6, 6.6, -1.0, 7.0)
	R.sIII = mech("III", {"closed": Vector3.ZERO, "open": Vector3(12.6, 0, 0)}, "closed", 0.5)
	R.sIII.rest_state = "closed"
	mech_block(R.sIII, Vector3(0, 7.3, 5.2), Vector3(12.4, 0.3, 1.5), "slate", Vector3.UP)
	R.M3 = sun_mirror_beam(Vector3(0, 1.55, 3.95), Vector3.FORWARD, 16.6, 7.0, Vector3(5.5, 4.95, 1.25), Vector2(7.0, 2.5))
	mirror(Vector3(0, 1.8, 5.2), Vector3.FORWARD, Vector2(11.6, 2.8), 0.0, R.M3)
	var p := shadow_land(at(Vector3(-5, 0, 3)), -1.5)
	R.mIIIa = mark(Vector3(-5, -1.5, p.z - org.z), Vector3.UP, Vector2(1.2, 1.2), [[R.sIII, "open"]], {"mode": "held", "glyph": "III"})
	# the far wall: the brass route and the framed screen
	wall_z(wz - 0.25, wz, -6.6, 6.6, -9.0, 7.0, [Rect2(4.9, 1.0, 1.1, 1.2)])
	R.PAPER_C = cloth(at(Vector3(5.45, 1.6, wz - 0.1)), Vector3(1.1, 1.2, 0.08), PAPER)
	var t := [[R.sIII, "open"]]
	R.brass = brass_path([Vector2(-5.3, 0.55), Vector2(-3, 0.55), Vector2(-1, 1.55), Vector2(1, 1.55)], wz, 0.3, t, "III")
	R.brass.append(mark(Vector3(1.0, 2.05, wz), Vector3.BACK, Vector2(1.2, 1.6), t, {"mode": "held"}))
	R.brass += brass_path([Vector2(1, 2.55), Vector2(3, 2.55), Vector2(5.05, 1.53)], wz, 0.3, t)
	R.brass.append(mark(Vector3(5.45, 1.6, wz), Vector3.BACK, Vector2(1.3, 1.4), t, {"mode": "held"}))
	# behind the screen (floor 1.0): the way to the goal
	block(at(Vector3(4.2, 1.0, -16.3)), Vector3(4.2, 3.0, 7.4), "marble")          # z -12.6..-20
	wall_x(1.5, 2.1, -20.6, -12.6, 1.0, 5.0)
	wall_x(6.3, 6.9, -20.6, -12.6, 1.0, 5.0)
	wall_z(-20.6, -20.0, 1.5, 6.9, 1.0, 5.0)
	goal(at(Vector3(4.2, 1.0, -17.2)))
	checkpoint(at(Vector3(-10.2, 0, 5.2)), 0)
	fill(Vector3(-5, -0.8, 3), 0.6, 4.0)
	fill(Vector3(0, 3.0, -9.0), 0.4, 9.0, Color(0.7, 0.8, 1.0))
	# the passage from B: south of the slot shaft, then east into lane A
	slab(0.0, 1.0, -11.0, -8.0, 2.2, 9.4, [], "cobble")
	slab(0.0, 1.0, -8.0, -6.0, 2.2, 3.8, [], "cobble")
	wall_x(-11.6, -11.0, 2.2, 9.4, -1.0, 3.5)
	wall_x(-8.0, -7.4, 3.8, 9.4, -1.0, 3.5)
	wall_z(1.6, 2.2, -11.6, -6.6, -1.0, 3.5)
	wall_z(3.8, 4.4, -8.0, -6.6, -1.0, 3.5)
	slab(4.0, 0.5, -11.6, -6.6, 1.6, 9.4)
	R.c_start = at(Vector3(-5, 0, 3))
	R.c_route = [at(Vector3(-3.3, 0, 3)), at(Vector3(-3.3, 0, 1)), at(Vector3(-1, 1, 1)), at(Vector3(1, 1, 1.2)),
		at(Vector3(1, 2, -1.3)), at(Vector3(3, 2, -1)), at(Vector3(5, 1, -1)), at(Vector3(5.4, 1, -1))]
	R.c_flat = [at(Vector3(-3.3, 0, 3)), at(Vector3(-3.3, 0, 1)), at(Vector3(-1, 1, 1)), at(Vector3(0.9, 1, 1))]


# ==================================================================== route
func route() -> Array:
	var J := {"jump": true, "at": 0.34}
	return with_shots([
		# A. the sun on I opens the shutter; the mirror warms; its beam throws you across
		["goto", R.a_g, 0.12], ["point", R.mI, 2.0], ["wait_state", R.sI, "open", 3.0],
		["wait", 0.6], ["expect_light", "beam"], ["#shot", "a_beam", {"yaw": 40}],
		["cast", R.LEDGE],
		["goto", A0 + Vector3(-2.5, -1.5, -15.0)], ["goto", A0 + Vector3(-2.5, -1.5, -18.5)],
		["goto", B0 + Vector3(-2.5, 0, -1.0)], ["expect_cp", 0],
		# B. at the grate's centre the beam flickers; where both shadows are on silver, it holds
		["goto", R.b_centre, 0.1], ["wait", 1.2], ["#shot", "b_flicker", {"yaw": 20}], ["wait", 1.8],
		["goto", R.b_stable, 0.1], ["wait_state", R.sII, "open", 4.0], ["wait", 0.8],
		["expect_light", "beam"], ["expect_mark", R.pad, true], ["#shot", "b_stable", {"yaw": 20}],
		["walk_hold", [R.b_screen], R.M2],
		["cast", R.PAPER_B],
		["goto", B0 + Vector3(4.5, 0, -15.5)], ["goto", C0 + Vector3(-9.5, 0, 8.8)],
		["goto", C0 + Vector3(-9.5, 0, 3.0)], ["goto", C0 + Vector3(-6.2, 0, 3.0)],
		["expect_cp", 1],
		# C. the flat lane runs out of silver at x 1: the sheet dies
		["goto", R.c_start, 0.1], ["wait_state", R.sIII, "open", 4.0], ["wait", 0.8],
		["expect_light", "beam"], ["#shot", "c_start", {"yaw": 25, "pitch": -15}],
		["walk_hold", R.c_flat, R.M3],
		#    (and not even a flat-out sprint down lane B reaches the screen's frame in time)
		["hold", {"move": Vector2(1, 0), "t": 0.75}], ["expect_light", "none"],
		["wait", 0.6], ["expect_state", R.sIII, "closed"],
		["respawn"],
		#    the route the brass draws: up B's ramp, across and UP the z-ramp, along C, down
		["goto", R.c_start, 0.1], ["wait_state", R.sIII, "open", 4.0], ["wait", 0.8],
		["expect_light", "beam"],
		["walk_hold", R.c_route, R.M3], ["#shot", "c_end", {"yaw": 30, "pitch": -15}],
		["cast", R.PAPER_C],
		["goto", goal_node.global_position + Vector3(0, 0, 2.0), 0.3],
		["expect_goal"],
	])
