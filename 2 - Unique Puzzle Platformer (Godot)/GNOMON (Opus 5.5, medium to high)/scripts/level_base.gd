class_name LevelBase
extends Node3D
## Base for all levels: environment per hour, builder DSL, player/camera, respawn logic.
## Subclasses override setup() (environment numbers) and build() (geometry).

var light_system: LightSystem
var player: Player
var rig: CameraRig
var marker: ShadowMarker
var sun: DirectionalLight3D
var world_env: WorldEnvironment
var env: Environment
var sky_mat: ProceduralSkyMaterial

var level_time := 0.0
var kill_y := -30.0
var respawn_transform := Transform3D()
var checkpoint_index := -1
var goal_node: Goal
var has_player := true
var music_mode := "dawn"
var cam_distance := 7.5
var minute_count := 0
var dynamic_sun := false        # subclasses may move the sun per tick

var E := {
	"sun_elev": 30.0, "sun_az": 0.0, "sun_color": Color(1.0, 0.95, 0.85), "sun_energy": 1.6,
	"sky_top": Color(0.35, 0.55, 0.85), "sky_horizon": Color(0.8, 0.85, 0.9),
	"ground_horizon": Color(0.7, 0.72, 0.75), "ground_bottom": Color(0.25, 0.25, 0.3),
	"ambient": Color(0.6, 0.65, 0.8), "ambient_energy": 0.6,
	"fog_color": Color(0.75, 0.8, 0.9), "fog_density": 0.004, "fog_sky_affect": 0.3,
	"vfog": 0.012, "vfog_albedo": Color(1, 1, 1), "vfog_anis": 0.6,
	"exposure": 1.0, "glow": 0.6, "shadow_dist": 140.0, "sun_angular": 0.6,
	"sky_energy": 1.0,
}

var STYLES := {
	"rock": {"side": Color(0.58, 0.52, 0.47), "top": Color(0.52, 0.6, 0.3), "top_amount": 1.0, "stripe": 0.0, "rough": 0.95, "lip": 0.22},
	"stone": {"side": Color(0.84, 0.74, 0.58), "top": Color(0.93, 0.87, 0.74), "top_amount": 1.0, "stripe": 2.2, "rough": 0.9, "lip": 0.12},
	"stucco": {"side": Color(0.94, 0.91, 0.85), "top": Color(0.78, 0.42, 0.28), "top_amount": 1.0, "stripe": 0.0, "rough": 0.95, "lip": 0.2},
	"plaster": {"side": Color(0.95, 0.86, 0.72), "top": Color(0.9, 0.84, 0.72), "top_amount": 1.0, "stripe": 0.0, "rough": 0.95, "lip": 0.1},
	"terracotta": {"side": Color(0.74, 0.38, 0.24), "top": Color(0.8, 0.45, 0.3), "top_amount": 1.0, "stripe": 4.0, "rough": 0.85, "lip": 0.1},
	"wood": {"side": Color(0.42, 0.28, 0.17), "top": Color(0.55, 0.38, 0.23), "top_amount": 1.0, "stripe": 0.0, "rough": 0.8, "lip": 0.08},
	"marble": {"side": Color(0.9, 0.9, 0.88), "top": Color(0.97, 0.96, 0.93), "top_amount": 1.0, "stripe": 1.2, "rough": 0.4, "lip": 0.08},
	"slate": {"side": Color(0.34, 0.36, 0.42), "top": Color(0.45, 0.47, 0.54), "top_amount": 1.0, "stripe": 3.0, "rough": 0.8, "lip": 0.1},
	"moss": {"side": Color(0.5, 0.5, 0.44), "top": Color(0.36, 0.5, 0.26), "top_amount": 1.0, "stripe": 2.2, "rough": 0.95, "lip": 0.25},
	"tile": {"side": Color(0.95, 0.9, 0.8), "top": Color(0.82, 0.5, 0.36), "top_amount": 1.0, "stripe": 0.0, "rough": 0.85, "lip": 0.14, "grid": 1.4, "grid_color": Color(0.9, 0.85, 0.75)},
	"ochre": {"side": Color(0.93, 0.76, 0.5), "top": Color(0.78, 0.42, 0.28), "top_amount": 1.0, "stripe": 0.0, "rough": 0.95, "lip": 0.2},
	"rose": {"side": Color(0.95, 0.78, 0.74), "top": Color(0.78, 0.42, 0.28), "top_amount": 1.0, "stripe": 0.0, "rough": 0.95, "lip": 0.2},
	"sky": {"side": Color(0.72, 0.84, 0.93), "top": Color(0.78, 0.42, 0.28), "top_amount": 1.0, "stripe": 0.0, "rough": 0.95, "lip": 0.2},
	"cobble": {"side": Color(0.62, 0.58, 0.52), "top": Color(0.66, 0.62, 0.56), "top_amount": 1.0, "stripe": 2.0, "rough": 0.9, "lip": 0.08, "grid": 3.0, "grid_color": Color(0.35, 0.32, 0.3)},
	"dark": {"side": Color(0.12, 0.11, 0.12), "top": Color(0.2, 0.18, 0.18), "top_amount": 1.0, "stripe": 0.0, "rough": 0.6, "lip": 0.05},
}

