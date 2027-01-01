// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// Where everything in the sky is, for a moment and a place. Nothing here knows about QML,
// so test/check_sky.py can run it in node and hold it against astropy.
// Moments are milliseconds since 1970, UTC; angles are degrees unless they say otherwise.

const RAD = Math.PI / 180;
const { sin, cos, sqrt, atan2 } = Math;

const daysSince2000 = ms => ms / 86400000 - 10957.5;
const wrap = d => ((d % 360) + 360) % 360;

function turnZ(v, a) { const c = cos(a), s = sin(a); return [v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]]; }
function turnY(v, a) { const c = cos(a), s = sin(a); return [v[0] * c - v[2] * s, v[1], v[0] * s + v[2] * c]; }

// A direction by the equator of the day, as one by the equator of 2000, which is what the
// catalogue uses. They part by a degree in 72 years. (IAU 1976, Meeus chapter 21.)
function toJ2000(v, ms) {
    const t = daysSince2000(ms) / 36525, sec = RAD / 3600;
    const zeta = (2306.2181 * t + 0.30188 * t * t) * sec;
    const z = (2306.2181 * t + 1.09468 * t * t) * sec;
    const theta = (2004.3109 * t - 0.42665 * t * t) * sec;
    return turnZ(turnY(turnZ(v, -z), -theta), -zeta);
}

// The right ascension on the meridian of a place.
export function sidereal(ms, lon) {
    const d = daysSince2000(ms), t = d / 36525;
    return wrap(280.46061837 + 360.98564736629 * d + 0.000387933 * t * t + lon);
}

// Three directions as seen from a place, in the catalogue's coordinates: to the right of
// somebody looking at that azimuth, straight up, and ahead of them on the horizon.
export function view(ms, lat, lon, azimuth) {
    const f = lat * RAD, a = azimuth * RAD, lst = sidereal(ms, lon) * RAD;
    const place = (north, east, up) =>
        toJ2000(turnZ([cos(f) * up - sin(f) * north, east, cos(f) * north + sin(f) * up], lst), ms);
    return { right: place(-sin(a), cos(a), 0), up: place(0, 0, 1), ahead: place(cos(a), sin(a), 0) };
}

// How far the moon is ahead of the sun: 0 new, 180 full, under 180 while it grows.
// (Meeus chapter 48.)
export function moonAge(ms) {
    const t = daysSince2000(ms) / 36525;
    const mean = 297.8501921 + 445267.1114034 * t, d = mean * RAD;
    const sun = (357.5291092 + 35999.0502909 * t) * RAD, m = (134.9633964 + 477198.8675055 * t) * RAD;
    return wrap(mean + 6.289 * sin(m) - 2.100 * sin(sun) + 1.274 * sin(2 * d - m) + 0.658 * sin(2 * d) +
                0.214 * sin(2 * m) + 0.110 * sin(d));
}

export function moonLit(age) { return (1 - cos(age * RAD)) / 2; }

// Fraction of a unit circle covered by a circle of radius R at distance d.
function discOverlap(d, R) {
    if (d >= R + 1) return 0;
    if (d <= R - 1) return 1;
    const a1 = Math.acos(Math.max(-1, Math.min(1, (d * d + 1 - R * R) / (2 * d))));
    const a2 = Math.acos(Math.max(-1, Math.min(1, (d * d + R * R - 1) / (2 * d * R))));
    const k = Math.max(0, (-d + 1 + R) * (d + 1 - R) * (d - 1 + R) * (d + 1 + R));
    return (a1 + R * R * a2 - 0.5 * sqrt(k)) / Math.PI;
}

