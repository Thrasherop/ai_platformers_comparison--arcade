extends NoonBase
## BOOK II · IV. The Sluices. (spec: docs/NOON_PUZZLES.md §4, N4)
## New: water level as a mechanism, and floats (a wooden deck with a grate well) that ride it.
## Water drowns you and catches shadows (red); light goes through it.
## Glyphs name the water's height: "0" drained, "III" mid, "VI" high.
##   A  Low Water               teach: marks move water; water hides the floor you need
##   B  The Float               the button that lifts the float is under the float's own well
##   C  The Level Is the Aim    point, don't go: the high water throws your shadow further
##                              than any jump
##   D  Communicating Vessels   one body of water in two basins. The mark that lifts YOU
##                              empties the other side; the steep beam exists only at the top;
##                              the last button is under the other float, dry only then

var R := {}
const A0 := Vector3(0, 0, 0)
const B0 := Vector3(0, -7.3, -16)
const C0 := Vector3(0, -4.3, -34)
const D0 := Vector3(1.5, -4.6, -67.2)


func setup() -> void:
	super()
	kill_y = -24.0


func build() -> void:
	seed(44)
	_room_low_water()
	_room_float()
	_room_aim()
	_room_vessels()


# ==================================================================== A. Low Water
func _room_low_water() -> void:
	org = A0
	spawn(Vector3(0, 0, 2.0), 0)
	slab(0.0, 0.5, -5, 5, -10, 3, [Rect2(-1.2, -8.5, 2.4, 8.0), Rect2(3.2, -5.8, 1.6, 1.6)], "slate")
	R.GA = grate(at(Vector3(0, 0, -4.5)), Vector3(2.4, 0.3, 8.0))
	R.CHAMBER = block(at(Vector3(0, -4.0, -4.5)), Vector3(4.8, 1.0, 9.0), "cobble")
	wall_x(-3.0, -2.4, -9.6, 0.6, -4.0, -0.5)
	wall_x(2.4, 3.0, -9.6, 0.6, -4.0, -0.5)
	wall_z(0.0, 0.6, -3.0, 3.0, -4.0, -0.5)
	wall_z(-9.6, -9.0, -3.0, 3.0, -5.0, -0.5, [Rect2(-1.2, -4.0, 2.4, 2.6)])
	R.wA = mech("0", {"full": Vector3.ZERO, "low": Vector3(0, -2.3, 0)}, "full", 2.0)
	mech_water(R.wA, Vector3(0, -2.0, -4.5), Vector2(4.8, 9.0))
	# the alcove pit
	block(at(Vector3(4.0, -1.5, -5.0)), Vector3(1.6, 1.0, 1.6), "cobble")
	grate(at(Vector3(4.0, 0, -5.0)), Vector3(1.6, 0.3, 1.6))
	var p := shadow_land(at(Vector3(4.0, 0, -5.0)), -1.5)
	R.mA = mark(Vector3(4.0, -1.5, p.z - org.z), Vector3.UP, Vector2(1.2, 1.2), [[R.wA, "low"]], {"glyph": "0"})
	wall_x(-5.6, -5.0, -10.6, 3.6, -0.5, 6.0)
	wall_x(5.0, 5.6, -10.6, 3.6, -0.5, 6.0)
	wall_z(3.0, 3.6, -5.6, 5.6, -0.5, 6.0)
	wall_z(-10.6, -10.0, -5.6, 5.6, -0.5, 6.0)
	# the way on, from the chamber floor
	slab(-4.0, 1.0, -1.2, 1.2, -14.0, -9.6, [], "cobble")
	wall_x(-1.8, -1.2, -14.0, -9.6, -4.0, -1.0)
	wall_x(1.2, 1.8, -14.0, -9.6, -4.0, -1.0)
	slab(-0.5, 0.5, -1.8, 1.8, -14.0, -9.6)
	plaque(at(Vector3(-2.2, 0, 1.4)), "THE SLUICES\nWater hides what lies beneath it.", 3.0)
	R.a_walk = at(Vector3(0, 0, -4.5))
	R.a_pit = at(Vector3(4.0, 0, -5.0))


