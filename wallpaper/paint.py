"""Paints the parts of the wallpaper that stay put: the hills, the city, the Acropolis,
the chapel and the cypresses, the moon's face, and what the clouds are made of. build.py runs it. It comes out the same every time.

It is mockup/wallpaper.py without its sky, in layers, and wider: the mock-up is 3840x2160
and is the middle of a canvas twice as wide, for screens that are wider than 16:9. All
measures are the mock-up's own pixels, so x runs from -1920 to 5760. The colours that are
only brushwork, the shades of marble and whitewash, are here and not in palette.py."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import palette as P

SPAN, LEFT, TOP, FOOT = 7680, -1920, 1440, 2160     # the land starts below 1440
H = FOOT - TOP


def rgb(c):
    return np.array(P.rgb(c), np.float32) / 255


def noise(w, h, base, octaves, seed):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp, tot = 1, 0
    for o in range(octaves):
        n = base * 2**o
        g = Image.fromarray((r.random((max(2, n * h // w + 2), n + 2)) * 255).astype(np.uint8))
        out += amp * np.asarray(g.resize((w, h), Image.BICUBIC), np.float32) / 255; tot += amp; amp *= .5
    return out / tot


def ridge(base, amp, rough, seed, shape):
    """The skyline of a hill. Inside the mock-up it is the mock-up's."""
    r, more = np.random.default_rng(seed), np.random.default_rng(seed + 1000)
    x = np.arange(LEFT, LEFT + SPAN); y = np.zeros(SPAN)
    for o in range(8):
        n = 3 * 2**o
        p = np.concatenate([more.random(n), r.random(n + 3), more.random(n)])
        u = x / 3840 * n + n; i = u.astype(int); f = u - i; f = f * f * (3 - 2 * f)
        y += (p[i] * (1 - f) + p[i + 1] * f - .5) * rough**o
    return base - amp * y + shape(x)


def grain(across, down, octaves, seed, ridged=False):
    """Noise with grains of that many pixels, as large as the land and some more below it."""
    r = np.random.default_rng(seed); out = np.zeros((H + 400, SPAN), np.float32); amp, tot = 1, 0
    for o in range(octaves):
        w, h = max(3, int(SPAN / across * 2**o)), max(3, int((H + 400) / down * 2**o))
        n = np.asarray(Image.fromarray(r.random((h, w)).astype(np.float32)).resize((SPAN, H + 400), Image.BICUBIC))
        out += amp * (1 - np.abs(2 * n - 1) if ridged else n); tot += amp; amp *= .5
    return out / tot


def carved(seed, cell=5):
    """A hillside that rain has run down: the ravines join on the way, as real ones do. Rows
    count down from the crest."""
    r = np.random.default_rng(seed); w, h = SPAN // cell, 620 // cell
    n = lambda a, b: np.asarray(Image.fromarray(r.random((b, a)).astype(np.float32)).resize((w, h), Image.BICUBIC))
    z = 17 * n(21, 3) + 6 * n(64, 6) + 2.2 * n(180, 14) + 1.1 * r.random((h, w)) - np.arange(h)[:, None] * .55
    for _ in range(140):
        water = np.ones(w); wet = np.ones((h, w))
        for y in range(h - 1):       # each cell runs into the lowest of the three below it
            below = np.stack([np.roll(z[y + 1], 1), z[y + 1], np.roll(z[y + 1], -1)])
            water = 1 + np.bincount((np.arange(w) + below.argmin(0) - 1) % w, water, w); wet[y + 1] = water
        gy, gx = np.gradient(z)
        z = z - np.minimum(.030 * np.sqrt(wet) * np.hypot(gx, gy), .5)
        q = np.pad(z, 1, mode='edge')
        z += .06 * (q[2:, 1:-1] + q[:-2, 1:-1] + q[1:-1, 2:] + q[1:-1, :-2] - 4 * z)
    z = gblur(z, .5); z -= gblur(z.mean(1)[:, None], 6)
    big = np.asarray(Image.fromarray(z.astype(np.float32)).resize((SPAN, h * cell), Image.BICUBIC))
    out = np.pad(big, ((0, H + 400 - h * cell), (0, 0)), mode='edge')
    return out / out.std() * .12 + .55


