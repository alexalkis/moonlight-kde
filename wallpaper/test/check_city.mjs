// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// The hours of the city run smoothly round the clock: node check_city.mjs
import { life } from '../package/contents/ui/city.mjs'
let worst = 0, before = life(-60000, 0)
for (let minute = 0; minute <= 1440; ++minute) {
    const at = life(minute * 60000, 0)
    for (const k of ['awake', 'risen', 'cars']) {
        if (!(at[k] >= 0 && at[k] <= 1)) throw `${k} is ${at[k]} at minute ${minute}`
        worst = Math.max(worst, Math.abs(at[k] - before[k]))
    }
    before = at
}
if (worst > .01) throw `a jump of ${worst} in a minute`
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)
if (!same(life(0, 7200000), life(7200000, 0)) || !same(life(-3600000, 0), life(82800000, 0))) throw 'the clock is wrong'
console.log('ok   the hours of the city, no more than', worst.toFixed(4), 'in a minute')
