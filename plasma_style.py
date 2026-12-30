# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""The Plasma style: panel, popups, tooltips, task buttons, selected rows and headings.
What is not here, Plasma takes from its default style.

A frame is nine pieces of an SVG with fixed names (topleft, top, ...). Two of KSvg's
hints do the work here:

hint-compose-over-border  lays the middle piece under the whole frame, cut to the
    mask-* pieces, in screen pixels: a tile keeps its size at any scale. Without it
    the tile is scaled with the desktop, and paper blurs.
21-21-topleft             is used instead of topleft where that is 21 screen pixels
    wide. So each scale can have an edge that is a whole number of pixels."""
import base64, gzip, io, json, math, os
import numpy as np
from PIL import Image
import palette as p, paper

SCALES = (1, 1.25, 1.5, 1.75, 2, 2.25, 2.5, 3)
CELL = 12           # of a corner; a whole number of pixels at every one of SCALES
LONG = (1024, 8192)  # pixels; a side is drawn this long and pressed to fit
NAMES = (('topleft', 'top', 'topright'), ('left', 'center', 'right'), ('bottomleft', 'bottom', 'bottomright'))


class Sheet:
    """An SVG, as a column of named elements. Each is drawn by f(x, y)."""
    def __init__(self):
        self.parts, self.defs, self.y = [], [], 0

    def add(self, name, w, h, draw=None):
        x, y = 0, self.y
        # The empty rectangle gives the element its size, whatever is drawn in it.
        self.parts.append(f'<g id="{name}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" fill-opacity="0"/>'
                          f'{draw(x, y) if draw else ""}</g>')
        self.y += int(np.ceil(h)) + 2

    def margins(self, top, right, bottom, left, prefix='', kind='margin'):
        for side, w, h in (('top', 1, top), ('bottom', 1, bottom), ('left', left, 1), ('right', right, 1)):
            self.add(f'{prefix}hint-{side}-{kind}', w, h)

    def gradient(self, stops, x1, y1, x2, y2):
        """stops: (at, colour, alpha), across the box of whatever is filled with it."""
        name = f'g{len(self.defs)}'
        self.defs.append(f'<linearGradient id="{name}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">' + ''.join(
            f'<stop offset="{at:.4f}" stop-color="{c}" stop-opacity="{a:.4f}"/>' for at, c, a in stops) + '</linearGradient>')
        return f'url(#{name})'

    def svg(self):
        # KSvg makes a first frame of the size the file gives, so that is small. The elements
        # lie outside it, which matters to nobody: they are only ever asked for by name.
        return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="64" height="64" viewBox="0 0 64 64"><defs>{"".join(self.defs)}</defs>'
                + '\n'.join(self.parts) + '</svg>\n')


def png(image):
    out = io.BytesIO()
    image.save(out, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(out.getvalue()).decode()


def picture(uri, w, h):
    return lambda x, y: f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="{uri}"/>'


def box(w, h, fill, alpha=1, dx=0, dy=0, r=0):
    return lambda x, y: (f'<rect x="{x + dx}" y="{y + dy}" width="{w}" height="{h}" rx="{r}" '
                         f'fill="{fill}" fill-opacity="{alpha}"/>')


def corner(right, bottom, w, h, r, fill, alpha=1, line=None, dx=0, dy=0):
    """A corner of a rounded box in a cell of w by h, dx and dy in from the cell's outside.
    With line, only its edge."""
    def draw(x, y):
        at = lambda u, v: f'{x + (w - u if right else u):.4f} {y + (h - v if bottom else v):.4f}'
        turn = int(right == bottom)
        d = f'M{at(dx, h)}L{at(dx, dy + r)}A{r} {r} 0 0 {turn} {at(dx + r, dy)}L{at(w, dy)}'
        if line:
            i = r - line
            d += f'L{at(w, dy + line)}L{at(dx + r, dy + line)}A{i} {i} 0 0 {1 - turn} {at(dx + line, dy + r)}L{at(dx + line, h)}z'
        else:
            d += f'L{at(w, h)}z'
        return f'<path d="{d}" fill="{fill}" fill-opacity="{alpha}"/>'
    return draw


def both(*draws):
    return lambda x, y: ''.join(d(x, y) for d in draws if d)


# ---- Paper surfaces: the panel, popups and tooltips ----------------------------------

def sheet_of_paper(colour, strength, alpha=1):
    levels = strength * paper.sheet()
    out = io.BytesIO()
    paper.tile(levels, out)
    tile = Image.alpha_composite(Image.new('RGBA', (paper.N, paper.N), p.rgb(colour) + (round(alpha * 255),)),
                                 Image.open(out).convert('RGBA'))
    return tile if alpha < 1 else tile.convert('RGB')


def along(edge, a, b):
    """The part of an edge's shading from a to b, as stops."""
    def at(t):
        for (t0, c0), (t1, c1) in zip(edge, edge[1:]):
            if t <= t1:
                return p.mix(c0, c1, (t - t0) / (t1 - t0))
        return edge[-1][1]
    if a == b:
        return [(0, at(a), 1), (1, at(a), 1)]
    inside = [(t, c) for t, c in edge if min(a, b) < t < max(a, b)]
    return sorted([(0, at(a), 1), (1, at(b), 1)] + [((t - a) / (b - a), c, 1) for t, c in inside])


