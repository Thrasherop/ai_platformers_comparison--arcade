extends Node3D
## Headless swarm. Every hop of every level is attacked by human-shaped random
## attempts (cross-entropy search), then the best plan is re-run with human noise.
## godot --headless --fixed-fps 120 res://swarm.tscn -- level=1 [hop=3] [n=160]

const REACT := 0.045
var lvl: Level
var N := 160
var only := -1
var bots: Array[Player] = []
var plans: Array = []
var st: Array = []
var hop := 0
var gen := 0
var mode := "search"
var elites: Array = []
var time := 0.0
var a: Plat
var b: Plat
var best = null
var report: Array = []
var L := 1
var shard := 0
var shards := 1
var rng := RandomNumberGenerator.new()
var out := {}
const TMAX := 7.0
var at_top := false          ## top=1: only ever let go at the top of a climb, 0 to 0.1 s late, the way it feels right

func _ready() -> void:
	for s in OS.get_cmdline_user_args():
		var kv := s.split("=")
		if kv[0] == "level": L = int(kv[1])
		if kv[0] == "hop": only = int(kv[1])
		if kv[0] == "top": at_top = kv[1] == "1"
		if kv[0] == "n": N = int(kv[1])
		if kv[0] == "shard": shard = int(kv[1])
		if kv[0] == "shards": shards = int(kv[1])
	rng.seed = 7
	Engine.max_physics_steps_per_frame = 1000
	lvl = load("res://src/levels/l%d.gd" % L).new()
	add_child(lvl)
	lvl.start(L, false, false)
	for i in N:
		var q := Player.new()
		q.solo = false; q.visual = false; q.level = lvl
		add_child(q)
		bots.append(q)
	hop = only if only >= 0 else shard
	_begin_hop()

func _begin_hop() -> void:
	if hop >= lvl.hops.size():
		_finish(); set_physics_process(false); return
	a = lvl.by_id[lvl.hops[hop].a]; b = lvl.by_id[lvl.hops[hop].b]
	lvl.sea_y = lvl.cps[lvl.hops[hop].cp].sea
	gen = 0; mode = "search"; elites = []; best = null
	_spawn()

func _rand_plan() -> Dictionary:
	var h: Dictionary = lvl.hops[hop]
	var c := []
	for i in 1 + h.via.size() + int(h.hint.get("grab", 0)):
		c.append({
			"ang": rng.randfn(0.0, 0.5) if rng.randf() < 0.5 else rng.randf_range(-PI, PI),
			"mag": 1.0 if rng.randf() < .75 else 0.0,
			"keep": rng.randf_range(0.15, 1.5) if rng.randf() < (0.7 if i == 0 else .85) else 9.0,
			"ride": rng.randf_range(0.1, 0.9), "jo": rng.randf() < 0.9, "re": rng.randf_range(.04, .6) if rng.randf() < .5 else rng.randf_range(.6, 1.5),
			"home": rng.randf_range(0.0, 0.25)})
	return {"sx": rng.randf_range(-.42, .42), "sz": rng.randf_range(-.42, .42), "wait": rng.randf_range(0.0, 1.0),
		"run": rng.randf_range(0.0, 0.7), "jump": rng.randf() < 0.85, "hold": rng.randf_range(0.05, 0.5), "cyc": c}

func _mut(pl: Dictionary, k: float) -> Dictionary:
	var q := pl.duplicate(true)
	q.sx = clampf(q.sx + rng.randfn(0, .15 * k), -.45, .45); q.sz = clampf(q.sz + rng.randfn(0, .15 * k), -.45, .45)
	q.wait = fposmod(q.wait + rng.randfn(0, .08 * k), 1.0)
	q.run = maxf(0.0, q.run + rng.randfn(0, .1 * k)); q.hold = maxf(.04, q.hold + rng.randfn(0, .08 * k))
	for c in q.cyc:
		c.ang += rng.randfn(0, .3 * k)
		if c.keep < 8.0: c.keep = maxf(.12, c.keep + rng.randfn(0, .15 * k))
		c.ride = maxf(.05, c.ride + rng.randfn(0, .1 * k))
		c.home = maxf(0.0, c.home + rng.randfn(0, .05 * k)); c.re = maxf(.03, c.re + rng.randfn(0, .08 * k))
	return q

