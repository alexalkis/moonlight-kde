#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Writes the theme into dist/share, laid out like ~/.local/share.
`build.py --install` also copies it there. It never switches anything on.
`build.py --install-built` copies the existing dist/share after install.sh has built the plugins.
`build.py --shader` compiles the shaders of the wallpaper and the splash, after a change to them: that takes Qt's qsb,
from the package qt6-shader-baker, and what comes out is committed."""
import json, os, re, shutil, subprocess, sys
import numpy as np
from PIL import Image
import cursors, icons, palette as p, plasma_style
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'style'))
import grounds as style_grounds

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'dist', 'share')
# The folders that are all ours. install-home.sh has the same ones.
OURS = ('plasma/look-and-feel/moonlight', 'plasma/desktoptheme/moonlight', 'plasma/wallpapers/moonlight.sky',
        'wallpapers/MoonlightAthens', 'wallpapers/MoonlightLock', 'icons/moonlight', f'icons/{cursors.THEME}', 'kwin/effects/moonlight_login')
SPDX = '# SPDX-FileCopyrightText: 2026 Alex Argiropoulos\n# SPDX-License-Identifier: GPL-2.0-or-later\n\n'


def write(path, text):
    path = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(text)


def csv(c):
    return ','.join(map(str, p.rgb(c)))


def readable(where, fg, bg, least=4.5):
    c = p.contrast(fg, bg)
    if c < least:
        sys.exit(f'{where}: {fg} on {bg} is {c:.1f}:1, under {least}:1')


def group(name, normal, alternate):
    fg = dict(Active=p.LAMP, Inactive=p.INK_DIM, Link=p.LINK, Negative=p.BAD, Neutral=p.WARN,
              Normal=p.INK, Positive=p.GOOD, Visited=p.VISITED)
    if name == 'Selection':   # dark on amber, so every colour has to be a dark one
        fg = dict(Active=p.ON_LAMP, Inactive='#54381b', Link='#1f2f80', Negative='#8a1420',
                  Neutral='#6e3200', Normal=p.ON_LAMP, Positive='#2c4a10', Visited='#6a2468')
    for k, c in fg.items():
        readable(f'{name}/{k}', c, normal)
    rows = [f'BackgroundAlternate={csv(alternate)}', f'BackgroundNormal={csv(normal)}',
            f'DecorationFocus={csv(p.LAMP)}', f'DecorationHover={csv(p.MOON)}']
    rows += [f'Foreground{k}={csv(c)}' for k, c in sorted(fg.items())]
    return f'[Colors:{name}]\n' + '\n'.join(rows) + '\n'


def colour_scheme():
    parts = ['''[ColorEffects:Disabled]
Color=%s
ColorAmount=0
ColorEffect=0
ContrastAmount=0.52
ContrastEffect=1
IntensityAmount=0
IntensityEffect=0
''' % csv(p.DUSK), '''[ColorEffects:Inactive]
ChangeSelectionColor=true
Color=%s
ColorAmount=0.025
ColorEffect=2
ContrastAmount=0.1
ContrastEffect=2
Enable=false
IntensityAmount=0
IntensityEffect=0
''' % csv(p.INK_DIM)]
    parts += [
        group('Button', p.BUTTON, p.LINE),
        group('Complementary', p.NIGHT, p.DUSK),
        group('Header', p.RAISED2, p.DUSK),
        group('Header][Inactive', p.DUSK, p.RAISED2),
        group('Selection', p.LAMP, p.mix(p.LAMP, p.WARN, .35)),
        group('Tooltip', p.RAISED, p.DUSK),
        group('View', p.NIGHT, p.NIGHT2),
        group('Window', p.DUSK, p.RAISED),
        '[General]\nColorScheme=Moonlight\nName=Moonlight\nshadeSortColumn=true\n',
        '[KDE]\ncontrast=4\n',
        '[WM]\n' + '\n'.join([
            f'activeBackground={csv(p.RAISED)}', f'activeBlend={csv(p.MOON)}',
            f'activeForeground={csv(p.INK)}', f'inactiveBackground={csv(p.DUSK)}',
            f'inactiveBlend={csv(p.LINE)}', f'inactiveForeground={csv(p.INK_DIM)}']) + '\n']
    text = SPDX + '\n'.join(parts)
    write('color-schemes/Moonlight.colors', text)
    return text


def konsole():
    # Colour 0 is lifted off the background, or black text would vanish on it.
    normal = [p.LINE, p.BAD, p.GOOD, p.LAMP, p.LINK, p.VISITED, p.SEA, '#c9d0ee']
    out = [f'[Background]\nColor={csv(p.DEEP)}\n', f'[BackgroundFaint]\nColor={csv(p.DEEP)}\n',
           f'[BackgroundIntense]\nColor={csv(p.NIGHT)}\n', f'[Foreground]\nColor={csv(p.INK)}\n',
           f'[ForegroundFaint]\nColor={csv(p.INK_DIM)}\n', '[ForegroundIntense]\nBold=true\nColor=255,255,255\n']
    for i, c in enumerate(normal):
        # Bright black is what comments and hints are printed in: it must be readable.
        bright = '#8791bd' if i == 0 else p.mix(c, '#ffffff', .3)
        if i:
            readable(f'konsole {i}', c, p.DEEP)
        readable(f'konsole bright {i}', bright, p.DEEP)
        out += [f'[Color{i}]\nColor={csv(c)}\n', f'[Color{i}Intense]\nColor={csv(bright)}\n',
                f'[Color{i}Faint]\nColor={csv(p.mix(c, p.DEEP, .35))}\n']
    out.append('[General]\nBlur=false\nColorRandomization=false\nDescription=Moonlight\nOpacity=1\nWallpaper=\n')
    write('konsole/Moonlight.colorscheme', SPDX + '\n'.join(out))


# Changes to shared brushwork invalidate both the still picture and the live layers.
landscape_sources = [os.path.join(ROOT, f) for f in
                     ('palette.py', 'wallpaper/city.py', 'wallpaper/landscape.py', 'mockup/moon-map.jpg')]


def wallpaper():
    # Painted, not committed: it is 8 MB and comes out the same every time.
    png = os.path.join(ROOT, 'mockup', 'wallpaper.png')
    script = os.path.join(ROOT, 'mockup', 'wallpaper.py')
    lock = os.path.join(ROOT, 'mockup', 'lock.png')
    latest = max(map(os.path.getmtime, [script, *landscape_sources]))
    if any(not os.path.exists(f) or os.path.getmtime(f) < latest
           for f in (png, lock, os.path.join(ROOT, 'mockup', 'wallpaper.jpg'))):
        subprocess.run([sys.executable, script], check=True)
    for ident, title, source in [('MoonlightAthens', 'Athens', png), ('MoonlightLock', 'Lock Screen', lock)]:
        base = 'wallpapers/' + ident
        write(f'{base}/metadata.json', json.dumps({'KPlugin': {
            'Authors': [{'Name': 'Alex Argiropoulos'}], 'Id': ident, 'License': 'GPL-2.0-or-later',
            'Name': 'Moonlight: ' + title}}, indent=4) + '\n')
        images = os.path.join(OUT, base, 'contents', 'images')
        os.makedirs(images, exist_ok=True)
        shutil.copy(source, os.path.join(images, '3840x2160.png'))


def live_wallpaper():
    """The plugin: its QML as it is, and what is made here for it."""
    source = os.path.join(ROOT, 'wallpaper')
    base = 'plasma/wallpapers/moonlight.sky'
    shutil.copytree(os.path.join(source, 'package'), os.path.join(OUT, base))
    for f in ('sky', 'clouds'):
        shutil.copy(os.path.join(source, 'data', f + '.frag.qsb'), os.path.join(OUT, base, 'contents', 'ui'))
    colours = dict(p.SKY_LIGHT, sky=[c for _, c in p.SKY], planets=p.PLANETS)
    write(f'{base}/contents/ui/colours.mjs', '// Made by build.py from palette.py\n' + ''.join(
        f'export const {k} = {json.dumps(c)};\n' for k, c in colours.items()))

    # A city for every time zone, with its coordinates: enough for a sky, and no network.
    zones = '/usr/share/zoneinfo/'
    lines = lambda f: [l.rstrip('\n').split('\t') for l in open(zones + f, encoding='utf-8') if l[0] != '#']
    country = {l[0]: l[1] for l in lines('iso3166.tab')}
    def degrees(s):        # +DDMM[SS] or +DDDMM[SS]
        whole = 2 if len(s) in (5, 7) else 3
        v = int(s[1:1 + whole]) + int(s[1 + whole:3 + whole]) / 60 + int(s[3 + whole:] or 0) / 3600
        return round(-v if s[0] == '-' else v, 3)
    places = []
    for l in lines('zone.tab'):
        cut = max(l[1].rfind('+'), l[1].rfind('-'))
        name = l[2].split('/')[-1].replace('_', ' ')
        places.append(dict(name=name if name == country[l[0]] else f'{name}, {country[l[0]]}', zone=l[2],
                           lat=degrees(l[1][:cut]), lon=degrees(l[1][cut:])))
    places.sort(key=lambda q: q['name'])
    write(f'{base}/contents/ui/places.mjs', '// Made by build.py from the time zone database (tzdata), which is in the public domain\n'
          'export const all = [\n' + ',\n'.join('  ' + json.dumps(q, ensure_ascii=False) for q in places) + ' ];\n'
          'export function index(zone) { const i = all.findIndex(p => p.zone === zone); return i < 0 ? index("Europe/Athens") : i; }\n'
          'export function find(zone) { return all[index(zone)]; }\n')

    # Painted, not committed, like the picture above.
    images, painter = os.path.join(ROOT, 'build', 'wallpaper', 'images'), os.path.join(source, 'paint.py')
    made = os.path.join(images, 'puff.png')          # the last one it writes
    if not os.path.exists(made) or os.path.getmtime(made) < max(map(os.path.getmtime, [painter, *landscape_sources])):
        subprocess.run([sys.executable, painter, images], check=True)
    out = os.path.join(OUT, base, 'contents', 'images')
    shutil.copytree(images, out)
    for f in ('stars.png', 'figures.png', 'milky.png'):
        shutil.copy(os.path.join(source, 'data', f), out)
    shutil.copy(os.path.join(ROOT, 'mockup', 'wallpaper.jpg'), os.path.join(out, 'still.jpg'))


def global_theme(home_only):
    """One entry in System Settings that chooses all the rest. What it names has to be installed."""
    base = 'plasma/look-and-feel/moonlight'
    write(f'{base}/metadata.json', json.dumps({'KPackageStructure': 'Plasma/LookAndFeel', 'KPlugin': {
        'Authors': [{'Name': 'Alex Argiropoulos'}], 'Id': 'moonlight', 'License': 'GPL-2.0-or-later', 'Name': 'Moonlight',
        'Description': 'A moonlit night: soft paper, and lamps where something is alive'},
        'X-Plasma-APIVersion': '2'}, indent=4) + '\n')
    # Plasma 6.6 looks for the fonts' names in each other's groups before it takes them from
    # the right ones, so they are in both.
    defaults = """[kdeglobals][General]
