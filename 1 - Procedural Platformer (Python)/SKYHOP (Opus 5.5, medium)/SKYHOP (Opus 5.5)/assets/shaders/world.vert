#version 120
// Every world object is a box; boxes are batched into big vertex buffers.
attribute vec3 a_pos;
attribute vec3 a_normal;
attribute vec3 a_color;
attribute vec4 a_face;      // u, v (world units across the face), face width, face height
attribute float a_emissive;

uniform mat4 u_vp;

varying vec3 v_world;
varying vec3 v_normal;
varying vec3 v_color;
varying vec4 v_face;
varying float v_emissive;

void main() {
    v_world = a_pos;
    v_normal = a_normal;
    v_color = a_color;
    v_face = a_face;
    v_emissive = a_emissive;
    gl_Position = u_vp * vec4(a_pos, 1.0);
}
