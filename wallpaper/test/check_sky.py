#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Holds sky.mjs against astropy, which shares nothing with it: the stars, the planets and
the moon's phase, for several dates and places. Needs node and python3-astropy; no network."""
import json, math, os, subprocess, sys, warnings
import numpy as np
warnings.filterwarnings('ignore')
from astropy.utils import iers
iers.conf.auto_download = False
iers.conf.auto_max_age = None
import astropy.units as u
from astropy.coordinates import AltAz, EarthLocation, SkyCoord, get_body
from astropy.time import Time

HERE = os.path.dirname(os.path.abspath(__file__))
SKY = os.path.join(HERE, '../package/contents/ui/sky.mjs')
DATES = ['2026-12-24T19:00', '2027-01-07T19:00', '2027-06-27T22:00', '2028-02-29T03:30', '2030-09-12T12:00',
         '2035-03-28T23:59', '2040-07-01T00:00', '2049-11-05T17:45', '2001-05-05T05:05']
PLACES = {'Athens': (37.98, 23.73), 'Sydney': (-33.87, 151.21), 'Quito': (-.18, -78.47), 'Tromso': (69.65, 18.96),
          'Honolulu': (21.31, -157.86), 'Ushuaia': (-54.8, -68.3)}
STARS = {'Sirius': (101.2872, -16.7161), 'Vega': (279.2347, 38.7837), 'Polaris': (37.9546, 89.2641),
         'Betelgeuse': (88.7929, 7.4071), 'Acrux': (186.6496, -63.0991), 'Canopus': (95.9880, -52.6957)}
LOOKING = [90, 180, 270, 0, 78]         # as in config.qml, and the mock-up's
NAMES = ['mercury', 'venus', 'mars', 'jupiter', 'saturn']

times = [Time(d) for d in DATES]
ask = [round(t.unix * 1000) for t in times]
out = json.loads(subprocess.run(['node', '--input-type=module', '-e', f'''
import * as S from {json.dumps(os.path.realpath(SKY))};
const q = {json.dumps(ask)}, places = {json.dumps(list(PLACES.values()))};
console.log(JSON.stringify(q.map(ms => ({{ planets: S.planets(ms), lit: S.moonLit(S.moonAge(ms)), age: S.moonAge(ms),
    views: places.map(([lat, lon]) => {json.dumps(LOOKING)}.map(a => S.view(ms, lat, lon, a))) }}))));
'''], capture_output=True, text=True, check=True).stdout)

worst = {}
def note(what, value, limit, where):
    if value > worst.get(what, (-1,))[0]: worst[what] = (value, limit, where)

def unit(ra, dec):
    ra, dec = math.radians(ra), math.radians(dec)
    return np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])

def angle(a, b): return math.degrees(math.atan2(np.linalg.norm(np.cross(a, b)), a @ b))

for t, r, name in zip(times, out, DATES):
    sun, moon = get_body('sun', t), get_body('moon', t)
    s = sun.cartesian.xyz.to(u.km).value; m = moon.cartesian.xyz.to(u.km).value
    phase = angle(s - m, -m)                               # as seen from the earth's centre
    note('moon, share lit', abs(r['lit'] - (1 + math.cos(math.radians(phase))) / 2), .01, name)
    ahead = moon.geocentrictrueecliptic.lon.deg - sun.geocentrictrueecliptic.lon.deg
    note('moon, ahead of the sun', abs((r['age'] - ahead + 180) % 360 - 180), .5, name)
    for i, p in enumerate(NAMES):
        b = get_body(p, t)
        note(p, angle(np.array(r['planets'][i][:3]), unit(b.ra.deg, b.dec.deg)), .15, name)
    for views, (place, (lat, lon)) in zip(r['views'], PLACES.items()):
        frame = AltAz(obstime=t, location=EarthLocation(lat=lat * u.deg, lon=lon * u.deg))
        for star, (ra, dec) in STARS.items():
            q = SkyCoord(ra * u.deg, dec * u.deg).transform_to(frame)
            for v, looking in zip(views, LOOKING):
                axes = np.array([v['right'], v['up'], v['ahead']])
                note('view, not square', np.abs(axes @ axes.T - np.eye(3)).max(), 1e-9, name)
                alt, az = q.alt.rad, q.az.rad - math.radians(looking)
                truth = np.array([math.cos(alt) * math.sin(az), math.sin(alt), math.cos(alt) * math.cos(az)])
                note('stars', angle(axes @ unit(ra, dec), truth), .03, f'{star}, {place}, {name}, looking {looking}')