def shadow(s, casts, pad, inner, radius, tall=None):
    """shadow-*: down and to the left, away from the moon. casts: (dx, dy, sigma, alpha).
    pad: how far it reaches, as top right bottom left. inner: how much of the window's own
    length a corner takes in. tall: the height of the thing, where it is less than that."""
    top, right, bottom, left = pad
    bw, bh = 2 * inner + 4, tall or 2 * inner + 4
    w, h = left + bw + right, top + bh + bottom
    yy, xx = np.mgrid[0:h, 0:w] + .5

    def rounded(x0, y0, x1, y1, r):
        qx = np.abs(xx - (x0 + x1) / 2) - (x1 - x0) / 2 + r
        qy = np.abs(yy - (y0 + y1) / 2) - (y1 - y0) / 2 + r
        d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
        return np.clip(.5 - d, 0, 1)
    clear = np.ones((h, w))
    for dx, dy, sigma, alpha in casts:
        m = 3 * sigma
        a = np.pad(rounded(left + dx, top + dy, left + dx + bw, top + dy + bh, radius), m)
        fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.fftfreq(a.shape[1])[None, :]
        a = np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))).real[m:-m, m:-m]
        clear *= 1 - np.clip(a, 0, 1) * alpha
    dark = (1 - clear) * (1 - rounded(left + 1, top + 1, left + bw - 1, top + bh - 1, radius))
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = p.rgb(p.SHADE)
    out[..., 3] = (dark * 255).round()
    half = bh // 2 - 2 if tall else inner
    xs, ys = (0, left + inner, left + inner + 4, w), (0, top + half, h - bottom - half, h)
    for j in range(3):
        for i in range(3):
            piece = out[ys[j]:ys[j + 1], xs[i]:xs[i + 1]]
            ph, pw = piece.shape[:2]
            s.add('shadow-' + NAMES[j][i], pw, ph,
                  picture(png(Image.fromarray(piece)), pw, ph) if (i, j) != (1, 1) else None)
    s.margins(top, right, bottom, left, 'shadow-')


