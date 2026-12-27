extends Node3D

const GOLD = Color("ffb54b")
const INK = Color("1b1633")
const MINT = Color("60f3cb")
const PINK = Color("ff5373")
const CREAM = Color("ffe4ae")
const PALETTE = ["195366","28468c","653971","17494f","782f52"]
var materials = {}
var meshes = {}
var act = 0
const RADII = [52.0, 62.0, 64.0, 69.0, 76.0]
var rng = RandomNumberGenerator.new()

func group(parent, p=Vector3.ZERO):
	var n = Node3D.new()
	parent.add_child(n)
	n.position=p
	return n

func part(parent, mesh, p, size, color, light=0.0):
	var m = MeshInstance3D.new()
	m.mesh=mesh
	var key=[color,light]
	if not materials.has(key):
		var mat=StandardMaterial3D.new()
		mat.albedo_color=color
		mat.roughness=0.76
		if light>0:
			mat.emission_enabled=true
			mat.emission=color
			mat.emission_energy_multiplier=light
		materials[key]=mat
	m.material_override=materials[key]
	parent.add_child(m)
	m.position=p
	m.scale=size
	return m

func block(parent,p,size,c,l=0.0):
	if not meshes.has("box"):
		meshes.box=BoxMesh.new()
	return part(parent,meshes.box,p,size,c,l)

func bead(parent,p,size,c,l=0.0):
	if not meshes.has("ball"):
		var b=SphereMesh.new()
		b.radial_segments=16
		b.rings=8
		meshes.ball=b
	return part(parent,meshes.ball,p,size,c,l)

func drum(parent,p,r,h,c,l=0.0):
	if not meshes.has("drum"):
		var b=CylinderMesh.new()
		b.radial_segments=32
		meshes.drum=b
	return part(parent,meshes.drum,p,Vector3(2*r,h/2,2*r),c,l)

func rod(parent,a,b,r,c,l=0.0):
	var d=b-a
	var n=drum(parent,(a+b)/2,r,d.length(),c,l)
	n.quaternion=Quaternion(Vector3.UP,d.normalized())
	return n

func ring(parent,p,r,w,c,l=0.0):
	var t=TorusMesh.new()
	t.inner_radius=r-w
	t.outer_radius=r+w
	t.rings=48
	t.ring_segments=8
	return part(parent,t,p,Vector3.ONE,c,l)

func mouse():
	var m=group(self)
	var fur=Color("af8992")
	var nose=Vector3(0,0.93,-0.48)
	bead(m,Vector3(0,.48,0),Vector3(.61,.83,.57),Color("244369"))
	bead(m,Vector3(0,.97,-.09),Vector3(.76,.66,.73),fur)
	bead(m,nose,Vector3(.41,.28,.39),CREAM)
	bead(m,nose+Vector3(0,.03,-.19),Vector3.ONE*.14,INK)
	for s in [-1,1]:
		bead(m,Vector3(s*.33,1.21,.02),Vector3(.46,.48,.19),fur)
		bead(m,Vector3(s*.33,1.21,-.04),Vector3(.34,.35,.12),PINK)
		bead(m,Vector3(s*.205,1.06,-.39),Vector3.ONE*.103,INK)
		bead(m,Vector3(s*.211,1.08,-.435),Vector3.ONE*.035,CREAM,1)
		bead(m,Vector3(s*.31,.52,-.09),Vector3(.16,.33,.17),CREAM)
		var f=bead(m,Vector3(s*.16,.12,-.09),Vector3(.245,.24,.4),GOLD)
		f.name="Left" if s==-1 else "Right"
		for j in range(3):
			rod(m,nose+Vector3(0,0,-.06),Vector3(s*.52,.85+.075*j,-.62),.009,CREAM)
	drum(m,Vector3(0,.77,0),.34,.15,PINK,.24)
	var scarf=block(m,Vector3(-.14,.64,.45),Vector3(.21,.08,.63),PINK,.22)
	scarf.rotation.x=.44
	scarf.name="Scarf"
	var last=Vector3(0,.33,.21)
	for i in range(1,10):
		var p=Vector3(.22*sin(i*.5),.32-.22*sin(i*.38),.21+i*.085)
		rod(m,last,p,.033,PINK)
		last=p
	return m

