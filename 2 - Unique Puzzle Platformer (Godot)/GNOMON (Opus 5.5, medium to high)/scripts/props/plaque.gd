class_name Plaque
extends Area3D
## An inscription. Text fades in on the HUD while you are near.

var text := ""
var radius := 4.0


func _ready() -> void:
	collision_layer = LightSystem.L_TRIGGER
	collision_mask = LightSystem.L_PLAYER
	var cs := CollisionShape3D.new()
	var s := SphereShape3D.new()
	s.radius = radius
	cs.shape = s
	add_child(cs)
	body_entered.connect(_on_enter)
	body_exited.connect(_on_exit)


func _on_enter(b: Node) -> void:
	if b is Player and Game.main and Game.main.hud:
		Game.main.hud.show_inscription(text, self)


func _on_exit(b: Node) -> void:
	if b is Player and Game.main and Game.main.hud:
		Game.main.hud.hide_inscription(self)