# ==================================================================== B. The Float
# A drained basin with its float resting on the floor. On the dock, HIGH (VI) and LOW (0)
# under grates, far from the edge. On the basin floor, under the float's well, another VI.
func _room_float() -> void:
	org = B0
	var fz := -8.4
	R.wB = mech("", {"low": [Vector3.ZERO], "high": [Vector3(0, 6.2, 0)]}, "low", 1.6)
	mech_water(R.wB, Vector3(0, -0.2, fz), Vector2(4.8, 4.8))
	R.FLOAT_B = float_(R.wB, 0, -0.2, Vector3(0, 0, fz), 0.6)
	R.BASIN_B = block(at(Vector3(0, 0, fz)), Vector3(4.8, 1.0, 4.8), "cobble")
	# the dock (3.3) south, 8 m long; the exit ledge (6.3) north
	slab(3.3, 3.3, -3, 3, -6, 2.4, [Rect2(-2.1, 0.4, 1.2, 1.2), Rect2(0.9, 0.4, 1.2, 1.2)], "slate")
	grate(at(Vector3(-1.5, 3.3, 1.0)), Vector3(1.2, 0.3, 1.2))
	grate(at(Vector3(1.5, 3.3, 1.0)), Vector3(1.2, 0.3, 1.2))
	block(at(Vector3(-1.5, 1.8, 1.0)), Vector3(1.2, 1.0, 1.2), "cobble")
	block(at(Vector3(1.5, 1.8, 1.0)), Vector3(1.2, 1.0, 1.2), "cobble")
	var ph := shadow_land(at(Vector3(-1.5, 3.3, 1.0)), 1.8)
	var pl := shadow_land(at(Vector3(1.5, 3.3, 1.0)), 1.8)
	R.mHIGH_dock = mark(Vector3(-1.5, 1.8, ph.z - org.z), Vector3.UP, Vector2(1.0, 1.0), [[R.wB, "high"]], {"glyph": "VI", "radio": "levelB"})
	R.mLOW_dock = mark(Vector3(1.5, 1.8, pl.z - org.z), Vector3.UP, Vector2(1.0, 1.0), [[R.wB, "low"]], {"glyph": "0", "radio": "levelB"})
	var pf := shadow_land(at(Vector3(0, 0.6, fz)), 0.0, 1.4)
	R.mHIGH_floor = mark(Vector3(0, 0.0, pf.z - org.z), Vector3.UP, Vector2(1.2, 1.2), [[R.wB, "high"]], {"glyph": "VI", "radio": "levelB"})
	R.LEDGE_B = block(at(Vector3(0, 6.3, -12.4)), Vector3(6, 6.3, 3.2), "slate")      # z -10.8..-14
	wall_x(-3.0, -2.4, -10.8, -6.0, -0.5, 9.5)
	wall_x(2.4, 3.0, -10.8, -6.0, -0.5, 9.5)
	wall_x(-3.6, -3.0, -14.0, 2.4, -0.5, 9.5)
	wall_x(3.0, 3.6, -14.0, 2.4, -0.5, 9.5)
	wall_z(2.4, 3.0, -3.6, 3.6, 3.3, 9.5, [Rect2(-1.2, 3.3, 2.4, 2.8)])
	checkpoint(at(Vector3(-2.2, 3.3, -1.2)), 0)
	fill(Vector3(0, 2.0, fz), 0.6, 6.0)
	# the way on from the ledge (y 6.3)
	slab(6.3, 1.0, -1.2, 1.2, -18.0, -14.0, [], "cobble")
	wall_x(-1.8, -1.2, -18.0, -14.0, 5.0, 9.5)
	wall_x(1.2, 1.8, -18.0, -14.0, 5.0, 9.5)
	R.b_edge = at(Vector3(0, 3.3, -5.6))
	R.b_well = at(Vector3(0, 0.6, fz))
	R.b_high = at(Vector3(-1.5, 3.3, 1.0))
	R.b_low = at(Vector3(1.5, 3.3, 1.0))


