extends Level
## physics bench
func build() -> void:
	pal = "day"; Look.use(pal)
	p("a", Vector3(0,0,0), Vector2(6,6)); cp("a", 0, "")
	p("j5", Vector3(0,0,-10), Vector2(4,4))
	p("j6", Vector3(0,0,-20.2), Vector2(4,4))
	p("j7", Vector3(0,0,-31.2), Vector2(4,4))
	p("j8", Vector3(0,0,-43), Vector2(4,4))
	p("j9", Vector3(0,0,-56), Vector2(4,4))
	p("j11", Vector3(0,0,-71), Vector2(4,4))
	p("u2", Vector3(0,2,-77), Vector2(4,4))
	p("u25", Vector3(0,4.5,-83), Vector2(4,4))
	p("u4", Vector3(0,8.5,-89), Vector2(4,4))
	p("u6", Vector3(0,14.5,-95), Vector2(4,4))
	p("u8", Vector3(0,22.5,-101), Vector2(4,4))
	p("u10", Vector3(0,32.5,-107), Vector2(4,4))
	p("w", Vector3(0,32.5,-125), Vector2(4,4))
	sea_y = -14
