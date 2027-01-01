#version 440
// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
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
    vec4 eclipseColour, nebulaColour;
    vec4 planet0, planet1, planet2, planet3, planet4;                 // xyz, and the magnitude
    vec4 planetColour0, planetColour1, planetColour2, planetColour3, planetColour4;
    vec2 moonAt;
    float moonAge;          // radians, 0 new, pi full
    float moonLean;         // radians
    float moonLight;        // of its glow, 1 at full moon
    float milky, clouds, planets, lights, figures;            // how much of each
    float phaseLight, highDrift;
    vec4 meteor;   // start, displacement in picture pixels
    float flight, fragment;
    float lunarRing, pulse, lightningX;
    float corona, foliage, flame, seed;
    vec4 eclipseShadow;     // center xy and umbra/penumbra radii, in lunar radii
    float eclipseBlood;     // 0 outside umbra, 1 at totality
    float cover, mist;      // reported cloud fraction and loss of visibility
    float wet, snowed;      // how much of either there is on the ground
    float awake, risen, cars;   // of the city, from 0 to 1: city.mjs
};
layout(binding = 1) uniform sampler2D starMap;
layout(binding = 2) uniform sampler2D milkyMap;
layout(binding = 3) uniform sampler2D moonMap;
layout(binding = 4) uniform sampler2D cloudMap;
layout(binding = 5) uniform sampler2D landMap;
layout(binding = 6) uniform sampler2D lightsMap;
layout(binding = 7) uniform sampler2D figureMap;

layout(binding = 8) uniform sampler2D silverMap;
layout(binding = 9) uniform sampler2D puffs;         // what clouds.frag drew
layout(binding = 10) uniform sampler2D reliefMap;    // the land: how it faces, right and up, and what can lie on it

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

// The extra texel on each side lets linear filtering cross the seam.
vec3 cloudAt(vec2 uv) {
    return textureLod(cloudMap, (fract(uv) * vec2(1024.0, 512.0) + 1.0) / vec2(1026.0, 514.0), 0.0).rgb;
}

// Naked-eye deep-sky objects in J2000 coordinates: early-rejected by a single dot product.
vec3 dsoNebula(vec3 dir, vec3 pos, vec3 maj, vec3 mn, vec2 rad, float cosLim, float gain) {
    if (dot(dir, pos) <= cosLim) return vec3(0.0);
    vec3 d = dir - pos;
    vec2 uv = vec2(dot(d, maj), dot(d, mn)) / rad;
    float r2 = dot(uv, uv), r = sqrt(r2);
    float wisp = 0.72 + 0.56 * cloudAt(uv * 0.26 + pos.xy * 1.9).r;
    float core = exp(-r2 * 4.8);
    float veil = exp(-r * 1.65) * wisp;
    vec3 inner = mix(nebulaColour.rgb, warm.rgb, 0.22);
    vec3 outer = mix(milkyColour.rgb, nebulaColour.rgb, 0.38);
    return (inner * core * 0.65 + outer * veil * 0.38) * gain;
}

vec3 dsoGalaxy(vec3 dir, vec3 pos, vec3 maj, vec3 mn, vec2 rad, float cosLim, float gain) {
    if (dot(dir, pos) <= cosLim) return vec3(0.0);
    vec3 d = dir - pos;
    vec2 uv = vec2(dot(d, maj), dot(d, mn)) / rad;
    float r2 = dot(uv, uv), r = sqrt(r2);
    float core = exp(-r2 * 13.0);
    float disc = exp(-r * 1.95);
    vec3 nucleus = mix(warm.rgb, vec3(1.0), 0.45);
    vec3 arms = mix(cold.rgb, milkyColour.rgb, 0.35);
    return (nucleus * core * 0.72 + arms * disc * 0.32) * gain;
}

vec3 dsoCloud(vec3 dir, vec3 pos, vec3 maj, vec3 mn, vec2 rad, float cosLim, float gain, float bar) {
    if (dot(dir, pos) <= cosLim) return vec3(0.0);
    vec3 d = dir - pos;
    vec2 uv = vec2(dot(d, maj), dot(d, mn)) / rad;
    float r = length(uv);
    float tex = 0.55 + 0.85 * cloudAt(uv * 0.28 + pos.xy * 1.7).r;
    float haloBody = exp(-r * r * 1.35) * tex;
    float centralBar = bar * exp(-(uv.x * uv.x * 2.2 + uv.y * uv.y * 11.0)) * (0.75 + 0.45 * tex);
    return mix(milkyColour.rgb, cold.rgb, 0.42) * (haloBody * 0.32 + centralBar * 0.28) * gain;
}

