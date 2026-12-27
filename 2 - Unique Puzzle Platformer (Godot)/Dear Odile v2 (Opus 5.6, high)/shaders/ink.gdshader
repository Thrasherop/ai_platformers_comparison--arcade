shader_type spatial;
render_mode cull_disabled;
uniform vec3 col : source_color = vec3(.1,.12,.2);
uniform float emit = 0.0;
uniform float age = 9.0;
uniform float total = 10.0;
uniform float glow = 0.0;
uniform float wet = 0.0;
// a line passing close to the camera thins to a hair, so it never hides the player (UV2.x = tube radius)
void vertex(){
	float k = smoothstep(3.5, 8.0, length((MODELVIEW_MATRIX * vec4(VERTEX, 1.)).xyz));
	VERTEX -= NORMAL * UV2.x * (1. - max(k, .1));
}
void fragment(){
	float front = clamp(age*4.5,0.,1.);
	float k = UV.x/max(total,.01);
	float dry = smoothstep(1.-front-.05, 1.-front+.05, k);
	float pulse = exp(-pow((k-(1.-front))*7.,2.))*(1.-smoothstep(.2,.6,age));
	float run = smoothstep(.75,1.,sin(UV.x*1.6 - TIME*9.))*glow;
	ALBEDO = mix(col*.75+.12, col, dry);
	EMISSION = col*emit*(.6+.6*dry) + vec3(1.,.85,.5)*(pulse*1.4) + (col*.5+vec3(.9,.7,.35))*(glow*.35+run*.6);
	ROUGHNESS = mix(.12,.45,dry); SPECULAR=.6;
}