var _mats := {}
var _world_shader: Shader
var geo: Node3D   # container for static geometry
var deco: Node3D  # container for decoration (no gameplay)


# ------------------------------------------------------------------ lifecycle
func setup() -> void:
	pass


func build() -> void:
	pass


func tick(_delta: float) -> void:
	pass


func reset_dynamic() -> void:
	pass


func _ready() -> void:
	Game.level = self
	_world_shader = load("res://shaders/world.gdshader")
	light_system = LightSystem.new()
	add_child(light_system)
	geo = Node3D.new()
	geo.name = "Geometry"
	add_child(geo)
	deco = Node3D.new()
	deco.name = "Deco"
	add_child(deco)
	setup()
	_build_env()
	build()
	if has_player:
		_spawn_player()
	_dust()


func _spawn_player() -> void:
	player = Player.new()
	player.name = "Player"
	player.level = self
	add_child(player)
	player.global_position = respawn_transform.origin
	player.facing_yaw = respawn_transform.basis.get_euler().y
	Game.player = player
	rig = CameraRig.new()
	rig.name = "CameraRig"
	rig.distance = cam_distance
	add_child(rig)
	rig.target = player
	player.cam_yaw_provider = rig.get_yaw
	rig.snap(player.facing_yaw)
	player.respawned.connect(func(): rig.snap(respawn_transform.basis.get_euler().y))
	marker = ShadowMarker.new()
	add_child(marker)


func _physics_process(delta: float) -> void:
	level_time += delta
	tick(delta)


func _process(delta: float) -> void:
	if player and marker:
		marker.update_from(player, delta)


func set_respawn(pos: Vector3, yaw: float, idx: int) -> void:
	respawn_transform = Transform3D(Basis(Vector3.UP, yaw), pos)
	checkpoint_index = idx


func on_respawn() -> void:
	for g in get_tree().get_nodes_in_group("glint"):
		g.reset()
	reset_dynamic()


