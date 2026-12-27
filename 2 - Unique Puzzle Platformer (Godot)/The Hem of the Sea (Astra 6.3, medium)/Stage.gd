extends "res://Atelier.gd"

const Book=preload("res://Book.gd")
const CATCH=Vector3(0,.25,-5.35)
const SPEED=8.0
const EYE_Z=-3.55
const GRAVITY=28.0
const BOOST=11.0
const LENGTH=9.6
const GAIN=3.35
var room
var hero
var shadow
var cam
var scene
var eye
var dots=[]
var pads=[]
var ribbon=[]
var recording=[]
var captured=[]
var spool=0
var chapter=0
var unlocked=0
var page=0
var mode="title"
var clock=0.0
var world_time=0.0
var elapsed=0.0
var falls=0
var pos=Vector3.ZERO
var vel=Vector3.ZERO
var grounded=true
var surface=0
var grace=0.0
var buffer=0.0
var yaw=0.0
var pitch=.52
var right=Vector3.RIGHT
var ahead=Vector3.FORWARD
var mirror=false
var aim=0.0
var launch_z=0.0
var reach=LENGTH
var join_mark
var scenery_test=false
var width=1.0
var gate_range=1.0
var ride=0.0
var missed=false
var seam
var ui
var top
var tip
var status
var card
var heading
var sub
var menu
var foot
var progress
var audio=[]
var effects={}
var muted=false
var testing=false
var save_path
var move_pad=-1
var swing=0.0
var result=""
var flash=0.0
var wait_release=false

func _ready():
	testing="--qa" in OS.get_cmdline_user_args()
	scenery_test="--scenery" in OS.get_cmdline_user_args()
	var slot="hem-progress.cfg" if "--rehearsal" in OS.get_cmdline_user_args() else "hem-player.cfg"
	save_path=("res://" if OS.has_feature("editor") else OS.get_executable_path().get_base_dir()+"/")+slot
	if not testing and FileAccess.file_exists(save_path):
		var f=FileAccess.open(save_path,FileAccess.READ)
		unlocked=clampi(f.get_32(),0,30)
		chapter=mini(unlocked,29)
		spool=clampi(f.get_32(),0,Book.COUNTS[chapter/6]-1)
		elapsed=f.get_32()
		falls=f.get_32()
	page=chapter
	cam=Camera3D.new()
	add_child(cam)
	cam.fov=62
	cam.far=150
	hero=mouse()
	shadow=drum(self,Vector3.ZERO,.32,.02,INK)
	build_ui()
	sounds()
	load_room()
	show_menu()
	if testing:
		call_deferred("qa")

func save():
	if testing or chapter<unlocked:
		return
	unlocked=chapter
	var f=FileAccess.open(save_path,FileAccess.WRITE)
	if f:
		for v in [unlocked,spool,int(elapsed),falls]:
			f.store_32(v)

func sounds():
	for i in range(6):
		var player=AudioStreamPlayer.new()
		add_child(player)
		audio.append(player)
	for spec in [["jump",340,.14,340],["eye",760,.23,380],["seam",520,.48,260],["drop",290,.35,-200],["step",155,.07,-80],["bow",650,.76,330]]:
		var stream=AudioStreamWAV.new()
		stream.mix_rate=22050
		stream.format=AudioStreamWAV.FORMAT_16_BITS
		var bytes=PackedByteArray()
		for i in range(int(spec[2]*22050)):
			var t=i/22050.0
			var a=TAU*t*(spec[1]+spec[3]*t/spec[2]*.5)
			var wave=sin(a)+.32*sin(a*2.01)+.16*sin(a*3.04)
			if spec[0]=="bow":
				wave+=sin(a*1.5)*.45
			bytes.resize(i*2+2)
			bytes.encode_s16(i*2,int(4800*wave*minf(1,t*145)*pow(1-t/spec[2],2)))
		stream.data=bytes
		effects[spec[0]]=stream

func sound(key):
	if muted or testing:
		return
	var p=audio.pop_front()
	p.stream=effects[key]
	p.play()
	audio.push_back(p)

