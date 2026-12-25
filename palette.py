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
