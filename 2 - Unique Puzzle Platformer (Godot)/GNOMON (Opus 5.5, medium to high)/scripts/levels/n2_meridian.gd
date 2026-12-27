extends NoonBase
## BOOK II · II. The Meridian Hall. (spec: docs/NOON_PUZZLES.md §4, N2)
## New: the Noon Mark (latch), gates and lifts. The shadow is a pointer as well as a destination.
##   A  Look Down          teach: marks answer to shadows; feet don't count, a jump does
##   B  Grey Counts        a grey ring still presses; a lift lends the height a jump can't;
##                         the door it opens is only crossed by your shadow
##   C  Last Things Last   standing on the exit grate IS the switch that kills the beam you
##                         still need: press IV first, from where the grate can't see you
##   D  The Mark Beneath   under the paper, out of the up-beam's top, back up, and let the
##      the Paper          freed beam carry your shadow into the cage

var R := {}
const A0 := Vector3(0, 0, 0)
const B0 := Vector3(0, 0, -20)
const C0 := Vector3(0.7, 0.9, -39.2)
const D0 := Vector3(1.7, -2.1, -58.8)


func setup() -> void:
	super()
	kill_y = -20.0


func build() -> void:
	seed(22)
	_room_look_down()
	_room_grey_counts()
	_room_last_things()
	_room_beneath_paper()


# ==================================================================== A. Look Down
func _room_look_down() -> void:
	org = A0
	spawn(Vector3(0, 0, 1.5), 0)
	slab(0.0, 1.5, -3, 3, -19.4, 3, [Rect2(-1.2, -6.2, 2.4, 2.4)], "slate")
	block(at(Vector3(0, -1.5, -5)), Vector3(2.4, 1.0, 2.4), "cobble")
	grate(at(Vector3(0, 0, -5)), Vector3(2.4, 0.3, 2.4))
	wall_x(-3.6, -3.0, -19.4, 3.6, -1.5, 8.5)
	wall_x(3.0, 3.6, -19.4, 3.6, -1.5, 8.5)
	wall_z(3.0, 3.6, -3.6, 3.6, 0.0, 8.5)
	R.gI = gate("I", Vector3(0, 4.0, -9.5), Vector3(6.0, 4.0, 0.5), 4.3)
	wall_z(-9.8, -9.2, -3.0, 3.0, 4.0, 8.5)
	R.gII = gate("II", Vector3(0, 4.0, -16.5), Vector3(6.0, 4.0, 0.5), 4.3)
	wall_z(-16.8, -16.2, -3.0, 3.0, 4.0, 8.5)
	var p := shadow_land(at(Vector3(0, 0, -5)), -1.5)
	R.mI = mark(Vector3(0, -1.5, p.z - org.z), Vector3.UP, Vector2(1.2, 1.2), [[R.gI, "open"]], {"glyph": "I"})
	R.mII = mark(Vector3(0, 0, -13), Vector3.UP, Vector2(1.2, 1.2), [[R.gII, "open"]], {"glyph": "II"})
	plaque(at(Vector3(0, 0, 0.2)), "THE MERIDIAN HALL\nThe keepers' doors answer to shadows, not to hands.", 2.6)
	plaque(at(Vector3(-2.2, 0, -12.2)), "The mark answers to shadows.\nFeet do not count.", 3.0)
	fill(Vector3(0, -0.8, -5), 0.8, 3.0)
	R.a_grate = at(Vector3(0, 0, -5))
	R.a_mII = at(Vector3(0, 0, -13))


