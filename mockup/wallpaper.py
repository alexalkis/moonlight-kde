#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Paints Moonlight's wallpaper, Athens. The stars are the real ones (Yale catalogue,
from stars.inc) facing east over Athens, 2026-12-24 21:00 local. The moon is
in tonight's phase but placed by hand: it is the light source of the whole theme."""
import re, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 3840, 2160
rng = np.random.default_rng(24)
HOR = 1720
hexc = lambda s: np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], float) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# --- sky
stops = [(0, '070a1c'), (.30, '0d1230'), (.58, '1a1f4a'), (.80, '35305f'), (.93, '64476c'), (1, '8f6067')]
t = np.clip(np.arange(H) / HOR, 0, 1)
sky = np.stack([np.interp(t, [s[0] for s in stops], [hexc(s[1])[c] for s in stops]) for c in range(3)], 1)
img = np.repeat(sky[:, None, :], W, 1).astype(np.float32)

def noise(w, h, base, octaves=5, seed=1):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        n = base * 2**o
        g = Image.fromarray((r.random((max(2, n*h//w + 2), n + 2))*255).astype(np.uint8))
        out += amp * np.asarray(g.resize((w, h), Image.BICUBIC), np.float32) / 255; tot += amp; amp *= .5
    return out / tot

LST, LAT, AZ0, S = np.radians(2.8*15), np.radians(37.98), np.radians(78), 1358.0
CX = W * .5
# --- Milky Way, on a coarse grid
gx, gy = xx[::8, ::8], yy[::8, ::8]
X, Y = (gx - CX) / S, (HOR - gy) / S
d = 4 / (4 + X*X + Y*Y); vx, vy, vz = X*d, Y*d, 2*d - 1
az, alt = AZ0 + np.arctan2(vx, vz), np.arcsin(np.clip(vy, -1, 1))
dec = np.arcsin(np.sin(alt)*np.sin(LAT) + np.cos(alt)*np.cos(LAT)*np.cos(az))
ha = np.arctan2(-np.sin(az)*np.cos(alt), np.sin(alt)*np.cos(LAT) - np.cos(alt)*np.cos(az)*np.sin(LAT))
ra = LST - ha
gp_ra, gp_dec = np.radians(192.86), np.radians(27.13)
b = np.degrees(np.arcsin(np.sin(dec)*np.sin(gp_dec) + np.cos(dec)*np.cos(gp_dec)*np.cos(ra - gp_ra)))
n = noise(gx.shape[1], gx.shape[0], 7, 5, 5)
mw = np.exp(-(b/9)**2) * np.clip((n - .28)*2.0, 0, 1) * np.clip(Y*2.2, 0, 1)
mw = np.asarray(Image.fromarray((mw*255).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10)), np.float32)/255
img += mw[..., None] * np.array([.10, .115, .21], np.float32)

# --- stars
def splat(x, y, r, col, a):
    R = int(r*4) + 2; x0, y0 = int(x), int(y)
    if x0-R < 0 or y0-R < 0 or x0+R >= W or y0+R >= H: return
    sl = np.s_[y0-R:y0+R+1, x0-R:x0+R+1]
    img[sl] += (a*np.exp(-((xx[sl]-x)**2 + (yy[sl]-y)**2)/(2*r*r)))[..., None] * col
for _ in range(5200):
    x, y = rng.random()*W, rng.random()**1.3*HOR
    splat(x, y, .8, np.array([.8, .86, 1]), rng.random()**3*.34*(1 - y/HOR*.7))
src = open(os.path.join(HERE, 'stars.inc')).read()
for m in re.finditer(r'\{(-?[\d.]+)f, (-?[\d.]+)f, (-?[\d.]+)f, (-?[\d.]+)f,', src):
    sra, sdec, mag, bv = map(float, m.groups()); sra, sdec = np.radians(sra), np.radians(sdec)
    h = LST - sra
    al = np.arcsin(np.sin(sdec)*np.sin(LAT) + np.cos(sdec)*np.cos(LAT)*np.cos(h))
    a = np.arctan2(-np.sin(h)*np.cos(sdec), np.sin(sdec)*np.cos(LAT) - np.cos(sdec)*np.cos(h)*np.sin(LAT)) - AZ0
    z = np.cos(al)*np.cos(a)
    if al < .02 or z < -.3: continue
    k = 2/(1+z); x, y = CX + np.cos(al)*np.sin(a)*k*S, HOR - np.sin(al)*k*S
    f = 10**(-.4*(mag - 1)); warm = np.clip((bv + .1)/1.6, 0, 1)
    col = np.array([.72, .82, 1])*(1-warm) + np.array([1, .76, .50])*warm
    fade = np.clip(al*5, .1, 1)
    splat(x, y, 1.15 + .75*min(f, 2.5)**.5, col, min(1.6, .30 + 1.1*f**.55)*fade)
    if mag < 2.2: splat(x, y, 9 + 5*min(f, 3)**.5, col, .13*min(f, 2)**.5*fade)

# --- moon, 99% lit
MX, MY, MR = 3500, 330, 92
r = np.hypot(xx-MX, yy-MY)
halo = .34*np.exp(-r/230) + .17*np.exp(-r/900)
img += halo[..., None]*np.array([.62, .70, 1], np.float32)
# Its real face: NASA's map (LRO, public domain; svs.gsfc.nasa.gov/4720) on a sphere,
# drawn 4x and brought down. It is leaning over on its left side, as it does when rising.
M4 = MR*4; TILT = np.radians(62)
v4, u4 = (np.mgrid[0:2*M4, 0:2*M4] + .5 - M4)/M4
v4 = -v4; rho = np.hypot(u4, v4); w4 = np.sqrt(np.clip(1-rho**2, 0, 1))
e_, n_ = u4*np.cos(TILT)+v4*np.sin(TILT), -u4*np.sin(TILT)+v4*np.cos(TILT)
lmap = np.asarray(Image.open(os.path.join(HERE, 'moon-map.jpg')).convert('L'), np.float32)/255
mh, mw_ = lmap.shape
face = lmap[((.5-np.arcsin(np.clip(n_, -1, 1))/np.pi)*(mh-1)).astype(int), ((.5+np.arctan2(e_, w4)/(2*np.pi))*(mw_-1)).astype(int)]
lo, hi = np.percentile(face[rho < .95], [2, 98])
face = np.clip((face-lo)/(hi-lo), 0, 1)
tone = (.64+.42*face**.85)*(1-.10*np.clip(rho, 0, 1)**6)          # a full moon hardly darkens at the limb
warm_ = np.array([1.0, .985, .945])*face[..., None]+np.array([.90, .94, 1.06])*(1-face[..., None])
disc = np.dstack([tone[..., None]*warm_, np.clip((1-rho)*M4/4+.5, 0, 1)])
disc = np.dstack([np.asarray(Image.fromarray(disc[..., c].astype(np.float32)).resize((2*MR, 2*MR), Image.BOX)) for c in range(4)])
sl = np.s_[MY-MR:MY+MR, MX-MR:MX+MR]
img[sl] = img[sl]*(1-disc[..., 3:]) + disc[..., :3]*disc[..., 3:]
# thin cloud, silvered near the moon
cl = np.clip((np.asarray(Image.fromarray(noise(1920, 360, 5, 6, 21)).resize((W, H), Image.BICUBIC)) - .52)*3.2, 0, 1)
cl *= np.exp(-((yy-1180)/330)**2)
img = img*(1-.18*cl[..., None]) + cl[..., None]*np.array([.23, .22, .36], np.float32)*(.42 + .8*np.exp(-r/1100))[..., None]

# --- city glow and land
img += (np.exp(-np.abs(yy-HOR)/120)*(.55+.45*np.exp(-((xx-2700)/1500)**2)))[..., None]*np.array([.34, .185, .07], np.float32)
def ridge(base, amp, rough, seed, extra=None):
    r_ = np.random.default_rng(seed); x = np.arange(W); y = np.zeros(W)
    for o in range(8):
        n_ = 3*2**o; p = r_.random(n_+3)
        u = x/W*n_; i = u.astype(int); f_ = u-i; f_ = f_*f_*(3-2*f_)
        y += (p[i]*(1-f_)+p[i+1]*f_-.5)*rough**o
    y = base - amp*y
    return y if extra is None else y + extra(x)
def land(y, top, bot, depth):
    c = np.clip(yy - y[None, :], 0, 1)[..., None]
    g = np.clip((yy-y[None, :])/depth, 0, 1)[..., None]
    global img
    img = img*(1-c) + (hexc(top)*(1-g)+hexc(bot)*g).astype(np.float32)*c
hym = lambda x: -230*np.exp(-((x-1250)/950)**2) - 90*np.exp(-((x-2500)/600)**2)
land(ridge(1690, 90, .46, 3, hym), '3a3562', '6a4c69', 330)
land(ridge(1735, 70, .48, 8, lambda x: -70*np.exp(-((x-500)/500)**2)), '2a2850', '50395a', 200)
def lights(y0, y1, count, lo, hi, gain):
    for _ in range(count):
        u = rng.random(); y = y0+(y1-y0)*u; x = rng.random()*W
        if rng.random() > .35+.65*np.exp(-((x-2500)/1300)**2): continue
        c = [np.array([1, .70, .34]), np.array([1, .82, .56]), np.array([1, .56, .26]), np.array([.80, .88, 1])][rng.choice(4, p=[.5, .28, .16, .06])]
        s = lo+(hi-lo)*u; a_ = gain*(.25+.75*rng.random()**2)
        splat(x, y, s, c, a_)
        if rng.random() < .07: splat(x, y, s*6, c, a_*.16)
lights(1752, 1960, 7200, .9, 1.9, .95)

# --- the Acropolis, drawn 2x then set in
AX, AY = 3290, 1640      # middle of the plateau
def layer(fn):
    im = Image.new('RGBA', (2600, 1200), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), im); return im.resize((1300, 600), Image.LANCZOS)
def over(im, x, y, light=None):
    global img
    a = np.asarray(im, np.float32)/255; h_, w_ = a.shape[:2]
    x0, x1 = max(0, x), min(W, x+w_); y1 = min(H, y+h_)
    a = a[:y1-y, x0-x:x1-x]; al_ = a[..., 3:]
    img[y:y1, x0:x1] = img[y:y1, x0:x1]*(1-al_) + a[..., :3]*al_
rk = np.random.default_rng(4)
def rock(dr, im):
    top = [(330, 610), (420, 566), (640, 556), (1900, 556), (2120, 572), (2230, 620)]
    left = [(300, 690), (245, 790), (160, 930), (70, 1080), (0, 1200)]; right = [(2300, 700), (2390, 820), (2510, 920), (2600, 990)]
    poly = left[::-1]+top+right+[(2600, 1200), (0, 1200)]
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    nx = noise(2600, 1200, 26, 5, 9); v = np.arange(1200)[:, None]
    lit = np.clip(1.15-(v-556)/330, 0, 1)**1.35
    col = np.zeros((1200, 2600, 4), np.float32)
    shade = np.clip(.30+(nx-.5)*2.6+.45, .12, 1.1)
    col[..., :3] = (hexc('1b1a38')+(lit*shade)[..., None]*(hexc('d08a4c')-hexc('1b1a38')))
    col[..., 3] = np.asarray(m, np.float32)/255
    im.paste(Image.fromarray((col.clip(0, 1)*255).astype(np.uint8), 'RGBA'))
    # the retaining wall
    dr.polygon([(330, 612), (420, 548), (2120, 548), (2230, 622), (2120, 618), (420, 618)], fill=(214, 150, 88, 255))
    for i in range(420, 2120, 46): dr.line([(i, 552), (i+int(rk.integers(-4, 5)), 616)], fill=(176, 116, 70, 255), width=2)
    dr.line([(330, 610), (420, 548), (2120, 548), (2230, 620)], fill=(255, 214, 150, 255), width=4)
    # Parthenon: long side, open in the middle as it stands
    x0, x1, base, cap = 1010, 1780, 540, 372
    for k_, c_ in enumerate([(206, 142, 84), (226, 164, 100), (244, 188, 122)]):
        dr.rectangle([x0-18+k_*6, base-k_*7-7, x1+18-k_*6, base-k_*7+8], fill=c_+(255,))
    dr.rectangle([x0+40, cap+12, x1-40, base-20], fill=(92, 56, 52, 255))      # the inside, in shadow
    dr.rectangle([x0+330, cap-4, x0+480, base-22], fill=(0, 0, 0, 0))
    n_ = 17; step = (x1-x0-26)/(n_-1)
    for i in range(n_):
        cx = x0+13+i*step; ht = cap
        if 7 <= i <= 10: ht = [430, 470, 452, 412][i-7]
        for j in range(-11, 12):
            f_ = 1-abs(j-3)/16; c_ = tuple(int(v_*f_+o_*(1-f_)) for v_, o_ in zip((255, 218, 160), (150, 88, 60)))
            dr.line([(cx+j*.82, ht), (cx+j, base-20)], fill=c_+(255,), width=2)
        if ht == cap: dr.rectangle([cx-15, cap-6, cx+15, cap+3], fill=(255, 214, 154, 255))
    for a_, b_ in ((x0-6, x0+13+6*step+18), (x0+13+11*step-18, x1+6)):
        dr.rectangle([a_, cap-26, b_, cap-6], fill=(240, 184, 120, 255)); dr.rectangle([a_, cap-48, b_, cap-27], fill=(224, 164, 102, 255))
        dr.line([(a_, cap-49), (b_, cap-49)], fill=(255, 226, 172, 255), width=3)
        for q_ in range(int(a_)+8, int(b_)-6, 21): dr.rectangle([q_, cap-45, q_+7, cap-29], fill=(184, 124, 78, 255))
    dr.polygon([(x0-10, cap-49), (x0+96, cap-49), (x0+96, cap-78), (x0+60, cap-74)], fill=(238, 184, 122, 255))
    dr.polygon([(x1+10, cap-49), (x1-70, cap-49), (x1-52, cap-70)], fill=(238, 184, 122, 255))
    # Erechtheion
    dr.rectangle([560, 440, 760, 540], fill=(196, 134, 84, 255)); dr.rectangle([548, 422, 772, 440], fill=(240, 188, 126, 255))
    for i in range(6): dr.rectangle([706+i*11-60, 446, 712+i*11-60, 538], fill=(255, 216, 160, 255))
    dr.rectangle([500, 478, 566, 488], fill=(240, 188, 126, 255))
    for i in range(4): dr.rectangle([504+i*17, 488, 511+i*17, 540], fill=(250, 206, 148, 255))
    # Propylaea
    dr.rectangle([1960, 470, 2100, 482], fill=(238, 184, 122, 255))
    for i in range(6): dr.rectangle([1966+i*25, 482, 1976+i*25, 548], fill=(250, 206, 148, 255))
    # pines along the foot
    for _ in range(2600):
        q = rk.random(); x = int(rk.integers(150, 2620)); s = int(rk.integers(9, 26)); y = int(930+270*q-70*np.exp(-((x-1300)/800)**2)); x = int(max(x, 330-300*q))
        g_ = int(rk.integers(0, 9)); dr.ellipse([x-s, y-s*.8, x+s, y+s*.8], fill=(19+g_, 19+g_, 42+g_, 255))
glow = np.exp(-(((xx-AX)/620)**2 + ((yy-(AY-90))/230)**2))
img += glow[..., None]*np.array([.15, .085, .04], np.float32)
acro = np.asarray(layer(rock), np.float32).copy()
warm = np.clip((acro[..., 0]-60)/120, 0, 1)[..., None]     # only what the floodlights reach
acro[..., :3] *= 1-warm*(1-np.array([.76, .73, .74], np.float32))
over(Image.fromarray(acro.astype(np.uint8)), AX-650, AY-278)
lights(1935, 2060, 1500, 1.4, 2.4, .8)

# --- the near hill: cypresses, an olive or two, and a chapel with somebody in it
near = ridge(1985, 80, .47, 14, lambda x: -120*np.exp(-((x-560)/620)**2) + 35*np.exp(-((x-2100)/500)**2) - 95*np.exp(-((x-3500)/700)**2))
land(near, '11132c', '090b1b', 160)
sil = Image.new('RGBA', (W*2, H), (0, 0, 0, 0))
fg = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(fg)
D = (13, 15, 34, 255); rt = np.random.default_rng(77)
def cypress(x, h_, lean=0):
    b_ = near[int(x)]+14; w_ = h_*.115; j_ = 0
    for i in range(int(h_)):
        u = i/h_; j_ = .7*j_+.9*rt.normal(); ww = max(.6, w_*u**.72*(1-.5*max(0, (u-.70)/.30)**2)*1.18+j_*min(1, u*4))
        cx = x+lean*(1-u); y = b_-h_+i
        dr.line([(cx-ww, y), (cx+ww, y)], fill=D)
        dr.line([(cx+ww-2.2, y), (cx+ww, y)], fill=(58, 66, 112, 255))   # the moon's side
for x, h_ in ((150, 250), (222, 330), (300, 235), (905, 300), (975, 220), (1300, 190), (1352, 250), (1960, 170), (2016, 215), (2610, 190), (3700, 260), (3772, 200)): cypress(x, h_)
gx0 = 590; gb = int(near[gx0:gx0+190].max())+8
dr.rectangle([gx0, gb-104, gx0+190, gb+20], fill=(30, 34, 68, 255))
dr.rectangle([gx0+130, gb-104, gx0+190, gb+20], fill=(62, 70, 118, 255))
dr.polygon([(gx0-10, gb-104), (gx0+95, gb-132), (gx0+200, gb-104)], fill=(44, 50, 92, 255))
dr.rectangle([gx0+52, gb-146, gx0+138, gb-116], fill=(30, 35, 70, 255)); dr.rectangle([gx0+112, gb-146, gx0+138, gb-112], fill=(66, 75, 124, 255))
dr.ellipse([gx0+88, gb-141, gx0+100, gb-119], fill=(158, 106, 66, 255))
dr.pieslice([gx0+47, gb-190, gx0+143, gb-94], 180, 360, fill=(34, 40, 80, 255))
dr.arc([gx0+47, gb-190, gx0+143, gb-94], 262, 358, fill=(150, 166, 226, 255), width=4)
dr.rectangle([gx0+93, gb-226, gx0+97, gb-188], fill=(120, 134, 194, 255)); dr.rectangle([gx0+83, gb-214, gx0+107, gb-210], fill=(120, 134, 194, 255))
dr.rounded_rectangle([gx0+30, gb-72, gx0+53, gb-34], 10, fill=(196, 134, 74, 255))
dr.ellipse([gx0+78, gb-64, gx0+112, gb-26], fill=(204, 134, 70, 255)); dr.rectangle([gx0+78, gb-45, gx0+112, gb+20], fill=(204, 134, 70, 255))
# the hill comes up in front of its foot
for q_ in range(-60, 251):
    e_ = gb+6-int(9*np.sin(np.pi*(q_+60)/310)); y0_ = max(e_, int(near[gx0+q_])+1)
    for i in range(60): fg.putpixel((gx0+q_, y0_+i), (16, 18, 42, int(255*(1-i/60))))
over(fg.filter(ImageFilter.GaussianBlur(.6)), 0, 0)
# a lamp, not a floodlight: it is for finding, not for noticing
splat(gx0+42, gb-50, 20, np.array([1, .62, .25]), .07); splat(gx0+95, gb-22, 34, np.array([1, .58, .22]), .08)

# --- finish: a vignette, and noise so that the gradients do not band
img *= (1-.20*(((xx-W/2)/(W/2))**2*.5+((yy-H/2)/(H/2))**2*.5))[..., None]
img = np.where(img > .85, .85+.15*np.tanh((img-.85)/.15), img)
img += rng.normal(0, .0045, img.shape[:2])[..., None]
out = Image.fromarray((img.clip(0, 1)*255+.5).astype(np.uint8))
out.save(os.path.join(HERE, 'wallpaper.png'))
out.save(os.path.join(HERE, 'wallpaper.jpg'), quality=90, subsampling=0)
