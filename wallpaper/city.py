# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""The lights of the city, for paint.py: a plain seen from the hill, with districts, avenues and
parks. They go on three layers, because each has hours of its own: the lamps burn all night,
the windows go dark one by one, and the cars come and go. sky.frag puts them together.

Every window is alone in a cell of CELL pixels and stays inside it, so that the shader can switch
it by the cell's number and nothing else changes. Keep the two in step."""
import numpy as np

HORIZON, DEPTH = 1700, 1000      # the plain's own: at a distance of 1 it is DEPTH below it
CELL = 8, 7                      # each row of cells is shifted, by shift(row): no columns to be seen
MIDDLE = 1920

SODIUM, WHITE = np.array([1, .60, .25], np.float32), np.array([.96, .90, .82], np.float32)
WINDOWS = [np.array(c, np.float32) for c in ((1, .74, .42), (1, .85, .62), (1, .62, .32), (.66, .80, 1))]
HEAD, TAIL = np.array([1, .93, .80], np.float32), np.array([1, .24, .12], np.float32)

# Points on the plain: how far to the right, and how far away.
AVENUES = [[(1.15, 2.6), (.72, 5), (.1, 8), (-1.6, 12), (-5.5, 17)],
           [(-3.9, 3.5), (-2.9, 5.0), (-.2, 6.3), (2.6, 8.6), (9, 10.4), (17, 14)],
           [(2.1, 3.0), (2.7, 6), (4.6, 10), (9.5, 15)], [(-13, 7), (-9, 9.4), (-3.4, 10.4), (1.5, 13), (4, 17)],
           [(-13, 5.6), (-18, 11), (-27, 17)], [(12, 5), (15, 9), (24, 15)], [(17, 6), (26, 8.5), (44, 12)]]
NEW_LAMPS = 1, 5                 # the avenues that have white ones
PARKS = [(.1, 6.9, 1.0, .8), (-3.4, 11.5, 1.8, 1.5), (4.0, 13, 1.6, 1.6), (-10.5, 9.8, 1.6, 1.2),
         (12, 13, 2.6, 1.8), (-22, 12, 3, 1.8), (28, 10, 3, 1.4)]      # and how wide and deep


def shift(row):
    return row * .618034 % 1 * CELL[0]


def on_screen(x, z):
    return MIDDLE + DEPTH * x / z, HORIZON + DEPTH / z


def on_plain(x, y):
    return (x - MIDDLE) / (y - HORIZON), DEPTH / (y - HORIZON)


def patches(r, n=64):
    """Soft noise over the plain, 0 to 1, as a function of the place and of its grain."""
    g = r.random((n, n))
    def at(x, z, size):
        u, v = x / size % n, z / size % n; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
        a, b, i1, j1 = a * a * (3 - 2 * a), b * b * (3 - 2 * b), (i + 1) % n, (j + 1) % n
        return (g[i, j] * (1 - a) + g[i1, j] * a) * (1 - b) + (g[i, j1] * (1 - a) + g[i1, j1] * a) * b
    return at


def along(points, step):
    """Places at even distances on a smooth line through the points, and which way it runs there."""
    q = np.array(points, float); s = np.linspace(0, len(q) - 1, 400); e = np.pad(q, ((1, 1), (0, 0)), mode='edge')
    i = np.minimum(s.astype(int), len(q) - 2); f = (s - i)[:, None]; a, b, c, d = (e[i + k] for k in range(4))
    fine = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f**2 + (3 * b - a - 3 * c + d) * f**3)
    far = np.r_[0, np.cumsum(np.hypot(*np.diff(fine, axis=0).T))]; at = np.arange(0, far[-1], step)
    place = np.stack([np.interp(at, far, fine[:, k]) for k in (0, 1)], 1)
    way = np.gradient(place, axis=0); way /= np.hypot(*way.T)[:, None] + 1e-9
    # How far apart they come out on the screen: where they crowd, each is fainter.
    apart = np.hypot(*np.gradient(np.stack(on_screen(*place.T), 1), axis=0).T)
    return zip(place, way, apart)