# ==================================================================== B. Grey Counts
# A dark room. Beam B runs north, high overhead (axis 3.1, r 1.5): only a jump reaches it.
# Its shadows fall on the far wall across the channel - grey, but grey presses marks.
func _room_grey_counts() -> void:
	org = B0
	var b_y := 3.1
	var b_r := 1.5
	slab(0.0, 1.0, -5, 5, -8.5, 0, [Rect2(0.1, -7.8, 1.2, 1.2)], "slate")
	block(at(Vector3(0, -1.6, -10.75)), Vector3(10, 1.0, 4.5), "stone")
	water(Vector3(0, -0.6, -10.75), Vector2(10, 4.5))
	wall_x(-5.6, -5.0, -13.6, 1.2, -1.6, 7.0)
	wall_x(5.0, 5.6, -13.6, 1.2, -1.6, 7.0)
	wall_z(0.0, 0.8, -5.6, 5.6, -1.0, 7.0, [Rect2(-1.2, 0.0, 2.4, 2.9), Rect2(-1.5, 3.1, 3.0, 3.9)])
	wall_z(0.8, 1.2, -5.6, 5.6, -1.0, 7.0, [Rect2(-1.2, 0.0, 2.4, 2.9)])
	block(at(Vector3(0, 3.1, 0.4)), Vector3(3.0, 0.2, 0.8), "stone")
	wall_z(-13.6, -13.0, -5.6, 5.6, -1.6, 7.0, [Rect2(0.1, 1.3, 1.2, 1.8)])
	slab(7.0, 1.0, -5.6, 5.6, -13.6, 1.2, [Rect2(-1.5, 0.0, 3.0, 0.8)])
	R.B = mirror_beam(Vector3(0, b_y, -0.05), Vector3.FORWARD, 13.6, b_r)
	mirror(Vector3(0, 4.3, 0.4), Vector3.FORWARD, Vector2(2.4, 1.2), 8.0)
	R.lIV = lift("IV", Vector3(0.7, 0, -7.2), Vector3(1.2, 3.0, 1.2), 1.4)
	R.gIII = gate("III", Vector3(0.7, 3.1, -13.3), Vector3(1.2, 1.8, 0.4), 2.2)
	R.bIV = mark(Vector3(-0.9, 2.3, -13.0), Vector3.BACK, Vector2(0.8, 0.8), [[R.lIV, "up"]], {"glyph": "IV"})
	R.mIII = mark(Vector3(0.7, 3.65, -13.0), Vector3.BACK, Vector2(1.0, 0.8), [[R.gIII, "open"]], {"glyph": "III"})
	# behind the door: a paper screen, then the passage on (floor 0.9)
	R.PAPER_B = cloth(at(Vector3(0.7, 2.2, -14.2)), Vector3(2.4, 2.2, 0.08), PAPER)
	slab(0.9, 1.0, -0.5, 1.9, -18.6, -13.6, [], "cobble")
	wall_x(-1.1, -0.5, -18.6, -13.6, -1.0, 4.5)
	wall_x(1.9, 2.5, -18.6, -13.6, -1.0, 4.5)
	slab(5.0, 0.5, -1.1, 2.5, -18.6, -13.6)
	checkpoint(at(Vector3(-3.2, 0, -1.8)), 0)
	fill(Vector3(0, 2.5, -11.5), 0.6, 7.0, Color(0.7, 0.8, 1.0))
	fill(Vector3(0.7, 2.5, -16.0), 0.5, 4.0)
	# --- design checks
	design_check(0.55 < b_y - b_r - 0.3, "B: standing must never be in B")
	design_check(2.55 < 3.3, "B: a floor jump must not reach III")
	design_check(1.95 > b_y - sqrt(b_r * b_r - 0.49), "B: standing on the lift must be in B")
	not_jumpable(4.5, -1.3, "B: channel to the door sill")
	R.b_iv = at(Vector3(-0.8, 0, -6.0))
	R.b_below_lift = at(Vector3(0.7, 0, -6.0))
	R.b_lift = at(Vector3(0.7, 1.4, -7.2))


