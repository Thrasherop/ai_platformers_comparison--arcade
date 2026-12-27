extends Level
## Draft 5. The night itself. Everything, and the tide coming in.
var ty := -1000.0
const RISE := {1: 1.0, 3: 1.15, 5: 1.3, 7: 1.4}
func build() -> void:
	pal = "storm"; Look.use(pal); title = "Perhaps"
	var X := Vector3.RIGHT; var Z := Vector3.BACK; var Y := Vector3.UP
	p("a", Vector3.ZERO, Vector2(8, 8)); cp("a", 0, "Odile. I took Perhaps.", 14)
	p("b", Vector3(0, 0, -11), Vector2(5, 4), {"ax": Y * 1.5, "period": 4.0})
	p("c", Vector3(5, 1, -20), Vector2(4, 4), {"kind": "crumble"})
	p("d", Vector3(5, 7.5, -28), Vector2(6, 5), {"h": 8.0})

	room("d"); cp("d", 0, "I wanted to see the lights at the fish farm from the water.", 17)
	note("the tide is coming in.", Vector3(-2.3, 3, -2.4), 0, .009)
	p("e", Vector3(-7, 6.5, -5), Vector2(4.5, 4.5), {"h": 7.0})
	p("f", Vector3(-7, 13.5, -12.5), Vector2(4.5, 4.5), {"h": 7.0})
	p("g", Vector3(2, 14, -15), Vector2(3.6, 3.6), {"kind": "crumble"})
	p("h", Vector3(9, 20.5, -18), Vector2(6, 6), {"h": 8.0})

	room("h"); cp("h", 0, "It was flat calm and I was showing off to nobody.", 15)
	var d0 := drop(Vector3(0, -1.5, -7.5)); var d1 := drop(Vector3(2.5, 1, -14.5))
	p("i", Vector3(5, 0, -24.5), Vector2(4.5, 4.5), {"via": [d1]})
	bar(Vector3(5, 3, -32), Vector3(3.4, .14, .14), {"ax": Y * 3, "period": 2.8})
	p("j", Vector3(5, 1, -38.5), Vector2(5, 5))
	word(Vector3(16, 7, -38.5), "watched", "j")

	room("j"); cp("j", 0, "Gannet Rock was where it has always been.", 17)
	carbon(Vector3(0, 1, 0), Vector3(6, 5, 6), Vector3(0, 7.5, -1))
	p("k", Vector3(0, 13, -10), Vector2(5, 5), {"h": 9.0, "hint": {"grab": 1}})
	p("l", Vector3(0, 13, -18), Vector2(3, 3), {"kind": "spring", "power": 26.0})
	p("m", Vector3(0, 24.5, -27), Vector2(5, 5), {"h": 8.0})
	p("n", Vector3(-9, 25, -29), Vector2(6, 6))

	room("n"); cp("n", PI * .5, "I held the line as long as I could. Then I let go of it and swam.", 15)
	gust(Vector3(-15, 3, 0), Vector3(20, 9, 7), X * 7, 38, 2.0, 1.6)
	p("q", Vector3(-9, 0, 0), Vector2(4, 4), {"kind": "blot"})
	p("r", Vector3(-20.5, 1, 0), Vector2(4, 4), {"ax": Z * 4, "period": 5.0})
	word(Vector3(-20.5, 11.5, 8), "let go", "r")
	p("s", Vector3(-31, 7.5, 0), Vector2(5, 6), {"h": 8.0})

	room("s"); cp("s", PI, "In the morning you said, I must have tied it badly.", 17)
	p("t", Vector3(0, 7, 7), Vector2(4, 4), {"kind": "crumble"})
	p("u", Vector3(8, 13.5, 10), Vector2(4, 4), {"kind": "crumble"})
	var d2 := drop(Vector3(8, 14, 19))
	p("v", Vector3(8, 21, 27), Vector2(4.5, 4.5), {"via": [d2], "h": 10.0})
	p("w", Vector3(-2, 22, 29), Vector2(6, 6))

	room("w"); cp("w", PI, "And I said: it must have slipped.", 15)
	p("x", Vector3(0, 0, 11), Vector2(4, 4), {"ax": X * 6, "period": 5.0})
	bar(Vector3(0, 8.8, 18.5), Vector3(4, .14, .14), {"spin": 2.2})
	p("y", Vector3(0, 6.8, 19), Vector2(4.5, 4.5), {"h": 6.0})
	gust(Vector3(0, 10, 29), Vector3(5, 26, 5), Y * 14, 70, 2.0, 1.6)
	p("z", Vector3(0, 18, 38), Vector2(6, 6), {"h": 4.0})
	word(Vector3(11, 24, 38), "swam", "z")

	room("z"); cp("z", PI, "There is no Perhaps about it.", 17)
	carbon(Vector3(0, 1, 0), Vector3(6, 5, 6), Vector3(0, 7.5, 1))
	p("aa", Vector3(0, 13, 10), Vector2(4.5, 4.5), {"h": 8.0, "hint": {"grab": 1}})
	p("ab", Vector3(8, 19.5, 13), Vector2(4, 4), {"kind": "crumble"})
	var d3 := drop(Vector3(8, 20, 22)); var d4 := drop(Vector3(3.5, 22.5, 26.5))
	p("ac", Vector3(2, 28, 37.5), Vector2(5, 5), {"via": [d4], "h": 6.0})
	p("ad", Vector3(2, 35.5, 44.5), Vector2(5, 5), {"h": 9.0})
	p("end", Vector3(2, 36.5, 56.5), Vector2(10, 10)); goal("end")
	tide_on = solo; tide = _tide

func _tide(dt: float) -> float:
	if not RISE.has(cur_cp): ty = -1000.0; return ty
	var base: float = cps[cur_cp].sea
	if ty < base - 1.0: ty = base
	ty += RISE[cur_cp] * dt
	var cap: float = cps[mini(cur_cp + 1, cps.size() - 1)].sea + 13.0 if cur_cp + 1 < cps.size() else by_id["end"].base.y - 3.0
	ty = minf(ty, cap)
	return ty

func on_respawn() -> void: ty = -1000.0

func dress() -> void:
	Decor.along(self, ["hill2", "hill1"], ["bollard", "rock", "lighthouse", "rock"], 55)
	Decor.rain(self)
	Decor.wreck(self, by_id["j"].base + Vector3(-22, -14, -26))
