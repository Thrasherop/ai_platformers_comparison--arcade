extends Node
## Tiny sound-effect player with a voice pool.

const NAMES := ["jump", "land", "step0", "step1", "cast", "cloth", "deny", "glint", "checkpoint",
	"death", "respawn", "minute", "goal", "ui_move", "ui_select"]

var streams := {}
var voices: Array[AudioStreamPlayer] = []
var _next := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for n in NAMES:
		var p := "res://assets/audio/%s.wav" % n
		if ResourceLoader.exists(p):
			streams[n] = load(p)
	for i in 16:
		var a := AudioStreamPlayer.new()
		a.bus = "Master"
		add_child(a)
		voices.append(a)


func play(n: String, vol_db := 0.0, pitch := 1.0, pitch_jitter := 0.04) -> void:
	if not streams.has(n):
		return
	var a := voices[_next]
	_next = (_next + 1) % voices.size()
	a.stream = streams[n]
	a.volume_db = vol_db
	a.pitch_scale = pitch * (1.0 + randf_range(-pitch_jitter, pitch_jitter))
	a.play()