func label(parent,x,y,w,h,size,color,align=0):
	var a=Label.new()
	parent.add_child(a)
	a.position=Vector2(x,y)
	a.size=Vector2(w,h)
	a.horizontal_alignment=align
	a.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	a.add_theme_font_size_override("font_size",size)
	a.add_theme_color_override("font_color",color)
	a.add_theme_color_override("font_outline_color",Color("121024ce"))
	a.add_theme_constant_override("outline_size",6)
	return a

func panel(parent,x,y,w,h,color):
	var a=ColorRect.new()
	parent.add_child(a)
	a.position=Vector2(x,y)
	a.size=Vector2(w,h)
	a.color=color
	return a

func build_ui():
	ui=CanvasLayer.new()
	add_child(ui)
	panel(ui,0,0,1440,92,Color("151328dc"))
	panel(ui,0,812,1440,55,Color("151328dc"))
	top=label(ui,42,28,1000,50,30,CREAM)
	status=label(ui,880,30,516,44,22,MINT,2)
	progress=panel(ui,44,86,200,4,GOLD)
	tip=label(ui,0,802,1440,72,23,CREAM,1)
	card=panel(ui,0,0,1440,900,Color("100e224d"))
	panel(card,72,106,762,688,Color("18162df6"))
	panel(card,72,106,7,688,GOLD)
	panel(card,125,321,642,2,Color("85686580"))
	heading=label(card,125,144,676,54,21,GOLD)
	sub=label(card,121,207,694,92,51,CREAM)
	menu=label(card,125,342,695,272,22,Color("ffefd8"))
	foot=label(card,125,614,694,153,21,MINT)

func show_menu():
	card.visible=mode!="play"
	for n in [top,status,tip,progress]:
		n.visible=not card.visible
	if not card.visible:
		return
	heading.text="T H E   T I D E   T H E A T R E     /     A  M O U S E ’ S  T A L E"
	sub.text="The Hem of the Sea"
	menu.text="The last show is over. Fold the sea for storage.\n\nW A S D    Move       SHIFT    Walk       SPACE    Hold to jump\nQ / E    Turn view       Right drag    Orbit       C    Face route\nR    Retry spool       M    Sound       ESC    Pause\n\nMouse steering from screen centre\nHold middle to run or left to jump and run."
	foot.text="ENTER    "+("Begin" if unlocked==0 and spool==0 else "Continue")+"        ←  /  →    Choose set        X    Quit\n\n%02d   /   %s     ·     %s"%[page+1,Book.ACTS[page/6],Book.TITLES[page]]
	if mode=="pause":
		heading.text="I N T E R M I S S I O N      /      "+Book.ACTS[act].to_upper()
		sub.text=Book.TITLES[chapter]
		foot.text="ENTER    Resume       T    Set select       X    Save & quit\n\n"+Book.NOTES[chapter]
	elif mode=="end":
		heading.text="C U R T A I N    C A L L     /     9 0   S E A M S"
		sub.text="The sea is folded."
		menu.text="A note pinned inside the very last fold\n\n“Leave the moon plugged in.\nThe cleaners like to work by it.”\n\n                 — Ada, Pip and the night crew"
		foot.text="%d min    ·    %d retries\n\nT    Revisit a set         X    Quit"%[int(elapsed/60),falls]

