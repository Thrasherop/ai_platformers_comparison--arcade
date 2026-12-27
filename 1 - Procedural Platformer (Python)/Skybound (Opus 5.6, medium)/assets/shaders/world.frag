#version 330 core
in vec3 v_world;
in vec3 v_norm;
in vec3 v_uv;
in vec4 v_color;
in float v_emit;

uniform sampler2DArray u_tex;
uniform vec3 u_cam;
uniform vec3 u_sun_dir;
uniform vec3 u_sun_color;
uniform vec3 u_ambient;
uniform vec3 u_fog_color;
uniform float u_fog;

out vec4 frag;

void main() {
    vec3 n = normalize(v_norm);
    vec3 base = texture(u_tex, vec3(v_uv.xy, floor(v_uv.z + 0.5))).rgb * v_color.rgb;
    float sun = max(dot(n, normalize(u_sun_dir)), 0.0);
    vec3 light = u_ambient * (0.86 + 0.20 * n.y) + u_sun_color * sun;
    vec3 c = mix(base * light, base * 1.25, clamp(v_emit, 0.0, 1.0));
    float d = length(v_world - u_cam) * u_fog;
    float f = 1.0 - exp(-d * d);
    frag = vec4(mix(c, u_fog_color, f * (1.0 - 0.45 * clamp(v_emit, 0.0, 1.0))), v_color.a);
}
