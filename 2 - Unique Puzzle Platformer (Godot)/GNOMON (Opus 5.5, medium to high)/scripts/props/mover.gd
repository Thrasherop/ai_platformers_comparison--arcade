class_name Mover
extends AnimatableBody3D
## Deterministic moving body driven by level time.
## mode: "pingpong" (smooth back and forth through points), "loop" (closed path),
## "spin" (rotate around local Y at spin_speed), "orbit" (circle radius around start).

var points: Array = []        # offsets relative to start position
var period := 4.0
var phase := 0.0              # 0..1
var mode := "pingpong"
var spin_speed := 0.0
var spin_axis := Vector3.UP
var orbit_radius := 0.0
var pause_ends := 0.25        # fraction of half-period spent resting at ends (pingpong)
var start: Vector3
var start_basis: Basis


func _ready() -> void:
	sync_to_physics = true
	start = position
	start_basis = basis
	_apply(0.0)


func _physics_process(_d: float) -> void:
	var t: float = Game.level.level_time if Game.level else 0.0
	_apply(t)


func _apply(t: float) -> void:
	var u := fposmod(t / period + phase, 1.0)
	match mode:
		"pingpong":
			if points.size() >= 2:
				var tri := 1.0 - absf(u * 2.0 - 1.0)            # 0..1..0
				var k := clampf((tri - pause_ends * 0.5) / (1.0 - pause_ends), 0.0, 1.0)
				k = k * k * (3.0 - 2.0 * k)
				var seg := k * (points.size() - 1)
				var i := mini(int(seg), points.size() - 2)
				var f := seg - i
				position = start + (points[i] as Vector3).lerp(points[i + 1], f)
		"loop":
			if points.size() >= 2:
				var n := points.size()
				var seg := u * n
				var i := int(seg) % n
				var f := seg - floorf(seg)
				f = f * f * (3.0 - 2.0 * f)
				position = start + (points[i] as Vector3).lerp(points[(i + 1) % n], f)
		"orbit":
			var a := u * TAU
			position = start + Vector3(cos(a), 0, sin(a)) * orbit_radius
		"wheel":
			# circle in the plane perpendicular to spin_axis; the body stays level (a gondola)
			var a := u * TAU
			var ax := spin_axis.normalized()
			var e1 := Vector3.UP.cross(ax).normalized()
			var e2 := ax.cross(e1).normalized()
			position = start + (e1 * cos(a) + e2 * sin(a)) * orbit_radius
			return
	if spin_speed != 0.0:
		basis = start_basis * Basis(spin_axis.normalized(), t * spin_speed + phase * TAU)