func _input(e):
	if testing:
		return
	if e is InputEventMouseButton and mode=="play" and e.button_index==MOUSE_BUTTON_LEFT and e.pressed:
		buffer=.135
	if e is InputEventMouseMotion and mode=="play" and e.button_mask&MOUSE_BUTTON_MASK_RIGHT:
		yaw-=e.relative.x*.005
		pitch=clampf(pitch+e.relative.y*.004,.18,1.18)
	if not e is InputEventKey or not e.pressed or e.echo:
		return
	var k=e.keycode
	if k==KEY_M:
		muted=not muted
		if not muted: sound("eye")
	if mode=="play":
		match k:
			KEY_SPACE: buffer=.135
			KEY_R: retry()
			KEY_ESCAPE: mode="pause"
			KEY_C:
				var facing=(ribbon.back()-CATCH) if ribbon.size()>0 else Vector3.FORWARD
				if surface==-2 and (pos-CATCH).dot(ahead)>reach-2.0: facing=pads[2].p-pos
				if surface>=2 and surface<pads.size()-1: facing=pads[surface+1].p-pos
				yaw=atan2(-facing.x,-facing.z)
				pitch=.52
	else:
		if k==KEY_X:
			save()
			get_tree().quit()
		elif k==KEY_T:
			mode="title"
			page=mini(chapter,29)
		elif mode=="title" and k in [KEY_LEFT,KEY_RIGHT]:
			page=wrapi(page+(1 if k==KEY_RIGHT else -1),0,mini(unlocked+1,30))
		elif mode=="pause" and k in [KEY_ENTER,KEY_ESCAPE]:
			mode="play"
		elif mode=="title" and k==KEY_ENTER:
			if page!=chapter:
				chapter=page
				spool=0
				load_room()
			mode="play"
			camera_update(1)
	show_menu()

func add_pad(p,w,d,kind):
	var n=null if testing and not scenery_test else pad(p,w,d,kind)
	if n: n.reparent(room,false)
	pads.append({"p":p,"w":w,"d":d,"kind":kind,"node":n,"base":p})

func load_room():
	var old=act
	act=chapter/6
	if (not testing or scenery_test) and (scene==null or old!=act):
		if scene: scene.free()
		scene=preload("res://Atelier.gd").new()
		add_child(scene)
		scene.act=act
		scene.backdrop()
	if room: room.free()
	room=group(self)
	pads.clear()
	dots.clear()
	seam=null
	clock=0
	var signum=1 if spool%2==0 else -1
	var angle=deg_to_rad(Book.TURNS[chapter][spool])
	ahead=Vector3(sin(angle),0,-cos(angle))
	right=ahead.cross(Vector3.UP)
	mirror=act==2 or (act==4 and (spool+chapter)%3!=1)
	aim=Book.BENDS[chapter]*signum
	launch_z=0
	if chapter>=4 and (chapter+spool)%3==1: launch_z=.77
	if chapter>=9 and (chapter+spool)%5==2: launch_z=-.68
	width=[1.14,.91,.79,.76,.68][act]
	gate_range=[1.44,1.02,.86,.82,.73][act]
	ride=0 if act<3 else 1.32+spool*.13
	add_pad(Vector3.ZERO,4.2,3.8,0)
	add_pad(CATCH,5.6,3.8,1)
	var far=CATCH+ahead*(LENGTH+launch_z*2.65+5.55+.17*act)+right*aim*GAIN*(-1 if mirror else 1)
	far.y=1.84+.18*(chapter%3)
	var size=3.4-.28*act
	add_pad(far,size,size,2)
	move_pad=-1
	var hops=1+int(chapter>=2)+int(chapter>=8)+int(chapter>=19)+int(chapter>=26)
	for j in range(hops):
		var end=j==hops-1
		var lateral=0 if chapter<2 else (2.25+.29*act)*signum*(1 if j%2 else -1)
		var bend=0.0
		if chapter>=6:
			match (chapter+spool)%4:
				0: bend=signum*j*.48
				1: bend=-signum*.8 if j%2==0 else signum*.22
				2: bend=signum*sin(j*1.7)*.63
		far=far+(ahead*(5.6 if chapter<2 else 5.25)+right*lateral).rotated(Vector3.UP,bend)
		far.y+=.86 if (j+spool)%3!=2 else -.65
		var span=3.6 if end else size-.16*(j%2)
		add_pad(far,span,span,4 if end else 3)
		if end and pads.back().node:
			var approach=pads[-2].p-far
			pads.back().node.get_node("Door").rotation.y=atan2(approach.x,approach.z)
		if chapter>=21 and j==1:
			move_pad=pads.size()-1
			swing=1.15+spool*.17
	eye=group(room)
	if not testing or scenery_test:
		var color=PINK if mirror else GOLD
		ring(eye,Vector3.ZERO,gate_range+.12,.065,color,1.1).rotation.x=PI/2
		rod(eye,Vector3.UP*(gate_range+.12),Vector3.UP*10,.038,color)
		for i in range(12):
			var a=i*TAU/12
			bead(eye,Vector3(cos(a),sin(a),0)*(gate_range+.12),Vector3.ONE*.126,CREAM,1)
		var arrow=group(room,CATCH+Vector3.UP*.07)
		arrow.rotation.y=-angle
		rod(arrow,Vector3.ZERO,Vector3.FORWARD*1.3,.072,color,1)
		for s in [-1,1]:
			rod(arrow,Vector3.FORWARD*1.3,Vector3(.38*s,0,-.87),.065,color,1)
		for i in range(13):
			dots.append(bead(room,Vector3.ZERO,Vector3.ONE*.115,MINT,1.25))
		var mark=Vector3(aim,.07,launch_z)
		drum(room,mark-Vector3.UP*.035,.54,.035,INK)
		ring(room,mark,.45,.066,MINT,.65)
		for s in [-1,1]:
			block(room,mark+Vector3(s*.68,0,0),Vector3(.26,.031,.085),MINT,.65)
			block(room,mark+Vector3(0,0,s*.68),Vector3(.085,.031,.26),MINT,.65)
		join_mark=ring(room,CATCH+Vector3.UP*.05,.43,.035,GOLD,1)
		rod(room,Vector3(aim,.07,-3.55),Vector3(aim,.07,-3.16),.048,GOLD,1)
		for i in range(3):
			var a=Vector3(aim,2.72,EYE_Z)+Vector3.UP*i*.19
			bead(room,a,Vector3.ONE*.095,MINT,1)
		if mirror:
			for s in [-1,1]:
				rod(eye,Vector3(.18*s,.32,0),Vector3(0,.53,0),.04,PINK,1)
		if move_pad>=0:
			var b=pads[move_pad].base-Vector3.UP*.52
			rod(room,b-right*2.4,b+right*2.4,.043,GOLD)
	top.text="%02d     %s   /   %s"%[chapter+1,Book.ACTS[act],Book.TITLES[chapter]]
	progress.size.x=1350.0*(chapter+float(spool)/Book.COUNTS[act])/30
	retry(false)
	animate_set()
	camera_update(1)

