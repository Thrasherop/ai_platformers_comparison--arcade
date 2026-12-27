extends LevelBase
## Epilogue: the next morning. The gnomon is back on the Great Dial; the first shadow falls on I.

var cam: Camera3D
var gn: Node3D
var shadow_bar: MeshInstance3D
var t := 0.0
var stage := 0


func setup() -> void:
	has_player = false
	music_mode = "ending"
	E.sun_elev = -4.0
	E.sun_az = -60.0
	E.sun_color = Color(1.0, 0.7, 0.45)
	E.sun_energy = 0.0
	E.sky_top = Color(0.18, 0.22, 0.45)
	E.sky_horizon = Color(0.95, 0.62, 0.45)
	E.ground_horizon = Color(0.6, 0.45, 0.45)
	E.ground_bottom = Color(0.1, 0.1, 0.14)
	E.ambient = Color(0.5, 0.5, 0.7)
	E.ambient_energy = 0.45
	E.fog_color = Color(0.9, 0.6, 0.5)
	E.fog_density = 0.005
	E.vfog = 0.02
	E.vfog_albedo = Color(1.0, 0.85, 0.7)


func build() -> void:
	# top of the bell tower
	block(Vector3(0, 0, 0), Vector3(10, 30, 10), "stone")
	var dial: Node3D = model("res://assets/models/greatdial.glb", Vector3(0, 0, 0), 1.0)
	gn = model("res://assets/models/gnomon.glb", Vector3(0, 0.3, 0), 2.2, 20.0)
	for i in 12:
		var a := TAU * i / 12.0
		house(Vector3(cos(a) * 30, -30, sin(a) * 30), Vector3(7, 16 + (i % 4) * 4, 6), rad_to_deg(-a))
	block(Vector3(0, -30, 0), Vector3(200, 20, 200), "rock")
	hills(Vector3.ZERO, 280, 24, Color(0.45, 0.4, 0.55), 30, 90, 9)
	sea(-60)
	cam = Camera3D.new()
	cam.fov = 50
	add_child(cam)
	cam.current = true
	cam.position = Vector3(6.5, 4.5, 6.5)
	cam.look_at(Vector3(0, 0.6, 0))


func _process(delta: float) -> void:
	t += delta
	# sunrise: elevation climbs from -4 to 12 degrees over ~14 s
	var el := lerpf(-4.0, 12.0, clampf(t / 14.0, 0.0, 1.0))
	set_sun_angles(el, -60.0)
	sun.light_energy = clampf((el + 2.0) / 6.0, 0.0, 1.0) * 1.8
	var orbit := t * 0.04
	cam.position = Vector3(cos(orbit + 0.8) * 8.0, 4.0 + t * 0.05, sin(orbit + 0.8) * 8.0)
	cam.look_at(Vector3(0, 0.8, 0))
	if stage == 0 and t > 2.0:
		stage = 1
		Game.main.hud.show_card("", "Morning", "The Great Dial of Cadran", "The gnomon is home. The hours know when to happen.", 5.0)
	elif stage == 1 and t > 10.0:
		stage = 2
		Sfx.play("goal", -2.0)
	elif stage == 2 and t > 13.0:
		stage = 3
		var mins := 0
		for i in Game.LEVELS.size():
			mins += Game.minutes_in(i)
		Game.main.hud.show_card("I", "", "The first shadow of the day falls on the first hour.",
			"Thank you for playing GNOMON.  ·  %d falls  ·  %d stray minutes found" % [Game.total_deaths, mins], 9.0)
	elif stage == 3 and t > 26.0:
		stage = 4
		Game.main.show_title()
