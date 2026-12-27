extends NoonBase
## BOOK II · I. The Undercroft. (spec: docs/NOON_PUZZLES.md §4, N1)
## No new items. The tutorial's rules, seen properly: stone refuses, paper forgives, iron lets
## everything through but you, and your HEIGHT chooses which light owns you.
##   A  Trapdoor           paper holds you up, not your shadow; no light, no cast
##   B  Through the Bars   jump INTO a beam: its shadow passes bars your body can't
##   C  Out of the Light   jump OUT of a beam: above it, the sun drops you through the grate
##   D  Beneath the Bridge onto a paper catwalk by going under it first
## Rooms chain toward -Z and down. Each is built in its own local frame (`org`).

var R := {}
const A0 := Vector3(0, 0, 0)
const B0 := Vector3(0, -4.5, -15)
const C0 := Vector3(0, -5.5, -34.5)
const D0 := Vector3(0, -9.5, -55)


func setup() -> void:
	super()
	kill_y = -26.0


func build() -> void:
	seed(12)
	_room_trapdoor()
	_room_bars()
	_room_out_of_the_light()
	_room_bridge()
	if OS.get_cmdline_user_args().has("--points"):
		for k in R:
			if R[k] is Vector3:
				print("N1 %s = %s" % [k, R[k]])


# ==================================================================== A. Trapdoor
# Two paper panels in the floor over a lower room. Only one is under the skylight.
func _room_trapdoor() -> void:
	org = A0
	spawn(Vector3(1.5, 0, 2.2), 0)
	# upper hall: x -5..5, z 4..-11, floor 0, vault 6
	slab(0.0, 0.5, -5, 5, -11, 4, [Rect2(-3.4, -7.2, 2.4, 2.4), Rect2(1.0, -7.2, 2.4, 2.4)], "slate")
	R.P1 = paper_floor(Vector3(-2.2, 0, -6), 2.4, 2.4)     # under the skylight
	R.P2 = paper_floor(Vector3(2.2, 0, -6), 2.4, 2.4)      # under stone
	# the skylight is shifted +z by the sun's lean so the light lands squarely on P1
	slab(7.0, 1.0, -5.6, 5.6, -11.6, 4.6, [Rect2(-3.4, -7.0, 2.4, 2.4)])
	wall_x(-5.6, -5.0, -11.6, 4.6, -4.5, 7.0)
	wall_x(5.0, 5.6, -11.6, 4.6, -4.5, 7.0)
	wall_z(-11.6, -11.0, -5.6, 5.6, -0.5, 7.0)
	# the way you came in: a barred gate to the sunlit stair up to the square
	wall_z(4.0, 4.6, -5.6, 5.6, -0.5, 7.0, [Rect2(-1.2, 0.0, 2.4, 3.2)])
	bars(Vector3(-1.2, 0, 4.3), Vector3(1.2, 0, 4.3), 0.0, 3.2)
	slab(0.0, 0.5, -1.8, 1.8, 4.6, 9.0, [], "slate")
	wall_x(-2.4, -1.8, 4.6, 9.0, 0.0, 7.0)
	wall_x(1.8, 2.4, 4.6, 9.0, 0.0, 7.0)
	for i in 5:
		block(at(Vector3(0, 0.45 * (i + 1), 6.2 + i * 0.6)), Vector3(3.6, 0.45 * (i + 1), 0.6), "stone")
	fill(Vector3(0, 2.0, 6.5), 1.2, 6.0)
	plaque(at(Vector3(-0.6, 0, 0.9)), "THE KEEPERS' RULE\nStone stops the light, and keeps the shadow.\nPaper lets the light through, but keeps the shadow: you come out on its far side.\nIron lets light and shadow through alike. Only you are stopped.\nWater keeps everything.", 3.2)
	plaque(at(Vector3(0, 0, -8.6)), "Paper holds the gnomon up.\nIt does not hold its shadow.", 3.0)
	sun_shaft(Vector3(-2.2, 7.5, -5.8), Vector3(-2.2, 0.0, -6.0), 1.1, 0.07)
	fill(Vector3(-2.2, 1.2, -6.0), 0.8, 5.0)
	# lower room: x -5..5, z -2..-10, floor -4.5. You arrive under P1 and drop in.
	slab(-4.5, 1.0, -5, 5, -10.6, -1.4, [], "cobble")
	wall_z(-2.0, -1.4, -5.0, 5.0, -4.5, -0.5)
	wall_z(-10.6, -10.0, -5.0, 5.0, -4.5, -0.5, [Rect2(-1.2, -4.5, 2.4, 3.0)])
	fill(Vector3(-2.2, -3.4, -6.2), 1.4, 6.0)
	# corridor to B
	slab(-4.5, 1.0, -1.5, 1.5, -13.8, -10.6, [], "cobble")
	wall_x(-2.1, -1.5, -13.8, -10.6, -4.5, -0.5)
	wall_x(1.5, 2.1, -13.8, -10.6, -4.5, -0.5)
	slab(-0.5, 0.5, -2.1, 2.1, -13.8, -10.6)
	fill(Vector3(0, -2.4, -12.2), 0.5, 4.0)
	R.a_p1 = at(Vector3(-2.2, 0, -6))
	R.a_p2 = at(Vector3(2.2, 0, -6))


