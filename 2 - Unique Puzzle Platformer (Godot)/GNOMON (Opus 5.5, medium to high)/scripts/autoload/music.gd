extends Node
## Generative music: modal random-walk melody over a crossfading drone.
## Every Cast is played as a note in the current key, so chains become phrases.

const MODES := {
	"title":     {"root": 0,  "scale": [0, 2, 4, 6, 7, 9, 11], "step": 0.62, "density": 0.32, "inst": ["bell", "pluck"], "prog": [0, 4, 5, 3], "amb": "wind"},
	"dawn":      {"root": 5,  "scale": [0, 2, 4, 6, 7, 9, 11], "step": 0.55, "density": 0.38, "inst": ["pluck", "bell"], "prog": [0, 1, 4, 0], "amb": "wind"},
	"morning":   {"root": 7,  "scale": [0, 2, 4, 7, 9],        "step": 0.40, "density": 0.5,  "inst": ["mallet", "pluck"], "prog": [0, 3, 4, 2], "amb": "birds"},
	"noon":      {"root": -3, "scale": [0, 2, 4, 5, 7, 9, 10], "step": 0.75, "density": 0.3,  "inst": ["bell", "mallet"], "prog": [0, 6, 3, 4], "amb": "water"},
	"afternoon": {"root": 2,  "scale": [0, 2, 3, 5, 7, 9, 10], "step": 0.48, "density": 0.45, "inst": ["pluck", "mallet"], "prog": [0, 3, 6, 4], "amb": "water"},
	"dusk":      {"root": 4,  "scale": [0, 2, 3, 5, 7, 8, 10], "step": 0.52, "density": 0.42, "inst": ["pluck", "bell"], "prog": [0, 5, 2, 6], "amb": "wind"},
	"night":     {"root": 0,  "scale": [0, 3, 5, 7, 10],       "step": 0.66, "density": 0.34, "inst": ["bell", "mallet"], "prog": [0, 3, 2, 4], "amb": "night"},
	"undercroft": {"root": -3, "scale": [0, 2, 3, 5, 7, 9, 10], "step": 0.82, "density": 0.26, "inst": ["bell", "pluck"], "prog": [0, 3, 5, 4], "amb": "water"},
	"ending":    {"root": 0,  "scale": [0, 2, 4, 7, 9],        "step": 0.5,  "density": 0.55, "inst": ["bell", "pluck", "mallet"], "prog": [0, 3, 4, 0], "amb": "birds"},
}

var inst := {}
var mode: Dictionary = {}
var mode_name := ""
var _t := 0.0
var _step := 0
var _deg := 7
var _chord := 0
var _pads: Array[AudioStreamPlayer] = []
var _pad_i := 0
var _amb: AudioStreamPlayer
var _voices: Array[AudioStreamPlayer] = []
var _vi := 0
var enabled := true
var volume := 0.0  # dB offset


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for n in ["bell", "pluck", "mallet", "pad"]:
		var p := "res://assets/audio/inst_%s.wav" % n
		if ResourceLoader.exists(p):
			inst[n] = load(p)
	for n in ["wind", "water", "night", "birds"]:
		var p := "res://assets/audio/amb_%s.wav" % n
		if ResourceLoader.exists(p):
			inst["amb_" + n] = _looped(load(p))
	if inst.has("pad"):
		inst["pad"] = _looped(inst["pad"])
	for i in 2:
		var a := AudioStreamPlayer.new()
		a.volume_db = -80
		add_child(a)
		_pads.append(a)
	_amb = AudioStreamPlayer.new()
	add_child(_amb)
	for i in 12:
		var v := AudioStreamPlayer.new()
		add_child(v)
		_voices.append(v)


func _looped(s: AudioStream) -> AudioStream:
	if s is AudioStreamWAV:
		var w := s as AudioStreamWAV
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_begin = 0
		w.loop_end = int(w.get_length() * w.mix_rate) - 1
	return s