vec3 dsoCluster(vec3 dir, vec3 pos, vec3 maj, vec3 mn, vec2 rad, float cosLim, float gain, vec3 tint, float wispy) {
    if (dot(dir, pos) <= cosLim) return vec3(0.0);
    vec3 d = dir - pos;
    vec2 uv = vec2(dot(d, maj), dot(d, mn)) / rad;
    float r2 = dot(uv, uv);
    float modTex = mix(1.0, 0.68 + 0.64 * cloudAt(uv * 0.34 + pos.xy * 2.3).r, wispy);
    float body = (0.55 * exp(-r2 * 5.2) + 0.45 * exp(-r2 * 1.45)) * modTex;
    return tint * body * gain;
}

vec3 deepSky(vec3 dir) {
    vec3 outCol = vec3(0.0);
    // M42 Orion Nebula & M45 Pleiades (prominent in the winter Athens view)
    outCol += dsoNebula(dir, vec3(0.107142, 0.989795, -0.093952), vec3(-0.488340, 0.134701, 0.862195), vec3(-0.866051, 0.046496, -0.497788), vec2(0.01257, 0.00977), 0.999466, 0.40);
    outCol += dsoCluster(dir, vec3(0.500434, 0.763289, 0.408601), vec3(-0.663252, 0.641334, -0.385729), vec3(0.556473, 0.077974, -0.827199), vec2(0.01833, 0.01396), 0.998865, 0.26, cold.rgb, 0.75);
    // M31 Andromeda Galaxy
    outCol += dsoGalaxy(dir, vec3(0.738589, 0.139358, 0.659595), vec3(-0.637287, 0.463453, 0.615692), vec3(0.219890, 0.875095, -0.431112), vec2(0.03054, 0.00908), 0.996848, 0.34);
    // Large & Small Magellanic Clouds + Tarantula Nebula (southern hemisphere)
    outCol += dsoCloud(dir, vec3(0.054761, 0.341658, -0.938228), vec3(-0.317689, -0.884847, -0.340762), vec3(0.946612, -0.316725, -0.060086), vec2(0.07679, 0.05760), 0.980133, 0.42, 1.0);
    outCol += dsoNebula(dir, vec3(0.033093, 0.355183, -0.934211), vec3(0.086667, 0.930182, 0.356722), vec3(-0.995688, 0.092770, 0.000000), vec2(0.00733, 0.00628), 0.999818, 0.26);
    outCol += dsoCloud(dir, vec3(0.287440, 0.067350, -0.955428), vec3(0.496462, 0.842583, 0.208755), vec3(-0.819087, 0.534339, -0.208755), vec2(0.03840, 0.02094), 0.995021, 0.34, 0.0);
    // M8 Lagoon & NGC 3372 Carina Nebulae
    outCol += dsoNebula(dir, vec3(0.015101, -0.910703, -0.412787), vec3(0.983484, 0.087998, -0.158164), vec3(-0.180364, 0.403580, -0.896990), vec2(0.01361, 0.00873), 0.999374, 0.28);
    outCol += dsoNebula(dir, vec3(-0.475395, 0.161236, -0.864871), vec3(0.206680, -0.935082, -0.287932), vec3(0.855151, 0.315633, -0.411209), vec2(0.02007, 0.01484), 0.998639, 0.32);
    // Omega Centauri, 47 Tucanae, M44 Beehive, Perseus Double Cluster
    vec3 starCloud = mix(cold.rgb, warm.rgb, 0.32);
    outCol += dsoCluster(dir, vec3(-0.627965, -0.249860, -0.737041), vec3(-0.684824, -0.272483, 0.675848), vec3(0.369698, -0.929152, 0.000000), vec2(0.00803, 0.00803), 0.999782, 0.28, starCloud, 0.0);
    outCol += dsoCluster(dir, vec3(0.305973, 0.032289, -0.951492), vec3(0.946238, 0.099854, 0.307672), vec3(-0.104945, 0.994478, 0.000000), vec2(0.00628, 0.00628), 0.999867, 0.24, starCloud, 0.0);
    outCol += dsoCluster(dir, vec3(-0.606537, 0.720286, 0.336602), vec3(0.216813, -0.257474, 0.941647), vec3(-0.764921, -0.644124, 0.000000), vec2(0.01484, 0.01309), 0.999256, 0.18, cold.rgb, 0.25);
    outCol += dsoCluster(dir, vec3(0.443646, 0.312378, 0.839999), vec3(-0.231515, 0.945420, -0.229308), vec3(0.865782, 0.092741, -0.491752), vec2(0.01257, 0.00733), 0.999466, 0.20, cold.rgb, 0.25);
    return outCol;
}

