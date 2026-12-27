extends Level
## Draft 1. The verb: fall, keep, go back over it, leave from the good part.
func build() -> void:
	pal = "day"; Look.use(pal); title = "I hope this finds you well"
	p("a", Vector3.ZERO, Vector2(9, 9)); cp("a", 0, "Dear Odile, I hope this finds you well.", 12)
	note("you are a comma.\nyour whole job is to make sure\nsomething comes next.", Vector3(0, 2.6, -4.2), 0, .009)
	p("b", Vector3(0, 0, -11), Vector2(5, 5))
	p("c", Vector3(3.5, 1.4, -19.5), Vector2(4.5, 4.5))
	p("d", Vector3(-1, 2.6, -28), Vector2(7, 6))

	room("d"); cp("d", 0, "~I have been meaning to write.", 15)
	# a wall with nothing to stand on: leap off the page, fall, keep, ride, jump
	p("e", Vector3(0, 5, -8), Vector2(9, 5), {"h": 9.0})
	note("too high to jump. so fall.", Vector3(-1.4, 4.1, -5.45), 0, .009)
	note("leap off the side and let yourself drop.\nHOLD left mouse to ride back up,\nand LET GO AT THE TOP.", Vector3(-1.4, 2.1, -5.45), 0, .0085)
	if visual or solo:
		demo = Demo.new(); demo.room = 1; demo.at = "d"; demo.from = o + Vector3(.9, .05, -1.6); demo.edge = 2.2; demo.fall = 4.6; demo.to = o + Vector3(2.6, 5, -7.6); demo.setup(self)
	p("f", Vector3(9.5, 5.6, -9), Vector2(5, 5))
	p("g", Vector3(10, 11.4, -17), Vector2(6, 5), {"h": 7.0})
	note("the further you fall,\nthe higher the top throws you.", Vector3(10, 9.6, -14.45), 0, .009)

	room("g"); cp("g", 0, "~It has been a while.", 17)
	p("h", Vector3(-8, 0, -4), Vector2(5, 5))
	p("i", Vector3(-9, 7.4, -11.5), Vector2(6, 5), {"h": 9.0})
	p("j", Vector3(-1, 8, -16), Vector2(4, 4))
	word(Vector3(8.5, 11, -18), "actually", "j")
	p("k", Vector3(-1, 15.4, -23), Vector2(7, 5), {"h": 10.0})

	room("k"); cp("k", 0, "~You may not remember me.", 16)
	note("height is distance, too.\nget thrown high, then steer.", Vector3(0, 3, -4), 0, .009)
	p("l", Vector3(0, 0, -14), Vector2(5, 5))
	p("m", Vector3(3, -1, -27.5), Vector2(5, 5))
	p("n", Vector3(-4, 0.5, -40), Vector2(5, 5))
	p("q", Vector3(-4, 6.8, -48), Vector2(7, 5), {"h": 8.0})

	room("q"); cp("q", 0, "You'd remember me. I still have your nine-sixteenths spanner.", 14)
	note("one line for every time you touch the page.\na drop of ink gives you another.", Vector3(0, 3, -3.5), 0, .009)
	var d0 := drop(Vector3(0, 1, -13.5))
	p("r", Vector3(0, 1.5, -20.5), Vector2(5, 5), {"via": [d0]})
	var d1 := drop(Vector3(5, 3.5, -29)); 
	p("s", Vector3(5, 9.7, -36), Vector2(6, 5), {"via": [d1], "h": 5.0})

	room("s"); cp("s", PI * .5, "~I was thinking of you, because of a rope I saw.", 16)
	p("t", Vector3(-9, 2, 0), Vector2(4, 4))
	p("u", Vector3(-16.5, 8, 0), Vector2(4, 5), {"h": 8.0})
	p("v", Vector3(-16.5, 9, 10), Vector2(4, 4))
	word(Vector3(-27, 9, 11), "the truth", "v")
	p("w", Vector3(-16.5, 17, 17.5), Vector2(7, 5), {"h": 9.0})

	room("w"); cp("w", PI, "~Anyway! No particular reason for writing.", 16)
	p("x", Vector3(0, -3, 12.4), Vector2(4, 4))
	p("y", Vector3(7, 3.5, 19.5), Vector2(4, 4), {"h": 7.0})
	var d2 := drop(Vector3(7, 4, 28)); var d3 := drop(Vector3(4, 5.5, 33))
	p("z", Vector3(1, 11.5, 43.5), Vector2(6, 6), {"via": [d3], "h": 7.0})

	room("z"); cp("z", PI, "~Well. I won't keep you.", 18)
	p("aa", Vector3(-7, 5.5, 5), Vector2(4, 4), {"h": 8.0})
	word(Vector3(-16, 7, 5), "sorry", "aa")
	p("ab", Vector3(-7, 12.5, 11.5), Vector2(4, 4), {"h": 8.0})
	p("ac", Vector3(4, 13, 14), Vector2(4, 4))
	p("ad", Vector3(4, 22, 21), Vector2(8, 6), {"h": 11.0})
	p("end", Vector3(4, 22, 32), Vector2(8, 8)); goal("end")

func dress() -> void:
	Decor.along(self, ["hill0", "hill1", "hill2"], ["inkwell", "envelope", "pen", "tree"], 11)