func _noise(pl: Dictionary) -> Dictionary:
	var q := pl.duplicate(true)
	q.sx += rng.randfn(0, .05); q.sz += rng.randfn(0, .05)
	q.run += rng.randfn(0, REACT); q.hold += rng.randfn(0, REACT)
	q.wait += rng.randfn(0, 0.02)
	for c in q.cyc:
		c.ang += rng.randfn(0, .14)
		if c.keep < 8.0: c.keep += rng.randfn(0, REACT)
		c.ride = maxf(0.03, c.ride + rng.randfn(0, REACT)); c.home += rng.randfn(0, .02); c.re = maxf(.03, c.re + rng.randfn(0, REACT))
	return q

func _spawn() -> void:
	time = 0.0; lvl.t = 0.0; lvl.tick(1.0 / 120.0)
	plans.clear(); st.clear()
	for i in N:
		var pl: Dictionary
		if mode == "noise": pl = _noise(best)
		elif gen == 0 or elites.is_empty() or i < N / 4: pl = _rand_plan()
		else: pl = _mut(elites[rng.randi() % elites.size()], 1.0 if gen < 4 else 0.5)
		plans.append(pl)
		var q := bots[i]
		for l in q.lines: l.queue_free()
		q.lines.clear()
		var inset := Vector2(maxf(0.0, a.size.x - .8), maxf(0.0, a.size.z - .8))
		q.place(a.global_position + Vector3(clampf(pl.sx, -.5, .5) * inset.x, 0.03, clampf(pl.sz, -.5, .5) * inset.y))
		q.i_move = Vector3.ZERO; q.i_jump = false; q.i_keep = false
		q.ink = 1
		if lvl.hops[hop].hint.has("ink"): q.ink = 0
		st.append({"ph": "wait", "t": 0.0, "c": 0, "g": 0, "score": 1e9, "ok": false, "end": false, "rel": q.global_position - a.global_position, "T": 0.0})

func _aim(i: int, k: int) -> Vector3:
	var h: Dictionary = lvl.hops[hop]
	if k < h.via.size(): return lvl.drops[h.via[k]].pos
	return b.global_position

func _drive(i: int, dt: float) -> void:
	var s: Dictionary = st[i]; var q := bots[i]; var pl: Dictionary = plans[i]
	if s.end: return
	s.t += dt; s.T += dt
	var c: Dictionary = pl.cyc[mini(s.c, pl.cyc.size() - 1)]
	var to := _aim(i, s.c) - q.global_position
	var flat := Vector3(to.x, 0, to.z)
	var dir0: Vector3 = flat.normalized().rotated(Vector3.UP, c.ang)
	var w := 0.0
	var pw := a.period if a.moving else (b.period if b.moving else 3.0)
	match s.ph:
		"wait":
			q.i_move = Vector3.ZERO
			if s.t >= pl.wait * pw: s.ph = "run"; s.t = 0.0
		"run":
			q.i_move = dir0
			if not q.grounded and s.t > .03: s.ph = "air"; s.t = 0.0
			elif s.t >= pl.run and pl.jump:
				q.i_jump = true; s.ph = "air"; s.t = 0.0
		"air":
			q.i_jump = s.t < pl.hold and q.i_jump
			if c.keep > 8.0:
				_home(q, flat, to.y)
			else:
				q.i_move = dir0 * c.mag
				if s.t >= c.keep:
					q.i_keep = true; s.ph = "ride"; s.t = 0.0
		"ride":
			if not q.line:
				s.ph = "post"; s.t = 0.0
			elif (s.t >= c.ride if not at_top or q.top_s < 0.0 else q.crest_t > fposmod(c.ride * 7.3, 1.0) * .1):
				# lean where you want to go, or nowhere, as you leave
				if c.home < .12: _home(q, flat, to.y)
				else: q.i_move = Vector3.ZERO
				if c.jo: q.i_jump = true
				else: q.i_keep = false
				s.ph = "post"; s.t = 0.0
		"post":
			if s.t > 0.03: q.i_keep = false
			if s.t > 0.2: q.i_jump = false
			if s.t < c.home: q.i_move = Vector3.ZERO
			else: _home(q, flat, to.y)
			if s.g < int(lvl.hops[hop].hint.get("grab", 0)) and s.t > c.re and not q.i_jump or (s.g < int(lvl.hops[hop].hint.get("grab", 0)) and s.t > maxf(c.re, .06)):
				q.i_jump = false; q.i_keep = true
				if q.line:
					s.g += 1; s.c += 1; s.ph = "ride"; s.t = 0.0
	# collected the drop we were heading for
	var h: Dictionary = lvl.hops[hop]
	if s.c < h.via.size() and q.drops.has(h.via[s.c]):
		s.c += 1; s.ph = "air"; s.t = 0.0
		q.i_keep = false
	elif s.c < h.via.size() and q.ink > 0 and (h.via[s.c] >= 0) and (q.global_position + Vector3.UP * .5).distance_to(lvl.drops[h.via[s.c]].pos) < Level.DROP_R:
		s.c += 1; s.ph = "air"; s.t = 0.0
		q.i_keep = false

