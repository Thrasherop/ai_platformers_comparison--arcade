extends Level
## Draft 4. Carbon paper: every line you keep in one frame is also drawn in the other.
func build() -> void:
	pal = "carbon"; Look.use(pal); title = "And another thing"
	var X := Vector3.RIGHT; var Z := Vector3.BACK; var Y := Vector3.UP
	p("a", Vector3.ZERO, Vector2(8, 8)); cp("a", 0, "Odile. And another thing.", 14)
	p("b", Vector3(0, 1, -10.5), Vector2(4.5, 4.5))
	p("c", Vector3(6, 7.5, -17), Vector2(6, 5), {"h": 7.0})

	room("c"); cp("c", 0, "~You left the key in it. Who leaves the key in it?", 16)
	note("carbon paper.\na line begun in the white frame\nis also drawn in the blue one.", Vector3(-2, 3.2, -2.4), 0, .009)
	note("ride yours to the top, let go,\nthen hold again to catch the copy.", Vector3(0, 6, -6.4), 0, .009)
	carbon(Vector3(0, 1, 0), Vector3(8, 5, 7), Vector3(0, 9, -1))
	p("d", Vector3(0, 16, -9), Vector2(7, 5), {"h": 9.0, "hint": {"grab": 1}})

	room("d"); cp("d", 0, "~You never once asked me where I'd been.", 16)
	carbon(Vector3(0, 1, 0), Vector3(8, 5, 7), Vector3(0, 0, -13))
	p("e", Vector3(0, 0, -24), Vector2(5, 5), {"hint": {"grab": 1}})
	carbon(Vector3(0, 1, -24), Vector3(6, 5, 6), Vector3(-12, 3, 0))
	p("f", Vector3(-22, 4, -24), Vector2(5, 5), {"hint": {"grab": 1}})
	word(Vector3(-22, 14.5, -17), "nineteen", "f")

	room("f"); cp("f", 0, "~I was nineteen! You'd have let me, if I'd asked!", 15)
	bar(Vector3(0, 1.1, -8.5), Vector3(3.2, .14, .14), {"spin": 2.2})
	p("g", Vector3(0, 0, -8.5), Vector2(5.5, 5.5))
	carbon(Vector3(0, 1, -8.5), Vector3(6, 5, 6), Vector3(0, 7.5, -2))
	p("h", Vector3(0, 13, -18.5), Vector2(6, 5), {"h": 8.0, "hint": {"grab": 1}})
	p("i", Vector3(9, 13, -20.5), Vector2(3.6, 3.6), {"kind": "crumble"})
	p("j", Vector3(17, 19, -22.5), Vector2(5, 5), {"h": 6.0})

	room("j"); cp("j", 0, "~That's worse, isn't it. That's worse.", 15)
	note("turned a quarter, this time.", Vector3(-1.5, 3, -2.4), 0, .009)
	carbon(Vector3(0, 1, 0), Vector3(6, 5, 6), Vector3(0, 3, -4), PI * .5)
	p("k", Vector3(0, 6, -16.5), Vector2(5, 5), {"h": 6.0, "hint": {"grab": 1}})
	word(Vector3(11, 9, -16.5), "ashamed", "k")
	p("l", Vector3(0, 6, -26.5), Vector2(3, 3), {"kind": "spring", "power": 26.0})
	p("m", Vector3(0, 17, -35.5), Vector2(6, 6), {"h": 8.0})

	room("m"); cp("m", PI * .5, "~Everyone laughs at the knots, and you just let them.", 16)
	p("n", Vector3(-10, 0, 0), Vector2(4.5, 4.5), {"ax": Z * 4, "period": 6.0})
	var d0 := drop(Vector3(-20, 2, 0))
	p("q", Vector3(-31, 3, 0), Vector2(5, 5), {"via": [d0]})
	carbon(Vector3(-31, 4, 0), Vector3(6, 5, 6), Vector3(-1.5, 7.5, 0))
	p("r", Vector3(-41, 16.5, 0), Vector2(5, 7), {"h": 12.0, "hint": {"grab": 1}})

	room("r"); cp("r", 0, "I have kept a copy of this one, so that I never send it.", 17)
	carbon(Vector3(0, 1, 0), Vector3(6, 5, 8), Vector3(0, 7.5, -1.5))
	carbon(Vector3(0, 1, 0), Vector3(6, 5, 8), Vector3(0, 15, -3))
	word(Vector3(-3, 23.5, -4), "frightened", "r", {"hint": {"grab": 2}})
	p("s", Vector3(0, 20.5, -12), Vector2(6, 5), {"h": 10.0, "hint": {"grab": 2}})
	bar(Vector3(0, 21.9, -20.5), Vector3(3.4, .14, .14), {"spin": -2.6})
	p("t", Vector3(0, 20.5, -21), Vector2(4.5, 4.5))
	p("end", Vector3(0, 21, -33), Vector2(9, 9)); goal("end")

func dress() -> void:
	Decor.along(self, ["hill1", "hill2"], ["lamp", "stamp", "envelope", "pen", "lamp"], 44)
