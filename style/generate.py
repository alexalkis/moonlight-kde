#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Writes what the C++ needs from palette.py and paper.py: generate.py OUT. CMake runs it.
The colours are the window frames' own header; the paper is there twice, for windows and menus."""
import os, runpy, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import paper

runpy.run_path(os.path.join(ROOT, 'decoration', 'generate.py'))   # palette.h and paper.png
paper.tile(paper.MENU * paper.sheet(), os.path.join(sys.argv[1], 'paper-menu.png'))
