#version 330 core
in vec2 in_pos;
uniform vec4 u_rect;   // x, y, w, h in UI units
uniform vec2 u_size;   // UI size
out vec2 v_uv;
void main() {
    v_uv = in_pos;
    vec2 p = (u_rect.xy + in_pos * u_rect.zw) / u_size * 2.0 - 1.0;
    gl_Position = vec4(p.x, -p.y, 0.0, 1.0);
}
