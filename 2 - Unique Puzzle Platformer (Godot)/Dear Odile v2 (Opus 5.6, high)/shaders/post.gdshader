shader_type spatial;
render_mode unshaded, fog_disabled, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled;
uniform sampler2D scr : hint_screen_texture, filter_linear;
uniform sampler2D dep : hint_depth_texture, filter_nearest;
uniform sampler2D nrm : hint_normal_roughness_texture, filter_nearest;
uniform vec3 ink : source_color = vec3(.1,.12,.18);
uniform float strength = .85;
uniform float vign = .25;
uniform vec3 wash : source_color = vec3(1.);
float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
void vertex(){ POSITION = vec4(VERTEX.xy, 1.0, 1.0); }
float ld(vec2 uv, mat4 ip){ float d=texture(dep,uv).r; vec4 v=ip*vec4(uv*2.-1.,d,1.); return -v.z/v.w; }
void fragment(){
	vec2 px = 1./VIEWPORT_SIZE; vec2 uv = SCREEN_UV;
	float boil = floor(TIME*5.);
	vec2 w = (vec2(vn(uv*VIEWPORT_SIZE*.022+boil*7.),vn(uv*VIEWPORT_SIZE*.022+31.+boil*7.))-.5)*2.2*px;
	vec2 u = uv+w; float r = 1.15*VIEWPORT_SIZE.y/1000.;
	vec2 ox=vec2(px.x*r,0.), oy=vec2(0.,px.y*r);
	float c=ld(u,INV_PROJECTION_MATRIX), a=ld(u+ox,INV_PROJECTION_MATRIX), b=ld(u-ox,INV_PROJECTION_MATRIX), d=ld(u+oy,INV_PROJECTION_MATRIX), e=ld(u-oy,INV_PROJECTION_MATRIX);
	float cd=min(c,500.);
	float lap = abs(min(a,500.)+min(b,500.)-2.*cd)+abs(min(d,500.)+min(e,500.)-2.*cd);
	float ed = smoothstep(.035,.11, lap/max(cd,.5));
	vec3 n0=texture(nrm,u).xyz*2.-1.; 
	float nd = distance(n0,texture(nrm,u+ox).xyz*2.-1.)+distance(n0,texture(nrm,u+oy).xyz*2.-1.);
	float en = smoothstep(.45,.95,nd)*(1.-smoothstep(40.,110.,cd));
	float k = max(ed,en*.8)*strength*(1.-smoothstep(120.,330.,cd)*.9);
	k *= .72+.4*vn(uv*VIEWPORT_SIZE*.05);
	vec3 col = texture(scr,uv).rgb;
	col = mix(col, ink, clamp(k,0.,1.));
	float g = vn(uv*VIEWPORT_SIZE*.8)*.5+vn(uv*VIEWPORT_SIZE*.33)*.5;
	col *= .975+.05*g;
	vec2 q=uv-.5; col = mix(col, col*wash, smoothstep(.25,.85,length(q*vec2(1.,.9)))*vign*2.);
	ALBEDO = col;
}
