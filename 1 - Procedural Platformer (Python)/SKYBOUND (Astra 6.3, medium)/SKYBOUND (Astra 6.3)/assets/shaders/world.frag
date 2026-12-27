#version 120
varying vec3 tint;
varying float distanceToEye;
void main() {
    float haze = clamp((distanceToEye-gl_Fog.start)*gl_Fog.scale, 0.0, 1.0);
    gl_FragColor = vec4(mix(tint, gl_Fog.color.rgb, haze), 1.0);
}
