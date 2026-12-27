#version 330 core
in vec3 in_pos;
in vec3 in_norm;
// per-instance
in vec3 i_pos;
in vec3 i_scale;
in vec3 i_rot;    // pitch, yaw, roll
in vec4 i_color;
in vec3 i_mat;    // emissive, top texture layer, side texture layer

uniform mat4 u_view;
uniform mat4 u_proj;

out vec3 v_world;
out vec3 v_norm;
out vec3 v_uv;
out vec4 v_color;
out float v_emit;

mat3 rotation(vec3 r) {
    float cx = cos(r.x), sx = sin(r.x);
    float cy = cos(r.y), sy = sin(r.y);
    float cz = cos(r.z), sz = sin(r.z);
    mat3 X = mat3(1, 0, 0,  0, cx, sx,  0, -sx, cx);
    mat3 Y = mat3(cy, 0, sy,  0, 1, 0,  -sy, 0, cy);
    mat3 Z = mat3(cz, sz, 0,  -sz, cz, 0,  0, 0, 1);
    return Y * X * Z;
}

void main() {
    mat3 R = rotation(i_rot);
    vec3 scaled = in_pos * i_scale;
    v_world = R * scaled + i_pos;
    v_norm = R * (in_norm / max(i_scale, vec3(1e-4)));
    vec3 a = abs(in_norm);
    vec2 uv;
    if (a.y >= a.x && a.y >= a.z) uv = scaled.xz;
    else if (a.x >= a.z)          uv = vec2(scaled.z, -scaled.y);
    else                          uv = vec2(scaled.x, -scaled.y);
    v_uv = vec3(uv * 0.5, in_norm.y > 0.5 ? i_mat.y : i_mat.z);
    v_color = i_color;
    v_emit = i_mat.x;
    gl_Position = u_proj * u_view * vec4(v_world, 1.0);
}