vec2 cirrus(vec2 m) {
    vec2 uv = vec2(m.x / 5500.0 + highDrift, (m.y + .14 * m.x) / 1950.0);
    return cloudAt(uv).gb * (1.0 - smoothstep(770.0, 1430.0, m.y)) * clouds;
}

// The clouds of clouds.frag, already lit: their light, and how much they hide.
vec4 bankAt(vec2 m) { return texture(puffs, (m - origin) * unit / size); }

// How much of a cloud is left to see through the haze, by how high above the horizon it is.
float nearness(float up) {
    return exp(-max(1.12 / max(up, .01) - 3.0, 0.0) / 9.0) * smoothstep(.035, .13, up);
}

// Sample the same layers that obscure the lunar disc. Scattered glow
// brightens the clouds but cannot cast a sharp edge on the landscape.
float transmission(vec2 m) {
    float light = 1.0 - .64 * cirrus(m).x;
    if (cover > 0.0) light *= 1.0 - bankAt(m).a;
    return light;
}

// A narrow warm inner edge fading out into a broad band of blue ice.
// The radius leaves the entire ring visible around the oversized moon.
vec3 iceRing(float r, float veil) {
    float d = r - 276.0;
    float edge = smoothstep(-16.0, 5.0, d);
    float band = edge * exp(-max(d, 0.0) / 32.0);
    vec3 tint = mix(warm.rgb, cold.rgb, smoothstep(-9.0, 14.0, d));
    return tint * band * (.036 + .094 * phaseLight) * (.8 + .6 * veil);
}

// Smaller than the halo, with blue on the inside and a soft red outer fringe.
// Thin cloud strengthens the bands, dense cloud veils them in the next pass.
vec3 moonCorona(float r, float veil, float ice) {
    float d = r - MOON;
    float air = .52 + .85 * veil + .58 * ice;
    float radius = d / (1.0 + .18 * veil);
    vec3 bands = (vec3(radius) - vec3(54.0, 40.0, 27.0)) / 18.0;
    vec3 echo = (vec3(radius) - vec3(99.0, 83.0, 69.0)) / 15.0;
    return smoothstep(0.0, 12.0, d) * air * (.32 + .68 * phaseLight)
         * (.19 * exp(-bands * bands) + .065 * exp(-echo * echo));
}

// Coordinates match the little chapel in paint.py. Isolate the warm panes
// from the blue masonry and let a little of their light spill onto the walls.
vec3 candle(vec2 m, vec3 stone) {
    vec2 p = m - vec2(685.0, 1840.0);
    float t = 6.283185 * flame;
    float flutter = sin(t + seed) + .56 * sin(3.0 * t - seed) + .23 * cos(5.0 * t);
    float strength = sin(.5 * t) * (.045 + .13 * flutter);
    vec2 side = p + vec2(53.0, 19.0), upper = p + vec2(1.0, 96.0);
    float spill = exp(-dot(p, p) / 2200.0) + .7 * exp(-dot(side, side) / 990.0)
                + .4 * exp(-dot(upper, upper) / 380.0);
    float glass = smoothstep(.04, .42, stone.r - stone.b);
    return warm.rgb * strength * (.76 * glass + .20 * spill);
}

// Scatter light from below the skyline through the clouds. Only
// the air behind the landscape lights up, even on a narrow portrait crop.
vec3 sheetLightning(vec2 m) {
    vec2 p = (m - vec2(lightningX, 1550.0)) / vec2(435.0, 300.0);
    float falloff = exp(-dot(p, p));
    float scatter = .65;
    if (cover > 0.0) {
        vec4 bank = bankAt(m);     // from below and behind: the thick of a cloud lights up most
        scatter += 1.5 * bank.a - 1.1 * max(bank.b, 0.0);
    }
    return pulse * falloff * scatter * (.19 * cloud.rgb + .08 * falloff * cold.rgb);
}

