extends Node
## Global game state: level list, progression, save data, input map.

signal level_started(index: int)
signal level_finished(index: int)
signal player_died
signal minute_collected

const SAVE_PATH := "user://gnomon_save.cfg"

const LEVELS := [
	{"script": "res://scripts/levels/l1_dawn.gd", "numeral": "I", "hour": "Dawn", "place": "The Ridge",
		"motto": "The first light throws the longest shadow."},
	{"script": "res://scripts/levels/l2_morning.gd", "numeral": "II", "hour": "Morning", "place": "The Laundry Terraces",
		"motto": "Light passes through what is thin. So may you."},
	{"script": "res://scripts/levels/l3_noon.gd", "numeral": "III", "hour": "Noon", "place": "The Cistern",
		"motto": "At noon the shadow hides beneath the feet."},
	{"script": "res://scripts/levels/l4_afternoon.gd", "numeral": "IV", "hour": "Afternoon", "place": "Cloudbreak Aqueduct",
		"motto": "I count only the hours the clouds allow."},
	{"script": "res://scripts/levels/l5_dusk.gd", "numeral": "V", "hour": "Dusk", "place": "The Long Shadow",
		"motto": "As the sun sinks, the shadow reaches."},
	{"script": "res://scripts/levels/l6_night.gd", "numeral": "VI", "hour": "Night", "place": "Lantern Night",
		"motto": "Even the dark keeps time, by borrowed light."},
	# Book II: noon puzzles (docs/NOON_PUZZLES.md). "select" is the level-select label,
	# "done" the completion line.
	{"script": "res://scripts/levels/n1_undercroft.gd", "numeral": "XII", "hour": "The Undercroft", "place": "Book II  ·  The Water Clock",
		"motto": "Stone refuses. Paper forgives. Iron lets everything through but you.",
		"book": 2, "select": "I · The Undercroft", "done": "The way down to the water clock is open."},
	{"script": "res://scripts/levels/n2_meridian.gd", "numeral": "XII", "hour": "The Meridian Hall", "place": "Book II  ·  The Water Clock",
		"motto": "My shadow can touch what I cannot.",
		"book": 2, "select": "II · The Meridian Hall", "done": "The keepers' doors stand open."},
	{"script": "res://scripts/levels/n3_cellars.gd", "numeral": "XII", "hour": "The Mirror Cellars", "place": "Book II  ·  The Water Clock",
		"motto": "Light lent is light owed.",
		"book": 2, "select": "III · The Mirror Cellars", "done": "The cellars' mirrors are yours to borrow."},
	{"script": "res://scripts/levels/n4_sluices.gd", "numeral": "XII", "hour": "The Sluices", "place": "Book II  ·  The Water Clock",
		"motto": "The water rises; the shadow reaches.",
		"book": 2, "select": "IV · The Sluices", "done": "The sluices answer to you."},
	{"script": "res://scripts/levels/n5_clepsydra.gd", "numeral": "XII", "hour": "The Clepsydra", "place": "Book II  ·  The Water Clock",
		"motto": "The water keeps the hours the sun cannot.",
		"book": 2, "select": "V · The Clepsydra", "done": "The water clock keeps the hours again."},
]

const BOOKS := {1: "The Day", 2: "Book II  ·  The Water Clock"}

var level_index := 0
var level: Node = null           # current LevelBase
var player: Node = null          # current Player
var main: Node = null            # main scene controller

# run stats
var deaths_level := 0
var time_level := 0.0
var run_active := false
var paused := false

# persistent
var unlocked := 1
var best := {}                   # level_index -> {"time": float, "deaths": int}
var minutes := {}                # level_index -> Array of minute ids
var total_deaths := 0
var mouse_sens := 1.0
var cam_invert_y := false
var bot_mode := false            # set by QA harness


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_setup_input()
	load_save()


func _process(delta: float) -> void:
	if run_active and not paused:
		time_level += delta


# ------------------------------------------------------------------ input map
func _key(action: String, keys: Array, joy_buttons: Array = [], mouse_buttons: Array = []) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action, 0.2)
	for k in keys:
		var e := InputEventKey.new()
		e.physical_keycode = k
		InputMap.action_add_event(action, e)
	for b in joy_buttons:
		var j := InputEventJoypadButton.new()
		j.button_index = b
		InputMap.action_add_event(action, j)
	for m in mouse_buttons:
		var mb := InputEventMouseButton.new()
		mb.button_index = m
		InputMap.action_add_event(action, mb)


func _axis(action: String, axis: int, dir: float) -> void:
	var j := InputEventJoypadMotion.new()
	j.axis = axis
	j.axis_value = dir
	InputMap.action_add_event(action, j)


