#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Writes data/stars.png and data/figures.png: the real stars, and the lines of the
constellations, laid out so that the shader can ask what is near any point of the sky.

The stars are all of the Yale Bright Star Catalogue, 5th revised edition (Hoffleit and
Warren, 1991; V/50 at the CDS), equinox J2000: the whole sky, because a wallpaper can
be over Sydney. ../../mpalitsa has a table of its own, cut to what rises over Athens.

Usage:  python3 make_data.py bsc5.dat.gz      (needs numpy and Pillow)
        (http://tdc-www.harvard.edu/catalogs/bsc5.dat.gz)
Not a build step: what it writes is committed. sky.frag reads it; keep the two in step.

The sphere is folded into a square (an octahedron, opened out) and the square cut into
CELLS x CELLS. A cell holds a block of BLOCK x BLOCK entries, the first ones used.
"""
import gzip, math, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CELLS = 128

# T Coronae Borealis, a nova the catalogue has at the magnitude 2 it reaches for a few
# days every eighty years.
NOT_THERE = {5958}

# Strokes through the stars by letter or Flamsteed number, "|" between strokes; a star
# of another constellation has its name in front. The ones over Athens's south are
# from Mpalitsa. The far south, and the north that lies behind Mpalitsa's back, are new.
FIGURES = {
    "And": "Alp Del Bet Gam1 | Bet Mu Nu | Del Eps Zet Eta",
    "Ant": "Eps Alp Iot",
    "Aql": "Gam Alp Bet | Zet Del Alp | Lam Del Eta The",
    "Aqr": "Eps Bet Alp Gam Zet Eta | Alp The Lam Del 88 | Lam Phi Psi1 98",
    "Ari": "41 Alp Bet Gam",
    "Aur": "Alp Bet The Tau:Bet Iot Eta Eps Alp",
    "Boo": "Alp Eps Del Bet Gam Rho Alp | Eta Alp Zet",
    "CMa": "Bet Alp Omi2 Del Eta | Del Eps Zet | Alp Iot Gam The Iot",
    "CMi": "Alp Bet",
    "CVn": "Alp2 Bet",
    "Cap": "Alp2 Bet Psi Ome Zet Eps Del Gam Iot The Alp2",
    "Cen": "Iot The Nu Mu Zet Gam Del | Mu Phi Eta Kap | Zet Eps Bet | Eps Alp1",
    "Cet": "Alp Gam Del Omi Zet The Eta Iot | Eta Bet Tau Zet | Gam Nu Xi2 Mu Lam Alp",
    "Cnc": "Iot Gam Del Alp | Del Bet",
    "Col": "Eps Alp Bet Eta | Bet Gam Del",
    "Com": "Alp Bet Gam",
    "CrA": "Gam Alp Bet Del",
    "CrB": "The Bet Alp Gam Del Eps Iot",
    "Crt": "Alp Bet Gam Del Alp | Gam Zet | Del Eps The",
    "Crv": "Alp Eps Gam Del Bet Eps",
    "Cyg": "Alp Gam Eta Bet1 | Kap Iot2 Del Gam Eps Zet",
    "Del": "Eps Bet Alp Gam2 Del Bet",
    "Equ": "Alp Del Gam Alp",
    "Eri": "Bet Ome Mu Nu Omi1 Gam Pi Del Eps Eta Tau1 Tau3 Tau4 Tau5 Tau6 Tau8 Tau9 Ups1 Ups2 "
           "43 Ups4 The1 Iot Kap Phi Chi Alp",
    "For": "Alp Bet Nu",
    "Gem": "Alp Tau Eps Mu Eta | Bet Ups Del Zet Gam | Tau Iot Ups Kap | Eps Nu | Del Lam Xi",
    "Gru": "Gam Lam Del1 Bet Eps | Del1 Alp",
    "Her": "Alp1 Del Eps Pi Eta Zet Eps | Zet Bet Gam | Pi Rho The Iot | Eta Sig Tau | Del Lam Mu Xi Omi",
    "Hya": "Zet Eps Del Sig Eta Zet The Iot Alp Ups1 Lam Mu Nu Xi Bet Gam Pi",
    "LMi": "46 Bet 21 10",
    "Leo": "Alp Eta Gam1 Zet Mu Eps | Gam1 Del Bet The Alp | Del The",
    "Lep": "Eps Bet Alp Mu Eps | Alp Zet Eta | Bet Gam Del Alp | Lam Mu Kap",
    "Lib": "Sig Alp2 Bet Gam Ups Tau | Alp2 Gam",
    "Lup": "Alp Bet Del Gam Eta Chi Phi1 Del | Gam Eps Alp",
    "Lyn": "Alp 38 31",
    "Lyr": "Alp Zet1 Bet Gam Del2 Zet1",
    "Mic": "Alp Gam Eps",
    "Mon": "Eps 18 Del Bet Gam | Del Zet Alp",
    "Oph": "Alp Kap Lam Del Eps Zet Eta Bet Alp | Eta The",
    "Ori": "Alp Gam Del Eps Zet Alp | Zet Kap Bet Del | Alp Lam Gam Pi3 | Pi1 Pi2 Pi3 Pi4 Pi5 Pi6 | "
           "Alp Mu Nu Chi1 | Mu Xi Chi2",
    "Peg": "Alp Bet And:Alp Gam Alp Xi Zet The Eps | Bet Eta Pi2 | Bet Mu Lam Iot Kap",
    "Per": "Eta Gam Alp Del Eps Xi Zet Omi | Alp Kap Bet Rho",
    "Phe": "Eps Alp Bet Gam Del Bet Eps",
    "PsA": "Alp Eps Mu Iot Bet Gam Del Alp",
    "Psc": "Tau Ups Phi Eta Omi Alp Nu Mu Eps Del Ome Iot The Gam Kap Lam Iot",
    "Pup": "Zet Rho Xi 3 Pi Nu Tau Sig Zet",
    "Pyx": "Bet Alp Gam",
    "Scl": "Alp Del Gam Bet",
    "Sco": "Bet1 Del Pi | Del Sig Alp Tau Eps Mu1 Zet2 Eta The Iot1 Kap Lam Ups",
    "Sct": "Alp Bet Del Gam Alp",
    "Ser": "Bet Gam Kap Iot Bet Del Alp Eps Mu | Xi Omi Eta The",
    "Sge": "Alp Del Bet | Del Gam",
    "Sgr": "Gam2 Del Lam Phi Sig Tau Zet Eps Gam2 | Del Eps | Zet Phi Del | Lam Mu",
    "Tau": "Alp The2 Gam Del1 Eps Bet | Alp Zet | Gam Lam Xi Omi",
    "Tri": "Alp Bet Gam Alp",
    "UMa": "Eta Zet Eps Del Gam Bet Alp Del | Gam Chi Nu Xi | Chi Psi Mu | Psi Lam | "
           "Alp 23 Omi | Bet Ups 23 | Ups The Iot | The Kap",
    "Vel": "Gam2 Lam Psi Mu Phi Kap Del Gam2",
    "Vir": "Bet Eta Gam The Alp Zet Del Gam | Del Eps | Zet Tau 109 | Alp Iot Mu",

    # round the north pole
    "Cas": "Bet Alp Gam Del Eps",
    "Cep": "Alp Bet Gam Iot Zet Alp | Bet Iot",
    "Dra": "Lam Kap Alp Iot The Eta Zet Phi Del Xi Gam Bet Nu2 Xi",
    "UMi": "Alp Del Eps Zet Bet Gam Eta Zet",
    # what never rises over Athens, or hardly
    "Aps": "Alp Del1 Bet Gam",
    "Ara": "The Alp Bet Gam Del Eta Zet Eps1 Alp",
    "Car": "Alp Bet Ome The Ups Iot Eps Chi",
    "Cha": "Alp Gam Bet Del2 Gam",
    "Cir": "Bet Alp Gam",
    "Cru": "Alp1 Gam | Bet Del",
    "Dor": "Gam Alp Zet Bet Del",
    "Hyi": "Alp Bet Gam Alp",
    "Ind": "Alp Bet | Alp The Del",
    "Mus": "Lam Eps Alp Bet Del Gam Alp",
    "Nor": "Eps Gam2 Eta",
    "Oct": "Nu Bet Del Nu",
    "Pav": "Alp Gam Bet Del Lam Xi Pi Eta",
    "Pic": "Alp Gam Bet",
    "Ret": "Alp Bet Del Eps Alp",
    "Tel": "Eps Alp Zet",
    "TrA": "Alp Bet Gam Alp",
    "Tuc": "Alp Gam Bet1 Zet Del Alp",
    "Vol": "Alp Bet Eps Alp | Eps Zet Gam2 Del Eps",
}


def read(path):
    stars, lettered = [], {}
    with gzip.open(path, 'rt', encoding='latin-1') as f:
        for line in f:
            if not line[102:107].strip() or not line[75:77].strip() or int(line[:4]) in NOT_THERE:
                continue   # a nova or a cluster that once had a number
            ra = 15 * (int(line[75:77]) + int(line[77:79]) / 60 + float(line[79:83]) / 3600)
            dec = int(line[84:86]) + int(line[86:88]) / 60 + int(line[88:90]) / 3600
            ra, dec = math.radians(ra), math.radians(-dec if line[83] == '-' else dec)
            mag, bv = float(line[102:107]), float(line[109:114]) if line[109:114].strip() else .4
            at = (math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec))
            for token in {line[7:10].strip() + line[10].strip(), line[7:10].strip(), line[4:7].strip()} - {''}:
                key = (line[11:14], token)     # of a double with one letter, the brighter
                if key not in lettered or mag < lettered[key][0]:
                    lettered[key] = (mag, at)
            stars.append((mag, bv, at))
    return sorted(stars), lettered


def fold(v):
    s = sum(map(abs, v))
    x, y = v[0] / s, v[1] / s
    if v[2] < 0:
        x, y = (1 - abs(y)) * (1 if x >= 0 else -1), (1 - abs(x)) * (1 if y >= 0 else -1)
    return x, y


def unfold(x, y):
    z = 1 - np.abs(x) - np.abs(y)
    a = np.where(z < 0, (1 - np.abs(y)) * np.sign(x), x)
    b = np.where(z < 0, (1 - np.abs(x)) * np.sign(y), y)
    return np.stack([a, b, z], -1) / np.sqrt(a * a + b * b + z * z)[..., None]


def packed(v):
    """A direction as four bytes, good to a tenth of a pixel on a 4K screen."""
    a, b = (int((c * .5 + .5) * 65535 + .5) for c in fold(v))
    return [a >> 8, a & 255, b >> 8, b & 255]


SUB = 6    # points a cell is felt out with, each way
_g = (np.arange(CELLS * SUB) + .5) / (CELLS * SUB) * 2 - 1
POINTS = unfold(*np.meshgrid(_g, _g)).reshape(-1, 3)
SLACK = math.radians(.35)     # half the way between two of them, and a bit


def cells_of(hit):
    i = np.nonzero(hit)[0]
    return set((i // (CELLS * SUB) // SUB * CELLS + i % (CELLS * SUB) // SUB).tolist())


def write(name, cells, block, texels):
    """`texels` RGB texels to an entry, side by side."""
    im = np.zeros((CELLS * block, CELLS * block * texels, 3), np.uint8)
    lost = 0
    for c, entries in enumerate(cells):
        y, x = divmod(c, CELLS)
        lost += max(0, len(entries) - block * block)
        for k, e in enumerate(entries[:block * block]):
            q, p = divmod(k, block)
            left = (x * block + p) * texels
            im[y * block + q, left:left + texels] = np.reshape(e, (texels, 3))
    os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
    Image.fromarray(im).save(os.path.join(HERE, 'data', name), optimize=True)
    print(f'{name}: {im.shape[1]}x{im.shape[0]}, fullest cell {max(map(len, cells))}, {lost} entries left out')


def main():
    stars, lettered = read(sys.argv[1])
    cells = [[] for _ in range(CELLS * CELLS)]
    for mag, bv, at in stars:       # brightest first, so a full cell drops the faintest
        reach = .22 if mag > 5 else .4 if mag >= 2.2 else 2.0 if mag > 0 else 2.6     # degrees
        entry = packed(at) + [int(round((mag + 2) * 25)) + 1, int(np.clip((bv + .1) / 1.6, 0, 1) * 255)]
        for c in cells_of(POINTS @ np.array(at) > math.cos(math.radians(reach) + SLACK)):
            cells[c].append(entry)
    print(len(stars), 'stars')
    write('stars.png', cells, 4, 2)

    cells, lines = [[] for _ in range(CELLS * CELLS)], 0
    for where, strokes in FIGURES.items():
        for stroke in strokes.split('|'):
            ends = [np.array(lettered[tuple(t.split(':')) if ':' in t else (where, t)][1]) for t in stroke.split()]
            for a, b in zip(ends, ends[1:]):
                n = np.cross(a, b); n /= np.linalg.norm(n)
                near = np.abs(POINTS @ n) < math.sin(math.radians(.15) + SLACK)
                mid = (a + b) / np.linalg.norm(a + b)
                near &= POINTS @ mid > math.cos(math.acos(np.clip(mid @ a, -1, 1)) + SLACK)
                for c in cells_of(near):
                    cells[c].append(packed(a) + packed(b) + [255])
                lines += 1
    print(lines, 'lines in', len(FIGURES), 'figures')
    write('figures.png', cells, 3, 3)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main()
