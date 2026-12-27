extends Level
## Draft 3. Borrowed speed: springs and draughts draw lines you could never draw alone.
func build() -> void:
	pal = "ledger"; Look.use(pal); title = "What I owe"
	var X := Vector3.RIGHT; var Z := Vector3.BACK; var Y := Vector3.UP
	p("a", Vector3.ZERO, Vector2(8, 8)); cp("a", 0, "Dear Odile, please find enclosed what I owe.", 13)
	note("!  is a way of borrowing height.", Vector3(-3, 2.6, -3.8), 0, .009)
	p("b", Vector3(0, 0, -8.5), Vector2(3, 3), {"kind": "spring", "power": 24.0})
	p("c", Vector3(0, 6, -15.5), Vector2(6, 5), {"h": 6.0})
	p("d", Vector3(5, 6, -23), Vector2(3, 3), {"kind": "spring", "power": 28.0})
	p("e", Vector3(5, 15.5, -31), Vector2(7, 6), {"h": 6.0})

	room("e"); cp("e", 0, "~One boat, clinker, fourteen foot, red: £1,150.", 13)
	note("fall from what you borrowed.\nit all counts.", Vector3(-2.6, 2.8, -2.9), 0, .009)
	p("f", Vector3(0, -2, -9), Vector2(3, 3), {"kind": "spring", "power": 26.0})
	p("g", Vector3(0, 13, -18), Vector2(6, 5), {"h": 12.0})
	p("h", Vector3(-9, 13.5, -21), Vector2(4, 4))
	word(Vector3(-20, 19, -21), "all summer", "h")
	p("i", Vector3(-9, 21, -28.5), Vector2(7, 5), {"h": 9.0})

	room("i"); cp("i", 0, "~Less depreciation.", 14)
	note("columns of warm air.", Vector3(-2.5, 2.8, -2.4), 0, .009)
	gust(Vector3(0, 1, -10), Vector3(5, 26, 5), Y * 13)
	p("j", Vector3(0, 9, -19), Vector2(5, 5), {"h": 3.0})
	gust(Vector3(9, 12, -23), Vector3(5, 22, 5), Y * 13)
	p("k", Vector3(18, 19, -27), Vector2(4.5, 4.5), {"h": 3.0})
	p("l", Vector3(18, 27, -34), Vector2(7, 5), {"h": 10.0})

	room("l"); cp("l", PI * .5, "~One anchor. One bailer. One tartan flask, contents unknown.", 14)
	note("the red pen strikes out anything it touches.", Vector3(-3, 3, 2), PI * .5, .009)
	bar(Vector3(-8, 1.2, 0), Vector3(3.2, .14, .14), {"spin": 2.0})
	p("m", Vector3(-9, 0, 0), Vector2(6, 6))
	bar(Vector3(-19, 1.2, 0), Vector3(3.4, .14, .14), {"spin": -2.4})
	p("n", Vector3(-19, 0, 0), Vector2(6, 6))
	p("q", Vector3(-28, 7, 0), Vector2(5, 5), {"h": 9.0})
	bar(Vector3(-34.5, 9.6, 0), Vector3(.14, .14, 3.6), {"ax": Y * 3.4, "period": 3.2})
	p("r", Vector3(-41, 8, 0), Vector2(6, 6))

	room("r"); cp("r", 0, "~Eleven years at four per cent.", 14)
	note("some draughts come and go.", Vector3(-2.4, 2.8, -2.8), 0, .009)
	gust(Vector3(0, 3, -10), Vector3(5, 24, 5), Y * 14, 70, 2.2, 1.6)
	p("s", Vector3(0, 8, -18.5), Vector2(4.5, 4.5), {"kind": "blot"})
	gust(Vector3(0, 9, -27.5), Vector3(5, 26, 5), Y * 14, 70, 2.2, 1.6, 1.9)
	p("t", Vector3(0, 17, -36), Vector2(5, 5), {"hint": {"ink": 0}})
	word(Vector3(11.5, 23, -36), "Saturdays", "t")
	p("u", Vector3(-8, 23.5, -39), Vector2(6, 5), {"h": 8.0})

	room("u"); cp("u", PI * .5, "~Your Saturdays, all that summer, up and down the shore, looking.", 15)
	gust(Vector3(-13, 2, 0), Vector3(16, 6, 6), X * 7, 40)
	p("v", Vector3(-13, 0, 0), Vector2(4.5, 4.5))
	p("w", Vector3(-24, 1, 0), Vector2(4, 4))
	p("x", Vector3(-24, 1, 8), Vector2(3, 3), {"kind": "spring", "power": 27.0})
	p("y", Vector3(-24, 16, 18), Vector2(6, 6), {"h": 8.0})

	room("y"); cp("y", PI, "~I can't get the column to add up.", 14)
	p("z", Vector3(0, 0, 9), Vector2(3, 3), {"kind": "spring", "power": 25.0})
	var d0 := drop(Vector3(0, 7, 18))
	p("aa", Vector3(0, 13, 28), Vector2(4.5, 4.5), {"via": [d0], "h": 5.0})
	bar(Vector3(7.5, 16, 28), Vector3(.14, .14, 3), {"ax": Y * 3.0, "period": 2.8})
	p("ab", Vector3(14, 14, 28), Vector2(4, 4))
	word(Vector3(14, 23.5, 28), "your hands", "ab")
	p("ac", Vector3(14, 21.5, 36), Vector2(7, 5), {"h": 9.0})

	room("ac"); cp("ac", PI, "There is an item I keep leaving off.", 16)
	gust(Vector3(0, 4, 11), Vector3(5, 30, 5), Y * 15, 70, 2.4, 1.4)
	p("ad", Vector3(0, 11, 20), Vector2(4, 4), {"kind": "blot", "h": 3.0})
	p("ae", Vector3(0, 11, 27), Vector2(3, 3), {"kind": "spring", "power": 28.0, "hint": {"ink": 0}})
	p("af", Vector3(0, 27, 36), Vector2(4.5, 4.5), {"h": 6.0})
	bar(Vector3(0, 29.5, 42.5), Vector3(4, .14, .14), {"spin": 2.6})
	p("end", Vector3(0, 28, 50), Vector2(9, 9)); goal("end")

func dress() -> void:
	Decor.along(self, ["hill2", "hill0"], ["pencil", "inkwell", "pencil", "stack", "tree"], 33)
	Decor.numbers(self, ["£1,150", "− 4%", "11 yrs", "14 ft", "= ?", "× 3", "carried fwd", "£0.00"])
