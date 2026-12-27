extends Node

# Runs only with --qa. No puzzle completion flags are forced by this suite.
var game: Node
var failures: Array[String] = []
var passed := 0
var traversals := 0
var report: Array[String] = []

func _ready() -> void: call_deferred("run")

func check(condition: bool, description: String) -> void:
	if condition: passed += 1
	else: failures.append(description); print("FAIL: ", description)

func frames(count: int) -> void:
	for i in count: await get_tree().physics_frame

func open(index: int) -> void:
	game.load_room(index); game.set_mode("play")
	game.player.qa_mode = true; game.player.qa_direction = Vector2.ZERO
	await frames(12)

func publish_path(path: Array[Vector3], stage := 0) -> bool:
	game.stage = stage; game.start_drawing()
	game.points.clear()
	for p in path: game.points.append(PuzzleSpec.unproject(p,game.room,stage))
	game.ink_used = PuzzleRules.length_of(path)
	var success: bool = game.publish()
	if not success: print("Publication rejected: ", game.toast_message)
	await frames(170 if game.room == 0 else 12)
	return success

func walk(path: Array[Vector3], description: String, recording := false) -> bool:
	var original_falls: int = game.falls
	game.player.qa_direction = Vector2.ZERO
	game.yaw = 0
	# Steering uses the unmodified movement controller, gravity and real colliders.
	# Slow before each turn so sharp corners don't depend on harness overshoot.
	for i in range(1, path.size()):
		var target := path[i]
		var reached := false
		for frame in 1800:
			if game.mode == "solved": reached = true; break
			var p: Vector3 = game.player.position
			var delta := Vector2(target.x-p.x,target.z-p.z)
			if delta.length() < 0.12 and absf(target.y-p.y) < 0.55:
				reached = true; break
			var speed := 2.8 if recording else 7.2
			game.player.qa_direction = delta.normalized() * minf(1,delta.length()*4/speed)
			await get_tree().physics_frame
			if game.falls != original_falls: break
		game.player.qa_direction = Vector2.ZERO
		if not reached:
			check(false, "%s waypoint %d failed; player %s target %s falls %d" % [description,i,str(game.player.position),str(target),game.falls-original_falls])
			return false
	await frames(12)
	check(game.falls == original_falls, description + " traversable without a fall")
	traversals += 1
	return true

func walk_to_exit(path: Array[Vector3], description: String) -> void:
	var route := path.duplicate()
	route.append(game.world.gate.position)
	await walk(route, description)
	await frames(4)
	check(game.mode == "solved", description + " finishes only through open exit")

func record_on_board(path: Array[Vector3], description: String) -> void:
	game.start_drawing()
	var route: Array[Vector3] = []
	for p in path: route.append(PuzzleSpec.BOARD+PuzzleSpec.unproject(p,game.room,game.stage))
	await walk(route,description,true)
	check(game.publish(),description+" publication: "+game.toast_message)
	await frames(170 if game.room == 0 else 12)

