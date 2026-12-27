extends SceneTree
var failures: Array[String] = []
func verify(condition: bool, label_: String) -> void:
	if not condition: failures.append(label_)
func _initialize() -> void: call_deferred("run")
func key(code: Key, physical: bool) -> void:
	var event := InputEventKey.new()
	event.pressed = true
	if physical: event.physical_keycode = code
	else: event.keycode = code
	Input.parse_input_event(event)
	await process_frame
	event.pressed = false
	Input.parse_input_event(event)
	await process_frame
func run() -> void:
	var game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	game.save_disabled = true
	await process_frame
	for physical in [false,true]:
		game.load_room(0); game.set_mode("letter")
		await key(KEY_ENTER,physical)
		print("Input physical=",physical," Enter mode=",game.mode)
		verify(game.mode=="play","Enter starts room")
		await key(KEY_E,physical)
		print("E drawing=",game.drawing)
		verify(game.drawing,"E starts recording")
		await key(KEY_ESCAPE,physical)
		print("Escape mode=",game.mode)
		verify(game.mode=="pause","Escape pauses")
	game.set_mode("letter")
	var event := InputEventKey.new()
	event.keycode = KEY_ENTER; event.physical_keycode = 4194313; event.pressed = true
	Input.parse_input_event(event)
	await process_frame
	verify(game.mode=="play","native key with differing scan code uses logical shortcut")
	print("INPUT QA: ",failures)
	game.queue_free()
	await process_frame
	quit(0 if failures.is_empty() else 1)
