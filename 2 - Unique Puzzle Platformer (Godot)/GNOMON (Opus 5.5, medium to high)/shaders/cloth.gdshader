shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;

uniform vec3 color : source_color = vec3(0.95, 0.93, 0.88);
uniform vec3 stripe_color : source_color = vec3(0.3, 0.45, 0.8);
uniform float stripes = 0.0;
uniform float flutter = 0.04;
uniform float phase = 0.0;
global uniform float occl_dist;
varying vec3 lpos;

void vertex() {
	lpos = VERTEX;
	float w = sin(TIME * 2.1 + VERTEX.x * 1.9 + phase) * 0.6 + sin(TIME * 3.3 + VERTEX.y * 2.7 + phase) * 0.4;
	VERTEX.z += w * flutter;
}

void fragment() {
	// cloth between the camera and the gnomon dissolves (dithered) so it never hides you
	float vd = length(VERTEX);
	if (vd < occl_dist - 0.7) {
		if (vd < 2.5) {
			discard;
		}
		// ordered 4x4 Bayer dither: a clean screen-door, not static
		ivec2 q = ivec2(FRAGCOORD.xy) % 4;
		int idx = q.x + q.y * 4;
		float bayer[16] = float[](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);
		if (bayer[idx] / 16.0 > 0.3) {
			discard;
		}
	}
	vec3 c = color;
	if (stripes > 0.0) {
		float s = step(0.5, fract(lpos.x * stripes));
		c = mix(c, stripe_color, s * 0.85);
	}
	float weave = 0.96 + 0.04 * sin(lpos.x * 180.0) * sin(lpos.y * 180.0);
	ALBEDO = c * weave;
	BACKLIGHT = c * 0.85;
	ROUGHNESS = 1.0;
}
