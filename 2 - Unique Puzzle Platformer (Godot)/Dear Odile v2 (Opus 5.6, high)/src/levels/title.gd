extends Level
func build() -> void:
	pal = "day"; Look.use(pal); title = ""
	sea_y = -5
	p("page", Vector3(-3, 0, 1), Vector2(26, 15), {"h": .5}); cp("page", 0, "")
	plats[0].base = Vector3.ZERO
	cps[0].node.visible = false
func spawn_pos(_i: int) -> Vector3: return Vector3(4.55, .05, .95)
func dress() -> void:
	var t := Look.label("Dear Odile", .034, true); add_child(t); t.rotation.x = -PI / 2; t.position = Vector3(-3.6, .03, -.2); t.font_size = 96
	Look.put(self, "pen", Vector3(8.2, .5, 5.4), 0, 1.0, Vector3(0, 0, 0)).rotation = Vector3(PI / 2, -.9, 0)
	Look.put(self, "inkwell", Vector3(8.0, 0, -3.5), .3, 1.0)
	Look.put(self, "crumple", Vector3(-13.4, .7, 5.6), .3, .9); Look.put(self, "crumple", Vector3(-12, .5, 7), 2.3, .7)
	var b := Look.put(self, "perhaps", Vector3(-16, -5, -34), 1.2, 2.2); Look.anim.append({"k": "sail", "n": b, "c": Vector3(-14, -4.6, -34), "d": Vector3(12, 0, 0), "s": .05, "ph": 0.0})
	Look.put(self, "lighthouse", Vector3(24, -5, -60), 0, 2.4); Look.put(self, "hill0", Vector3(34, -5.5, -72), 0, 20); Look.put(self, "hill1", Vector3(-46, -5.5, -90), 1, 24)
	for i in 5: var g := Look.put(self, "gull", Vector3.ZERO, 0, .7); Look.anim.append({"k": "gull", "n": g, "c": Vector3(-6, 6, -34), "r": 7.0 + i * 2.5, "s": .35 - .1 * (i % 2), "ph": i * 1.4})