# ==================================================================== B. Through the Bars
# A dark antechamber. Mirror O above the door throws a thin beam over your head, through
# the bars, down into the lit cell. Standing, you are in no light at all. Jump into O.
func _room_bars() -> void:
	org = B0
	var th := deg_to_rad(20.0)
	var o_dir := Vector3(0, -sin(th), -cos(th))
	var o_r := 0.5
	# axis 2.2 m over the floor at z -4.5 (see spec), traced back to the door wall
	var y_at := func(z: float) -> float: return 2.2 + (z + 4.5) * tan(th)
	# entry floor z 0..-6 at 0; bars at -6; the cell z -6..-17 at -1
	slab(0.0, 1.0, -5, 5, -6, 0, [], "slate")
	R.CELL = block(at(Vector3(0, -1.0, -11.5)), Vector3(10, 1.0, 11), "cobble")
	bars(Vector3(-5, 0, -6), Vector3(5, 0, -6), -1.0, 6.0)
	# door wall, two layers: the front one holds the mirror niche (open to the sky above)
	wall_z(0.0, 0.8, -5.6, 5.6, -1.0, 7.0, [Rect2(-1.2, 0.0, 2.4, 2.9), Rect2(-1.0, 3.2, 2.0, 3.8)])
	wall_z(0.8, 1.2, -5.6, 5.6, -1.0, 7.0, [Rect2(-1.2, 0.0, 2.4, 2.9)])
	block(at(Vector3(0, 3.2, 0.4)), Vector3(2.0, 0.3, 0.8), "stone")    # niche sill
	slab(7.0, 1.0, -5.6, 5.6, -17.6, 1.2, [Rect2(-1.0, 0.0, 2.0, 0.8), Rect2(-2.0, -15.3, 4.0, 5.0)])
	wall_x(-5.6, -5.0, -17.6, 1.2, -1.0, 7.0)
	wall_x(5.0, 5.6, -17.6, 1.2, -1.0, 7.0)
	wall_z(-17.6, -17.0, -5.6, 5.6, -2.0, 7.0, [Rect2(-1.2, -1.0, 2.4, 3.0)])
	var oz := -0.05
	R.O_B = mirror_beam(Vector3(0, y_at.call(oz), oz), o_dir, 16.0, o_r)
	mirror(Vector3(0, y_at.call(oz), 0.4), o_dir, Vector2(1.3, 1.1), 7.5)
	plaque(at(Vector3(-3.2, 0, -2.4)), "The bars stop the gnomon.\nThey do not stop its shadow.", 3.2)
	checkpoint(at(Vector3(3.4, 0, -1.5)), 0)
	sun_shaft(Vector3(0, 7.5, -12.6), Vector3(0, -1.0, -12.9), 1.9, 0.05)
	fill(Vector3(0, 0.5, -12.8), 1.2, 7.0)
	fill(Vector3(0, 1.8, -2.5), 0.35, 6.0, Color(0.6, 0.7, 0.9))
	# corridor to C
	slab(-1.0, 1.0, -1.5, 1.5, -18.9, -17.6, [], "cobble")
	wall_x(-2.1, -1.5, -18.9, -17.6, -1.0, 3.0)
	wall_x(1.5, 2.1, -18.9, -17.6, -1.0, 3.0)
	slab(3.0, 1.0, -2.1, 2.1, -18.9, -17.6)
	# --- design checks
	# standing anywhere on the entry floor, O never holds you (the bars stop you at z -5.7)
	var zz := 0.0
	while zz >= -5.7:
		design_check((y_at.call(zz) - 0.55) * cos(th) > o_r + 0.1, "B: standing at z %.1f is inside O" % zz)
		zz -= 0.1
	# every shadow O can throw lands on the cell floor, clear of the walls
	var cross: float = -4.5 - (2.2 + 1.0) / tan(th)
	var spread: float = o_r / sin(th)
	design_check(cross + spread < -6.5 and cross - spread > -16.5, "B: O's landings (%.1f +- %.1f) leave the cell" % [cross, spread])
	R.b_spot = at(Vector3(0, 0, -4.5))
	R.b_bars = at(Vector3(0, 0, -5.65))