def surface(tile, edge, leans, shade=None, radius=CELL):
    """A frame of paper. leans: how far along the edge's shading the top left and the bottom
    right corners are; the top right is where it starts. shade: how much darker the foot is."""
    s = Sheet()
    tl, br = leans
    s.add('center', paper.N, paper.N, picture(png(tile), paper.N, paper.N))
    for name in ('hint-tile-center', 'hint-stretch-borders', 'hint-compose-over-border'):
        s.add(name, 1, 1)
    top_shade = bottom_shade = None
    if shade:
        up, down = shade
        top_shade = s.gradient([(0, *up), (1, up[0], 0)], 0, 0, 0, 1)
        bottom_shade = s.gradient([(0, down[0], 0), (1, *down)], 0, 0, 0, 1)
    at = {'topleft': tl, 'topright': 0, 'bottomright': br, 'bottomleft': 1}
    flat = {k: along(edge, t, t)[0][1] for k, t in at.items()}
    side = {'top': s.gradient(along(edge, tl, 0), 0, 0, 1, 0), 'bottom': s.gradient(along(edge, 1, br), 0, 0, 1, 0),
            'left': s.gradient(along(edge, tl, 1), 0, 0, 0, 1), 'right': s.gradient(along(edge, 0, br), 0, 0, 0, 1)}
    s.add('mask-center', 4, 4, box(4, 4, '#000'))
    for scale in (None, *SCALES):
        c, line = round(radius * (scale or 1)), max(1, round(scale or 1))
        for j, i in ((0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1), (2, 2)):
            name = NAMES[j][i]
            wash = top_shade if j == 0 else bottom_shade if j == 2 else None
            if i != 1 and j != 1:
                # Where a frame ends a quarter of a pixel into the next, KSvg makes its right and
                # bottom corners a pixel larger, but not the sides. So those corners have a second
                # size, with that pixel empty, or they would stick out.
                for dx in (0, 1) if scale and i == 2 else (0,):
                    for dy in (0, 1) if scale and j == 2 else (0,):
                        w, h = c + dx, c + dy
                        piece = lambda fill, line=None: corner(i == 2, j == 2, w, h, c, fill, line=line, dx=dx, dy=dy)
                        tag = f'{w}-{h}-' if scale else ''
                        s.add(tag + name, w, h, both(piece(wash) if wash else None, piece(flat[name], line)))
                        s.add(tag + 'mask-' + name, w, h, piece('#000'))
                continue
            for long in LONG if scale else (c,):
                w, h = (long, c) if i == 1 else (c, long)
                strip = box(w, line, side[name], dy=h - line if j == 2 else 0) if i == 1 else \
                    box(line, h, side[name], dx=w - line if i == 2 else 0)
                s.add((f'{w}-{h}-' if scale else '') + name, w, h, both(box(w, h, wash) if wash else None, strip))
            if not scale:
                s.add('mask-' + name, c, c, box(c, c, '#000'))
    return s


FAR = ((-2, 3, 4, .52), (-18, 32, 36, .48))     # the same as a window's
NEAR = ((-3, 5, 6, .5),)                         # small things; a wide one has a seam in it


PANEL_ALPHA = .93   # until a window comes near, when Plasma swaps in the solid one


def panel(alpha):
    radius = 16
    middle = p.mix(p.PANEL, p.PANEL2, .5)
    s = surface(sheet_of_paper(middle, paper.SOFT, alpha), p.PANEL_EDGE, (1, 0),
                ((p.HELD, .04), (p.SHADE, .16)), radius=radius)
    shadow(s, ((-6, 10, 15, .5),), (36, 40, 56, 52), 60, radius, tall=44)
    s.margins(6, 8, 6, 8)
    s.margins(8, 8, 8, 8, 'thick-')
    s.margins(0, 0, 0, 0, kind='inset')
    return s


def popup():
    s = surface(sheet_of_paper(p.DUSK, paper.MENU), p.EDGE, (.46, .54))
    shadow(s, FAR, (60, 72, 122, 108), 130, CELL)
    s.margins(4, 4, 4, 4)
    s.margins(0, 0, 0, 0, kind='inset')
    return s


def tooltip():
    s = surface(sheet_of_paper(p.RAISED, paper.MENU), p.EDGE, (.6, .4))
    shadow(s, NEAR, (13, 15, 23, 21), 12, CELL)
    s.margins(4, 4, 4, 4)
    s.margins(0, 0, 0, 0, kind='inset')
    return s


# ---- What is on them ------------------------------------------------------------------

def frame(s, prefix, fill, alpha, r, inset=(0, 0), mark=None):
    """A rounded box of one colour, inset from the frame by (x, y). mark: (side, deep, draw)
    is drawn over the middle of that side, which is then that deep."""
    dx, dy = inset
    c = max(dx, dy) + r
    wide, high = [c, 40, c], [c, 40, c]
    side, deep, draw = mark or (None, 0, None)
    cell = {'top': (1, 0), 'left': (0, 1), 'right': (2, 1), 'bottom': (1, 2)}.get(side)
    if cell:
        (wide if cell[1] == 1 else high)[cell[0] if cell[1] == 1 else cell[1]] = deep
    for j, h in enumerate(high):
        for i, w in enumerate(wide):
            if i != 1 and j != 1:
                d = corner(i == 2, j == 2, w, h, r, fill, alpha, dx=dx, dy=dy)
            else:
                x0, y0 = dx if i == 0 else 0, dy if j == 0 else 0
                d = box(w - (dx if i != 1 else 0), h - (dy if j != 1 else 0), fill, alpha, dx=x0, dy=y0)
            s.add(f'{prefix}-{NAMES[j][i]}', w, h, both(d if alpha else None, draw if (i, j) == cell else None))


