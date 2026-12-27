#version 120
varying vec3 v_world;
varying vec3 v_normal;
varying vec3 v_color;
varying vec4 v_face;
varying float v_emissive;

uniform vec3 u_light_dir;     // direction the light travels
uniform float u_ambient;
uniform vec3 u_fog_color;
uniform float u_fog_start;
uniform float u_fog_end;
uniform vec3 u_cam;

void main() {
    vec3 n = normalize(v_normal);
    vec3 c = v_color;

    // 1m checker pattern so depth and distance are readable
    float checker = mod(floor(v_face.x) + floor(v_face.y), 2.0);
    c *= mix(0.88, 1.0, checker);

    // dark outline on every box edge
    float edge = min(min(v_face.x, v_face.z - v_face.x), min(v_face.y, v_face.w - v_face.y));
    c *= mix(0.55, 1.0, smoothstep(0.02, 0.09, edge));

    float diff = max(dot(n, -u_light_dir), 0.0);
    float top = max(n.y, 0.0) * 0.08;
    vec3 lit = c * (u_ambient + top + diff * (1.0 - u_ambient));
    lit = mix(lit, v_color * 1.15, min(v_emissive, 1.0));

    float d = length(v_world - u_cam);
    float f = clamp((d - u_fog_start) / (u_fog_end - u_fog_start), 0.0, 1.0);
    if (v_emissive > 1.5) f = 0.0;   // beacons shine through fog
    gl_FragColor = vec4(mix(lit, u_fog_color, f), 1.0);
}
