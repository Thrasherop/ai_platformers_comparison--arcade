extends Node
var pool: Array[AudioStreamPlayer] = []
var streams := {}
var music: AudioStreamPlayer
var amb: AudioStreamPlayer
var ride: AudioStreamPlayer
var cur := ""

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for b in ["Music", "Fx"]:
		AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
	for n in ["jump", "land", "step", "keep", "grab", "letgo", "ride", "die", "drop", "spring", "checkpoint", "word", "crack", "crumble", "crumple", "ui", "type"]:
		streams[n] = load("res://assets/audio/%s.wav" % n)
	for i in 14:
		var p := AudioStreamPlayer.new(); p.bus = "Fx"; add_child(p); pool.append(p)
	music = AudioStreamPlayer.new(); music.bus = "Music"; add_child(music)
	amb = AudioStreamPlayer.new(); amb.bus = "Fx"; add_child(amb)
	ride = AudioStreamPlayer.new(); ride.bus = "Fx"; add_child(ride)
	var r: AudioStreamWAV = streams.ride.duplicate(); r.loop_mode = AudioStreamWAV.LOOP_FORWARD; r.loop_end = int(r.get_length() * r.mix_rate); ride.stream = r
	volumes()

func volumes() -> void:
	AudioServer.set_bus_volume_db(1, linear_to_db(maxf(.0001, Game.cfg.music))); AudioServer.set_bus_volume_db(2, linear_to_db(maxf(.0001, Game.cfg.fx)))

func play(n: String, _at = null, vol := 0.0, pitch := 0.0) -> void:
	for p in pool:
		if not p.playing:
			p.stream = streams[n]; p.volume_db = vol; p.pitch_scale = pitch if pitch > 0 else randf_range(.95, 1.06); p.play(); return

func song(n: String, bed := "") -> void:
	if cur == n: return
	cur = n
	var tw := create_tween()
	if music.playing: tw.tween_property(music, "volume_db", -40, .6)
	tw.tween_callback(func():
		var s: AudioStreamOggVorbis = load("res://assets/audio/%s.ogg" % n); s.loop = true
		music.stream = s; music.volume_db = -4; music.play())
	amb.stop()
	if bed != "":
		var a: AudioStreamOggVorbis = load("res://assets/audio/%s.ogg" % bed); a.loop = true; amb.stream = a; amb.volume_db = -14; amb.play()

func riding(on: bool, sp := 0.0) -> void:
	if on:
		if not ride.playing: ride.play()
		ride.pitch_scale = clampf(.6 + sp * .035, .5, 2.0); ride.volume_db = -8
	elif ride.playing: ride.stop()