# ------------------------------------------------------------------ environment
func _build_env() -> void:
	light_system.set_sun(E.sun_elev, E.sun_az)
	sun = DirectionalLight3D.new()
	sun.name = "Sun"
	sun.light_color = E.sun_color
	sun.light_energy = E.sun_energy
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = E.shadow_dist
	sun.directional_shadow_blend_splits = true
	sun.shadow_bias = 0.04
	sun.shadow_normal_bias = 1.2
	sun.light_angular_distance = E.sun_angular
	sun.shadow_blur = 1.0
	add_child(sun)
	orient_sun()

	sky_mat = ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = E.sky_top
	sky_mat.sky_horizon_color = E.sky_horizon
	sky_mat.ground_horizon_color = E.ground_horizon
	sky_mat.ground_bottom_color = E.ground_bottom
	sky_mat.sun_angle_max = 12.0
	sky_mat.sun_curve = 0.08
	sky_mat.sky_curve = 0.12
	sky_mat.sky_energy_multiplier = E.sky_energy
	var sky := Sky.new()
	sky.sky_material = sky_mat
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = E.ambient
	env.ambient_light_energy = E.ambient_energy
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = E.exposure
	env.tonemap_white = 6.0
	env.ssao_enabled = true
	env.ssao_radius = 1.4
	env.ssao_intensity = 2.2
	env.ssao_power = 1.6
	env.glow_enabled = true
	env.glow_intensity = E.glow
	env.glow_strength = 1.0
	env.glow_bloom = 0.06
	env.glow_hdr_threshold = 1.1
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT
	env.fog_enabled = true
	env.fog_light_color = E.fog_color
	env.fog_density = E.fog_density
	env.fog_sky_affect = E.fog_sky_affect
	env.fog_aerial_perspective = 0.4
	env.volumetric_fog_enabled = E.vfog > 0.0
	env.volumetric_fog_density = E.vfog
	env.volumetric_fog_albedo = E.vfog_albedo
	env.volumetric_fog_anisotropy = E.vfog_anis
	env.volumetric_fog_length = 80.0
	env.volumetric_fog_ambient_inject = 0.2
	env.volumetric_fog_sky_affect = 0.0
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.08
	env.adjustment_contrast = 1.05
	world_env = WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)


func orient_sun() -> void:
	var d := light_system.sun_dir
	var up := Vector3.UP if absf(d.y) < 0.99 else Vector3.FORWARD
	sun.global_transform = Transform3D(Basis.looking_at(d, up), Vector3.ZERO)


func set_sun_angles(elev: float, az: float) -> void:
	E.sun_elev = elev
	E.sun_az = az
	light_system.set_sun(elev, az)
	orient_sun()


func _dust() -> void:
	if not has_player:
		return
	var p := CPUParticles3D.new()
	p.amount = 160
	p.lifetime = 8.0
	p.preprocess = 8.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(14, 7, 14)
	p.direction = Vector3(0.2, 0.3, 0.1)
	p.spread = 180
	p.initial_velocity_min = 0.05
	p.initial_velocity_max = 0.25
	p.gravity = Vector3.ZERO
	p.local_coords = false
	var m := QuadMesh.new()
	m.size = Vector2(0.035, 0.035)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.albedo_color = Color(E.sun_color, 0.55)
	m.material = mat
	p.mesh = m
	var holder := Node3D.new()
	add_child(holder)
	holder.add_child(p)
	p.set_process(true)
	# follow the camera focus
	var follow := func(): holder.global_position = rig.global_position if rig else Vector3.ZERO
	get_tree().process_frame.connect(follow)
	tree_exiting.connect(func(): if get_tree().process_frame.is_connected(follow): get_tree().process_frame.disconnect(follow))


# ------------------------------------------------------------------ materials
func mat(style: String) -> Material:
	if _mats.has(style):
		return _mats[style]
	var m: Material
	if style == "brass":
		var s := StandardMaterial3D.new()
		s.albedo_color = Color(0.78, 0.55, 0.26)
		s.metallic = 1.0
		s.roughness = 0.3
		m = s
	elif style == "iron":
		var s := StandardMaterial3D.new()
		s.albedo_color = Color(0.1, 0.1, 0.11)
		s.metallic = 0.7
		s.roughness = 0.5
		m = s
	else:
		var st: Dictionary = STYLES.get(style, STYLES.stone)
		var sm := ShaderMaterial.new()
		sm.shader = _world_shader
		sm.set_shader_parameter("side_color", st.side)
		sm.set_shader_parameter("top_color", st.top)
		sm.set_shader_parameter("top_amount", st.top_amount)
		sm.set_shader_parameter("stripe", st.stripe)
		sm.set_shader_parameter("roughness_v", st.rough)
		sm.set_shader_parameter("lip", st.lip)
		sm.set_shader_parameter("noise_tex", Fx.noise_tex())
		sm.set_shader_parameter("grid", st.get("grid", 0.0))
		sm.set_shader_parameter("grid_color", st.get("grid_color", Color(0.5, 0.3, 0.2)))
		m = sm
	_mats[style] = m
	return m


