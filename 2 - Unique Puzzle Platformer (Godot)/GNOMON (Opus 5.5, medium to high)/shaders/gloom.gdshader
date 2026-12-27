shader_type spatial;
render_mode specular_schlick_ggx;

uniform sampler2D noise_tex : hint_default_white, filter_linear_mipmap, repeat_enable;
varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = wpos.xz * 0.22 + wpos.y * 0.1;
	float n = texture(noise_tex, uv + vec2(TIME * 0.03, TIME * 0.017)).r;
	float m = texture(noise_tex, uv * 2.3 - vec2(TIME * 0.05, 0.0)).r;
	float veins = pow(1.0 - abs(n - m) * 2.0, 10.0);
	ALBEDO = vec3(0.02, 0.012, 0.035);
	EMISSION = vec3(0.55, 0.12, 0.85) * veins * 1.6 + vec3(0.12, 0.02, 0.2) * n;
	ROUGHNESS = 0.08;
	SPECULAR = 0.9;
}