# ==================================================================== C. Out of the Light
# A wide grate floor over the lit way out - but the only sunlight is one small square
# from the skylight, and a fat, low beam W lies right across it. W owns you and throws your
# shadow at the east wall (onto a paper screen: a side closet with the Stray Minute).
# Walking sideways out of W takes you into the dark. Jumping above it doesn't.
# The grate is wide (not the spec's 1.6 m) so that the drop ring below stays in view:
# down a narrow hole it hides behind the floor from every normal camera angle.
func _room_out_of_the_light() -> void:
	org = C0
	var w_r := 1.4
	var gz := -6.0
	var sun_half := 0.8                          # the skylight's square of sun: 1.6 x 1.6
	slab(0.0, 1.0, -6, 6, -12, 0, [Rect2(-3.6, gz - 3.6, 7.2, 7.2)], "slate")
	R.G_C = grate(at(Vector3(0, 0, gz)), Vector3(7.2, 0.3, 7.2))
	# the skylight is shifted +z by the sun's lean so its light falls centred on gz
	slab(7.0, 1.0, -6.6, 6.4, -12.6, 0.6, [Rect2(-sun_half, gz - sun_half + 0.2, 2 * sun_half, 2 * sun_half)])
	wall_z(0.0, 0.6, -6.6, 6.4, -1.0, 7.0, [Rect2(-1.2, 0.0, 2.4, 2.9)])
	wall_z(-12.6, -12.0, -6.6, 11.0, -1.0, 7.0)
	# west wall: the mirror niche behind bars, open to the sky
	wall_x(-6.6, -6.0, -12.6, 0.6, -1.0, 7.0, [Rect2(gz - 1.4, 0.0, 2.8, 2.2)])
	block(at(Vector3(-7.5, -0.3, gz)), Vector3(1.8, 0.7, 2.8), "stone")
	wall_x(-9.0, -8.4, gz - 2.0, gz + 2.0, -1.0, 7.0)
	wall_z(gz - 2.0, gz - 1.4, -9.0, -6.6, -1.0, 7.0)
	wall_z(gz + 1.4, gz + 2.0, -9.0, -6.6, -1.0, 7.0)
	bars(Vector3(-6.3, 0, gz - 1.4), Vector3(-6.3, 0, gz + 1.4), -0.3, 2.2)
	R.W_C = mirror_beam(Vector3(-5.95, 0.55, gz), Vector3.RIGHT, 16.3, w_r)
	mirror(Vector3(-7.5, 0.55, gz), Vector3.RIGHT, Vector2(2.6, 1.8), 8.0)
	# east wall: the paper screen (standing height, in W's line) and the closet's window
	wall_x(6.0, 6.4, -12.6, 0.6, -1.0, 7.0, [Rect2(gz - 1.0, 0.15, 2.0, 1.2), Rect2(-11.8, 2.4, 1.4, 2.0)])
	R.SCREEN = cloth(at(Vector3(6.2, 0.75, gz)), Vector3(2.0, 1.2, 0.08), PAPER, Vector3(0, 90, 0))
	# the closet: land here, climb the ramp, collect the minute, step out of the window (a 2.4 m
	# drop you can't jump back up)
	slab(0.0, 1.0, 6.4, 10.4, -12.0, -2.5, [], "cobble")
	wall_z(-2.5, -1.9, 6.0, 11.0, -1.0, 6.0)
	wall_x(10.4, 11.0, -12.0, -1.9, -1.0, 6.0)
	slab(6.0, 1.0, 6.0, 11.0, -12.6, -1.9)
	ramp(at(Vector3(9.4, 0.0, -7.6)), at(Vector3(9.4, 2.4, -10.4)), 2.0, "stone")
	block(at(Vector3(8.4, 2.4, -11.2)), Vector3(4.0, 3.4, 1.6), "stone")
	minute(at(Vector3(7.3, 3.2, -11.2)))
	plaque(at(Vector3(9.6, 0, -3.3)), "Every light has edges.\nEven overhead.", 2.6)
	fill(Vector3(8.4, 2.5, -6.0), 0.7, 6.0)
	fill(Vector3(8.4, 4.0, -11.0), 0.5, 4.0)
	checkpoint(at(Vector3(-3.6, 0, -1.5)), 0)
	sun_shaft(Vector3(0, 7.5, gz + 0.25), Vector3(0, -4.0, gz - 0.1), 0.85, 0.09)
	fill(Vector3(0, 2.5, gz), 0.6, 5.0)
	# the lower room under the grate (4 m down; its sunlit square is the only way on) and
	# the corridor on to D
	R.CORR_C = block(at(Vector3(0, -4.0, gz)), Vector3(7.2, 1.0, 7.2), "cobble")      # z -2.4..-9.6
	block(at(Vector3(0, -4.0, -11.95)), Vector3(3.0, 1.0, 4.7), "cobble")             # z -9.6..-14.3
	wall_x(-4.2, -3.6, -10.2, -1.8, -4.0, -1.0)
	wall_x(3.6, 4.2, -10.2, -1.8, -4.0, -1.0)
	wall_z(-2.4, -1.8, -4.2, 4.2, -4.0, -1.0)
	wall_z(-10.2, -9.6, -4.2, 4.2, -5.0, -1.0, [Rect2(-1.5, -4.0, 3.0, 3.0)])
	wall_x(-2.1, -1.5, -14.3, -10.2, -4.0, -1.0)
	wall_x(1.5, 2.1, -14.3, -10.2, -4.0, -1.0)
	slab(-0.5, 0.5, -2.1, 2.1, -14.3, -12.0)
	fill(Vector3(0, -2.2, gz - 0.2), 1.2, 6.0)
	fill(Vector3(0, -2.0, -12.5), 0.4, 5.0)
	# --- design checks: W swallows the square of sun with 0.6 m to spare, and a jump clears W
	design_check(w_r >= sun_half + 0.6, "C: W must cover the sunlit square + 0.6 m")
	design_check(0.55 + 2.0 > 0.55 + w_r + 0.4, "C: a full jump must rise well clear of W")
	R.c_g = at(Vector3(0, 0, gz))
	R.c_half = at(Vector3(0, 0, gz - 1.05))
	R.c_dark = at(Vector3(0, 0, gz - 2.6))


