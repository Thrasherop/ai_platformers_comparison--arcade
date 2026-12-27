class_name GapSound
extends Node

var voices: Array[AudioStreamPlayer] = []
var music: AudioStreamPlayer
var muted := false
var music_enabled := true
var samples: Dictionary = {}
var tracks: Dictionary = {}

func _ready() -> void:
	for i in 8:
		var voice := AudioStreamPlayer.new()
		add_child(voice)
		voices.append(voice)
	for item in [["jump", 420.0, 0.15], ["land", 125.0, 0.10], ["record", 520.0, 0.28], ["publish", 660.0, 0.50], ["seal", 990.0, 0.65], ["fall", 160.0, 0.4], ["finish", 780.0, 0.8], ["error", 210.0, 0.14]]:
		samples[item[0]] = tone(item[1], item[2])
	music = AudioStreamPlayer.new()
	music.volume_db = -21
	add_child(music)

func tone(frequency: float, seconds: float) -> AudioStreamWAV:
	var rate := 22050
	var n := int(rate * seconds)
	var bytes := PackedByteArray()
	bytes.resize(n * 2)
	for i in n:
		var t := float(i) / rate
		var envelope := minf(t * 90, 1) * pow(1 - float(i) / n, 2)
		var val := (sin(TAU * frequency * t) * 0.60 + sin(TAU * frequency * 2.002 * t) * 0.20) * envelope
		bytes.encode_s16(i * 2, int(val * 18000))
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = rate
	stream.data = bytes
	return stream

func play(cue: String) -> void:
	if muted or not samples.has(cue):
		return
	for voice in voices:
		if not voice.playing:
			voice.stream = samples[cue]
			voice.volume_db = -15
			voice.play()
			return

func district_music(d: int) -> void:
	if tracks.has(d):
		if music.stream != tracks[d]:
			music.stream = tracks[d]
			if music_enabled and not muted: music.play()
		return
	var rate := 22050
	var seconds := 16.0
	var n := int(rate * seconds)
	var bytes := PackedByteArray()
	bytes.resize(n * 2)
	var root: float = [146.832, 130.813, 164.814, 110.0, 146.832][d]
	var notes := [1.0, 1.5, 2.0, 1.25, 1.5, 2.25, 2.0, 1.5]
	for i in n:
		var t := float(i) / rate
		var beat := int(t / 2.0) % 8
		var nt := fmod(t, 2.0)
		var env := minf(nt * 8, 1) * exp(-nt * 1.7)
		var freq: float = root * notes[beat]
		var note := (sin(TAU * freq * nt) + 0.24 * sin(TAU * freq * 3.001 * nt)) * env * 0.35
		var edge := minf(t / 1.2, 1) * minf((seconds - t) / 1.2, 1)
		var drone := (sin(TAU * root * t * 0.5) + sin(TAU * root * 0.75 * t)) * 0.065 * edge
		bytes.encode_s16(i * 2, int((note + drone) * 19000))
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = rate
	stream.data = bytes
	stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	stream.loop_begin = 0
	stream.loop_end = n
	tracks[d] = stream
	music.stream = stream
	if music_enabled and not muted:
		music.play()

func toggle_music() -> void:
	music_enabled = not music_enabled
	if music_enabled and not muted:
		music.play()
	else:
		music.stop()