// The moon's longitude and latitude by the ecliptic of the day, its distance in km, and the
// sun's anomaly, at `t` centuries since 2000. (Meeus chapter 47, the larger terms.)
function moonOrbit(t) {
    const t2 = t * t;
    const D = wrap(297.8501921 + 445267.1114034 * t - 0.0018819 * t2) * RAD;
    const Lp = 218.3164477 + 481267.88123421 * t - 0.0015786 * t2;
    const M = wrap(357.5291092 + 35999.0502909 * t - 0.0001536 * t2) * RAD;
    const Mp = wrap(134.9633964 + 477198.8675055 * t + 0.0087414 * t2) * RAD;
    const F = wrap(93.2720950 + 483202.0175233 * t - 0.0036539 * t2) * RAD;
    const E = 1 - 0.002516 * t - 0.0000074 * t2;

    const moonLon = Lp
        + 6.288774 * sin(Mp) + 1.274027 * sin(2 * D - Mp) + 0.658314 * sin(2 * D)
        + 0.213618 * sin(2 * Mp) - 0.185116 * E * sin(M) - 0.114332 * sin(2 * F)
        + 0.058793 * sin(2 * D - 2 * Mp) + 0.057066 * E * sin(2 * D - M - Mp)
        + 0.053322 * sin(2 * D + Mp) + 0.045758 * E * sin(2 * D - M)
        - 0.040923 * E * sin(M - Mp) - 0.034720 * sin(D) - 0.030383 * E * sin(M + Mp)
        + 0.015327 * sin(2 * D - 2 * F) - 0.012528 * sin(Mp + 2 * F) + 0.010980 * sin(Mp - 2 * F)
        + 0.010675 * sin(4 * D - Mp) + 0.010034 * sin(3 * Mp);
    const moonLat = 5.128122 * sin(F) + 0.280602 * sin(Mp + F) + 0.277693 * sin(Mp - F)
        + 0.173237 * sin(2 * D - F) + 0.055413 * sin(2 * D - Mp + F) + 0.046271 * sin(2 * D - Mp - F)
        + 0.032573 * sin(2 * D + F) + 0.017198 * sin(2 * Mp + F) + 0.009266 * sin(2 * D + Mp - F)
        + 0.008822 * sin(2 * Mp - F) + 0.008216 * E * sin(2 * D - M - F) + 0.004324 * sin(2 * D - 2 * Mp - F);
    const dist = 385000.56 - 20905.355 * cos(Mp) - 3699.111 * cos(2 * D - Mp)
        - 2955.968 * cos(2 * D) - 569.925 * cos(2 * Mp) + 246.158 * cos(2 * D - 2 * Mp)
        - 152.138 * E * cos(2 * D - M - Mp);
    return { moonLon, moonLat, dist, M };
}

// Earth's umbra and penumbra relative to the moon, in lunar radii (east +x, north +y).
// Meeus chapters 25 and 47; accurate to ~0.02° in elongation and latitude.
export function lunarEclipse(ms) {
    const t = (daysSince2000(ms) + 69.2 / 86400) / 36525, t2 = t * t;
    const D = wrap(297.8501921 + 445267.1114034 * t - 0.0018819 * t2) * RAD;
    if (Math.abs(wrap(D / RAD - 180 + 180) - 180) > 10)
        return { x: 99, y: 99, umbra: 2.65, penumbra: 4.7, dim: 0, blood: 0 };
    const { moonLon, moonLat, dist, M } = moonOrbit(t);
    const sunLon = 280.46646 + 36000.76983 * t + 0.0003032 * t2
        + (1.914602 - 0.004817 * t) * sin(M) + 0.019993 * sin(2 * M) + 0.000289 * sin(3 * M);
    const rm = Math.asin(1737.4 / dist) / RAD;
    const pm = Math.asin(6378.14 / dist) / RAD;
    const rs = 0.266564 * (1 + 0.016708 * cos(M));
    const ps = 0.002442;
    const umbra = 1.02 * (pm + ps - rs) / rm;
    const penumbra = 1.02 * (pm + ps + rs) / rm;

    const dLon = wrap(moonLon - sunLon) - 180;
    const x = -dLon * cos(moonLat * RAD) / rm;
    const y = -moonLat / rm;
    const sep = Math.hypot(x, y);
    if (sep >= penumbra + 1.05) return { x: 99, y: 99, umbra, penumbra, dim: 0, blood: 0 };
    const uCov = discOverlap(sep, umbra);
    const pCov = discOverlap(sep, penumbra);
    const dim = Math.min(1, 0.20 * pCov + 0.80 * uCov);
    return { x, y, umbra, penumbra, dim, blood: uCov };
}

