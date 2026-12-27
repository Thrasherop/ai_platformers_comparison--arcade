class_name Look
## Everything visual that is shared: palettes, materials, props.

static var ink_col := Color("1b2236")
static var copy_col := Color("5b6fd6")
static var cross_col := Color("c8301f")
static var ink_emit := 0.0
static var P := {}
static var cache := {}
static var anim: Array = []
static var sea: MeshInstance3D
static var post_mat: ShaderMaterial
static var post_on := true

const PALS := {
	"day": {"paper": "f6eedc", "rule": "8fb3cf", "style": 1, "accent": "e2a22f", "ink": "1b2236", "top": "a9cfe0", "hor": "fdf0d8", "cloud": "fffaf0", "sun": "ffe9a8", "sund": Vector3(.45, .32, -.8),
		"deep": "2b4a6b", "crest": "a8cbdc", "light": "fff0d2", "amb": "b9cbe0", "le": 1.75, "ae": .75, "fog": "f3e6cf", "fd": .0035, "hill": "e9dfc6", "blot": "e7b7a8", "cover": .5},
	"ferry": {"paper": "eef3e2", "rule": "5fa8a0", "style": 3, "accent": "ef7d35", "ink": "123b44", "top": "4fa9b0", "hor": "d9f0e0", "cloud": "f6fff6", "sun": "fff6d0", "sund": Vector3(-.5, .4, -.75),
		"deep": "0f6a72", "crest": "a8e4d6", "light": "fff6df", "amb": "a6d3d0", "le": 1.7, "ae": .75, "fog": "cdeadd", "fd": .004, "hill": "bfdccb", "blot": "e9b7a0", "cover": .58},
	"ledger": {"paper": "f7f1cf", "rule": "6aa67a", "style": 2, "accent": "3f8f5b", "ink": "26301f", "top": "e8a95a", "hor": "fbe6a8", "cloud": "fff1c4", "sun": "fff8d8", "sund": Vector3(.2, .16, -.95),
		"deep": "23503f", "crest": "b9cf96", "light": "fff0cc", "amb": "c4ccb8", "le": 1.75, "ae": .8, "fog": "f3dfae", "fd": .0028, "hill": "dcc592", "blot": "dfae94", "cover": .45},
	"carbon": {"paper": "7f88c4", "rule": "7f92ff", "style": 1, "accent": "ffb648", "ink": "0a0c22", "top": "0e1028", "hor": "4a4676", "cloud": "2a2c58", "sun": "e8ecff", "sund": Vector3(-.35, .42, -.8),
		"deep": "12142e", "crest": "6f7ab8", "light": "d5dcff", "amb": "8a8fc0", "le": 1.5, "ae": .95, "fog": "33345e", "fd": .005, "hill": "30345a", "blot": "7a3f78", "cover": .52, "stars": 1.0},
	"storm": {"paper": "c9d1d3", "rule": "7d97a8", "style": 1, "accent": "e8b84a", "ink": "11161f", "top": "36424f", "hor": "93a3aa", "cloud": "55636e", "sun": "c9d3d6", "sund": Vector3(.3, .5, -.7),
		"deep": "1c2a36", "crest": "8fa5b0", "light": "d5e2ea", "amb": "8093a3", "le": 1.2, "ae": .9, "fog": "7f9099", "fd": .009, "hill": "7c8b92", "blot": "b08a86", "cover": .7},
	"dawn": {"paper": "fdf3e6", "rule": "e3b5a4", "style": 1, "accent": "c8301f", "ink": "2a2030", "top": "8fb0d6", "hor": "ffd3b0", "cloud": "fff0e4", "sun": "fff3c8", "sund": Vector3(0.0, .1, -1),
		"deep": "46618c", "crest": "ffd0b8", "light": "ffdcb8", "amb": "c9b9d0", "le": 1.7, "ae": .8, "fog": "ffdcc2", "fd": .0035, "hill": "f0cdb8", "blot": "e7b7a8", "cover": .5},
}

