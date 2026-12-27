shader_type spatial;
uniform vec3 deep : source_color = vec3(.12,.16,.28);
uniform vec3 crest : source_color = vec3(.5,.6,.75);
uniform float rough = 1.0;
uniform vec3 pl = vec3(0.);
varying vec3 wp;
float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
float ht(vec2 p){ return vn(p*.09+TIME*.12)*1.5+vn(p*.23-TIME*.2)*.6; }
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; float h=(ht(wp.xz)-1.0)*rough*.7; VERTEX.y+=h; wp.y+=h; }
void fragment(){
	float v = ht(wp.xz)*3.2 + vn(wp.xz*.7+TIME*.3)*.35;
	float fw = fwidth(v); float l = 1.-smoothstep(.03,.03+fw*1.5,abs(fract(v)-.5)); l*=clamp(1.-fw*1.4,0.,1.);
	float d = distance(wp.xz,pl.xz); float drop = pl.y-wp.y;
	float ring = smoothstep(.12,.0,abs(d-1.2-.25*sin(TIME*5.)))*smoothstep(14.,2.,drop);
	ALBEDO = mix(deep, crest, l*.55+ring*.8+smoothstep(1.4,2.1,ht(wp.xz))*.18);
	ROUGHNESS=.35; SPECULAR=.4;
}