// Where the moon really stands over a place: how high, as it looks from there and through the
// air, and in which direction. Its rim is on the horizon at -0.27.
export function moonPlace(ms, lat, lon) {
    const t = daysSince2000(ms) / 36525, { moonLon, moonLat, dist } = moonOrbit(t + 69.2 / 86400 / 36525);
    const l = moonLon * RAD, b = moonLat * RAD, e = (23.43929 - 0.01300 * t) * RAD, f = lat * RAD;
    const x = cos(b) * cos(l), y = cos(b) * sin(l) * cos(e) - sin(b) * sin(e), z = cos(b) * sin(l) * sin(e) + sin(b) * cos(e);
    const [south, east] = turnZ([x, y, 0], -sidereal(ms, lon) * RAD);      // on the equator: to the meridian, and east of it
    const up = cos(f) * south + sin(f) * z, north = cos(f) * z - sin(f) * south;
    const near = atan2(up - 6378.14 / dist, Math.hypot(north, east)) / RAD;
    const air = near > -2 ? 1.02 / 60 / Math.tan((near + 10.3 / (near + 5.11)) * RAD) : 0;
    return { height: near + air, azimuth: wrap(atan2(east, north) / RAD) };
}

// Only everyday skies follow the local horizon. As the disc rises, slide the
// shadow in from first contact over one lunar diameter. Recompute the light
// from that same shadow so the land, moon and stars change together.
export function localEclipse(ms, lat, lon) {
    const e = lunarEclipse(ms);
    if (e.x === 99) return e;
    const height = moonPlace(ms, lat, lon).height;
    if (height >= 0.27) return e;
    if (height <= -0.27) return { umbra: e.umbra, penumbra: e.penumbra, x: 99, y: 99, dim: 0, blood: 0 };
    const t = (height + 0.27) / 0.54;
    const distance = Math.hypot(e.x, e.y);
    const edge = e.penumbra + 1.05;
    const sep = edge + (distance - edge) * t * t * (3 - 2 * t);
    const angle = Math.atan2(e.y, e.x);
    const blood = discOverlap(sep, e.umbra);
    return { umbra: e.umbra, penumbra: e.penumbra, x: sep * Math.cos(angle), y: sep * Math.sin(angle), blood,
             dim: 0.2 * discOverlap(sep, e.penumbra) + 0.8 * blood };
}

// The next total eclipse of the moon that a place sees at its deepest, with some time around
// it, to play.
export function nextEclipse(now, lat, lon) {
    const day = 86400000, minute = 60000;
    let full = now - day / 4;
    for (let moons = 0; moons < 400; ++moons) {
        full += wrap(180 - moonAge(full)) / 360 * 29.530589 * day;
        for (let i = 0; i < 3; ++i) full += (wrap(360 - moonAge(full)) - 180) / 360 * 29.530589 * day;
        let deepest = 0, near = 9;
        for (let t = full - 180 * minute; t <= full + 180 * minute; t += 2 * minute) {
            const e = lunarEclipse(t), away = Math.hypot(e.x, e.y);
            if (e.blood > 0.999 && away < near) { near = away; deepest = t; }
        }
        if (deepest && deepest + 120 * minute > now) {
            if (moonPlace(deepest, lat, lon).height > 2) {
                const from = deepest - 135 * minute, to = deepest + 135 * minute;
                // It may rise or set on the way.
                const up = ms => moonPlace(ms, lat, lon).height > -0.27;
                let rises = 0, sets = 0;
                for (let t = from; t < to; t += minute) {
                    if (!up(t) && up(t + minute)) rises = t + minute;
                    if (up(t) && !up(t + minute)) sets = t + minute;
                }
                return { from, to, seconds: 15, deepest, rises, sets };
            }
        }
        full += 20 * day;
    }
    return null;
}

// How far the moon's north leans to the left: as when it rises, looking east; as when it
// sets, looking west; upright to the south and north, or upside down south of the equator;
// and between these by degrees.
export function moonLean(lat, azimuth) {
    const side = sin(azimuth * RAD);
    return lat < 0 ? (side < 0 ? -180 : 180) - side * (80 + lat) : side * (100 - lat);
}

// Kepler's elements at J2000 and what they gain in a century (JPL, Standish, 1800-2050):
// a, e, inclination, mean longitude, longitude of perihelion, of the ascending node.
const EARTH = [1.00000261, 0.00000562, 0.01671123, -0.00004392, -0.00001531, -0.01294668,
               100.46457166, 35999.37244981, 102.93768193, 0.32327364, 0, 0];
