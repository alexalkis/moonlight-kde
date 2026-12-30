# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Moonlight's cursor theme: lamplight amber, lit from the upper right, in a crisp
DEEP indigo casing so it reads on dark surfaces, solid amber selections and white pages.

Produces both Plasma 6 scalable cursors (cursors_scalable/) and multi-size Xcursor
binaries (cursors/) for XWayland, GTK and legacy applications, plus Breeze-compatible
symlinks."""
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
import shutil
import struct
import subprocess
import tempfile
import numpy as np
from PIL import Image
import palette as p

THEME = 'moonlight_cursors'

# Nominal sizes (24 -> 32 px canvas, matching Breeze). Covers 1x..3x scales and larger sizes.
SIZES = (24, 30, 36, 42, 48, 60, 72)
ANIM_FRAMES = 24
ANIM_DELAY_MS = 35

# Colours derived from palette.py
AMBER_HI = '#ffdfa8'
AMBER_TOP = p.LAMP1
AMBER_BOT = p.LAMP2
AMBER_DEEP = '#df8d3a'
AMBER_RIM = p.LAMP_EDGE[0][1]
CASING = p.DEEP
CREASE = p.WICK
SHADOW = p.SHADE

# Uses <feGaussianBlur> (not <feDropShadow>) so Qt6 QSvgRenderer and rsvg-convert render identically.
DEFS = f'''<defs>
  <linearGradient id="amber" x1="0.85" y1="0.05" x2="0.15" y2="0.95">
    <stop offset="0%" stop-color="{AMBER_HI}"/>
    <stop offset="45%" stop-color="{AMBER_TOP}"/>
    <stop offset="85%" stop-color="{AMBER_BOT}"/>
    <stop offset="100%" stop-color="{AMBER_DEEP}"/>
  </linearGradient>
  <linearGradient id="badgeRim" x1="0.85" y1="0.1" x2="0.15" y2="0.9">
    <stop offset="0%" stop-color="{p.MOON}"/>
    <stop offset="45%" stop-color="#5b679f"/>
    <stop offset="100%" stop-color="{p.LINE}"/>
  </linearGradient>
  <filter id="sh" x="-30%" y="-30%" width="160%" height="160%" color-interpolation-filters="sRGB">
    <feGaussianBlur stdDeviation="0.8"/>
  </filter>
</defs>'''


def wrap(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n{DEFS}\n{body}\n</svg>\n'


def shape(d, rim='', stroke_w=2.7, extra='', shadow=True):
    sh = ''
    if shadow:
        sh = (f'<path d="{d}" transform="translate(-0.65 1.25)" fill="{SHADOW}" stroke="{SHADOW}" '
              f'stroke-width="{stroke_w}" stroke-linejoin="round" stroke-linecap="round" '
              f'opacity="0.46" filter="url(#sh)"/>')
    rim_el = ''
    if rim:
        rim_el = (f'<path d="{rim}" fill="none" stroke="{AMBER_RIM}" stroke-width="0.95" '
                  f'stroke-linecap="round" opacity="0.92"/>')
    return (f'<g>{sh}'
            f'<path d="{d}" fill="{CASING}" stroke="{CASING}" stroke-width="{stroke_w}" '
            f'stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="{d}" fill="url(#amber)"/>'
            f'{rim_el}{extra}</g>')


def badge(cx, cy, r, inner, rim_colour='url(#badgeRim)'):
    return (f'<g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r + 0.9}" transform="translate(-0.6 1.15)" '
            f'fill="{SHADOW}" opacity="0.46" filter="url(#sh)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r + 0.9}" fill="{CASING}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{p.NIGHT}" stroke="{rim_colour}" stroke-width="1.05"/>'
            f'{inner}</g>')


def wait_ring(cx, cy, r, angle_deg):
    rad = math.radians(angle_deg)
    arc_r = r * 0.62
    a0, a1 = rad - math.radians(135), rad
    x0, y0 = cx + arc_r * math.cos(a0), cy + arc_r * math.sin(a0)
    x1, y1 = cx + arc_r * math.cos(a1), cy + arc_r * math.sin(a1)
    b0, b1 = rad + math.radians(55), rad + math.radians(125)
    bx0, by0 = cx + arc_r * math.cos(b0), cy + arc_r * math.sin(b0)
    bx1, by1 = cx + arc_r * math.cos(b1), cy + arc_r * math.sin(b1)
    track_w = max(1.2, r * 0.18)
    arc_w = max(1.6, r * 0.24)
    inner = (
        f'<circle cx="{cx}" cy="{cy}" r="{arc_r:.2f}" fill="none" stroke="{p.LINE}" '
        f'stroke-width="{track_w:.2f}" opacity="0.65"/>'
        f'<path d="M {bx0:.2f} {by0:.2f} A {arc_r:.2f} {arc_r:.2f} 0 0 1 {bx1:.2f} {by1:.2f}" '
        f'fill="none" stroke="{p.MOON}" stroke-width="{track_w:.2f}" stroke-linecap="round" opacity="0.45"/>'
        f'<path d="M {x0:.2f} {y0:.2f} A {arc_r:.2f} {arc_r:.2f} 0 0 1 {x1:.2f} {y1:.2f}" '
        f'fill="none" stroke="{p.LAMP}" stroke-width="{arc_w:.2f}" stroke-linecap="round"/>'
        f'<circle cx="{x1:.2f}" cy="{y1:.2f}" r="{max(1.1, r * 0.17):.2f}" fill="{AMBER_RIM}"/>'
    )
    return badge(cx, cy, r, inner)


# Core geometries on 32x32 canvas
ARROW = (
    'M 4.1 3.7 L 15.7 14.5 Q 16.2 15.0 15.5 15.3 L 10.6 15.9 L 13.1 21.8 '
    'Q 13.4 22.5 12.7 22.8 L 11.4 23.4 Q 10.7 23.7 10.4 23.0 L 7.8 17.0 '
    'L 4.6 19.8 Q 4.0 20.3 4.0 19.5 L 4.0 4.0 Q 4.0 3.5 4.1 3.7 Z'
)
ARROW_RIM = 'M 4.9 5.0 L 14.4 13.9'

HAND_POINTER = (
    'M 9.7 13.8 L 9.7 5.5 C 9.7 4.0 12.7 4.0 12.7 5.5 L 12.7 11.7 '
    'C 13.0 10.6 15.5 10.6 15.6 12.0 C 16.0 11.1 18.4 11.2 18.5 12.7 '
    'C 19.0 12.0 21.1 12.3 21.1 13.9 L 21.1 18.2 C 21.1 21.3 19.2 23.8 16.6 24.4 '
    'L 10.8 24.4 C 9.3 24.4 8.3 23.3 7.6 21.8 L 5.0 16.6 '
    'C 4.4 15.4 5.5 14.0 6.8 14.4 C 7.9 14.7 8.9 15.6 9.7 16.4 Z'
)
HAND_POINTER_CREASES = (
    f'<path d="M 12.7 11.9 L 12.7 15.0 M 15.6 12.3 L 15.6 15.3 M 18.5 13.0 L 18.5 15.6" '
    f'fill="none" stroke="{CREASE}" stroke-width="1.05" stroke-linecap="round" opacity="0.62"/>'
)
HAND_POINTER_RIM = 'M 11.4 4.8 C 12.1 5.0 12.2 5.7 12.2 6.8 L 12.2 10.8'

HAND_GRAB = (
    'M 8.6 16.2 L 8.6 9.3 C 8.6 7.9 11.2 7.9 11.2 9.3 L 11.2 13.5 '
    'L 11.2 7.5 C 11.2 6.1 14.0 6.1 14.0 7.5 L 14.0 13.4 '
    'L 14.0 8.2 C 14.0 6.8 16.8 6.8 16.8 8.2 L 16.8 13.7 '
    'L 16.8 10.3 C 16.8 8.9 19.4 8.9 19.4 10.3 L 19.4 18.3 '
    'C 19.4 21.7 17.5 24.1 14.8 24.6 L 9.8 24.6 '
    'C 8.4 24.6 7.4 23.5 6.7 21.9 L 4.7 17.2 '
    'C 4.2 16.0 5.3 14.8 6.5 15.2 C 7.4 15.5 8.1 16.2 8.6 16.9 Z'
)
HAND_GRAB_CREASES = (
    f'<path d="M 11.2 12.2 L 11.2 15.2 M 14.0 12.2 L 14.0 15.2 M 16.8 12.6 L 16.8 15.4" '
    f'fill="none" stroke="{CREASE}" stroke-width="1.0" stroke-linecap="round" opacity="0.6"/>'
)

HAND_GRABBING = (
    'M 9.1 14.9 C 9.1 12.7 11.8 12.5 12.0 14.0 C 12.2 12.1 15.0 12.0 15.2 13.8 '
    'C 15.5 12.3 18.1 12.4 18.2 14.2 C 18.6 13.2 20.9 13.6 20.9 15.4 '
    'L 20.9 18.7 C 20.9 21.9 19.0 24.0 16.4 24.5 L 10.5 24.5 '
    'C 8.8 24.5 7.4 23.1 6.7 21.2 L 5.8 18.2 '
    'C 5.4 16.7 6.5 15.5 7.8 15.8 C 8.4 16.0 8.8 16.4 9.1 16.9 Z'
)
HAND_GRABBING_CREASES = (
    f'<path d="M 12.0 14.0 L 12.0 17.1 M 15.2 13.8 L 15.2 17.1 M 18.2 14.2 L 18.2 17.2" '
    f'fill="none" stroke="{CREASE}" stroke-width="1.05" stroke-linecap="round" opacity="0.65"/>'
)


def rot_path(pts, angle_deg, cx=16, cy=16):
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    rot = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]
    return 'M ' + ' L '.join(f'{x:.2f} {y:.2f}' for x, y in rot) + ' Z'


def double_arrow(angle_deg, length=11.0, head=4.2, wing=3.9, shaft=1.25):
    return rot_path([
        (-length, 0), (-length + head, -wing), (-length + head, -shaft),
        (length - head, -shaft), (length - head, -wing), (length, 0),
        (length - head, wing), (length - head, shaft),
        (-length + head, shaft), (-length + head, wing),
    ], angle_deg)


def single_arrow(angle_deg, length=10.5, head=4.8, wing=4.2, shaft=1.35):
    # Points from centre toward angle_deg, tip at length from centre.
    return rot_path([
        (-4.5, -shaft), (length - head, -shaft), (length - head, -wing),
        (length, 0), (length - head, wing), (length - head, shaft), (-4.5, shaft),
    ], angle_deg)


def side_resize(angle_deg):
    # Arrow pointing to a crisp edge bar (for top/bottom/left/right_side).
    arrow = rot_path([
        (-8.0, -1.3), (1.8, -1.3), (1.8, -4.1), (7.2, 0), (1.8, 4.1), (1.8, 1.3), (-8.0, 1.3),
    ], angle_deg)
    bar = rot_path([
        (9.2, -6.8), (11.2, -6.8), (11.2, 6.8), (9.2, 6.8),
    ], angle_deg)
    return arrow + ' ' + bar


def corner_resize(angle_deg):
    # Diagonal arrow pointing into a square-aligned L-shaped corner bracket.
    arrow = rot_path([
        (-7.5, -1.3), (0.8, -1.3), (0.8, -4.0), (6.0, 0), (0.8, 4.0), (0.8, 1.3), (-7.5, 1.3),
    ], angle_deg)
    a = angle_deg % 360
    # Quadrant sign for corner: (-1,-1)=TL (225°), (1,-1)=TR (315°), (1,1)=BR (45°), (-1,1)=BL (135°)
    sx = -1 if 90 < a < 270 else 1
    sy = -1 if a > 180 else 1
    cx, cy = 16 + sx * 10.8, 16 + sy * 10.8
    t, arm = 2.0, 9.2
    bracket = (
        f'M {cx:.2f} {cy:.2f} L {cx - sx * arm:.2f} {cy:.2f} L {cx - sx * arm:.2f} {cy - sy * t:.2f} '
        f'L {cx - sx * t:.2f} {cy - sy * t:.2f} L {cx - sx * t:.2f} {cy - sy * arm:.2f} '
        f'L {cx:.2f} {cy - sy * arm:.2f} Z'
    )
    return arrow + ' ' + bracket


def zoom_svg(plus):
    glass = (
        f'<g>'
        f'<path d="M 18.8 18.8 L 25.0 25.0" transform="translate(-0.65 1.25)" stroke="{SHADOW}" '
        f'stroke-width="5.2" stroke-linecap="round" opacity="0.46" filter="url(#sh)"/>'
        f'<circle cx="13.8" cy="13.8" r="8.8" transform="translate(-0.65 1.25)" '
        f'fill="{SHADOW}" opacity="0.46" filter="url(#sh)"/>'
        f'<path d="M 18.8 18.8 L 25.0 25.0" stroke="{CASING}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<circle cx="13.8" cy="13.8" r="7.5" fill="{CASING}" stroke="{CASING}" stroke-width="2.6"/>'
        f'<path d="M 18.8 18.8 L 25.0 25.0" stroke="url(#amber)" stroke-width="2.8" stroke-linecap="round"/>'
        f'<circle cx="13.8" cy="13.8" r="7.2" fill="url(#amber)"/>'
        f'<circle cx="13.8" cy="13.8" r="5.1" fill="{p.NIGHT}"/>'
        f'<path d="M 15.2 9.2 A 4.8 4.8 0 0 1 18.3 12.2" fill="none" stroke="{p.MOON}" '
        f'stroke-width="0.9" stroke-linecap="round" opacity="0.55"/>'
        f'<path d="M 11.2 13.8 H 16.4{" M 13.8 11.2 V 16.4" if plus else ""}" '
        f'stroke="{p.LAMP1}" stroke-width="1.8" stroke-linecap="round"/>'
        f'</g>'
    )
    return wrap(glass)


def all_cursors():
    """Return dict[name -> (hotspot_x, hotspot_y, list_of_svg_strings)].
    Matches all 47 canonical cursor names in KDE Breeze."""
    out = {}

    def static(name, hx, hy, svg_str):
        out[name] = (hx, hy, [svg_str])

    # Primary pointers
    static('default', 4, 4, wrap(shape(ARROW, ARROW_RIM)))
    static('right_ptr', 28, 4, wrap(f'<g transform="translate(32 0) scale(-1 1)">{shape(ARROW, ARROW_RIM)}</g>'))
    # Centered upward pointer
    center_d = (
        'M 16.0 3.7 L 23.0 16.8 Q 23.3 17.5 22.6 17.5 L 17.6 16.9 L 17.6 23.4 '
        'Q 17.6 24.1 16.9 24.1 L 15.1 24.1 Q 14.4 24.1 14.4 23.4 L 14.4 16.9 '
        'L 9.4 17.5 Q 8.7 17.5 9.0 16.8 Z'
    )
    static('center_ptr', 16, 4, wrap(shape(center_d, 'M 16.6 5.2 L 21.8 15.5')))
    # Wayland fallback pointer (clean default arrow)
    static('wayland-cursor', 4, 4, wrap(shape(ARROW, ARROW_RIM)))

    # Hands (shifted slightly right on pointer so index tip aligns cleanly at x=11, y=4)
    static('pointer', 11, 4, wrap(shape(HAND_POINTER, HAND_POINTER_RIM, extra=HAND_POINTER_CREASES)))
    static('openhand', 14, 15, wrap(shape(HAND_GRAB, 'M 12.9 6.9 L 13.4 10.6', extra=HAND_GRAB_CREASES)))
    static('dnd-move', 15, 16, wrap(shape(HAND_GRABBING, 'M 13.5 12.9 L 17.4 13.3', extra=HAND_GRABBING_CREASES)))

    # Text I-beams
    ibeam = (
        'M 12.2 6.8 Q 14.4 6.8 15.1 7.6 L 15.1 24.4 Q 14.4 25.2 12.2 25.2 '
        'L 12.2 26.8 Q 14.8 26.8 16.0 25.8 Q 17.2 26.8 19.8 26.8 '
        'L 19.8 25.2 Q 17.6 25.2 16.9 24.4 L 16.9 7.6 Q 17.6 6.8 19.8 6.8 '
        'L 19.8 5.2 Q 17.2 5.2 16.0 6.2 Q 14.8 5.2 12.2 5.2 Z'
    )
    static('text', 16, 16, wrap(shape(ibeam, 'M 16.4 8.0 L 16.4 24.0', stroke_w=2.4)))
    static('vertical-text', 16, 16, wrap(f'<g transform="rotate(90 16 16)">{shape(ibeam, "M 16.4 8.0 L 16.4 24.0", stroke_w=2.4)}</g>'))

    # Animated lunar-orbit wait & progress (24 smooth frames)
    angles = [-90 + 360 * i / ANIM_FRAMES for i in range(ANIM_FRAMES)]
    out['wait'] = (16, 16, [wrap(wait_ring(16, 16, 9.2, a)) for a in angles])
    out['progress'] = (4, 4, [wrap(shape(ARROW, ARROW_RIM) + wait_ring(22.6, 22.6, 5.7, a)) for a in angles])

    # Semantic badge pointers
    static('copy', 4, 4, wrap(
        shape(ARROW, ARROW_RIM) +
        badge(22.6, 22.6, 5.3,
              f'<path d="M 22.6 19.6 V 25.6 M 19.6 22.6 H 25.6" stroke="{p.GOOD}" stroke-width="1.9" stroke-linecap="round"/>')))

    static('alias', 4, 4, wrap(
        shape(ARROW, ARROW_RIM) +
        badge(22.6, 22.6, 5.3,
              f'<path d="M 20.1 24.9 Q 20.1 21.2 24.0 21.2 M 22.2 19.4 L 24.6 21.2 L 22.2 23.1" '
              f'fill="none" stroke="{p.MOON}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>')))

    static('context-menu', 4, 4, wrap(
        shape(ARROW, ARROW_RIM) +
        badge(22.6, 22.6, 5.3,
              f'<path d="M 19.8 20.4 H 25.4" stroke="{p.LAMP}" stroke-width="1.65" stroke-linecap="round"/>'
              f'<path d="M 19.8 22.7 H 25.4 M 19.8 25.0 H 24.0" stroke="{p.INK}" stroke-width="1.5" stroke-linecap="round"/>')))

    static('help', 4, 4, wrap(
        shape(ARROW, ARROW_RIM) +
        badge(22.6, 22.6, 5.3,
              f'<path d="M 20.9 20.8 C 20.9 19.5 21.7 19.0 22.7 19.0 C 23.8 19.0 24.5 19.6 24.5 20.5 '
              f'C 24.5 21.4 23.7 21.8 23.0 22.3 C 22.7 22.5 22.6 22.8 22.6 23.4" '
              f'fill="none" stroke="{p.INK}" stroke-width="1.65" stroke-linecap="round"/>'
              f'<circle cx="22.6" cy="25.5" r="0.95" fill="{p.LAMP}"/>')))

    bad_badge = badge(
        22.6, 22.6, 5.3,
        f'<circle cx="22.6" cy="22.6" r="3.0" fill="none" stroke="{p.BAD}" stroke-width="1.6"/>'
        f'<path d="M 20.4 20.4 L 24.8 24.8" stroke="{p.BAD}" stroke-width="1.6" stroke-linecap="round"/>',
        rim_colour=p.BAD,
    )
    static('no-drop', 4, 4, wrap(shape(ARROW, ARROW_RIM) + bad_badge))
    static('dnd-no-drop', 15, 16, wrap(
        shape(HAND_GRABBING, 'M 13.5 12.9 L 17.4 13.3', extra=HAND_GRABBING_CREASES) + bad_badge))

    forb = (
        f'<g>'
        f'<circle cx="16" cy="16" r="8.6" transform="translate(-0.65 1.25)" fill="{SHADOW}" opacity="0.46" filter="url(#sh)"/>'
        f'<circle cx="16" cy="16" r="8.6" fill="{CASING}"/>'
        f'<circle cx="16" cy="16" r="7.4" fill="{p.NIGHT}" stroke="{p.BAD}" stroke-width="2.1"/>'
        f'<path d="M 11.1 11.1 L 20.9 20.9" stroke="{p.BAD}" stroke-width="2.1" stroke-linecap="round"/>'
        f'</g>'
    )
    static('not-allowed', 16, 16, wrap(forb))

    # Resize double arrows
    static('size_hor', 16, 16, wrap(shape(double_arrow(0), 'M 10.5 15.3 H 21.5', stroke_w=2.4)))
    static('size_ver', 16, 16, wrap(shape(double_arrow(90), 'M 16.7 10.5 V 21.5', stroke_w=2.4)))
    static('size_fdiag', 16, 16, wrap(shape(double_arrow(45, length=10.5), 'M 12.2 11.4 L 20.6 19.8', stroke_w=2.4)))
    static('size_bdiag', 16, 16, wrap(shape(double_arrow(-45, length=10.5), 'M 12.2 19.8 L 20.6 11.4', stroke_w=2.4)))

    # Edge and corner resizes
    static('top_side', 16, 5, wrap(shape(side_resize(-90), stroke_w=2.3)))
    static('bottom_side', 16, 27, wrap(shape(side_resize(90), stroke_w=2.3)))
    static('left_side', 5, 16, wrap(shape(side_resize(180), stroke_w=2.3)))
    static('right_side', 27, 16, wrap(shape(side_resize(0), stroke_w=2.3)))
    static('top_left_corner', 5, 5, wrap(shape(corner_resize(225), stroke_w=2.3)))
    static('top_right_corner', 27, 5, wrap(shape(corner_resize(315), stroke_w=2.3)))
    static('bottom_right_corner', 27, 27, wrap(shape(corner_resize(45), stroke_w=2.3)))
    static('bottom_left_corner', 5, 27, wrap(shape(corner_resize(135), stroke_w=2.3)))

    # Directional arrows
    static('up-arrow', 16, 5, wrap(shape(single_arrow(-90), stroke_w=2.4)))
    static('down-arrow', 16, 27, wrap(shape(single_arrow(90), stroke_w=2.4)))
    static('left-arrow', 5, 16, wrap(shape(single_arrow(180), stroke_w=2.4)))
    static('right-arrow', 27, 16, wrap(shape(single_arrow(0), stroke_w=2.4)))

    # 4-way move (fleur) and all-scroll (with centre dot)
    move_d = (
        'M 16 5.2 L 19.5 9.2 H 17.3 V 14.7 H 22.8 V 12.5 L 26.8 16 L 22.8 19.5 V 17.3 '
        'H 17.3 V 22.8 H 19.5 L 16 26.8 L 12.5 22.8 H 14.7 V 17.3 H 9.2 V 19.5 '
        'L 5.2 16 L 9.2 12.5 V 14.7 H 14.7 V 9.2 H 12.5 Z'
    )
    static('fleur', 16, 16, wrap(shape(move_d, stroke_w=2.4)))
    static('all-scroll', 16, 16, wrap(
        shape(move_d, stroke_w=2.4) +
        f'<circle cx="16" cy="16" r="2.2" fill="{p.NIGHT}" stroke="{CASING}" stroke-width="0.9"/>'
        f'<circle cx="16" cy="16" r="1.0" fill="{AMBER_RIM}"/>'))

    # Splitters
    col_d = (
        'M 15.1 7.2 H 16.9 V 24.8 H 15.1 Z '
        'M 5.4 16 L 10.4 12.2 V 14.7 H 12.6 V 17.3 H 10.4 V 19.8 Z '
        'M 26.6 16 L 21.6 12.2 V 14.7 H 19.4 V 17.3 H 21.6 V 19.8 Z'
    )
    static('col-resize', 16, 16, wrap(shape(col_d, stroke_w=2.3)))
    static('row-resize', 16, 16, wrap(f'<g transform="rotate(90 16 16)">{shape(col_d, stroke_w=2.3)}</g>'))

    # Precision, spreadsheet, zoom
    cross_d = (
        'M 15.1 5.5 H 16.9 V 12.8 H 15.1 Z M 15.1 19.2 H 16.9 V 26.5 H 15.1 Z '
        'M 5.5 15.1 H 12.8 V 16.9 H 5.5 Z M 19.2 15.1 H 26.5 V 16.9 H 19.2 Z'
    )
    static('crosshair', 16, 16, wrap(
        shape(cross_d, stroke_w=2.3) +
        f'<circle cx="16" cy="16" r="1.05" fill="{AMBER_RIM}" stroke="{CASING}" stroke-width="0.8"/>'))

    cell_d = 'M 13.7 7.5 H 18.3 V 13.7 H 24.5 V 18.3 H 18.3 V 24.5 H 13.7 V 18.3 H 7.5 V 13.7 H 13.7 Z'
    static('cell', 16, 16, wrap(shape(cell_d, 'M 14.6 8.3 H 17.4', stroke_w=2.4)))
    static('zoom-in', 14, 14, zoom_svg(True))
    static('zoom-out', 14, 14, zoom_svg(False))

    # Drawing, dropper, X11 legacy tools
    pencil_d = (
        'M 4.0 28.0 L 6.3 20.6 L 21.6 5.3 Q 23.0 3.9 24.4 5.3 L 26.7 7.6 '
        'Q 28.1 9.0 26.7 10.4 L 11.4 25.7 Z'
    )
    pencil_extra = (
        f'<path d="M 6.3 20.6 L 11.4 25.7 M 19.4 7.5 L 24.5 12.6" '
        f'stroke="{CREASE}" stroke-width="1.2" stroke-linecap="round" opacity="0.7"/>'
        f'<path d="M 4.0 28.0 L 5.6 23.0 L 9.0 26.4 Z" fill="{CASING}"/>'
    )
    static('pencil', 4, 28, wrap(shape(pencil_d, 'M 9.0 19.4 L 21.8 6.6', stroke_w=2.4, extra=pencil_extra)))
    static('draft', 4, 28, wrap(shape(pencil_d, 'M 9.0 19.4 L 21.8 6.6', stroke_w=2.4, extra=pencil_extra)))

    dropper_d = (
        'M 4.0 28.0 L 6.2 22.8 L 16.5 12.5 L 15.0 11.0 Q 14.3 10.3 15.0 9.6 '
        'L 16.0 8.6 Q 16.7 7.9 17.4 8.6 L 18.6 9.8 L 22.2 6.2 '
        'C 23.8 4.6 27.4 8.2 25.8 9.8 L 22.2 13.4 L 23.4 14.6 '
        'Q 24.1 15.3 23.4 16.0 L 22.4 17.0 Q 21.7 17.7 21.0 17.0 L 19.5 15.5 '
        'L 9.2 25.8 Z'
    )
    dropper_extra = f'<path d="M 8.2 22.8 L 16.8 14.2" stroke="{p.NIGHT}" stroke-width="2.1" stroke-linecap="round"/>'
    static('color-picker', 4, 28, wrap(shape(dropper_d, 'M 17.2 14.2 L 24.5 7.2', stroke_w=2.3, extra=dropper_extra)))

    xcur_d = (
        'M 7.5 9.8 L 9.8 7.5 L 16 13.7 L 22.2 7.5 L 24.5 9.8 L 18.3 16 '
        'L 24.5 22.2 L 22.2 24.5 L 16 18.3 L 9.8 24.5 L 7.5 22.2 L 13.7 16 Z'
    )
    static('x-cursor', 16, 16, wrap(shape(xcur_d, stroke_w=2.4)))

    # Pirate / kill-window (minimal skull-and-danger emblem in Moonlight BAD + amber)
    pirate_inner = (
        f'<circle cx="16" cy="14.5" r="4.6" fill="url(#amber)"/>'
        f'<rect x="13.4" y="17.8" width="5.2" height="2.8" rx="1" fill="url(#amber)"/>'
        f'<circle cx="14.3" cy="14.5" r="1.15" fill="{CASING}"/>'
        f'<circle cx="17.7" cy="14.5" r="1.15" fill="{CASING}"/>'
        f'<path d="M 15.0 19.2 V 20.6 M 17.0 19.2 V 20.6" stroke="{CASING}" stroke-width="0.9"/>'
    )
    static('pirate', 16, 16, wrap(badge(16, 16, 8.6, pirate_inner, rim_colour=p.BAD)))

    return out


# Complete KDE / X11 / Wayland / GTK / legacy MD5 alias map (matches Breeze).
ALIASES = {
    'alias': ('3085a0e285430894940527032f8b26df', '640fb0e74195791501fd1ed57b41487f',
              'a2a266d0498c3104214a47bd64ab0fc8', 'link'),
    'cell': ('plus',),
    'col-resize': ('split_h',),
    'copy': ('1081e37283d90000800003c07f3ef6bf', '6407b0e94181790501fd1e167b474872',
             'b66166c04f8c3109214a4fbd64a50fc8', 'dnd-copy'),
    'crosshair': ('cross', 'tcross'),
    'default': ('arrow', 'left_ptr', 'top_left_arrow'),
    'dnd-move': ('4498f0e0c1937ffe01fd06f973665830', '9081237383d90e509aa00f00170e968f',
                 'closedhand', 'dnd-none', 'fcf21c00b30f7e3f83fe0dfd12e71cff', 'grabbing', 'move'),
    'fleur': ('size_all',),
    'help': ('5c6cd98b3f3ebcb1f9c7f1c204630408', 'd9ce0ab605698f320427677b458ad60b',
             'left_ptr_help', 'question_arrow', 'whats_this'),
    'no-drop': ('forbidden',),
    'not-allowed': ('03b6e0fcb3499374a867c041f52298f0', 'circle', 'crossed_circle'),
    'openhand': ('grab',),
    'pointer': ('9d800788f1b08800ae810202380a0822', 'e29285e634086352946a0e7090d73106',
                'hand1', 'hand2', 'pointing_hand'),
    'progress': ('00000000000000020006000e7e9ffc3f', '08e8e1c95fe2fc01f976f1e063a24ccd',
                 '3ecb610c1bf2410f44200f48c40d3599', 'half-busy', 'left_ptr_watch'),
    'row-resize': ('split_v',),
    'size_bdiag': ('ne-resize', 'nesw-resize', 'size-bdiag', 'sw-resize'),
    'size_fdiag': ('nw-resize', 'nwse-resize', 'se-resize', 'size-fdiag'),
    'size_hor': ('e-resize', 'ew-resize', 'h_double_arrow', 'sb_h_double_arrow', 'size-hor', 'w-resize'),
    'size_ver': ('00008160000006810000408080010102', 'n-resize', 'ns-resize', 's-resize',
                 'sb_v_double_arrow', 'size-ver', 'v_double_arrow'),
    'text': ('ibeam', 'xterm'),
    'wait': ('watch',),
}


def write_xcursor(path, images):
    """Write an Xcursor binary from a list of (nominal_size, rgba_image, xhot, yhot, delay_ms)."""
    IMAGE_TYPE = 0xfffd0002
    header_size = 16
    ntoc = len(images)
    pos = header_size + ntoc * 12
    toc = bytearray()
    chunks = bytearray()

    for nominal, rgba, xhot, yhot, delay in images:
        w, h = rgba.size
        # Xcursor pixels are premultiplied ARGB32 in little-endian uint32 (BGRA bytes on LE).
        arr = np.asarray(rgba, dtype=np.uint16)
        a = arr[..., 3:4]
        rgb_pm = (arr[..., :3] * a + 127) // 255
        bgra = np.empty((h, w, 4), dtype=np.uint8)
        bgra[..., 0] = rgb_pm[..., 2]
        bgra[..., 1] = rgb_pm[..., 1]
        bgra[..., 2] = rgb_pm[..., 0]
        bgra[..., 3] = arr[..., 3]

        toc += struct.pack('<III', IMAGE_TYPE, nominal, pos)
        chunk = struct.pack('<IIIIIIIII', 36, IMAGE_TYPE, nominal, 1, w, h, xhot, yhot, delay) + bgra.tobytes()
        chunks += chunk
        pos += len(chunk)

    header = struct.pack('<4sIII', b'Xcur', header_size, 0x00010000, ntoc)
    with open(path, 'wb') as f:
        f.write(header)
        f.write(toc)
        f.write(chunks)


def rasterize(svg_path, px, out_png):
    subprocess.run(['rsvg-convert', '-w', str(px), '-h', str(px), svg_path, '-o', out_png], check=True)
    return Image.open(out_png).convert('RGBA')


def generate(dest):
    """Build the entire cursor theme (scalable SVGs + Xcursor binaries + symlinks) into `dest`."""
    if not shutil.which('rsvg-convert'):
        raise SystemExit('no rsvg-convert: it is in the package librsvg2-bin')

    shutil.rmtree(dest, ignore_errors=True)
    scalable_dir = os.path.join(dest, 'cursors_scalable')
    xcur_dir = os.path.join(dest, 'cursors')
    os.makedirs(scalable_dir)
    os.makedirs(xcur_dir)

    with open(os.path.join(dest, 'index.theme'), 'w', encoding='utf-8') as f:
        f.write('''[Icon Theme]
Name=Moonlight
Comment=Lamplight amber cursors for Moonlight
Inherits=breeze_cursors
''')

    cursors = all_cursors()
    jobs = []  # (cursor_name, frame_idx, svg_path, nominal, px, hx, hy, delay)

    for name, (hx, hy, frames) in cursors.items():
        cdir = os.path.join(scalable_dir, name)
        os.makedirs(cdir)
        meta = []
        animated = len(frames) > 1
        for i, svg_text in enumerate(frames):
            fname = f'{name}-{i + 1:02d}.svg' if animated else f'{name}.svg'
            svg_path = os.path.join(cdir, fname)
            with open(svg_path, 'w', encoding='utf-8') as f:
                f.write(svg_text)
            entry = {'filename': fname, 'hotspot_x': hx, 'hotspot_y': hy, 'nominal_size': 24}
            if animated:
                entry['delay'] = ANIM_DELAY_MS
            meta.append(entry)
            for nom in SIZES:
                px = nom * 4 // 3
                jobs.append((name, i, svg_path, nom, px, round(hx * px / 32), round(hy * px / 32),
                             ANIM_DELAY_MS if animated else 50))
        with open(os.path.join(cdir, 'metadata.json'), 'w', encoding='utf-8') as f:
            json.dump(meta, f, indent=4)
            f.write('\n')

    # Render all SVG frames across all sizes in parallel, then pack Xcursor binaries.
    with tempfile.TemporaryDirectory(prefix='moonlight-cursors-') as tmp:
        def run_job(idx_job):
            idx, job = idx_job
            name, frame_i, svg_path, nom, px, xhot, yhot, delay = job
            img = rasterize(svg_path, px, os.path.join(tmp, f'{idx}.png'))
            return name, nom, frame_i, img, xhot, yhot, delay

        by_cursor = {name: [] for name in cursors}
        with ThreadPoolExecutor() as pool:
            for name, nom, frame_i, img, xhot, yhot, delay in pool.map(run_job, enumerate(jobs)):
                by_cursor[name].append((nom, frame_i, img, xhot, yhot, delay))

        for name, items in by_cursor.items():
            # Group by nominal size, preserving frame order within each size.
            items.sort(key=lambda t: (t[0], t[1]))
            write_xcursor(os.path.join(xcur_dir, name),
                          [(nom, img, xhot, yhot, delay) for nom, _, img, xhot, yhot, delay in items])

    # Create symlinks in both cursors_scalable/ and cursors/.
    for target, names in ALIASES.items():
        for alias in names:
            for folder in (scalable_dir, xcur_dir):
                os.symlink(target, os.path.join(folder, alias))