# ==================================================================== C. Last Things Last
# Fat beam B (r 1.9: nobody jumps out of it) lies across the exit grate, whose only sun is a
# small square. Your shadow in B goes to the east wall: standing on the grate's square puts it
# on V - which raises lift V into B's path. B dies, the sun drops you through... to gate IV,
# which only B could open (mark IV is high on the same wall). IV first, from B's north edge.
func _room_last_things() -> void:
	org = C0
	var bz := -7.0
	var b_r := 1.9
	var b_y := 1.1
	slab(0.0, 0.5, -6, 6, -14, 0.6, [Rect2(-0.2, bz - 1.2, 2.4, 2.4), Rect2(-4.9, bz - 2.0, 0.8, 4.0), Rect2(-0.2, -11.2, 2.4, 0.4)], "slate")
	R.G_C = grate(at(Vector3(1.0, 0, bz)), Vector3(2.4, 0.3, 2.4))
	slab(7.0, 1.0, -6.6, 6.6, -14.6, 0.6, [Rect2(0.2, bz - 0.6, 1.6, 1.6)])
	wall_z(0.0, 0.6, -6.6, 6.6, -3.5, 7.0, [Rect2(-1.2, 0.0, 2.4, 2.9)])
	wall_z(-14.6, -14.0, -6.6, 6.6, -0.5, 7.0)
	wall_x(6.0, 6.6, -14.6, 0.6, -3.5, 7.0)
	wall_x(-6.6, -6.0, -14.6, 0.6, -3.5, 7.0, [Rect2(bz - 2.0, 0.0, 4.0, 3.0)])
	block(at(Vector3(-7.5, -0.2, bz)), Vector3(1.8, 0.8, 4.0), "stone")
	wall_x(-9.0, -8.4, bz - 2.6, bz + 2.6, -1.0, 7.0)
	wall_z(bz - 2.6, bz - 2.0, -9.0, -6.6, -1.0, 7.0)
	wall_z(bz + 2.0, bz + 2.6, -9.0, -6.6, -1.0, 7.0)
	bars(Vector3(-6.3, 0, bz - 2.0), Vector3(-6.3, 0, bz + 2.0), -0.2, 3.0)
	R.B = mirror_beam(Vector3(-5.95, b_y, bz), Vector3.RIGHT, 12.0, b_r)
	mirror(Vector3(-7.5, 1.1, bz), Vector3.RIGHT, Vector2(3.4, 2.4), 8.0)
	R.lV = mech("V", {"down": Vector3.ZERO, "up": Vector3(0, 3.2, 0)}, "down", 1.4)
	mech_block(R.lV, Vector3(-4.5, 0, bz), Vector3(0.8, 4.0, 4.0), "slate", Vector3.UP)
	R.gIV = mech("IV", {"closed": Vector3.ZERO, "open": Vector3(0, 2.6, 0)}, "closed", 1.4)
	mech_block(R.gIV, Vector3(1.0, -0.5, -11.0), Vector3(2.4, 2.5, 0.4), "slate", Vector3.BACK)
	R.mV = mark(Vector3(6.0, 0.55, bz), Vector3.LEFT, Vector2(1.2, 0.6), [[R.lV, "up"]], {"glyph": "V"})
	R.cIV = mark(Vector3(6.0, 2.0, bz - 1.1), Vector3.LEFT, Vector2(0.6, 1.2), [[R.gIV, "open"]], {"glyph": "IV"})
	checkpoint(at(Vector3(-3.6, 0, -1.6)), 0)
	sun_shaft(Vector3(1.0, 7.5, bz + 0.25), Vector3(1.0, -3.0, bz - 0.1), 0.85, 0.08)
	# the passage below: under the grate, north through gate IV, on to D
	block(at(Vector3(1.0, -3.0, -12.4)), Vector3(2.4, 1.0, 13.2), "cobble")      # z -5.8..-19
	R.PASS_C = block(at(Vector3(1.0, -3.0, bz)), Vector3(2.4, 1.0, 2.4), "cobble")
	wall_x(-0.8, -0.2, -19.0, -5.2, -3.0, -0.5)
	wall_x(2.2, 2.8, -19.0, -5.2, -3.0, -0.5)
	wall_z(-5.8, -5.2, -0.8, 2.8, -3.0, -0.5)
	slab(0.0, 0.5, -0.8, 2.8, -19.0, -14.0)
	hint_if(Vector3(1.0, -2.5, -9.8), 1.4, "Stuck?  R returns you to the hour-stone, and the room to how it was when you came in.",
		func() -> bool: return R.gIV.state == "closed")
	fill(Vector3(1.0, -1.5, bz), 0.9, 5.0)
	fill(Vector3(1.0, -1.5, -15.0), 0.4, 5.0)
	# --- design checks
	var sq := 0.8
	design_check(b_y - sqrt(b_r * b_r - sq * sq) < 0.4 and b_y + sqrt(b_r * b_r - sq * sq) > 2.7, "C: no escaping B above the sunlit square")
	design_check(b_y + sqrt(b_r * b_r - 1.1 * 1.1) > 2.55, "C: IV reachable by a jump at B's north edge")
	R.c_iv = at(Vector3(3.5, 0, bz - 1.1))
	R.c_sq = at(Vector3(1.0, 0, bz))


