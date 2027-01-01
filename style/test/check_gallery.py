# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Render the generated scheme and Qt's fallback palette away from the desktop."""
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

root = Path(__file__).resolve().parents[2]
share = root / 'dist/share'
out = Path(sys.argv[1]).resolve()


def render(home, name, *options):
    image = out / name
    image.unlink(missing_ok=True)
    env = dict(PATH='/usr/bin:/bin', HOME=home, LANG='C.UTF-8', XDG_DATA_HOME=str(share),
               QT_PLUGIN_PATH=str(out / 'style/plugins'), QT_QPA_PLATFORM='offscreen',
               QT_STYLE_OVERRIDE='moonlight')
    result = subprocess.run([out / 'style/gallery', 'widgets', image, *options],
                            env=env, check=True, stdout=subprocess.PIPE, text=True, timeout=30)
    if 'Moonlight::Style' not in result.stdout.splitlines():
        sys.exit(f'{name}: unexpected style {result.stdout.strip()}')
    with Image.open(image) as png:
        rgb = png.convert('RGB')
        if rgb.getcolors(32) is not None:
            sys.exit(f'{name}: unexpectedly few colours')
        print('Rendered', rgb.size, image)
        return np.asarray(rgb)


with tempfile.TemporaryDirectory() as home:
    dark = render(home, 'widgets.png', '--scheme', share / 'color-schemes/Moonlight.colors')
    light = render(home, 'widgets-light.png')

# Allow different fonts and animation frames. The navy paper, pale lettering and
# amber controls must all be visible, even if a valid plugin drew the wrong page.
red, green, blue = dark.transpose(2, 0, 1)
navy = (red < 55) & (green < 65) & (blue < 100) & (blue > red + 15)
amber = (red > 200) & (green > 130) & (green < 225) & (blue < 150)
if navy.mean() < .70 or amber.mean() < .001 or (dark.min(axis=2) > 180).mean() < .001:
    sys.exit('Expected navy backgrounds, amber controls and light text in widgets.png')
if light.mean() < 150:
    sys.exit('Expected a light fallback palette in widgets-light.png')