def glow(w, h, cx, cy, bw, bh, blur, colour, alpha):
    """Light round a bar of bw by bh at cx, cy, as a picture four times as fine as its box."""
    k = 4
    soft = lambda v, mid, size: np.array([math.erf((u - mid + size / 2) / (blur * 2 ** .5))
                                          - math.erf((u - mid - size / 2) / (blur * 2 ** .5)) for u in v])
    a = soft((np.arange(h * k) + .5) / k, cy, bh)[:, None] * soft((np.arange(w * k) + .5) / k, cx, bw)[None, :]
    out = np.zeros((h * k, w * k, 4), np.uint8)
    out[..., :3] = p.rgb(colour)
    out[..., 3] = (a / a.max() * alpha * 255).round()
    return picture(png(Image.fromarray(out)), w, h)


def bar(side, deep, inset, long, colour, alpha=1, lit=None):
    """A bar three thick in the middle of a button's foot, or of the side by the screen's edge."""
    thick, off = 3, inset + 2
    near = deep - off - thick if side in ('bottom', 'right') else off
    if side == 'bottom':
        w, h, bw, bh, x, y = 40, deep, long, thick, 20 - long / 2, near
    else:
        w, h, bw, bh, x, y = deep, 40, thick, long, near, 20 - long / 2
    halo = glow(w, h, x + bw / 2, y + bh / 2, bw, bh, 3, lit, .45) if lit else None
    return side, deep, both(halo, box(bw, bh, colour, alpha, dx=x, dy=y, r=1.5))


def tasks():
    """The app in front has a lamp under its icon. The others that run have a dim mark."""
    s = Sheet()
    s.add('hint-stretch-borders', 1, 1)
    r, inset, deep = 9, (3, 3), 16
    states = {  # behind the icon: colour, how much of it, how much under the pointer; and the mark
        'normal': (p.HELD, 0, .12, (6, p.MARK)),
        'focus': (p.HELD, .22, .30, (18, p.LAMP, 1, p.GLOW)),
        'minimized': (p.HELD, 0, .12, (6, p.MARK, .45)),
        'attention': (p.WARN, .16, .24, (18, p.WARN)),
        'launcher': (p.HELD, 0, .12, None),
    }
    for side, where, off in (('bottom', '', inset[1]), ('left', 'west-', inset[0]), ('right', 'east-', inset[0])):
        for name, (fill, rest, hover, mark) in states.items():
            mark = mark and bar(side, deep, off, *mark)
            if name != 'launcher':
                frame(s, where + name, fill, rest, r, inset, mark)
            frame(s, f'{where}{name}-hover', fill, hover, r, inset, mark)
    frame(s, 'progress', p.MOON, .2, r, inset)
    # Two more pixels around the icons, keeping the extra four for the lamp.
    s.margins(6, 6, 10, 6, 'normal-')
    s.margins(6, 6, 6, 10, 'west-normal-')
    s.margins(6, 10, 6, 6, 'east-normal-')
    # One mark more beside the first: this app has several windows open.
    dot = lambda x0, y0: box(3, 3, p.MARK, dx=x0, dy=y0, r=1.5)
    for side in ('bottom', 'top'):
        s.add('group-expander-' + side, 32, 8, dot(27, 0) if side == 'bottom' else dot(27, 5))
    for side in ('left', 'right'):
        s.add('group-expander-' + side, 8, 32, dot(4 if side == 'left' else 1, 27))
    return s