class Canvas:
    """Colour with its alpha multiplied in, and light that is added on top."""
    def __init__(self):
        self.yy, self.xx = np.mgrid[TOP:FOOT, LEFT:LEFT + SPAN].astype(np.float32)
        self.c = np.zeros((H, SPAN, 3), np.float32)
        self.a = np.zeros((H, SPAN), np.float32)
        self.silver = np.zeros_like(self.a)  # moonlit ridges and right-facing edges
        self.lights = np.zeros((H, SPAN, 3), np.float32)
        # Which way it faces, to the right and up, and how readily snow and water lie on it.
        self.right, self.up, self.lies = (np.zeros_like(self.a) for _ in range(3))

    def cover(self, colour, a):
        for im in (self.c, self.lights):
            im *= (1 - a)[..., None]
        for im in (self.silver, self.right, self.up, self.lies):
            im *= 1 - a
        self.c += colour * a[..., None]
        self.a[:] = self.a * (1 - a) + a

    def land(self, y, colours, depth, strength):
        a = np.clip(self.yy - y, 0, 1)
        g = np.clip((self.yy - y) / depth, 0, 1)[..., None]
        self.cover(rgb(colours[0]) * (1 - g) + rgb(colours[1]) * g, a)

        # A soft wash down the face, with a much narrower highlight at the crest.
        below = np.maximum(0, self.yy - y).astype(np.float32)
        facing = np.clip(.70 + np.gradient(y) * .8, .25, 1)
        self.silver += a * facing * strength * (.55 * np.exp(-below / 95) + .45 * np.exp(-below / 5))

    def slopes(self, y, which):
        """The shape of the hill that was just painted: 0 far, 1 the city's, 2 near."""
        a, below = np.clip(self.yy - y, 0, 1), np.maximum(0, self.yy - y)
        hill = grain(700, 260, 3, 7, True) if which == 2 else carved(5 + which)
        row = np.minimum(below, H + 398); i = row.astype(int); f = row - i; at = np.arange(SPAN)[None]
        h = gblur(hill[i, at] * (1 - f) + hill[i + 1, at] * f, (1.3, 1.3, 5)[which])
        gy, gx = np.gradient(h); steep = (80, 62, 60)[which]
        right = np.tanh(-gx * steep + np.gradient(gblur(y[None], 30)[0]) * .9)
        up = np.clip(.42 + gy * steep * .55, 0, 1) + .5 * np.exp(-below / 7)
        fine = .35 * (grain(26, 9, 3, 55 + which)[:H] - .5)
        if which == 0:
            lies = .98 - below / 420 + 1.1 * (h - .55) + fine
        elif which == 1:                                    # the city is on the flat
            flat = np.clip(1 - (self.yy - 1768) / 70, .12, 1); right *= flat; up = .35 + (up - .35) * flat
            lies = np.minimum(.80 + h - .55, .30 + .5 * flat) + 1.4 * fine
        else:
            lies = 1.0 + .5 * (h - .6) + fine
        self.right += a * right; self.up += a * up.clip(0, 1); self.lies += a * lies.clip(0, 1)

    def rock(self, a, y, x):
        """The same for the Acropolis, whose picture was just pasted there."""
        alpha = a[..., 3]; gy, gx = np.gradient(gblur(alpha, 1.5)); ly, lx = np.gradient(gblur(a[..., :3].mean(-1), 1.2))
        rock = self.yy > y + 312
        self.right += alpha * np.clip(-gx * 4 - lx * 9 * rock, -1, 1)
        self.up += alpha * np.clip(gy * 4 + .25 * rock - ly * 7 * rock, 0, 1)
        ledges = np.clip((gblur(.6 * grain(26, 4.5, 3, 71)[:H] + .4 * grain(210, 60, 2, 72)[:H], .6) - .50) * 3.2, 0, .155)
        ledges *= .55 + .45 * np.clip((self.yy - y - 440) / 90, 0, 1)
        wall = (self.yy > y + 270) & (self.yy < y + 277) & (self.xx > x + 205) & (self.xx < x + 1065)
        self.lies += alpha * np.maximum(np.maximum(tops(alpha, 4), rock * ledges), wall * .95)

    def front(self, a, near, gx, gb, before):
        """The same for the cypresses and the chapel. `before` is what was there without them."""
        # The hill comes up in front of the chapel's foot, and is still the hill.
        hill = (self.xx > gx - 62) & (self.xx < gx + 252) \
            & (self.yy >= np.maximum(gb + 5 - 9 * np.sin(np.pi * (self.xx - gx + 60) / 310), near + 1) - 1)
        for im, was in zip((self.right, self.up, self.lies), before):
            im[hill] = was[hill]
        alpha = a[..., 3]; solid = alpha * ~hill; dy, dx = np.gradient(gblur(alpha, 1.5))
        self.right += solid * np.clip(-dx * 4, -1, 1); self.up += solid * np.clip(dy * 4, 0, 1)
        x, y = self.xx - gx, self.yy - gb
        roof = (y < -103) & (y > -132 + abs(x - 95) * 28 / 105) & (x > -10) & (x < 200) & ~((x > 52) & (x < 138) & (y < -116))
        dome = (np.hypot(x - 95, y + 142) < 49) * np.clip((-159 + 1.2 * np.sin(x * .17) + .004 * (x - 95)**2 - y) / 3, 0, 1)
        chapel = np.maximum(np.maximum(roof, dome), tops(alpha, 4) * (y < -110))
        # A cypress holds it in tufts, on the moon's side.
        inside = gblur(alpha, 5)
        side = np.clip((inside - np.pad(inside, ((0, 6), (6, 0)))[6:, :-6]) * -4 + .30, 0, 1)
        tufts = np.minimum(np.clip((grain(15, 4, 2, 91)[:H] - .54) * 4, 0, 1) * side, .12)
        self.lies += solid * np.where((x > -12) & (x < 202), chapel, tufts)

    def splat(self, onto, x, y, r, colour, amount):
        R = int(r * 4) + 2; x0, y0 = int(x) - LEFT, int(y) - TOP
        sl = np.s_[max(0, y0 - R):max(0, y0 + R + 1), max(0, x0 - R):max(0, x0 + R + 1)]
        g = amount * np.exp(-((self.xx[sl] - x)**2 + (self.yy[sl] - y)**2) / (2 * r * r)) * self.a[sl]
        onto[sl] += g[..., None] * colour

    def paste(self, im, x, y, moonlight=None):
        """A picture whose top left is at x, y."""
        full = Image.new('RGBA', (SPAN, H)); full.paste(im, (x - LEFT, y - TOP))
        a = np.asarray(full, np.float32) / 255
        self.cover(a[..., :3], a[..., 3])
        alpha = a[..., 3]
        if moonlight is not None:
            # The full-width foreground mask already includes edge coverage.
            self.silver += np.asarray(moonlight, np.float32) / 255
        else:
            # Only the rock below the floodlit retaining wall catches a rim.
            exposed = np.pad(alpha, ((3, 0), (0, 3)), mode='edge')[:-3, 3:]
            self.silver += alpha * (1 - exposed) * .48 * (self.yy >= y + 310)
        return a