# ------------------------------------------------------------------ design helpers
## Where the sun throws the shadow of a player standing at `feet` (lifted by `lift`),
## on the horizontal plane y = target_y. Used to place platforms exactly.
func shadow_land(feet: Vector3, target_y: float, lift := 0.0) -> Vector3:
	var c := feet + Vector3.UP * (Player.CENTER_H + lift)
	var d := light_system.sun_dir
	var t := (target_y - c.y) / d.y
	var p := c + d * t
	p.y = target_y
	return p


## One-shot tutorial hint shown when the player enters the sphere.
func hint_zone(pos: Vector3, radius: float, text: String, dur := 5.0) -> void:
	var a := Area3D.new()
	a.collision_layer = LightSystem.L_TRIGGER
	a.collision_mask = LightSystem.L_PLAYER
	var cs := CollisionShape3D.new()
	var s := SphereShape3D.new()
	s.radius = radius
	cs.shape = s
	a.add_child(cs)
	a.position = pos
	add_child(a)
	a.body_entered.connect(func(b):
		if b is Player and a.has_meta("done") == false:
			a.set_meta("done", true)
			if Game.main and Game.main.hud:
				Game.main.hud.show_hint(text, dur))


# ------------------------------------------------------------------ builder DSL
func _make_body(motion: Dictionary, layer: int) -> CollisionObject3D:
	var b: CollisionObject3D
	if motion.is_empty():
		b = StaticBody3D.new()
	else:
		var mv := Mover.new()
		mv.points = motion.get("points", [])
		mv.period = motion.get("period", 4.0)
		mv.phase = motion.get("phase", 0.0)
		mv.mode = motion.get("mode", "pingpong")
		mv.spin_speed = motion.get("spin", 0.0)
		mv.spin_axis = motion.get("axis", Vector3.UP)
		mv.orbit_radius = motion.get("radius", 0.0)
		mv.pause_ends = motion.get("pause", 0.25)
		b = mv
	b.collision_layer = layer
	b.collision_mask = 0
	return b


## Box with its TOP face centred at `top`.
func block(top: Vector3, size: Vector3, style := "stone", rot_y := 0.0, motion := {}) -> CollisionObject3D:
	var b := _make_body(motion, LightSystem.L_WORLD)
	b.position = top - Vector3(0, size.y * 0.5, 0)
	b.rotation.y = deg_to_rad(rot_y)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	b.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat(style)
	mi.set_instance_shader_parameter("top_y", top.y)
	b.add_child(mi)
	geo.add_child(b)
	if not motion.is_empty():
		# moving blocks: top_y must follow; use a large value relative approach
		mi.set_instance_shader_parameter("top_y", 1000.0)
		mi.material_override = _moving_mat(style)
	return b


func _moving_mat(style: String) -> Material:
	var key := style + "_mv"
	if _mats.has(key):
		return _mats[key]
	var m: ShaderMaterial = (mat(style) as ShaderMaterial).duplicate()
	m.set_shader_parameter("lip", 0.0)
	m.set_shader_parameter("depth_darken", 1000.0)
	_mats[key] = m
	return m


