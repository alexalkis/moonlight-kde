# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Brushwork shared by the still and live views of Athens."""
import numpy as np


def cypresses(draw, near, left=0, top=0, rim=None):
    """Draw into the picture and its moonlight mask, in the coordinates of the hill."""
    light = 82 if rim is not None else (58, 66, 112, 255)
    if rim is None: rim = draw
    trees = ((150, 250), (222, 330), (300, 235), (905, 300), (975, 220), (1300, 190),
             (1352, 250), (1960, 170), (2016, 215), (2610, 190), (3700, 260), (3772, 200),
             (-1690, 240), (-1622, 310), (-1010, 200), (-420, 270), (-350, 215),
             (4190, 230), (4640, 280), (4706, 210), (5330, 250), (5400, 320))
    for x, h in trees:
        if not left <= x < left + len(near): continue
        r = np.random.default_rng((77, x + 1920))
        y = int(near[x - left]) + 14 - h - top
        u = np.arange(h) / h
        centre = x - left + h * r.uniform(-.041, .041) * (1 - u)**1.5
        centre += r.uniform(-3, 3) * np.sin(2 * np.pi * u)
        # A narrow leader, a fuller shoulder, then a short taper into the hill.
        shoulder = r.uniform(.62, .76)
        width = h * r.uniform(.087, .116) * np.sin(np.pi * u / (2 * shoulder))**r.uniform(.85, 1.16)
        width *= 1 - .48 * np.maximum(0, (u - shoulder) / (1 - shoulder))**2

        def edge():
            # Independent sprays on either side, with finer broken tips.
            sprays = np.interp(u, np.linspace(0, 1, h // 11), r.normal(size=h // 11))
            tips = np.interp(u, np.linspace(0, 1, h // 3), r.normal(size=h // 3))
            return np.maximum(.6, width * (1 + .068 * sprays + .047 * tips)
                              + np.minimum(1, u * 6) * r.normal(size=h))
        west, east = centre - edge(), centre + edge()
        for i, (a, b) in enumerate(zip(west, east)):
            # Let the lowest branches merge into the slope.
            if i > h - 16:
                inset = (b - a) * .46 * ((i - h + 16) / 16)**2
                a += inset
                b -= inset
            draw.line([(a, y + i), (b, y + i)], fill=(13, 15, 34, 255))
            # Catch the tops of the sprays. Leave the recesses in shade.
            if i < h - 14 and b >= east[max(0, i - 3)] - 1:
                rim.line([(max(a, b - 2.2), y + i), (b, y + i)], fill=light)


def lamplight(image, x, y):
    """Warm the stone next to each opening and the ground just outside the door."""
    wall = image[y - 146:y + 56, x:x + 191]
    dy, dx = np.mgrid[-146:56, :191].astype(np.float32)
    def wash(cx, cy, w, h):
        return np.exp(-((dx - cx) / w)**2 - ((dy - cy) / h)**2)
    spill = .13 * wash(94, -130, 15, 18) * (dy < -116)
    spill += .17 * wash(42, -51, 24, 32) + .14 * wash(95, -25, 36, 44)
    spill += .12 * wash(92, 3, 43, 9) + .045 * wash(83, 13, 64, 18)
    # Keep the glass itself dim, even when the live candle flickers.
    spill *= np.where(wall[..., 0] > wall[..., 2], .45, 1)
    wall += spill[..., None] * np.array([1, .56, .19], np.float32)