static func c(k: String) -> Color: return Color(P[k])

static func use(pal: String) -> void:
	P = PALS[pal]
	cache.clear(); anim.clear()
	ink_col = Color(P.ink); ink_emit = 0.0; copy_col = Color("3f6fd0")
	cross_col = Color("c8301f")
	if pal == "carbon":
		ink_col = Color("eef2ff"); ink_emit = 1.1; copy_col = Color("62b8ff"); cross_col = Color("ff4a38")

static func paper_mat(col: Color, style := 0, half := Vector3(100, 100, 100), emit := 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/paper.gdshader")
	m.set_shader_parameter("base", col); m.set_shader_parameter("rule", c("rule")); m.set_shader_parameter("hatch", c("ink"))
	m.set_shader_parameter("style", style); m.set_shader_parameter("half_size", half); m.set_shader_parameter("emit", emit)
	m.set_shader_parameter("seed", Vector3(randf() * 40, 0, randf() * 40) if style != 1 else Vector3(0, 0, randf()))
	return m

static func mat(name: String) -> Material:
	if cache.has(name): return cache[name]
	var m: Material
	match name:
		"paper": m = paper_mat(c("paper"))
		"white": m = paper_mat(c("paper").lightened(.5))
		"shade": m = paper_mat(c("hill"))
		"wood": m = paper_mat(Color("b98a5c").lerp(c("fog"), .15))
		"accent": m = paper_mat(c("accent"))
		"red": m = paper_mat(Color("c8301f"))
		_:
			m = paper_mat(c("ink"))
	cache[name] = m
	return m

static func model(n: String) -> Node3D:
	var s: Node3D = load("res://assets/models/%s.glb" % n).instantiate()
	for mi in s.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var sm: Material = mi.mesh.surface_get_material(i)
			mi.set_surface_override_material(i, mat(sm.resource_name if sm else "paper"))
	return s

static func put(l: Node3D, n: String, pos: Vector3, rot := 0.0, sc := 1.0, tilt := Vector3.ZERO) -> Node3D:
	var m := model(n)
	l.add_child(m)
	m.position = pos; m.rotation = Vector3(tilt.x, rot, tilt.z); m.scale = Vector3.ONE * sc
	return m

static func font(serif := false) -> Font:
	var k := "serif" if serif else "hand"
	if cache.has(k): return cache[k]
	var f := SystemFont.new()
	f.font_names = PackedStringArray(["Georgia", "Constantia", "Times New Roman", "serif"]) if serif else PackedStringArray(["Ink Free", "Segoe Print", "Bradley Hand ITC", "cursive"])
	f.multichannel_signed_distance_field = false
	cache[k] = f
	return f

static func slab(l: Level, b: Plat, opt: Dictionary) -> Node3D:
	var root := Node3D.new()
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new(); bm.size = b.size
	mi.mesh = bm; mi.position.y = -b.size.y * .5
	var col := c("paper"); var st: int = P.style
	match b.kind:
		"blot": col = c("blot"); st = 4
		"spring": col = c("accent"); st = 0
		"crumble": col = c("paper").lerp(c("fog"), .45); st = 5
	if opt.has("col"): col = opt.col; st = opt.get("style", 0)
	mi.material_override = paper_mat(col, st, b.size * .5)
	root.add_child(mi)
	if b.kind == "spring":
		# an exclamation mark, waiting
		for q in [[Vector3(0, .04, .55), Vector3(.5, .06, .5)], [Vector3(0, .04, -.35), Vector3(.42, .06, 1.2)]]:
			var x := MeshInstance3D.new(); var xb := BoxMesh.new(); xb.size = q[1]; x.mesh = xb; x.position = q[0]; x.material_override = mat("ink"); root.add_child(x)
	if b.moving and not opt.get("plain", false):
		var h := model("ferryhull")
		h.position.y = -b.size.y * .98
		h.scale = Vector3(b.size.x * 1.02, 1.5, b.size.z * 1.02)
		if b.size.x > b.size.z: h.rotation.y = PI / 2; h.scale = Vector3(b.size.z * 1.02, 1.5, b.size.x * 1.02)
		root.add_child(h)
	return root

static func flag(b: Plat, on: bool) -> Node3D:
	var n := model("nib")
	b.add_child(n)
	n.position = Vector3(b.size.x * .5 - .5, 0, b.size.z * .5 - .5)
	var f := model("pennant"); f.name = "F"; n.add_child(f)
	f.position.y = 1.95 if on else 1.0
	f.set_meta("on", on)
	anim.append({"k": "flag", "n": f})
	return n

static func drop(l: Level, pos: Vector3) -> Node3D:
	var n := Node3D.new(); l.add_child(n); n.position = pos
	var d := model("drop"); n.add_child(d); d.scale = Vector3.ONE * 1.5
	for m in d.find_children("*", "MeshInstance3D", true, false):
		var im := ShaderMaterial.new(); im.shader = preload("res://shaders/ink.gdshader"); im.set_shader_parameter("col", c("accent")); im.set_shader_parameter("emit", .45); im.set_shader_parameter("total", .001)
		m.set_surface_override_material(0, im)
	anim.append({"k": "bob", "n": d, "ph": randf() * TAU})
	return n

static func pale() -> Color: return c("ink").lerp(c("hor"), .55) if ink_emit == 0.0 else Color("8f9ad8")

static func label(text: String, px: float, serif := false) -> Label3D:
	var t := Label3D.new()
	t.text = text; t.font = font(serif); t.font_size = 72; t.pixel_size = px; t.modulate = c("ink") if ink_emit == 0.0 else Color("dfe6ff")
	t.outline_size = 5 if not serif else 0; t.outline_modulate = t.modulate; t.double_sided = true; t.alpha_cut = Label3D.ALPHA_CUT_DISABLED
	t.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	t.line_spacing = 3
	return t

## A torn scrap in boat red that always turns to face you.
static func word(l: Level, pos: Vector3, text: String) -> Node3D:
	var n := Node3D.new(); l.add_child(n); n.position = pos
	var h := Node3D.new(); n.add_child(h)
	var t := label(text, .015); t.modulate = Color("fff6e4"); t.outline_modulate = t.modulate; t.position.z = .06; h.add_child(t)
	var bb := t.font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_CENTER, -1, t.font_size) * .015
	var cd := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(bb.x + .6, bb.y + .2, .06); cd.mesh = bm
	cd.material_override = paper_mat(Color("c8301f"), 0, Vector3(100, 100, 100), .25 if ink_emit > 0.0 else 0.0); cd.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; h.add_child(cd)
	anim.append({"k": "face", "n": h, "ph": randf() * TAU})
	return n

