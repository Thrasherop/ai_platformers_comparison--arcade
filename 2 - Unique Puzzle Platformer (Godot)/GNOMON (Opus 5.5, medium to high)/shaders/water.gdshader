shader_type spatial;
render_mode specular_schlick_ggx;

uniform vec3 deep : source_color = vec3(0.05, 0.2, 0.3);
uniform vec3 shallow : source_color = vec3(0.2, 0.5, 0.55);
uniform float flow = 0.0;
uniform sampler2D noise_tex : hint_default_white, filter_linear_mipmap, repeat_enable;
varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = wpos.xz * 0.06;
	float n1 = texture(noise_tex, uv + vec2(TIME * 0.012, TIME * (0.01 + flow))).r;
	float n2 = texture(noise_tex, uv * 2.7 - vec2(TIME * 0.02, -TIME * flow * 2.0)).r;
	vec3 nrm = normalize(vec3((n1 - 0.5) * 0.9, 1.0, (n2 - 0.5) * 0.9));
	NORMAL = normalize((VIEW_MATRIX * vec4(nrm, 0.0)).xyz);
	ALBEDO = mix(deep, shallow, n1 * 0.6 + n2 * 0.2);
	ROUGHNESS = 0.06;
	METALLIC = 0.1;
	SPECULAR = 0.7;
}
