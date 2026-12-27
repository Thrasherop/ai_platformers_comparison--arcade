class_name Level
extends Node3D
## Builder + runtime for one draft. Subclasses override build().

signal checkpoint(i: int)
signal finished
signal word_got(i: int)
signal caption(text: String)

const DROP_R := 2.2            ## ink drops are caught at full falling speed: be generous
var idx := 0
var title := ""
var pal := "day"
var t := 0.0
var max_lines := 1
var solo := true
var visual := true

var plats: Array[Plat] = []
var by_id := {}
var movers: Array[Plat] = []
var specials: Array[Plat] = []
var cps: Array = []            ## {plat, yaw, text, pos}
var cur_cp := 0
var drops: Array = []          ## {pos, node}
var words: Array = []          ## {pos, text, node, got}
var winds: Array = []          ## {box, v, acc, on, off, ph, node}
var bars: Array = []           ## {pos, half, spin, ax, period, phase, node, cur, ang}
var carbons: Array = []        ## {box, xf}
var hops: Array = []           ## {a, b, via}
var last_main := ""
var goal_id := ""
var goal_node: Node3D
var sea_y := -14.0
var tide: Callable
var tide_on := false
var tide_y := -1000.0
var done := false
var env: WorldEnvironment
var demo: Demo
var o := Vector3.ZERO          ## builder origin (moves room to room)
var _n := 0

func build() -> void: pass

func start(i: int, vis := true, is_solo := true) -> void:
	idx = i; visual = vis; solo = is_solo
	build()
	if visual:
		Look.setup_env(self)
		dress()

func dress() -> void: pass

# ------------------------------------------------------------- building

## Solid slab. pos = centre of top face, relative to the room origin.
func p(id: String, pos: Vector3, sz: Vector2, opt := {}) -> Plat:
	var b := Plat.new()
	_n += 1
	b.id = id if id != "" else "x%d" % _n
	b.kind = opt.get("kind", "paper")
	b.size = Vector3(sz.x, _depth(o + pos, sz, opt), sz.y)
	b.base = o + pos
	b.position = b.base
	b.sync_to_physics = false
	b.collision_layer = 1; b.collision_mask = 0
	b.power = opt.get("power", 24.0)
	if opt.has("ax") or opt.has("ax2"):
		b.moving = true
		b.ax = opt.get("ax", Vector3.ZERO); b.ax2 = opt.get("ax2", Vector3.ZERO)
		b.period = opt.get("period", 6.0); b.phase = opt.get("phase", 0.0)
		b.position = b.pos_at(0.0)
		b.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
		movers.append(b)
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = b.size
	cs.shape = bx
	cs.position.y = -b.size.y * 0.5
	b.shape = cs
	b.add_child(cs)
	add_child(b)
	if visual:
		b.vis = Look.slab(self, b, opt)
		b.add_child(b.vis)
	plats.append(b)
	by_id[b.id] = b
	if b.kind == "crumble" or b.kind == "spring": specials.append(b)
	if not opt.get("side", false) and id != "":
		if last_main != "" and not opt.get("nohop", false):
			hops.append({"a": opt.get("from", last_main), "b": id, "via": opt.get("via", []), "hint": opt.get("hint", {}), "cp": maxi(0, cps.size() - 1)})
		last_main = id
	return b

## A wall you climb by falling beside it must reach below the fall, or a good long drop ends under it.
const WALL_BELOW := 12.5
func _depth(at: Vector3, sz: Vector2, opt: Dictionary) -> float:
	var h: float = opt.get("h", 1.2)
	if h < 4.0 or last_main == "" or opt.get("side", false) or opt.get("hint", {}).has("grab"): return h
	var from: Plat = by_id[opt.get("from", last_main)]
	if at.y - from.base.y < 4.0: return h
	var deep := maxf(h, at.y - from.base.y + WALL_BELOW)
	for q in plats:      # but never down onto something you stand on
		var rx := (sz.x + q.size.x) * .5 + absf(q.ax.x) + 2.0; var rz := (sz.y + q.size.z) * .5 + absf(q.ax.z) + 2.0
		if absf(q.base.x - at.x) < rx and absf(q.base.z - at.z) < rz and q != from and q.base.y < at.y: deep = minf(deep, at.y - q.base.y - 4.0)
	return maxf(h, deep)

## Plain wall / scenery with collision that is never a hop target.
func wall(pos: Vector3, sz: Vector3, opt := {}) -> Plat:
	opt["side"] = true; opt["h"] = sz.y
	return p("", pos, Vector2(sz.x, sz.z), opt)

## Start a room: later positions are relative to this slab.
func room(id: String) -> void: o = by_id[id].base

## depth = how far below this slab the ink lies. Depth is what you climb with.
func cp(id: String, yaw: float, text: String, depth := 15.0) -> void:
	var b: Plat = by_id[id]
	var c := {"id": id, "yaw": yaw, "text": text, "node": null, "sea": by_id[id].base.y - depth}
	if cps.is_empty(): sea_y = c.sea
	if visual:
		c.node = Look.flag(b, cps.size() == 0)
	cps.append(c)

func drop(pos: Vector3) -> int:
	var d := {"pos": o + pos, "node": null}
	if visual: d.node = Look.drop(self, d.pos)
	drops.append(d)
	return drops.size() - 1

func word(pos: Vector3, text: String, from: String, opt := {}) -> void:
	var w := {"pos": o + pos, "text": text, "node": null, "got": false}
	if visual: w.node = Look.word(self, w.pos, text)
	words.append(w)
	if not visual:
		var m := Plat.new(); m.kind = "marker"; m.id = "word%d" % words.size(); m.position = w.pos; m.collision_layer = 0; add_child(m); by_id[m.id] = m
		hops.append({"a": from, "b": m.id, "via": opt.get("via", []), "hint": opt.get("hint", {}), "cp": maxi(0, cps.size() - 1)})

