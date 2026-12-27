class_name Lamp
extends Node3D
## A point light that can own the player's shadow.
## Options: pendulum swing (swinging lantern) or a rotating cone (lighthouse sweep).

var light_range := 10.0
var energy := 3.0
var lit := true
var visual := "lantern"        # "lantern", "none", "beacon"
var real_shadow := false
var color := Color(1.0, 0.68, 0.36)

var swing_amp := 0.0           # radians; >0 hangs the bulb from this node like a pendulum
var swing_period := 3.0
var swing_axis := Vector3(1, 0, 0)
var swing_len := 2.5
var swing_phase := 0.0

var sweep_speed := 0.0         # rad/s; >0 makes a rotating light cone (lighthouse)
var cone_deg := 0.0
var sweep_phase := 0.0

var zone := AABB()            # gameplay zone (size zero = everywhere)

var bulb: Node3D
var omni: Light3D
var cone_mesh: MeshInstance3D


func _ready() -> void:
	add_to_group("lamp")
	bulb = Node3D.new()
	add_child(bulb)
	if sweep_speed != 0.0:
		var sp := SpotLight3D.new()
		sp.spot_range = light_range * 1.2
		sp.spot_angle = cone_deg
		sp.spot_attenuation = 0.6
		sp.light_energy = 6.0
		omni = sp
	else:
		var o := OmniLight3D.new()
		o.omni_range = light_range * 1.25
		o.omni_attenuation = 1.1
		o.light_energy = 2.4
		omni = o
	omni.light_color = color
	omni.shadow_enabled = real_shadow
	omni.shadow_bias = 0.06
	bulb.add_child(omni)
	if visual == "lantern":
		var lan: Node3D = (load("res://assets/models/lantern.glb") as PackedScene).instantiate()
		lan.scale = Vector3.ONE * 0.55
		bulb.add_child(lan)
		for mi in lan.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	elif visual == "beacon":
		var m := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.6
		sm.height = 1.2
		m.mesh = sm
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = Color(1.0, 0.95, 0.8)
		m.material_override = mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		bulb.add_child(m)
	if sweep_speed != 0.0:
		cone_mesh = MeshInstance3D.new()
		var cm := CylinderMesh.new()
		var vis_len := minf(light_range, 70.0)
		cm.top_radius = 0.4
		cm.bottom_radius = tan(deg_to_rad(cone_deg)) * vis_len
		cm.height = vis_len
		cm.cap_top = false
		cm.cap_bottom = false
		cm.radial_segments = 24
		cone_mesh.mesh = cm
		var bm := ShaderMaterial.new()
		bm.shader = load("res://shaders/beam_outer.gdshader")
		bm.set_shader_parameter("intensity", 0.12)
		bm.set_shader_parameter("color", Color(1.0, 0.93, 0.75))
		bm.set_shader_parameter("noise_tex", Fx.noise_tex())
		cone_mesh.material_override = bm
		cone_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# cylinder axis is +Y; rotate so it points along the spot's -Z
		cone_mesh.rotation.x = PI / 2
		cone_mesh.position.z = -vis_len * 0.5
		var holder := Node3D.new()
		holder.name = "ConeHolder"
		bulb.add_child(holder)
		holder.add_child(cone_mesh)
	_update(0.0)


func _t() -> float:
	return Game.level.level_time if Game.level else 0.0


func _physics_process(_d: float) -> void:
	_update(_t())


func _update(t: float) -> void:
	omni.visible = lit
	if swing_amp > 0.0:
		var a := sin(t * TAU / swing_period + swing_phase) * swing_amp
		var ax := swing_axis.normalized()
		bulb.position = Vector3.DOWN.rotated(ax, a) * swing_len
		bulb.basis = Basis(ax, a)
	if sweep_speed != 0.0:
		bulb.rotation.y = sweep_phase + t * sweep_speed
		if cone_mesh:
			cone_mesh.visible = lit


func light_pos() -> Vector3:
	return bulb.global_position


func beam_forward() -> Vector3:
	return -bulb.global_transform.basis.z


func illuminates(p: Vector3) -> bool:
	if zone.size != Vector3.ZERO and not zone.has_point(p):
		return false
	if sweep_speed == 0.0:
		return true
	var d := p - light_pos()
	var fwd := beam_forward()
	var fh := Vector2(fwd.x, fwd.z).normalized()
	var dh := Vector2(d.x, d.z).normalized()
	return rad_to_deg(acos(clampf(fh.dot(dh), -1.0, 1.0))) <= cone_deg


func occlusion_exclude() -> Array:
	return []
