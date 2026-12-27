extends Node3D
## A plain, deliberate player: leap, fall this far, hold, let go at the top, steer at the next thing. No search.
## level=1 hop=24   prints which fall depths work
var lvl: Level; var B: Array = []; var a: Plat; var b: Plat; var h: Dictionary; var T := 0.0; var trace := ""
func _ready() -> void:
	var L := 1; var hop := 0
	for s in OS.get_cmdline_user_args():
		var kv := s.split("=")
		if kv[0] == "level": L = int(kv[1])
		if kv[0] == "hop": hop = int(kv[1])
	lvl = load("res://src/levels/l%d.gd" % L).new(); add_child(lvl); lvl.start(L, false, false)
	h = lvl.hops[hop]; a = lvl.by_id[h.a]; b = lvl.by_id[h.b]; lvl.sea_y = lvl.cps[h.cp].sea
	print("L%d #%d %s -> %s  drop sea %.0f below" % [L, hop, h.a, h.b, a.global_position.y - lvl.sea_y])
	for ang in [0, 90, -90, 180]: for d1 in [4.0, 6.0, 8.0, 10.0]: for d2 in [3.0, 6.0, 9.0, 12.0]:
		var q := Player.new(); q.solo = false; q.visual = false; q.level = lvl; add_child(q)
		q.place(a.global_position + Vector3.UP * .03)
		var to := b.global_position - a.global_position; to.y = 0
		B.append({"q": q, "ang": ang, "d": [d1, d2, d2, d2], "k": 0, "ph": "run", "dir": to.normalized().rotated(Vector3.UP, deg_to_rad(ang)), "top": -1e9, "c": 0, "ok": false, "end": false, "log": ""})
## the lower part of the next carbon copy, while there are still copies to catch
func _copy(s: Dictionary) -> bool:
	return s.k > 0 and s.k <= int(h.hint.get("grab", 0)) and not s.q.lines.is_empty()
func _aim(s: Dictionary) -> Vector3:
	if _copy(s): return s.q.lines[0].pos_at(s.q.lines[0].length * .85, mini(s.k, s.q.lines[0].xfs.size() - 1))
	return lvl.drops[h.via[s.c]].pos if s.c < h.via.size() else b.global_position
func _physics_process(dt: float) -> void:
	lvl.tick(dt); T += dt; var live := 0
	for s in B:
		if s.end: continue
		live += 1
		var q: Player = s.q; var y := q.global_position.y; var to := _aim(s) - q.global_position; to.y = 0
		match s.ph:
			"run":
				q.i_move = s.dir
				if not q.test_move(q.global_transform.translated(s.dir * .35), Vector3.DOWN * .3) and q.grounded: q.i_jump = true; s.ph = "fall"; s.top = -1e9; s.t0 = T
			"fall":
				s.top = maxf(s.top, y)
				if s.k == 0: q.i_move = s.dir if T - s.t0 < .3 else Vector3.ZERO
				else:
					var hv := Vector3(q.vel.x, 0, q.vel.z); q.i_move = ((to * 5.0 - hv * .4) / 9.0).limit_length(1.0)
				var ready_: bool = s.k == 0 or q.ink > 0
				if q.ink < 1: s.low = 1e9
				elif s.get("low", 1e9) > 1e8: s.low = s.top
				if _copy(s):
					if q.near_line and q.near_hit.xi == mini(s.k, q.lines[0].xfs.size() - 1) and q.near_hit.s > q.lines[0].length * .7: q.i_keep = true; s.ph = "ride"; s.log += " COPY(%.0f,%.0f,%.0f)" % [q.global_position.x - a.global_position.x, y - a.global_position.y, q.global_position.z - a.global_position.z]
				elif ready_ and y < s.top - s.d[s.k] and q.vel.y < 0: q.i_jump = false; q.i_keep = true; s.ph = "ride"; s.log += " K%d(%.0f,%.0f,%.0f)" % [s.k, q.global_position.x - a.global_position.x, y - a.global_position.y, q.global_position.z - a.global_position.z]
			"ride":
				if not q.line and q.i_keep and s.get("rt", 0.0) > .05 or (q.line and q.crest_t > .03):
					q.i_move = to.limit_length(1.0); q.i_keep = false; s.ph = "fall"; s.k = mini(s.k + 1, 3); s.rt = 0.0; s.log += " T(%.0f,%.0f,%.0f)" % [q.global_position.x - a.global_position.x, y - a.global_position.y, q.global_position.z - a.global_position.z]; s.top = -1e9
				s.rt = s.get("rt", 0.0) + dt
		q.step(dt)
		if s.c < h.via.size() and q.drops.has(h.via[s.c]): s.c += 1; s.log += " DROP"
		if q.dead or T > 14: s.end = true; s.log += " dead(%.0f,%.0f,%.0f)" % [q.global_position.x - a.global_position.x, q.global_position.y - a.global_position.y, q.global_position.z - a.global_position.z]
		elif q.grounded and s.ph != "run": s.end = true; s.ok = q.ground == b; s.log += " on " + (q.ground.id if q.ground else "?")
	if live == 0:
		var n := 0
		for s in B: if s.ok: n += 1
		print("works: %d of %d" % [n, B.size()])
		var seen := {}
		for s in B:
			var key := "%s%d" % [s.ok, s.ang]
			if seen.get(key, 0) < 2 and (s.ok or s.ang == 0): seen[key] = seen.get(key, 0) + 1; print("  %s ang %4d fall %2.0f/%2.0f:%s" % ["OK  " if s.ok else "miss", s.ang, s.d[0], s.d[1], s.log])
		get_tree().quit()