func run() -> void:
	game.sound.muted = true
	await frames(3)
	print("QA: geometry and counterexamples")
	var balance := PuzzleFixtures.balance()
	check(PuzzleRules.length_of(balance) <= 85, "counterweight solution within ink budget")
	check(PuzzleRules.moment(balance) >= 115, "counterweight loop raises exit")
	check(not PuzzleRules.blocked(PuzzleRules.settled(balance),PuzzleSpec.walls(0),true), "raised drawing clears arch including headroom")
	var direct: Array[Vector3] = [Vector3.ZERO,Vector3(5,0,-9),Vector3(5,0,-17),Vector3(0,0,-24)]
	check(PuzzleRules.angle_for(direct) < 0, "direct route drops instead of raising exit")
	check(PuzzleRules.light_state(PuzzleFixtures.flat_archive()) == [true,true,false], "low archive crossing shades forbidden tree")
	check(PuzzleRules.light_state(PuzzleFixtures.archive()) == [true,true,true], "high archive crossing preserves tree light")
	check(PuzzleRules.blocked(PuzzleFixtures.copy(false),PuzzleSpec.walls(4),true), "short repair enlarged into pillar is rejected")
	check(not PuzzleRules.blocked(PuzzleFixtures.copy(),PuzzleSpec.walls(4),true), "bent repair copy clears pillar, low wall and ceiling")
	check(PuzzleRules.decode([[1,2]]) .is_empty(), "invalid saved coordinates rejected")

	print("QA: 1 counterweight and exit traversal")
	await open(0)
	await record_on_board(balance,"counterweight recorded from physical footsteps")
	check(game.objective_met(), "gantry mechanically settles at raised stop")
	var crossing: Array[Vector3] = []
	for p in direct: crossing.append(p.rotated(Vector3.RIGHT,deg_to_rad(15)))
	await walk_to_exit(crossing,"counterweight bridge")

	print("QA: 2 courier support, physical erasure, second route")
	await open(1)
	check(await publish_path(PuzzleFixtures.delivery()), "publish A-to-B delivery route")
	game.interact()
	await frames(1200)
	check(game.ball_state == "held", "courier follows actual ink into alcove")
	check(not game.objective_met(), "supported courier does not activate plate")
	var delivery := PuzzleFixtures.delivery()
	delivery.append(Vector3(14,0,-21.5))
	await walk(delivery,"delivery balcony")
	check(game.b_reached, "physical arrival enables balcony printer")
	var saved: Dictionary = game.snapshot()
	game.restore_notebook(saved); game.set_mode("play"); game.player.qa_mode = true
	await frames(20)
	check(game.b_reached and game.ball_state == "held" and game.world.ball.freeze, "save restores balcony access and suspended courier")
	check(await publish_path([Vector3(14,0,-20),Vector3(14,0,-33)],1), "publish B-to-exit replacement")
	game.set_mode("pause")
	var paused_position: Vector3 = game.world.ball.position
	await frames(40)
	check(game.world.ball.position.distance_to(paused_position)<0.001,"pause freezes active falling puzzle objects")
	game.set_mode("play")
	await frames(180)
	check(game.ball_state == "plate", "removing real collider drops rigid body onto lower plate")
	check(game.world.ball.position.y < -3, "courier physically reaches lower floor")
	await walk_to_exit([Vector3(14,0,-20),Vector3(14,0,-33)],"erasure exit bridge")

	print("QA: 3 height recorded by walking actual model ramps")
	await open(2)
	check(await publish_path(PuzzleFixtures.flat_archive()), "publish plausible wrong flat solution")
	check(not game.objective_met(), "wrong shadow keeps exit closed")
	game.start_drawing()
	var board_route: Array[Vector3] = []
	for p in PuzzleFixtures.archive(): board_route.append(PuzzleSpec.BOARD + p/2.5)
	await walk(board_route,"archive recording ramps",true)
	var max_height := 0.0
	for p in game.points: max_height = maxf(max_height,p.y)
	check(max_height > 2.2,"recording captures walked elevation")
	FileAccess.open("res://tests/archive_recording.json",FileAccess.WRITE).store_string(JSON.stringify(PuzzleRules.encode(game.projected_route())))
	check(game.publish(),"publish physically recorded archive drawing: " + game.toast_message)
	await frames(25)
	check(game.objective_met(), "recorded arch achieves all three light requirements")
	await walk_to_exit(PuzzleFixtures.archive(),"archive raised crossing")

	print("QA: 4 chronology, actual falling weights, rewind")
	await open(3)
	check(await publish_path(PuzzleFixtures.order(false)),"publish wrong construction order")
	game.print_auto = true
	await frames(1200)
	check(not game.print_failure.is_empty() and not game.caught[0],"early release physically loses weight A")
	game.rewind_printer()
	check(game.world.weights[0].freeze and game.print_failure.is_empty(),"rewind restores suspended weights and clears failure")
	await record_on_board(PuzzleFixtures.order(),"ordered construction recorded from physical footsteps")
	game.print_auto = true
	for i in 8000:
		await get_tree().physics_frame
		if not game.printing: break
	check(game.print_failure.is_empty(),"ordered printer passes shutter: " + game.print_failure)
	check(game.caught == [true,true],"both physical weights rest on preexisting catchers")
	check(game.objective_met(),"complete ordered construction opens exit")
	var finished: Dictionary = game.snapshot()
	game.restore_notebook(finished); game.set_mode("play"); game.player.qa_mode = true
	await frames(20)
	check(game.objective_met() and game.world.door_body.collision_layer == 0,"save restores printed bridge, catches and open shutter")
	var through: Array[Vector3] = [Vector3.ZERO,Vector3(0,0,-4),Vector3(0,0,-8),Vector3(6,0,-12),Vector3(6,0,-17),Vector3(9,0,-21),Vector3(0,0,-21),Vector3(0,0,-28)]
	await walk_to_exit(through,"ordered house crossing")

	print("QA: 5 recursive physical recording, replacement and copy")
	await open(4)
	check(await publish_path(PuzzleFixtures.repair()),"publish bent temporary repair")
	game.start_model_record()
	await walk(PuzzleFixtures.model(),"recording permanent model plus own ink",true)
	check(game.points.size() > 100,"model recording contains actual footsteps")
	FileAccess.open("res://tests/model_recording.json",FileAccess.WRITE).store_string(JSON.stringify(PuzzleRules.encode(game.projected_route())))
	check(game.publish(),"publish recursive copy from permanent ground: " + game.toast_message)
	await frames(20)
	check(game.published_stage == 1 and game.ribbon.path[0].x > 25,"new copy replaces temporary repair")
	await walk_to_exit(PuzzleFixtures.copy(),"enlarged recursive bridge")
	check(game.solved_rooms.size() == 5,"all five distinct rooms completed")

	var result := {"passed_assertions":passed,"traversals":traversals,"failures":failures,"notes":report}
	var file := FileAccess.open("res://tests/qa_results.json",FileAccess.WRITE)
	file.store_string(JSON.stringify(result,"\t")); file.close()
	print("QA COMPLETE: ",passed," assertions; ",traversals," traversals; ",failures.size()," failures")
	get_tree().quit(0 if failures.is_empty() else 1)
