class_name PuzzleSpec
extends RefCounted

const BOARD := Vector3(-28, 0, 14)
const SCALE := 2.5
const WIDTH := 1.8
const TITLES := ["The Weight of a Detour", "The Floor You Must Erase", "The Noon Archive", "The House Built Backwards", "A Bridge Drawn on a Bridge"]
const TAGS := ["MASS / DISTANCE / ROTATION", "SUPPORT / ABSENCE / CAUSE", "LIGHT / HEIGHT / SHADOW", "GEOMETRY / ORDER / CONSEQUENCE", "CONSTRUCTION / RECORDING / RECURSION"]
const COLORS := [Color("d5b18c"), Color("99bcae"), Color("acaac9"), Color("83abb6"), Color("dac8a5")]
const REQUESTS := [
	"The lift has no motor.\nThe previous surveyor kept adding stairs.\nPlease consider the rest of the drawing.\n— The caretaker of the upper landing",
	"The lock is at the bottom of the shaft.\nThe delivery is at the top.\nOur alcove is still waiting for a floor.\n— The department of temporary support",
	"Two collections need darkness.\nOne living thing needs light.\nPlease make room for both.\n— The noon archivist",
	"The plan is correct. The house still falls apart.\nWe suspect the order of operations.\nPlease watch what happens before the end.\n— The construction office",
	"The square cannot describe the way out.\nThe abandoned model almost can.\nPerhaps you can repair the language first.\n— A note in your own handwriting"
]
const RULES := [
	"Every unique piece of ink weighs something.\nThe whole drawing turns around the axle.",
	"Publishing removes the previous bridge.\nThe brass courier follows the groove you draw.",
	"Walk up the model's ramps to record height.\nA shaded collection and a lit tree are safe.",
	"Ink appears in the order of your footsteps.\nRelease plates act as soon as ink reaches them.",
	"Your bridge can become a recording surface.\nOnly one published drawing can remain."
]
const HINTS := [
	["Observe which side falls when a short bridge is published.", "Material behind the axle can raise the route ahead. Distance from the axle matters.", "Make a wide loop well behind the axle, return, then approach the opening on the right. Inspect the settled preview."],
	["The alcove above the lock has walls, but no floor.", "Your first bridge can hold the courier above the plate while you reach the balcony.", "Release the courier onto a route through the alcove. Reach B. Publish a B-to-exit bridge that removes its temporary floor."],
	["Inspect the room from the side with F. Compare the heights of the three lamps.", "A surface above a lamp cannot block its downward light.", "Shade A and B low down. Use the raised model catwalk to pass above the tree's lamp; the low route would shade it."],
	["Step the printer with F. Watch the moment each weight is released.", "A catcher drawn later cannot save a weight that has already fallen.", "Build A's catcher before touching A's release; its weight opens the shutter. Then build B's catcher before releasing B."],
	["After repairing the model, F records a walk across it—including your own ink.", "A short repair fits the small model, but its enlarged copy meets the pillar.", "Bend the temporary repair behind the pillar's footprint, then record the complete climb, crossing, and descent. Publish from permanent ground."]
]

static func spec(index: int) -> Dictionary:
	return {"title": TITLES[index], "tag": TAGS[index], "color": COLORS[index], "letter": REQUESTS[index], "rule": RULES[index], "hints": HINTS[index]}

static func origin(index: int, stage: int) -> Vector3:
	if index == 1:
		return Vector3(0, 2, 0) if stage == 0 else Vector3(14, 0, -20)
	if index == 4:
		return Vector3(-4, 2.5, -8) if stage == 0 else Vector3(30, 0, 0)
	return Vector3.ZERO

static func endpoint(index: int, stage: int) -> Vector3:
	match index:
		0: return Vector3(0, 0, -24)
		1: return Vector3(14, 0, -20) if stage == 0 else Vector3(14, 0, -33)
		2: return Vector3(0, 0, -25)
		3: return Vector3(0, 0, -28)
		4: return Vector3(4, 2.5, -14) if stage == 0 else Vector3(40.2, 0, -37.4)
	return Vector3.ZERO

static func limit(index: int, stage: int) -> float:
	return [85.0, 33.0 if stage == 0 else 24.0, 82.0, 105.0, 22.0 if stage == 0 else 90.0][index]

static func project(p: Vector3, index: int, stage: int) -> Vector3:
	if index == 4 and stage == 1:
		return origin(index, stage) + p * 1.7
	var result := origin(index, stage) + p * SCALE
	if index == 1 and stage == 0:
		result.y = maxf(0, 2 + result.z / 8)
	return result

static func unproject(p: Vector3, index: int, stage: int) -> Vector3:
	return (p - origin(index, stage)) / (1.7 if index == 4 and stage == 1 else SCALE)

static func final_goal(index: int) -> Vector3:
	if index == 0:
		return endpoint(0, 0).rotated(Vector3.RIGHT, deg_to_rad(15))
	return endpoint(index, 1 if index in [1, 4] else 0)

static func walls(index: int) -> Array[Dictionary]:
	match index:
		0:
			return [{"center": Vector3(-9, 0, -12), "size": Vector3(23, 18, 0.8)}, {"center": Vector3(14, 0, -12), "size": Vector3(13, 18, 0.8)}, {"center": Vector3(5, 7.5, -12), "size": Vector3(5, 3, 0.8)}]
		2:
			return [{"center": Vector3(-12, -1.5, -14), "size": Vector3(20, 9, 0.8)}, {"center": Vector3(12, -1.5, -14), "size": Vector3(20, 9, 0.8)}]
		3:
			return [{"center": Vector3(-8, 1, -14), "size": Vector3(24, 10, 0.7)}, {"center": Vector3(16, 1, -14), "size": Vector3(16, 10, 0.7)}]
		4:
			return [{"center": Vector3(30, 2, -18.7), "size": Vector3(3.4, 14, 3.0)}, {"center": Vector3(23.2, -0.7, -10), "size": Vector3(10, 5, 0.7)}, {"center": Vector3(39, 5.5, -33), "size": Vector3(12, 5, 0.8)}]
	return []
