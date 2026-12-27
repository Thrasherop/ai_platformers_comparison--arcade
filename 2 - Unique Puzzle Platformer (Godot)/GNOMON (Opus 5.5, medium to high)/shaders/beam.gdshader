shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec3 color : source_color = vec3(1.0, 0.85, 0.55);
uniform float intensity = 0.35;
uniform sampler2D noise_tex : hint_default_white, filter_linear_mipmap, repeat_enable;
varying vec3 lpos;

void vertex() {
	lpos = VERTEX;
}

void fragment() {
	float fres = pow(clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.5);
	float along = clamp(UV.y, 0.0, 1.0);
	float motes = texture(noise_tex, vec2(UV.x * 2.0, UV.y * 3.0 - TIME * 0.08)).r;
	float a = fres * intensity * (0.7 + 0.6 * motes) * smoothstep(0.0, 0.08, along) * smoothstep(1.0, 0.85, along);
	// a shaft the camera sits in would fog the whole screen: fade the surface near the lens
	a *= smoothstep(0.6, 2.8, length(VERTEX));
	ALBEDO = color * a;
}
