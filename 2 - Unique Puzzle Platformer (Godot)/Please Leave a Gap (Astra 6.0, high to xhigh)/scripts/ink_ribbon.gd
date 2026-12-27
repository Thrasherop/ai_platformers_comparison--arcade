class_name InkRibbon
extends Node3D

var path: Array[Vector3] = []
var body: StaticBody3D

func build(route: Array[Vector3], solid := true, color := Color("ec917b"), width := 1.8) -> void:
	path = route.duplicate()
	if path.size() < 2: return
	body = StaticBody3D.new()
	body.collision_layer = 1 if solid else 0
	add_child(body)
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var material := Surveyor.mat(color if solid else Color(0.40, 0.91, 0.76, 0.58))
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.vertex_color_use_as_albedo = true
	for i in range(1, path.size()):
		var a := path[i - 1]
		var b := path[i]
		if a.distance_to(b) < 0.005: continue
		var tangent := (b - a).normalized()
		if absf(tangent.dot(Vector3.UP)) > 0.99: continue
		var basis := Basis.looking_at(tangent, Vector3.UP)
		var side := basis.x * width * 0.5
		for p: Vector3 in [a-side, b+side, a+side, a-side, b-side, b+side]:
			surface.set_normal(Vector3.UP)
			surface.set_color(Color.WHITE)
			surface.add_vertex(p)
		for s in [-1, 1]:
			var u: Vector3 = a + side * s
			var v: Vector3 = b + side * s
			for p: Vector3 in [u, v, v-Vector3(0,0.2,0), u, v-Vector3(0,0.2,0), u-Vector3(0,0.2,0)]:
				surface.set_normal(side.normalized() * s)
				surface.set_color(Color(0.66, 0.69, 0.72))
				surface.add_vertex(p)
		for p: Vector3 in [a-side, a+side, b+side, a-side, b+side, b-side]:
			surface.set_normal(Vector3.DOWN)
			surface.set_color(Color(0.66,0.69,0.72))
			surface.add_vertex(p-Vector3(0,0.2,0))
	# Rounded flat turns behave like a pen stroke, including a turnaround at
	# a catcher. They remove fragile millimetre-level endpoint balancing.
	for i in path.size():
		if not PuzzleRules.round_join(path,i): continue
		var center := path[i]
		for j in 16:
			var a := center+Vector3(cos(j*TAU/16),0,sin(j*TAU/16))*width*0.5
			var b := center+Vector3(cos((j+1)*TAU/16),0,sin((j+1)*TAU/16))*width*0.5
			for p: Vector3 in [center,a,b]:
				surface.set_normal(Vector3.UP); surface.set_color(Color.WHITE); surface.add_vertex(p)
			for p: Vector3 in [center,a,b]:
				surface.set_normal(Vector3.DOWN); surface.set_color(Color(0.66,0.69,0.72)); surface.add_vertex(p-Vector3(0,0.2,0))
			for p: Vector3 in [a,b,b-Vector3(0,0.2,0),a,b-Vector3(0,0.2,0),a-Vector3(0,0.2,0)]:
				surface.set_normal((a-center).normalized()); surface.set_color(Color(0.66,0.69,0.72)); surface.add_vertex(p)
	var mesh := MeshInstance3D.new()
	mesh.mesh = surface.commit()
	mesh.material_override = material
	add_child(mesh)
	if solid and mesh.mesh != null:
		# Continuous triangles have no internal box end-caps to catch the capsule
		# at changes of slope. Rendering and collision share the same surface.
		var shape := ConcavePolygonShape3D.new()
		shape.set_faces(mesh.mesh.get_faces())
		shape.backface_collision = true
		var collision := CollisionShape3D.new()
		collision.shape = shape
		body.add_child(collision)

func retire() -> void:
	if is_instance_valid(body): body.collision_layer = 0
	get_parent().remove_child(self)
	queue_free()