static func note(l: Level, text: String, pos: Vector3, yaw: float, px: float, strike: bool) -> void:
	var t := label(text, px)
	l.add_child(t); t.position = pos; t.rotation.y = yaw
	t.visibility_range_begin = 5.5; t.visibility_range_begin_margin = 1.5; t.visibility_range_end = 34; t.visibility_range_end_margin = 6; t.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	var bb := t.font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_CENTER, -1, t.font_size) * px
	var cd := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(bb.x + .5, bb.y + .35, .06); cd.mesh = bm
	cd.material_override = paper_mat(c("paper").lightened(.35) if ink_emit == 0.0 else Color("23284e")); l.add_child(cd)
	cd.position = pos + Vector3(0, 0, -.07).rotated(Vector3.UP, yaw); cd.rotation.y = yaw; cd.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cd.visibility_range_begin = 5.5; cd.visibility_range_begin_margin = 1.5; cd.visibility_range_end = 34; cd.visibility_range_end_margin = 6; cd.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	if strike:
		var s := label("—".repeat(maxi(3, text.length() / 2)), px); s.modulate = Color("c8301f"); l.add_child(s); s.position = pos + Vector3(0, -.05, .05).rotated(Vector3.UP, yaw); s.rotation.y = yaw

static func gust(l: Level, w: Dictionary) -> Node3D:
	var mi := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = w.box.size; mi.mesh = b
	var m := ShaderMaterial.new(); m.shader = preload("res://shaders/gust.gdshader")
	m.set_shader_parameter("col", c("ink").lerp(c("accent"), .35) if ink_emit == 0.0 else Color("aab8ff")); m.set_shader_parameter("v", w.v); m.set_shader_parameter("hs", w.box.size * .5)
	mi.material_override = m; l.add_child(mi); mi.position = w.box.get_center(); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi

