# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Moonlight's part of the icon theme. The large drawings follow mockup/build_mockup.py.
Use square canvases so Qt centres and scales folders and sheets alike."""
import palette as p


def svg(size, drawing, inset=0):
    # Dolphin owns its grid. Leave space between the drawings inside each cell.
    extent = size + 2 * inset
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="{-inset} {-inset} {extent} {extent}">
{drawing}
</svg>
'''


LAUNCHER = svg(36, f'''<path fill="{p.GLYPH}" d="M24 5A14 14 0 1 0 32 23A11.5 11.5 0 0 1 24 5Z"/>
<circle cx="30" cy="11.5" r="2.2" fill="{p.LAMP}"/>''')

DESKTOP = svg(24, f'''<rect x="2.25" y="3.75" width="19.5" height="16.5" rx="2.25" fill="none" stroke="{p.PHASE}" stroke-width="1.5"/>
<circle cx="16" cy="9.5" r="2.75" fill="{p.INK}"/>
<path fill="{p.MOON}" d="M2.25 16 Q7 10 12 14.5 Q15 17 21.75 13.5 V18 Q21.75 20.25 19.5 20.25 H4.5 Q2.25 20.25 2.25 18Z"/>''')

# Line drawings on a 24-unit square. Some are also used on sheets.
PICTURE = '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M4 17l5-5 4 4 3-3 4 4"/><circle cx="16" cy="9" r="1.4"/>'
MUSIC = '<path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>'
VIDEO = '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M10 9l5 3-5 3z"/>'
CODE = '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/>'
MAIL = '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M3 6l9 7 9-7"/>'

# Each key groups the names under which applications ask for the same drawing.
FOLDERS = {
    'folder': '',
    'user-home folder-home': '<path d="M4 11l8-7 8 7v9H4zM10 20v-6h4v6"/>',
    'folder-desktop user-desktop': '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8"/>',
    'folder-documents': '<path d="M6 3h8l4 4v14H6zM9 12h6M9 16h6"/>',
    'folder-download folder-downloads': '<path d="M12 4v11M7 11l5 5 5-5M5 20h14"/>',
    'folder-music folder-sound': MUSIC,
    'folder-pictures folder-picture folder-images folder-image': PICTURE,
    'folder-videos folder-video': VIDEO,
    'folder-development folder-projects': CODE,
    'folder-recipes': '<path d="M5 10h14v5a5 5 0 0 1-5 5h-4a5 5 0 0 1-5-5zM9 4v3M15 4v3M12 3v4"/>',
    'folder-mail': MAIL,
    'folder-templates': '<path d="M4 8V4h16v12h-4M4 9h11v11H4z"/>',
    'folder-publicshare folder-public': '<circle cx="12" cy="7" r="4"/><path d="M4 20a8 7 0 0 1 16 0z"/>',
    'folder-favorites': '<path d="M12 2l3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1z"/>',
    'folder-cloud': '<path d="M7 18a5 5 0 1 1 0-10 6 6 0 0 1 11 2 4 4 0 1 1 0 8z"/>',
    'folder-remote folder-network': '<path d="M8 3h8v6H8zM12 9v4M5 16v-3h14v3M2 16h6v5H2zM16 16h6v5h-6z"/>',
    'folder-locked': '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M7 10V7a5 5 0 1 1 10 0v3M12 15v2"/>',
    'folder-recent': '<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>',
    'folder-git': '<circle cx="6" cy="5" r="2.5"/><circle cx="6" cy="19" r="2.5"/><circle cx="18" cy="5" r="2.5"/><path d="M6 8v8M18 8q0 5-6 5t-6 4"/>',
}


def folder(mark, size, opened=False):
    # At 16 px five units are one pixel. Give the lamp and rim a row each,
    # and enlarge the symbol inside the flap without scaling up the folder.
    small = size == 22
    if small:
        back = 'M5 60V15Q5 10 10 10H30L35 15H70Q75 15 75 20V60Z'
        front = 'M0 30Q0 25 5 25H75Q80 25 80 30L75 65Q75 70 70 70H10Q5 70 5 65Z'
        rim = 'M5 27h70'
        width, weight, scale = 4, 2.9, 1.7
    else:
        back = 'M5 17a5 5 0 0 1 5-5h18l7 7h35a5 5 0 0 1 5 5v36H5z'
        front = 'M3 31a4 4 0 0 1 4-4h66a4 4 0 0 1 4 4l-2 32a5 5 0 0 1-5 5H10a5 5 0 0 1-5-5z'
        rim = 'M7 27.7h66a3.3 3.3 0 0 1 3.3 3.3'
        width, weight, scale = (2.3, 2.2, 1.36) if size == 32 else (1.3, 1.7, .96)
    if opened:
        front = 'M9 70Q5 70 6 65L16 39Q17 36 21 36H76Q80 36 79 40L69 66Q68 70 64 70Z'
        rim = 'M20 37h56'
    light = 30 if opened else 20 if small else 22
    return svg(80, f'''<defs>
  <linearGradient id="flap" x1="1" y1="0" x2="0" y2="1">
    <stop stop-color="{p.FLAP[0]}" offset="0"/><stop stop-color="{p.FLAP[1]}" offset=".55"/><stop stop-color="{p.FLAP[2]}" offset="1"/>
  </linearGradient>
  <linearGradient id="light" x1="0" y1="0" x2="0" y2="1">
    <stop stop-color="{p.FOLDER_LIGHT[0]}" offset="0"/><stop stop-color="{p.FOLDER_LIGHT[1]}" offset="1"/>
  </linearGradient>
</defs>
<path d="{back}" fill="{p.FOLDER_BACK}"/>
<rect x="10" y="{light}" width="60" height="12" fill="url(#light)"/>
<path d="{front}" fill="url(#flap)"/>
<path d="{rim}" fill="none" stroke="{p.FLAP_EDGE}" stroke-width="{width}" stroke-linecap="round"/>
<g transform="translate(40 {49 if small else 47.5}) scale({scale}) translate(-12 -12)" fill="none" stroke="{p.GLYPH}" stroke-width="{weight}" stroke-linecap="round" stroke-linejoin="round">{mark}</g>''', inset=0 if small else 2)


def documents(small):
    # A folded sheet with a coloured mark. At list sizes omit the finest lines.
    lines = 'M3 9h18M3 16h13' if small else 'M3 7h18M3 12h18M3 17h13'
    def text(heading):
        return f'<path d="{lines}"/><path stroke="{heading}" stroke-width="2.6" d="M3 1h9"/>'

    grid = 'M2 4h20v16H2zM2 12h20M12 4v16' if small else 'M2 4h20v16H2zM2 9h20M2 15h20M9 4v16M16 4v16'
    return {
        'text-plain text-x-generic': (p.RULE, text(p.PHASE)),
        ('application-vnd.oasis.opendocument.text application-msword x-office-document '
         'application-vnd.openxmlformats-officedocument.wordprocessingml.document'): (p.RULE, text(p.LAMP)),
        'text-markdown text-x-markdown': (p.PHASE, '<path d="M2 17V7l5 6 5-6v10M19 7v10M16 14l3 3 3-3"/>'),
        ('application-vnd.oasis.opendocument.spreadsheet application-vnd.ms-excel x-office-spreadsheet '
         'application-vnd.openxmlformats-officedocument.spreadsheetml.sheet text-csv'): (p.GOOD, f'<path d="{grid}"/>'),
        ('application-vnd.oasis.opendocument.presentation application-vnd.ms-powerpoint x-office-presentation '
         'application-vnd.openxmlformats-officedocument.presentationml.presentation'):
            (p.LAMP1, '<path d="M2 3h20v13H2zM12 16v5M7 21h10M7 12l4-4 3 2 3-4"/>'),
        'application-pdf': (p.BAD, '<path d="M3 20C12 16 17 2 12 2S11 18 20 17 16 9 6 15Q0 19 3 20Z"/>'),
        'application-zip application-x-tar application-x-compressed-tar application-x-7z-compressed':
            (p.LIT, '<path d="M2 4h20v5H2zM4 10v10h16V10M10 13h4"/>'),
        'image-x-generic image-png image-jpeg': (p.SEA, PICTURE),
        'audio-x-generic audio-mpeg': (p.VISITED, MUSIC),
        'video-x-generic video-mp4': (p.LAMP1, VIDEO),
        'message-rfc822': (p.PHASE, MAIL),
        'text-html': (p.WARN, CODE),
        'application-json': (p.GOOD, '<path d="M9 3Q6 3 6 7T3 12Q6 12 6 16T9 21M15 3Q18 3 18 7T21 12Q18 12 18 16T15 21"/>'),
        'text-x-csrc text-x-c++src text-x-python application-x-shellscript': (p.LINK, '<path d="M3 5l7 7-7 7M12 19h9"/>'),
    }


def sheet(colour, mark, size):
    # At full size the sheet is only a little taller than the folder beside it.
    margin, rim, scale, weight = {
        22: (0, 2.8, 1.8, 2.5),
        32: (3, 2, 1.65, 1.9),
        64: (7, 1.3, 1.55, 1.5),
    }[size]
    return svg(66 + 2 * margin, f'''<g transform="translate({margin} {margin})">
<path d="M10 7a5 5 0 0 1 5-5h26l15 15v42a5 5 0 0 1-5 5H15a5 5 0 0 1-5-5z" fill="{p.SHEET}"/>
<path d="M41 2v10a5 5 0 0 0 5 5h10z" fill="{p.FOLD}"/>
<path d="M15 3h26L55 17v42" fill="none" stroke="{p.SHEET_EDGE}" stroke-width="{rim}"/>
<g transform="translate(33 37) scale({scale}) translate(-12 -12)" fill="none" stroke="{colour}" stroke-width="{weight}" stroke-linecap="round" stroke-linejoin="round">{mark}</g>
</g>''', inset=0 if size == 22 else 2)


def tray():
    """One pen for the tray. Let KDE recolour the lines on other backgrounds."""
    icons = {}

    def add(names, drawing, role='Text', colour=p.INK):
        icons[names] = svg(24, f'''<style id="current-color-scheme" type="text/css">.ColorScheme-{role} {{ color: {colour}; }}</style>
<g class="ColorScheme-{role}" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
{drawing}
</g>''')

    bell = '<path d="M5 17h14l-1.5-3v-4a5.5 5.5 0 0 0-11 0v4zM10 20q2 2 4 0M12 3v1"/>'
    slash = '<path d="M3 3l18 18"/>'
    add('notification-inactive-symbolic notifications-symbolic', bell)
    add('notification-active-symbolic', bell + '<path d="M2 10q0-4 3-7M22 10q0-4-3-7"/>')
    add('notifications-disabled-symbolic notification-disabled-symbolic',
        '<path d="M6.5 10v4L5 17h11M10 20q2 2 4 0M9 5.4A5.5 5.5 0 0 1 17.5 10v3"/>' + slash)

    speaker = '<path d="M3 9h4l5-4v14l-5-4H3z"/>'
    low = 'M15 10q1.5 2 0 4'
    medium = low + 'M17.5 7.5q4 4.5 0 9'
    high = medium + 'M20 5q6 7 0 14'
    colours = {'high-warning': ('NeutralText', p.WARN), 'high-danger': ('NegativeText', p.BAD)}
    # Plasma Audio Volume and the on-screen display request both forms.
    for level, sound in [('muted', 'M16 9.5l5 5m0-5-5 5'), ('low', low), ('medium', medium),
                         ('high', high), ('high-warning', high), ('high-danger', high)]:
        name = 'audio-volume-' + level
        mark = speaker + f'<path d="{sound}"/>'
        add(f'{name} {name}-symbolic', mark, *colours.get(level, ()))
        add(f'{name}-rtl {name}-symbolic-rtl', f'<g transform="translate(24 0) scale(-1 1)">{mark}</g>',
            *colours.get(level, ()))

    bluetooth = '<path d="M6 7l11 10-6 5V2l6 5L6 17"/>'
    add('network-bluetooth-symbolic', bluetooth)
    add('network-bluetooth-activated-symbolic', bluetooth + '<path d="M4 12h1m14 0h1"/>')
    add('network-bluetooth-inactive-symbolic', '<path d="M11 7V2l6 5-2 2M8 15l-2 2m5-3v8l5-4"/>' + slash)

    wired = '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M12 16v4M7 20h10"/>'
    add('network-wired-symbolic network-wired-activated-symbolic', wired)
    add('network-wired-disconnected-symbolic network-wired-unavailable-symbolic',
        wired + '<path d="M10 8l4 4m0-4-4 4"/>')

    # Plasma reports fifths of full signal. Other clients ask for quarters.
    dot = '<circle cx="12" cy="20" r="1.5" stroke="none" fill="currentColor"/>'
    arcs = ['M9.5 16.5q2.5-2 5 0', 'M7 14q5-4 10 0', 'M4.5 11.5q7.5-6 15 0', 'M2 9q10-8 20 0']
    aliases = ('signal-none', 'connected-25 signal-weak', 'connected-50 signal-ok',
               'connected-75 signal-good', '', 'signal-excellent')
    for i, extra in enumerate(aliases):
        names = f'network-wireless-{20*i}-symbolic network-wireless-connected-{20*i:02}-symbolic'
        names += ''.join(f' network-wireless-{key}-symbolic' for key in extra.split())
        if i == 5:
            names += ' network-wireless-symbolic'
        signal = dot if i else '<g opacity=".4">' + dot + '</g>'
        signal += ''.join(f'<path opacity="{1 if j < i else .35}" d="{arc}"/>' for j, arc in enumerate(arcs, 1))
        add(names, signal)
    add('network-wireless-disconnected-symbolic', '<path d="M3 9q9-7.5 18 0M9 13l6 6m0-6-6 6"/>')

    # Keep the charge visible even with the lightning bolt beside it.
    for charging in (False, True):
        width = 12 if charging else 17
        outline = f'<rect x="2" y="6" width="{width}" height="12" rx="2"/>'
        outline += '<path d="M20 6l-3 6h5l-3 6"/>' if charging else '<path d="M22 10v4"/>'
        for percent in range(0, 101, 10):
            name = f'battery-{percent:03}' + ('-charging' if charging else '')
            level = (width - 4) * percent / 100
            fill = f'<rect x="4" y="8" width="{level}" height="8" rx=".5" stroke="none" fill="currentColor"/>'
            warning = ('NegativeText', p.BAD) if percent <= 10 and not charging else ()
            add(f'{name} {name}-symbolic', outline + (fill if percent else ''), *warning)
    return icons


def drawings(size):
    places = {names: folder(mark, size) for names, mark in FOLDERS.items()}
    places['folder-open'] = folder('', size, opened=True)
    # Kickoff and Peek at Desktop also request the symbolic names.
    places['start-here-kde start-here-kde-symbolic start-here-kde-plasma start-here-kde-plasma-symbolic'] = LAUNCHER
    # Kubuntu's kicker-kickoff-icon.js chooses this on a fresh panel.
    places['start-here-kubuntu start-here-kubuntu-symbolic'] = LAUNCHER
    places['user-desktop-symbolic desktop-symbolic'] = DESKTOP
    files = {'inode-directory': places['folder']}
    for names, (colour, mark) in documents(size == 22).items():
        files[names] = sheet(colour, mark, size)
    return {'Places': places, 'MimeTypes': files}


def generate(write):
    base = 'icons/moonlight'
    directories = {}

    def directory(context, variant, size, low, high, group):
        path = f'{context.lower()}/{variant}'
        directories[path] = (context, size, low, high)
        for names, drawing in group.items():
            for name in names.split():
                write(f'{base}/{path}/{name}.svg', drawing)

    for variant, size, low, high in [('small', 22, 8, 24), ('medium', 32, 25, 48), ('scalable', 64, 49, 512)]:
        for context, group in drawings(size).items():
            directory(context, variant, size, low, high, group)
    directory('Status', 'scalable', 22, 8, 512, tray())

    index = f'''[Icon Theme]
Name=Moonlight
Comment=Moonlit folders, documents and panel icons with Breeze Dark
Inherits=breeze-dark
Example=folder-documents
FollowsColorScheme=true
Directories={','.join(directories)}
'''
    for directory, (context, size, low, high) in directories.items():
        index += f'''
[{directory}]
Context={context}
Type=Scalable
Size={size}
MinSize={low}
MaxSize={high}
'''
    write(f'{base}/index.theme', index)
