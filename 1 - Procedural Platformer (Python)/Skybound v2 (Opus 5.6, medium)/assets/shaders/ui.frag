#version 330 core
in vec2 v_uv;
uniform sampler2D u_tex;
uniform vec4 u_color;
uniform int u_mode;    // 0 solid, 1 textured, 2 vignette
out vec4 frag;
void main() {
    if (u_mode == 1) frag = texture(u_tex, v_uv) * u_color;
    else if (u_mode == 2) {
        float d = length((v_uv - 0.5) * 2.0);
        frag = vec4(u_color.rgb, u_color.a * smoothstep(0.45, 1.35, d));
    }
    else frag = u_color;
}
