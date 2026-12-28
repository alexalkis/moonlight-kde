#version 440
// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// The full moon in Earth's shadow, for the splash. It is the moon of ../wallpaper/sky.frag, so that it can turn
// into that one. build.py --shader compiles it.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float span;         // of the square this is drawn on, in radii of the moon
    float pixels;       // to a radius
    float shadow;       // 0 deep in it, 1 clear of it
    float light;        // it comes up from black
    float lean;         // radians
};
layout(binding = 1) uniform sampler2D moonMap;

const float UMBRA = 2.65, PENUMBRA = 4.7;      // in radii of the moon

void main() {
    vec2 p = (qt_TexCoord0 * 2.0 - 1.0) * vec2(span, -span);
    float rho = length(p), co = cos(lean), si = sin(lean);
    float disc = clamp((1.0 - rho) * pixels + 0.5, 0.0, 1.0);
    p /= max(rho, 1.0);
    vec2 n = vec2(p.x * co + p.y * si, p.y * co - p.x * si);      // on its own face: east, north
    float alb = texture(moonMap, vec2(n.x, -n.y) * 0.498 + 0.5).r;
    float tone = (0.64 + 0.42 * pow(alb, 0.85)) * (1.0 - 0.10 * pow(min(rho, 1.0), 6.0));
    vec3 ground = tone * mix(vec3(0.90, 0.94, 1.06), vec3(1.0, 0.985, 0.945), alb);
    vec3 full = ground * mix(vec3(1.0), vec3(1.17, 0.99, 0.56), 0.42);

    // The moon goes east through the shadow, so the shadow leaves it to the west.
    float d = length(n - vec2(-mix(0.35, 5.9, shadow), mix(0.55, 0.9, shadow)));
    float pen = 1.0 - smoothstep(UMBRA - 0.1, PENUMBRA, d);
    vec3 c = mix(full, ground, pen) * mix(vec3(1.0), vec3(0.70, 0.62, 0.56), pen * 0.8);
    float umbra = 1.0 - smoothstep(UMBRA - 0.20, UMBRA + 0.16, d);
    vec3 copper = mix(vec3(0.74, 0.33, 0.145), vec3(0.30, 0.092, 0.05), pow(clamp(1.0 - d / UMBRA, 0.0, 1.0), 0.85));
    copper *= mix(1.18, 0.55, smoothstep(0.12, 0.5, shadow));     // the eye is used to the dark, until the light comes back
    c = mix(c, tone * tone * 1.12 * copper, umbra);
    c += ground * vec3(0.06, 0.11, 0.14) * exp(-pow((d - UMBRA) / 0.13, 2.0)) * 0.45;     // the ozone's blue, along its edge
    fragColor = vec4(c * light * disc, disc) * qt_Opacity;
}
