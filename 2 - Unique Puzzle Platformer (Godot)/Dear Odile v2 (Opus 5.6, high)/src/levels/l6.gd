extends Level
## The letter. A crossing built from every jump you failed.
const TAIL := ["Dear Odile,", "It was never your knot.", "I took the boat. I put it on Gannet Rock.", "I walked home and I let you think it was your hands.",
	"You have tied everything three times since,\nand I have stood there and watched you do it.", "Once was always enough.", "I'm not writing to be let off.\nI'm writing so that you can stop.",
	"I've found a boat. It's red. It isn't the same.", "I'll row it round on Sunday.\nCome down and tell me what's wrong with it.\nOr don't come to the door. That's fine too.", "Pim"]
const PS := ["", "P.S. I still have your spanner. I'll bring that too.", "P.S. It was a clear night. It was beautiful. I never told anyone that either.", "P.S. There was tea in the flask. I drank it first. It was good tea.",
	"P.S. I was never angry with you. I was frightened of you being kind.", "P.S. I swam back with the rope still round my wrist. Your knot held."]
const LEN := 150.0
var placed := 0
var arcs: Array = []
var said := 0
var lines: Array = []
var flying: Array = []
var mats: Array = []
var shown := 0.0

func build() -> void:
	pal = "dawn"; Look.use(pal); title = "The letter"
	p("a", Vector3.ZERO, Vector2(9, 9)); cp("a", 0, "", 9)
	# the deck: collision only. What you see is ink.
	var n := 50
	for i in n:
		var z := -4.5 - (i + .5) * LEN / n
		var b := p("", Vector3(0, _h(-z - 4.5), z), Vector2(4.2, LEN / n + .3), {"side": true, "h": .5})
		b.rotation.x = atan2(_h((i + 1.0) * LEN / n) - _h(i * LEN / n), LEN / n)
		if b.vis: b.vis.visible = false
	p("end", Vector3(0, _h(LEN) + .1, -4.5 - LEN - 7), Vector2(16, 14), {"nohop": true}); goal("end")
	lines = TAIL.duplicate()
	var ps := []
	for l in range(1, 6):
		if Game.words.has("%d:0" % l) and Game.words.has("%d:1" % l) and Game.words.has("%d:2" % l): ps.append(PS[l])
	lines.append_array(ps)
	if visual: _make()

func _h(s: float) -> float: return sin(clampf(s / LEN, 0, 1) * PI) * 7.0 + s * .03

func _make() -> void:
	for c in [Look.cross_col, Look.cross_col.darkened(.25), Look.ink_col, Look.cross_col.lightened(.15)]:
		var m := StandardMaterial3D.new(); m.albedo_color = c; m.roughness = .5; mats.append(m)
	var src := Game.arcs.duplicate()
	src.shuffle()
	var r := RandomNumberGenerator.new(); r.seed = 11
	# everyone gets a bridge; those who fell a lot get a cathedral
	var total := clampi(src.size() + 70, 110, 420)
	while src.size() < 24:
		var a := []; var v := Vector3(r.randf_range(-6, 6), 14, -9)
		for i in 12:
			var t := i * .12; a.append_array([v.x * t, v.y * t - 20 * t * t, v.z * t])
		src.append(a)
	var planks := 110
	for i in total:
		var a: Array = src[i % src.size()]
		var P := PackedVector3Array()
		for k in 12: P.append(Vector3(a[k * 3], a[k * 3 + 1], a[k * 3 + 2]))
		var ext := P[11] - P[0]; var top := .5
		for q in P: top = maxf(top, q.y)
		var flat := maxf(.8, Vector2(ext.x, ext.z).length())
		var Q := PackedVector3Array(); var S := PackedFloat32Array(); var C := PackedFloat32Array(); var L := 0.0
		var plank := i < planks
		var s: float = (i + .5) * LEN / planks if plank else r.randf() * LEN
		var side := -1.0 if i % 2 else 1.0
		for k in 12:
			var f := k / 11.0
			# keep the true profile of the jump, lay it across (planks) or raise it as a rib
			var up := P[k].y / top
			var w: Vector3
			if plank: w = Vector3(lerpf(-2.5, 2.5, f) * side, -.12 + clampf(up, -1, 1) * .10, sin(f * PI) * .35)
			else: w = Vector3(lerpf(-3.0, 3.0, f) * side * (1.0 + .3 * sin(f * PI)), clampf(up, -1.2, 1.0) * r.randf_range(3.2, 6.5) if up > 0 else up * 2.2, (f - .5) * minf(flat, 5) * .8)
			Q.append(w); S.append(9.0 + 14.0 * f)
			if k > 0: L += Q[k].distance_to(Q[k - 1])
			C.append(L)
		var mi := MeshInstance3D.new(); mi.mesh = InkLine.build_tube(Q, S, C, 5, 1.15 if plank else 1.0); mi.material_override = mats[i % 4]; add_child(mi)
		mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		var home := Vector3(0, _h(s), -4.5 - s)
		var from := home + Vector3(r.randf_range(-30, 30), r.randf_range(-26, -10), r.randf_range(-20, 10))
		mi.position = from; mi.visible = false
		arcs.append({"n": mi, "s": s, "home": home, "from": from, "t": -1.0, "rot": Vector3(r.randf() * 6, r.randf() * 6, r.randf() * 6)})
	arcs.sort_custom(func(x, y): return x.s < y.s)
	for i in lines.size():
		var s := 9.0 + i * (LEN - 14.0) / maxf(1, lines.size() - 1)
		var t := Look.label(lines[i], .016 if i < TAIL.size() else .011, i == 0 or i == 1); add_child(t); t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		t.position = Vector3(0, _h(s) + 5.0, -4.5 - s - 7.0); t.modulate.a = 0; t.outline_modulate.a = 0
		t.set_meta("s", s); lines[i] = t