func pillar(top: Vector3, radius: float, height: float, style := "stone", sides := 12) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.collision_layer = LightSystem.L_WORLD
	b.collision_mask = 0
	b.position = top - Vector3(0, height * 0.5, 0)
	var cs := CollisionShape3D.new()
	var c := CylinderShape3D.new()
	c.radius = radius
	c.height = height
	cs.shape = c
	b.add_child(cs)
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = radius
	cm.bottom_radius = radius
	cm.height = height
	cm.radial_segments = sides
	mi.mesh = cm
	mi.material_override = mat(style)
	mi.set_instance_shader_parameter("top_y", top.y)
	b.add_child(mi)
	geo.add_child(b)
	return b


## Ramp from a to b (top surface centre line), width w, thickness t.
func ramp(a: Vector3, b: Vector3, w: float, style := "stone", t := 0.6) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = LightSystem.L_WORLD
	var d := b - a
	var L := d.length()
	var fwd := d.normalized()
	var right := fwd.cross(Vector3.UP).normalized()
	var up := right.cross(fwd).normalized()
	body.transform = Transform3D(Basis(right, up, -fwd), (a + b) * 0.5 - up * t * 0.5)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(w, t, L)
	cs.shape = bs
	body.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(w, t, L)
	mi.mesh = bm
	mi.material_override = _moving_mat(style)
	mi.set_instance_shader_parameter("top_y", 1000.0)
	body.add_child(mi)
	geo.add_child(body)
	return body


## Cloth / paper: catches shadows; you emerge on the far side. size = (w, h, thickness)
func cloth(center: Vector3, size: Vector3, color := Color(0.95, 0.93, 0.88), rot := Vector3.ZERO, motion := {}, stripes := 0.0, stripe_color := Color(0.3, 0.45, 0.8)) -> CollisionObject3D:
	var b := _make_body(motion, LightSystem.L_CLOTH)
	b.position = center
	b.rotation = Vector3(deg_to_rad(rot.x), deg_to_rad(rot.y), deg_to_rad(rot.z))
	b.add_to_group("cloth")
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(size.x, size.y, maxf(size.z, 0.08))
	cs.shape = bs
	b.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(size.x, size.y, maxf(size.z, 0.04))
	bm.subdivide_width = 10
	bm.subdivide_height = 8
	mi.mesh = bm
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/cloth.gdshader")
	sm.set_shader_parameter("color", color)
	sm.set_shader_parameter("stripes", stripes)
	sm.set_shader_parameter("stripe_color", stripe_color)
	sm.set_shader_parameter("phase", center.x * 0.7 + center.z * 0.3)
	sm.set_shader_parameter("flutter", 0.035 if absf(rot.x) < 45.0 else 0.0)
	mi.material_override = sm
	b.add_child(mi)
	geo.add_child(b)
	return b


## Horizontal paper/cloth canopy (lying flat). Shadow from below lands on it and you emerge on top.
func canopy(top: Vector3, w: float, d: float, color := Color(1.0, 0.9, 0.75), motion := {}) -> CollisionObject3D:
	return cloth(top - Vector3(0, 0.04, 0), Vector3(w, d, 0.08), color, Vector3(90, 0, 0), motion)


func grate(top: Vector3, size: Vector3, motion := {}) -> CollisionObject3D:
	var b := _make_body(motion, LightSystem.L_GRATE)
	b.position = top - Vector3(0, size.y * 0.5, 0)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	b.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = _grate_mat()
	b.add_child(mi)
	geo.add_child(b)
	return b


func _grate_mat() -> Material:
	if _mats.has("_grate"):
		return _mats["_grate"]
	var img := Image.create(64, 64, false, Image.FORMAT_RGBA8)
	for y in 64:
		for x in 64:
			var bar := (x % 16) < 4 or (y % 16) < 4
			img.set_pixel(x, y, Color(1, 1, 1, 1.0 if bar else 0.0))
	img.generate_mipmaps()
	var s := StandardMaterial3D.new()
	s.albedo_texture = ImageTexture.create_from_image(img)
	s.albedo_color = Color(0.3, 0.26, 0.22)
	s.metallic = 0.8
	s.roughness = 0.45
	s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	s.alpha_scissor_threshold = 0.5
	s.uv1_triplanar = true
	s.uv1_scale = Vector3(0.5, 0.5, 0.5)
	s.cull_mode = BaseMaterial3D.CULL_DISABLED
	_mats["_grate"] = s
	return s