// Each point of the train lights up as the head passes and fades in place.
vec3 streak(vec2 m) {
    vec2 axis = normalize(meteor.zw);
    vec2 delta = m - meteor.xy;
    float x = dot(delta, axis), y = dot(delta, vec2(-axis.y, axis.x));
    float path = length(meteor.zw);
    if (abs(y) > 60.0 || x < -55.0 || x > path + 55.0) return vec3(0.0);
    // Sample only along the path. The sky's cloud pass still dims the result.
    float obscured = clouds > 0.0 ? 1.0 - transmission(m) : 0.0;
    if (obscured >= .85) return vec3(0.0);
    float t = flight / .68;
    float since = t - x / path;
    float width = max(.95, .63 / unit);
    float light = smoothstep(0.0, .20, t) * (1.0 - smoothstep(.71, 1.0, t));
    vec2 offset = vec2(since * path, y);
    float d = length(offset) / width;
    float head = light * (2.1 * exp(-.16 * d*d) + .42 * exp(-.012 * d*d));
    float trail = smoothstep(0.0, .32, x / path) * (1.0 - smoothstep(.70, 1.0, x / path))
                * smoothstep(-.008, 0.0, since) * exp(-5.4 * max(since, 0.0))
                * (1.0 - smoothstep(1.0, 1.47, t));
    float w = y / width;
    float fine = trail * (.88 + .12 * sin(x * .17 + sin(x * .05)));
    vec3 shine = cold.rgb * (fine * (.82 * exp(-.52 * w*w) + .14 * exp(-.025 * w*w))) + vec3(head);
    if (fragment > .5 && t > .48) {
        float lag = t - .48;
        vec2 apart = vec2((since - lag * .26) * path, y - 38.0 * lag) / width;
        shine += cold.rgb * .92 * exp(-.22 * dot(apart, apart)) * (1.0 - smoothstep(.60, .92, t));
    }
    if (obscured <= 0.0) return shine;

    // The bright core and its fragment lose definition first. Leave a moving
    // patch of light, with a much fainter wash along the trail.
    float blur = smoothstep(0.0, .60, obscured);
    float radius = mix(7.0, clamp(9.5 * width, 17.0, 24.0), blur);
    float spread = 1.0 / (radius * radius);
    float patchLight = .32 * light * exp(-dot(offset, offset) * spread);
    float wake = .065 * trail * exp(-y*y * spread);
    vec3 diffuseLight = vec3(patchLight) + cold.rgb * wake;
    return mix(shine * (1.0 - obscured), diffuseLight, blur)
         * (1.0 - smoothstep(.55, .85, obscured));
}

// The city: its lamps, its windows and its cars, one above the other in the picture. Every window
// has times of its own to go dark and to light up, from the number of its cell; see city.py.
vec3 cityAt(vec2 m) {
    float at = (m.y - LIGHTS_TOP) / (LIGHTS_FOOT - LIGHTS_TOP);
    if (at < .003 || at > .997) return vec3(0.0);
    vec2 cell = vec2(0.0, floor((m.y - LAND_TOP) / 7.0));
    cell.x = floor((m.x + 1920.0 - fract(cell.y * .618034) * 8.0) / 8.0);
    vec2 late = vec2(awake, risen) * 1.04 - .02, own = vec2(hash(cell), hash(cell + 31.7));
    vec2 on = 1.0 - smoothstep(late - .02, late + .02, own);         // some ten minutes to fade
    float x = (m.x - landSpan.x) / landSpan.y, lod = max(0.0, -log2(unit));
    return textureLod(lightsMap, vec2(x, at / 3.0), lod).rgb
         + textureLod(lightsMap, vec2(x, (at + 1.0) / 3.0), lod).rgb * max(on.x, on.y)
         + textureLod(lightsMap, vec2(x, (at + 2.0) / 3.0), lod).rgb * cars;
}