def tops(alpha, deep):
    """What has nothing above it, so many pixels deep."""
    return alpha * (1 - np.pad(alpha, ((deep, 0), (0, 0)))[:-deep])


LAMPS = [np.array(c, np.float32) for c in ((1, .70, .34), (1, .82, .56), (1, .56, .26), (.80, .88, 1))]


def city(cv, y0, y1, count, small, large, gain, seed):
    for part, (x0, w) in enumerate(((0, 3840), (LEFT, 1920), (3840, 1920))):
        r = np.random.default_rng((seed, part))
        for _ in range(count * w // 3840):
            u, x = r.random(), x0 + r.random() * w
            if r.random() > .35 + .65 * np.exp(-((x - 2500) / 1300)**2): continue
            c = LAMPS[r.choice(4, p=[.5, .28, .16, .06])]
            s, a = small + (large - small) * u, gain * (.25 + .75 * r.random()**2)
            y = y0 + (y1 - y0) * u
            cv.splat(cv.lights, x, y, s, c, a)
            if r.random() < .07: cv.splat(cv.lights, x, y, s * 6, c, a * .16)


def acropolis():
    """Drawn twice the size. It runs on to the right, past the edge of the mock-up."""
    W = 3400; im = Image.new('RGBA', (W, 1200), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    r = np.random.default_rng(4)
    poly = [(0, 1200), (70, 1080), (160, 930), (245, 790), (300, 690), (330, 610), (420, 566), (640, 556),
            (1900, 556), (2120, 572), (2230, 620), (2300, 700), (2390, 820), (2510, 920), (2700, 1010),
            (2950, 1100), (3300, 1200)]
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    nx = np.pad(noise(2600, 1200, 26, 5, 9), ((0, 0), (0, W - 2600)), 'reflect'); v = np.arange(1200)[:, None]
    lit = np.clip(1.15 - (v - 556) / 330, 0, 1)**1.35
    shade = np.clip(.75 + (nx - .5) * 2.6, .12, 1.1)
    col = np.zeros((1200, W, 4), np.float32)
    col[..., :3] = rgb(P.ROCK) + (lit * shade)[..., None] * (rgb(P.ROCK_LIT) - rgb(P.ROCK))
    col[..., 3] = np.asarray(m, np.float32) / 255
    im.paste(Image.fromarray((col.clip(0, 1) * 255).astype(np.uint8), 'RGBA'))
    # the retaining wall
    dr.polygon([(330, 612), (420, 548), (2120, 548), (2230, 622), (2120, 618), (420, 618)], fill=(214, 150, 88, 255))
    for i in range(420, 2120, 46): dr.line([(i, 552), (i + int(r.integers(-4, 5)), 616)], fill=(176, 116, 70, 255), width=2)
    dr.line([(330, 610), (420, 548), (2120, 548), (2230, 620)], fill=(255, 214, 150, 255), width=4)
    # Parthenon: long side, open in the middle as it stands
    x0, x1, base, cap = 1010, 1780, 540, 372
    for k, c in enumerate([(206, 142, 84), (226, 164, 100), (244, 188, 122)]):
        dr.rectangle([x0 - 18 + k * 6, base - k * 7 - 7, x1 + 18 - k * 6, base - k * 7 + 8], fill=c + (255,))
    dr.rectangle([x0 + 40, cap + 12, x1 - 40, base - 20], fill=(92, 56, 52, 255))      # the inside, in shadow
    dr.rectangle([x0 + 330, cap - 4, x0 + 480, base - 22], fill=(0, 0, 0, 0))
    n = 17; step = (x1 - x0 - 26) / (n - 1)
    for i in range(n):
        cx = x0 + 13 + i * step; ht = cap
        if 7 <= i <= 10: ht = [430, 470, 452, 412][i - 7]
        for j in range(-11, 12):
            f = 1 - abs(j - 3) / 16; c = tuple(int(a * f + b * (1 - f)) for a, b in zip((255, 218, 160), (150, 88, 60)))
            dr.line([(cx + j * .82, ht), (cx + j, base - 20)], fill=c + (255,), width=2)
        if ht == cap: dr.rectangle([cx - 15, cap - 6, cx + 15, cap + 3], fill=(255, 214, 154, 255))
    for a, b in ((x0 - 6, x0 + 13 + 6 * step + 18), (x0 + 13 + 11 * step - 18, x1 + 6)):
        dr.rectangle([a, cap - 26, b, cap - 6], fill=(240, 184, 120, 255)); dr.rectangle([a, cap - 48, b, cap - 27], fill=(224, 164, 102, 255))
        dr.line([(a, cap - 49), (b, cap - 49)], fill=(255, 226, 172, 255), width=3)
        for q in range(int(a) + 8, int(b) - 6, 21): dr.rectangle([q, cap - 45, q + 7, cap - 29], fill=(184, 124, 78, 255))
    dr.polygon([(x0 - 10, cap - 49), (x0 + 96, cap - 49), (x0 + 96, cap - 78), (x0 + 60, cap - 74)], fill=(238, 184, 122, 255))
    dr.polygon([(x1 + 10, cap - 49), (x1 - 70, cap - 49), (x1 - 52, cap - 70)], fill=(238, 184, 122, 255))
    # Erechtheion
    dr.rectangle([560, 440, 760, 540], fill=(196, 134, 84, 255)); dr.rectangle([548, 422, 772, 440], fill=(240, 188, 126, 255))
    for i in range(6): dr.rectangle([646 + i * 11, 446, 652 + i * 11, 538], fill=(255, 216, 160, 255))
    dr.rectangle([500, 478, 566, 488], fill=(240, 188, 126, 255))
    for i in range(4): dr.rectangle([504 + i * 17, 488, 511 + i * 17, 540], fill=(250, 206, 148, 255))
    # Propylaea
    dr.rectangle([1960, 470, 2100, 482], fill=(238, 184, 122, 255))
    for i in range(6): dr.rectangle([1966 + i * 25, 482, 1976 + i * 25, 548], fill=(250, 206, 148, 255))
    # pines along the foot
    def pine(r, q, x):
        s = int(r.integers(9, 26)); y = int(930 + 270 * q - 70 * np.exp(-((x - 1300) / 800)**2)); x = int(max(x, 330 - 300 * q))
        g = int(r.integers(0, 9)); dr.ellipse([x - s, y - s * .8, x + s, y + s * .8], fill=(19 + g, 19 + g, 42 + g, 255))
    for _ in range(2600): q = r.random(); pine(r, q, int(r.integers(150, 2620)))
    r = np.random.default_rng(44)
    for _ in range(700): q = r.random()**.6; pine(r, q, int(r.integers(2560, 2700 + int(620 * q))))
    # it must not pull the eye off the windows: less of what the floodlights reach
    a = np.asarray(im.resize((W // 2, 600), Image.LANCZOS), np.float32).copy()
    warm = np.clip((a[..., 0] - 60) / 120, 0, 1)[..., None]
    a[..., :3] *= 1 - warm * (1 - np.array([.76, .73, .74], np.float32))
    return Image.fromarray(a.astype(np.uint8))


def foreground(near):
    """Cypresses, and a chapel with somebody in it."""
    fg = Image.new('RGBA', (SPAN, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(fg)
    silver = Image.new('L', fg.size); rim = ImageDraw.Draw(silver)
    at = lambda x: int(near[int(x) - LEFT])
    X, Y = -LEFT, -TOP
    def cypress(r, x, h):
        b = near[int(x) - LEFT] + 14; w = h * .115; j = 0
        for i in range(int(h)):
            u = i / h; j = .7 * j + .9 * r.normal()
            ww = max(.6, w * u**.72 * (1 - .5 * max(0, (u - .70) / .30)**2) * 1.18 + j * min(1, u * 4)); y = b - h + i + Y
            dr.line([(x - ww + X, y), (x + ww + X, y)], fill=(13, 15, 34, 255))
            rim.line([(x + max(-ww, ww - 2.2) + X, y), (x + ww + X, y)], fill=82)
    r = np.random.default_rng(77)
    for x, h in ((150, 250), (222, 330), (300, 235), (905, 300), (975, 220), (1300, 190), (1352, 250), (1960, 170),
                 (2016, 215), (2610, 190), (3700, 260), (3772, 200)): cypress(r, x, h)
    for x, h in ((-1690, 240), (-1622, 310), (-1010, 200), (-420, 270), (-350, 215), (4190, 230), (4640, 280),
                 (4706, 210), (5330, 250), (5400, 320)): cypress(r, x, h)
    gx = 590; gb = max(at(x) for x in range(gx, gx + 190)) + 8
    def box(f, a, b, c, d, fill, *more, **kw): f([gx + a + X, gb + b + Y, gx + c + X, gb + d + Y], *more, fill=fill, **kw)
    box(dr.rectangle, 0, -104, 190, 20, (30, 34, 68, 255))
    box(rim.rectangle, 130, -104, 190, 20, 64)
    dr.polygon([(gx + X + a, gb + Y + b) for a, b in ((-10, -104), (95, -132), (200, -104))], fill=(44, 50, 92, 255))
    box(dr.rectangle, 52, -146, 138, -116, (30, 35, 70, 255))
    box(rim.rectangle, 112, -146, 138, -116, 68)
    box(dr.ellipse, 88, -141, 100, -119, (158, 106, 66, 255))
    dr.pieslice([gx + 47 + X, gb - 190 + Y, gx + 143 + X, gb - 94 + Y], 180, 360, fill=(34, 40, 80, 255))
    box(rim.arc, 47, -190, 143, -94, 174, 262, 358, width=4)
    for bar in ((93, -226, 97, -188), (83, -214, 107, -210)):
        box(dr.rectangle, *bar, (22, 26, 54, 255))
        box(rim.rectangle, *bar, 154)
    dr.rounded_rectangle([gx + 30 + X, gb - 72 + Y, gx + 53 + X, gb - 34 + Y], 10, fill=(196, 134, 74, 255))
    box(dr.ellipse, 78, -64, 112, -26, (204, 134, 70, 255)); box(dr.rectangle, 78, -45, 112, 20, (204, 134, 70, 255))
    for q in range(-60, 251):      # the hill comes up in front of its foot
        y = max(gb + 6 - int(9 * np.sin(np.pi * (q + 60) / 310)), at(gx + q) + 1)
        rim.line([(gx + q + X, y + Y), (gx + q + X, H)], fill=0)
        ends = min(1, (q + 61) / 50, (251 - q) / 50)      # and it has no ends to be seen
        for i in range(60):
            if y + i + Y < H: fg.putpixel((gx + q + X, y + i + Y), (16, 18, 42, int(255 * (1 - i / 60) * ends)))
    soften = ImageFilter.GaussianBlur(.6)
    # With the alpha multiplied in, or the blur draws a dark line round everything.
    return fg.convert('RGBa').filter(soften).convert('RGBA'), silver.filter(soften), gx, gb


def vegetation(near):
    """Clumps of scrub and fine bent grasses on the near hill, in picture coordinates."""
    mask = Image.new('L', (SPAN, H))
    dr = ImageDraw.Draw(mask)
    rng = np.random.default_rng(145)
    pick = rng.uniform

    def ground(x):
        return near[int(x)] - TOP

    def twig(x, y, length, angle, depth):
        dx, dy = length * np.sin(angle), -length * np.cos(angle)
        dr.line((x, y, x + dx, y + dy), 255, width=max(1, round(length * .14)))
        if depth:
            for side in (-1, 1):
                part = pick(.65, 1)
                twig(x + dx * part, y + dy * part, length * pick(.52, .78),
                     angle + side * pick(.27, .85), depth - 1)
        else:
            # Narrow sprays of leaves at the ends of the branches.
            for _ in range(7):
                u, v = x + dx + rng.normal(0, 4), y + dy + rng.normal(0, 3)
                dr.ellipse((u - 3, v - 2, u + 3, v + 2), 255)

    # Leave an opening around the chapel and a few clear stretches of skyline.
    for centre, spread, height in ((-1780, 120, 35), (-1050, 185, 29), (-380, 156, 35),
                                   (115, 170, 36), (425, 93, 18), (956, 120, 24),
                                   (1280, 155, 32), (1740, 95, 15), (2010, 106, 28),
                                   (2530, 176, 30), (3040, 95, 18), (3480, 140, 19),
                                   (3780, 175, 36), (4330, 128, 22), (5060, 167, 31),
                                   (5500, 143, 28)):
        for _ in range(12):
            x = centre - LEFT + pick(-.65, .65) * spread
            twig(x, ground(x) + 10, height * pick(.4, 1), pick(-.85, .85), 3)
        for _ in range(spread // 4):
            x = centre - LEFT + pick(-1, 1) * spread
            y, h = ground(x) + 5, pick(12, 32)
            for _ in range(9):
                dx, dy = pick(-.85, 1.15) * h, pick(.42, 1) * h
                dr.polygon([(x - 2, y), (x + .36 * dx, y - .67 * dy),
                            (x + dx, y - dy), (x + 2, y)], 255)
    # Only the exposed upper-right leaves and blade tips catch the moon.
    cover = np.asarray(mask.filter(ImageFilter.GaussianBlur(.7)))
    shade = np.asarray(mask.filter(ImageFilter.GaussianBlur(2)))
    exposed = np.pad(shade, ((3, 0), (0, 2)), mode='edge')[:-3, 2:]
    return cover, np.minimum(cover, 255 - exposed)


def land(out):
    cv = Canvas()
    far = ridge(1690, 90, .46, 3, lambda x: -230 * np.exp(-((x - 1250) / 950)**2) - 90 * np.exp(-((x - 2500) / 600)**2)
                - 120 * np.exp(-((x + 1500) / 700)**2) - 110 * np.exp(-((x - 5100) / 800)**2))
    cv.land(far, P.HILLS[0], 330, .74); cv.slopes(far, 0)
    city_hill = ridge(1735, 70, .48, 8, lambda x: -70 * np.exp(-((x - 500) / 500)**2))
    cv.land(city_hill, P.HILLS[1], 200, .54); cv.slopes(city_hill, 1)
    city(cv, 1752, 1960, 7200, .9, 1.9, .95, 24)
    ax, ay = 3290, 1640      # the middle of the Acropolis
    cv.c += (np.exp(-(((cv.xx - ax) / 620)**2 + ((cv.yy - ay + 90) / 230)**2)) * cv.a * .15)[..., None] * rgb(P.SKY_LIGHT['flood'])
    cv.rock(cv.paste(acropolis(), ax - 650, ay - 278), ay - 278, ax - 650)
    city(cv, 1935, 2060, 1500, 1.4, 2.4, .8, 25)
    near = ridge(1985, 80, .47, 14, lambda x: -120 * np.exp(-((x - 560) / 620)**2) + 35 * np.exp(-((x - 2100) / 500)**2)
                 - 95 * np.exp(-((x - 3500) / 700)**2) - 60 * np.exp(-((x + 1500) / 600)**2) - 70 * np.exp(-((x - 5300) / 600)**2))
    cv.land(near, P.HILLS[2], 160, .34); cv.slopes(near, 2)
    # Split the painted ridges and rock into their moonless colour and the
    # additional light at full moon, in the same units as the foreground.
    cv.c -= .095 * cv.silver[..., None] * rgb(P.SKY_LIGHT['halo'])
    cv.silver *= .22
    fg, rim, gx, gb = foreground(near)
    before = [im.copy() for im in (cv.right, cv.up, cv.lies)]
    cv.front(cv.paste(fg, LEFT, TOP, moonlight=rim), near, gx, gb, before)
    # a lamp, not a floodlight: it is for finding, not for noticing
    cv.splat(cv.c, gx + 42, gb - 50, 20, np.array([1, .62, .25]), .07); cv.splat(cv.c, gx + 95, gb - 22, 34, np.array([1, .58, .22]), .08)
    a = cv.a.clip(0, 1); c = cv.c / np.maximum(a, 1e-3)[..., None]
    whole = np.dstack([c, a]); whole[a < .003] = 0
    byte = lambda f: (f.clip(0, 1) * 255 + .5).astype(np.uint8)
    middle = np.s_[:, -LEFT:-LEFT + 3840]
    Image.fromarray(byte(whole)).save(os.path.join(out, 'land-wide.png')); Image.fromarray(byte(whole[middle])).save(os.path.join(out, 'land.png'))
    # The other two channels carry the optional foliage without an extra texture.
    silver = Image.fromarray(np.dstack((byte(cv.silver), *vegetation(near))))
    silver.save(os.path.join(out, 'silver-wide.png'))
    silver.crop((-LEFT, 0, 3840 - LEFT, H)).save(os.path.join(out, 'silver.png'))
    relief = byte(np.dstack((cv.right * .5 + .5, cv.up, cv.lies)))
    Image.fromarray(relief).save(os.path.join(out, 'relief-wide.png')); Image.fromarray(relief[middle]).save(os.path.join(out, 'relief.png'))
    lit = byte(cv.lights)[LIGHTS_TOP - TOP:LIGHTS_FOOT - TOP]
    Image.fromarray(lit).save(os.path.join(out, 'lights-wide.png')); Image.fromarray(lit[middle]).save(os.path.join(out, 'lights.png'))


LIGHTS_TOP, LIGHTS_FOOT = 1740, 2080     # sky.frag knows these, and TOP


def gblur(a, sigma):
    r = max(1, int(np.ceil(3 * sigma)))
    x = np.arange(-r, r + 1, dtype=np.float32)
    k = np.exp(-.5 * (x / sigma)**2); k /= k.sum()
    p = np.pad(a, ((0, 0), (r, r)), mode='edge')
    out = sum(w * p[:, i:i + a.shape[1]] for i, w in enumerate(k))
    p = np.pad(out, ((r, r), (0, 0)), mode='edge')
    return sum(w * p[i:i + a.shape[0], :] for i, w in enumerate(k))


def moon(out):
    """The moon's real face: NASA's map (LRO, public domain; svs.gsfc.nasa.gov/4720) on a
    sphere, with its north up. Red holds the normalised albedo; green and blue hold tangent
    slopes (east, north) for grazing crater relief along the terminator."""
    R = 256
    v, u = (np.mgrid[0:2 * R, 0:2 * R] + .5 - R) / R; v = -v
    rho = np.hypot(u, v); k = np.maximum(rho, 1); u, v = u / k, v / k; w = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    m = np.asarray(Image.open(os.path.join(os.path.dirname(HERE), 'mockup', 'moon-map.jpg')).convert('L').resize((2048, 1024), Image.LANCZOS), np.float32) / 255
    f = m[((.5 - np.arcsin(v.clip(-1, 1)) / np.pi) * 1023).astype(int), ((.5 + np.arctan2(u, w) / (2 * np.pi)) * 2047).astype(int)]
    lo, hi = np.percentile(f[rho < .95], [2, 98]); f = np.clip((f - lo) / (hi - lo), 0, 1)
    # Soft-cap bright ejecta rays so they do not turn into cliffs; keep maria smoother than highlands.
    base = np.minimum(f, .86) + .14 * np.tanh(np.maximum(f - .86, 0) / .14)
    macro = gblur(base, 7.5)
    detail = gblur(base, 2.2) - macro
    rough = np.clip((macro - .22) / .38, .28, 1.0)
    h = .60 * macro + 1.25 * detail * rough
    limb = np.clip((.97 - rho) / .08, 0, 1)
    sx = np.tanh(-((np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * .5) * 11.0) * limb
    sy = np.tanh(-((np.roll(h, 1, axis=0) - np.roll(h, -1, axis=0)) * .5) * 11.0) * limb
    packed = np.stack([f, .5 + .5 * sx, .5 + .5 * sy], axis=-1)
    Image.fromarray((packed.clip(0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, 'moon.png'))


def wrapped(h, w, ky, kx, octaves, fall, seed, tall):
    """Noise that meets itself at the sides, and at the top and foot too if it is tall."""
    r = np.random.default_rng(seed); n = np.zeros((h, w)); amp, tot = 1, 0
    for o in range(octaves):
        rows, cols = ky * 2**o + (0 if tall else 1), kx * 2**o; q = r.random((rows, cols))
        y = np.arange(h) / h * ky * 2**o; x = np.arange(w) / w * cols
        y0, x0 = y.astype(int), x.astype(int); fy, fx = y - y0, x - x0; fy = (fy * fy * (3 - 2 * fy))[:, None]; fx = fx * fx * (3 - 2 * fx)
        y1, x1 = (y0 + 1) % rows, (x0 + 1) % cols
        n += amp * ((q[y0][:, x0] * (1 - fx) + q[y0][:, x1] * fx) * (1 - fy) + (q[y1][:, x0] * (1 - fx) + q[y1][:, x1] * fx) * fy)
        tot += amp; amp *= fall
    return n / tot


def grey(a, path):
    a = np.pad(a, 1, 'wrap')       # so that it can be read across its own edge
    Image.fromarray((a.clip(0, 1) * 255 + .5).astype(np.uint8)).convert('RGB').save(path)


def clouds(out):
    """One seamless texture. Red says where there is cloud at all, green the swept ice fibres,
    blue their fine, bright edges. Warp the fibres before resampling, once at build time."""
    def field(rows, cols, seed):
        return wrapped(512, 1024, rows, cols, 6, .56, seed, True)
    low = wrapped(512, 1024, 6, 2, 6, .55, 21, True)
    bank = field(4, 4, 32)
    wind = field(3, 3, 40)
    fibres = field(30, 4, 11)
    y, x = np.indices(low.shape)
    v = y + (wind - .5) * 114 + 23 * np.sin(x * 2 * np.pi / 1024)
    i = np.floor(v).astype(int)
    wisps = fibres[i % 512, x] * (1 - (v - i)) + fibres[(i + 1) % 512, x] * (v - i)
    cover = np.clip((bank - .455) * 4.7, 0, 1)
    high = cover * np.clip((wisps - .32) * 2.7, 0, 1)
    edge = np.clip((high - np.roll(high, 3, axis=0)) * 1.8, 0, 1)
    data = np.stack([low, high, edge], axis=-1)
    Image.fromarray(np.pad((data * 255 + .5).astype(np.uint8),
                           ((1, 1), (1, 1), (0, 0)), 'wrap')).save(os.path.join(out, 'clouds.png'))


def puff(out):
    """A cube of cloud, 64 each way, that repeats in all three directions, as an atlas: eight
    rows of eight slices, each with a texel of margin. Red holds the billows clouds.frag builds
    them from, green and blue the finer curls it bites out of them."""
    N = 64
    def cells(n, seed):         # high at scattered points, low halfway between them
        p = np.random.default_rng(seed).random((n, n, n, 3)); g = (np.arange(N) + .5) / N * n
        at = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1); i = at.astype(int); near = np.full((N, N, N), 9.)
        for d in np.ndindex(3, 3, 3):
            j = i + np.array(d) - 1; q = p[tuple(np.moveaxis(j % n, -1, 0))]
            near = np.minimum(near, ((j + q - at)**2).sum(-1))
        return 1 - np.clip(np.sqrt(near), 0, 1)
    def value(n, seed):
        a = np.random.default_rng(seed).random((n, n, n)); g = np.arange(N) / N * n; i = g.astype(int); f = g - i
        f = f * f * f * (f * (6 * f - 15) + 10)
        for axis in range(3):
            a = np.moveaxis(a, axis, -1); a = np.moveaxis(a[..., i] * (1 - f) + a[..., (i + 1) % n] * f, -1, axis)
        return a
    def layers(kind, n, octaves, seed):
        a = sum(kind(n * 2**o, seed + o) * .5**o for o in range(octaves)); return (a - a.min()) / (a.max() - a.min())
    base = .45 * layers(value, 4, 4, 1) + .55 * layers(cells, 4, 3, 11)
    base = (base - base.min()) / (base.max() - base.min())
    cube = np.stack([base, layers(cells, 6, 3, 21), layers(cells, 12, 2, 31)], axis=-1)
    atlas = np.zeros((528, 528, 3))
    for k in range(N):
        atlas[k // 8 * 66:k // 8 * 66 + 66, k % 8 * 66:k % 8 * 66 + 66] = np.pad(cube[k], ((1, 1), (1, 1), (0, 0)), 'wrap')
    Image.fromarray((atlas * 255 + .5).astype(np.uint8)).save(os.path.join(out, 'puff.png'))


def paint(out):
    os.makedirs(out, exist_ok=True)
    land(out); moon(out)
    clouds(out); puff(out)


if __name__ == '__main__':
    paint(sys.argv[1])