func pad(p,w,d,kind):
	var n=group(self,p)
	var accent=[GOLD,CREAM,MINT,Color("f39678"),GOLD][kind]
	var cloth=Color(PALETTE[act]).lightened(.12)
	block(n,Vector3(0,-.43,0),Vector3(w-.19,.72,d-.19),INK)
	block(n,Vector3(0,-.26,0),Vector3(w+.02,.08,d+.02),accent,.15)
	block(n,Vector3(0,-.12,0),Vector3(w,.24,d),cloth)
	for s in [-1,1]:
		block(n,Vector3(s*(w/2-.06),.008,0),Vector3(.11,.025,d),accent,.38)
		block(n,Vector3(0,.008,s*(d/2-.06)),Vector3(w,.025,.11),accent,.38)
		for j in range(int(w/.42)):
			block(n,Vector3(-w/2+.26+j*.42,.011,s*(d/2-.25)),Vector3(.19,.02,.04),CREAM,.28)
	if kind==0:
		drum(n,Vector3(0,-1.27,0),1.38,1.45,PINK)
		for i in range(7):
			drum(n,Vector3(0,-.79-i*.17,0),1.414,.04,GOLD)
		drum(n,Vector3(0,-2,0),1.75,.24,GOLD)
		ring(n,Vector3.ZERO,1.12,.035,GOLD,1)
		for s in [-1,1]:
			rod(n,Vector3(.45*s,.04,.1),Vector3(0,.04,-.45),.065,CREAM,1)
	elif kind==4:
		var door=group(n)
		door.name="Door"
		block(door,Vector3(0,2.48,.05),Vector3(2.38,.86,.08),INK)
		for s in [-1,1]:
			rod(door,Vector3(.46*s,2.52,.14),Vector3(0,2.19,.14),.07,GOLD,.64)
		for s in [-1,1]:
			rod(door,Vector3(s*1.2,0,0),Vector3(s*1.2,3,0),.085,GOLD,1)
			bead(door,Vector3(s*1.2,3,0),Vector3.ONE*.39,CREAM,2)
		block(door,Vector3(0,2.86,0),Vector3(2.4,.17,.15),GOLD,1)
		for i in range(9):
			bead(door,Vector3(-1+i*.25,2.58,.14),Vector3.ONE*.12,CREAM,2)
	else:
		for s in [-1,1]:
			rod(n,Vector3(s*.31,-.8,0),Vector3(s*.31,-3,0),.045,GOLD)
			bead(n,Vector3(s*.31,-3,0),Vector3(.22,.45,.22),accent)
	return n