func retry(count=true):
	wait_release=not testing and mode=="play"
	if count:
		falls+=1
		sound("drop")
	if is_instance_valid(seam): seam.free()
	seam=null
	ribbon.clear()
	eye.visible=true
	reach=LENGTH
	recording.clear()
	captured.clear()
	missed=false
	pos=Vector3.ZERO
	vel=Vector3.ZERO
	yaw=0
	pitch=.52
	grounded=true
	surface=0
	buffer=0
	grace=.105
	hero.rotation.y=0
	flash=0
	result=""
	for dot in dots: dot.visible=true

func animate_set():
	eye.position=Vector3(aim+ride*sin(clock*(1.55+.14*spool)),2.53,EYE_Z)
	if move_pad>=0:
		var pad_data=pads[move_pad]
		pad_data.p=pad_data.base+right*swing*sin(clock*1.85)
		if pad_data.node: pad_data.node.position=pad_data.p

func mapped(t,x,y):
	return CATCH+ahead*(t*reach)+right*x*GAIN*(-1 if mirror else 1)+Vector3.UP*(.035+.76*y*smoothstep(.06,.43,t))

func stitch():
	ribbon=[CATCH+Vector3.UP*.075]
	reach=LENGTH+captured[0].z*2.65
	var last_t=0.0
	for p in captured:
		var t=clampf((p.z-captured[0].z)/(EYE_Z-captured[0].z),0,1)
		if t>last_t+.033 or t>=1:
			ribbon.append(mapped(t,p.x-captured[0].x*(1-t),p.y))
			last_t=t
	if testing and not scenery_test: return
	seam=group(room)
	eye.visible=false
	for dot in dots: dot.visible=false
	for i in range(1,ribbon.size()):
		var a=ribbon[i-1]
		var b=ribbon[i]
		var d=b-a
		var strip=group(seam,(a+b)/2)
		strip.basis=Basis(right,Vector3.UP,-d.normalized())
		var len=d.length()+.035
		block(strip,Vector3(0,-.083,0),Vector3(width*2,.16,len),Color("159980") if i%2 else Color("1ea58b"),.24)
		for s in [-1,1]:
			block(strip,Vector3(s*(width-.05),0,0),Vector3(.095,.035,len),MINT,.72)
		if i%2:
			block(strip,Vector3(0,.01,0),Vector3(.07,.03,len*.73),CREAM,.5)
	sound("seam")
	result="Start at the brass circle    ·    C faces the ribbon    /    R restitches"
	flash=3