// The land answers the sky. Everything here is nothing on a dry night with a white moon.
struct Ground {
    vec3 colour;        // alpha multiplied in, as in the picture of the land
    vec3 snow, flash;   // for the leaves in front, which are drawn later
    float near;         // 1 on the hill in front
};
Ground answer(vec4 land, vec2 m, vec2 landUv, float moonshine, vec3 blood) {
    vec3 relief = texture(reliefMap, landUv).rgb;
    vec2 slope = vec2(relief.r * 2.0 - 1.0, relief.g);
    float lies = relief.b;
    // The near hill is the darkest thing there is, and what the floodlights reach the warmest.
    float near = (1.0 - smoothstep(.10, .19, land.b)) * land.a;
    float floodlit = smoothstep(.06, .30, land.r - land.b) * land.a;
    float moonward = max(dot(slope, normalize(moonAt - m) * vec2(1.0, -1.0)), 0.0);
    vec3 c = land.rgb, flash = vec3(0.0);
    const vec3 LAMP = vec3(1.0, .60, .26);          // the chapel's

    if (eclipseBlood > 0.0) {
        c = mix(c, c * vec3(1.02, .80, .74), .55 * eclipseBlood * (1.0 - floodlit));
        c += blood * moonward * (.17 - .08 * near) * land.a * (1.0 - floodlit);
    }
    if (wet > 0.0) {
        c *= 1.0 - wet * mix(.13, .24, floodlit) * land.a;
        // Water stands in a few hollows by the chapel and shows the sky; the rest only shines a little.
        vec2 q = vec2(m.x / 900.0, (m.y + .10 * (m.x - 685.0)) / 210.0);
        float hollow = textureLod(cloudMap, fract(q), 0.0).r * .62 + textureLod(cloudMap, fract(q * 3.1 + .37), 0.0).r * .38;
        float pool = smoothstep(.57, .63, hollow) * near * smoothstep(.5, .7, lies)
                   * exp(-pow((m.x - 700.0) / 330.0, 2.0) - pow((m.y - 1950.0) / 75.0, 2.0));
        float sheen = lies * (.25 + .75 * moonward) * (.35 + 1.1 * smoothstep(.35, .70, hollow))
                    * mix(.055, .16 * exp(-max(m.y - 1900.0, 0.0) / 120.0), near) * (1.0 - floodlit);
        vec3 above = mix(sky3.rgb, haze.rgb, .10 * lights) * .55 + halo.rgb * (.10 + .75 * moonshine);
        c += wet * above * land.a * (pool * .34 + sheen);
        // The chapel's door and its window, drawn out over the wet ground.
        vec2 d = m - vec2(685.0, 1882.0);
        float down = max(d.y, 0.0), bent = d.x + 9.0 * slope.x;
        float glow = exp(-pow(bent / (17.0 + .10 * down), 2.0) - down / 75.0)
                   + .4 * exp(-pow((bent + 54.0) / 11.0, 2.0) - down / 50.0);
        c += wet * glow * smoothstep(-6.0, 10.0, d.y) * LAMP * (.10 + .55 * smoothstep(.40, .62, hollow)) * step(.2, lies);
    }
    if (pulse > 0.0) {
        // Lightning reaches the slopes that face it, from a little in front of where it glows.
        vec2 to = vec2(lightningX, 1290.0) - m;
        float faces = max(dot(slope, normalize(vec2(to.x, 260.0 - to.y))), 0.0);
        flash = pulse * exp(-abs(to.x) / 1500.0) * mix(cloud.rgb, cold.rgb, .65);
        c += flash * land.a * (faces * faces * mix(.50, .24, near) + .035) * (1.0 - .6 * floodlit);
    }
    vec3 snow = vec3(0.0);
    if (snowed > 0.0) {
        snow = mix(sky3.rgb, sky4.rgb, .30) * (.62 + .34 * slope.y)
             + halo.rgb * (.13 + .06 * slope.y + .66 * moonshine * (.30 + .95 * moonward))
             + blood * (.10 + .30 * moonward) + flash * .55;
        // The floodlights are on it too, and somebody is in: their light falls out over the snow.
        vec2 d = (m - vec2(676.0, 1890.0)) / vec2(105.0, 38.0);
        vec3 lit = snow + flood.rgb * vec3(1.0, 1.15, 1.35) * .62 * floodlit + LAMP * .95 * exp(-dot(d, d)) * near;
        lit /= 1.0 + .28 * max(lit.r, max(lit.g, lit.b));
        // Never darker than the ground was. Far away the haze is in front of both.
        lit = max(lit * mix(1.0, .80, near), c * 1.12);
        float far = smoothstep(.30, .42, land.b) * (1.0 - floodlit);
        c = mix(c, lit, smoothstep(1.02 - snowed, 1.30 - snowed, lies) * land.a * mix(.94, .78, far));
    }
    return Ground(c, snow, flash, near);
}

