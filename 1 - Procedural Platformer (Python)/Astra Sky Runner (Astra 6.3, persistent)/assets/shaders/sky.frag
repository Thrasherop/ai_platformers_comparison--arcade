#version 330
in vec2 uv;
out vec4 frag;
uniform mat3 view;
uniform vec2 lens;
uniform vec3 sun;
uniform vec3 high_sky;
uniform vec3 low_sky;
uniform vec3 mist;
uniform vec3 glow;
uniform float time;
uniform float stars;
uniform vec3 eye;

float hash(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx)*vec3(0.1031,0.11369,0.13787));
    p3 += dot(p3,p3.yzx+19.19);
    return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 p) {
    vec2 i=floor(p), f=fract(p);
    f=f*f*(3.0-2.0*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+1.0),f.x),f.y);
}
float clouds(vec2 p) {
    return noise(p)*0.57+noise(p*2.13)*0.28+noise(p*4.71)*0.15;
}
void main() {
    vec3 d = normalize(transpose(view) * vec3((uv*2.0-1.0)/lens, -1.0));
    float h = max(d.y,0.0);
    vec3 rgb = mix(mist,low_sky,smoothstep(-0.10,0.215,d.y));
    rgb = mix(rgb,high_sky,smoothstep(0.07,0.88,h));
    float sd = length(sun-d);
    rgb = mix(rgb,glow,0.51*exp(-sd*3.75));
    if (stars>0.0 && d.y>0.0) {
        vec2 field = d.xz / (0.48+d.y)*158.0;
        float a = hash(floor(field));
        float star = smoothstep(0.986,1.0,a) * (1.0-smoothstep(0.0,0.19,length(fract(field)-0.5)));
        rgb += star*stars*(0.70+0.25*sin(a*1000.0+time*1.7))*smoothstep(0.02,0.35,h);
    }
    // A warm disc with a fine halo and two horizontal cuts.
    float radius = 0.088;
    float disc = 1.0-smoothstep(radius-0.001,radius+0.001,sd);
    float ring = 1.0-smoothstep(0.0005,0.0022,abs(sd-0.107));
    float off = (d.y-sun.y);
    if ((off < -0.026 && off > -0.030) || (off < -0.048 && off > -0.055)) disc*=0.25;
    rgb = mix(rgb,glow,disc+ring*0.52);
    if (d.y < -0.045) {
        // Rolling, unwalkable cloud sea underneath the course.
        vec2 p = (eye.xz+d.xz*(eye.y+26.0)/-d.y)*0.040+vec2(0.024*time,0.0);
        float v = clouds(p);
        vec3 water = mix(low_sky*0.81,mist,smoothstep(0.17,0.73,v));
        water = mix(water,glow,0.24*smoothstep(0.58,0.85,v));
        rgb = mix(rgb,water,smoothstep(0.045,0.57,-d.y));
    } else if (d.y>0.025) {
        vec2 p = (eye.xz+d.xz*(64.0-eye.y)/d.y)*vec2(0.012,0.025)-vec2(time*0.009,0);
        float n = clouds(p);
        float alpha = smoothstep(0.54,0.81,n)*smoothstep(0.03,0.25,d.y);
        rgb = mix(rgb,mix(mist,glow,0.63),alpha*(0.52-stars*0.29));
    }
    // Dither shallow gradients.
    frag = vec4(rgb+(hash(gl_FragCoord.xy)-0.5)/255.0,1.0);
}