func ground_at(p,ceiling):
	var best=-100.0
	var id=-1
	for i in range(pads.size()):
		var b=pads[i]
		var q=p-b.p
		if b.p.y<=ceiling and b.p.y>best and abs(q.x)<b.w*.5+.115 and abs(q.z)<b.d*.5+.115:
			best=b.p.y
			id=i
	if not ribbon.is_empty():
		var t=(p-CATCH).dot(ahead)
		if t>=-.12 and t<=reach+.12:
			for i in range(1,ribbon.size()):
				var a=ribbon[i-1]
				var b=ribbon[i]
				if (b-CATCH).dot(ahead)+.001<t and i<ribbon.size()-1: continue
				var factor=clampf((p-a).dot(ahead)/(b-a).dot(ahead),0,1)
				var c=a.lerp(b,factor)
				if abs((p-c).dot(right))<width+.105 and c.y<=ceiling and c.y>best:
					best=c.y
					id=-2
				break
	return Vector2(best,id)

func finish():
	sound("bow")
	spool+=1
	if spool==Book.COUNTS[act]:
		spool=0
		chapter+=1
	save()
	if chapter>=30:
		mode="end"
		show_menu()
		return
	load_room()

func tick(dt,dir,held):
	clock+=dt
	elapsed+=dt
	flash-=dt
	var carry=Vector3.ZERO
	if grounded and surface>=0: carry=pads[surface].p
	animate_set()
	if grounded and surface>=0: pos+=pads[surface].p-carry
	var speed=dir*SPEED
	var v=Vector3(vel.x,0,vel.z).move_toward(speed,(95 if grounded else 53)*dt)
	vel.x=v.x
	vel.z=v.z
	if grounded: grace=.104
	else: grace-=dt
	if buffer>0 and grace>0:
		if surface==0:
			recording=[pos]
			captured.clear()
			missed=false
		vel.y=BOOST
		grounded=false
		grace=0
		buffer=0
		sound("jump")
	buffer-=dt
	if not held and vel.y>4.8: vel.y=4.8
	vel.y-=GRAVITY*dt
	var prev=pos
	pos+=vel*dt
	if not recording.is_empty() and captured.is_empty() and not missed:
		recording.append(pos)
		if prev.z>EYE_Z and pos.z<=EYE_Z:
			if Vector2(pos.x-eye.position.x,pos.y+.62-eye.position.y).length()<=gate_range:
				captured=recording.duplicate()
				sound("eye")
			else:
				missed=true
		elif recording.size()>200: missed=true
	var g=ground_at(pos,prev.y+(.25 if grounded else .025))
	var was=grounded
	grounded=vel.y<=0 and pos.y<=g.x+(.21 if was else .0001) and g.y!=-1
	if grounded:
		pos.y=g.x
		vel.y=0
		surface=int(g.y)
		if not was:
			if surface==1 and ribbon.is_empty():
				if captured.is_empty():
					result="Eye missed    ·    R to retry, or jump back to brass"
					flash=60
				else: stitch()
			elif surface==0:
				if not ribbon.is_empty(): retry(false)
				else:
					flash=0
					missed=false
					recording.clear()
					captured.clear()
					sound("step")
			else: sound("step")
		if surface==pads.size()-1:
			finish()
			return
	if pos.y< -4.1: retry()