# ==================================================================== D. Beneath the Bridge
# A paper catwalk over deep water, 6 m out of reach. Mirror O's shadow reaches the paper -
# and paper from above lets you fall, onto the island beneath. The island's floor mirror
# throws your shadow UP through the paper: on top. Then the grate on B, as in C.
func _room_bridge() -> void:
	org = D0
	var isl_z := -9.4                            # where O's axis meets the paper; the up-beam U
	var isl_near := -7.4                         # the pier runs on past isl_z, so that a cast
	var isl_far := -15.2                         # made with running speed still lands on stone
	var o_r := 0.38
	var o_slope := 2.3 / -isl_z                 # axis 2.3 m up at the lip, reaching the paper over the island
	var o_dir := Vector3(0, -o_slope, -1).normalized()
	var o_z := 4.95
	var o_y := 2.3 + o_z * o_slope
	# E: the entry ledge, z 5..0 (lip at 0)
	R.E = block(at(Vector3(0, 0, 2.5)), Vector3(12, 6, 5), "slate")
	wall_z(5.0, 5.8, -6.6, 6.6, -1.0, 9.5, [Rect2(-1.2, 0.0, 2.4, 2.8), Rect2(-0.9, 3.0, 1.8, 6.5)])
	wall_z(5.8, 6.2, -6.6, 6.6, -1.0, 9.5, [Rect2(-1.2, 0.0, 2.4, 2.8)])
	block(at(Vector3(0, 2.95, 5.4)), Vector3(1.8, 0.15, 0.8), "stone")
	R.O_D = mirror_beam(Vector3(0, o_y, o_z), o_dir, 30.0, o_r)
	mirror(Vector3(0, o_y, 5.4), o_dir, Vector2(1.1, 1.0), 12.0)
	# a brass line in E's floor, under O's path
	iron_box(Vector3(0, 0.005, 2.2), Vector3(0.1, 0.02, 4.4), "brass")
	# the shaft: water, the island, the catwalk, B
	water(Vector3(0, -5.0, -9.0), Vector2(12, 18))
	R.ISLAND = block(at(Vector3(0, -4.0, (isl_near + isl_far) * 0.5)), Vector3(2.4, 5.0, isl_near - isl_far), "stone")
	R.U = beam(at(Vector3(0, -3.95, isl_z)), Vector3.UP, 3.0, 1.0, true)
	R.U.shadow_range = 5.0
	R.CAT = canopy(at(Vector3(0, 0, -12.0)), 2.4, 12.0, PAPER)                        # z -6..-18
	var rz := -6.4
	while rz > -18.0:
		iron_box(Vector3(0, -0.13, rz), Vector3(2.5, 0.06, 0.08))
		rz -= 1.6
	for sx in [-1.24, 1.24]:
		iron_box(Vector3(sx, -0.1, -12.0), Vector3(0.07, 0.14, 12.0))
	for cz in [-3.5, -9.5, -15.5]:
		for sx in [-4.2, 4.2]:
			pillar(at(Vector3(sx, 10.0, cz)), 0.45, 16.0, "marble", 12)
	# B: the far ledge z -18..-25 under a stone portico, as in C: a wide grate, one small
	# square of sun from a skylight, and the fat beam W_B lying across it. The square sits
	# deep in the grate so the drop ring stays in view from behind.
	var bz := -22.5
	slab(0.0, 1.0, -6, 6, -25, -18, [Rect2(-2.4, -24.4, 4.8, 5.8)], "slate")
	R.G_B = grate(at(Vector3(0, 0, -21.5)), Vector3(4.8, 0.3, 5.8))                   # z -18.6..-24.4
	slab(6.0, 1.0, -6.0, 6.0, -25.0, -18.0, [Rect2(-0.8, bz - 0.6, 1.6, 1.6)])
	sun_shaft(Vector3(0, 6.5, bz + 0.25), Vector3(0, -4.0, bz - 0.1), 0.85, 0.09)
	wall_z(-18.6, -18.0, -6.0, 6.0, -6.0, -1.0)
	block(at(Vector3(-4.2, -1.0, -21.8)), Vector3(3.6, 5.0, 6.4), "stone")
	block(at(Vector3(4.2, -1.0, -21.8)), Vector3(3.6, 5.0, 6.4), "stone")
	R.CORR_D = block(at(Vector3(0, -4.0, -21.8)), Vector3(4.8, 2.0, 6.4), "cobble")  # under B, floor -4
	R.W_B = mirror_beam(Vector3(-5.95, 0.55, bz), Vector3.RIGHT, 12.0, 1.4)
	mirror(Vector3(-7.5, 0.55, bz), Vector3.RIGHT, Vector2(2.6, 1.8), 12.0)
	block(at(Vector3(-7.5, -0.3, bz)), Vector3(1.8, 0.7, 2.8), "stone")
	wall_x(-9.0, -8.4, bz - 2.0, bz + 2.0, -6.0, 9.5)
	wall_z(bz - 2.0, bz - 1.4, -9.0, -6.6, -6.0, 9.5)
	wall_z(bz + 1.4, bz + 2.0, -9.0, -6.6, -6.0, 9.5)
	bars(Vector3(-6.3, 0, bz - 1.4), Vector3(-6.3, 0, bz + 1.4), -0.3, 2.2)
	# the shaft's walls (open to the sky)
	wall_x(-6.6, -6.0, -25.6, 6.2, -6.0, 9.5, [Rect2(bz - 1.4, 0.0, 2.8, 2.2)])
	wall_x(6.0, 6.6, -25.6, 6.2, -6.0, 9.5)
	wall_z(-25.6, -25.0, -6.6, 6.6, -6.0, 9.5, [Rect2(-2.0, -4.0, 4.0, 3.0)])
	checkpoint(at(Vector3(3.6, 0, 3.0)), 0)
	checkpoint(at(Vector3(1.8, 0, -19.3)), 0)
	# the threshold of the water clock (the goal)
	block(at(Vector3(0, -4.0, -29.3)), Vector3(8.0, 2.0, 8.6), "marble")               # z -25..-33.6
	wall_x(-4.6, -4.0, -34.2, -25.6, -4.0, 1.0)
	wall_x(4.0, 4.6, -34.2, -25.6, -4.0, 1.0)
	wall_z(-34.2, -33.6, -4.6, 4.6, -4.0, 1.0)
	slab(1.0, 1.0, -4.6, 4.6, -34.2, -25.6, [Rect2(-2.0, -31.6, 4.0, 4.0)])
	goal(at(Vector3(0, -4.0, -29.8)))
	plaque(at(Vector3(-2.8, -4.0, -26.4)), "Below the square the water clock is silent.\nIts hands have stopped at noon.", 3.0)
	fill(Vector3(0, -2.2, bz), 1.2, 5.0)
	fill(Vector3(0, 3.5, -20.0), 0.35, 7.0, Color(0.6, 0.7, 0.9))
	fill(Vector3(0, -2.0, -26.0), 0.6, 5.0)
	fill(Vector3(0, -2.8, isl_z), 1.0, 5.0, Color(1.0, 0.8, 0.5))
	# --- design checks
	not_jumpable(6.0, 0.0, "D: E -> catwalk")
	not_jumpable(-isl_near, 4.0, "D: E -> island")
	# every O shadow lands on paper above the island, with room for the capsule
	var spread := o_r / sin(atan(o_slope))
	design_check(isl_z + spread < isl_near - 0.35 and isl_z - spread > isl_far + 2.5, "D: O's landings (%.1f +- %.2f) miss the island" % [isl_z, spread])
	# on E, standing is never inside O
	design_check((2.3 - 0.55) * cos(atan(o_slope)) > o_r + 0.3, "D: standing at the lip is inside O")
	# U ends well below the catwalk: standing on the paper, the up-beam can't hold you
	design_check(-3.95 + 3.0 < 0.55 - 1.0, "D: U reaches the catwalk")
	R.d_lip = at(Vector3(0, 0, -0.1))
	R.d_u = at(Vector3(0, -4.0, isl_z))
	R.d_gb = at(Vector3(0, 0, bz))


