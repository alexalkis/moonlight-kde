// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// Run with node. The shower direction is checked against an independent
// measurement of angular separation at the two ends of each track.
import assert from 'node:assert/strict'
import { shower, track } from '../package/contents/ui/meteors.mjs'
import { view } from '../package/contents/ui/sky.mjs'

const athens = time => view(time, 37.98, 23.73, 90)
const august = Date.parse('2026-08-13T01:00Z')
const december = Date.parse('2026-12-14T01:00Z')
const south = view(august, -75, 0, 0)
assert.equal(shower(august, south), null)
assert.equal(shower(Date.parse('2026-10-13T01:00Z'), athens(august)), null)

function alignment(x, y, [a, b, c]) {
    const u = (x - 1920) / 2716, v = (1720 - y) / 2716, r2 = u*u + v*v
    return (2*u*a + 2*v*b + c*(1 - r2)) / (1 + r2)
}

let seed = 42
const random = () => (seed = (1664525 * seed + 1013904223) >>> 0) / 4294967296
for (const date of [null, august, december]) {
    const radiant = date && shower(date, athens(date))
    if (date) assert.ok(radiant && radiant[1] > 0)
    for (const [left, top, width] of [[0, 0, 3840], [-1920, 0, 7680], [2321, -540, 1519]]) {
        let visible = 0
        for (let i = 0; i < 500; ++i) {
            const path = track(left, top, width, radiant, random)
            if (!path) continue
            ++visible
            const [x, y, dx, dy] = path
            for (const t of [0, .25, .5, .75, 1]) {
                const px = x + t*dx, py = y + t*dy
                assert.ok(px > left && px < left + width && py > top && py < 1360)
                assert.ok(Math.hypot(px - (left + width - 340), py - (top + 330)) > 145)
            }
            if (radiant) assert.ok(alignment(x, y, radiant) > alignment(x + dx, y + dy, radiant))
            else assert.ok(dy > 0)
        }
        assert.ok(visible > 250)
    }
}
console.log('ok   sporadic meteors and both showers, landscape, ultrawide and portrait')
