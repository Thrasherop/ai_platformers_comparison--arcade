#version 330 core
// Sky gradient, sun and stars, plus an endless animated "sea" below the level.
in vec2 v_ndc;
uniform mat4 u_inv;       // inverse(projection * rotation-only view)
uniform vec3 u_cam;
uniform vec3 u_top;
uniform vec3 u_horizon;
uniform vec3 u_sun_dir;
uniform vec3 u_sun_color;
uniform vec3 u_sea_a;
uniform vec3 u_sea_b;
uniform float u_sea_y;
uniform float u_stars;
uniform float u_time;
uniform float u_fog;
out vec4 frag;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x),
               mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void main() {
    vec4 h = u_inv * vec4(v_ndc, 1.0, 1.0);
    vec3 d = normalize(h.xyz / h.w);
    vec3 c = mix(u_horizon, u_top, pow(clamp(d.y, 0.0, 1.0), 0.6));
    float s = max(dot(d, normalize(u_sun_dir)), 0.0);
    c += u_sun_color * (smoothstep(0.9975, 0.9985, s) + 0.25 * pow(s, 24.0));
    if (u_stars > 0.0 && d.y > 0.0) {
        vec2 g = vec2(atan(d.x, d.z) * 60.0, d.y * 90.0);
        float r = hash(floor(g));
        float dotp = smoothstep(0.35, 0.0, length(fract(g) - 0.5));
        c += u_stars * step(0.985, r) * dotp * smoothstep(0.0, 0.25, d.y);
    }
    if (d.y < -0.002 && u_cam.y > u_sea_y) {
        float t = (u_sea_y - u_cam.y) / d.y;
        vec2 p = u_cam.xz + d.xz * t;
        float n = noise(p * 0.12 + u_time * 0.12) * 0.6 + noise(p * 0.35 - u_time * 0.2) * 0.4;
        vec3 sea = mix(u_sea_a, u_sea_b, smoothstep(0.35, 0.75, n));
        float q = t * u_fog * 0.8;
        c = mix(sea, u_horizon, 1.0 - exp(-q * q));
    }
    frag = vec4(c, 1.0);
}
