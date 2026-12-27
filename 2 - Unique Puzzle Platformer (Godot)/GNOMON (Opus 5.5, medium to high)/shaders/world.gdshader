shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform vec3 side_color : source_color = vec3(0.8, 0.75, 0.65);
uniform vec3 top_color : source_color = vec3(0.55, 0.62, 0.35);
uniform float top_amount = 1.0;
uniform float lip = 0.14;
uniform float noise_scale = 0.16;
uniform float noise_strength = 0.28;
uniform float roughness_v = 0.9;
uniform float stripe = 0.0;
uniform float depth_darken = 10.0;
uniform float grid = 0.0;
uniform vec3 grid_color : source_color = vec3(0.5, 0.3, 0.2);
uniform sampler2D noise_tex : hint_default_white, filter_linear_mipmap, repeat_enable;
instance uniform float top_y = 1000.0;

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

float tri(vec3 p, vec3 n) {
	vec3 b = pow(abs(n), vec3(4.0));
	b /= (b.x + b.y + b.z);
	float x = texture(noise_tex, p.zy * noise_scale).r;
	float y = texture(noise_tex, p.xz * noise_scale).r;
	float z = texture(noise_tex, p.xy * noise_scale).r;
	return x * b.x + y * b.y + z * b.z;
}

void fragment() {
	float n1 = tri(wpos, wnrm);
	float n2 = tri(wpos * 4.1 + vec3(3.1), wnrm);
	float up = smoothstep(0.5, 0.85, wnrm.y);
	float below = top_y - wpos.y;
	float lipm = (1.0 - up) * (1.0 - smoothstep(lip * 0.6, lip, below + (n2 - 0.5) * 0.08));
	float topm = clamp(up + lipm, 0.0, 1.0) * top_amount;
	vec3 col = mix(side_color, top_color, topm);
	col *= 1.0 - noise_strength * 0.5 + noise_strength * (n1 * 0.7 + n2 * 0.3);
	if (stripe > 0.0) {
		float s = abs(fract(wpos.y * stripe) - 0.5);
		col *= mix(1.0, 0.86, (1.0 - smoothstep(0.0, 0.05, 0.5 - s)) * (1.0 - topm));
	}
	if (grid > 0.0) {
		vec2 g = abs(fract(wpos.xz * grid + vec2(0.5 * floor(wpos.z * grid), 0.0)) - 0.5);
		float line = 1.0 - smoothstep(0.44, 0.47, max(g.x, g.y));
		float tile_var = texture(noise_tex, floor(wpos.xz * grid) * 0.137).r;
		vec3 tcol = col * (0.9 + 0.2 * tile_var);
		col = mix(col, mix(tcol, grid_color, 1.0 - line), up);
	}
	// depth cue: faces far below their block's top are darker
	float dd = clamp(below / max(depth_darken, 0.01), 0.0, 1.0);
	col *= mix(1.0, 0.62, dd * (1.0 - up));
	ALBEDO = col;
	ROUGHNESS = roughness_v;
}