static func bar(l: Level, b: Dictionary) -> Node3D:
	var n := Node3D.new(); l.add_child(n)
	var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = b.half * 2.0; mi.mesh = bm
	var m := StandardMaterial3D.new(); m.albedo_color = cross_col; m.emission_enabled = true; m.emission = cross_col; m.emission_energy_multiplier = .5; m.roughness = .4
	mi.material_override = m; n.add_child(mi)
	return n

static func carbon(l: Level, d: Dictionary, sz: Vector3) -> void:
	for k in 2:
		var n := Node3D.new(); l.add_child(n)
		n.transform = Transform3D(Basis.IDENTITY, d.c) if k == 0 else d.xf * Transform3D(Basis.IDENTITY, d.c)
		var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color("eef2ff") if k == 0 else copy_col
		m.emission_enabled = true; m.emission = m.albedo_color; m.emission_energy_multiplier = .6
		var h := sz * .5
		# corner brackets, like registration marks
		for sx in [-1, 1]:
			for sy in [-1, 1]:
				for sz2 in [-1, 1]:
					for ax in 3:
						var x := MeshInstance3D.new(); var b := BoxMesh.new(); var L := 1.1
						b.size = Vector3(.06, .06, .06); b.size[ax] = L
						x.mesh = b; x.material_override = m
						var q := Vector3(sx, sy, sz2) * h; q[ax] -= signf(q[ax]) * L * .5
						x.position = q; x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
						n.add_child(x)

static func goal(b: Plat) -> Node3D:
	var n := Node3D.new(); b.add_child(n)
	var e := model("envelope"); n.add_child(e); e.scale = Vector3.ONE * 1.1; e.position.y = .5
	anim.append({"k": "goal", "n": e})
	return n

static func setup_env(l: Level) -> void:
	var e := Environment.new()
	var sm := ShaderMaterial.new(); sm.shader = preload("res://shaders/sky.gdshader")
	for k in ["top", "cloud", "sun"]: sm.set_shader_parameter(k, c(k))
	sm.set_shader_parameter("hor", c("hor")); sm.set_shader_parameter("sund", P.sund); sm.set_shader_parameter("cover", P.cover); sm.set_shader_parameter("stars", P.get("stars", 0.0))
	var sky := Sky.new(); sky.sky_material = sm; sky.process_mode = Sky.PROCESS_MODE_QUALITY; sky.radiance_size = Sky.RADIANCE_SIZE_64
	e.background_mode = Environment.BG_SKY; e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = c("amb"); e.ambient_light_energy = P.ae * .62
	e.fog_enabled = true; e.fog_light_color = c("fog"); e.fog_density = P.fd; e.fog_sky_affect = 0.0; e.fog_aerial_perspective = 0.0
	e.fog_height = l.sea_y + 1.0; e.fog_height_density = 0.05
	e.ssao_enabled = true; e.ssao_radius = 1.6; e.ssao_intensity = 2.0; e.ssao_light_affect = .25
	e.tonemap_mode = Environment.TONE_MAPPER_AGX if false else Environment.TONE_MAPPER_FILMIC; e.tonemap_white = 1.6
	e.glow_enabled = true; e.glow_intensity = .55 if ink_emit > 0 else .25; e.glow_bloom = .05; e.glow_hdr_threshold = .95
	e.adjustment_enabled = true; e.adjustment_saturation = 1.12; e.adjustment_contrast = 1.04
	l.env = WorldEnvironment.new(); l.env.environment = e; l.add_child(l.env)
	var s := DirectionalLight3D.new(); l.add_child(s)
	var sd: Vector3 = P.sund
	s.look_at_from_position(Vector3(sd.x, maxf(sd.y, .6) * 1.7, -absf(sd.z) * .35 + .55), Vector3.ZERO)
	s.light_color = c("light"); s.light_energy = P.le * .5; s.shadow_enabled = true; s.shadow_blur = 1.4
	s.directional_shadow_max_distance = 95; s.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sea = MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(700, 700); pm.subdivide_width = 180; pm.subdivide_depth = 180
	sea.mesh = pm; var w := ShaderMaterial.new(); w.shader = preload("res://shaders/sea.gdshader")
	w.set_shader_parameter("deep", c("deep")); w.set_shader_parameter("crest", c("crest")); w.set_shader_parameter("rough", 2.2 if P == PALS.storm else 1.0)
	sea.material_override = w; sea.position.y = l.sea_y; sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sea.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	l.add_child(sea)

