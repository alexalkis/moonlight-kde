#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Writes data/milky.png: how bright the Milky Way is, with its real dust, laid out straight.

It comes from NASA's Deep Star Maps of 2012, a hundred million stars of the Bright Star,
Tycho-2 and UCAC3 catalogues, plotted by Ernie Wright (NASA/Goddard Space Flight Center
Scientific Visualization Studio, https://svs.gsfc.nasa.gov/3895). NASA's work is generally
not under copyright in the United States, and NASA asks to be named as the source.
Their newer map of 2020 is finer, but its Milky Way is made of ESA's Gaia catalogue, which
is not for commercial use (CC BY-NC 3.0 IGO). So not that one.

Usage:  python3 make_milky.py starmap_8k.tif      (needs numpy, scipy and Pillow)
        (45 MB, from the page above)
Not a build step: what it writes is committed. sky.frag reads it; keep the two in step.

Across: galactic longitude, 0 to 360. Down: latitude, -31 to 31. One texel of margin.
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
WIDE, HIGH, REACH = 4096, 704, 31
CENTRE = np.array([-0.054876, -0.873437, -0.483835])      # as in sky.frag, J2000
POLE = np.array([-0.867666, -0.198076, 0.455984])


def main():
    Image.MAX_IMAGE_PIXELS = None
    # Only how bright it is: the colours of UCAC3 change from one plate to the next, in squares.
    a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32).mean(-1)
    high, wide = a.shape
    # The map is centred on 0h, and right ascension grows to the left.
    where = lambda ra, dec: ((90 - dec) / 180 * high - .5, (.5 - ra / 360) % 1 * wide - .5)
    for name, ra, dec in (('Vega', 279.235, 38.784), ('Sirius', 101.287, -16.716), ('Antares', 247.352, -26.432), ('Deneb', 310.358, 45.280)):
        y, x = (round(q) for q in where(ra, dec))
        if a[y - 1:y + 2, x - 1:x + 2].max() < 150:
            sys.exit(f'{name} is not where it should be: is this starmap_8k.tif, in celestial coordinates?')
    # The stars go, for the wallpaper has its own; what is left is the light of the faint ones.
    a = nd.gaussian_filter(np.minimum(a, nd.median_filter(a, 9, mode='wrap') + 5), 1.2, mode='wrap')

    l, b = np.meshgrid((np.arange(WIDE) + .5) / WIDE * 360, (np.arange(HIGH) + .5) / HIGH * 2 * REACH - REACH)
    L, B = np.radians(l), np.radians(b)
    d = (np.cos(B) * np.cos(L))[..., None] * CENTRE + (np.cos(B) * np.sin(L))[..., None] * np.cross(POLE, CENTRE) \
        + np.sin(B)[..., None] * POLE
    ra, dec = np.degrees(np.arctan2(d[..., 1], d[..., 0])), np.degrees(np.arcsin(d[..., 2].clip(-1, 1)))
    g = nd.map_coordinates(a, where(ra, dec), order=1, mode='grid-wrap')
    # The bright stars are wider than that. Dust is dark, so what stands out can go.
    # A quarter of the texels will do to say what stands out.
    edge = 40
    g = np.pad(g, ((0, 0), (edge, edge)), 'wrap')
    usual = nd.percentile_filter(g[::2, ::2], 40, 17, mode='nearest')
    g = np.minimum(g, nd.zoom(usual, 2, order=1, grid_mode=True, mode='nearest') + 3.5)
    g = nd.gaussian_filter(g, .8, mode='nearest')[:, edge:-edge]

    # Away from the plane there is always some light; that much is the sky's, not the Milky Way's.
    away = (l + 180) % 360 - 180
    # Taken off gently, or the thin parts would end in edges.
    light = np.logaddexp(0, (g - 9.5) / 1.8) * 1.8 / 26
    light *= .74 + .5 * np.exp(-(away / 38)**2)        # the catalogue runs out of stars in the crowd there
    light *= np.clip((REACH - .5 - np.abs(b)) / 16, 0, 1)**.8
    light = 1.12 * np.tanh(light / 1.12)               # and the brightest cloud keeps its shape
    light = np.pad(light, 1, 'wrap')                   # so that it can be read across its own edge
    print('brightest', light.max().round(2), ' middling, in the plane', np.median(light[HIGH // 2 - 40:HIGH // 2 + 40]).round(2))
    Image.fromarray((light.clip(0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(HERE, 'data', 'milky.png'), optimize=True)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main()