func set_mode(n: String) -> void:
	if n == mode_name or not MODES.has(n):
		return
	mode_name = n
	mode = MODES[n]
	_step = 0
	_chord = 0
	_deg = mode.scale.size()
	_set_pad(0)
	var amb_key: String = "amb_" + mode.amb
	if inst.has(amb_key):
		if _amb.stream != inst[amb_key] or not _amb.playing:
			_amb.stream = inst[amb_key]
			_amb.play()
		_amb.volume_db = -14.0 + volume


func _semi(degree: int) -> int:
	var sc: Array = mode.scale
	var n := sc.size()
	var octave := floori(float(degree) / n)
	return mode.root + sc[posmod(degree, n)] + 12 * octave


func _pitch(semi: int) -> float:
	return pow(2.0, semi / 12.0)


func _set_pad(chord_degree: int) -> void:
	if not inst.has("pad"):
		return
	var old := _pads[_pad_i]
	_pad_i = 1 - _pad_i
	var p := _pads[_pad_i]
	p.stream = inst["pad"]
	var semi := _semi(chord_degree)
	while semi > 5:
		semi -= 12
	while semi < -6:
		semi += 12
	p.pitch_scale = _pitch(semi)
	p.volume_db = -60
	p.play(randf() * 6.0)
	var tw := create_tween().set_parallel(true)
	tw.tween_property(p, "volume_db", -17.0 + volume, 2.5)
	tw.tween_property(old, "volume_db", -60.0, 2.5)


func note(degree: int, instrument := "", vol := -8.0) -> void:
	if not enabled or mode.is_empty():
		return
	var names: Array = mode.inst
	var nm: String = instrument if instrument != "" else names[randi() % names.size()]
	if not inst.has(nm):
		return
	var v := _voices[_vi]
	_vi = (_vi + 1) % _voices.size()
	v.stream = inst[nm]
	v.pitch_scale = _pitch(_semi(degree))
	v.volume_db = vol + volume
	v.play()


## Called by the player on every cast; chain = casts since last touching ground.
func cast_note(chain: int) -> void:
	var n: int = mode.get("scale", [0]).size()
	var base := n + _chord_deg()
	note(base + chain * 2, "bell", -6.0)
	note(base - n, "pluck", -12.0)


func glint_note() -> void:
	var n: int = mode.get("scale", [0]).size()
	note(2 * n + _chord_deg() + 4, "bell", -12.0)


func _chord_deg() -> int:
	if mode.is_empty():
		return 0
	var prog: Array = mode.prog
	return prog[_chord % prog.size()]


func _process(delta: float) -> void:
	if mode.is_empty() or not enabled:
		return
	_t += delta
	var step_len: float = mode.step
	while _t >= step_len:
		_t -= step_len
		_tick()


func _tick() -> void:
	var n: int = mode.scale.size()
	var in_bar := _step % 8
	if in_bar == 0 and _step % 32 == 0 and _step > 0:
		_chord += 1
		_set_pad(_chord_deg())
	# bass on bar starts
	if in_bar == 0 and randf() < 0.7:
		note(_chord_deg() - n, "pluck" if inst.has("pluck") else "", -13.0)
	# melody: random walk gravitating to chord tones
	var p: float = mode.density * (1.3 if in_bar % 2 == 0 else 0.7)
	if randf() < p:
		var r := randf()
		if r < 0.4:
			_deg += 1
		elif r < 0.8:
			_deg -= 1
		elif r < 0.9:
			_deg += 2
		else:
			_deg -= 2
		_deg = clampi(_deg, n - 2, 2 * n + 3)
		var d := _deg
		# snap to chord tone on strong beats
		if in_bar % 4 == 0:
			var rel := posmod(d - _chord_deg(), n)
			if rel != 0 and rel != 2 and rel != 4:
				d += 1
		note(d, "", -10.0 - randf() * 5.0)
	_step += 1


func stop_all() -> void:
	mode_name = ""
	mode = {}
	for p in _pads:
		create_tween().tween_property(p, "volume_db", -60.0, 1.0)
	if _amb.playing:
		create_tween().tween_property(_amb, "volume_db", -60.0, 1.0)
