extends NoonBase
## BOOK II · V. The Clepsydra. (spec: docs/NOON_PUZZLES.md §4, N5)
## One dark hall in three acts, around the stopped water clock: a barred column of water with a
## float in it, a lid of grate on top, and the dome over the oculus closed.
## New: a held water gauge (the water rises only while your shadow holds the brass), and XII,
## a mark that only the true sun can press.
##   I   light the great mirror H from the sunlit alcove; jump into L0 and cast in onto the float
##   II  H throws your shadow at the west wall at (where you stand, your height). Three strips of
##       brass: stand in the lane of the one you want and the water carries you up it
##   III on the lid: open the dome; put H out with its own shadow; drain the clock with the
##       true sun; and hold the sun on XII, fourteen metres down through the float's well

var R := {}
var _ended := false
const WEST := -10.0


func setup() -> void:
	super()
	kill_y = -6.0
	E.ambient_energy = 0.24
	cam_distance = 6.0


func build() -> void:
	seed(55)
	_hall()
	_column()
	_mirrors()
	_gauge_and_marks()


func tick(dt: float) -> void:
	super.tick(dt)
	if not _ended and R.mXII.latched:
		_ended = true
		Sfx.play("goal", 0.0)
		goal_node.done = true
		_on_goal()


# ==================================================================== the hall
func _hall() -> void:
	org = Vector3.ZERO
	spawn(Vector3(0, 0, 13.0), 0)
	# the ground, with the east and west trenches beside the column and the column itself open
	slab(0.0, 1.0, -10, 10, -10, 10, [Rect2(-10, -2.4, 20, 4.8), Rect2(-8.6, 7.2, 1.6, 1.6)], "slate")
	slab(0.0, 1.0, -2.4, 2.4, -2.4, 2.4, [], "cobble")
	water(Vector3(-6.2, -1.0, 0), Vector2(7.6, 4.8))
	water(Vector3(6.2, -1.0, 0), Vector2(7.6, 4.8))
	block(at(Vector3(-6.2, -2.0, 0)), Vector3(7.6, 1.0, 4.8), "stone")
	block(at(Vector3(6.2, -2.0, 0)), Vector3(7.6, 1.0, 4.8), "stone")
	# walls and roof; the roof is open over the oculus (under the dome), the sun alcove and H's shaft
	wall_x(-10.6, -10.0, -10.6, 10.6, -2.0, 19.0)
	wall_x(10.0, 10.6, -10.6, 10.6, -2.0, 19.0, [Rect2(-2.3, 0.9, 4.6, 16.6)])
	wall_z(-10.6, -10.0, -10.6, 10.6, -2.0, 19.0)
	wall_z(10.0, 10.6, -10.6, 10.6, -2.0, 19.0, [Rect2(-1.2, 0.0, 2.4, 3.0), Rect2(-0.6, 5.0, 1.2, 1.2)])
	slab(19.0, 1.0, -10.6, 10.6, -10.6, 10.6, [Rect2(-2.4, -2.0, 4.8, 4.8), Rect2(-8.6, 7.84, 1.6, 1.6)])
	# the vestibule south of the door
	slab(0.0, 1.0, -2.4, 2.4, 10.6, 15.0, [], "cobble")
	wall_x(-3.0, -2.4, 10.6, 15.0, 0.0, 5.0)
	wall_x(2.4, 3.0, 10.6, 15.0, 0.0, 5.0)
	wall_z(15.0, 15.6, -3.0, 3.0, 0.0, 5.0)
	slab(5.0, 0.5, -3.0, 3.0, 10.6, 15.6)
	# the sun alcove, south-west: a grate over a pit, under a shaft of sun from the roof
	R.SUN_G = grate(at(Vector3(-7.8, 0.0, 8.0)), Vector3(1.6, 0.3, 1.6))
	sun_shaft(Vector3(-7.8, 18.5, 8.2), Vector3(-7.8, 0.0, 7.6), 0.75, 0.08)
	checkpoint(at(Vector3(2.2, 0, 8.4)), 0)
	plaque(at(Vector3(-2.6, 0, 8.2)), "THE CLEPSYDRA\nThe water keeps the hours the sun cannot.", 3.0)
	fill(Vector3(0, 6.0, 6.0), 0.35, 14.0, Color(0.6, 0.7, 0.9))
	fill(Vector3(-7.8, 1.0, 8.0), 0.6, 4.0)


