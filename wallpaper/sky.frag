#version 440
// The wallpaper, in one pass: the sky from the catalogue, the moon, thin cloud, and the
// painted land in front. Sky.qml sets it up; `build.py --shader` compiles it.
//
// Measures are the mock-up's pixels: it is 3840x2160, its horizon is at y = 1720, and a
// radian at the middle of the horizon is 1358 of them. The projection is stereographic
// about that point, which keeps the horizon straight and the constellations in shape.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    vec2 size;              // of the screen, in its own pixels
    vec2 origin;            // the mock-up's pixel at the screen's top left
    float unit;             // screen pixels to one of the mock-up's
    vec3 rightward, upward, onward;  // right, up and ahead, in the catalogue's coordinates
    vec2 landSpan;          // where the land picture starts, and how wide it is
    vec4 sky0, sky1, sky2, sky3, sky4, sky5;
    vec4 halo, milkyColour, haze, flood, cloud, cold, warm, earthshine, figure;
    vec4 planet0, planet1, planet2, planet3, planet4;                 // xyz, and the magnitude
    vec4 planetColour0, planetColour1, planetColour2, planetColour3, planetColour4;
    vec2 moonAt;
    float moonAge;          // radians, 0 new, pi full
    float moonLean;         // radians
    float moonLight;        // of its glow, 1 at full moon
    float milky, clouds, drift, planets, lights, figures;     // how much of each
};
layout(binding = 1) uniform sampler2D starMap;
layout(binding = 2) uniform sampler2D milkyMap;
layout(binding = 3) uniform sampler2D moonMap;
layout(binding = 4) uniform sampler2D cloudMap;
layout(binding = 5) uniform sampler2D landMap;
layout(binding = 6) uniform sampler2D lightsMap;
layout(binding = 7) uniform sampler2D figureMap;

const float SCALE = 1358.0, HORIZON = 1720.0, MOON = 92.0;
const int CELLS = 128;                                        // as in make_data.py
const float LAND_TOP = 1440.0, LIGHTS_TOP = 1740.0, LIGHTS_FOOT = 2080.0;   // as in paint.py
const vec3 GAL_CENTRE = vec3(-0.054876, -0.873437, -0.483835), GAL_POLE = vec3(-0.867666, -0.198076, 0.455984);

vec3 skyColour(float t) {
    if (t < 0.30) return mix(sky0.rgb, sky1.rgb, t / 0.30);
    if (t < 0.58) return mix(sky1.rgb, sky2.rgb, (t - 0.30) / 0.28);
    if (t < 0.80) return mix(sky2.rgb, sky3.rgb, (t - 0.58) / 0.22);
    if (t < 0.93) return mix(sky3.rgb, sky4.rgb, (t - 0.80) / 0.13);
    return mix(sky4.rgb, sky5.rgb, min(1.0, (t - 0.93) / 0.07));
}

vec2 signs(vec2 v) { return vec2(v.x >= 0.0 ? 1.0 : -1.0, v.y >= 0.0 ? 1.0 : -1.0); }
vec2 fold(vec3 v) {
    v /= abs(v.x) + abs(v.y) + abs(v.z);
    return v.z < 0.0 ? (1.0 - abs(v.yx)) * signs(v.xy) : v.xy;
}
vec3 unfold(vec4 bytes) {
    vec2 f = vec2(bytes.x * 256.0 + bytes.y, bytes.z * 256.0 + bytes.w) / 65535.0 * 2.0 - 1.0;
    vec3 v = vec3(f, 1.0 - abs(f.x) - abs(f.y));
    if (v.z < 0.0) v.xy = (1.0 - abs(v.yx)) * signs(v.xy);
    return normalize(v);
}
vec3 bytes(vec3 c) { return floor(c * 255.0 + 0.5); }

// One star, r away in the mock-up's pixels. `grain` is what makes it no smaller than the
// screen can show.
vec3 star(float r2, float magnitude, vec3 colour, float grain) {
    if (magnitude > 5.0) {
        float s = 0.9 * grain;
        return 0.30 * pow(10.0, -0.32 * (magnitude - 5.0)) * exp(-r2 / (2.0 * s * s)) * colour;
    }
    float f = pow(10.0, -0.4 * (magnitude - 1.0)), s = (1.15 + 0.75 * sqrt(min(f, 2.5))) * grain;
    vec3 c = min(1.6, 0.30 + 1.1 * pow(f, 0.55)) * exp(-r2 / (2.0 * s * s)) * colour;
    if (magnitude < 2.2) {
        s = 9.0 + 5.0 * sqrt(min(f, 3.0));
        c += 0.13 * sqrt(min(f, 2.0)) * exp(-r2 / (2.0 * s * s)) * colour;
    }
    return c;
}

