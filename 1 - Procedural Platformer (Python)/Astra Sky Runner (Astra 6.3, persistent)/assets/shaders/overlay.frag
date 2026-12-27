#version 330
in vec2 uv;
out vec4 frag;
uniform sampler2D layer;
void main() {
    frag = texture(layer,vec2(uv.x,1.0-uv.y));
}