# ==================================================================== the column
func _column() -> void:
	# barred on all four sides; a doorway south at 12.3 (to gallery G12) and one north at 8.3
	# (the Stray Minute's niche); a grate lid on top at 14
	bars(Vector3(-2.4, 0, -2.4), Vector3(-2.4, 0, 2.4), 0.0, 14.0)
	bars(Vector3(2.4, 0, -2.4), Vector3(2.4, 0, 2.4), 0.0, 14.0)
	bars(Vector3(-2.4, 0, 2.4), Vector3(2.4, 0, 2.4), 0.0, 12.3)
	bars(Vector3(-2.4, 0, -2.4), Vector3(-1.2, 0, -2.4), 0.0, 14.0)
	bars(Vector3(1.2, 0, -2.4), Vector3(2.4, 0, -2.4), 0.0, 14.0)
	bars(Vector3(-1.2, 0, -2.4), Vector3(1.2, 0, -2.4), 0.0, 8.45)
	bars(Vector3(-1.2, 0, -2.4), Vector3(1.2, 0, -2.4), 10.4, 14.0)
	R.LID = grate(at(Vector3(0, 14.0, 0)), Vector3(4.8, 0.2, 4.8))
	# the clock's water: rises only while a gauge is held; the drain empties it
	R.W = mech("")
	R.W.continuous = true
	R.W.level_max = 12.2
	R.W.rate = 1.0
	R.W.drain_rate = 1.5
	mech_water(R.W, Vector3(0, -0.2, 0), Vector2(4.8, 4.8), 14.0)
	R.FLOAT = float_(R.W, 0, -0.2, Vector3(0, 0, 0), 0.6)
	# gallery G12 (south, 12.3) with a ramp up onto the lid; the north niche at 8.3
	R.G12 = block(at(Vector3(0, 12.3, 4.2)), Vector3(4.8, 0.6, 3.6), "slate")          # z 2.4..6
	wall_x(-3.0, -2.4, 2.4, 6.6, 11.7, 16.0)
	wall_x(2.4, 3.0, 2.4, 6.6, 11.7, 16.0)
	wall_z(6.0, 6.6, -3.0, 3.0, 11.7, 16.0)
	ramp(at(Vector3(-1.2, 12.3, 5.4)), at(Vector3(-1.2, 14.0, 2.5)), 2.2, "stone")
	checkpoint(at(Vector3(1.4, 12.3, 4.6)), 180)
	# (the gauge stops the water 0.15 above its mark - the brass lets go 0.15 s late - so the
	# niche sits at deck height: 8 + 0.15 + 0.3)
	block(at(Vector3(0, 8.45, -3.4)), Vector3(2.4, 0.6, 2.0), "slate")                  # z -2.4..-4.4
	wall_x(-1.8, -1.2, -4.4, -2.4, 7.7, 11.0)
	wall_x(1.2, 1.8, -4.4, -2.4, 7.7, 11.0)
	wall_z(-5.0, -4.4, -1.8, 1.8, 7.7, 11.0)
	slab(11.0, 0.5, -1.8, 1.8, -5.0, -2.4)
	minute(at(Vector3(0, 9.3, -3.6)))
	fill(Vector3(0, 9.3, -3.6), 0.4, 3.0)
	# the dome over the oculus
	R.DOME = mech("O", {"closed": Vector3.ZERO, "open": Vector3(5.4, 0, 0)}, "closed", 1.6)
	mech_block(R.DOME, Vector3(0, 19.4, 0.4), Vector3(5.2, 0.4, 5.2), "slate", Vector3.DOWN)
	sun_shaft(Vector3(0, 18.5, 0.3), Vector3(0, 14.0, 0.15), 2.1, 0.0)


