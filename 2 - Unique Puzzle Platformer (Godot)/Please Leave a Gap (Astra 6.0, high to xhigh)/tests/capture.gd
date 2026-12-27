extends SceneTree

func _initialize() -> void: call_deferred("capture")

func picture(name_: String) -> void:
	for i in 15: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://docs/"+name_+".png")

func capture() -> void:
	var game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	game.save_disabled = true
	await picture("title")
	for index in 5:
		game.load_room(index); game.set_mode("play")
		game.start_drawing()
		var paths := [PuzzleFixtures.balance(),PuzzleFixtures.delivery(),PuzzleFixtures.archive(),PuzzleFixtures.order(),PuzzleFixtures.repair()]
		game.points.clear()
		for p: Vector3 in paths[index]: game.points.append(PuzzleSpec.unproject(p,index,0))
		game.publish()
		if index == 0:
			for i in 165: await physics_frame
		if index == 3:
			game.print_auto = true
			for i in 4000:
				await physics_frame
				if not game.printing: break
		game.overview = true; game.camera_snap = true; game.toast_timer = 0
		await picture("room_%d"%(index+1))
	game.load_room(2); game.set_mode("play"); game.start_drawing(); game.toast_timer = 0
	await picture("workshop")
	quit()
