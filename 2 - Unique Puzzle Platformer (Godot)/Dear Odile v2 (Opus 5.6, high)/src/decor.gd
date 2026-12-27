class_name Decor
## Scenery. No collision; always kept clear of the route.

static func along(l: Level, hills: Array, props: Array, sd: int) -> void:
	var r := RandomNumberGenerator.new(); r.seed = sd
	var seen := []
	var low := 1e9
	for c in l.cps: low = minf(low, c.sea)
	for i in l.cps.size():
		var b: Plat = l.by_id[l.cps[i].id]
		var y: float = l.cps[i].sea
		for k in 5:
			var a := r.randf() * TAU; var d := r.randf_range(60, 150); var q := b.base + Vector3(cos(a) * d, 0, sin(a) * d); q.y = y - 3.0
			if _clear(l, q, 42):
				var sc := r.randf_range(18, 38)
				var m := Look.put(l, hills[r.randi() % hills.size()], Vector3(q.x, low - 3.0, q.z), r.randf() * TAU, sc)
				m.scale.y = sc + (y - low)
		for k in 7:
			var a := r.randf() * TAU; var d := r.randf_range(22, 52); var q := b.base + Vector3(cos(a) * d, 0, sin(a) * d); q.y = y
			if not _clear(l, q, 14): continue
			if y - low > 8.0 and r.randf() < .62: continue
			var ok := true
			for s in seen: if s.distance_to(q) < 9: ok = false
			if not ok: continue
			seen.append(q)
			_islet(l, props[r.randi() % props.size()], q, r, low)

static func _clear(l: Level, q: Vector3, m: float) -> bool:
	for b in l.plats:
		if Vector2(b.base.x - q.x, b.base.z - q.z).length() < m + maxf(b.size.x, b.size.z) * .5: return false
	for c in l.cps:
		pass
	return true

## A stack of paper standing in the ink, with something on it.
static func _islet(l: Level, n: String, q: Vector3, r: RandomNumberGenerator, low: float) -> void:
	var h := r.randf_range(4, 15); var w := r.randf_range(4, 8)
	if n == "pen" or n == "pencil":
		if q.y - low > 1.0: n = "stack"
		else:
			_stick(l, n, q, r); return
	if n == "rock" and q.y - low > 1.0: n = "stack"
	if false:
		var m := Look.put(l, n, q + Vector3(0, -2, 0), r.randf() * TAU, r.randf_range(1.6, 3.0)); m.rotation.x = r.randf_range(-.3, .3); m.rotation.z = r.randf_range(-.3, .3)
		return
	if n == "rock":
		Look.put(l, "crumple", q, r.randf() * TAU, r.randf_range(2, 6)).scale.y *= r.randf_range(1.2, 2.4)
		return
	var tot := 0.0
	var k := 1 + r.randi() % 3
	if q.y - low > 1.0:
		var d := q.y - low
		var mi := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(w * 1.12, d, w * 1.12); mi.mesh = b
		mi.material_override = Look.paper_mat(Look.c("hill"), 0, b.size * .5); l.add_child(mi); mi.position = q - Vector3(0, d * .5 + 1.0, 0)
	for i in k:
		var mi := MeshInstance3D.new(); var b := BoxMesh.new(); var hh := h / k; b.size = Vector3(w * (1.0 - i * .16), hh, w * (1.0 - i * .16)); mi.mesh = b
		mi.material_override = Look.paper_mat(Look.c("hill"), int(Look.P.style), b.size * .5); l.add_child(mi); mi.position = q + Vector3(0, tot + hh * .5 - 1.0, 0); mi.rotation.y = r.randf_range(-.5, .5); tot += hh
	if n == "stack": return
	var sc: float = {"inkwell": 1.0, "envelope": 1.3, "tree": 1.4, "house": 1.1, "lighthouse": 1.0, "bollard": 1.6, "lamp": 1.5, "stamp": 1.0}.get(n, 1.0)
	var m := Look.put(l, n, q + Vector3(0, tot - 1.0 + (0.5 if n == "stamp" else 0.0), 0), r.randf() * TAU, sc)
	if n == "lamp" and Look.ink_emit > 0:
		var li := OmniLight3D.new(); li.light_color = Color("ffc873"); li.light_energy = 3.0; li.omni_range = 13; m.add_child(li); li.position.y = 2.5
		for x in m.find_children("*", "MeshInstance3D", true, false):
			var sm := StandardMaterial3D.new(); sm.albedo_color = Color("ffd98a"); sm.emission_enabled = true; sm.emission = Color("ffc060"); sm.emission_energy_multiplier = 2.2
			for i in x.mesh.get_surface_count():
				if x.mesh.surface_get_material(i).resource_name == "white": x.set_surface_override_material(i, sm)