# ==================================================================== C. The Level Is the Aim
# The float sits at mid, beside the dock (west). Sheet T comes down from the south at 20 deg
# and ends at the bars: on the float it owns you at mid and at high, and nowhere else.
# Beyond the bars, two ledges at 3.0: P (roofed, with VI on it) and, past a gap, Q.
#   standing at mid -> P's near half;  a jump at mid -> P's far half (VI)
#   standing at high -> Q.  No jump from mid reaches Q; P is a dead end with a way back.
func _room_aim() -> void:
	org = C0
	var zf := -7.0
	var th := deg_to_rad(20.0)
	var t_dir := Vector3(0, -sin(th), -cos(th))
	var t_hh := 2.3
	var y_at := func(z: float) -> float: return 5.35 + (z - zf) * tan(th)
	R.wC = mech("III", {"mid": [Vector3(0, 3.2, 0)], "high": [Vector3(0, 6.2, 0)]}, "mid", 2.0)
	mech_water(R.wC, Vector3(0, -0.2, zf), Vector2(4.8, 4.8))
	R.FLOAT_C = float_(R.wC, 0, -0.2, Vector3(0, 0, zf), 0.6)
	block(at(Vector3(0, 0, zf)), Vector3(4.8, 1.0, 4.8), "cobble")
	# the dock, west of the basin
	R.DOCK_C = block(at(Vector3(-4.2, 3.3, -6.0)), Vector3(3.6, 3.8, 10.0), "slate")   # x -6..-2.4, z -1..-11
	slab(3.3, 3.8, -6.0, 1.2, -1.0, 0.5, [], "slate")
	wall_z(0.5, 1.1, -6.6, -1.2, -0.5, 7.0)
	wall_x(1.2, 1.8, -3.8, 0.5, 3.3, 7.0)
	wall_x(2.4, 3.0, -9.6, -4.4, -0.5, 9.0)
	wall_z(-4.4, -3.8, -2.4, 3.0, -0.5, 9.0)
	wall_x(-6.6, -6.0, -11.0, 1.0, -0.5, 9.0)
	bars(Vector3(-2.4, 0, -9.5), Vector3(2.4, 0, -9.5), -0.5, 9.0)
	# sheet T: from a mirror high on the south wall, down across the float, ending at the bars
	var o_z := -4.45
	var t_len := 5.45
	R.T = sheet_beam(Vector3(0, y_at.call(o_z), o_z), t_dir, t_len, 1.6, t_hh)
	R.T.occlude = false   # tilted and short: tracing low points back to its plane would hit the south wall
	mirror(Vector3(0, y_at.call(o_z) + 0.2, -4.1), t_dir, Vector2(3.2, 1.6), 12.0)
	# P (roofed) and Q beyond the bars, at 3.0
	R.P = block(at(Vector3(0, 3.0, -12.7)), Vector3(4.8, 3.5, 5.8), "slate")          # z -9.8..-15.6
	block(at(Vector3(0, 9.4, -13.0)), Vector3(6.0, 0.4, 7.0), "stone")                 # P's roof: high, above every shadow path
	R.mVI = mark(Vector3(0, 3.0, -13.8), Vector3.UP, Vector2(3.2, 3.6), [[R.wC, "high"]], {"glyph": "VI"})
	R.Q = block(at(Vector3(0, 3.0, -20.2)), Vector3(4.8, 3.5, 3.6), "slate")          # z -18.4..-22
	wall_x(-3.0, -2.4, -24.0, -9.5, -4.0, 9.0, [Rect2(-15.6, 3.0, 1.6, 2.4)])
	wall_x(2.4, 3.0, -24.0, -9.5, -4.0, 9.0)
	bars(Vector3(-2.4, 0, -17.0), Vector3(2.4, 0, -17.0), -4.0, 9.0)
	# P's way back: a doorway in its west side drops into a passage that climbs to the dock
	slab(0.2, 1.0, -6.0, -3.0, -20.0, -11.0, [], "cobble")
	wall_x(-6.6, -6.0, -20.0, -11.0, 0.2, 3.3)
	wall_z(-20.6, -20.0, -6.6, -2.4, -0.5, 6.4)
	ramp(at(Vector3(-4.5, 0.2, -17.0)), at(Vector3(-4.5, 3.3, -11.0)), 3.0, "stone")
	checkpoint(at(Vector3(-4.8, 3.3, -2.0)), 0)
	fill(Vector3(0, 4.0, -12.7), 0.4, 5.0)
	fill(Vector3(0, 5.0, zf), 0.5, 6.0)
	# the way on from Q (3.0)
	slab(3.0, 1.0, -1.2, 1.2, -26.0, -22.0, [], "cobble")
	wall_x(-1.8, -1.2, -26.0, -22.0, 2.0, 7.0)
	wall_x(1.2, 1.8, -26.0, -22.0, 2.0, 7.0)
	# --- design checks: who T holds, and where it throws you
	var in_t := func(z: float, y: float) -> bool:
		var d := Vector3(0, y, z) - Vector3(0, y_at.call(o_z), o_z)
		var t := d.dot(t_dir)
		var up := Vector3(0, cos(th), -sin(th))
		return t >= -0.2 and t <= t_len and absf(d.dot(up)) <= t_hh
	for fzp in [-9.3, -7.0, -4.7]:
		design_check(in_t.call(fzp, 3.85) and in_t.call(fzp, 6.85), "C: T must hold the float at mid and high (z %.1f)" % fzp)
	var land := func(zp: float, cy: float) -> float: return zp - (cy - 3.0) / tan(th)
	design_check(land.call(-9.3, 5.85) - 0.9 > -18.4, "C: no jump from mid may reach Q")
	design_check(land.call(-4.7, 3.85) > -12.0 + 0.2, "C: standing at mid must not press VI")
	design_check(land.call(-9.3, 6.85) < -18.4 - 0.3, "C: standing at high must reach Q")
	R.c_mid = at(Vector3(0, 3.3, -7.0))
	R.c_high = at(Vector3(0, 6.3, -8.9))