ColorScheme=Moonlight
font=IBM Plex Sans,10
menuFont=IBM Plex Sans,10
toolBarFont=IBM Plex Sans,10
smallestReadableFont=IBM Plex Sans,8
fixed=IBM Plex Mono,10
activeFont=IBM Plex Sans,10

[kdeglobals][WM]
activeFont=IBM Plex Sans,10
font=IBM Plex Sans,10

[kdeglobals][Icons]
Theme=moonlight

[kcminputrc][Mouse]
cursorTheme=moonlight_cursors

[plasmarc][Theme]
name=moonlight

[ksplashrc][KSplash]
Theme=moonlight

[Wallpaper]
Image=MoonlightAthens
"""
    if not home_only:
        defaults += """
[kdeglobals][KDE]
widgetStyle=Moonlight

[kwinrc][org.kde.kdecoration2]
library=moonlight
theme=Moonlight
"""
    write(f'{base}/contents/defaults', defaults)
    if not home_only:
        write(f'{base}/contents/layouts/defaults', """[kwinrc][org.kde.kdecoration2]
ButtonsOnLeft=
ButtonsOnRight=HIAX
""")
    # The only way a Global Theme can choose a wallpaper that is not a picture. Plasma runs it
    # on a new desktop, or if asked for the layout, after taking the old panels away.
    write(f'{base}/contents/layouts/org.kde.plasma.desktop-layout.js', """loadTemplate("org.kde.plasma.desktop.defaultPanel")