static func _stick(l: Level, n: String, q: Vector3, r: RandomNumberGenerator) -> void:
	var m := Look.put(l, n, q + Vector3(0, -2, 0), r.randf() * TAU, r.randf_range(1.6, 3.0)); m.rotation.x = r.randf_range(-.3, .3); m.rotation.z = r.randf_range(-.3, .3)

static func boats(l: Level, n: int) -> void:
	var r := RandomNumberGenerator.new(); r.seed = 5
	for i in n:
		var c: Dictionary = l.cps[i % l.cps.size()]; var b: Plat = l.by_id[c.id]; var a := r.randf() * TAU
		var q := Vector3(b.base.x + cos(a) * 34, c.sea + .3, b.base.z + sin(a) * 34)
		if not _clear(l, q, 14): continue
		var m := Look.put(l, "paperboat", q, a, 2.6); Look.anim.append({"k": "sail", "n": m, "c": q, "d": Vector3(-sin(a), 0, cos(a)) * 9, "s": .2, "ph": r.randf() * TAU})
	for i in 7: var g := Look.put(l, "gull", Vector3.ZERO, 0, .8); Look.anim.append({"k": "gull", "n": g, "c": l.by_id[l.cps[i % l.cps.size()].id].base + Vector3(0, 13, -10), "r": 11.0 + i * 3, "s": .4 - .15 * (i % 2), "ph": i * 1.7})

static func numbers(l: Level, t: Array) -> void:
	for i in t.size():
		var b: Plat = l.by_id[l.cps[i % l.cps.size()].id]; var x := Look.label(t[i], .11, true); l.add_child(x)
		var yaw: float = l.cps[i % l.cps.size()].yaw; var f := Vector3(0, 0, -1).rotated(Vector3.UP, yaw)
		x.position = b.base + f * 62 + f.cross(Vector3.UP) * (24 if i % 2 else -24) + Vector3(0, 17, 0); x.rotation.y = yaw; x.modulate = Color(Look.c("ink"), .32)

static func rain(l: Level) -> void:
	var g := GPUParticles3D.new(); g.amount = 1500; g.lifetime = .9; g.local_coords = false; g.visibility_aabb = AABB(Vector3(-40, -40, -40), Vector3(80, 80, 80)); g.name = "Rain"
	var m := ParticleProcessMaterial.new(); m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = Vector3(24, 1, 24); m.direction = Vector3(.15, -1, 0); m.spread = 1; m.initial_velocity_min = 30; m.initial_velocity_max = 38; m.gravity = Vector3.ZERO
	g.process_material = m
	var b := BoxMesh.new(); b.size = Vector3(.018, .75, .018); var s := StandardMaterial3D.new(); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.albedo_color = Color("e8f0f4", .4); s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; b.material = s; g.draw_pass_1 = b
	l.add_child(g); l.set_meta("rain", g)

static func wreck(l: Level, q: Vector3) -> void:
	var r := Look.put(l, "crumple", q, .4, 7.0); r.scale.y = 9
	var b := Look.put(l, "perhaps", q + Vector3(5.5, 5.4, 4.5), .7, 2.4); b.rotation = Vector3(.35, .9, .55)