_r = np.random.default_rng(11)
crowd, houses_in_front = patches(_r), patches(np.random.default_rng(5))
# The districts: a middle, how its streets are turned, how lively it is, and how wide a block.
MANY = 420
AT_X, AT_Z = _r.uniform(-85, 85, MANY), _r.uniform(1.5, 24, MANY)
TURN, LIVELY, BLOCK = _r.uniform(0, np.pi / 2, MANY), _r.beta(2.2, 2.0, MANY), _r.uniform(.34, .62, MANY)
FULL = np.random.default_rng(8).beta(.8, 1.1, 65521)      # of a house: how many are at home


def district(x, z):
    nearest, which = np.full(x.shape, 1e9), np.zeros(x.shape, int)
    for k in range(MANY):
        d = (x - AT_X[k])**2 + ((z - AT_Z[k]) * 1.25)**2
        m = d < nearest; nearest[m] = d[m]; which[m] = k
    return which


def neighbourhood(px, pz):
    """Where the houses and lamps gather, in the coordinates of the plain."""
    which = district(px, pz); t, b = TURN[which], BLOCK[which]
    u, v = (px * np.cos(t) + pz * np.sin(t)) / b, (-px * np.sin(t) + pz * np.cos(t)) / b * 1.5
    street = np.exp(-(np.minimum(abs(u - np.round(u)), abs(v - np.round(v))) / .11)**2)
    lost = np.clip((pz - 6) / 7, 0, .75); street = street * (1 - lost) + .55 * lost     # far off no street is to be seen
    avenue = np.full(px.size, 9.)
    for line in AVENUES:
        for (ax, az), _, _ in along(line, .15): avenue = np.minimum(avenue, (px - ax)**2 + (pz - az)**2)
    park = np.ones(px.size)
    for ax, az, across, deep in PARKS: park *= np.clip((((px - ax) / across)**2 + ((pz - az) / deep)**2 - .75) * 2.5, 0, 1)
    # Leave dark blocks between neighbourhoods, but keep the avenues through them.
    busy = np.clip((crowd(px, pz, 1.9) - .22) / .56, 0, 1)
    district_light = (.09 + 1.85 * LIVELY[which]**1.8) * (.16 + 2.05 * busy**1.4)
    houses = district_light * (.23 + 1.1 * street)
    lamps = .31 * street * (.14 + LIVELY[which]) * (.36 + 1.15 * busy)
    return houses, .54 * np.exp(-avenue / .055), lamps, park


