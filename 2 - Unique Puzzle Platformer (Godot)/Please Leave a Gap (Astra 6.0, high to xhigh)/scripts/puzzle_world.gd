class_name PuzzleWorld
extends Node3D

var index := 0
var cream: StandardMaterial3D
var dark: StandardMaterial3D
var stone: StandardMaterial3D
var mint: StandardMaterial3D
var gold: StandardMaterial3D
var coral: StandardMaterial3D
var gate: Node3D
var gate_body: StaticBody3D
var door: Node3D
var door_body: StaticBody3D
var goal: Vector3
var ball: RigidBody3D
var weights: Array[RigidBody3D] = []
var lamps: Array[Node3D] = []
var receivers: Array[MeshInstance3D] = []
var board_end: Node3D
var pointer: Node3D
var balls_origin: Array[Vector3] = []
var permanent: Array[Node3D] = []

func build(room: int) -> void:
	index = room
	cream = mat(Color("ecdfc5"))
	dark = mat(Color("25434c"))
	stone = mat(PuzzleSpec.COLORS[room])
	mint = mat(Color("8ed9bd"), true)
	gold = mat(Color("eec079"), true)
	coral = mat(Color("ee927d"), true)
	build_board()
	box(Vector3(-13, -0.6, 5), Vector3(28, 1.2, 5), stone, true)
	var launch := PuzzleSpec.origin(room, 0)
	if room == 4: launch = Vector3.ZERO
	dock(launch, "DEPARTURE", 5.0, false)
	goal = PuzzleSpec.final_goal(room)
	dock(goal, "EXIT", 6.0)
	gate = Node3D.new()
	gate.position = goal + Vector3(0, 0, -3.7)
	add_child(gate)
	for x in [-1.6, 1.6]: part(gate, Vector3(x, 1.6, 0), Vector3(0.25, 3.2, 0.32), dark)
	part(gate, Vector3(0, 3.15, 0), Vector3(3.4, 0.22, 0.32), dark)
	gate_body = solid_part(gate, Vector3(0, 1.45, 0), Vector3(2.9, 2.9, 0.16), coral)
	label("FILE THIS REQUEST", goal + Vector3(0, 4, -3.7), 25)
	for wall in PuzzleSpec.walls(room):
		box(wall.center, wall.size, dark, true)
		box(wall.center + Vector3(0, wall.size.y * 0.5 + 0.1, 0), Vector3(wall.size.x + 0.15, 0.20, wall.size.z + 0.3), stone)
	match room:
		0: build_balance()
		1: build_erase()
		2: build_archive()
		3: build_order()
		4: build_model()
	build_backdrop()

func build_board() -> void:
	var o := PuzzleSpec.BOARD
	box(o + Vector3(0, -0.65, -2.5), Vector3(17, 1.3, 21), stone, true)
	box(o + Vector3(0, 0.015, -2.5), Vector3(15.6, 0.03, 19.6), dark)
	for x in range(-7, 8): box(o + Vector3(x, 0.04, -2.5), Vector3(0.025, 0.015, 19), mat(Color("49646a")))
	for z in range(-12, 8): box(o + Vector3(0, 0.04, z), Vector3(15, 0.015, 0.025), mat(Color("49646a")))
	cylinder(o + Vector3(0, 0.08, 0), 0.46, 0.10, mint)
	label("WALK A LINE INTO THE WORLD", o + Vector3(0, 3.2, -12), 32)
	label("SURVEY / %02d" % (index + 1), o + Vector3(-6, 0.1, 5), 30, Vector3(-90, 0, 0))
	board_end = Node3D.new()
	add_child(board_end)
	var mesh := cylinder(Vector3.ZERO, 0.42, 0.12, gold)
	remove_child(mesh)
	board_end.add_child(mesh)
	board_end.position = o + PuzzleSpec.unproject(PuzzleSpec.endpoint(index, 0), index, 0) + Vector3(0, 0.1, 0)
	for x in [-8.2, 8.2]: box(o + Vector3(x, 0.3, -2.5), Vector3(0.18, 0.6, 21), stone, true)
	for z in [-12.85, 7.85]: box(o + Vector3(0, 0.3, z), Vector3(16.5, 0.6, 0.18), stone, true)
	for x in [-6, 6]:
		cylinder(o + Vector3(x, 0.6, 6), 0.5, 1.2, dark)
		cylinder(o + Vector3(x, 1.22, 6), 0.65, 0.13, mint)
	if index == 2:
		var upper: Array[Vector3] = [Vector3(-3.5, 0.04, -3.2), Vector3(-3.5, 2.4, -6.2), Vector3(-3.5, 2.4, -7.2), Vector3(0, 2.4, -5.6), Vector3(3.5, 2.4, -7.2), Vector3(3.5, 2.4, -8.2), Vector3(3.5, 0.04, -11.2)]
		var elevated: Array[Vector3] = []
		for p in upper: elevated.append(o + p)
		fixed_ribbon(elevated, 1.65, Color("b3cab7"))
		for x in [-3.5, 3.5]:
			box(o + Vector3(x, 1.1, -6.2), Vector3(0.3, 2.2, 0.3), cream)
		label("HEIGHT IS PART OF THE WALK", o + Vector3(0, 3.8, -6.1), 21)

