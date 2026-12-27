#version 120
varying vec3 tint;
varying float distanceToEye;
void main() {
    vec4 eye = gl_ModelViewMatrix * gl_Vertex;
    gl_Position = gl_ProjectionMatrix * eye;
    distanceToEye = -eye.z;
    vec3 light = normalize(vec3(-0.5, 1.0, 0.45));
    float brightness = 0.76 + 0.3 * max(dot(gl_Normal, light), 0.0);
    tint = gl_Color.rgb * brightness;
}
