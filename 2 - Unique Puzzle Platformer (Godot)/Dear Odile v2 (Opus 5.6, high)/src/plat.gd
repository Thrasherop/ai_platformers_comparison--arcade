class_name Plat
extends AnimatableBody3D
## Any solid slab. Position is always the centre of its TOP face.

var id := ""
var kind := "paper"        ## paper | blot | spring | crumble
var size := Vector3.ONE
var base := Vector3.ZERO
var ax := Vector3.ZERO     ## sine axis
var ax2 := Vector3.ZERO    ## cosine axis (circles)
var period := 6.0
var phase := 0.0
var power := 24.0
var vel := Vector3.ZERO
var delta := Vector3.ZERO
var moving := false
var crumble_t := -1.0
var gone_t := -1.0
var shape: CollisionShape3D
var vis: Node3D
var squash := 0.0

func pos_at(t: float) -> Vector3:
	var a := TAU * (t / period + phase)
	return base + ax * sin(a) + ax2 * cos(a)

func tick(t: float, dt: float, solo: bool) -> void:
	if moving:
		var p := pos_at(t)
		delta = p - global_position
		vel = delta / dt
		global_position = p
	if kind == "crumble" and solo:
		if crumble_t >= 0.0:
			crumble_t += dt
			if vis: vis.position = Vector3(randf_range(-.05, .05), 0, randf_range(-.05, .05))
			if crumble_t > 0.6:
				crumble_t = -1.0; gone_t = 0.0
				shape.disabled = true
				Sfx.play("crumble", global_position)
		elif gone_t >= 0.0:
			gone_t += dt
			if vis:
				vis.position.y -= dt * (4.0 + gone_t * 40.0)
				vis.visible = gone_t < 0.6
			if gone_t > 2.2:
				gone_t = -1.0
				shape.disabled = false
				if vis: vis.position = Vector3.ZERO; vis.visible = true
	if squash > 0.0:
		squash = maxf(0.0, squash - dt * 4.0)
		if vis: vis.scale.y = 1.0 + sin(squash * 12.0) * squash * 0.5

func stepped(solo: bool) -> void:
	if kind == "crumble" and solo and crumble_t < 0.0 and gone_t < 0.0:
		crumble_t = 0.0
		Sfx.play("crack", global_position)

func restore() -> void:
	if kind == "crumble":
		crumble_t = -1.0; gone_t = -1.0
		shape.disabled = false
		if vis: vis.position = Vector3.ZERO; vis.visible = true