// A planet shines steadily, with a disc a little larger than a star's.
vec3 planet(vec4 p, vec3 colour, vec3 dir, float per, float grain) {
    vec3 d = p.xyz - dir;
    float r2 = dot(d, d) * per * per;
    if (r2 > 10000.0) return vec3(0.0);
    return star(r2, p.w, colour, grain * 1.25);
}

float hash(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

void main() {
    vec2 pixel = qt_TexCoord0 * size, m = origin + pixel / unit;
    vec2 landUv = vec2((m.x - landSpan.x) / landSpan.y, (m.y - LAND_TOP) / (2160.0 - LAND_TOP));
    vec4 land = landUv.y > 0.0 ? texture(landMap, landUv) : vec4(0.0);
    vec3 c = vec3(0.0);
    if (land.a < 0.999) {
        vec2 flat_ = vec2(m.x - 1920.0, HORIZON - m.y) / SCALE;
        float k = 4.0 / (4.0 + dot(flat_, flat_));
        vec3 v = vec3(flat_ * k, 2.0 * k - 1.0);
        vec3 dir = v.x * rightward + v.y * upward + v.z * onward;
        c = skyColour(clamp(m.y / HORIZON, 0.0, 1.0));

        float b = degrees(asin(clamp(dot(dir, GAL_POLE), -1.0, 1.0)));
        if (milky > 0.0 && abs(b) < 31.0) {
            float l = fract(atan(dot(dir, cross(GAL_POLE, GAL_CENTRE)), dot(dir, GAL_CENTRE)) / 6.2831853 + 1.0);
            vec2 uv = vec2(l * 1024.0 + 1.0, (b + 31.0) / 62.0 * 256.0 + 1.0) / vec2(1026.0, 258.0);
            c += textureLod(milkyMap, uv, 0.0).r * milky * clamp(flat_.y * 2.2, 0.0, 1.0) * milkyColour.rgb;
        }
        vec3 behindMoon = c;

        vec2 off = m - moonAt;
        float r = length(off);
        if (v.y > 0.0 && r > MOON) {
            ivec2 cell = ivec2(clamp(floor((fold(dir) * 0.5 + 0.5) * float(CELLS)), 0.0, float(CELLS) - 1.0));
            float per = SCALE * 2.0 / (1.0 + v.z);         // of the mock-up's pixels to a radian, here
            float grain = max(1.0, 0.62 / unit);
            float low = clamp(asin(v.y) * 5.0, 0.1, 1.0);     // dimmer near the horizon
            vec3 lit = vec3(0.0);
            for (int i = 0; i < 16; ++i) {
                ivec2 at = ivec2((cell.x * 4 + i % 4) * 2, cell.y * 4 + i / 4);
                vec3 two = bytes(texelFetch(starMap, at + ivec2(1, 0), 0).rgb);
                if (two.y < 0.5) break;
                vec3 one = bytes(texelFetch(starMap, at, 0).rgb), d = unfold(vec4(one, two.x)) - dir;
                lit += star(dot(d, d) * per * per, (two.y - 1.0) / 25.0 - 2.0, mix(cold.rgb, warm.rgb, two.z / 255.0), grain);
            }
            if (planets > 0.0) {
                lit += planet(planet0, planetColour0.rgb, dir, per, grain) + planet(planet1, planetColour1.rgb, dir, per, grain)
                     + planet(planet2, planetColour2.rgb, dir, per, grain) + planet(planet3, planetColour3.rgb, dir, per, grain)
                     + planet(planet4, planetColour4.rgb, dir, per, grain);
            }
            if (figures > 0.0) {
                float line = 0.0;
                for (int i = 0; i < 9; ++i) {
                    ivec2 at = ivec2((cell.x * 3 + i % 3) * 3, cell.y * 3 + i / 3);
                    vec3 three = bytes(texelFetch(figureMap, at + ivec2(2, 0), 0).rgb);
                    if (three.z < 0.5) break;
                    vec3 one = bytes(texelFetch(figureMap, at, 0).rgb), two = bytes(texelFetch(figureMap, at + ivec2(1, 0), 0).rgb);
                    vec3 a = unfold(vec4(one, two.x)), z = unfold(vec4(two.yz, three.xy)), n = normalize(cross(a, z));
                    float aside = abs(dot(dir, n)) * per * unit;       // screen pixels
                    float past = min(dot(cross(n, a), dir), dot(cross(z, n), dir)) * per - 14.0;   // it stops short of its stars
                    line = max(line, clamp(max(0.55, 0.8 * unit) + 0.5 - aside, 0.0, 1.0) * clamp(past / 10.0, 0.0, 1.0));
                }
                lit += line * figures * figure.rgb;
            }
            c += lit * low;
        }

        vec3 glow = (0.34 * exp(-r / 230.0) + 0.17 * exp(-r / 900.0)) * moonLight * halo.rgb;
        c += glow;
        if (r < MOON + 2.0) {
            vec2 p = vec2(off.x, -off.y) / MOON;
            float rho = length(p), co = cos(moonLean), si = sin(moonLean);
            p /= max(rho, 1.0);
            // On the moon's own face: east, north, and towards us.
            vec3 n = vec3(p.x * co + p.y * si, p.y * co - p.x * si, sqrt(max(0.0, 1.0 - dot(p, p))));
            vec3 ground = texture(moonMap, vec2(n.x, -n.y) * 0.496 + 0.5).rgb / 0.9;
            float sun = n.x * sin(moonAge) - n.z * cos(moonAge);
            float day = smoothstep(-0.03, 0.05, sun) * mix(1.0, 0.72 + 0.28 * clamp(sun * 1.4, 0.0, 1.0), abs(sin(moonAge)));
            day = mix(day, 1.0, smoothstep(0.97, 0.99, -cos(moonAge)));     // at full, right to the edge
            // The dark side is behind the same air as the sky, so it is never darker than it.
            vec3 night = behindMoon + glow * 0.8 + ground * earthshine.rgb * 0.115 * (1.0 + cos(moonAge));
            c = mix(c, ground * day + night * (1.0 - day), clamp((1.0 - rho) * MOON * unit + 0.5, 0.0, 1.0));
        }

        if (clouds > 0.0) {
            vec2 uv = (fract(vec2(m.x / 3840.0 * 0.55 + drift, m.y / 2160.0 * 1.1)) * vec2(1024.0, 512.0) + 1.0) / vec2(1026.0, 514.0);
            float f = clamp((textureLod(cloudMap, uv, 0.0).r - 0.50) * 3.2, 0.0, 1.0) * exp(-pow((m.y - 1180.0) / 330.0, 2.0)) * clouds;
            c = c * (1.0 - 0.18 * f) + f * 0.36 * cloud.rgb * (0.42 + 0.8 * moonLight * exp(-r / 1100.0));
        }
        // the city's glow, and the Acropolis's
        c += exp(-abs(m.y - HORIZON) / 120.0) * (0.55 + 0.45 * exp(-pow((m.x - 2700.0) / 1500.0, 2.0)))
             * 0.34 * mix(0.35, 1.0, lights) * haze.rgb;
        c += exp(-(pow((m.x - 3290.0) / 620.0, 2.0) + pow((m.y - 1550.0) / 230.0, 2.0))) * 0.15 * flood.rgb;
    }
    c = land.rgb + c * (1.0 - land.a);
    if (lights > 0.0 && m.y > LIGHTS_TOP && m.y < LIGHTS_FOOT)
        c += texture(lightsMap, vec2(landUv.x, (m.y - LIGHTS_TOP) / (LIGHTS_FOOT - LIGHTS_TOP))).rgb * lights;

    vec2 corner = qt_TexCoord0 * 2.0 - 1.0;
    c *= 1.0 - 0.10 * dot(corner, corner);
    c = mix(c, 0.85 + 0.15 * tanh((c - 0.85) / 0.15), step(0.85, c));
    c += (hash(pixel) + hash(pixel + 71.7) - 1.0) * 0.009;     // or the gradients would band
    fragColor = vec4(clamp(c, 0.0, 1.0), 1.0) * qt_Opacity;
}