func backdrop():
	rng.seed=41+act
	var sky=Color(PALETTE[act])
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=sky.darkened(.65)
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("f8daff")
	env.ambient_light_energy=.68
	env.fog_enabled=true
	env.fog_light_color=sky.lightened(.13)
	env.fog_density=.009
	env.adjustment_enabled=true
	env.adjustment_contrast=1.08
	env.adjustment_saturation=1.12
	get_viewport().world_3d.environment=env
	var sun=DirectionalLight3D.new()
	add_child(sun)
	sun.rotation_degrees=Vector3(-52,-34,0)
	sun.light_color=Color("ffdfab")
	sun.light_energy=1.22
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=48
	var rim=DirectionalLight3D.new()
	add_child(rim)
	rim.rotation_degrees=Vector3(-25,156,0)
	rim.light_color=Color("80dcff")
	rim.light_energy=.74
	var centre=Vector3(0,0,-13)
	var radius=RADII[act]
	drum(self,centre+Vector3.DOWN*11,80,.3,sky.darkened(.48))
	for i in range(36):
		var a=TAU*i/36
		var n=group(self,centre+Vector3(sin(a),0,cos(a))*radius)
		n.scale.x=radius/48.0
		n.rotation.y=a
		var h=rng.randf_range(5,18)
		block(n,Vector3(0,h/2-11,0),Vector3(8.6,h,1),sky.darkened(.45))
		rod(n,Vector3(-4,h-11,0),Vector3(4,h-11,0),.09,GOLD)
		for j in range(4):
			var x=j*2-3
			var y=12+sin(a*6)*2.4
			bead(n,Vector3(x,y,0),Vector3(3,6,3),Color("671e42") if j%2 else Color("962f4c"))
			bead(n,Vector3(x,y-3,-.7),Vector3.ONE*.32,GOLD,2)
		if i%3==0:
			rod(n,Vector3(0,-10,-3),Vector3(0,21,-3),.08,GOLD)
			var wheel=ring(n,Vector3(0,5,-3),2,.14,GOLD)
			wheel.rotation.x=PI/2
			for j in range(6):
				rod(wheel,Vector3.ZERO,Vector3(2,0,0).rotated(Vector3.UP,j*PI/3),.055,GOLD)
	for i in range(95):
		var p=Vector3(rng.randf_range(-41,41),rng.randf_range(-10,-8.6),rng.randf_range(-52,25))
		var wave=bead(self,p,Vector3(rng.randf_range(4,12),1.4,2.8),sky.lightened(rng.randf_range(.0,.25)))
		wave.rotation.z=rng.randf_range(-.3,.3)
	for i in range(160):
		var p=Vector3(rng.randf_range(-36,36),rng.randf_range(-8,15),rng.randf_range(-46,20))
		if abs(p.x)>7 or p.y>6 or p.y< -3:
			var light=bead(self,p,Vector3.ONE*rng.randf_range(.035,.13),CREAM,1.8)
			light.visibility_range_begin=10.0
			light.visibility_range_begin_margin=.6
			light.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var moon=centre+Vector3(.49*radius,9,-.82*radius)
	bead(self,moon,Vector3(8,8,.54),Color("efb868"),.32)
	ring(self,moon,4.4,.052,GOLD,1).rotation.x=PI/2
	for x in [-1,1]:
		rod(self,moon+Vector3(x*2,2,0),moon+Vector3(x*2,27,0),.045,GOLD)
	# Each department leaves its equipment hanging outside the playing area.
	for i in range(14):
		var a=i*TAU/14
		var rig=group(self,centre+Vector3(sin(a),0,cos(a))*(radius-5))
		rig.rotation.y=a
		rig.position.y=rng.randf_range(-5,2)
		rod(rig,Vector3.ZERO,Vector3.UP*24,.035,CREAM)
		match act:
			0:
				drum(rig,Vector3.ZERO,1.4,3.6,PINK if i%2 else MINT)
				for s in [-1,1]:
					drum(rig,Vector3.UP*s*1.9,1.8,.27,GOLD)
			1:
				for j in range(5):
					bead(rig,Vector3(j-2,sin(j*.9),0),Vector3(2.9,2.2,1.7),Color("93a6d9"))
					var p=Vector3(j-2,-2-rng.randf()*3,0)
					rod(rig,p,Vector3(j-2,0,0),.017,CREAM)
					bead(rig,p,Vector3(.26,.72,.26),MINT,.7)
			2:
				var glass=group(rig)
				glass.scale=Vector3(1,1.64,1)
				ring(glass,Vector3.ZERO,2,.14,GOLD,.24).rotation.x=PI/2
				bead(glass,Vector3.ZERO,Vector3(4,4,.15),Color("847cba"))
				for j in [-1,1]:
					rod(glass,Vector3(-1+j*.25,1,-.13),Vector3(1+j*.25,-1,-.13),.065,CREAM,.38)
			3:
				for j in [-1,1]:
					rod(rig,Vector3(j*1.7,0,0),Vector3(j*1.7,22,0),.06,GOLD)
				for j in range(5):
					block(rig,Vector3.UP*j*.62,Vector3(4.2,.5,1.5),GOLD if j==2 else INK)
			4:
				for j in range(6):
					var p=Vector3(j-2.5,sin(j*.64)*-1.4,0)
					if j: rod(rig,p,Vector3(j-3.5,sin((j-1)*.64)*-1.4,0),.046,INK)
					bead(rig,p,Vector3.ONE*.43,CREAM,2)