static func post_quad() -> MeshInstance3D:
	var q := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = Vector2(2, 2); q.mesh = m
	post_mat = ShaderMaterial.new(); post_mat.shader = preload("res://shaders/post.gdshader"); post_mat.render_priority = -128
	post_mat.set_shader_parameter("ink", c("ink")); post_mat.set_shader_parameter("wash", c("ink").lerp(Color.WHITE, .55))
	q.material_override = post_mat; q.extra_cull_margin = 16000; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	q.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	return q

static func animate(l: Level, dt: float) -> void:
	var T := Time.get_ticks_msec() * .001
	for a in anim:
		if not is_instance_valid(a.n): continue
		match a.k:
			"bob": a.n.position.y = sin(T * 2.2 + a.ph) * .16; a.n.rotation.y += dt * 1.2
			"face":
				a.n.position.y = sin(T * 2.2 + a.ph) * .16
				var cm := l.get_viewport().get_camera_3d()
				if cm and cm.global_position.distance_to(a.n.global_position) > .5: a.n.look_at(cm.global_position, Vector3.UP, true); a.n.rotate_object_local(Vector3.BACK, sin(T * 1.3 + a.ph) * .05)
			"goal": a.n.rotation.y += dt * .8; a.n.position.y = .6 + sin(T * 1.8) * .15
			"flag":
				var ty := 1.95 if a.n.get_meta("on") else 1.0
				a.n.position.y = lerpf(a.n.position.y, ty, 1 - exp(-7 * dt)); a.n.rotation.y = -.5 + sin(T * 2.6 + a.n.global_position.z) * .22
			"gull":
				var r: float = a.r; var g: float = T * a.s + a.ph
				a.n.position = a.c + Vector3(cos(g) * r, sin(T * .7 + a.ph) * 1.5, sin(g) * r); a.n.rotation = Vector3(0, -g + (PI if a.s > 0 else 0.0), .3 * signf(a.s)); a.n.scale.y = 1.0 + .7 * sin(T * 6 + a.ph)
			"sail": a.n.position = a.c + a.d * sin(T * a.s + a.ph) + Vector3(0, sin(T * 1.3 + a.ph) * .2, 0); a.n.rotation.z = sin(T * 1.1 + a.ph) * .07
			"spin": a.n.rotation.y += dt * a.s
	if l.has_meta("rain"):
		var cm := l.get_viewport().get_camera_3d()
		if cm: l.get_meta("rain").global_position = cm.global_position + Vector3(0, 13, 0)
	for w in l.winds:
		if w.node:
			var am: float = w.get("am", 0.0); var tgt := 1.0 if l.gust_on(w) else .12
			w["am"] = move_toward(am, tgt, dt * 6); w.node.material_override.set_shader_parameter("amt", w.am)
	if is_instance_valid(sea): sea.position.y = l.sea_at()