const PLANETS = [
    [0.38709927, 0.00000037, 0.20563593, 0.00001906, 7.00497902, -0.00594749,
     252.25032350, 149472.67411175, 77.45779628, 0.16047689, 48.33076593, -0.12534081],
    [0.72333566, 0.00000390, 0.00677672, -0.00004107, 3.39467605, -0.00078890,
     181.97909950, 58517.81538729, 131.60246718, 0.00268329, 76.67984255, -0.27769418],
    [1.52371034, 0.00001847, 0.09339410, 0.00007882, 1.84969142, -0.00813131,
     -4.55343205, 19140.30268499, -23.94362959, 0.44441088, 49.55953891, -0.29257343],
    [5.20288700, -0.00011607, 0.04838624, -0.00013253, 1.30439695, -0.00183714,
     34.39644051, 3034.74612775, 14.72847983, 0.21252668, 100.47390909, 0.20469106],
    [9.53667594, -0.00125060, 0.05386179, -0.00050991, 2.48599187, 0.00193609,
     49.95424423, 1222.49362201, 92.59887831, -0.41897216, 113.66242448, -0.28867794]];
const OBLIQUITY = 23.43928 * RAD;

function fromSun(el, t) {
    const [a, e, inc, l, w, om] = [0, 2, 4, 6, 8, 10].map(i => el[i] + el[i + 1] * t);
    const mean = (wrap(l - w + 180) - 180) * RAD;
    let x = mean + e * sin(mean);
    for (let i = 0; i < 6; ++i) x -= (x - e * sin(x) - mean) / (1 - e * cos(x));
    const p = a * (cos(x) - e), q = a * sqrt(1 - e * e) * sin(x);
    const cw = cos((w - om) * RAD), sw = sin((w - om) * RAD), co = cos(om * RAD), so = sin(om * RAD);
    const ci = cos(inc * RAD), si = sin(inc * RAD);
    return [(cw * co - sw * so * ci) * p + (-sw * co - cw * so * ci) * q,
            (cw * so + sw * co * ci) * p + (-sw * so + cw * co * ci) * q, sw * si * p + cw * si * q];
}

const size = v => sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);

// Mercury to Saturn: [x, y, z, magnitude], in the catalogue's coordinates.
export function planets(ms) {
    const t = daysSince2000(ms) / 36525, earth = fromSun(EARTH, t), R = size(earth);
    return PLANETS.map((el, i) => {
        let sun, v, far = 0;
        for (let pass = 0; pass < 2; ++pass) {      // where it was when the light left it
            sun = fromSun(el, t - far * 0.0057755183 / 36525);
            v = [sun[0] - earth[0], sun[1] - earth[1], sun[2] - earth[2]];
            far = size(v);
        }
        const r = size(sun), ce = cos(OBLIQUITY), se = sin(OBLIQUITY);
        const at = [v[0] / far, (v[1] * ce - v[2] * se) / far, (v[1] * se + v[2] * ce) / far];
        const p = Math.acos(Math.max(-1, Math.min(1, (r * r + far * far - R * R) / (2 * r * far)))) / RAD;
        const tilt = Math.abs(at[0] * 0.08542 + at[1] * 0.07323 + at[2] * 0.99364);     // of Saturn's rings
        const magnitude = 5 * Math.log10(r * far) + [      // Meeus chapter 41
            -0.42 + 0.0380 * p - 0.000273 * p * p + 0.000002 * p * p * p,
            -4.40 + 0.0009 * p + 0.000239 * p * p - 0.00000065 * p * p * p,
            -1.52 + 0.016 * p, -9.40 + 0.005 * p, -8.88 + 0.044 * p - 2.60 * tilt + 1.25 * tilt * tilt][i];
        return [at[0], at[1], at[2], magnitude];
    });
}

// How to turn the sky from the moment last seen to now: where to begin, and for how long, in
// ms. Null if it is not worth it. The stars are back where they were after a sidereal day, so
// whole days are left out: the sky never goes round more than once.
export function catchUp(shown, now) {
    const gone = now - shown;
    if (!(gone >= 600000)) return null;
    const turn = gone % 86164090.5;
    return turn < 600000 ? null : { from: now - turn, duration: 1800 + turn / 3600000 * 120 };
}

// The moment to show. `offset` is how far the place's clock is ahead of UTC, in ms.
export function moment(now, realTime, hour, offset) {
    if (realTime) return now;
    const there = new Date(now + offset);
    return Date.UTC(there.getUTCFullYear(), there.getUTCMonth(), there.getUTCDate(), hour) - offset;
}