# ==================================================================== D. The Mark Beneath the Paper
func _room_beneath_paper() -> void:
	org = D0
	var pz := -7.0
	slab(0.0, 0.5, -6, 6, -14, 0.6, [Rect2(-1.6, pz - 1.6, 3.2, 3.2), Rect2(-5.6, -9.4, 2.0, 3.2)], "slate")
	# the pit, 3.6 deep, roofed with paper; its floor mirror U lights all of it
	R.PIT = block(at(Vector3(0, -3.6, pz)), Vector3(3.2, 1.0, 3.2), "cobble")
	wall_x(-2.2, -1.6, pz - 2.2, pz + 2.2, -3.6, -0.5)
	wall_x(1.6, 2.2, pz - 2.2, pz + 2.2, -3.6, -0.5)
	wall_z(pz - 2.2, pz - 1.6, -1.6, 1.6, -3.6, -0.5)
	wall_z(pz + 1.6, pz + 2.2, -1.6, 1.6, -3.6, -0.5)
	R.PAPER_D = paper_floor(Vector3(0, 0, pz), 3.2, 3.2)
	R.U = beam(at(Vector3(0, -3.55, pz)), Vector3.UP, 1.8, 1.95, false)
	R.U.shadow_range = 3.5
	_floor_ring(Vector3(0, -3.58, pz), 1.4)
	# the walls; the east one holds gate VI and the mirror behind it
	wall_z(0.0, 0.6, -6.6, 6.6, -1.0, 7.0, [Rect2(-1.2, 0.0, 2.4, 2.9)])
	wall_z(-14.6, -14.0, -6.6, 6.6, -4.0, 7.0)
	wall_x(-6.6, -6.0, -14.6, 0.6, -4.0, 7.0)
	wall_x(6.0, 6.6, -14.6, 0.6, -1.0, 7.0, [Rect2(pz - 1.0, 0.0, 2.0, 1.8)])
	block(at(Vector3(7.3, 0.0, pz)), Vector3(1.4, 1.0, 2.6), "stone")
	wall_x(8.0, 8.6, pz - 1.6, pz + 1.6, -1.0, 7.0)
	wall_z(pz - 1.6, pz - 1.0, 6.6, 8.0, -1.0, 7.0)
	wall_z(pz + 1.0, pz + 1.6, 6.6, 8.0, -1.0, 7.0)
	R.gVI = mech("VI", {"closed": Vector3.ZERO, "open": Vector3(0, 2.2, 0)}, "closed", 1.2)
	mech_block(R.gVI, Vector3(6.15, 1.8, pz), Vector3(0.3, 1.8, 2.0), "slate", Vector3.LEFT)
	R.BVI = mirror_beam(Vector3(6.45, 0.8, pz), Vector3.LEFT, 13.0, 0.6)
	mirror(Vector3(7.3, 0.8, pz), Vector3.LEFT, Vector2(1.2, 1.2), 8.0)
	R.mVI = mark(Vector3(0, -3.6, pz), Vector3.UP, Vector2(1.2, 1.2), [[R.gVI, "open"]], {"glyph": "VI"})
	# the cage: bars east and north, stone gate VII south, stone roof; the way down inside
	bars(Vector3(-3.2, 0, -9.7), Vector3(-3.2, 0, -5.5), 0.0, 3.0)
	bars(Vector3(-6.0, 0, -9.7), Vector3(-3.2, 0, -9.7), 0.0, 3.0)
	R.gVII = gate("VII", Vector3(-4.6, 3.0, -5.5), Vector3(2.8, 3.0, 0.3), 3.2)
	slab(3.5, 0.5, -6.0, -3.1, -9.8, -5.3)
	R.mVII = mark(Vector3(-6.0, 0.55, pz), Vector3.RIGHT, Vector2(1.2, 0.6), [[R.gVII, "open"]], {"glyph": "VII"})
	ramp(at(Vector3(-4.6, 0.0, -6.2)), at(Vector3(-4.6, -3.5, -11.0)), 2.0, "stone")
	block(at(Vector3(-3.3, -3.5, -12.3)), Vector3(5.4, 1.0, 3.4), "marble")         # z -10.6..-14
	wall_x(-6.0, -5.6, -14.0, -6.2, -3.5, -0.5)
	wall_x(-0.6, 0.0, -14.0, -10.6, -3.5, -0.5)
	wall_x(-3.6, -3.0, -10.6, -6.2, -3.5, -0.5)
	wall_z(-10.6, -10.0, -3.6, 0.0, -3.5, -0.5)
	goal(at(Vector3(-3.0, -3.5, -12.4)))
	checkpoint(at(Vector3(3.6, 0, -1.6)), 0)
	fill(Vector3(0, -2.0, pz), 0.8, 4.0, Color(1.0, 0.8, 0.5))
	fill(Vector3(-3.3, -2.0, -12.3), 0.6, 5.0)
	R.d_paper = at(Vector3(0, 0, pz))
	R.d_pit = at(Vector3(0, -3.6, pz))
	R.d_cage = at(Vector3(-4.6, 0, -6.0))


