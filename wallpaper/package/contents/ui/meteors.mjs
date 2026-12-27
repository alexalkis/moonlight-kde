// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// Nominal peak dates and radiants (J2000 degrees), IMO calendar, table 5:
// https://www.imo.net/files/meteor-shower/cal2026.pdf#page=25
// An impression of the showers, not a forecast of individual meteors.
export function shower(now, view) {
    const date = new Date(now)
    const month = date.getUTCMonth()
    if (month !== 7 && month !== 11) return null
    const august = month === 7
    if (Math.abs(date.getUTCDate() - (august ? 13 : 14)) > 2) return null
    const ra = (august ? 48 : 112) * Math.PI / 180
    const dec = (august ? 58 : 33) * Math.PI / 180
    const project = axis => Math.cos(dec) * (axis[0] * Math.cos(ra) + axis[1] * Math.sin(ra)) + axis[2] * Math.sin(dec)
    const up = project(view.up)
    return up > 0 ? [project(view.right), up, project(view.ahead)] : null
}

// The best night of a shower that is a week away at most, to play: from nine in the evening
// to five by the clock of the place, which is `ahead` of UTC by so many ms. Null at other
// times of the year, and where its radiant does not rise that night.
export function showerNight(now, ahead, viewAt) {
    const day = 86400000, year = new Date(now + ahead).getUTCFullYear()
    for (const [name, month, date] of [["Perseids", 7, 13], ["Geminids", 11, 14]]) {
        const morning = Date.UTC(year, month, date) - ahead
        if (Math.abs(now - morning) > 7 * day) continue
        const from = morning - day / 8, to = morning + day * 5 / 24
        if (shower(to, viewAt(to))) return { from, to, seconds: 20, name }
    }
    return null
}

// A short straight track in the same 3840 × 2160 coordinates as sky.frag.
// Keep both ends inside the visible sky, clear of the moon and the hills.
export function track(left, top, width, radiant, random = Math.random) {
    const right = left + width
    const span = Math.min(width, 1360 - top)
    const length = span * (.24 + .21 * random())
    const margin = length / 2 + span * .04
    const x = left + margin + random() * (width - 2 * margin)
    const y = top + margin + random() * (1360 - top - 2 * margin)
    let angle = .25 + random() * .82
    if (random() < .5) angle = Math.PI - angle
    if (radiant) {
        // Tangent pointing away from the radiant under stereographic projection.
        const u = (x - 1920) / 2716, v = (1720 - y) / 2716
        const [a, b, c] = radiant
        const k = 2 * (u * a + v * b + c) / (1 + u * u + v * v)
        angle = Math.atan2(b - v * k, u * k - a)
    }
    const dx = length * Math.cos(angle), dy = length * Math.sin(angle)
    const clear = Math.hypot(x - (right - 340), y - (top + 330)) > length / 2 + 145
    return clear ? [x - dx / 2, y - dy / 2, dx, dy] : null
}
