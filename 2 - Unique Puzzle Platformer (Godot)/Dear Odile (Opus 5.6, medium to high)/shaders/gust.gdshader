shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 col : source_color = vec3(1.); uniform float amt = 1.0; uniform vec3 v = vec3(0.,1.,0.); uniform vec3 hs = vec3(1.);
varying vec3 op; varying vec3 on;
float h1(float p){ return fract(sin(p*127.1)*43758.5453); }
void vertex(){ op=VERTEX; on=NORMAL; }
void fragment(){
	vec3 d=normalize(v); float a=dot(op,d); float u = abs(d.y)>.5 ? (abs(on.x)>.5?op.z:op.x) : (abs(on.y)>.5 ? dot(op,cross(d,vec3(0,1,0))) : op.y);
	if (abs(dot(on,d))>.7) discard;
	float c=floor(u*2.2); float r=h1(c+3.); float y=a*.13 - TIME*length(v)*.09*(.7+.6*r)+r*9.; float s=fract(y);
	float w=abs(fract(u*2.2)-.5);
	float l=smoothstep(.10,.03,w)*smoothstep(.0,.25,s)*smoothstep(.62,.4,s)*step(.25,r);
	float ends = smoothstep(0.,1.5,abs(dot(hs,abs(d)))-abs(a));
	ALBEDO=col; ALPHA=(l*.75+.045)*amt*ends;
}
