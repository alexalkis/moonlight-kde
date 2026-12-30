# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Moonlight's colours. Everything that has a colour gets it from here.

The moon, upper right, is the only light: edges catch it, nothing else is bright.
Amber is lamplight, and only what is chosen or alive has it."""

DEEP    = '#0d1022'  # the terminal, and wells sunk into a window
NIGHT   = '#141830'  # behind everything you read
NIGHT2  = '#181d38'  # every other row of a list
DUSK    = '#1b203c'  # windows
RAISED  = '#252b50'  # title bars and toolbars
BUTTON  = '#2a3056'
LINE    = '#333a64'
MOON    = '#b4c2fb'  # an edge the light falls on

INK     = '#e8ebfb'
INK_DIM = '#a6b0d6'
LAMP    = '#ffbe6b'
ON_LAMP = '#2b1a0a'  # text on amber

LINK    = '#93a8ff'
VISITED = '#d79bd0'
GOOD    = '#a9c77b'
WARN    = '#ffa35c'  # redder than the lamp, which is not a warning
BAD     = '#ff857c'
SEA     = '#7fcfd6'

# Window frames
INACTIVE = '#181e3b'  # the cooler foot of an inactive title bar and its toolbar
FRAME_EDGE = ((0, '#dce4ff'), (.08, MOON), (.34, '#6876ad'), (1, LINE))
RAISED2 = '#1f2445'  # a title bar shades from RAISED at the top to this
EDGE    = ((0, MOON), (.16, '#5b679f'), (.48, LINE), (1, '#262b4d'))  # from the upper right
PHASE   = '#c9d3fb'  # the moons that minimise and maximise
PHASE_DIM = '#8d98c4'
LAMP_OUT = '#7d86b0'
WICK    = '#3a2412'  # the cross in the lamp
GLOW    = '#ffb25a'
SHADE   = '#040510'  # shadows

# The panel and what is on it
PANEL   = '#181c38'  # shades from this at the top
PANEL2  = '#12152c'  # to this
PANEL_EDGE = ((0, MOON), (.18, '#5b679f'), (.6, '#30375f'), (1, '#282d50'))
HELD    = '#788ad6'  # laid thinly over the panel, behind the app in front
MARK    = '#93a0d6'  # under an app that is running
LIFT    = '#7684f2'  # laid thinly over DUSK it makes RAISED: headings in popups

# Applications: what you press, fill in and choose
WELL    = '#12162c'  # fields, and the grooves of sliders and progress bars
SEAM    = '#2a3056'  # where one area of a window meets the next
BUTTON1 = '#2d3459'  # a button shades from this at the top
BUTTON2 = '#262c4e'  # to this
BUTTON_EDGE = ((0, '#7f8cc8'), (.45, '#3c4474'), (1, LINE))
CHECKED = '#343c68'  # a button that stays down
LAMP1   = '#ffcb82'  # the default button, and boxes that are ticked
LAMP2   = '#f7ae57'
LAMP_EDGE = ((0, '#fff0cf'), (1, '#e79a45'))
ROW1    = '#ffc67a'  # the row of a menu under the pointer, from left to right
ROW2    = '#f7b060'
LIT     = '#ffd9a3'  # the name of what is selected
EMBER   = '#b87a45'  # where the light in a slider starts
KNOB1   = '#ffffff'
KNOB2   = '#c3cdf5'
OFF     = '#7f89b3'  # text and marks of what cannot be used
THUMB   = '#48528a'  # scrollbars
CAPACITY = '#7f90dc'  # how full a disk is: a fact, not something alive
TINT    = .15        # how much of the lamp there is behind something selected
TINT_TEXT = .30      # and behind selected text, which has no lit name to help it

# Folders and folded sheets, from the desktop mock-up
FOLDER_BACK = '#2c3462'
FLAP = ('#7484c8', '#4a5794', '#374176')
FLAP_EDGE = '#c6d1ff'
FOLDER_LIGHT = ('#ffd596', '#f09a45')
GLYPH = '#dfe6ff'
SHEET = '#2b3360'
SHEET_EDGE = '#a9b8f5'
FOLD = '#5a68ab'
RULE = '#8d9ad6'

# The wallpaper. The sky shades from the top of the picture down to the horizon.
SKY     = ((0, '#070a1c'), (.30, '#0d1230'), (.58, '#1a1f4a'), (.80, '#35305f'), (.93, '#64476c'), (1, '#8f6067'))
SKY_LIGHT = dict(        # light that is added to it; how much is in Sky.qml
    halo='#9eb3ff', milky='#7a8cff', haze='#ff8b34', flood='#ff9144', cloud='#a39cff',
    cold='#b8d1ff', warm='#ffc280',           # the bluest star, and the reddest
    earthshine='#859edb', figure=MOON, eclipse='#d86b3a', nebula=VISITED)
PLANETS = ('#d9cbb8', '#fff6df', '#ff9a5c', '#fff0d2', '#f3d9a0')   # Mercury to Saturn
HILLS   = (('#3a3562', '#6a4c69'), ('#2a2850', '#50395a'), ('#11132c', '#090b1b'))   # far to near, top to foot
ROCK    = '#1b1a38'      # the Acropolis's, unlit
ROCK_LIT = '#d08a4c'


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    return '#%02x%02x%02x' % tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))


def contrast(a, b):
    def lum(h):
        c = [v / 255 for v in rgb(h)]
        c = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
        return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + .05) / (lo + .05)
