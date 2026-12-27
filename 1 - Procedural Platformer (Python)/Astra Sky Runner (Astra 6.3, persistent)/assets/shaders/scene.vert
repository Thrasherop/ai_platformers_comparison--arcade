#version 330
// Each instance packs its three scaled basis vectors, translation and tint.
in vec3 vertex;
in vec3 normal;
in float shade;
in vec4 col_x;
in vec4 col_y;
in vec4 col_z;
in vec4 centre;

uniform vec3 eye;
uniform mat3 view;
uniform vec2 lens;
uniform bool cockpit;

out vec3 world;
out vec3 face;
out vec3 paint;
out float emission;

void main() {
    mat3 m = mat3(col_x.xyz, col_y.xyz, col_z.xyz);
    world = centre.xyz + m * vertex;
    vec3 sq = vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2]));
    face = normalize(m * (normal/max(sq,vec3(0.000001))));
    paint = vec3(col_x.a, col_y.a, col_z.a) * shade;
    emission = centre.w;

    vec3 local = cockpit ? world : view * (world-eye);
    // Perspective in right-handed view space, near 0.035, far 260.
    float w = -local.z;
    float z = w * 1.0002693 - 0.07000942;
    gl_Position = vec4(local.xy*lens,z,w);
    // Reserve a small interval for the view model without clearing colour.
    if (cockpit) gl_Position.z = 0.025*z - 0.975*w;
    else gl_Position.z = 0.975*z + 0.025*w;
}