# ==================================================================== route (the canonical solution)
func route() -> Array:
	var A := func(v: Vector3) -> Vector3: return A0 + v
	var B := func(v: Vector3) -> Vector3: return B0 + v
	var C := func(v: Vector3) -> Vector3: return C0 + v
	var D := func(v: Vector3) -> Vector3: return D0 + v
	var J := {"jump": true, "at": 0.34}
	var r := [
		# A. the unlit panel does nothing; the sunlit one is a trapdoor
		["goto", R.a_p2], ["expect_light", "none"],
		["goto", R.a_p1], ["expect_light", "sun"],
		["#shot", "a_on_paper"],
		["cast", R.P1],
		["goto", A.call(Vector3(0, -4.5, -8.5))], ["goto", A.call(Vector3(0, -4.5, -13.5))],
		["expect_cp", 0],
		# B. dark antechamber; even at the bars you stand below O. Jump into it.
		["goto", R.b_bars, 0.1], ["expect_light", "none"],
		["goto", R.b_spot], ["expect_light", "none"],
		["#shot", "b_jump", J], ["#shot", "b_jump_side", {"jump": true, "at": 0.34, "yaw": 60}],
		["jump_cast", R.CELL, {"hold": 0.5, "verify": R.CELL}],
		["goto", B.call(Vector3(0, -1, -16.0))], ["goto", B.call(Vector3(0, -1, -18.6))],
		["expect_cp", 1],
		# C. the red herring first: W throws you through the paper into the closet
		["goto", R.c_g], ["expect_light", "beam"],
		["#shot", "c_on_grate"],
		["cast", R.SCREEN],
		["goto", C.call(Vector3(9.4, 0, -7.0)), 0.3], ["goto", C.call(Vector3(9.4, 2.4, -10.9)), 0.3],
		["goto", C.call(Vector3(7.3, 2.4, -11.1)), 0.2], ["expect_minute"],
		["hold", {"move": Vector2(-1, 0), "t": 0.7}],
		# ...half off the grate you are still inside W; only jumping clears it
		# ...and out of W's side, on the grate, there is no light at all
		["goto", R.c_half, 0.08], ["expect_light", "beam"],
		["goto", R.c_dark, 0.12], ["expect_light", "none"],
		["goto", R.c_g, 0.12],
		["#shot", "c_jump", J], ["#shot", "c_jump_look", {"jump": true, "at": 0.34, "yaw": 0, "pitch": -45}],
		["jump_cast", R.CORR_C, {"hold": 0.5, "verify": R.CORR_C}],
		["goto", C.call(Vector3(0, -4, -9.0))], ["goto", C.call(Vector3(0, -4, -13.5))],
		["goto", D.call(Vector3(0, 0, 3.8))],
		["expect_cp", 2],
		# D. O's shadow on the paper takes you UNDER it, onto the island
		["goto", R.d_lip, 0.1],
		["#shot", "d_lip"], ["#shot", "d_lip_jump", J],
		["#shot", "d_lip_jump_side", {"jump": true, "at": 0.34, "yaw": 55, "pitch": -25}],
		["#shot", "d_lip_jump_look", {"jump": true, "at": 0.34, "yaw": 0, "pitch": -35}],
		["jump_cast", R.CAT, {"hold": 0.5, "verify": R.ISLAND}],
		["goto", R.d_u, 0.15], ["expect_light", "beam"],
		["#shot", "d_island"],
		["cast", R.CAT],                                   # the up-beam puts you ON the paper
		["expect_light", "sun"],
		["#shot", "d_catwalk"],
		["goto", D.call(Vector3(0, 0, -17.0))], ["goto", D.call(Vector3(0, 0, -18.8))],
		["expect_cp", 3],
		["goto", R.d_gb, 0.12], ["expect_light", "beam"],
		["#shot", "d_b_jump", J],
		["jump_cast", R.CORR_D, {"hold": 0.5, "verify": R.CORR_D}],
		["goto", D.call(Vector3(0, -4, -25.3))],
		["goto", goal_node.global_position + Vector3(0, 0, 2.7), 0.3],
		["expect_goal"],
	]
	return with_shots(r)
