# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Moonlight's paper: what title bars, toolbars, sidebars, dialogs, menus and the panel
are made of. The bumps are lit by the moon, upper right, like every other edge.

A tile is N screen pixels square and wraps. Draw it one to one, never scaled, over the
surface's own colour. It comes out the same every time."""
import functools
import numpy as np
from PIL import Image
import palette as p

N = 1024
SOFT = .35      # every paper surface but menus
MENU = .20      # small, and full of text


@functools.cache
def sheet():
    """How much lighter or darker each pixel is, in levels of 255, at full strength."""
    freq = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.fftfreq(N)[None, :])
    r = np.random.default_rng(2)
    blur = lambda a, s: np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * s * freq) ** 2)).real
    unit = lambda a: (a - a.mean()) / a.std()
    noise = lambda s: unit(blur(r.normal(size=(N, N)), s))
    fibres = np.zeros((N, N))
    for _ in range(1500):
        x, y, a = r.uniform(0, N), r.uniform(0, N), r.uniform(0, 2 * np.pi)
        bend, high = r.normal(0, .006), r.uniform(.2, 1)
        for _ in range(int(r.uniform(12, 60))):
            fibres[int(y) % N, int(x) % N] = high
            x += np.cos(a); y += np.sin(a); a += bend
    # Narrow fibres have steeper sides. Keep them low so they catch less light.
    h = .8 * noise(1.3) + 1.5 * noise(2.6) + .32 * unit(blur(fibres, .65))
    lit = (h - np.roll(h, 1, 1)) + (np.roll(h, -1, 0) - h)
    lit = np.clip(unit(-lit), -3, 3)     # a slope that faces the upper right is lit
    return 3.8 * unit(lit) + 1.1 * noise(22)


def tile(levels, path):
    """Moonlight where it is lighter and black where it is darker, as alpha. The two
    divisors make a level about a level on DUSK."""
    up = levels > 0
    out = np.zeros((N, N, 4), np.uint8)
    out[up, :3] = p.rgb(p.MOON)
    out[..., 3] = np.clip(np.where(up, levels / 165, -levels / 40) * 255, 0, 255).round()
    Image.fromarray(out).save(path, "PNG")