void main() {
    vec2 pixel = qt_TexCoord0 * size, m = origin + pixel / unit;
    vec2 landUv = vec2((m.x - landSpan.x) / landSpan.y, (m.y - LAND_TOP) / (2160.0 - LAND_TOP));
    vec4 land = landUv.y > 0.0 ? texture(landMap, landUv) : vec4(0.0);
    // Keep the sky's ambient wash separate from direct light on the land.
    float veil = 0.0;
    float direct = phaseLight * (1.0 - eclipseBlood);
    vec3 blood = eclipseColour.rgb * eclipseBlood;
    if (clouds > 0.0) {
        vec2 d = vec2(38.0, 38.0);
        vec2 e = vec2(d.x, -d.y);
        if (land.a < .999)
            veil = .25 * (cirrus(moonAt + d).x + cirrus(moonAt - d).x
                        + cirrus(moonAt + e).x + cirrus(moonAt - e).x);
        if (landUv.y > 0.0)
        {
            float open = .25 * (transmission(moonAt + d) + transmission(moonAt - d)
                              + transmission(moonAt + e) + transmission(moonAt - e));
            direct *= open; blood *= open;
        }
    }
    float silver = phaseLight * (1.0 - .65 * veil) * (1.0 - .8 * cover * cover);
    vec3 c = vec3(0.0);
    if (land.a < 0.999) {
        vec2 flat_ = vec2(m.x - 1920.0, HORIZON - m.y) / SCALE;
        float k = 4.0 / (4.0 + dot(flat_, flat_));
        vec3 v = vec3(flat_ * k, 2.0 * k - 1.0);
        vec3 dir = v.x * rightward + v.y * upward + v.z * onward;
        c = skyColour(clamp(m.y / HORIZON, 0.0, 1.0));

        c *= .90 + .14 * silver;
        vec3 air = c;
        float b = degrees(asin(clamp(dot(dir, GAL_POLE), -1.0, 1.0)));
        if (milky > 0.0 && abs(b) < 31.0) {
            float l = fract(atan(dot(dir, cross(GAL_POLE, GAL_CENTRE)), dot(dir, GAL_CENTRE)) / 6.2831853 + 1.0);
            vec2 uv = vec2(l * 4096.0 + 1.0, (b + 31.0) / 62.0 * 704.0 + 1.0) / vec2(4098.0, 706.0);
            float glow = textureLod(milkyMap, uv, 0.0).r;
            // Old, yellow stars about the centre, young blue ones along the arms, and dust that
            // reddens what shines through it.
            float away = (l - step(.5, l)) * 360.0;
            float old = exp(-pow(away / 34.0, 2.0) - pow(b / 13.0, 2.0));
            vec3 tint = mix(milkyColour.rgb, mix(warm.rgb, nebulaColour.rgb, .30 * (1.0 - glow)), old * .80);
            tint = mix(tint, vec3(1.0, .95, .90), .30 * glow);
            c += glow * milky * (1.22 - .57 * silver) * clamp(flat_.y * 2.2, 0.0, 1.0) * tint;
        }
        if (milky > 0.0 && v.y > 0.0) {
            c += deepSky(dir) * milky * (1.22 - .57 * silver) * clamp(asin(v.y) * 5.0, 0.1, 1.0);
        }
        vec3 behindMoon = c;
        vec3 points = c - air;      // what shines from beyond the clouds, apart from the moon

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
                float mag = (two.y - 1.0) / 25.0 - 2.0;
                lit += star(dot(d, d) * per * per, mag, mix(cold.rgb, warm.rgb, two.z / 255.0), grain)
                     * (1.0 + (.14 - .49 * silver) * smoothstep(1.5, 5.0, mag));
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
            lit *= low;
            if (flight < 1.0) lit += streak(m);
            c += lit;
            points += lit;
        }

        vec3 haloTint = mix(halo.rgb, eclipseColour.rgb, 0.72 * eclipseBlood);
        vec3 glow = (0.34 * exp(-r / 230.0) + 0.17 * exp(-r / 900.0)) * moonLight * haloTint;
        glow += veil * moonLight * .12 * exp(-r / 500.0) * haloTint;
        c += glow;
        if (lunarRing > 0.0) c += iceRing(r, veil);
        if (corona > 0.0 && r > MOON && r < 265.0) c += moonCorona(r, veil, cirrus(m).x);
        if (r < MOON + 2.0) {
            vec2 p = vec2(off.x, -off.y) / MOON;
            float rho = length(p), co = cos(moonLean), si = sin(moonLean);
            p /= max(rho, 1.0);
            // On the moon's own face: east, north, and towards us.
            vec3 n = vec3(p.x * co + p.y * si, p.y * co - p.x * si, sqrt(max(0.0, 1.0 - dot(p, p))));
            vec3 mdata = texture(moonMap, vec2(n.x, -n.y) * 0.496 + 0.5).rgb;
            float alb = mdata.r;
            float tone = (0.64 + 0.42 * pow(alb, 0.85)) * (1.0 - 0.10 * pow(min(rho, 1.0), 6.0));
            vec3 ground = tone * mix(vec3(0.90, 0.94, 1.06), vec3(1.0, 0.985, 0.945), alb);

            // Grazing crater relief along the terminator; vanishes at full moon (opposition surge).
            vec3 sunDir = vec3(sin(moonAge), 0.0, -cos(moonAge));
            float sunSmooth = dot(n, sunDir);
            vec2 slope = (mdata.gb * 2.0 - 1.0) * 0.48;
            vec3 nBump = normalize(n + vec3(slope.x, slope.y, -(slope.x * n.x + slope.y * n.y) / max(n.z, 0.30)));
            float sunRelief = dot(nBump, sunDir);
            float reliefBand = smoothstep(-0.10, 0.06, sunSmooth) * (1.0 - smoothstep(0.50, 0.92, sunSmooth));
            float sun = mix(sunSmooth, sunRelief, 0.28 * reliefBand);
            float slant = abs(sin(moonAge));
            float day = smoothstep(-0.028, 0.058, sun) * mix(1.0, 0.72 + 0.28 * clamp(sun * 1.4, 0.0, 1.0), slant);
            float micro = 1.0 + clamp(sunRelief - sunSmooth, -0.32, 0.32) * 0.95 * slant * smoothstep(-0.02, 0.10, sunSmooth) * (1.0 - smoothstep(0.45, 0.92, sunSmooth));
            day = mix(day, 1.0, smoothstep(0.97, 0.99, -cos(moonAge)));     // at full, right to the edge

            // Warm only the sunlit surface. Use phase before eclipse dimming so
            // Earth's shadow cannot turn a full moon into a golden crescent.
            float litFraction = .5 * (1.0 + sunDir.z);
            float warmth = mix(.60, .42, smoothstep(.18, 1.0, litFraction));
            float tint = warmth * (1.0 + .28 * (1.0 - litFraction));
            vec3 litFace = ground * micro * mix(vec3(1.0), vec3(1.17, .99, .56), tint);
            // Earth's penumbra and copper-amber umbra during a real lunar eclipse.
            if (eclipseShadow.x < 50.0) {
                float sd = length(n.xy - eclipseShadow.xy);
                float pen = 1.0 - smoothstep(eclipseShadow.z - 0.10, eclipseShadow.w, sd);
                litFace = mix(litFace, ground * micro, pen);
                litFace *= mix(vec3(1.0), vec3(0.84, 0.73, 0.64), pen * 0.52);
                float umbra = 1.0 - smoothstep(eclipseShadow.z - 0.18, eclipseShadow.z + 0.14, sd);
                float depth = clamp(1.0 - sd / max(eclipseShadow.z, 0.1), 0.0, 1.0);
                vec3 copper = mix(vec3(0.62, 0.27, 0.12), vec3(0.24, 0.075, 0.042), pow(depth, 0.85));
                // Subtle turquoise-slate ozone fringe along the edge of Earth's umbra.
                float ozone = exp(-pow((sd - eclipseShadow.z) / 0.13, 2.0));
                vec3 shaded = ground * copper + behindMoon * 0.35 + glow * 0.35;
                litFace = mix(litFace, shaded, umbra) + ground * vec3(0.06, 0.11, 0.14) * ozone * 0.45;
            }
            // The dark side is behind the same air as the sky, so it is never darker than it.
            vec3 night = behindMoon + glow * 0.8 + ground * earthshine.rgb * 0.115 * (1.0 + cos(moonAge));
            c = mix(c, litFace * day + night * (1.0 - day), clamp((1.0 - rho) * MOON * unit + 0.5, 0.0, 1.0));
        }

        if (clouds > 0.0) {
            vec2 ice = cirrus(m);
            points *= 1.0 - .64 * ice.x;
            float scattering = exp(-r / 430.0);
            c = c * (1.0 - .64 * ice.x) + (.155 * ice.x + .082 * ice.y)
              * moonLight * (1.0 + 2.45 * scattering) * haloTint;
            if (cover > 0.0) {
                vec4 bank = bankAt(m);
                float through = 1.0 - bank.a;
                vec3 behind = c * through;
                if (r < MOON * 3.0) {
                    // The moon is far brighter than a screen can show it: thin cloud leaves its face,
                    // thicker cloud blurs it into a glow, and only then does it go.
                    float face = clamp((MOON - r) * unit + 0.5, 0.0, 1.0);
                    behind = mix(behind, c * max(through, sqrt(through) * smoothstep(.02, .55, through)), face);
                    float lamp = phaseLight * (1.0 - eclipseBlood) * exp(-pow(r / (MOON * 1.12), 2.0)) * bank.a * smoothstep(0.0, .22, through);
                    behind += mix(halo.rgb, vec3(1.0, .96, .84), .55) * lamp * .42;
                }
                // A far cloud takes the colour of the haze, but what is behind it stays hidden.
                c = mix(c - points * bank.a, behind + bank.rgb, nearness(v.y));
            }
        }
        if (pulse > 0.0) c += sheetLightning(m);
        // the city's glow, and the Acropolis's
        c += exp(-abs(m.y - HORIZON) / 120.0) * (0.55 + 0.45 * exp(-pow((m.x - 2700.0) / 1500.0, 2.0)))
             * 0.34 * mix(0.35, 1.0, lights * (.72 + .28 * max(awake, risen))) * haze.rgb;
        c += exp(-(pow((m.x - 3290.0) / 620.0, 2.0) + pow((m.y - 1550.0) / 230.0, 2.0))) * 0.15 * flood.rgb;
    }
    vec3 masks = landUv.y > 0.0 ? texture(silverMap, landUv).rgb : vec3(0.0);
    vec3 rimLight = direct * halo.rgb;
    land.rgb += masks.r * (rimLight + .62 * blood);
    Ground ground = Ground(land.rgb, vec3(0.0), vec3(0.0), 0.0);
    if (landUv.y > 0.0 && wet + snowed + pulse + eclipseBlood > 0.0)
        ground = answer(land, m, landUv, direct, blood);
    land.rgb = ground.colour;
    if (flame > 0.0 && abs(m.x - 685.0) < 120.0 && abs(m.y - 1810.0) < 120.0)
        land.rgb += candle(m, land.rgb);
    c = land.rgb + c * (1.0 - land.a);
    if (lights > 0.0 && m.y > LIGHTS_TOP && m.y < LIGHTS_FOOT)
        c += cityAt(m) * lights * (1.0 - .25 * snowed);
    if (wet > 0.0 && lights > 0.0 && m.y > LIGHTS_TOP && m.y < LIGHTS_FOOT + 60.0) {
        // Wet streets draw the lamps out downwards.
        vec3 drawn = vec3(0.0);
        for (int i = 1; i < 12; ++i) {
            drawn += cityAt(m - vec2(0.0, float(i) * 3.4)) * exp(-float(i) / 5.0);
        }
        c += drawn * wet * .34 * lights * (1.0 - ground.near);
    }
    if (foliage > 0.0) {
        c = mix(c, sky0.rgb, masks.g) + masks.b * (.225 * rimLight + .16 * blood + .30 * ground.flash);
        c = mix(c, ground.snow, masks.b * snowed * .75);
    }
    if (mist > 0.0) {
        float distanceFog = .26 + .62 * exp(-abs(m.y - HORIZON) / 550.0);
        c = mix(c, mix(sky3.rgb, haze.rgb, .12), mist * distanceFog);
    }

    vec2 corner = qt_TexCoord0 * 2.0 - 1.0;
    c *= 1.0 - 0.10 * dot(corner, corner);
    c = mix(c, 0.85 + 0.15 * tanh((c - 0.85) / 0.15), step(0.85, c));
    c += (hash(pixel) + hash(pixel + 71.7) - 1.0) * 0.009;     // or the gradients would band
    fragColor = vec4(clamp(c, 0.0, 1.0), 1.0) * qt_Opacity;
}
