#version 440
// The clouds on their own, smaller than the screen: a layer with thickness, a little way up,
// seen from the hill and lit by the moon. Out: their light, and how much sky they hide.
// Sky.qml sets it up, sky.frag lays it over the stars; `build.py --shader` compiles it.
//
// The foot of the clouds is one unit above the hill, and all lengths are in that unit. The
// view is sky.frag's: x to the right, y up, z ahead.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix; float qt_Opacity;
    vec2 size; vec2 origin; float unit;
    vec2 moonAt; float moonLight, cover, wet, drift, lights, eclipseBlood;
    vec4 halo, eclipseColour, cloud, haze, sky2;
};
layout(binding = 1) uniform sampler2D puffMap;
layout(binding = 2) uniform sampler2D cloudMap;
const float SCALE = 1358.0, HORIZON = 1720.0;
const float THICK = 0.42;
const int STEPS = 44, TOWARDS = 6;

// In one turn of `drift` they go this far, and change shape this far up through the cube. Both
// are a whole number of times what repeats below, or they would jump when it starts again.
const float AWAY = 100.0, CHANGE = 20.0;

// One of the 64 slices of the cube that paint.py makes, in rows of eight.
vec3 slice(float k, vec2 f) {
    k = mod(k, 64.0);
    vec2 at = vec2(mod(k, 8.0), floor(k / 8.0)) * 66.0 + 1.0 + f * 64.0;
    return textureLod(puffMap, at / 528.0, 0.0).rgb;
}
vec3 puff(vec3 p) {
    float z = fract(p.y) * 64.0 - 0.5, k = floor(z);
    vec2 f = fract(p.xz);
    return mix(slice(k, f), slice(k + 1.0, f), z - k);
}
float bank(vec2 uv) {
    return textureLod(cloudMap, (fract(uv) * vec2(1024.0, 512.0) + 1.0) / vec2(1026.0, 514.0), 0.0).r;
}
float remap(float x, float a, float b) { return clamp((x - a) / (b - a), 0.0, 1.0); }

// h is 0 at the flat foot of the cloud and 1 at the highest it can go.
float density(vec3 p, bool fine) {
    float h = (p.y - 1.0) / THICK;
    if (h <= 0.0 || h >= 1.0) return 0.0;
    vec2 w = p.xz + vec2(drift * AWAY, 0.0);
    // Where there is cloud at all: far larger than the cube, so that nobody sees it repeat.
    float where = bank(w / vec2(25.0, 17.0));
    float amount = cover + (where - .5) * 1.5 * (1.0 - .70 * cover) + .27 * (1.0 - cover) * smoothstep(0.0, .2, cover) + .22 * wet;
    // Pushed about, so that no two are alike, and drawn out a little along the wind.
    float bend = bank(w / vec2(10.0, 6.0) + .37) - .5;
    amount = clamp(amount + bend * .55 * (1.0 - .5 * cover), 0.0, 1.0);
    vec3 q = vec3(w.x * .80 + bend * 1.3, p.y + drift * CHANGE, w.y - bend * .9);
    float base = .72 * puff(q * vec3(.40, .55, .40)).r + .28 * puff(q * vec3(.975, 1.2, .975) + .3).r;
    float tall = mix(.35, 1.0, amount);
    float shape = smoothstep(.16 * base, .16 * base + .14, h) * (1.0 - smoothstep(.35 * tall, tall, h));
    float d = remap(base * (.55 + .45 * shape), 1.0 - amount * .86, 1.0 - amount * .86 + .34) * shape;
    if (d <= 0.0 || !fine) return d;
    vec3 curl = puff(q * vec3(1.55, 1.9, 1.55) + base * .12);
    vec3 wisp = puff(q * 4.7 + curl.bgr * .10);
    float bite = .42 * curl.g + .30 * wisp.g + .28 * puff(q * 9.1 + wisp.gbr * .08).g;
    // Billows at the top, torn shreds at the foot.
    bite = mix(1.0 - bite, bite, smoothstep(.10, .45, h));
    return clamp((d - bite * .72 * (1.0 - .72 * d)) * 1.75, 0.0, 1.0);
}
float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float lobe(float c, float g) { return (1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * c, 1.5); }
vec3 ray(vec2 m) {
    vec2 f = vec2(m.x - 1920.0, HORIZON - m.y) / SCALE; float k = 4.0 / (4.0 + dot(f, f));
    return vec3(f * k, 2.0 * k - 1.0);
}
// Moonlight that is left after the cloud between here and the moon. Some of it wanders about
// inside and comes out where the straight beam would not.
float beam(vec3 p, vec3 L) {
    float shade = 0.0, s = .035;
    for (int i = 0; i < TOWARDS; ++i) { shade += density(p + L * s, i < 3) * s; s *= 1.62; }
    return 1.45 * exp(-shade * 15.0) + .24 * exp(-shade * 3.0) + mix(.09, .17, cover * cover) * exp(-shade * .9);
}
void main() {
    vec2 m = origin + qt_TexCoord0 * size / unit;
    fragColor = vec4(0.0);
    vec3 v = ray(m), L = ray(moonAt);
    if (v.y < 0.035 || cover <= 0.0) return;
    float t0 = 1.0 / v.y, t1 = (1.0 + THICK) / v.y, dt = (t1 - t0) / float(STEPS);
    float grain = hash(floor(gl_FragCoord.xy));       // or the steps would show as contours
    float c = dot(v, L);
    float scatter = .020 * lobe(c, .80) + .27 * lobe(c, .38) + .30;
    float thick = mix(34.0, 11.0 + 13.0 * wet, smoothstep(.45, .95, cover));
    vec3 moonshine = mix(halo.rgb, eclipseColour.rgb, .72 * eclipseBlood) * moonLight * (1.0 - .55 * eclipseBlood);
    float T = 1.0, reach = 0.0; vec3 light = vec3(0.0);
    for (int i = 0; i < STEPS; ++i) {
        float t = t0 + (float(i) + grain) * dt;
        vec3 p = v * t;
        float d = density(p, true);
        if (d > .004) {
            float h = (p.y - 1.0) / THICK;
            vec3 lit = moonshine * beam(p, L) * (1.0 - .6 * exp(-d * 9.0)) * scatter * .92;
            // and what there is without it: the sky's own blue above, the city's lamps below
            lit += mix(sky2.rgb, cloud.rgb, .16) * (.40 + .66 * h * h) * (.6 + .4 * moonLight);
            lit += haze.rgb * lights * .10 * (1.0 - h) * (1.0 - h) * smoothstep(2.5, 9.0, t);
            lit /= 1.0 + .30 * max(lit.r, max(lit.g, lit.b));      // silver, never white
            float hides = 1.0 - exp(-d * min(dt, .09) * thick);
            light += T * hides * lit; reach += T * hides * t;
            T *= 1.0 - hides;
            if (T < .012) { T = 0.0; break; }
        }
    }
    float a = 1.0 - T;
    // Far away it goes into the haze over the horizon.
    float far = a > 0.0 ? exp(-max(reach / a - 3.0, 0.0) / 9.0) : 1.0;
    far *= smoothstep(.035, .13, v.y);
    fragColor = vec4(light, a) * far;
}