func note(text: String, pos: Vector3, yaw := 0.0, px := 0.012, strike := false) -> void:
	if visual: Look.note(self, text, o + pos, yaw, px, strike)

## Air that pushes. on/off seconds: 0 = always on.
func gust(c: Vector3, sz: Vector3, v: Vector3, acc := 70.0, on := 0.0, off := 0.0, ph := 0.0) -> void:
	var w := {"box": AABB(o + c - sz * .5, sz), "v": v, "acc": acc, "on": on, "off": off, "ph": ph, "node": null}
	if visual: w.node = Look.gust(self, w)
	winds.append(w)

func gust_on(w: Dictionary) -> bool:
	if w.on <= 0.0: return true
	return fposmod(t + w.ph, w.on + w.off) < w.on

## Editor's red pen. half extents; spin rad/s about Y; or slides along ax.
func bar(pos: Vector3, half: Vector3, opt := {}) -> void:
	var b := {"pos": o + pos, "half": half, "spin": opt.get("spin", 0.0), "roll": opt.get("roll", 0.0), "ax": opt.get("ax", Vector3.ZERO),
		"period": opt.get("period", 4.0), "phase": opt.get("phase", 0.0), "node": null, "xf": Transform3D(Basis.IDENTITY, o + pos)}
	if visual: b.node = Look.bar(self, b)
	bars.append(b)

## Carbon paper: a line begun inside `box` is also drawn, moved by `xf`.
func carbon(c: Vector3, sz: Vector3, shift: Vector3, rot := 0.0) -> void:
	var piv := o + c
	var xf := Transform3D(Basis(Vector3.UP, rot), Vector3.ZERO)
	xf.origin = piv + shift - xf.basis * piv
	var d := {"box": AABB(piv - sz * .5, sz), "xf": xf, "c": piv, "shift": shift, "rot": rot}
	carbons.append(d)
	if visual: Look.carbon(self, d, sz)

func goal(id: String) -> void:
	goal_id = id
	if visual: goal_node = Look.goal(by_id[id])

# ------------------------------------------------------------- queries

func copies(w: Vector3) -> Array:
	var r := []
	for c in carbons:
		if c.box.has_point(w): r.append(c.xf)
	return r

func wind(pl: Player, v: Vector3, dt: float) -> Vector3:
	var c := pl.global_position + Vector3.UP * .5
	for w in winds:
		if w.box.has_point(c) and gust_on(w):
			var tv: Vector3 = w.v
			if absf(tv.y) > 0.1:
				var g := Player.G_UP if v.y > 0.0 else Player.G_DOWN
				if v.y < tv.y: v.y = minf(tv.y, v.y + (w.acc + g) * dt)
				else: v.y += g * dt * 0.8
			var h := Vector3(tv.x, 0, tv.z)
			if h.length() > 0.1:
				var along := v.dot(h.normalized())
				if along < h.length(): v += h.normalized() * minf(w.acc * dt, h.length() - along)
	return v

func sea_at() -> float:
	return maxf(sea_y, tide_y)

func touch(pl: Player) -> void:
	var c := pl.global_position + Vector3.UP * .5
	if pl.global_position.y < sea_at() - 0.2:
		pl.kill(); return
	if pl.ghost: return
	for b in bars:
		var q: Vector3 = b.xf.affine_inverse() * c
		if absf(q.x) < b.half.x + .22 and absf(q.y) < b.half.y + .38 and absf(q.z) < b.half.z + .22:
			pl.kill(); return
	for i in drops.size():
		if not pl.drops.has(i) and c.distance_squared_to(drops[i].pos) < DROP_R * DROP_R and (pl.ink < 1 or pl.endless):
			pl.drops[i] = 2.5
			pl.refill()
			if solo: Sfx.play("drop")
	if not solo: return
	for i in words.size():
		var w: Dictionary = words[i]
		if not w.got and c.distance_squared_to(w.pos) < 1.5 * 1.5:
			w.got = true
			word_got.emit(i)
	if pl.grounded and pl.ground:
		for i in range(cur_cp + 1, cps.size()):
			if cps[i].id == pl.ground.id:
				cur_cp = i
				pl.clear_lines()
				checkpoint.emit(i)
		if not done and pl.ground.id == goal_id and c.distance_to(pl.ground.global_position) < 3.5:
			done = true
			finished.emit()

func spawn_pos(i: int) -> Vector3:
	return by_id[cps[i].id].global_position + Vector3.UP * 0.05

func reset_timed() -> void:
	for s in specials: s.restore()

func tick(dt: float) -> void:
	t += dt
	if solo and not cps.is_empty(): sea_y = move_toward(sea_y, cps[cur_cp].sea, dt * 9.0)
	for m in movers: m.tick(t, dt, solo)
	for s in specials:
		if not s.moving: s.tick(t, dt, solo)
	for b in bars:
		var a: float = b.spin * t + b.phase * TAU
		var bs := Basis(Vector3.UP, a) if b.spin != 0.0 else (Basis(Vector3.BACK, b.roll * t + b.phase * TAU) if b.roll != 0.0 else Basis.IDENTITY)
		b.xf = Transform3D(bs, b.pos + b.ax * sin(TAU * (t / b.period + b.phase)))
		if b.node: b.node.transform = b.xf
	if tide_on and tide.is_valid(): tide_y = tide.call(dt)
	if demo: demo.tick(dt)

func _process(dt: float) -> void:
	if not visual: return
	Look.animate(self, dt)