func build_balance() -> void:
	box(Vector3(0, -2.2, 0), Vector3(6, 3.6, 4), stone)
	var axle := cylinder(Vector3(0, -0.20, 0), 0.44, 7.5, gold)
	axle.rotation.z = PI / 2
	pointer = Node3D.new()
	add_child(pointer)
	part(pointer, Vector3(0, -0.30, 0), Vector3(0.38, 0.35, 7), dark)
	for z in [4, 8, 12, 16]:
		label("%dm" % z, Vector3(9, -1, z), 25)
		box(Vector3(9, -1.5, z), Vector3(1.7, 0.04, 0.04), gold)
	label("AXLE", Vector3(-4.5, 1.6, 0), 24)
	label("THE MATERIAL BEHIND YOU COUNTS", Vector3(0, 2.8, 16.5), 26)
	label("SETTLED OPENING", Vector3(5, 9.8, -12), 24)
	for x in [-7, 7]: box(Vector3(x, -3, 8), Vector3(0.25, 14, 0.25), dark)

func build_erase() -> void:
	dock(Vector3(14, 0, -20), "B / BALCONY PRINTER", 6.5)
	label("A / DELIVERY PRINTER", Vector3(0, 4, 2), 22)
	label("F  RELEASE / RECALL", Vector3(0, 3.7, -2), 22)
	label("TEMPORARY FLOOR REQUESTED", Vector3(8, 3.5, -16), 21)
	box(Vector3(8, 1.5, -17.35), Vector3(3.3, 3.0, 0.25), stone, true)
	box(Vector3(6.5, 1.4, -16), Vector3(0.20, 2.8, 2.7), stone, true)
	box(Vector3(8, -4.6, -16), Vector3(4.6, 1.2, 4.6), stone, true)
	cylinder(Vector3(8, -3.97, -16), 1.12, 0.07, gold)
	label("THE LOCK / BELOW", Vector3(8, -2.3, -15), 22)
	for x in [6.0, 10.0]: box(Vector3(x, -1.8, -17.6), Vector3(0.12, 10, 0.12), dark)
	ball = make_ball(Vector3(0, 2.6, 0))
	balls_origin.append(ball.position)
	# Only visual groove guides; the route itself supplies its support.
	cylinder(Vector3(0, 2.0, 0), 0.7, 0.10, gold)

func build_archive() -> void:
	var positions := [Vector3(-5, -2, -8), Vector3(5, -2, -20), Vector3(0, -2, -14)]
	var sources := [Vector3(-5, 12, -8), Vector3(5, 12, -20), Vector3(0, 4, -14)]
	for i in 3:
		var p: Vector3 = positions[i]
		box(p - Vector3(0, 0.65, 0), Vector3(3.5, 1.3, 3), stone)
		var receiver := cylinder(p + Vector3(0, 0.05, 0), 1.35, 0.07, gold)
		receivers.append(receiver)
		if i < 2:
			for j in 3: box(p + Vector3((j-1)*0.8, 0.4, 0), Vector3(0.6, 0.75, 0.7), dark)
		else:
			box(p + Vector3(0, 1, 0), Vector3(0.18, 2, 0.18), stone)
			for j in 4:
				var leaf := box(p + Vector3(sin(j*1.8)*0.5, 1.5+j*0.15, cos(j*1.8)*0.5), Vector3(0.8, 0.14, 0.6), mat(Color("69937a")))
				leaf.rotation.z = j*0.2
		var lamp := cylinder(sources[i], 0.6, 0.24, gold)
		lamps.append(lamp)
		beam(sources[i], p, 0.035, Color(0.97, 0.80, 0.40, 0.6))
		var light := SpotLight3D.new()
		light.position = sources[i] - Vector3(0, 0.15, 0)
		light.rotation_degrees.x = -90
		light.light_color = Color("ffe3ad")
		light.light_energy = 0.5
		light.spot_range = 17
		light.spot_angle = 18
		light.shadow_enabled = true
		add_child(light)
		label(["A / SHADE", "B / SHADE", "TREE / KEEP LIT"][i], p + Vector3(0, 3, 1.0), 21)
		box(sources[i] + Vector3(2.2, -5, 0), Vector3(0.12, 11, 0.12), dark)
	for x in [-1.6, -0.8, 0.8, 1.6]: beam(sources[2], positions[2] + Vector3(x, 0, 0), 0.016, Color(0.97, 0.8, 0.4, 0.35))
	label("A LOW LAMP / A HIGH CEILING", Vector3(0, 13.5, -16), 27)

