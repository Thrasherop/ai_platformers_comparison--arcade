# Procedural asset generation for GNOMON.
# Run: blender --background --factory-startup --python tools/blender_assets.py -- <out_dir>
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

argv = sys.argv
out_dir = argv[argv.index("--") + 1] if "--" in argv else "assets/models"
os.makedirs(out_dir, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, color, metal=0.0, rough=0.6, emit=None, emit_strength=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return m


def assign(obj, material):
    obj.data.materials.clear()
    obj.data.materials.append(material)


def apply_mods(obj):
    bpy.context.view_layer.objects.active = obj
    for m in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def shade_smooth(obj, angle=35):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(angle))
    except Exception:
        try:
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
        except Exception:
            bpy.ops.object.shade_smooth()
    obj.select_set(False)


def prism(name, pts2d, depth, bevel=0.0, segs=2):
    """Extrude 2D polygon (x,y) along Z (centered)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    front = [bm.verts.new((x, y, depth / 2)) for x, y in pts2d]
    back = [bm.verts.new((x, y, -depth / 2)) for x, y in pts2d]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    n = len(pts2d)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([front[i], back[i], back[j], front[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if bevel > 0:
        b = ob.modifiers.new("bev", "BEVEL")
        b.width = bevel
        b.segments = segs
        b.limit_method = "ANGLE"
    return ob


def cyl(name, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return o


def boolean_diff(target, cutter):
    m = target.modifiers.new("cut", "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.object = cutter
    try:
        m.solver = "EXACT"
    except Exception:
        pass
    apply_mods(target)
    bpy.data.objects.remove(cutter, do_unlink=True)


def export(name):
    path = os.path.join(out_dir, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=False, export_apply=True)
    print("EXPORTED", path)


# ------------------------------------------------------------------ GNOMON (player)
# Blender: Z up, -Y forward in glTF export becomes Godot -Z forward when +Y up conversion.
# We build: blade triangle in the X/Z plane (facing -Y = camera behind sees it), legs underneath.
reset()
bronze = mat("Bronze", (0.62, 0.36, 0.14), metal=0.9, rough=0.32)
patina = mat("Patina", (0.24, 0.55, 0.47), metal=0.3, rough=0.7)
dark = mat("Iron", (0.07, 0.06, 0.06), metal=0.6, rough=0.55)

# Blade: right triangle, vertical edge on the left (x=-0.32), foot along the bottom.
tri = [(-0.32, 0.0), (0.36, 0.0), (-0.32, 0.92)]
# build blade in XZ plane: prism built in XY then rotated so Y->Z
blade = prism("Blade", tri, 0.14, bevel=0.025, segs=3)
blade.rotation_euler = (math.radians(90), 0, 0)
bpy.context.view_layer.objects.active = blade
blade.select_set(True)
bpy.ops.object.transform_apply(rotation=True)
blade.select_set(False)
apply_mods(blade)
# Eye: hole through blade (along Y)
eye = cyl("EyeCut", 0.075, 0.6, loc=(-0.17, 0, 0.62), rot=(math.radians(90), 0, 0), verts=32)
boolean_diff(blade, eye)
blade.location.z = 0.22
assign(blade, bronze)
shade_smooth(blade)

# Base plate (the dial foot) - a thin rounded slab the blade stands on
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.02, 0, 0.2))
plate = bpy.context.active_object
plate.name = "Plate"
plate.scale = (0.78, 0.26, 0.06)
bv = plate.modifiers.new("bev", "BEVEL"); bv.width = 0.025; bv.segments = 3
apply_mods(plate)
assign(plate, patina)
shade_smooth(plate)

# Rivets on blade (patina dots)
for i, (x, z) in enumerate([(-0.25, 0.3), (0.05, 0.3), (-0.25, 0.9)]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=(x, -0.075, z + 0.0), segments=12, ring_count=8)
    r = bpy.context.active_object
    r.name = "Rivet%d" % i
    r.scale.y = 0.5
    assign(r, patina)

# Legs (separate objects so Godot can animate them). Pivot at the hip.
for side, x in (("L", -0.16), ("R", 0.2)):
    leg = cyl("Leg" + side, 0.045, 0.16, loc=(0, 0, -0.08))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, location=(0, -0.03, -0.17), segments=16, ring_count=10)
    foot = bpy.context.active_object
    foot.scale = (1.0, 1.5, 0.6)
    bpy.context.view_layer.objects.active = foot
    foot.select_set(True); bpy.ops.object.transform_apply(scale=True); foot.select_set(False)
    # join foot into leg
    leg.select_set(True); foot.select_set(True)
    bpy.context.view_layer.objects.active = leg
    bpy.ops.object.join()
    leg.select_set(False)
    # move origin to hip: geometry is already relative to hip at object origin
    leg.location = (x, 0, 0.19)
    assign(leg, dark)
    shade_smooth(leg)

export("gnomon")

# ------------------------------------------------------------------ HOUR STONE (checkpoint sundial)
reset()
stone = mat("Stone", (0.78, 0.72, 0.62), rough=0.85)
bronze = mat("Bronze", (0.62, 0.36, 0.14), metal=0.9, rough=0.35)
face = mat("DialFace", (0.86, 0.82, 0.72), rough=0.7)
# pedestal
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.32, depth=0.9, location=(0, 0, 0.45))
ped = bpy.context.active_object; ped.name = "Pedestal"
bv = ped.modifiers.new("bev", "BEVEL"); bv.width = 0.03; bv.segments = 2
apply_mods(ped); assign(ped, stone)
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.42, depth=0.12, location=(0, 0, 0.06))
b2 = bpy.context.active_object; b2.name = "Foot"; assign(b2, stone)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.55, depth=0.08, location=(0, 0, 0.94))
top = bpy.context.active_object; top.name = "DialFace"
bv = top.modifiers.new("bev", "BEVEL"); bv.width = 0.02; bv.segments = 2
apply_mods(top); assign(top, face); shade_smooth(top)
# hour ticks
for i in range(12):
    a = i / 12 * math.tau
    bpy.ops.mesh.primitive_cube_add(size=1, location=(math.cos(a) * 0.45, math.sin(a) * 0.45, 0.985), rotation=(0, 0, a))
    t = bpy.context.active_object; t.name = "Tick%d" % i
    t.scale = (0.1 if i % 3 == 0 else 0.06, 0.018, 0.01)
    assign(t, bronze)
# small gnomon (empty socket for checkpoints: a smaller blade that lights up when activated)
g = prism("DialGnomon", [(-0.02, 0), (0.4, 0), (-0.02, 0.3)], 0.03)
g.rotation_euler = (math.radians(90), 0, 0)
g.location = (-0.02, 0, 0.98)
assign(g, bronze)
export("hourstone")

# ------------------------------------------------------------------ GREAT DIAL (goal)
reset()
stone = mat("Stone", (0.8, 0.74, 0.64), rough=0.85)
bronze = mat("Bronze", (0.62, 0.36, 0.14), metal=0.9, rough=0.35)
face = mat("DialFace", (0.9, 0.86, 0.76), rough=0.65)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.4, depth=0.3, location=(0, 0, 0.15))
f = bpy.context.active_object; f.name = "GreatFace"
bv = f.modifiers.new("bev", "BEVEL"); bv.width = 0.05; bv.segments = 3
apply_mods(f); assign(f, face); shade_smooth(f)
bpy.ops.mesh.primitive_torus_add(major_radius=2.4, minor_radius=0.12, location=(0, 0, 0.3), major_segments=64, minor_segments=12)
rim = bpy.context.active_object; rim.name = "Rim"; assign(rim, bronze)
for i in range(12):
    a = i / 12 * math.tau
    bpy.ops.mesh.primitive_cube_add(size=1, location=(math.cos(a) * 1.95, math.sin(a) * 1.95, 0.32), rotation=(0, 0, a))
    t = bpy.context.active_object; t.name = "HourMark%d" % i
    t.scale = (0.5 if i % 3 == 0 else 0.3, 0.07, 0.04)
    assign(t, bronze)
# empty socket
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.32))
s = bpy.context.active_object; s.name = "Socket"; s.scale = (0.9, 0.2, 0.04); assign(s, bronze)
export("greatdial")

# ------------------------------------------------------------------ PAPER LANTERN
reset()
paper = mat("Paper", (1.0, 0.72, 0.38), rough=0.9, emit=(1.0, 0.55, 0.2), emit_strength=3.0)
wood = mat("Wood", (0.25, 0.13, 0.07), rough=0.8)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=24, ring_count=12, location=(0, 0, 0))
lan = bpy.context.active_object; lan.name = "LanternBody"; lan.scale = (1, 1, 1.25)
assign(lan, paper); shade_smooth(lan)
for z in (-0.5, 0.5):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.24, depth=0.1, location=(0, 0, z * 1.22))
    c = bpy.context.active_object; c.name = "Cap"; assign(c, wood)
for i in range(6):
    a = i / 6 * math.tau
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.012, location=(0, 0, 0), rotation=(math.radians(90), 0, a), major_segments=32, minor_segments=4)
    rib = bpy.context.active_object; rib.name = "Rib%d" % i; rib.scale = (1, 1.25, 1); assign(rib, wood)
export("lantern")

# ------------------------------------------------------------------ CYPRESS TREE
reset()
leaf = mat("Leaf", (0.12, 0.22, 0.12), rough=0.9)
bark = mat("Bark", (0.22, 0.15, 0.1), rough=0.9)
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.12, depth=1.2, location=(0, 0, 0.6))
tr = bpy.context.active_object; tr.name = "Trunk"; assign(tr, bark)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=12, location=(0, 0, 3.2))
cr = bpy.context.active_object; cr.name = "Crown"; cr.scale = (0.75, 0.75, 2.9)
d = cr.modifiers.new("disp", "DISPLACE")
tex = bpy.data.textures.new("n", "CLOUDS"); tex.noise_scale = 0.35
d.texture = tex; d.strength = 0.25
apply_mods(cr); assign(cr, leaf); shade_smooth(cr, 60)
export("cypress")

# ------------------------------------------------------------------ LAMP POST (iron, with glass head)
reset()
iron = mat("Iron", (0.06, 0.06, 0.07), metal=0.7, rough=0.5)
glass = mat("Glass", (1.0, 0.8, 0.5), rough=0.2, emit=(1.0, 0.62, 0.28), emit_strength=6.0)
cyl("Post", 0.06, 3.0, loc=(0, 0, 1.5)); assign(bpy.context.active_object, iron)
cyl("Base", 0.16, 0.3, loc=(0, 0, 0.15), verts=8); assign(bpy.context.active_object, iron)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.3, radius2=0.12, depth=0.45, location=(0, 0, 3.15))
h = bpy.context.active_object; h.name = "Head"; assign(h, glass)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.36, radius2=0.02, depth=0.22, location=(0, 0, 3.48))
c = bpy.context.active_object; c.name = "Cap"; assign(c, iron)
export("lamppost")

print("ALL_DONE")