for (const p of panels()) {
    p.floating = true
    p.lengthMode = "fill"
    p.height += 8
    for (const widget of p.widgets()) {
        if (widget.type === "org.kde.plasma.systemtray") {
            widget.currentConfigGroup = ["General"]
            widget.writeConfig("iconSpacing", 2) // Normal (8 px instead of Large's 24 px)
        } else if (widget.type === "org.kde.plasma.digitalclock") {
            widget.currentConfigGroup = ["Appearance"]
            widget.writeConfig("dateFormat", "custom")
            widget.writeConfig("customDateFormat", "ddd d MMM")
            widget.writeConfig("autoFontAndSize", false)
            widget.writeConfig("fontFamily", "IBM Plex Sans")
            // Digital Clock converts legacy weights on first load. Medium becomes 500.
            widget.writeConfig("fontWeight", 57)
            widget.writeConfig("fontStyleName", "Medium")
            widget.writeConfig("fontSize", 14)
        }
    }
}
for (const d of desktops()) d.wallpaperPlugin = "moonlight.sky"
""")
    # By name: the folder also has pictures that are only for us.
    previews = os.path.join(OUT, base, 'contents', 'previews')
    os.makedirs(previews)
    for f in ('preview.png', 'fullscreenpreview.jpg', 'splash.png'):
        shutil.copy(os.path.join(ROOT, 'previews', f), previews)


def splash():
    """The splash belongs to the Global Theme. What flies its moon to the wallpaper is an effect of KWin,
    which finds it in the home folder and has it on from the next login."""
    source = os.path.join(ROOT, 'splash')
    out = os.path.join(OUT, 'plasma/look-and-feel/moonlight/contents/splash')
    os.makedirs(out)
    for f in ('Splash.qml', 'data/moon.jpg', 'data/moon.frag.qsb'):
        shutil.copy(os.path.join(source, f), out)
    # For a computer without a graphics card: the full moon as moon.frag colours it, cut out.
    alb = np.asarray(Image.open(os.path.join(source, 'data/moon.jpg')).resize((800, 800), Image.LANCZOS), np.float32)[..., None] / 255
    y, x = np.mgrid[0:800, 0:800] - 399.5
    r = np.hypot(x, y)[..., None] / 398.4
    full = (.64 + .42 * alb**.85) * (1 - .1 * np.minimum(r, 1)**6) * (np.array([.9, .94, 1.06]) * (1 - alb) + np.array([1, .985, .945]) * alb) * [1.071, .996, .815]
    cut = np.clip((1 - r) * 398.4 + .5, 0, 1)
    Image.fromarray((np.concatenate([full.clip(0, 1), cut], -1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, 'full.png'))
    read = lambda *f: open(os.path.join(ROOT, *f), encoding='utf-8').read()
    base = 'kwin/effects/moonlight_login'
    write(f'{base}/metadata.json', read('splash', 'effect', 'metadata.json'))
    # Effects cannot import, so the astronomy goes in whole.
    astro = read('wallpaper', 'package', 'contents', 'ui', 'sky.mjs').replace('\nexport ', '\n')
    code, n = re.subn('//@ASTRO.*', lambda _: 'const Astro = (() => {\n' + astro + 'return { moonAge };\n})();',
                      read('splash', 'effect', 'contents', 'code', 'main.js'))
    assert n == 1
    write(f'{base}/contents/code/main.js', code)
    fly = read('splash', 'effect', 'fly.glsl')
    for name, head, words in (('fly_core.frag', '#version 140\nout vec4 fragColor;\n', dict(IN='in', TEXTURE='texture', RESULT='fragColor')),
                              ('fly.frag', '', dict(IN='varying', TEXTURE='texture2D', RESULT='gl_FragColor'))):
        write(f'{base}/contents/shaders/{name}', head + re.sub(r'\b(IN|TEXTURE|RESULT)\b', lambda w: words[w[0]], fly))


if '--shader' in sys.argv:
    qsb = next((q for q in (shutil.which('qsb'), '/usr/lib/qt6/bin/qsb', os.path.join(ROOT, 'build/qsb/usr/lib/qt6/bin/qsb'))
                if q and os.path.exists(q)), None)
    if not qsb:
        sys.exit('no qsb: it is in the package qt6-shader-baker')
    for where, f in (('wallpaper', 'sky'), ('wallpaper', 'clouds'), ('splash', 'moon')):
        subprocess.run([qsb, '--glsl', '300 es,130,150', '-o', os.path.join(ROOT, f'{where}/data/{f}.frag.qsb'),
                        os.path.join(ROOT, f'{where}/{f}.frag')], check=True)

def cursor_theme():
    """Cached in build/cursors so repeated runs only re-render when cursors.py or palette.py changes."""
    cache = os.path.join(ROOT, 'build', 'cursors', cursors.THEME)
    marker = os.path.join(cache, 'cursors', 'wait')
    sources = [os.path.join(ROOT, f) for f in ('cursors.py', 'palette.py')]
    if not os.path.exists(marker) or os.path.getmtime(marker) < max(map(os.path.getmtime, sources)):
        cursors.generate(cache)
    shutil.copytree(cache, os.path.join(OUT, 'icons', cursors.THEME), symlinks=True)


def licence():
    """Each part can be passed on without the others, so each has the licence, and names whose moon it shows."""
    for f in OURS:
        shutil.copy(os.path.join(ROOT, 'LICENSE'), os.path.join(OUT, f))
    for f in ('plasma/look-and-feel/moonlight', 'wallpapers/MoonlightAthens', 'wallpapers/MoonlightLock'):     # the live wallpaper has its own
        write(f'{f}/contents/credits.txt', """The moon's face  NASA/Goddard Space Flight Center Scientific Visualization Studio, CGI Moon Kit
                 (Lunar Reconnaissance Orbiter): https://svs.gsfc.nasa.gov/4720