## A brass ring set in a floor: the mouth of a floor mirror (decoration).
func _floor_ring(pos: Vector3, r: float) -> void:
	var mi := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = r
	tm.outer_radius = r + 0.12
	tm.rings = 32
	tm.ring_segments = 8
	mi.mesh = tm
	mi.scale = Vector3(1, 0.3, 1)
	mi.material_override = mat("brass")
	mi.position = at(pos)
	deco.add_child(mi)
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.85, 0.6)
	l.light_energy = 1.2
	l.omni_range = 3.5
	l.position = at(pos) + Vector3.UP * 0.6
	deco.add_child(l)


# ==================================================================== route (the canonical solution)
func route() -> Array:
	var D := func(v: Vector3) -> Vector3: return D0 + v
	var C := func(v: Vector3) -> Vector3: return C0 + v
	var J := {"jump": true, "at": 0.34}
	return with_shots([
		# A. look down through the grate; then jump on the floor mark
		["goto", R.a_grate, 0.15], ["point", R.mI, 3.0], ["wait_state", R.gI, "open", 3.0],
		["goto", R.a_mII, 0.15], ["expect_mark", R.mII, false],
		["jump_press", R.mII], ["wait_state", R.gII, "open", 3.0],
		["goto", B0 + Vector3(0, 0, 3.0)], ["goto", B0 + Vector3(0, 0, -1.5)], ["expect_cp", 0],
		# B. a jump into B presses IV (grey); from the lift a jump reaches III; cast through the door
		["goto", R.b_iv, 0.15], ["expect_light", "none"], ["#shot", "b_room"], ["#shot", "b_jump", J],
		["jump_press", R.bIV], ["wait_state", R.lIV, "up", 3.0],
		["goto", R.b_below_lift, 0.1], ["hold", {"move": Vector2(0, -0.5), "move_t": 0.35, "jump": true, "t": 0.5}],
		["goto", R.b_lift, 0.12], ["expect_light", "beam"], ["#shot", "b_lift", {"yaw": 20}],
		["jump_press", R.mIII], ["wait_state", R.gIII, "open", 3.0],
		["cast", R.PAPER_B],
		["goto", B0 + Vector3(0.7, 0.9, -18.0)], ["goto", C.call(Vector3(0, 0, -1.5))],
		["expect_cp", 1],
		# C. the trap first: the grate's sunlit square presses V, B dies, gate IV stays shut.
		#    R puts the room back exactly as it was.
		["goto", R.c_sq, 0.12], ["#shot", "c_square", {"yaw": 30}], ["point", R.mV, 2.0], ["wait_state", R.lV, "up", 3.0],
		["expect_light", "sun"], ["expect_state", R.gIV, "closed"], ["#shot", "c_trapped", {"yaw": 60}],
		["respawn"], ["expect_state", R.lV, "down"], ["expect_mark", R.mV, false],
		["expect_light", "none"],
		#    IV first, from B's north edge; then the grate's square presses V and kills B
		["goto", R.c_iv, 0.12], ["expect_light", "beam"], ["expect_mark", R.mV, false], ["#shot", "c_iv_jump", {"jump": true, "at": 0.34, "yaw": 40}],
		["jump_press", R.cIV], ["wait_state", R.gIV, "open", 3.0],
		["goto", R.c_sq, 0.12], ["point", R.mV, 2.0], ["wait_state", R.lV, "up", 3.0],
		["expect_light", "sun"],
		["cast", R.PASS_C],
		["goto", C.call(Vector3(1.0, -3.0, -13.0))], ["goto", C.call(Vector3(1.0, -3.0, -18.5))],
		["goto", D.call(Vector3(0, 0, -1.8))],
		["expect_cp", 2],
		# D. under the paper; out of the up-beam's top onto VI; back up; the freed beam presses VII
		["goto", R.d_paper, 0.12], ["expect_light", "sun"], ["#shot", "d_room", {"yaw": -30, "pitch": -25}],
		["cast", R.PAPER_D],
		["goto", R.d_pit, 0.12], ["expect_light", "beam"], ["expect_mark", R.mVI, false], ["#shot", "d_pit"], ["#shot", "d_pit_jump", J],
		["jump_press", R.mVI], ["wait_state", R.gVI, "open", 3.0],
		["cast", R.PAPER_D],
		["#shot", "d_on_paper", {"yaw": 60}], ["point", R.mVII, 2.0], ["wait_state", R.gVII, "open", 4.0],
		["goto", D.call(Vector3(-1.5, 0, -4.8))], ["goto", D.call(Vector3(-4.6, 0, -4.6))], ["goto", R.d_cage, 0.2],
		["goto", D.call(Vector3(-4.6, -3.5, -10.9))],
		["goto", goal_node.global_position + Vector3(0, 0, 1.5), 0.3],
		["expect_goal"],
	])