func camera_update(dt):
	var back=Vector3.BACK.rotated(Vector3.UP,yaw)
	var target=pos+Vector3.UP*.97-back*1.45
	target.y-=clampf(vel.y*.022,-.18,.24)
	if mode=="title":
		target=Vector3(-5.8,1,-1.2)
		back=Vector3(.58,.0,.815)
	var desired=target+(back*cos(pitch)+Vector3.UP*sin(pitch))*9.3
	cam.position=cam.position.lerp(desired,1-exp(-19*dt))
	cam.look_at(target)

func _physics_process(dt):
	if testing or mode!="play": return
	yaw+=float(int(Input.is_key_pressed(KEY_Q))-int(Input.is_key_pressed(KEY_E)))*dt*2.6
	var d=Vector3(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),0,int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W)))
	var leap=Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
	if (leap or Input.is_mouse_button_pressed(MOUSE_BUTTON_MIDDLE)) and d==Vector3.ZERO:
		var cursor=get_viewport().get_mouse_position()-get_viewport().get_visible_rect().size*.5
		if abs(cursor.x)<24: cursor.x=0
		if abs(cursor.y)<24: cursor.y=0
		d=Vector3(cursor.x,0,cursor.y)
	if wait_release:
		if d==Vector3.ZERO or buffer>0: wait_release=false
		else: d=Vector3.ZERO
	var pace=.36 if Input.is_key_pressed(KEY_SHIFT) else 1.0
	tick(dt,d.normalized().rotated(Vector3.UP,yaw)*pace,Input.is_key_pressed(KEY_SPACE) or leap)

func _process(dt):
	if testing: return
	world_time+=dt
	if mode=="pause" or mode=="end": return
	camera_update(dt)
	hero.position=pos
	var speed=Vector2(vel.x,vel.z).length()
	if speed>.25:
		hero.rotation.y=lerp_angle(hero.rotation.y,atan2(-vel.x,-vel.z),1-exp(-22*dt))
	var step=sin(world_time*21)*minf(1,speed/7) if grounded else .65
	hero.get_node("Left").position.z=-.09+.16*step
	hero.get_node("Right").position.z=-.09-.16*step
	hero.get_node("Scarf").rotation.x=.37+.18*sin(world_time*9)-speed*.038
	hero.scale.y=1+.024*sin(world_time*4)+abs(step)*.036
	var g=ground_at(pos,pos.y+.21)
	shadow.visible=g.y!=-1
	shadow.position=Vector3(pos.x,g.x+.04,pos.z)
	status.text="SPOOL   %d / %d      ·      %s"%[spool+1,Book.COUNTS[act],"REFLECTED" if mirror else "DIRECT"]
	if ribbon.is_empty():
		reach=LENGTH+clampf(pos.z if recording.is_empty() or (grounded and surface==0) else recording[0].z,-2,2)*2.65
		var x=aim
		if not captured.is_empty(): x=captured.back().x
		elif not grounded: x=clampf(pos.x+vel.x*maxf(0,(pos.z-EYE_Z)/maxf(-vel.z,2)),-2.6,2.6)
		else: x=pos.x
		for i in range(dots.size()):
			var t=(i+1)/13.0
			dots[i].position=mapped(t,x*t,2.05*sin(t*1.72))
	if wait_release: tip.text="Release movement keys to start the next cast"
	elif flash>0: tip.text=result
	elif clock<4.8 and spool==0: tip.text=Book.NOTES[chapter]
	elif surface==0 and grounded:
		tip.text="Stand in mint   ·   Hold SPACE + W through the eye"+("   ·   Time the crossing" if ride else "   ·   Start farther back for length")
	elif surface>=2 or (surface==-2 and (pos-CATCH).dot(ahead)>reach-2.0): tip.text="Follow the buttons to the gold doorway     /     C   face next board"
	else: tip.text="Follow the seam    ·    Jump near its tip for the mint board    ·    R to recast"

