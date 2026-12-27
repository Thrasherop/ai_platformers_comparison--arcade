class_name Player
extends CharacterBody3D
## The comma.

signal died
signal landed(speed: float)
signal jumped
signal kept
signal grabbed
signal let_go(jumping: bool)
signal inked

const RUN := 9.0
const ACC := 100.0
const DEC := 110.0
const AIR_ACC := 58.0
const AIR_STOP := 30.0
const AIR_DRAG := 9.0
const G_UP := 38.0
const G_DOWN := 44.0
const JUMP := 14.0
const MAX_FALL := 32.0
const COYOTE := 0.10
const BUFFER := 0.12
const GRAB_R := 1.5
const MIN_RIDE := 8.0
const RIDE_JUMP := 9.0
const MAX_UP := 34.0
const REC := 2               ## record a trail point every n ticks
const MAX_PTS := 260
const CROSS_TIME := 1.9      ## seconds of failed arc that dry into a crossing-out

var level: Level
var solo := true             ## false for swarm bots
var visual := true

# input, written by a human or a bot every tick
var i_move := Vector3.ZERO
var i_jump := false
var i_keep := false
var _pj := false
var _pk := false

var vel := Vector3.ZERO
var carry := Vector3.ZERO
var ground: Plat = null
var grounded := false
var air_t := 0.0
var coyote := 0.0
var buf := 0.0
var cut_ok := false
var ink := 1
var endless := false
var dead := false
var dead_t := 0.0
var frozen := false

# trail
var tp := PackedVector3Array()
var ts := PackedFloat32Array()
var dep := 0
var t_anchor: Plat = null
var _rec := 0

# riding
var line: InkLine = null
var lxi := 0
var ls := 0.0
var ldir := 1.0
var loff := Vector3.ZERO
var ride_t := 0.0
var fresh := false
var pre_vel := Vector3.ZERO
var last_line: InkLine = null
var last_xi := -1
var kbuf := 0.0
var leapt := false          ## left that strand with a jump (as opposed to just letting go)
var armed := false          ## KEEP pressed since the last let-go: may be held early to catch a line

var lines: Array[InkLine] = []
var cross: InkLine = null
var near_line: InkLine = null
var near_hit := {}
var drops := {}              ## drop index -> cooldown

func _init() -> void:
	var c := CollisionShape3D.new()
	var s := CylinderShape3D.new()
	s.radius = 0.33; s.height = 1.0
	c.shape = s; c.position.y = 0.5
	add_child(c)
	collision_layer = 2; collision_mask = 1
	platform_floor_layers = 0; platform_wall_layers = 0
	floor_snap_length = 0.0
	floor_max_angle = deg_to_rad(50)
	safe_margin = 0.01

func place(p: Vector3) -> void:
	global_position = p
	reset_physics_interpolation()
	vel = Vector3.ZERO; carry = Vector3.ZERO; ground = null
	grounded = false; dead = false; line = null; ink = 1; near_line = null
	kbuf = 0.0; coyote = 0; buf = 0; air_t = 0; last_line = null; drops.clear()
	_start_trail(null)

func clear_lines() -> void:
	for l in lines: l.queue_free()
	lines.clear()
	if cross: cross.queue_free()
	cross = null
	if line: line = null

func _start_trail(a: Plat) -> void:
	tp.clear(); ts.clear(); dep = 0; _rec = 0
	t_anchor = a if a and a.moving else null

func _record(force := false) -> void:
	_rec += 1
	if not force and _rec % REC != 0: return
	var v := vel
	if t_anchor: v -= t_anchor.vel
	var p := global_position + Vector3.UP * 0.5
	if t_anchor: p -= t_anchor.global_position
	if tp.size() > 0 and tp[tp.size() - 1].distance_to(p) < 0.02: return
	tp.append(p); ts.append(v.length())

func step(dt: float) -> void:
	var jp := i_jump and not _pj
	var jr := not i_jump and _pj
	var kp := i_keep and not _pk
	_pj = i_jump; _pk = i_keep
	if dead:
		dead_t += dt
		return
	if frozen: return
	if kp: armed = true
	buf = BUFFER if jp else maxf(0.0, buf - dt)
	for k in drops.keys():
		drops[k] -= dt
		if drops[k] <= 0.0: drops.erase(k)
	if line: _ride(dt)
	else: _walk(dt, jr, kp)
	if not dead: level.touch(self)