def city(cv, y0, y1, front):
    """The part of it between two heights. The front part comes before the rock of the Acropolis."""
    left, wide, top = int(cv.xx[0, 0]), cv.xx.shape[1], int(cv.yy[0, 0])
    r = np.random.default_rng((31, front))
    def seen(x, y): return y0 <= y < y1 and left < x < left + wide and not (front and 2660 < x < 4300)
    def edge(y): return 1 if front else min(1, max(.15, (y - y0) / 16))

    for n, avenue in enumerate(AVENUES):
        for (x, z), (tx, tz), apart in along(avenue, .10):
            for side in (-1, 1):
                if houses_in_front(np.array([x + 40 * side]), np.array([z * 3.1]), .30)[0] < .40: continue
                u, v = on_screen(x - tz * .035 * side + r.normal() * .006, z + tx * .035 * side + r.normal() * .012); v -= 7 / z
                if not seen(u, v): continue
                near = min(1, 4.5 / z)
                cv.splat(cv.lights, u, v, .72 + .85 * near, WHITE if n in NEW_LAMPS else SODIUM,
                         (.32 + .39 * near) * min(1, apart / 6) * r.uniform(.6, 1.1) * edge(v))
        for (x, z), (tx, tz), apart in along(avenue, .045):
            for side, colour in ((-1, HEAD), (1, TAIL)):
                if r.random() < .5: continue
                u, v = on_screen(x - tz * .014 * side + r.normal() * .003, z + tx * .014 * side)
                if seen(u, v): cv.splat(cv.cars, u, v, .7 + 1.6 / z, colour, (.24 + .42 * r.random()) * min(1, apart / 4) * edge(v))

    # One window to a cell, or none.
    w, h = CELL
    column, row = (q.ravel() for q in np.meshgrid(np.arange(wide // w), np.arange((y0 - top) // h, (y1 - top) // h + 1)))
    cx, cy = left + shift(row) + (column + .5) * w, top + (row + .5) * h
    distance = DEPTH / (cy - HORIZON)
    size = np.clip(.74 + 2.2 / distance, .84, 1.38) * r.choice([.88, 1, 1.12], cx.size)
    x, y = (c + (r.random(cx.size) - .5) * (side - 2.5 * size).clip(.9) for c, side in ((cx, w), (cy, h)))
    px, pz = on_plain(x, y + r.random(cx.size) * 22 / distance)      # it is up a house, whose foot is further down
    houses, avenue, lamps, park = neighbourhood(px, pz)
    group = np.where(distance < 5, 3, 2)
    full = FULL[(column // group + 7919 * (row // (group + 1)) + 31 * group) % len(FULL)]
    much = houses * (.18 + 1.9 * full) + avenue * (.3 + full)
    much *= park * (.45 + .55 * np.exp(-((x - 2300) / 1700)**2))
    lit = r.random(cx.size) < np.minimum(much, .93)
    for i in np.flatnonzero(lit):
        colour, bright = WINDOWS[r.choice(4, p=[.46, .32, .15, .07])], .42 + .85 * r.random()**1.6
        bright *= min(1, .70 + 2.4 / pz[i]); s = size[i] * r.uniform(.85, 1.05)
        if seen(x[i], y[i]):
            # Its light ends inside the cell, or a trace of it would stay when it is switched off.
            part = np.s_[int(cy[i] - h / 2) - top:int(cy[i] + h / 2) - top + 1, max(0, int(cx[i] - w / 2) - left):int(cx[i] + w / 2) - left + 1]
            dx, dy = cv.xx[part] + .5, cv.yy[part] + .5           # the middles of the pixels
            inside = [np.clip((side / 2 - abs(d - c) - .5) / 1.2, 0, 1) for d, c, side in ((dx, cx[i], w), (dy, cy[i], h))]
            glow = np.exp(-((dx - x[i])**2 + (dy - y[i])**2) / (2 * s * s)) * inside[0] * inside[1]
            cv.windows[part] += (bright * edge(y[i]) * glow * cv.a[part])[..., None] * colour
    lamp = ~lit & (r.random(cx.size) < lamps * park)
    for i in np.flatnonzero(lamp):
        if not seen(x[i], y[i]): continue
        cv.splat(cv.lights, x[i], y[i], size[i], SODIUM, (.28 + .42 * r.random()) * edge(y[i]))
        if r.random() < .10: cv.splat(cv.lights, x[i], y[i], 8, SODIUM, .10 * edge(y[i]))

    # The air over a lively district glows a little, low and wide.
    for k in np.flatnonzero(LIVELY > .35):
        u, v = on_screen(AT_X[k], AT_Z[k])
        if not seen(u, v): continue
        w, h = 40 + 260 / AT_Z[k], 10 + 60 / AT_Z[k]
        part = np.s_[max(0, int(v - 3 * h) - top):int(v + 3 * h) - top + 1, max(0, int(u - 3 * w) - left):max(0, int(u + 3 * w) - left + 1)]
        glow = np.exp(-((cv.xx[part] - u) / w)**2 - ((cv.yy[part] - v) / h)**2) * np.clip((cv.yy[part] - y0 + 8) / 46, 0, 1)
        cv.lights[part] += (.075 * LIVELY[k] * glow * cv.a[part])[..., None] * SODIUM