func build_order() -> void:
	for i in 2:
		var p := Vector3(-8, 0, -8) if i == 0 else Vector3(9, 0, -21)
		var trigger := Vector3(0, 0, -8) if i == 0 else Vector3(0, 0, -21)
		weights.append(make_ball(p + Vector3(0, 3.7, 0)))
		balls_origin.append(p + Vector3(0, 3.7, 0))
		beam(p + Vector3(0, 4.2, 0), p + Vector3(0, 8, 0), 0.06, Color("dcb377"))
		box(p + Vector3(0, 8, 0), Vector3(5, 0.3, 0.5), dark)
		cylinder(trigger + Vector3(0, -0.25, 0), 0.9, 0.18, coral)
		cylinder(p + Vector3(0, -0.35, 0), 0.85, 0.06, gold)
		label(("A" if i == 0 else "B") + " / CATCH", p + Vector3(0, 1.4, -0.6), 24)
		label(("A" if i == 0 else "B") + " / RELEASE", trigger + Vector3(0, 1.8, 0), 22)
		beam(p + Vector3(0, -1, 0), Vector3(6, -1, -14) if i == 0 else goal - Vector3(0, 1, 0), 0.07, Color("dfbb79"))
	door = Node3D.new()
	door.position = Vector3(6, 0, -14)
	add_child(door)
	door_body = solid_part(door, Vector3(0, 2, 0), Vector3(4, 4, 0.65), stone)
	for y in range(1, 4): part(door, Vector3(0, y, 0.36), Vector3(3.5, 0.08, 0.05), gold)
	label("A OPENS THE SHUTTER", Vector3(6, 5.2, -14), 22)

func build_model() -> void:
	var up: Array[Vector3] = [Vector3(0, 0, 0), Vector3(-4, 0, -2), Vector3(-4, 2.5, -8)]
	var down: Array[Vector3] = [Vector3(4, 2.5, -14), Vector3(6, 0, -20), Vector3(6, 0, -22)]
	fixed_ribbon(up, 2.4, Color("a6b9b7"))
	fixed_ribbon(down, 2.4, Color("a6b9b7"))
	dock(Vector3(6, 0, -22), "PUBLISH FROM HERE", 4)
	dock(Vector3(30, 0, 0), "THE ENLARGED COPY", 5, false)
	for p: Vector3 in [Vector3(-4, 2.5, -8), Vector3(4, 2.5, -14)]:
		box(p - Vector3(0, 3.5, 0), Vector3(2, 6.7, 2), dark)
		cylinder(p + Vector3(0, 0.025, 0), 0.6, 0.04, gold)
	label("THE REHEARSAL / WALK TO RECORD", Vector3(-3, 5.3, -10), 26)
	label("THE WORLD / 1.7 ×", Vector3(35, 8, -7), 28)
	label("F  RECORD THE REPAIRED MODEL", Vector3(0, 2.6, 0), 21)
	# Ghost footprint on the workshop is a clue to the future copy's pillar.
	var p := PuzzleSpec.BOARD + Vector3(1.6, 0.08, -1.2)
	box(p, Vector3(0.95, 0.06, 0.85), coral)
	label("FUTURE PILLAR", p + Vector3(0, 1.1, 0), 18)

func build_backdrop() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 936 + index * 177
	for i in 20:
		var angle := float(i) / 20 * TAU
		var pos := Vector3(cos(angle)*55 + 2, -11, sin(angle)*44 - 10)
		var height := rng.randf_range(8, 21)
		box(pos + Vector3(0, height*0.5, 0), Vector3(5, height, 5), stone)
		box(pos + Vector3(0, height+0.1, 0), Vector3(5.5, 0.3, 5.5), cream)
		for j in 3:
			box(pos + Vector3((j-1)*1.3, height*0.6, 2.52), Vector3(0.7, 1.6, 0.04), dark)
		if index == 0:
			cylinder(pos + Vector3(0, height+1, 0), 1.3, 1.6, dark)
		elif index == 2:
			for k in 3: box(pos + Vector3(k-1, height+1, 0), Vector3(0.12, 2, 0.12), gold)
		elif index == 4:
			for x in [-1.5, 1.5]: box(pos + Vector3(x, height+1.6, 0), Vector3(0.25, 3.2, 0.25), cream)
			box(pos + Vector3(0, height+3.2, 0), Vector3(3.3, 0.25, 0.25), cream)
	box(Vector3(0, -17, -10), Vector3(250, 0.2, 230), mat(PuzzleSpec.COLORS[index].darkened(0.23)))