def rows():
    """Selected rows, two ways: viewitem is Plasma's name for a tile or row of a view, listitem
    for a row of a plain list. A choice is a tint. Only a row held down is solid."""
    view, plain = Sheet(), Sheet()
    for s in (view, plain):
        s.add('hint-stretch-borders', 1, 1)
    frame(view, 'normal', p.LAMP, .09, 7)
    frame(view, 'hover', p.LAMP, .15, 7)
    frame(view, 'selected', p.LAMP, 1, 7)
    frame(view, 'selected+hover', p.LAMP, 1, 7)
    frame(plain, 'normal', p.LAMP, 0, 7)
    frame(plain, 'hover', p.HELD, .14, 7)
    frame(plain, 'pressed', p.LAMP, .15, 7)
    frame(plain, 'section', p.LAMP, 0, 7)
    for name in ('normal', 'pressed', 'section'):
        plain.margins(6, 6, 6, 6, name + '-')
    plain.add('separator', 40, 1, box(40, 1, p.LINE))
    return view, plain


def heading():
    """The head and foot of a popup: a little lighter, and a line towards the middle."""
    s = Sheet()
    s.add('hint-stretch-borders', 1, 1)
    c, tint, wide = CELL, .11, 32
    for part in ('header', 'footer'):
        head = part == 'header'
        for j in range(3):
            for i in range(3):
                w, h = wide if i == 1 else c, wide if j == 1 else c
                outer, inner = (j == 0, j == 2) if head else (j == 2, j == 0)
                if outer and i != 1:
                    d = corner(i == 2, j == 2, c, c, c - 1, p.LIFT, tint, dx=1, dy=1)
                else:
                    d = box(w - (i != 1), h - outer, p.LIFT, tint, dx=int(i == 0), dy=int(j == 0 and outer))
                line = box(w - (i != 1), 1, p.LINE, dx=int(i == 0), dy=h - 1 if head else 0) if inner else None
                s.add(f'{part}-{NAMES[j][i]}', w, h, both(d, line))
    s.margins(6, 6, 6, 6)
    return s


def grounds():
    """The lightest thing each kind of text can end up on, for build.py to check."""
    lightest = lambda tile: '#%02x%02x%02x' % max(tile.convert('RGB').getdata(), key=sum)
    bar = lightest(sheet_of_paper(p.mix(p.PANEL, p.PANEL2, .5), paper.SOFT))
    pop = lightest(sheet_of_paper(p.DUSK, paper.MENU))
    return {'panel, over something white': p.mix(bar, '#ffffff', 1 - PANEL_ALPHA),
            'app in front': p.mix(bar, p.HELD, .30), 'popup': pop, 'heading': p.mix(pop, p.LIFT, .11),
            'tooltip': lightest(sheet_of_paper(p.RAISED, paper.MENU)), 'chosen row': p.mix(pop, p.LAMP, .15)}


# ---- Out ------------------------------------------------------------------------------

def write(root, colours):
    """root: the style's own directory. colours: Moonlight's colour scheme, as text, so the
    style looks the same whatever scheme the applications have."""
    def put(name, data):
        path = os.path.join(root, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(data)
    pop, tip = popup(), tooltip()
    view, plain = rows()
    files = {'widgets/panel-background': panel(PANEL_ALPHA), 'solid/widgets/panel-background': panel(1),
             'dialogs/background': pop, 'solid/dialogs/background': pop,
             'widgets/tooltip': tip, 'solid/widgets/tooltip': tip,
             'widgets/tasks': tasks(), 'widgets/viewitem': view, 'widgets/listitem': plain,
             'widgets/plasmoidheading': heading()}
    for name, s in files.items():
        put(name + '.svgz', gzip.compress(s.svg().encode(), 6, mtime=0))
    put('colors', colours.encode())
    put('plasmarc', b'[Wallpaper]\ndefaultWallpaperTheme=MoonlightAthens\ndefaultFileSuffix=.png\n'
                    b'defaultWidth=3840\ndefaultHeight=2160\n\n[ContrastEffect]\nenabled=false\n\n'
                    b'[AdaptiveTransparency]\nenabled=true\n')
    put('metadata.json', (json.dumps({'KPlugin': {
        'Authors': [{'Name': 'Alex Argiropoulos'}], 'Id': 'moonlight', 'License': 'GPL-2.0-or-later', 'Name': 'Moonlight',
        'Description': 'Night, dark paper and one lamp'}, 'X-Plasma-API': '5.0'}, indent=4) + '\n').encode())
