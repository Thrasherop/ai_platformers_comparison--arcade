shader_type spatial;
render_mode cull_back;
uniform vec3 base : source_color = vec3(.95,.92,.85);
uniform vec3 rule : source_color = vec3(.6,.72,.8);
uniform vec3 hatch : source_color = vec3(.12,.14,.2);
uniform int style = 0;        // 0 plain 1 ruled 2 grid 3 columns 4 blot 5 tissue
uniform float emit = 0.0;
uniform float hatch_k = 0.55;
uniform vec3 seed = vec3(0.0);
uniform vec3 half_size = vec3(100.0);
varying vec3 op; varying vec3 on;
float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
float ln(float x,float w){ float fw=fwidth(x); float d=abs(fract(x-.5)-.5); return (1.-smoothstep(w,w+fw*1.2,d))*clamp(1.-fw*1.5,0.,1.); }
void vertex(){ op = VERTEX; on = NORMAL; }
void fragment(){
	vec3 q = op + seed; vec3 a = abs(on);
	vec2 uv = a.y>.6 ? q.xz : (a.x>a.z ? q.zy : q.xy);
	vec3 c = base;
	c *= .955 + .06*vn(uv*2.3) + .035*vn(uv*vec2(34.,30.));
	if (a.y>.6 && on.y>0.) {
		if (style==1) { c=mix(c,rule,ln(uv.y*1.15,.022)*.75); c=mix(c,vec3(.85,.35,.3),ln((uv.x-seed.x+half_size.x*.72)/200.,.00016)*.0); }
		else if (style==2) { c=mix(c,rule,max(ln(uv.x*1.0,.02),ln(uv.y*1.0,.02))*.6); c=mix(c,rule,max(ln(uv.x*.2,.007),ln(uv.y*.2,.007))*.8); }
		else if (style==3) { c=mix(c,rule,ln(uv.y*1.0,.02)*.5); c=mix(c,vec3(.8,.35,.28),ln(uv.x*.3,.012)*.6); }
		else if (style==4) { float b=smoothstep(.55,.75,vn(uv*1.1))*.5+smoothstep(.6,.7,vn(uv*2.7+9.))*.3; c=mix(c,hatch,b*.45); }
		else if (style==5) { c=mix(c,rule,ln((uv.x+uv.y)*1.2,.06)*.5); }
		vec2 e = half_size.xz-abs(op.xz); float m=min(e.x,e.y);
		c = mix(c, c*.86, 1.-smoothstep(.05,.13,m));
	} else if (a.y<.6 && half_size.x<90.) {
		float s = ln(op.y*7.0+vn(uv*.6)*.7,.07); c = mix(c, c*.72, s*.7);
	}
	ALBEDO = c; ROUGHNESS=.95; SPECULAR=.05; EMISSION = c*emit;
}
void light(){
	float n = clamp(dot(NORMAL,LIGHT),0.,1.)*ATTENUATION;
	float s = smoothstep(.02,.35,n);
	vec2 f = FRAGCOORD.xy;
	float h = smoothstep(.35,.65,abs(fract((f.x+f.y)*.085)-.5)*2.);
	s = mix(s, s*(1.-hatch_k*.35*h*(1.-s)), 1.);
	DIFFUSE_LIGHT += s*LIGHT_COLOR/3.14159;
}