## Gloom: spilled night-ink. Kills on touch; shadows over it show red.
func gloom(top: Vector3, size: Vector3, motion := {}) -> CollisionObject3D:
	var b := _make_body(motion, LightSystem.L_HAZARD)
	b.position = top - Vector3(0, size.y * 0.5, 0)
	b.add_to_group("hazard")
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	b.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	if not _mats.has("_gloom"):
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/gloom.gdshader")
		sm.set_shader_parameter("noise_tex", Fx.noise_tex())
		_mats["_gloom"] = sm
	mi.material_override = _mats["_gloom"]
	b.add_child(mi)
	geo.add_child(b)
	return b


func spawn(pos: Vector3, yaw_deg := 0.0) -> void:
	set_respawn(pos, deg_to_rad(yaw_deg), -1)


func glint(pos: Vector3, radius := 0.65) -> Glint:
	var g := Glint.new()
	g.radius = radius
	g.position = pos
	add_child(g)
	return g


var _cp_count := 0
func checkpoint(pos: Vector3, yaw_deg := 0.0) -> Checkpoint:
	var c := Checkpoint.new()
	c.position = pos
	c.yaw = deg_to_rad(yaw_deg)
	c.level = self
	c.index = _cp_count
	_cp_count += 1
	add_child(c)
	return c


func goal(pos: Vector3) -> Goal:
	goal_node = Goal.new()
	goal_node.position = pos
	add_child(goal_node)
	goal_node.reached.connect(_on_goal)
	return goal_node


func _on_goal() -> void:
	if Game.main:
		Game.main.on_goal_reached()


func minute(pos: Vector3) -> void:
	var id := "m%d" % minute_count
	minute_count += 1
	var m := Minute.new()
	m.id = id
	m.collected_before = Game.has_minute(Game.level_index, id)
	m.position = pos
	add_child(m)


func plaque(pos: Vector3, text: String, radius := 4.0, wall_yaw = null) -> void:
	var p := Plaque.new()
	p.text = text
	p.radius = radius
	p.position = pos
	add_child(p)
	if wall_yaw != null:
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.9, 0.6, 0.05)
		mi.mesh = bm
		mi.material_override = mat("brass")
		mi.position = pos
		mi.rotation.y = deg_to_rad(wall_yaw)
		deco.add_child(mi)
	else:
		# a small standing stone tablet
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.8, 1.0, 0.18)
		mi.mesh = bm
		mi.material_override = mat("marble")
		mi.set_instance_shader_parameter("top_y", pos.y + 0.5)
		mi.position = pos + Vector3(0, 0.5, 0)
		mi.rotation.y = randf() * 0.4 - 0.2
		deco.add_child(mi)


func lamp(pos: Vector3, rng := 10.0, energy := 3.0, opts := {}) -> Lamp:
	var l := Lamp.new()
	l.light_range = rng
	l.energy = energy
	for k in opts:
		l.set(k, opts[k])
	l.position = pos
	add_child(l)
	return l


func beam(origin: Vector3, dir: Vector3, length := 12.0, radius := 1.4, show_mirror := true, sweep := 0.0) -> Beam:
	var b := Beam.new()
	b.show_mirror = show_mirror
	b.sweep_speed = sweep
	b.dir = dir
	b.length = length
	b.radius = radius
	b.position = origin
	add_child(b)
	return b


func cloud(pos: Vector3, size: Vector3, vx := 3.0, wmin := -90.0, wmax := 90.0) -> Cloud:
	var c := Cloud.new()
	c.size = size
	c.velocity_x = vx
	c.wrap_min = wmin
	c.wrap_max = wmax
	c.position = pos
	add_child(c)
	return c


