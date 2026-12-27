class_name LightSystem
extends Node
## Decides which light owns the player's shadow, whether the player is lit,
## and where the shadow lands (5-ray "wide shadow" projection).

const L_WORLD := 1
const L_PLAYER := 2
const L_CLOTH := 4
const L_GRATE := 8
const L_CLOUD := 16
const L_HAZARD := 32
const L_TRIGGER := 64
const L_CAMERA := 128        # Book II: invisible walls only the camera bumps into

const LIGHT_MASK := L_WORLD | L_CLOUD           # what blocks light
const SHADOW_MASK := L_WORLD | L_CLOTH | L_HAZARD  # what catches a shadow
const BODY_MASK := L_WORLD | L_CLOTH | L_GRATE | L_HAZARD

const MAX_RANGE := 42.0
const SHADOW_WIDTH := 0.3
const MIN_CAST_DIST := 0.9
const FLOOR_NORMAL := 0.6

# Sun (directional). sun_dir is the direction light TRAVELS.
var sun_dir := Vector3(0, -1, 0)
var sun_enabled := true
var sun_strength := 1.0

var player_radius := 0.3
var player_height := 1.1
var center_h := 0.55

var _capsule: CapsuleShape3D


func _init() -> void:
	name = "LightSystem"
	_capsule = CapsuleShape3D.new()
	_capsule.radius = 0.28
	_capsule.height = 1.0


func set_sun(elevation_deg: float, azimuth_deg: float) -> void:
	## azimuth 0 => shadows point toward -Z (light travels toward -Z).
	var el := deg_to_rad(elevation_deg)
	var az := deg_to_rad(azimuth_deg)
	var horiz := Vector3(-sin(az), 0, -cos(az))
	sun_dir = (horiz * cos(el) + Vector3.DOWN * sin(el)).normalized()


func _space() -> PhysicsDirectSpaceState3D:
	return get_viewport().world_3d.direct_space_state


func _ray(from: Vector3, to: Vector3, mask: int, exclude: Array) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(from, to, mask, exclude)
	q.hit_from_inside = false
	q.hit_back_faces = false
	return _space().intersect_ray(q)


## Returns {"ok": bool, "dir": Vector3, "strength": float, "kind": String, "source": Variant}
func dominant_light(center: Vector3, exclude: Array) -> Dictionary:
	var best := {"ok": false}
	var best_s := 0.0
	# beams (mirror light) first: strong and local
	for b in get_tree().get_nodes_in_group("beam"):
		if b.is_inside_tree() and b.active and b.contains(center):
			var s: float = b.strength
			if s > best_s:
				best_s = s
				best = {"ok": true, "dir": b.beam_dir(), "strength": s, "kind": "beam", "source": b, "range": b.shadow_range}
	for l in get_tree().get_nodes_in_group("lamp"):
		if not l.is_inside_tree() or not l.lit:
			continue
		var lp: Vector3 = l.light_pos()
		var d := center.distance_to(lp)
		if d > l.light_range or d < 0.05:
			continue
		var s: float = l.energy * clampf(1.0 - d / l.light_range, 0.0, 1.0)
		if s <= best_s:
			continue
		if l.has_method("illuminates") and not l.illuminates(center):
			continue
		var hit := _ray(center, lp, LIGHT_MASK, exclude + l.occlusion_exclude())
		if hit.is_empty():
			best_s = s
			best = {"ok": true, "dir": (center - lp).normalized(), "strength": s, "kind": "lamp", "source": l}
	if sun_enabled and sun_strength > best_s:
		var hit := _ray(center, center - sun_dir * 400.0, LIGHT_MASK, exclude)
		if hit.is_empty():
			best = {"ok": true, "dir": sun_dir, "strength": sun_strength, "kind": "sun", "source": null}
	return best


func _fits(feet: Vector3, exclude: Array) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = _capsule
	q.transform = Transform3D(Basis(), feet + Vector3.UP * (center_h + 0.02))
	q.collision_mask = BODY_MASK
	q.exclude = exclude
	q.margin = 0.0
	return _space().intersect_shape(q, 1).is_empty()


func _classify(origin: Vector3, dir: Vector3, player_feet: Vector3, exclude: Array, max_range := MAX_RANGE) -> Dictionary:
	var hit := _ray(origin, origin + dir * max_range, SHADOW_MASK, exclude)
	if hit.is_empty():
		return {"valid": false, "kind": "none"}
	var p: Vector3 = hit.position
	var n: Vector3 = hit.normal
	var col: Object = hit.collider
	var res := {"valid": false, "kind": "wall", "point": p, "normal": n, "collider": col}
	if col and col.is_in_group("hazard"):
		res.kind = "hazard"
		return res
	var feet: Vector3
	if col and col.is_in_group("cloth"):
		res.kind = "cloth"
		if absf(n.y) > FLOOR_NORMAL:
			if dir.y > 0.0:
				feet = p + Vector3.UP * 0.06
			else:
				feet = p - Vector3.UP * (player_height + 0.12)
		else:
			var fl := Vector3(dir.x, 0, dir.z)
			if fl.length() < 0.01:
				fl = -Vector3(n.x, 0, n.z)
			feet = p + fl.normalized() * (player_radius + 0.3) - Vector3.UP * center_h
	elif n.y >= FLOOR_NORMAL:
		res.kind = "floor"
		feet = p + Vector3.UP * 0.03
		if feet.distance_to(player_feet) < MIN_CAST_DIST:
			res.kind = "near"
			return res
	else:
		return res
	for lift in [0.0, 0.18, 0.4]:
		var f: Vector3 = feet + Vector3.UP * lift
		if _fits(f, exclude):
			res.valid = true
			res.arrival = f
			return res
	res.kind = "blocked"
	return res


## Full projection with a wide shadow. Returns classification of the best ray.
## Book II: the result also carries `aim`, `aim_kind` and `aim_collider` from the CENTER ray
## (what a Noon Mark tests), since the returned result may come from an offset ray.
func project(center: Vector3, dir: Vector3, player_feet: Vector3, exclude: Array, max_range := MAX_RANGE) -> Dictionary:
	var main := _classify(center, dir, player_feet, exclude, max_range)
	var res := main
	if not main.valid:
		var u: Vector3
		if absf(dir.y) < 0.98:
			u = dir.cross(Vector3.UP).normalized()
		else:
			u = dir.cross(Vector3.FORWARD).normalized()
		var v := dir.cross(u).normalized()
		for off in [u, -u, v, -v]:
			var r := _classify(center + off * SHADOW_WIDTH, dir, player_feet, exclude, max_range)
			if r.valid:
				res = r
				break
	res["aim"] = main.get("point", null)
	res["aim_kind"] = main.kind
	res["aim_collider"] = main.get("collider", null)
	return res