# ==================================================================== the two mirrors
func _mirrors() -> void:
	# H: the great sheet in the east wall, borrowed from the sun behind shutter S_H
	block(at(Vector3(11.2, 0.0, 0)), Vector3(1.2, 1.0, 5.2), "stone")
	wall_x(11.8, 12.4, -3.2, 3.2, -1.0, 19.5)
	wall_z(-3.2, -2.6, 10.6, 12.4, -1.0, 19.5)
	wall_z(2.6, 3.2, 10.6, 12.4, -1.0, 19.5)
	R.S_H = mech("S", {"closed": Vector3.ZERO, "open": Vector3(0, 0, 5.6)}, "closed", 0.8)
	mech_block(R.S_H, Vector3(11.2, 19.8, 0), Vector3(1.4, 0.3, 5.6), "slate", Vector3.UP)
	R.H = sun_mirror_beam(Vector3(9.95, 9.2, 0), Vector3.LEFT, 20.0, 8.3, Vector3(1.25, 8.0, -2.0), Vector2(2.3, 8.3))
	mirror(Vector3(11.2, 9.2, 0), Vector3.LEFT, Vector2(4.4, 16.0), 0.0, R.H)
	cam_block(Vector3(10.3, 9.2, 0), Vector3(0.6, 16.6, 4.6))
	# L0: a thin beam from over the door, down through the south bars onto the drained float.
	# It stops at the bars, so it never holds anyone inside the column.
	var land_c := 1.55
	var th := atan(1.7 / (4.4 - land_c))
	var l_dir := Vector3(0, -sin(th), -cos(th))
	var ya := func(z: float) -> float: return 2.3 + (z - 4.4) * tan(th)
	var oz := 9.95
	R.L0 = mirror_beam(Vector3(0, ya.call(oz), oz), l_dir, (oz - 2.5) / cos(th), 0.3)
	mirror(Vector3(0, ya.call(oz), 10.3), l_dir, Vector2(0.8, 0.8), 19.0)
	design_check(land_c - 0.3 / sin(th) > 0.8 + 0.1 and land_c + 0.3 / sin(th) < 2.3 - 0.1, "I: L0's whole band must land on wood")
	R.spot_L0 = at(Vector3(0, 0, 4.2))


# ==================================================================== marks
func _gauge_and_marks() -> void:
	var wall := Vector3.RIGHT
	R.mSun = mark(Vector3(-7.8, -1.5, 8.0 + shadow_land(Vector3.ZERO, -1.5).z), Vector3.UP, Vector2(1.2, 1.2),
		[[R.S_H, "open"]], {"glyph": "S", "radio": "sh"})
	block(at(Vector3(-7.8, -1.5, 8.0)), Vector3(1.6, 1.0, 1.6), "cobble")
	# the gauge: three held strips; on the float your shadow sits at W + 0.85
	var hold := [[R.W, "rise"]]
	R.gA = mark(Vector3(WEST, 2.925, -1.5), wall, Vector2(0.6, 3.85), hold, {"mode": "held", "glyph": "~"})
	R.gB = mark(Vector3(WEST, 6.725, 0.0), wall, Vector2(0.6, 4.25), hold, {"mode": "held", "glyph": "~"})
	R.gC = mark(Vector3(WEST, 10.725, 1.5), wall, Vector2(0.6, 4.25), hold, {"mode": "held", "glyph": "~"})
	R.mDome = mark(Vector3(WEST, 14.6, 0.0), wall, Vector2(0.8, 0.6), [[R.DOME, "open"]], {"glyph": "O"})
	R.mShut = mark(Vector3(WEST, 16.4, 1.5), wall, Vector2(0.6, 0.8), [[R.S_H, "closed"]], {"glyph": "S", "radio": "sh"})
	R.mDrain = mark(Vector3(1.5, 0.0, -1.5), Vector3.UP, Vector2(1.0, 1.0), [[R.W, "drain"]], {"glyph": "V", "parent": R.FLOAT})
	var p12 := shadow_land(Vector3(0, 14.0, 0), 0.0)
	R.mXII = mark(Vector3(0, 0.0, p12.z), Vector3.UP, Vector2(1.2, 1.2), [], {"glyph": "XII", "sun_only": true})
	R.mXII.fill_time = 1.0
	goal(Vector3(0, -40, 0))       # reached through XII (see tick), not by walking
	# --- design checks: the gauge stops the water at 4, 8 and 12, and the strips overlap
	for pair in [[R.gA, 4.0], [R.gB, 8.0], [R.gC, 12.0]]:
		var top: float = (pair[0] as Mark).position.y + (pair[0] as Mark).size.y * 0.5
		design_check(absf(top - (pair[1] + 0.85)) < 0.01, "II: a gauge strip's top must stop the water at %.0f" % pair[1])
	design_check(4.85 > 4.6 and 8.85 > 8.6, "II: each strip must start below where the last one stops")
	R.lane = [-1.5, 0.0, 1.5]