# ------------------------------------------------------------------ decoration
func model(path: String, pos: Vector3, scl := 1.0, rot_y := 0.0, shadows := true) -> Node3D:
	var m: Node3D = (load(path) as PackedScene).instantiate()
	m.position = pos
	m.scale = Vector3.ONE * scl
	m.rotation.y = deg_to_rad(rot_y)
	deco.add_child(m)
	if not shadows:
		for mi in m.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


## A cascade of bougainvillea on a wall (magenta blossoms).
func bougainvillea(pos: Vector3, spread := 1.5, count := 9) -> void:
	if not _mats.has("_bloom"):
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.85, 0.18, 0.55)
		m.roughness = 0.9
		m.backlight_enabled = true
		m.backlight = Color(0.6, 0.1, 0.35)
		_mats["_bloom"] = m
		var l := StandardMaterial3D.new()
		l.albedo_color = Color(0.2, 0.42, 0.18)
		l.roughness = 0.9
		_mats["_leaf"] = l
	for i in count:
		var mi := MeshInstance3D.new()
		var sm := SphereMesh.new()
		var r := randf_range(0.25, 0.55)
		sm.radius = r
		sm.height = r * 1.6
		sm.radial_segments = 10
		sm.rings = 6
		mi.mesh = sm
		mi.material_override = _mats["_bloom"] if randf() < 0.7 else _mats["_leaf"]
		mi.position = pos + Vector3(randf_range(-spread, spread), -randf_range(0, spread * 1.3), randf_range(-0.2, 0.2))
		deco.add_child(mi)


func pot(pos: Vector3, scl := 1.0) -> void:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.3 * scl
	cm.bottom_radius = 0.22 * scl
	cm.height = 0.5 * scl
	mi.mesh = cm
	mi.material_override = mat("terracotta")
	mi.set_instance_shader_parameter("top_y", 1000.0)
	mi.position = pos + Vector3(0, 0.25 * scl, 0)
	deco.add_child(mi)
	var pl := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.35 * scl
	sm.height = 0.5 * scl
	pl.mesh = sm
	if not _mats.has("_leaf"):
		bougainvillea(Vector3(0, -100, 0), 0.1, 1)
	pl.material_override = _mats["_leaf"]
	pl.position = pos + Vector3(0, 0.6 * scl, 0)
	deco.add_child(pl)


func tree(pos: Vector3, scl := 1.0) -> void:
	model("res://assets/models/cypress.glb", pos, scl * randf_range(0.85, 1.15), randf() * 360.0)


func deco_box(center: Vector3, size: Vector3, style := "stucco", rot_y := 0.0, top_y = null) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat(style)
	mi.position = center
	mi.rotation.y = deg_to_rad(rot_y)
	mi.set_instance_shader_parameter("top_y", center.y + size.y * 0.5 if top_y == null else top_y)
	deco.add_child(mi)
	return mi


## A whitewashed house with a terracotta roof (decoration only unless solid=true).
func house(base: Vector3, size: Vector3, rot_y := 0.0, solid := false) -> void:
	if solid:
		block(base + Vector3(0, size.y, 0), size, "stucco", rot_y)
	else:
		deco_box(base + Vector3(0, size.y * 0.5, 0), size, "plaster", rot_y)
	# roof prism
	var roof := MeshInstance3D.new()
	var pm := PrismMesh.new()
	pm.size = Vector3(size.x + 0.5, size.y * 0.35, size.z + 0.5)
	roof.mesh = pm
	roof.material_override = mat("terracotta")
	roof.set_instance_shader_parameter("top_y", 1000.0)
	roof.position = base + Vector3(0, size.y + size.y * 0.175, 0)
	roof.rotation.y = deg_to_rad(rot_y)
	deco.add_child(roof)
	# dark windows
	var rng := RandomNumberGenerator.new()
	rng.seed = int(base.x * 31 + base.z * 17)
	var win := StandardMaterial3D.new()
	win.albedo_color = Color(0.12, 0.1, 0.12)
	for i in rng.randi_range(1, 3):
		var w := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.7, 1.0, 0.05)
		w.mesh = bm
		w.material_override = win
		var fx := rng.randf_range(-0.35, 0.35) * size.x
		var fy := rng.randf_range(0.35, 0.75) * size.y
		var local := Vector3(fx, fy, size.z * 0.5 + 0.03)
		w.position = base + local.rotated(Vector3.UP, deg_to_rad(rot_y))
		w.rotation.y = deg_to_rad(rot_y)
		deco.add_child(w)


