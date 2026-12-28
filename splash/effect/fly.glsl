// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// build.py makes two shaders of this, for new and old OpenGL. The words in capitals are its.
#include "colormanagement.glsl"
uniform sampler2D sampler;          // the splash as it was when it closed
uniform float animationProgress;
uniform float seconds;              // how long it all takes
uniform vec2 size, land;            // the screen, and where the moon lands, from the top left
uniform float big, small;           // its radius there and here
uniform float age;                  // tonight's phase, radians: 0 new, pi full
IN vec2 texcoord0;

vec3 splash(vec2 at) { return TEXTURE(sampler, vec2(at.x, size.y - at.y) / size).rgb; }

// The moon of the splash, smaller. Several of its pixels go into one.
vec3 moon(vec2 p, float radius) {
    vec3 c = vec3(0.0);
    for (int i = 0; i < 16; ++i)
        c += splash(size * 0.5 + p * big + (vec2(mod(float(i), 4.0), floor(float(i) / 4.0)) - 1.5) * big / radius / 4.0);
    return c / 16.0;
}

// From the splash's colours to the screen's, which may be HDR. KWin's own shaders do the same.
vec4 onScreen(vec4 c) {
    c = encodingToNits(c, sourceNamedTransferFunction, sourceTransferFunctionParams.x, sourceTransferFunctionParams.y);
    c.rgb = (colorimetryTransform * vec4(c.rgb, 1.0)).rgb;
    return nitsToDestinationEncoding(c);
}

void main() {
    vec3 sign = splash(vec2(2.0)) * 255.0;
    if (distance(sign, vec3(3.0, 1.0, 4.0)) > 0.8) {      // somebody else's splash: half a second's fade, like KDE's
        RESULT = onScreen(TEXTURE(sampler, texcoord0) * max(0.0, 1.0 - animationProgress * seconds * 2.0));
        return;
    }
    vec3 notch = floor(splash(vec2(6.0, 2.0)) * 255.0 + 0.5);
    float lean = radians(dot(notch, vec3(256.0, 16.0, 1.0)) / 4095.0 * 360.0 - 180.0);

    vec2 m = vec2(texcoord0.x, 1.0 - texcoord0.y) * size;
    float t = animationProgress * seconds;
    float fly = min(t / 0.9, 1.0), melt = smoothstep(0.85, 1.15, t);      // on its way, and then into the moon that is there
    float f = min(fly / 0.78, 1.0), g = 1.0 - f;
    float q = f * f * f / (f * f * f + 0.55 * g * g * g);
    float radius = big * pow(small / big, q);
    vec2 p = (m - mix(size * 0.5, land, q)) / radius;
    float rho = length(p), disc = clamp((1.0 - rho) * radius + 0.5, 0.0, 1.0), day = 1.0;
    vec3 c = vec3(0.0);
    if (disc > 0.0) {
        c = moon(p, radius);
        // If the desktop was too quick for the eclipse, the last of the shadow goes on the way.
        float copper = smoothstep(1.6, 3.5, c.r / max(c.b, 0.004));
        c = mix(c, vec3(1.05, 0.98, 0.80) * sqrt(c.r / 0.6), copper * smoothstep(0.05, 0.6, fly));
        // On the way it wanes to tonight's phase.
        vec2 u = vec2(p.x, -p.y) / max(rho, 1.0);
        float a = mix(3.14159265, age, smoothstep(0.12, 0.76, fly));
        float sun = (u.x * cos(lean) + u.y * sin(lean)) * sin(a) - sqrt(max(0.0, 1.0 - dot(u, u))) * cos(a);
        day = mix(smoothstep(-0.03, 0.06, sun), 1.0, smoothstep(0.97, 0.99, -cos(a)));
    }
    // The black lifts far from the moon's place first, and there only when it has landed: or there would be two.
    float far = length(m - land) / length(size);
    float opens = mix(0.08, 0.70, exp(-9.0 * far * far));
    float black = 1.0 - smoothstep(opens, opens + 0.32, fly + 0.05 * melt);
    float a = disc * day * (1.0 - melt);
    RESULT = onScreen(vec4(c * a, 1.0 - (1.0 - a) * (1.0 - black)));
}