func qa():
	var errors=0
	var clearance=INF
	var total=0
	const dt=1.0/120
	mode="play"
	# A short hop must miss the eye, and a fall must reset the cast.
	buffer=.12
	for frame in range(180): tick(dt,Vector3.FORWARD if falls==0 else Vector3.ZERO,false)
	if falls!=1 or not ribbon.is_empty() or not grounded or surface!=0: errors+=1
	retry(false)
	for frame in range(35): tick(dt,Vector3.RIGHT,true)
	buffer=.12
	tick(dt,Vector3.RIGHT,true)
	if vel.y<9: errors+=1
	retry(false)
	buffer=.12
	for frame in range(90): tick(dt,Vector3.FORWARD,true)
	buffer=.12
	for frame in range(5): tick(dt,Vector3.ZERO,true)
	if ribbon.is_empty() or vel.y<9: errors+=1
	retry(false)
	if not ribbon.is_empty() or not captured.is_empty() or not eye.visible: errors+=1
	print("Retry / coyote / jump buffer / clear errors: ",errors)
	for level in range(30):
		for index in range(Book.COUNTS[level/6]):
			chapter=level
			spool=index
			mode="play"
			load_room()
			for index_pad in range(pads.size()):
				var board=pads[index_pad]
				var edge=Vector2(board.p.x,board.p.z+13).length()+Vector2(board.w,board.d).length()*.5
				if index_pad==move_pad: edge+=swing
				clearance=minf(clearance,RADII[act]-9.0-edge)
			var stage=0
			var target=2
			var retries=falls
			for frame in range(2300):
				var direction=Vector3.ZERO
				if stage==0:
					var offset=Vector3(aim,0,launch_z)-pos
					if offset.length()>.025:
						direction=(offset*2.85).limit_length()
					elif vel.length()<.3 and abs(ride*sin((clock+.48+launch_z/8)*(1.55+.14*spool)))<gate_range*.45:
						stage=1
						buffer=.12
				if stage==1:
					direction=Vector3.FORWARD
					if grounded and surface==1:
						if ribbon.is_empty(): break
						stage=5
				if stage==5:
					direction=((CATCH-pos)*Vector3(1,0,1)*2).limit_length()
					if (CATCH-pos).length()<.19: stage=2
				if stage==2:
					var t=(pos-CATCH).dot(ahead)
					var look=clampf((t+1.3)/reach,0,1)
					direction=(CATCH.lerp(ribbon.back(),look)-pos)*Vector3(1,0,1)
					direction=direction.normalized()
					if t>reach-.28:
						stage=3
						buffer=.12
				if stage==3:
					if grounded and surface==target:
						target+=1
						stage=4
					if stage==3 or stage==4:
						var goal=pads[target].p
						var diff=(goal-pos)*Vector3(1,0,1)
						direction=diff.normalized()
						if stage==4 and diff.length()<5.65:
							buffer=.12
							stage=3
				elif stage==4:
					var goal=pads[target].p
					if target==move_pad:
						goal=pads[target].base+right*swing*sin((clock+.76)*1.85)
					var diff=(goal-pos)*Vector3(1,0,1)
					direction=diff.normalized()
					if surface==move_pad and grounded and (goal-pads[surface].p).length()>6.4:
						direction=((pads[surface].p-pos)*2).limit_length()
					elif diff.length()<5.65 or not grounded:
						buffer=.12
						stage=3
				tick(dt,direction,true)
				if chapter!=level or spool!=index or falls!=retries: break
			total+=1
			if chapter==level and spool==index:
				print("FAIL ",level+1,".",index+1," stage ",stage," pad ",target," pos ",pos," surface ",surface)
				errors+=1
	print("Minimum clearance to scenery: ",clearance)
	if clearance<10.0: errors+=1
	print("QA ",total-errors," / ",total," completed")
	get_tree().quit(errors)
