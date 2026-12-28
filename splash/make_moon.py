#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Made data/moon.jpg, the big moon of the splash, from NASA's map of the moon. It was run once:
    make_moon.py lroc_color_poles_4k.tif ../build/wallpaper/images/moon.png
The map is from the CGI Moon Kit, https://svs.gsfc.nasa.gov/4720 (13 MB). The second picture is the small
moon of the wallpaper; the big one gets the same tones, because it turns into that one. Needs numpy and
Pillow."""
import os, sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

R, FINE = 640, 3        # its radius, about what the map has in the middle; and samples to a pixel each way
chart = np.asarray(Image.open(sys.argv[1]).convert('L'), np.float32) / 255
rows, cols = chart.shape


def read(y, x):         # between its pixels
    y, x = np.clip(y, 0, rows - 1.001), x % cols
    i, j = y.astype(int), x.astype(int); fy, fx = y - i, x - j; k = (j + 1) % cols
    return (chart[i, j] * (1 - fx) + chart[i, k] * fx) * (1 - fy) + (chart[i + 1, j] * (1 - fx) + chart[i + 1, k] * fx) * fy


n = 2 * R * FINE
v, u = ((np.mgrid[0:n, 0:n] + .5) / FINE - R) / R; v = -v
rho = np.hypot(u, v); k = np.maximum(rho, 1); u, v = u / k, v / k
face = read((.5 - np.arcsin(v.clip(-1, 1)) / np.pi) * rows - .5, (.5 + np.arctan2(u, np.sqrt(np.clip(1 - u * u - v * v, 0, 1))) / (2 * np.pi)) * cols - .5)
face = face.reshape(2 * R, FINE, 2 * R, FINE).mean((1, 3)); rho = rho.reshape(2 * R, FINE, 2 * R, FINE).mean((1, 3))

# The tones of the small one: as much of the face is under each grey as there.
small = np.asarray(Image.open(sys.argv[2]).convert('RGB'), np.float32)[..., 0] / 255
half = small.shape[0] / 2; y, x = np.mgrid[0:2 * half, 0:2 * half] + .5
q = np.linspace(0, 1, 512)
face = np.interp(face, np.quantile(face[rho < .97], q), np.quantile(small[np.hypot(x - half, y - half) < .97 * half], q))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'moon.jpg')
Image.fromarray((face.clip(0, 1) * 255 + .5).astype(np.uint8)).save(out, quality=90, optimize=True)