func _walk(dt: float, jr: bool, kp: bool) -> void:
	# grab or dry a line
	_find_near()
	if i_keep and near_line and armed and (kp or not grounded):
		_grab(near_line, near_hit)
		return
	# the same grace a jump press gets: KEEP a blink before a line is in reach waits for it
	if kp and not grounded and _catch_soon(): kbuf = BUFFER
	var dry := kp and kbuf <= 0.0
	if kbuf > 0.0:
		kbuf -= dt
		if grounded: kbuf = 0.0
		elif kbuf <= 0.0 or not i_keep: dry = true; kbuf = 0.0
	if dry and not grounded and ink > 0 and tp.size() - dep >= 4:
		_dry()
		return

	var hv := Vector3(vel.x, 0, vel.z)
	if grounded:
		if ground and is_instance_valid(ground):
			global_position += ground.delta
		hv = hv.move_toward(i_move * RUN, (ACC if i_move.length() > 0.1 else DEC) * dt)
		vel = Vector3(hv.x, -1.0, hv.z)
		coyote = COYOTE
	else:
		air_t += dt
		coyote = maxf(0.0, coyote - dt)
		var rel := hv - carry
		var a := AIR_ACC
		if i_move.length() < 0.1: a = AIR_STOP
		elif rel.length() > RUN * 1.02 and i_move.normalized().dot(rel.normalized()) > 0.3: a = AIR_DRAG
		if a == AIR_DRAG:
			# keep speed, but still allow steering
			var sp := maxf(RUN, rel.length() - AIR_DRAG * dt)
			rel = rel.move_toward(i_move.normalized() * sp, AIR_ACC * 0.6 * dt)
			rel = rel.limit_length(sp)
		else:
			rel = rel.move_toward(i_move * RUN, a * dt)
		hv = rel + carry
		var g := G_UP if vel.y > 0.0 else G_DOWN
		if absf(vel.y) < 2.5 and i_jump: g *= 0.55
		vel.y = maxf(vel.y - g * dt, -MAX_FALL)
		if jr and cut_ok and vel.y > 0.0:
			vel.y *= 0.45
			cut_ok = false
		vel.x = hv.x; vel.z = hv.z
		vel = level.wind(self, vel, dt)

	if buf > 0.0 and coyote > 0.0:
		_jump(JUMP)

	velocity = vel
	if grounded and ground: velocity -= Vector3.ZERO
	var was := grounded
	var vy0 := vel.y
	floor_snap_length = 0.22 if grounded and vel.y <= 0.0 else 0.0
	move_and_slide()
	var pv := vel
	vel = velocity
	if is_on_floor():
		var g2 := _probe()
		if not was: _land(g2, -vy0)
		if g2: ground = g2
		if grounded:
			ground_effects()
	else:
		if was and grounded:
			# walked off an edge
			grounded = false
			vel.y = 0.0
			carry = ground.vel if ground and ground.moving else Vector3.ZERO
			vel += carry
			air_t = 0.0
			_start_trail(ground)
			cut_ok = false
		if is_on_wall() and pv.y < 4.0: _ledge(pv)
		if is_on_ceiling(): vel.y = minf(vel.y, 0.0)
	if not grounded: _record()

func ground_effects() -> void:
	if not ground: return
	if ground.kind == "spring":
		var pw := ground.power
		ground.squash = 1.0
		grounded = false
		ink = 1
		_start_trail(ground)
		vel.y = pw
		coyote = 0.0; cut_ok = false; air_t = 0.0
		if ground.moving: carry = ground.vel
		else: carry = Vector3.ZERO
		if solo: Sfx.play("spring")
		jumped.emit()
		return
	if ground.kind != "blot" and ink < 1:
		ink = 1
		inked.emit()
	ground.stepped(solo)

func _probe() -> Plat:
	var c := move_and_collide(Vector3.DOWN * 0.35, true, 0.01)
	if c and c.get_collider() is Plat: return c.get_collider()
	return null

func _land(g: Plat, sp: float) -> void:
	grounded = true
	ground = g
	if g and g.moving: vel -= g.vel
	vel.y = 0.0
	carry = Vector3.ZERO
	last_line = null
	landed.emit(sp)

func _jump(p: float) -> void:
	buf = 0.0; coyote = 0.0
	if grounded or true:
		carry = ground.vel if ground and is_instance_valid(ground) and ground.moving else Vector3.ZERO
		if grounded:
			vel += Vector3(carry.x, 0, carry.z)
			_start_trail(ground)
	vel.y = p + maxf(0.0, carry.y)
	carry.y = 0.0
	grounded = false
	air_t = 0.0
	cut_ok = true
	_record(true)
	jumped.emit()

## A foot that nearly made it, made it.
func _ledge(pv: Vector3) -> void:
	var h := Vector3(pv.x, 0, pv.z)
	if h.length() < 1.0 or i_move.length() < 0.1: return
	var f := global_transform
	var up := Vector3.UP * 0.42
	if test_move(f, up): return
	var d := h.normalized() * 0.25
	if test_move(f.translated(up), d): return
	if not test_move(f.translated(up + d), Vector3.DOWN * 0.42): return
	global_position += up + d
	vel = Vector3(pv.x, 0.0, pv.z)

# ---------------------------------------------------------------- lines

func all_lines() -> Array[InkLine]:
	var a: Array[InkLine] = lines.duplicate()
	if cross: a.append(cross)
	return a

func _find_near() -> void:
	near_line = null
	var c := global_position + Vector3.UP * 0.5
	var prev: InkLine = last_line if is_instance_valid(last_line) else null
	# a hand that just let go of a line is reaching for a different one
	_nearest_of(c, prev, last_xi)
	if near_line == null and prev and not (leapt and vel.y > 3.0): _nearest_of(c, null, -1)

