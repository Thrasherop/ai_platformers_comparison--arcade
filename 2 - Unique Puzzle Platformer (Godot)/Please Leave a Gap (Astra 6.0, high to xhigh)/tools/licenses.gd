extends SceneTree

func _initialize() -> void:
	var output := FileAccess.open("res://build/GODOT-LICENSES.txt", FileAccess.WRITE)
	output.store_string("GODOT ENGINE\n\n" + Engine.get_license_text() + "\n\nTHIRD-PARTY COMPONENTS\n\n")
	var components := Engine.get_copyright_info()
	for component in components:
		output.store_string(str(component) + "\n\n")
	var licenses := Engine.get_license_info()
	for key in licenses:
		output.store_string(str(key) + "\n" + str(licenses[key]) + "\n\n")
	output.close()
	quit()
