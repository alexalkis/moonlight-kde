#!/usr/bin/env python3
"""Writes palette.h and paper.png for the C++ parts. CMake runs it: generate.py OUT"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import palette as p, paper

out = sys.argv[1]
argb = lambda c: '0xff' + c[1:]
with open(os.path.join(out, 'palette.h'), 'w') as f:
    f.write('// Made from palette.py by generate.py\n#pragma once\n#include <QRgb>\n\nnamespace Palette\n{\n')
    for name, c in vars(p).items():
        if name.isupper() and isinstance(c, str):
            f.write(f'inline constexpr QRgb {name} = {argb(c)};\n')
    f.write('struct Stop { qreal at; QRgb colour; };\ninline constexpr Stop EDGE[] = {')
    f.write(', '.join(f'{{{at}, {argb(c)}}}' for at, c in p.EDGE) + '};\n}\n')
paper.tile(paper.SOFT * paper.sheet(), os.path.join(out, 'paper.png'))
