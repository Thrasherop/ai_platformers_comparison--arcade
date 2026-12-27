shader_type sky;
uniform vec3 top : source_color; uniform vec3 hor : source_color; uniform vec3 cloud : source_color; uniform float stars=0.0; uniform vec3 sun : source_color=vec3(1.);
uniform vec3 sund = vec3(.3,.4,-.8);
uniform float cover = .5;
float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 p){ p+=vec2(50.); return vn(p)*.5+vn(p*2.1+3.)*.3+vn(p*4.3+7.)*.2; }
void sky(){
	float y = EYEDIR.y; vec3 c = mix(hor, top, smoothstep(-.02,.55,y));
	float an = atan(EYEDIR.x,-EYEDIR.z);
	float s = distance(EYEDIR,normalize(sund));
	c = mix(c, sun, 1.-smoothstep(.115,.12,s)); c = mix(c, sun*.35, (1.-smoothstep(.002,.005,abs(s-.128)))*.5);
	c += sun*.12*exp(-s*4.);
	vec2 p = vec2(an*3.,y*9.);
	float f = fb(p+vec2(TIME*.01,0.)); float m = smoothstep(1.-cover, 1.-cover+.03, f)*smoothstep(.0,.12,y)*(1.-smoothstep(.35,.7,y));
	c = mix(c, cloud, m*.8);
	float o = (1.-smoothstep(.0,.018,abs(f-(1.-cover))))*smoothstep(.0,.12,y)*(1.-smoothstep(.35,.7,y)); c = mix(c, c*.72, o*.6);
	if (stars>0.){ vec2 g=vec2(an*26.,y*46.); vec2 i=floor(g); float r=h2(i); vec2 q=fract(g)-.5; float cr=min(abs(q.x),abs(q.y)); c+= stars*step(.93,r)*smoothstep(.1,.0,cr)*smoothstep(.35,.0,length(q))*step(0.05,y)*(.6+.4*sin(TIME*2.+r*90.)); }
	COLOR = c;
}