func dock(at: Vector3, text: String, width := 6.0, behind := true) -> void:
	var pos := at + Vector3(0, 0, -2.7 if behind else 1.7)
	box(pos - Vector3(0, 0.7, 0), Vector3(width, 1.4, 5.4), stone, true)
	box(pos + Vector3(0, 0.015, 0), Vector3(width-0.1, 0.03, 5.3), cream)
	if behind:
		fixed_ribbon([at + Vector3(0, -0.16, 0.7), at + Vector3(0, 0, -0.3)], minf(width, 3.8), Color("e0d2b7"))
	cylinder(pos + Vector3(0, 0.07, 0), 0.65, 0.08, mint)
	label(text, pos + Vector3(0, 0.12, 1), 22, Vector3(-90, 0, 0))

func make_ball(pos: Vector3) -> RigidBody3D:
	var b := RigidBody3D.new()
	b.position = pos
	b.collision_layer = 4
	b.collision_mask = 1
	b.freeze = true
	b.continuous_cd = true
	var physics := PhysicsMaterial.new()
	physics.friction = 1
	physics.bounce = 0
	b.physics_material_override = physics
	var shape := SphereShape3D.new()
	shape.radius = 0.40
	var collider := CollisionShape3D.new()
	collider.shape = shape
	b.add_child(collider)
	var mesh := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 0.40
	sphere.height = 0.8
	mesh.mesh = sphere
	mesh.material_override = mat(Color("d7a258"))
	b.add_child(mesh)
	add_child(b)
	return b

func set_gate(open: bool) -> void:
	gate_body.visible = not open
	gate_body.collision_layer = 0 if open else 1

func set_door(open: bool) -> void:
	if not is_instance_valid(door): return
	door.position.y = 5 if open else 0
	door_body.collision_layer = 0 if open else 1

func mat(color: Color, unshaded := false) -> StandardMaterial3D:
	var m := Surveyor.mat(color)
	if unshaded: m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return m

func box(pos: Vector3, size_: Vector3, material: Material, collision := false) -> MeshInstance3D:
	if collision:
		var b := solid_part(self, pos, size_, material)
		return b.get_child(0) as MeshInstance3D
	return part(self, pos, size_, material)

func part(parent: Node3D, pos: Vector3, size_: Vector3, material: Material) -> MeshInstance3D:
	return Surveyor.piece(parent, pos, size_, material)

func solid_part(parent: Node3D, pos: Vector3, size_: Vector3, material: Material) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.position = pos
	parent.add_child(b)
	part(b, Vector3.ZERO, size_, material)
	var shape := BoxShape3D.new()
	shape.size = size_
	var c := CollisionShape3D.new()
	c.shape = shape
	b.add_child(c)
	return b

func cylinder(pos: Vector3, radius: float, height: float, material: Material) -> MeshInstance3D:
	var mesh := MeshInstance3D.new()
	var shape := CylinderMesh.new()
	shape.top_radius = radius
	shape.bottom_radius = radius
	shape.height = height
	shape.radial_segments = 24
	mesh.mesh = shape
	mesh.material_override = material
	mesh.position = pos
	add_child(mesh)
	return mesh

func beam(a: Vector3, b: Vector3, radius: float, color: Color) -> void:
	var m := cylinder((a+b)*0.5, radius, a.distance_to(b), mat(color, true))
	m.quaternion = Quaternion(Vector3.UP, (b-a).normalized())

func label(text: String, pos: Vector3, size_ := 24, angles := Vector3.ZERO) -> Label3D:
	var l := Label3D.new()
	l.text = text
	l.position = pos
	l.rotation_degrees = angles
	l.font_size = size_
	l.pixel_size = 0.016
	l.modulate = Color("d8eddc")
	l.outline_size = 3
	l.outline_modulate = Color("24434c")
	add_child(l)
	return l

func fixed_ribbon(path: Array[Vector3], width: float, color: Color) -> InkRibbon:
	var r := InkRibbon.new()
	add_child(r)
	r.build(PuzzleRules.sampled(path, 0.7), true, color, width)
	return r
