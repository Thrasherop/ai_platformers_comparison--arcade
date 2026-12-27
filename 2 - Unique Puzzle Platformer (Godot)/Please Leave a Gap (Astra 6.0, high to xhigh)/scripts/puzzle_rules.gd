class_name PuzzleRules
extends RefCounted

static func length_of(path: Array[Vector3]) -> float:
	var total := 0.0
	for i in range(1, path.size()): total += path[i - 1].distance_to(path[i])
	return total

static func sampled(path: Array[Vector3], spacing := 0.3) -> Array[Vector3]:
	var output: Array[Vector3] = []
	if path.is_empty(): return output
	output.append(path[0])
	for i in range(1, path.size()):
		var n := maxi(1, ceili(path[i - 1].distance_to(path[i]) / spacing))
		for j in range(1, n + 1): output.append(path[i - 1].lerp(path[i], float(j) / n))
	return output

static func moment(path: Array[Vector3]) -> float:
	# Union of occupied ribbon cells: repeated scribbles cannot create mass.
	var occupied: Dictionary = {}
	for p in sampled(path, 0.18):
		var key := Vector2i(roundi(p.x / 0.45), roundi(p.z / 0.45))
		occupied[key] = true
	var result := 0.0
	for key: Vector2i in occupied: result += float(key.y) * 0.45 * 0.45
	return result

static func angle_for(path: Array[Vector3]) -> float:
	var torque := moment(path)
	return deg_to_rad(15 if torque >= 115 else (0 if torque >= 0 else -12))

static func settled(path: Array[Vector3]) -> Array[Vector3]:
	var output: Array[Vector3] = []
	var angle := angle_for(path)
	for p in path: output.append(p.rotated(Vector3.RIGHT, angle))
	return output

static func box_hit(a: Vector3, b: Vector3, center: Vector3, half: Vector3) -> bool:
	var start := a - center
	var dir := b - a
	var low := 0.0
	var high := 1.0
	for axis in 3:
		if absf(dir[axis]) < 0.00001:
			if absf(start[axis]) > half[axis]: return false
		else:
			var t1 := (-half[axis] - start[axis]) / dir[axis]
			var t2 := (half[axis] - start[axis]) / dir[axis]
			low = maxf(low, minf(t1, t2))
			high = minf(high, maxf(t1, t2))
			if low > high: return false
	return true

static func blocked(path: Array[Vector3], walls: Array[Dictionary], clearance := false) -> bool:
	for i in range(1, path.size()):
		for wall in walls:
			var extent: Vector3 = wall.size * 0.5 + Vector3(0.75, 0.12, 0.75)
			var center: Vector3 = wall.center
			if clearance:
				extent.y += 0.85
				center.y -= 0.85
			if box_hit(path[i - 1], path[i], center, extent): return true
	return false

static func ribbon_blocks_ray(path: Array[Vector3], a: Vector3, b: Vector3, width := 1.8) -> bool:
	for i in range(1, path.size()):
		var u := path[i - 1]
		var v := path[i]
		if u.distance_to(v) < 0.005: continue
		if absf((v-u).normalized().dot(Vector3.UP)) > 0.99: continue
		var basis := Basis.looking_at((v - u).normalized(), Vector3.UP)
		var center := (u + v) * 0.5 - Vector3(0, 0.10, 0)
		var inverse := basis.inverse()
		if box_hit(inverse * (a - center), inverse * (b - center), Vector3.ZERO, Vector3(width * 0.5, 0.10, u.distance_to(v) * 0.5 + 0.045)): return true
	for i in path.size():
		if not round_join(path,i): continue
		if absf(b.y-a.y) < 0.00001: continue
		var t := (path[i].y-a.y)/(b.y-a.y)
		if t < 0 or t > 1: continue
		var hit := a.lerp(b,t)-path[i]
		if Vector2(hit.x,hit.z).length() < width*0.5*cos(PI/16): return true
	return false

static func round_join(path: Array[Vector3], i: int) -> bool:
	if path.size() < 2: return false
	# Open ends must join ramps without extending a flat overhang over them.
	if i == 0 or i == path.size()-1: return false
	var before := path[i]-path[i-1]
	var after := path[i+1]-path[i]
	return absf(before.y)<0.01 and absf(after.y)<0.01 and before.normalized().dot(after.normalized())<0.97

static func light_state(path: Array[Vector3]) -> Array[bool]:
	var a := ribbon_blocks_ray(path, Vector3(-5, 12, -8), Vector3(-5, -2, -8))
	var b := ribbon_blocks_ray(path, Vector3(5, 12, -20), Vector3(5, -2, -20))
	var clear := true
	for x in [-1.6, -0.8, 0.0, 0.8, 1.6]:
		if ribbon_blocks_ray(path, Vector3(0, 4, -14), Vector3(x, -2, -14)): clear = false
	return [a, b, clear]

static func supports(path: Array[Vector3], point: Vector3) -> bool:
	return ribbon_blocks_ray(path, point + Vector3(0, 1, 0), point - Vector3(0, 0.35, 0))

static func encode(path: Array[Vector3]) -> Array:
	var output: Array = []
	for p in path: output.append([p.x, p.y, p.z])
	return output

static func decode(value: Variant) -> Array[Vector3]:
	var output: Array[Vector3] = []
	if not value is Array or value.size() > 3000: return output
	for p in value:
		if not p is Array or p.size() != 3: return []
		var v := Vector3(float(p[0]), float(p[1]), float(p[2]))
		if not v.is_finite() or v.length() > 500: return []
		output.append(v)
	return output
