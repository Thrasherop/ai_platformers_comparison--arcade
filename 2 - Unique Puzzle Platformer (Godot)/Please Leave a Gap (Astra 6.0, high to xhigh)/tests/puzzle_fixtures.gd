class_name PuzzleFixtures
extends RefCounted

static func balance() -> Array[Vector3]:
	return [Vector3.ZERO, Vector3(-6,0,6), Vector3(-6,0,16), Vector3(6,0,16), Vector3(6,0,10), Vector3(0,0,10), Vector3.ZERO, Vector3(5,0,-9), Vector3(5,0,-17), Vector3(0,0,-24)]

static func delivery() -> Array[Vector3]:
	return [Vector3(0,2,0), Vector3(0,1,-8), Vector3(8,0,-16), Vector3(14,0,-20)]

static func archive() -> Array[Vector3]:
	return [Vector3.ZERO, Vector3(-5,0,-8), Vector3(-8.75,0,-8), Vector3(-8.75,6,-15.5), Vector3(-8.75,6,-18), Vector3(0,6,-14), Vector3(8.75,6,-18), Vector3(8.75,6,-20.5), Vector3(8.75,0,-28), Vector3(5,0,-28), Vector3(5,0,-19), Vector3(0,0,-25)]

static func flat_archive() -> Array[Vector3]:
	return [Vector3.ZERO, Vector3(-5,0,-8), Vector3(0,0,-14), Vector3(5,0,-20), Vector3(0,0,-25)]

static func order(good := true) -> Array[Vector3]:
	var path: Array[Vector3] = [Vector3.ZERO, Vector3(0,0,-4)]
	if not good: path.append(Vector3(0,0,-8)); path.append(Vector3(0,0,-4))
	path.append_array([Vector3(-8,0,-4), Vector3(-8,0,-8), Vector3(-8,0,-4), Vector3(0,0,-4), Vector3(0,0,-8), Vector3(6,0,-12), Vector3(6,0,-17), Vector3(9,0,-21), Vector3(0,0,-21), Vector3(0,0,-28)])
	return path

static func repair(good := true) -> Array[Vector3]:
	if not good: return [Vector3(-4,2.5,-8), Vector3(4,2.5,-14)]
	return [Vector3(-4,2.5,-8), Vector3(-4,2.5,-13), Vector3(4,2.5,-13), Vector3(4,2.5,-14)]

static func model(good := true) -> Array[Vector3]:
	var path: Array[Vector3] = [Vector3.ZERO, Vector3(-4,0,-2), Vector3(-4,2.5,-8)]
	var middle := repair(good)
	path.append_array(middle.slice(1))
	path.append_array([Vector3(6,0,-20), Vector3(6,0,-22)])
	return path

static func copy(good := true) -> Array[Vector3]:
	var path: Array[Vector3] = []
	for p in model(good): path.append(PuzzleSpec.project(p,4,1))
	return path
