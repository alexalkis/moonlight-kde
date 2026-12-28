// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// KWin keeps the last picture of a window that closes for as long as an effect wants it. KDE's own Login effect
// fades the splash with it; this one flies its moon to the moon of the wallpaper. Both can be on: fly.glsl
// does not look at how far that fade is. Other splashes just fade.
"use strict";

//@ASTRO build.py puts ../../../../wallpaper/package/contents/ui/sky.mjs here

const SECONDS = 1.15;       // the flight itself is in fly.glsl

effects.windowClosed.connect(window => {
    if (window.windowClass !== "ksplashqml ksplashqml") return;
    // As in Sky.qml: the scale of the picture, the moon's place and size in it, and its phase, never quite new.
    const { width, height } = window.geometry;
    const unit = width / height >= 16 / 9 ? Math.max(height / 2160, width / 7680) : Math.max(width / 3840, height / 2700);
    const age = Math.max(24, Math.min(336, Astro.moonAge(Date.now())));
    // One for each screen: they close together, and each has its own numbers.
    const shader = effect.addFragmentShader(Effect.MapTexture, "fly.frag");
    const set = (name, value) => effect.setUniform(shader, name, value);
    set("seconds", SECONDS);
    set("size", [width, height]);
    set("land", [width - 340 * unit, 330 * unit]);
    set("small", 92 * unit);
    set("big", Math.min(92 * 4.5 * unit, .4 * Math.min(width, height)));
    set("age", age * Math.PI / 180);
    animate({ window: window, duration: animationTime(SECONDS * 1000), curve: QEasingCurve.Linear,
              type: Effect.Shader, fragmentShader: shader, from: 0, to: 1 });
});
