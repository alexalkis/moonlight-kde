# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""What the application style puts text on, for build.py to check.

The amounts are the ones in draw.cpp: change them there and here together."""
import palette as p, paper, plasma_style


def texts():
    """(where, text, ground, least contrast). The ground is the one that is worst for that text:
    under light text the lightest spot of the paper, with the pointer over it."""
    lightest = lambda colour, strength: '#%02x%02x%02x' % max(plasma_style.sheet_of_paper(colour, strength).convert('RGB').getdata(), key=sum)
    window, bar = lightest(p.DUSK, paper.SOFT), lightest(p.RAISED2, paper.SOFT)
    menu, tip = lightest(p.DUSK, paper.MENU), lightest(p.RAISED, paper.MENU)
    held = lambda ground, much: p.mix(ground, p.HELD, much)
    box = held(window, .05)                       # inside a group box
    accent = p.mix(p.NIGHT, p.LAMP, p.TINT / .32)  # what Dolphin is given to paint selected files with
    black, white = '#000000', '#ffffff'
    light = {
        'window': window, 'toolbar': bar, 'group box': box, 'menu': menu, 'tooltip': tip,
        'list': p.NIGHT, 'other rows of a list': p.NIGHT2, 'row under the pointer': held(window, .12),
        'field': p.WELL, 'header under the pointer': held(p.NIGHT2, .10),
        'tab': held(window, .22), 'menu bar': held(bar, .30),
    }
    for where, ground in light.items():
        yield where, p.INK, ground, 4.5
        if where != 'menu bar':                   # an open menu's name is never dim
            yield where + ', dim text', p.INK_DIM, ground, 4.5
    for where in ('window', 'toolbar', 'group box', 'list'):
        yield where + ', link', p.LINK, light[where], 4.5
    # A button under the pointer is lighter than one that is not, or is held down.
    yield 'button', p.INK, held(p.BUTTON1, .18), 4.5
    yield 'tool button held down', p.INK, held(bar, .30), 4.5
    yield 'checked button', p.LIT, p.mix(p.CHECKED, p.INK, .07), 4.5
    yield 'checked tool button', p.LAMP, p.mix(p.CHECKED, p.INK, .08), 4.5
    for where, ground in {'default button': p.LAMP2, 'default button held down': p.mix(p.LAMP2, black, .12),
                          'default button under the pointer': p.mix(p.LAMP2, white, .14)}.items():
        yield where, p.ON_LAMP, ground, 4.5
    yield 'menu row', p.ON_LAMP, p.ROW2, 4.5
    yield "menu row's shortcut", p.mix(p.ON_LAMP, p.LAMP2, .15), p.ROW2, 4.5
    for where, ground in {'sidebar': window, 'list': p.NIGHT, 'other rows of a list': p.NIGHT2}.items():
        yield 'selected in a ' + where, p.LIT, p.mix(ground, p.LAMP, p.TINT + .05), 4.5
    for where, ground in {'': p.NIGHT, ', other rows': p.NIGHT2}.items():
        yield 'selected in Dolphin' + where, p.INK, p.mix(ground, accent, .40), 4.5
    yield 'selected text', p.LIT, p.mix(p.NIGHT, p.LAMP, p.TINT_TEXT), 4.5
    # What cannot be used may be fainter, but not gone.
    for where in ('window', 'toolbar', 'group box', 'menu', 'list'):
        yield where + ', disabled', p.OFF, light[where], 3
    yield 'checked button, disabled', p.OFF, p.mix(window, p.CHECKED, .5), 3
    yield 'edge of a box to tick', p.EDGE[1][1], p.WELL, 3
    yield 'scrollbar', p.THUMB, p.NIGHT, 2          # it gets lighter as the pointer comes near
    yield 'tick', p.ON_LAMP, p.LAMP2, 4.5
