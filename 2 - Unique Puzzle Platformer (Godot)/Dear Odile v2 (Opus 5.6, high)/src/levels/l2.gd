extends Level
## Draft 2. Boats: a line belongs to whatever you leapt from.
func build() -> void:
	pal = "ferry"; Look.use(pal); title = "The weather has been"
	var X := Vector3.RIGHT; var Z := Vector3.BACK; var Y := Vector3.UP
	p("a", Vector3.ZERO, Vector2(8, 8)); cp("a", 0, "Dear Odile, the weather has been all over the place.", 11)
	p("b", Vector3(0, 0, -10), Vector2(5, 4), {"ax": X * 4.5, "period": 6.0})
	p("c", Vector3(0, .5, -19), Vector2(5, 4), {"ax": X * -5, "period": 5.0})
	p("d", Vector3(0, 1.5, -28), Vector2(7, 6))
	note("jump from a moving boat\nand you keep its speed.", Vector3(-3.3, 2.7, -3.6), 0, .009)

	room("d"); cp("d", 0, "~It was blowing that night too, if you remember.", 15)
	note("a line drawn from a boat\ngoes where the boat goes.", Vector3(-3, 3, -2.8), 0, .009)
	p("e", Vector3(0, 0, -11), Vector2(5, 5), {"ax": Z * 3.5, "period": 7.0})
	p("f", Vector3(0, 6.5, -21), Vector2(7, 4), {"h": 8.0})
	p("g", Vector3(8, 7, -23), Vector2(4, 4), {"ax": Y * 2.5, "period": 5.0})
	p("h", Vector3(9, 15, -31), Vector2(6, 5), {"h": 7.0})

	room("h"); cp("h", 0, "~Boats come loose all the time. I looked it up.", 15)
	p("i", Vector3(0, 0, -13), Vector2(4.5, 4.5), {"ax": X * 6, "ax2": Z * 3.5, "period": 8.0})
	p("j", Vector3(0, 0, -27), Vector2(4.5, 4.5), {"ax": X * -6, "ax2": Z * 3.5, "period": 8.0})
	word(Vector3(15, 4, -30), "calm", "j")
	p("k", Vector3(0, 3, -40), Vector2(7, 6))

	room("k"); cp("k", 0, "~The 6:40 still runs late. Some things don't change!", 16)
	note("blotting paper gives nothing back.\ncross it on the ink you have.", Vector3(-2.5, 3, -2.8), 0, .009)
	p("l", Vector3(0, 0, -8.5), Vector2(4, 4), {"kind": "blot", "hint": {"ink": 0}})
	p("m", Vector3(5.5, .8, -15), Vector2(4, 4), {"kind": "blot", "hint": {"ink": 0}})
	p("n", Vector3(5.5, 7.2, -22.5), Vector2(6, 4), {"h": 8.0})
	p("q", Vector3(-3, 7.2, -26), Vector2(3.6, 3.6), {"kind": "blot", "hint": {"ink": 0}})
	p("r", Vector3(-14.5, 7.5, -30), Vector2(5, 5))

	room("r"); cp("r", 0, "~I'm told the harbour wall was in poor repair.", 14)
	note("old tickets don't hold for long.", Vector3(0, 3, -2.4), 0, .009)
	p("s", Vector3(0, .5, -7.5), Vector2(3.4, 3.4), {"kind": "crumble"})
	p("t", Vector3(4, 1.5, -14.5), Vector2(3.4, 3.4), {"kind": "crumble"})
	p("u", Vector3(4, 7.8, -21.5), Vector2(3.6, 3.6), {"kind": "crumble", "h": 1.2})
	word(Vector3(-7, 12, -23), "clear", "u")
	p("v", Vector3(4, 8.3, -33), Vector2(6, 5))

	room("v"); cp("v", 0, "~I'm told. I was told. People say.", 15)
	var d0 := drop(Vector3(0, 1.5, -13.5))
	p("w", Vector3(0, 1, -21), Vector2(5, 4), {"ax": X * 5, "period": 6.0, "via": [d0]})
	p("x", Vector3(0, 8, -29), Vector2(4.5, 4), {"ax": X * -5, "period": 6.0})
	var d1 := drop(Vector3(0, 8, -38))
	p("y", Vector3(0, 14.5, -46), Vector2(6, 5), {"via": [d1], "h": 5.0})

	room("y"); cp("y", PI * .5, "~What I mean is, it could have been the weather.", 17)
	p("z", Vector3(-9.5, 3, 0), Vector2(4, 4), {"ax": Y * 4, "period": 5.5})
	p("aa", Vector3(-17, 10, 2), Vector2(4, 4), {"kind": "blot", "h": 6.0})
	p("ab", Vector3(-24.5, 10.5, 2), Vector2(4, 4), {"ax": Z * 4, "period": 5.0, "hint": {"ink": 0}})
	word(Vector3(-25, 20, 11), "mine", "ab")
	p("ac", Vector3(-34, 17, 2), Vector2(5, 7), {"h": 9.0})

	room("ac"); cp("ac", PI * .5, "It was a flat calm. You said so at the time.", 17)
	p("ad", Vector3(-12, 0, 0), Vector2(4, 4), {"ax": Z * 6, "period": 6.0})
	p("ae", Vector3(-20, 7.5, 0), Vector2(4, 4), {"ax": Z * -6, "period": 6.0})
	p("af", Vector3(-28, 15, 0), Vector2(4, 4), {"ax": Z * 6, "period": 6.0})
	p("end", Vector3(-39, 16, 0), Vector2(9, 9)); goal("end")

func dress() -> void:
	Decor.along(self, ["hill0", "hill1", "hill2"], ["house", "lighthouse", "bollard", "tree", "house"], 22)
	Decor.boats(self, 9)
