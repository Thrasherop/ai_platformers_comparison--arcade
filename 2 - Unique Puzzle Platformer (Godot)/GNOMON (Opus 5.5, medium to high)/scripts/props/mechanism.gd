class_name Mechanism
extends Node3D
## A driver (Book II): moves one or more bodies (gates, lifts, shutters, water) between
## named states, eased over travel_time and positioned purely from level_time.
## states: {name: Vector3 offset for every body} or {name: [offset per body]} (linked bodies,
## e.g. two basins' water). Held marks put it into their state while active; otherwise it
## returns to rest_state (if set).
## Continuous mode (N5's sluice_hold): `level` rises at `rate` while any held mark aimed at it
## is active, and falls at drain_rate to level_min after set_state("drain").
## Stepped by NoonBase.tick; bodies are AnimatableBody3D (sync_to_physics) so you can ride them.

var states := {}
var travel_time := 1.2
var state := ""
var rest_state := ""
var glyph := ""
var bodies: Array = []
var bases: Array = []
var from_offsets: Array = []
var t_changed := -1000.0

var continuous := false
var level := 0.0
var level_min := 0.0
var level_max := 12.0
var rate := 1.0
var drain_rate := 1.5
var draining := false
var holding := false


func _ready() -> void:
	add_to_group("mechanism")


func add_body(b: Node3D) -> void:
	bodies.append(b)
	bases.append(b.position)
	from_offsets.append(_target(bodies.size() - 1))


func _now() -> float:
	return Game.level.level_time if Game.level else 0.0


func _target(i: int) -> Vector3:
	var v = states.get(state, Vector3.ZERO)
	if v is Array:
		return v[i] if i < v.size() else Vector3.ZERO
	return v


func offset(i: int, t: float) -> Vector3:
	if continuous:
		return Vector3(0, level, 0)
	var k := clampf((t - t_changed) / maxf(travel_time, 0.001), 0.0, 1.0)
	k = k * k * (3.0 - 2.0 * k)
	return (from_offsets[i] as Vector3).lerp(_target(i), k)


func moving(t: float) -> bool:
	if continuous:
		return draining or holding
	return t - t_changed < travel_time


func set_state(s: String) -> void:
	if continuous:
		if s == "drain" and level > level_min:
			draining = true
			Sfx.play("cloth", -6.0, 0.5)
		return
	if s == state:
		return
	var t := _now()
	for i in bodies.size():
		from_offsets[i] = offset(i, t)
	state = s
	t_changed = t
	Sfx.play("land", -6.0, 0.55)


## One physics tick: continuous levels integrate; bodies move to their eased positions.
func step(dt: float, hold: bool) -> void:
	if continuous:
		holding = hold and not draining and level < level_max
		if draining:
			level = maxf(level - drain_rate * dt, level_min)
			if level <= level_min:
				draining = false
		elif holding:
			level = minf(level + rate * dt, level_max)
	var t := _now()
	for i in bodies.size():
		(bodies[i] as Node3D).position = bases[i] + offset(i, t)


## Height of body i's top offset (for water: the surface rises with this).
func lift_of(i: int) -> float:
	return offset(i, _now()).y


func snapshot(at_rest: bool) -> Array:
	if at_rest:
		var tg: Array = []
		for i in bodies.size():
			tg.append(_target(i))
		return [state, -1000.0, tg, level, false]
	return [state, t_changed, from_offsets.duplicate(), level, draining]


func restore(s: Array) -> void:
	state = s[0]
	t_changed = s[1]
	from_offsets = (s[2] as Array).duplicate()
	level = s[3]
	draining = s[4]