func _setup_input() -> void:
	_key("move_left", [KEY_A])
	_key("move_right", [KEY_D])
	_key("move_forward", [KEY_W])
	_key("move_back", [KEY_S])
	_axis("move_left", JOY_AXIS_LEFT_X, -1.0)
	_axis("move_right", JOY_AXIS_LEFT_X, 1.0)
	_axis("move_forward", JOY_AXIS_LEFT_Y, -1.0)
	_axis("move_back", JOY_AXIS_LEFT_Y, 1.0)
	_key("jump", [KEY_SPACE], [JOY_BUTTON_A])
	_key("cast", [KEY_SHIFT, KEY_J, KEY_K], [JOY_BUTTON_X, JOY_BUTTON_RIGHT_SHOULDER], [MOUSE_BUTTON_RIGHT])
	_axis("cast", JOY_AXIS_TRIGGER_RIGHT, 1.0)
	_key("cam_left", [KEY_LEFT, KEY_Q])
	_key("cam_right", [KEY_RIGHT, KEY_E])
	_key("cam_up", [KEY_UP])
	_key("cam_down", [KEY_DOWN])
	_axis("cam_left", JOY_AXIS_RIGHT_X, -1.0)
	_axis("cam_right", JOY_AXIS_RIGHT_X, 1.0)
	_axis("cam_up", JOY_AXIS_RIGHT_Y, -1.0)
	_axis("cam_down", JOY_AXIS_RIGHT_Y, 1.0)
	_key("recenter", [KEY_C], [JOY_BUTTON_RIGHT_STICK])
	_key("respawn", [KEY_R], [JOY_BUTTON_BACK])
	_key("pause", [KEY_ESCAPE, KEY_P], [JOY_BUTTON_START])
	_key("ui_accept_game", [KEY_ENTER, KEY_SPACE], [JOY_BUTTON_A])


# ------------------------------------------------------------------ save
func load_save() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(SAVE_PATH) != OK:
		return
	unlocked = cfg.get_value("progress", "unlocked", 1)
	best = cfg.get_value("progress", "best", {})
	minutes = cfg.get_value("progress", "minutes", {})
	total_deaths = cfg.get_value("progress", "total_deaths", 0)
	mouse_sens = cfg.get_value("settings", "mouse_sens", 1.0)
	cam_invert_y = cfg.get_value("settings", "cam_invert_y", false)
	# levels added after a save was made: finishing a level always unlocks the next one
	for k in best:
		unlocked = maxi(unlocked, mini(int(k) + 2, LEVELS.size()))


func save() -> void:
	if bot_mode:
		return
	var cfg := ConfigFile.new()
	cfg.set_value("progress", "unlocked", unlocked)
	cfg.set_value("progress", "best", best)
	cfg.set_value("progress", "minutes", minutes)
	cfg.set_value("progress", "total_deaths", total_deaths)
	cfg.set_value("settings", "mouse_sens", mouse_sens)
	cfg.set_value("settings", "cam_invert_y", cam_invert_y)
	cfg.save(SAVE_PATH)


# ------------------------------------------------------------------ progression hooks
func on_level_started(i: int) -> void:
	level_index = i
	deaths_level = 0
	time_level = 0.0
	run_active = true
	level_started.emit(i)


func on_player_died() -> void:
	deaths_level += 1
	total_deaths += 1
	player_died.emit()


func on_minute(id: String) -> void:
	var arr: Array = minutes.get(level_index, [])
	if id in arr:
		return
	arr.append(id)
	minutes[level_index] = arr
	save()
	minute_collected.emit()


func has_minute(i: int, id: String) -> bool:
	return id in minutes.get(i, [])


func minutes_in(i: int) -> int:
	return minutes.get(i, []).size()


func on_level_finished() -> void:
	run_active = false
	var b: Dictionary = best.get(level_index, {})
	if b.is_empty() or time_level < b.get("time", 1e9):
		b["time"] = time_level
	b["deaths"] = mini(b.get("deaths", 999999), deaths_level)
	best[level_index] = b
	unlocked = maxi(unlocked, mini(level_index + 2, LEVELS.size()))
	save()
	level_finished.emit(level_index)


## Playtest event log (user://playtest.log): casts, deaths, checkpoints, with positions.
var _log: FileAccess

func log_event(s: String) -> void:
	if _log == null:
		_log = FileAccess.open("user://playtest.log", FileAccess.WRITE)
	if _log:
		_log.store_line("[%s L%d %.2f] %s" % [Time.get_time_string_from_system(), level_index, time_level, s])
		_log.flush()


static func fmt_time(t: float) -> String:
	var m := int(t) / 60
	var s := fmod(t, 60.0)
	return "%d:%05.2f" % [m, s]