The stars        Yale Bright Star Catalogue, 5th revised edition (Hoffleit and Warren, 1991)

NASA has not endorsed this theme.
""")


if '--install-built' not in sys.argv:
    shutil.rmtree(OUT, ignore_errors=True)
    scheme = colour_scheme()
    konsole(); wallpaper(); live_wallpaper(); icons.generate(write); cursor_theme(); global_theme('--home' in sys.argv); splash()
    for where, bg in plasma_style.grounds().items():
        readable(where, p.INK, bg)
        readable(where + ', dim text', p.INK_DIM, bg)
    for text in style_grounds.texts():
        readable(*text)
    plasma_style.write(os.path.join(OUT, 'plasma', 'desktoptheme', 'moonlight'), scheme)
    licence()

if '--install' in sys.argv or '--install-built' in sys.argv:
    # licence() runs last. Check the staged theme before removing an older installation.
    for f in OURS:
        if not os.path.isfile(os.path.join(OUT, f, 'LICENSE')):
            sys.exit(f'Incomplete dist/share: missing {f}/LICENSE. Run python3 build.py first.')
    share = os.environ.get('XDG_DATA_HOME') or os.path.expanduser('~/.local/share')
    # Replaced, or what a new version no longer has would stay.
    for f in OURS:
        old = os.path.join(share, f)
        if os.path.isdir(old) and not os.path.islink(old):
            shutil.rmtree(old)
    shutil.copytree(OUT, share, dirs_exist_ok=True, symlinks=True)
    print('installed in', share)
