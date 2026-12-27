shader_type spatial;
render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled;

uniform vec3 color : source_color = vec3(1.0, 0.85, 0.45);
uniform float strength = 1.0;

void fragment() {
	float f = pow(clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.2);
	ALBEDO = color * (f * 2.4 + 0.15) * strength;
}
