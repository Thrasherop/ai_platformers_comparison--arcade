extends Node
## Save data, settings, input map. Remembers every jump you failed.
const PATH := "user://dear_odile.json"
var cfg := {"sens": 1.0, "invert": false, "music": .7, "fx": .8, "shake": true, "full": true, "speed": 1.0, "endless": false}
var unlocked := 1
var crossings := 0
var time := 0.0
var words := {}         ## "level:i" -> text
var best := {}          ## level -> {t, d}
var arcs: Array = []    ## each: PackedVector3Array flattened to 12 points, start at 0
var resume := {"level": 0, "cp": 0}
const LEVELS := 5
const TITLES := ["", "1. I hope this finds you well", "2. The weather has been", "3. What I owe", "4. And another thing", "5. Perhaps", "The letter"]

func _enter_tree() -> void:
	load_all()
	_keys()

func _keys() -> void:
	var K := {"left": [KEY_A], "right": [KEY_D], "fwd": [KEY_W], "back": [KEY_S], "jump": [KEY_SPACE, KEY_CTRL], "keep": [KEY_SHIFT, KEY_E],
		"cam_left": [KEY_LEFT], "cam_right": [KEY_RIGHT], "cam_up": [KEY_UP], "cam_down": [KEY_DOWN], "retry": [KEY_R], "pause": [KEY_ESCAPE], "ok": [KEY_ENTER, KEY_SPACE]}
	for a in K:
		InputMap.add_action(a, .25)
		for k in K[a]:
			var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a, e)
	var mb := InputEventMouseButton.new(); mb.button_index = MOUSE_BUTTON_LEFT; InputMap.action_add_event("keep", mb)
	for q in [["jump", JOY_BUTTON_A], ["ok", JOY_BUTTON_A], ["keep", JOY_BUTTON_X], ["keep", JOY_BUTTON_RIGHT_SHOULDER], ["retry", JOY_BUTTON_BACK], ["pause", JOY_BUTTON_START]]:
		var e := InputEventJoypadButton.new(); e.button_index = q[1]; InputMap.action_add_event(q[0], e)
	for q in [["left", JOY_AXIS_LEFT_X, -1], ["right", JOY_AXIS_LEFT_X, 1], ["fwd", JOY_AXIS_LEFT_Y, -1], ["back", JOY_AXIS_LEFT_Y, 1], ["cam_left", JOY_AXIS_RIGHT_X, -1], ["cam_right", JOY_AXIS_RIGHT_X, 1], ["cam_up", JOY_AXIS_RIGHT_Y, -1], ["cam_down", JOY_AXIS_RIGHT_Y, 1], ["keep", JOY_AXIS_TRIGGER_RIGHT, 1]]:
		var e := InputEventJoypadMotion.new(); e.axis = q[1]; e.axis_value = q[2]; InputMap.action_add_event(q[0], e)

func add_arc(p: PackedVector3Array) -> void:
	if p.size() < 8: return
	var a := []
	for i in 12:
		var v: Vector3 = p[int(i * (p.size() - 1) / 11.0)] - p[0]
		a.append_array([snappedf(v.x, .01), snappedf(v.y, .01), snappedf(v.z, .01)])
	arcs.append(a)
	if arcs.size() > 500: arcs.pop_at(randi() % 400)

func save_all() -> void:
	if DisplayServer.get_name() == "headless": return
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify({"cfg": cfg, "unlocked": unlocked, "crossings": crossings, "time": time, "words": words, "best": best, "arcs": arcs, "resume": resume}))

func load_all() -> void:
	if not FileAccess.file_exists(PATH): return
	var d = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	if not d is Dictionary: return
	for k in cfg: if d.get("cfg", {}).has(k): cfg[k] = d.cfg[k]
	unlocked = int(d.get("unlocked", 1)); crossings = int(d.get("crossings", 0)); time = d.get("time", 0.0)
	words = d.get("words", {}); best = d.get("best", {}); arcs = d.get("arcs", []); resume = d.get("resume", resume)

func new_game() -> void:
	crossings = 0; time = 0.0; words = {}; arcs = []; resume = {"level": 1, "cp": 0}
	save_all()
