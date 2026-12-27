#version 330
in vec3 world;
in vec3 face;
in vec3 paint;
in float emission;
out vec4 frag;

uniform vec3 eye;
uniform vec3 sun;
uniform vec3 mist;
uniform vec3 shadow;
uniform bool cockpit;

void main() {
    vec3 n = normalize(face);
    float diffuse = max(dot(n,normalize(vec3(sun.x,0.94,sun.z))),0.0);
    vec3 illumination = mix(shadow, vec3(0.89,0.93,0.99), 0.50 + 0.49*n.y);
    illumination *= 0.84;
    illumination += vec3(0.409,0.369,0.302) * diffuse;
    vec3 rgb = mix(paint * illumination, paint, clamp(emission,0.0,1.0));
    if (cockpit) {
        float edge = pow(1.0-abs(dot(normalize(-world),n)), 3.0);
        rgb += vec3(0.10,0.15,0.17)*edge;
    }
    if (emission > 1.0) rgb += (emission-1.0)*0.22;
    if (!cockpit) {
        float d = length(world-eye);
        float haze = smoothstep(5.0, 166.0, d);
        float fog = 1.0-exp(-0.0042*max(0.0,d-7.0));
        float low = smoothstep(5.0,39.0,-world.y);
        vec3 fogColor = mist * (0.99 + 0.025*max(0.0, dot(normalize(world-eye),sun)));
        rgb = mix(rgb, fogColor, min(1.0,mix(fog,1.0,haze) + low*0.84));
    }
    frag = vec4(rgb,1.0);
}