# ==================================================================== D. Communicating Vessels
# Two basins, one water: state W (west high, east drained), E (east high, west drained) or
# = (both mid, the start). Beam D runs level at float W's standing height at mid, over float E,
# onto mark W on the east wall. Beam F falls steeply from high over float W at high only,
# through the bars, onto the drained float E. Mark E lies under float E's well.
func _room_vessels() -> void:
	org = D0
	var zb := -1.0          # the column D and F work in (float W's north half)
	R.wD = mech("", {"W": [Vector3(0, 6.2, 0), Vector3.ZERO], "E": [Vector3.ZERO, Vector3(0, 6.2, 0)],
		"=": [Vector3(0, 3.2, 0), Vector3(0, 3.2, 0)]}, "=", 2.5)
	mech_water(R.wD, Vector3(-2.7, -0.2, 0), Vector2(4.8, 4.8))
	mech_water(R.wD, Vector3(2.7, -0.2, 0), Vector2(4.8, 4.8))
	R.FLOAT_W = float_(R.wD, 0, -0.2, Vector3(-2.7, 0, 0), 0.6)
	R.FLOAT_E = float_(R.wD, 1, -0.2, Vector3(2.7, 0, 0), 0.6)
	block(at(Vector3(-2.7, 0, 0)), Vector3(4.8, 1.0, 4.8), "cobble")
	R.FLOOR_E = block(at(Vector3(2.7, 0, 0)), Vector3(4.8, 1.0, 4.8), "cobble")
	# the dividing wall: stone to 2, bars above to the top of the walls
	block(at(Vector3(0, 2.0, 0)), Vector3(0.6, 3.0, 4.8), "stone")
	bars(Vector3(0, 0, -2.4), Vector3(0, 0, 2.4), 2.0, 12.0)
	# the room
	wall_x(-5.7, -5.1, -3.0, 6.6, -1.0, 12.0, [Rect2(zb - 0.45, 3.4, 0.9, 0.9)])
	wall_x(5.1, 5.7, -3.0, 3.0, -1.0, 6.3)
	wall_z(-3.0, -2.4, -5.7, 5.7, -1.0, 12.0)
	wall_z(2.4, 3.0, 0.0, 6.0, -1.0, 12.0)
	# N (the entry ledge, 3.3) south of the west basin; X (the exit ledge, 6.3) east
	block(at(Vector3(-3.0, 3.3, 4.5)), Vector3(5.4, 4.3, 4.2), "slate")                 # z 2.4..6.6
	wall_z(6.6, 7.2, -5.7, 0.6, -1.0, 12.0, [Rect2(-2.7, 3.3, 2.4, 2.8)])
	wall_x(0.0, 0.6, 2.4, 6.6, 3.3, 12.0)
	R.X = block(at(Vector3(7.05, 6.3, 0)), Vector3(3.9, 7.3, 4.8), "slate")             # x 5.1..9
	wall_z(-3.0, -2.4, 6.0, 9.6, 6.3, 12.0)
	wall_z(2.4, 3.0, 6.0, 9.6, 6.3, 12.0)
	# beams
	R.D = mirror_beam(Vector3(-5.05, 3.85, zb), Vector3.RIGHT, 10.2, 0.5)
	mirror(Vector3(-5.4, 3.85, zb), Vector3.RIGHT, Vector2(0.8, 0.8), 12.5)
	var fa := deg_to_rad(52.5)
	var f_dir := Vector3(cos(fa), -sin(fa), 0)
	var f_x := -0.5
	var f_o := Vector3(f_x, 6.85, zb) - f_dir * (3.65 / sin(fa))
	R.F = mirror_beam(f_o, f_dir, 13.0, 0.5)
	mirror(f_o - f_dir * 0.3, f_dir, Vector2(0.9, 0.9), 13.0)
	iron_box(f_o - f_dir * 0.3 + Vector3(0, 1.4, 0), Vector3(0.08, 2.4, 0.08))
	# the marks: W on the east wall in D's line; E under float E's well; = on the entry ledge
	var t := func(s: String) -> Array: return [[R.wD, s]]
	R.mW = mark(Vector3(5.1, 3.85, zb), Vector3.LEFT, Vector2(1.4, 0.6), t.call("W"), {"glyph": "W", "radio": "vessels"})
	var pe := shadow_land(at(Vector3(2.7, 0.6, 0)), 0.0, 1.4)
	R.mE = mark(Vector3(2.7, 0.0, pe.z - org.z), Vector3.UP, Vector2(1.2, 1.2), t.call("E"), {"glyph": "E", "radio": "vessels"})
	R.mEq = mark(Vector3(-3.0, 3.3, 4.8), Vector3.UP, Vector2(1.2, 1.2), t.call("="), {"glyph": "=", "radio": "vessels"})
	R.mEq.latched = true
	R.mEq.fill = 1.0
	checkpoint(at(Vector3(-4.8, 3.3, 5.6)), 0)
	fill(Vector3(-2.7, 5.0, 0), 0.4, 8.0)
	fill(Vector3(2.7, 5.0, 0), 0.4, 8.0)
	# the goal, east of X
	block(at(Vector3(12.0, 6.3, 0)), Vector3(6.0, 2.0, 6.0), "marble")
	wall_x(14.4, 15.0, -3.0, 3.0, 6.3, 10.0)
	wall_z(-3.6, -3.0, 9.0, 15.0, 6.3, 10.0)
	wall_z(3.0, 3.6, 9.0, 15.0, 6.3, 10.0)
	goal(at(Vector3(12.0, 6.3, 0)))
	# --- design checks
	var land_f := f_x - 0.63 + (6.85 - 0.6) / tan(fa)
	design_check(land_f > 2.7 + 0.8 + 0.1, "D: F must land on float E's wood, east of its well (%.2f)" % land_f)
	design_check(6.85 - (0.0 - f_x) * tan(fa) > 2.3, "D: F must cross the bars above the stone")
	design_check(6.3 + 2.0 < 12.0 - 0.5, "D: no jumping the bars from float W at high")
	R.d_board = at(Vector3(-2.7, 3.3, 1.2))
	R.d_in_d = at(Vector3(-2.7, 3.3, zb))
	R.d_in_f = at(Vector3(f_x - 0.2, 6.3, zb))
	R.d_well_e = at(Vector3(2.7, 0.6, 0))
	R.d_x = at(Vector3(7.0, 6.3, 0))


