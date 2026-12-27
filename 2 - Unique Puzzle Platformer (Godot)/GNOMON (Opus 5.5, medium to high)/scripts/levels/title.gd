extends LevelBase
## Title backdrop: the empty Great Dial at golden hour; the gnomon waits beside it.

var cam: Camera3D
var _a := 0.0
var gn: Node3D


func setup() -> void:
	has_player = false
	music_mode = "title"
	E.sun_elev = 9.0
	E.sun_az = -35.0
	E.sun_color = Color(1.0, 0.72, 0.45)
	E.sun_energy = 1.8
	E.sky_top = Color(0.25, 0.3, 0.55)
	E.sky_horizon = Color(1.0, 0.68, 0.45)
	E.ground_horizon = Color(0.75, 0.5, 0.4)
	E.ground_bottom = Color(0.15, 0.12, 0.15)
	E.ambient = Color(0.55, 0.5, 0.65)
	E.ambient_energy = 0.5
	E.fog_color = Color(0.95, 0.65, 0.5)
	E.fog_density = 0.006
	E.vfog = 0.02
	E.vfog_albedo = Color(1.0, 0.85, 0.7)


func build() -> void:
	block(Vector3(0, 0, 0), Vector3(14, 4, 14), "stone")
	var g := Goal.new()
	g.position = Vector3(0, 0, 0)
	add_child(g)
	gn = model("res://assets/models/gnomon.glb", Vector3(3.2, 0, 2.0), 1.4, 200.0)
	for i in 10:
		var a := TAU * i / 10.0
		house(Vector3(cos(a) * 26, -6, sin(a) * 26), Vector3(6, 8 + (i % 3) * 3, 5), rad_to_deg(-a))
	for i in 14:
		var a := TAU * i / 14.0 + 0.2
		tree(Vector3(cos(a) * 21, -6, sin(a) * 21) * randf_range(0.95, 1.1), 1.4)
	block(Vector3(0, -6, 0), Vector3(90, 30, 90), "rock")
	tower_landmark(Vector3(-40, -6, -60), 1.3)
	hills(Vector3.ZERO, 260, 22, Color(0.55, 0.42, 0.5), 30, 80, 3)
	sea(-30)
	cam = Camera3D.new()
	cam.fov = 55
	add_child(cam)
	cam.current = true


func _process(delta: float) -> void:
	_a += delta * 0.05
	var p := Vector3(cos(_a) * 13.0, 5.0 + sin(_a * 0.7) * 1.0, sin(_a) * 13.0)
	cam.position = p
	cam.look_at(Vector3(1.5, 1.2, 1.0))
	if gn:
		gn.position.y = absf(sin(level_time * 2.0)) * 0.03
