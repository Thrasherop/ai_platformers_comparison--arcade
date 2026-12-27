class_name Demo
extends Node3D
## A pale comma that shows a move over and over, with the real controller: no faked animation.
## Run, leap off the side, fall, KEEP, ride to the top, let go, land on the ledge.

var lvl: Level
var pl: Player
var skin: Comma
var tag: Label3D
var from := Vector3.ZERO      ## world: where it starts
var dir := Vector3.RIGHT      ## which way it leaps
var edge := 2.0               ## metres of run-up
var fall := 6.0               ## how far below its highest point it KEEPs
var to := Vector3.ZERO        ## world: where it lands
var at := ""                  ## the page the player has to be standing on
var who: Player = null
var room := 0                 ## only while the player is in this room
var ph := ""
var t := 0.0
var top := 0.0
var wins := 0
var tries := 0

func setup(l: Level) -> void:
	lvl = l; lvl.add_child(self)
	pl = Player.new(); pl.level = lvl; pl.solo = false; pl.ghost = true; pl.visual = l.visual; lvl.add_child(pl)
	if l.visual:
		skin = Comma.new(); skin.ghost = true; lvl.add_child(skin); skin.setup(pl)
		tag = Look.label("", .0105); add_child(tag); tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED; tag.no_depth_test = true
		tag.pixel_size = .0125; tag.outline_size = 9
	_go("rest")

func _go(p: String) -> void:
	ph = p; t = 0.0

func _reset() -> void:
	pl.clear_lines(); pl.i_move = Vector3.ZERO; pl.i_jump = false; pl.i_keep = false
	pl.place(from); top = -1e9; tries += 1
	if skin: skin.revive(); skin.global_position = from
	_go("wait")

func tick(dt: float) -> void:
	if who == null:
		for c in lvl.get_children(): if c is Player and not c.ghost: who = c
	# only for someone standing there looking at the problem; out of the way the moment they try it
	var on: bool = lvl.cur_cp == room and (who == null or (who.grounded and who.ground and who.ground.id == at))
	pl.visible = on
	if skin: skin.visible = on; tag.visible = on
	if not on: pl.clear_lines(); ph = "rest"; return
	t += dt
	var y := pl.global_position.y
	match ph:
		"rest":
			if t > .5: _reset()
		"wait":
			if t > 1.1: _go("run")
		"run":
			pl.i_move = dir
			if (pl.global_position - from).dot(dir) > edge: pl.i_jump = true; _go("leap")
		"leap":
			if t > .22: pl.i_move = Vector3.ZERO
			top = maxf(top, y)
			if y < top - fall: pl.i_jump = false; pl.i_keep = true; _go("ride")
		"ride":
			if pl.top_s >= 0.0 and pl.climbed() >= .97 or not pl.line: pl.i_keep = false; _go("fly")
		"fly":
			var d := to - pl.global_position; d.y = 0
			pl.i_move = d.limit_length(1.0) if y > to.y - .5 else Vector3.ZERO
			if pl.grounded:
				if y > to.y - .3: wins += 1
				pl.i_move = Vector3.ZERO; _go("done")
			elif t > 4.0: _reset()
		"done":
			if t > 1.3: _reset()
	pl.step(dt)
	if pl.dead: _reset()
	if tag:
		# "let go!" stays where it happened: at the top of the line
		if ph != "fly": tag.global_position = pl.global_position + Vector3(1.0, 1.2, 0)
		tag.text = "fall..." if ph == "leap" and pl.vel.y < -3.0 else ("hold" if ph == "ride" else ("let go!" if ph == "fly" and t < 1.3 else ""))
		tag.modulate = Color("c8301f") if ph == "fly" else Look.c("ink"); tag.outline_modulate = tag.modulate
