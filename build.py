#!/usr/bin/env python3
"""Writes the theme into dist/share, laid out like ~/.local/share.
`build.py --install` also copies it there. It never switches anything on."""
import json, os, shutil, subprocess, sys
import palette as p, plasma_style
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'style'))
import grounds as style_grounds

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'dist', 'share')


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
ContrastAmount=0.6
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
    text = '\n'.join(parts)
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
    write('konsole/Moonlight.colorscheme', '\n'.join(out))


def wallpaper():
    base = 'wallpapers/MoonlightAthens'
    write(f'{base}/metadata.json', json.dumps({'KPlugin': {
        'Authors': [{'Name': 'Alex Argiropoulos'}], 'Id': 'MoonlightAthens', 'Name': 'Moonlight: Athens'}}, indent=4) + '\n')
    images = os.path.join(OUT, base, 'contents', 'images')
    os.makedirs(images, exist_ok=True)
    # Painted, not committed: it is 8 MB and comes out the same every time.
    png = os.path.join(ROOT, 'mockup', 'wallpaper.png')
    script = os.path.join(ROOT, 'mockup', 'wallpaper.py')
    if not os.path.exists(png) or os.path.getmtime(png) < os.path.getmtime(script):
        subprocess.run([sys.executable, script], check=True)
    shutil.copy(png, os.path.join(images, '3840x2160.png'))


shutil.rmtree(OUT, ignore_errors=True)
scheme = colour_scheme()
konsole(); wallpaper()
for where, bg in plasma_style.grounds().items():
    readable(where, p.INK, bg)
    readable(where + ', dim text', p.INK_DIM, bg)
for text in style_grounds.texts():
    readable(*text)
plasma_style.write(os.path.join(OUT, 'plasma', 'desktoptheme', 'moonlight'), scheme)
if '--install' in sys.argv:
    share = os.environ.get('XDG_DATA_HOME') or os.path.expanduser('~/.local/share')
    shutil.copytree(OUT, share, dirs_exist_ok=True)
    print('installed in', share)