func sea(y: float, deep := Color(0.05, 0.18, 0.3), shallow := Color(0.2, 0.45, 0.55), size := 1200.0) -> void:
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(size, size)
	mi.mesh = pm
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/water.gdshader")
	sm.set_shader_parameter("deep", deep)
	sm.set_shader_parameter("shallow", shallow)
	sm.set_shader_parameter("noise_tex", Fx.noise_tex())
	mi.material_override = sm
	mi.position = Vector3(0, y, 0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	deco.add_child(mi)


func water_strip(top: Vector3, size: Vector2, flow := 0.05) -> void:
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = size
	mi.mesh = pm
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/water.gdshader")
	sm.set_shader_parameter("deep", Color(0.08, 0.3, 0.38))
	sm.set_shader_parameter("shallow", Color(0.3, 0.6, 0.62))
	sm.set_shader_parameter("flow", flow)
	sm.set_shader_parameter("noise_tex", Fx.noise_tex())
	mi.material_override = sm
	mi.position = top
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	deco.add_child(mi)


## Distant low-poly hills ring for depth.
func hills(center: Vector3, radius: float, count := 18, color := Color(0.45, 0.5, 0.55), h_min := 20.0, h_max := 60.0, seed_v := 1) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_v
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 1.0
	for i in count:
		var a := TAU * i / count + rng.randf_range(-0.1, 0.1)
		var r := radius * rng.randf_range(0.85, 1.2)
		var h := rng.randf_range(h_min, h_max)
		var mi := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = rng.randf_range(2.0, 12.0)
		cm.bottom_radius = h * rng.randf_range(1.2, 2.2)
		cm.height = h
		cm.radial_segments = 7
		mi.mesh = cm
		mi.material_override = m
		mi.position = center + Vector3(cos(a) * r, h * 0.5 - 2.0, sin(a) * r)
		mi.rotation.y = rng.randf() * TAU
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		deco.add_child(mi)


## The bell tower of Cadran: the destination, visible from every level.
func tower_landmark(base: Vector3, scl := 1.0) -> void:
	var s := scl
	deco_box(base + Vector3(0, 14 * s, 0), Vector3(7, 28, 7) * s, "stone")
	deco_box(base + Vector3(0, 30.5 * s, 0), Vector3(8, 5, 8) * s, "plaster")
	var roof := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.05
	cm.bottom_radius = 5.8 * s
	cm.height = 7 * s
	cm.radial_segments = 4
	roof.mesh = cm
	roof.material_override = mat("terracotta")
	roof.set_instance_shader_parameter("top_y", 1000.0)
	roof.position = base + Vector3(0, 36.5 * s, 0)
	roof.rotation.y = PI / 4
	deco.add_child(roof)
	var dial := MeshInstance3D.new()
	var dm := CylinderMesh.new()
	dm.top_radius = 2.6 * s
	dm.bottom_radius = 2.6 * s
	dm.height = 0.3 * s
	dial.mesh = dm
	dial.material_override = mat("marble")
	dial.position = base + Vector3(0, 30.5 * s, 4.05 * s)
	dial.rotation.x = PI / 2
	deco.add_child(dial)
