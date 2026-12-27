shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
// A sheet of mirror light (a box beam). Local Y runs along the beam.

uniform vec3 color : source_color = vec3(1.0, 0.85, 0.55);
uniform float intensity = 0.1;
uniform float beam_length = 10.0;
uniform sampler2D noise_tex : hint_default_white, filter_linear_mipmap, repeat_enable;
varying vec3 lpos;

void vertex() {
	lpos = VERTEX;
}

void fragment() {
	float along = clamp(lpos.y / beam_length + 0.5, 0.0, 1.0);
	float motes = texture(noise_tex, vec2(lpos.x * 0.08 + lpos.z * 0.05, along * 3.0 - TIME * 0.05)).r;
	float face = 0.55 + 0.45 * pow(1.0 - abs(dot(NORMAL, VIEW)), 2.0);
	float a = intensity * face * (0.6 + 0.8 * motes) * smoothstep(0.0, 0.04, along) * smoothstep(1.0, 0.9, along);
	// never fog the screen when the camera stands inside the sheet
	a *= smoothstep(0.6, 2.8, length(VERTEX));
	ALBEDO = color * a;
}