ECLIPSES = [
    ('2025-03-14T06:58', 'total'),
    ('2025-09-07T18:11', 'total'),
    ('2025-09-07T17:00', 'partial'),
    ('2026-03-03T11:33', 'total'),
    ('2026-08-28T04:13', 'deep'),
    ('2027-02-20T23:13', 'penumbral'),
    ('2028-12-31T16:52', 'total'),
    ('2026-12-24T01:28', 'none'),
]
ec_times = [Time(d) for d, _ in ECLIPSES]
ec_ask = [round(t.unix * 1000) for t in ec_times]
ec_out = json.loads(subprocess.run(['node', '--input-type=module', '-e', f'''
import * as S from {json.dumps(os.path.realpath(SKY))};
console.log(JSON.stringify({json.dumps(ec_ask)}.map(ms => S.lunarEclipse(ms))));
'''], capture_output=True, text=True, check=True).stdout)
for (name, kind), t, r in zip(ECLIPSES, ec_times, ec_out):
    sun, moon = get_body('sun', t), get_body('moon', t)
    s_ec, m_ec = sun.geocentrictrueecliptic, moon.geocentrictrueecliptic
    dlon = ((m_ec.lon.deg - s_ec.lon.deg) % 360) - 180
    mlat = m_ec.lat.deg
    rm = math.degrees(math.asin(1737.4 / m_ec.distance.km))
    tx, ty = -dlon * math.cos(math.radians(mlat)) / rm, -mlat / rm
    if kind == 'none':
        assert r['dim'] == 0 and r['blood'] == 0, f'false eclipse on {name}: {r}'
    else:
        note('lunar eclipse shadow', math.hypot(r['x'] - tx, r['y'] - ty) * rm, .05, name)
        if kind == 'total': assert r['blood'] > .99 and r['dim'] > .99, f'expected total on {name}: {r}'
        elif kind == 'partial': assert .2 < r['blood'] < .8, f'expected partial on {name}: {r}'
        elif kind == 'deep': assert .85 < r['blood'] < 1.0, f'expected deep partial on {name}: {r}'
        elif kind == 'penumbral': assert r['dim'] > .1 and r['blood'] == 0, f'expected penumbral on {name}: {r}'

# The eclipses offered to a place: the moon is really above its horizon.
seen = [(lat, lon) for lat, lon in ((37.98, 23.73), (35.7, 139.7), (34, -118.2), (-33.9, 151.2))]
found = json.loads(subprocess.run(['node', '--input-type=module', '-e', f'''
import * as S from {json.dumps(os.path.realpath(SKY))};
console.log(JSON.stringify({json.dumps(seen)}.map(([lat, lon]) => {{
    const all = []; let now = Date.UTC(2026, 11, 27);
    for (let i = 0; i < 4; ++i) {{ const e = S.nextEclipse(now, lat, lon); all.push(e.deepest); now = e.to; }}
    return all;
}})));
'''], capture_output=True, text=True, check=True).stdout)
for (lat, lon), all_ in zip(seen, found):
    here = EarthLocation(lat=lat * u.deg, lon=lon * u.deg)
    for ms in all_:
        t = Time(ms / 1000, format='unix')
        up = get_body('moon', t, here).transform_to(AltAz(obstime=t, location=here)).alt.deg
        assert up > 1, f'an eclipse below the horizon at {lat}, {lon}, {t.isot}: {up}'

# Where the moon really stands, as the clock of an eclipse says; and when it rises and sets.
spots = [(lat, lon, 1798700000000 + i * 7919 * 86400 * 41) for i in range(20) for lat, lon in seen]
got = json.loads(subprocess.run(['node', '--input-type=module', '-e', f'''
import * as S from {json.dumps(os.path.realpath(SKY))};
console.log(JSON.stringify([{json.dumps(spots)}.map(([lat, lon, ms]) => S.moonPlace(ms, lat, lon)),
    {json.dumps(seen)}.map(([lat, lon]) => S.nextEclipse(Date.UTC(2026, 11, 27), lat, lon))]));
'''], capture_output=True, text=True, check=True).stdout)
def moon(lat, lon, ms, air):
    t, here = Time(ms / 1000, format='unix'), EarthLocation(lat=lat * u.deg, lon=lon * u.deg)
    frame = AltAz(obstime=t, location=here, pressure=1010 * u.hPa * air, temperature=10 * u.deg_C, obswl=.55 * u.um)
    return get_body('moon', t, here).transform_to(frame)
for (lat, lon, ms), m in zip(spots, got[0]):
    real = moon(lat, lon, ms, 0)
    if real.alt.deg < 5: continue           # lower down astropy's air bends light too little
    real = moon(lat, lon, ms, 1)
    note('moon, height', abs(m['height'] - real.alt.deg), .1, f'{lat}, {lon}, {ms}')
    note('moon, direction', abs((m['azimuth'] - real.az.deg + 180) % 360 - 180) * math.cos(real.alt.rad), .1, f'{lat}, {lon}, {ms}')
for (lat, lon), e in zip(seen, got[1]):
    for edge in ('rises', 'sets'):
        if e[edge]:                         # its rim, lifted by the air: 0.83 in all
            note('moonrise, moonset', abs(moon(lat, lon, e[edge], 0).alt.deg + .83), .3, f'{edge}, {lat}, {lon}')

bad = False
for what, (value, limit, where) in worst.items():
    bad |= value > limit
    print(f"{'FAIL' if value > limit else 'ok  '} {what:24} at worst {value:.4f} (limit {limit}): {where}")
print(len(DATES), 'dates,', len(PLACES), 'places,', len(STARS), 'stars,', len(ECLIPSES), 'eclipses')
sys.exit(int(bad))