func _home(q: Player, flat: Vector3, _dy: float) -> void:
	var hv := Vector3(q.vel.x, 0, q.vel.z) - b.vel
	var want := flat * 4.0
	if want.length() > 9.0: want = want.normalized() * 9.0
	if hv.length() > 9.5 and hv.normalized().dot(flat.normalized()) > .8 and flat.length() > 6.0: q.i_move = flat.normalized()
	else: q.i_move = (want - hv * .35).limit_length(9.0) / 9.0 if flat.length() > 0.5 else Vector3.ZERO

func _physics_process(dt: float) -> void:
	lvl.tick(dt)
	time += dt
	var alive := 0
	for i in N:
		var s: Dictionary = st[i]
		if s.end: continue
		var q := bots[i]
		_drive(i, dt)
		q.step(dt)
		var tgt := _aim(i, s.c)
		var d: float = q.global_position.distance_to(tgt) + 60.0 * maxi(0, lvl.hops[hop].via.size() - s.c)
		if q.vel.y < 0.0 or s.c < lvl.hops[hop].via.size(): s.score = minf(s.score, d + maxf(0.0, tgt.y - q.global_position.y) * 1.5)
		if b.kind == "marker" and d < 1.5: s.ok = true; s.end = true; s.score = -100.0 + s.T
		if q.dead: s.end = true
		elif q.grounded and s.ph != "wait" and s.ph != "run":
			if q.ground == b: s.ok = true; s.score = -100.0 + s.T
			if q.ground: s.end = true
			if q.ground and q.ground.kind == "spring" and q.ground != b: s.end = false
		if q.ground == b and s.ph != "wait" and not q.grounded and b.kind == "spring": s.ok = true; s.end = true; s.score = -100.0
		if not s.end: alive += 1
	if alive == 0 or time > TMAX + (a.period if a.moving else (b.period if b.moving else 3.0)): _round()

func _round() -> void:
	var okc := 0
	var idx := range(N)
	for s in st: if s.ok: okc += 1
	if mode == "noise":
		out["fair"] = float(okc) / N
		_log(); return
	idx.sort_custom(func(x, y): return st[x].score < st[y].score)
	var ne: Array = []
	for k in 16: ne.append(plans[idx[k]])
	elites = ne
	if gen == 0: out = {"raw": float(okc) / N, "gen": 0, "fair": 0.0, "miss": st[idx[0]].score}
	out.miss = st[idx[0]].score; out.gen = gen
	gen += 1
	if okc >= 16 or (gen >= 10 and okc > 0):
		# most robust = the one whose neighbours also succeed: use elites' median
		best = _robust(idx, okc); mode = "noise"; _spawn()
	elif gen >= 14: _log()
	else: _spawn()

func _robust(idx: Array, okc: int) -> Dictionary:
	# medoid of successes on the key timing axes
	var bestk := 0; var bd := 1e9
	var m := mini(okc, 40)
	for x in m:
		var s := 0.0
		var px: Dictionary = plans[idx[x]]
		var ds := []
		for y in m:
			var py: Dictionary = plans[idx[y]]
			var d: float = absf(px.hold - py.hold) + absf(px.run - py.run)
			for c in px.cyc.size(): d += absf(px.cyc[c].keep - py.cyc[c].keep) * 2.0 + absf(px.cyc[c].ride - py.cyc[c].ride) * 2.0 + absf(px.cyc[c].ang - py.cyc[c].ang)
			ds.append(d)
		ds.sort()
		for y in mini(8, m): s += ds[y]
		if s < bd: bd = s; bestk = x
	return plans[idx[bestk]]

func _log() -> void:
	var h: Dictionary = lvl.hops[hop]
	var how := ""
	if best:
		for c in best.cyc: how += " [keep %.2f ride %.2f%s ang %.0f]" % [c.keep, c.ride, " J" if c.jo else "", rad_to_deg(c.ang)] if c.keep < 8 else " [no keep]"
	var line := "L%d #%02d %-6s -> %-6s %s raw=%.2f gen=%d fair=%.2f%s" % [L, hop, h.a, h.b, "OK  " if best else "FAIL", out.raw, out.gen, out.fair, how if best else " miss=%.1f" % out.miss]
	print(line)
	report.append(line)
	if only >= 0: _finish(); return
	hop += shards
	_begin_hop()

func _finish() -> void:
	print("DONE L%d" % L)
	get_tree().quit()