func _process(dt: float) -> void:
	super(dt)
	if not visual or arcs.is_empty(): return
	var pl: Player = get_children().filter(func(c): return c is Player).front()
	if not pl: return
	var s := -pl.global_position.z - 4.5
	shown = maxf(shown, s + 17.0)
	var rung := false
	for a in arcs:
		if a.t < 0.0:
			if a.s < shown: a.t = 0.0; a.n.visible = true
			else: break
		elif a.t < 1.0:
			a.t = minf(1.0, a.t + dt * 1.5)
			var e: float = 1.0 - pow(1.0 - a.t, 3.0)
			a.n.position = a.from.lerp(a.home, e) + Vector3(0, sin(e * PI) * 6, 0); a.n.rotation = a.rot * (1.0 - e)
			if a.t >= 1.0 and not rung and randf() < .35:
				rung = true; Sfx.play("grab", null, -17, [1.0, 1.125, 1.25, 1.5, 1.667, 2.0][randi() % 6])
	for t in lines:
		var d: float = t.get_meta("s") - s
		var al := smoothstep(12.0, 8.0, d) * smoothstep(-4.5, -1.5, d)
		t.modulate.a = al; t.outline_modulate.a = al

func dress() -> void:
	var e: Vector3 = by_id["end"].base
	Look.put(self, "house", e + Vector3(0, 0, -3.5), PI * 0, 1.5)
	Look.put(self, "bollard", e + Vector3(6.2, 0, 4.5), 0, 1.2); Look.put(self, "bollard", e + Vector3(-6.2, 0, 4.5), 0, 1.2)
	var b := Look.put(self, "perhaps", Vector3(-15, sea_y + .4, e.z + 12), .9, 2.0); Look.anim.append({"k": "sail", "n": b, "c": b.position, "d": Vector3(.5, 0, 1), "s": .3, "ph": 0.0})
	Look.put(self, "lighthouse", Vector3(46, sea_y - 1, e.z - 20), 0, 2.6)
	for i in 6: Look.put(self, "hill%d" % (i % 3), Vector3([-75, 80, -95, 70, -60, 100][i], sea_y - 3, [-20, -50, -110, -140, -210, -230][i]), i * 1.0, 24 + i * 3)
	for i in 6: var g := Look.put(self, "gull", Vector3.ZERO, 0, .9); Look.anim.append({"k": "gull", "n": g, "c": Vector3(0, 18, -40 - i * 18), "r": 14.0 + i * 2, "s": .3 - .1 * (i % 2), "ph": i * 1.2})
