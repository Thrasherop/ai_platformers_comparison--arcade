class_name InkLine
extends Node3D
## A flight path that has dried. Remembers how fast it was drawn at every point.

var pts := PackedVector3Array()
var spd := PackedFloat32Array()
var cum := PackedFloat32Array()
var length := 0.0
var anchor: Plat = null              ## the boat it was drawn from, if any
var xfs: Array[Transform3D] = [Transform3D.IDENTITY]   ## [0] original, others are carbon copies
var kind := "ink"
var mats: Array[ShaderMaterial] = []
var meshes: Array[MeshInstance3D] = []
var age := 0.0
var glow := 0.0
var fell := 0.0                      ## the fastest you fell while drawing it: how hard it throws
var high := -1e9                     ## its highest point, local

func setup(p: PackedVector3Array, s: PackedFloat32Array, a: Plat, k: String, copies: Array, visual: bool) -> void:
	pts = p; spd = s; anchor = a; kind = k
	for c in copies: xfs.append(c)
	cum.resize(pts.size())
	var L := 0.0
	for i in pts.size():
		if i > 0: L += pts[i].distance_to(pts[i - 1])
		cum[i] = L
		high = maxf(high, pts[i].y)
		if i > 0 and L - cum[i - 1] > 1e-4: fell = maxf(fell, spd[i] * (pts[i - 1].y - pts[i].y) / (L - cum[i - 1]))
	length = L
	top_level = true
	if visual:
		var m := build_tube(pts, spd, cum, 7, 1.0)
		for i in xfs.size():
			var mi := MeshInstance3D.new()
			mi.mesh = m
			mi.top_level = true
			mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
			var mat := ShaderMaterial.new()
			mat.shader = preload("res://shaders/ink.gdshader")
			mat.set_shader_parameter("col", Look.cross_col if kind == "cross" else (Look.ink_col if i == 0 else Look.copy_col))
			mat.set_shader_parameter("emit", Look.ink_emit)
			mat.set_shader_parameter("total", length)
			mi.material_override = mat
			add_child(mi)
			mats.append(mat); meshes.append(mi)
		_place()

func tint(c: Color) -> void:
	for m in mats: m.set_shader_parameter("col", c)

func _place() -> void:
	var o := anchor.global_position if anchor and is_instance_valid(anchor) else Vector3.ZERO
	for i in meshes.size():
		meshes[i].global_transform = xfs[i] * Transform3D(Basis.IDENTITY, o)

func _process(dt: float) -> void:
	if meshes.is_empty(): return
	age += dt
	if anchor: _place()
	for m in mats:
		m.set_shader_parameter("age", age)
		m.set_shader_parameter("glow", glow)

func offset() -> Vector3:
	return anchor.global_position if anchor else Vector3.ZERO

func anchor_vel() -> Vector3:
	return anchor.vel if anchor else Vector3.ZERO

func _idx(s: float) -> int:
	var i := cum.bsearch(s)
	return clampi(i, 1, cum.size() - 1)

func pos_at(s: float, xi: int) -> Vector3:
	var i := _idx(s)
	var d := cum[i] - cum[i - 1]
	var f := 0.0 if d < 1e-5 else clampf((s - cum[i - 1]) / d, 0.0, 1.0)
	return xfs[xi] * (pts[i - 1].lerp(pts[i], f) + offset())

func tan_at(s: float, xi: int) -> Vector3:
	var i := _idx(s)
	var t := pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 2, 0)]
	return (xfs[xi].basis * t).normalized()

func spd_at(s: float) -> float:
	var i := _idx(s)
	var d := cum[i] - cum[i - 1]
	var f := 0.0 if d < 1e-5 else clampf((s - cum[i - 1]) / d, 0.0, 1.0)
	return lerpf(spd[i - 1], spd[i], f)

## Going from s in direction d: where the climb tops out (-1 if it isn't one), and the fastest it was drawn, vertically.
func climb(s: float, d: float, xi: int) -> Dictionary:
	var y0 := pos_at(s, xi).y
	var best := y0; var top := s; var v := 0.0; var vb := 0.0; var q := s
	while true:
		v = maxf(v, spd_at(q) * absf(tan_at(q, xi).y))
		var y := pos_at(q, xi).y
		if y > best + 0.001: best = y; top = q; vb = v
		elif y < best - 0.3: break
		if q <= 0.0 and d < 0.0 or q >= length and d > 0.0: break
		q = clampf(q + d * 0.15, 0.0, length)
	if best - y0 <= 0.35:
		# caught at the very top of a line somebody really fell along: that still counts as the top
		var crest: bool = fell > 6.0 and xfs[xi].origin.y + high + offset().y - y0 < 1.3
		return {"top": s if crest else -1.0, "v": fell}
	return {"top": top, "v": maxf(vb, fell)}

## Closest point: {d, s, xi}
func nearest(w: Vector3, skip := -1) -> Dictionary:
	var best := {"d": 1e9, "s": 0.0, "xi": 0}
	for xi in xfs.size():
		if xi == skip: continue
		var q: Vector3 = xfs[xi].affine_inverse() * w - offset()
		for i in range(1, pts.size()):
			var c := Geometry3D.get_closest_point_to_segment(q, pts[i - 1], pts[i])
			var d := c.distance_to(q)
			if d < best.d:
				best.d = d
				best.s = cum[i - 1] + c.distance_to(pts[i - 1])
				best.xi = xi
	return best

## Calligraphic tube: thick when slow, thin when fast.
static func build_tube(p: PackedVector3Array, s: PackedFloat32Array, c: PackedFloat32Array, sides: int, thick: float) -> ArrayMesh:
	var n := p.size()
	var V := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var R := PackedVector2Array(); var I := PackedInt32Array()
	if n < 2: return ArrayMesh.new()
	V.resize(n * sides); N.resize(n * sides); U.resize(n * sides); R.resize(n * sides)
	var side := Vector3.RIGHT
	for i in n:
		var t := (p[mini(i + 1, n - 1)] - p[maxi(i - 1, 0)])
		t = t.normalized() if t.length_squared() > 1e-8 else Vector3.UP
		side = (side - t * side.dot(t))
		if side.length_squared() < 1e-4: side = t.cross(Vector3.FORWARD if absf(t.z) < .9 else Vector3.RIGHT)
		side = side.normalized()
		var up := t.cross(side)
		var r := lerpf(0.21, 0.085, clampf(s[i] / 30.0, 0.0, 1.0)) * thick
		var e := minf(c[i], c[n - 1] - c[i])
		r *= clampf(0.35 + e * 1.2, 0.0, 1.0)
		for j in sides:
			var a := TAU * j / sides
			var d := side * cos(a) + up * sin(a)
			V[i * sides + j] = p[i] + d * r
			N[i * sides + j] = d
			U[i * sides + j] = Vector2(c[i], float(j) / sides)
			R[i * sides + j] = Vector2(r, 0)
	for i in n - 1:
		for j in sides:
			var a := i * sides + j
			var b := i * sides + (j + 1) % sides
			I.append_array([a, a + sides, b, b, a + sides, b + sides])
	var arr := []; arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = V; arr[Mesh.ARRAY_NORMAL] = N; arr[Mesh.ARRAY_TEX_UV] = U; arr[Mesh.ARRAY_TEX_UV2] = R; arr[Mesh.ARRAY_INDEX] = I
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m