func _catch_soon() -> bool:
	var keep := [near_line, near_hit]
	var hit := false
	for k in [0.05, 0.1]:
		_nearest_of(global_position + Vector3.UP * 0.5 + vel * k, last_line if leapt and is_instance_valid(last_line) else null, last_xi)
		if near_line: hit = true; break
	near_line = keep[0]; near_hit = keep[1]
	return hit

func _nearest_of(c: Vector3, skip: InkLine, skip_xi: int) -> void:
	var bd := GRAB_R
	for l in all_lines():
		var h := l.nearest(c, skip_xi if l == skip else -1)
		if h.d < bd: bd = h.d; near_line = l; near_hit = h

func _dry() -> void:
	_record(true)
	var p := tp.slice(dep); var s := ts.slice(dep)
	var l := InkLine.new()
	level.add_child(l)
	var o := t_anchor.global_position if t_anchor else Vector3.ZERO
	l.setup(p, s, t_anchor, "ink", level.copies(p[0] + o), visual)
	if l.length < 0.8:
		l.queue_free()
		return
	lines.append(l)
	while lines.size() > level.max_lines:
		lines.pop_front().queue_free()
	if not endless: ink = 0
	kept.emit()
	pre_vel = vel
	_begin(l, 0, l.length, -1.0, true)

func _grab(l: InkLine, h: Dictionary) -> void:
	var room_f: float = l.length - h.s
	var room_b: float = h.s
	var t := l.tan_at(h.s, h.xi)
	var d := 1.0
	if room_f < 0.7: d = -1.0
	elif room_b < 0.7: d = 1.0
	elif i_move.length() > 0.2:
		var c := l.pos_at(h.s, h.xi)
		var fe := (l.pos_at(minf(l.length, h.s + 4.0), h.xi) - c).normalized()
		var be := (l.pos_at(maxf(0.0, h.s - 4.0), h.xi) - c).normalized()
		var want := i_move + Vector3.UP * 0.65    # on a steep line, a hand reaching out wants up
		d = 1.0 if want.dot(fe) >= want.dot(be) else -1.0
	else:
		d = signf(t.y) if absf(t.y) > 0.45 else (1.0 if t.dot(vel) >= 0.0 else -1.0)
	pre_vel = vel
	if grounded:
		grounded = false
		_start_trail(ground)
	grabbed.emit()
	_begin(l, h.xi, h.s, d, false)

func _begin(l: InkLine, xi: int, s: float, d: float, fr: bool) -> void:
	line = l; lxi = xi; ls = s; ldir = d; ride_t = 0.0; fresh = fr; kbuf = 0.0
	loff = global_position + Vector3.UP * 0.5 - l.pos_at(s, xi)

func _ride(dt: float) -> void:
	ride_t += dt
	var sp := maxf(line.spd_at(ls), MIN_RIDE)
	var t := line.tan_at(ls, lxi) * ldir
	vel = t * sp + line.anchor_vel()
	if buf > 0.0:
		_release(true)
		return
	if not i_keep:
		_release(false)
		return
	ls += ldir * sp * dt
	var done := ls <= 0.0 or ls >= line.length
	ls = clampf(ls, 0.0, line.length)
	loff = loff * exp(-22.0 * dt)
	var goal := line.pos_at(ls, lxi) + loff - Vector3.UP * 0.5
	if (lxi > 0 or line.anchor or line.kind == "cross") and ls > 0.8:
		var c := move_and_collide(goal - global_position, true, 0.01)
		if c and c.get_depth() < 0.3 and vel.dot(c.get_normal()) < -1.0:
			vel = vel.slide(c.get_normal()) * 0.5
			_let(false)
			return
	global_position = goal
	_record()
	if done:
		_let(false)

func _release(jumping: bool) -> void:
	if not jumping and fresh and ride_t < 0.07:
		vel = pre_vel       # a tap: leave the line there and carry on
		_let(false)
		return
	if jumping:
		buf = 0.0
		vel.y = minf(maxf(vel.y, 0.0) + RIDE_JUMP, MAX_UP)
	_let(jumping)

func _let(jumping: bool) -> void:
	carry = line.anchor_vel(); carry.y = 0.0
	last_line = line; last_xi = lxi; leapt = jumping
	armed = false
	line = null
	grounded = false
	coyote = 0.0
	cut_ok = false
	air_t = 0.0
	dep = tp.size()
	_record(true)
	let_go.emit(jumping)

func refill() -> void:
	ink = 1
	inked.emit()

func boost(v: Vector3) -> void:
	vel = v

func kill() -> void:
	if dead: return
	dead = true; dead_t = 0.0
	if line: line = null
	if solo and tp.size() > 6:
		if cross: cross.queue_free()
		cross = null
		var n := mini(tp.size(), int(CROSS_TIME * 120.0 / REC))
		var l := InkLine.new()
		level.add_child(l)
		var o := t_anchor.global_position if t_anchor else Vector3.ZERO
		l.setup(tp.slice(0, n), ts.slice(0, n), t_anchor, "cross", level.copies(tp[0] + o), visual)
		if l.length > 2.0: cross = l
		else: l.queue_free()
	died.emit()
