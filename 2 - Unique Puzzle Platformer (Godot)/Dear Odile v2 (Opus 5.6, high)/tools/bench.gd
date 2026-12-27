extends Node
## Peak height above the page you left, by how far you fell and where on the ride you let go.
## tools/bench.sh   Letting go at the top must always win, and a longer fall must never pay less.
const FALLS := [2.0, 3.0, 5.0, 7.0, 9.0, 12.0, 15.0]
const AT := [0.0, .25, .5, .75, .9, 1.0, 1.1]
var lvl: Level
var B: Array = []
func _ready() -> void:
	lvl = load("res://src/levels/l0.gd").new(); add_child(lvl); lvl.start(0, false, false); lvl.sea_y = -200
	for f in FALLS: for r in AT:
		var q := Player.new(); q.level = lvl; q.solo = false; q.visual = false; lvl.add_child(q)
		q.place(Vector3(0, .05, 0)); B.append({"q": q, "fall": f, "at": r, "ph": 0, "top": 0.0, "y0": 0.0, "prev": 0.0, "peak": -99.0, "past": 0, "crest": -99.0})
func _physics_process(dt: float) -> void:
	lvl.tick(dt)
	for b in B:
		var q: Player = b.q
		if b.ph < 9: q.step(dt)
		var y := q.global_position.y
		match b.ph:
			0:
				q.i_move = Vector3.RIGHT
				if q.global_position.x > 2.4: q.i_jump = true; b.ph = 1
			1:
				if q.global_position.x > 5: q.i_move = Vector3.ZERO
				b.top = maxf(b.top, y)
				if y < b.top - b.fall: q.i_jump = false; q.i_keep = true; b.ph = 2; b.y0 = y
			2:
				if q.line and q.ride_t > .02:
					if y < b.prev: b.past += 1
					b.crest = maxf(b.crest, y)
					var k: float = (y - b.y0) / (b.top - b.y0)
					if (b.at <= .9 and k >= b.at) or (b.at == 1.0 and k > .98) or (b.at > 1.0 and b.past > 8): q.i_jump = true; b.ph = 3
				elif not q.line and q.ride_t > .02: b.ph = 3
			3:
				b.peak = maxf(b.peak, y)
				if y < -10 or q.grounded: b.ph = 9
		b.prev = y
	if B.all(func(b): return b.ph == 9):
		var out := "highest point reached above the page you left (m)\n fell | let go:  at once   25%%    50%%    75%%    90%%  the top  just past" % []
		for f in FALLS.size():
			out += "\n%4.0f m |        " % FALLS[f]
			for r in AT.size(): out += "%7.1f" % B[f * AT.size() + r].peak
		print(out); get_tree().quit()