# ==================================================================== route
func route() -> Array:
	var deck := func(z: float, lvl: float) -> Vector3: return Vector3(-1.5, lvl - 0.2 + 0.3, z)
	return with_shots([
		# I. the trap first: cast in before H is lit and the column is dark, barred all round
		["goto", Vector3(0, 0, 8.0)], ["expect_light", "none"],
		["goto", R.spot_L0, 0.12], ["jump_cast", R.FLOAT, {"hold": 0.5}],
		["expect_light", "none"], ["respawn"], ["goto", Vector3(1.0, 0, 6.8)],
		#    in the dark hall, only the alcove has sun: light H; then jump into L0 and cast in
		["goto", Vector3(-7.8, 0, 8.0), 0.12], ["point", R.mSun, 2.0],
		["wait_state", R.S_H, "open", 3.0], ["wait", 1.0], ["#shot", "i_h_on", {"yaw": -60, "pitch": -12}],
		["goto", R.spot_L0, 0.12], ["expect_light", "none"],
		["#shot", "i_l0", {"jump": true, "at": 0.34, "yaw": 30}],
		["jump_cast", R.FLOAT, {"hold": 0.5, "verify": R.FLOAT}],
		["expect_light", "beam"],
		# II. lane A carries the water to 4, lane B to 8 (the minute's niche), lane C to 12
		["goto", deck.call(-1.5, 0.0), 0.12], ["expect_mark", R.gA, true], ["#shot", "ii_a", {"yaw": -90, "pitch": -10}],
		["wait_state", R.W, 4.2, 10.0],
		["goto", deck.call(0.0, 4.2), 0.12], ["wait_state", R.W, 8.2, 10.0],
		["goto", Vector3(0, 8.45, -3.6), 0.3], ["expect_minute"], ["goto", deck.call(0.0, 8.2), 0.2],
		["goto", deck.call(1.5, 8.2), 0.12], ["wait_state", R.W, 12.2, 10.0],
		["goto", Vector3(0.9, 12.3, 3.3), 0.2], ["expect_cp", 1],
		# III. the order trap: Shut before Dome puts out the only light. R restores the gallery's
		#      moment (H lit, dome shut, the water at 12)
		["goto", Vector3(-1.2, 12.3, 5.2), 0.2], ["goto", Vector3(-1.2, 14.0, 1.8), 0.2],
		["goto", Vector3(0, 14.0, 1.5), 0.12], ["jump_press", R.mShut], ["wait", 1.0], ["expect_light", "none"],
		["respawn"], ["expect_state", R.S_H, "open"], ["expect_state", R.DOME, "closed"],
		["wait", 0.6],
		#      the lid: Dome, then Shut by a jump; the true sun presses Drain, then XII
		["goto", Vector3(-1.2, 12.3, 5.2), 0.2], ["goto", Vector3(-1.2, 14.0, 1.8), 0.2],
		["goto", Vector3(0, 14.0, 0.0), 0.12], ["expect_light", "beam"],
		["point", R.mDome, 2.0], ["wait_state", R.DOME, "open", 3.0],
		["goto", Vector3(0, 14.0, 1.5), 0.12], ["#shot", "iii_shut", {"jump": true, "at": 0.34, "yaw": -90, "pitch": -5}],
		["jump_press", R.mShut], ["wait", 1.0], ["expect_light", "sun"],
		["goto", Vector3(1.5, 14.0, -1.45), 0.1], ["point", R.mDrain, 2.0],
		["wait_state", R.W, "low", 12.0],
		["goto", Vector3(0, 14.0, 0.0), 0.1], ["#shot", "iii_xii", {"pitch": -60}],
		["point", R.mXII, 3.0],
		["expect_goal"],
	])
