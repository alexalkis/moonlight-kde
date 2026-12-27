#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Writes palette.h and paper.png for the C++ parts. CMake runs it: generate.py OUT"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import palette as p, paper

out = sys.argv[1]
argb = lambda c: '0xff' + c[1:]
with open(os.path.join(out, 'palette.h'), 'w') as f:
    f.write('// Made from palette.py by generate.py\n#pragma once\n#include <QRgb>\n\nnamespace Palette\n{\n')
    f.write('struct Stop { qreal at; QRgb colour; };\n')
    for name, c in vars(p).items():
        if not name.isupper():
            continue
        if isinstance(c, str):
            f.write(f'inline constexpr QRgb {name} = {argb(c)};\n')
        elif isinstance(c, float):
            f.write(f'inline constexpr qreal {name} = {c};\n')
        elif isinstance(c, tuple) and all(isinstance(at, (int, float)) for at, *_ in c):   # else the wallpaper's
            stops = ', '.join(f'{{{at}, {argb(colour)}}}' for at, colour in c)
            f.write(f'inline constexpr Stop {name}[] = {{{stops}}};\n')
    f.write('}\n')
paper.tile(paper.SOFT * paper.sheet(), os.path.join(out, 'paper.png'))