# ==================================================================== route
func route() -> Array:
	var J := {"jump": true, "at": 0.34}
	return with_shots([
		# A. the ring is red on the water; drain it and it turns gold
		["goto", R.a_walk, 0.15], ["expect_light", "sun"], ["#shot", "a_red"],
		["goto", R.a_pit, 0.15], ["point", R.mA, 2.0], ["wait_state", R.wA, "low", 4.0],
		["goto", R.a_walk, 0.15], ["cast", R.CHAMBER],
		["goto", A0 + Vector3(0, -4, -9.0)], ["goto", A0 + Vector3(0, -4, -13.5)],
		["goto", B0 + Vector3(0, 3.3, 1.8)], ["expect_cp", 0],
		# B. the trap: VI from the dock sends the float up without you
		["goto", R.b_high, 0.12], ["point", R.mHIGH_dock, 2.0], ["goto", R.b_edge, 0.2],
		["wait_state", R.wB, "high", 4.0], ["#shot", "b_gone", {"yaw": 0, "pitch": -30}],
		["goto", R.b_low, 0.12], ["point", R.mLOW_dock, 2.0], ["wait_state", R.wB, "low", 4.0],
		#    down onto the float; on its well your shadow is too close to VI... unless you jump
		["goto", R.b_edge, 0.12], ["hold", {"move": Vector2(0, -1), "t": 0.6}],
		["goto", R.b_well, 0.12], ["expect_mark", R.mHIGH_floor, false], ["#shot", "b_well", {"pitch": -45}],
		["jump_press", R.mHIGH_floor], ["wait_state", R.wB, "high", 4.0],
		["goto", B0 + Vector3(0, 6.3, -12.0)], ["goto", B0 + Vector3(0, 6.3, -17.5)],
		["goto", C0 + Vector3(0, 3.3, -0.2)], ["expect_cp", 1],
		# C. at mid, T holds you: standing reaches P, a jump reaches VI; P is a dead end
		["goto", C0 + Vector3(-3.0, 3.3, -0.2), 0.3], ["goto", C0 + Vector3(-3.0, 3.3, -7.0), 0.15], ["goto", R.c_mid, 0.15], ["expect_light", "beam"],
		["#shot", "c_mid", {"yaw": 30}], ["#shot", "c_jump", {"jump": true, "at": 0.34, "yaw": 60}],
		["jump_press", R.mVI], ["wait_state", R.wC, "high", 4.0],
		["goto", R.c_high, 0.15], ["expect_light", "beam"],
		["cast", R.Q],
		["goto", C0 + Vector3(0, 3.0, -25.5)], ["goto", D0 + Vector3(-3.0, 3.3, 6.0)], ["expect_cp", 2],
		# D. onto float W; into D: W latches, west rises, east drains; at the top F throws you
		#    onto float E; jump on its well: E; ride east's water up to X
		["goto", R.d_board, 0.15], ["goto", R.d_in_d, 0.15], ["expect_light", "beam"],
		["#shot", "d_in_d", {"yaw": 60}],
		["point", R.mW, 2.0], ["wait_state", R.wD, "W", 5.0],
		["goto", R.d_in_f, 0.15], ["expect_light", "beam"], ["#shot", "d_in_f", {"yaw": 70, "pitch": -35}],
		["cast", R.FLOAT_E],
		["goto", R.d_well_e, 0.15], ["expect_light", "sun"],
		["jump_press", R.mE], ["wait_state", R.wD, "E", 5.0],
		["goto", R.d_x, 0.2],
		["goto", goal_node.global_position + Vector3(-2.2, 0, 0), 0.3],
		["expect_goal"],
	])
