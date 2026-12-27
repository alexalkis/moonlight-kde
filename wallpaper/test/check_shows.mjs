// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// What the menu of the desktop finds to play: node check_shows.mjs
import * as Astro from '../package/contents/ui/sky.mjs'
import * as Meteors from '../package/contents/ui/meteors.mjs'
const day = 86400000, when = t => new Date(t).toISOString().slice(0, 10)
const must = (is, what) => { if (!is) throw what }
// Every total eclipse of the moon till 2037 (NASA's catalogue), and who has the moon well up at the deepest.
// In Sydney it is just setting in October 2032.
const PLACES = { Athens: [37.98, 23.73], Tokyo: [35.7, 139.7], 'Los Angeles': [34, -118.2], Sydney: [-33.9, 151.2] }
const ECLIPSES = { '2028-12-31': 'Athens Tokyo Sydney', '2029-06-26': 'Los Angeles', '2029-12-20': 'Athens',
    '2032-04-25': 'Tokyo Sydney', '2032-10-18': 'Athens Tokyo', '2033-04-14': 'Athens Tokyo Sydney',
    '2033-10-08': 'Tokyo Los Angeles Sydney', '2036-02-11': 'Athens', '2036-08-07': 'Athens' }
for (const [place, [lat, lon]] of Object.entries(PLACES)) {
    let now = Date.UTC(2026, 11, 27)
    for (const date of Object.keys(ECLIPSES).filter(d => ECLIPSES[d].includes(place))) {
        const next = Astro.nextEclipse(now, lat, lon)
        must(when(next.deepest) === date, `${place}: ${when(next.deepest)} and not ${date}`)
        must(Astro.lunarEclipse(next.from).blood === 0 && Astro.lunarEclipse(next.to).blood === 0, `${date} is cut off`)
        must(when(Astro.nextEclipse(next.deepest, lat, lon).deepest) === date, `${date} is over too soon`)
        now = next.to
    }
}
// On New Year's Eve 2028 the moon rises over Athens a minute before the shadow reaches it, and
// sets over Sydney in the morning.
const clock = (t, hours) => new Date(t + hours * day / 24).toISOString().slice(11, 16)
const athens = Astro.nextEclipse(Date.UTC(2028, 11, 1), ...PLACES.Athens), sydney = Astro.nextEclipse(Date.UTC(2028, 11, 1), ...PLACES.Sydney)
must(clock(athens.rises, 2) === '17:06' && !athens.sets, 'moonrise over Athens at ' + clock(athens.rises, 2))
must(clock(sydney.sets, 11) === '05:57' && !sydney.rises, 'moonset over Sydney at ' + clock(sydney.sets, 11))
const shower = (date, lat, lon, hours) =>
    Meteors.showerNight(Date.parse(date + 'T12:00Z'), hours * day / 24, t => Astro.view(t, lat, lon, 0))
must(shower('2026-12-10', 38, 24, 2).name === 'Geminids' && shower('2027-08-10', 38, 24, 3).name === 'Perseids', 'no shower')
must(!shower('2026-12-27', 38, 24, 2) && !shower('2026-07-20', 38, 24, 3), 'a shower out of season')
must(!shower('2027-08-10', -53, -71, -3), 'the Perseids from Patagonia')
for (const hours of [-11, 2, 13]) {
    const night = shower('2026-12-12', 38, hours * 15, hours)
    must(new Date(night.from + hours * day / 24).getUTCHours() === 21, 'not at nine')
    for (let t = night.from; t <= night.to; t += day / 96)
        must(t < night.from + day / 24 || Meteors.shower(t, Astro.view(t, 38, hours * 15, 180)), 'no radiant at ' + new Date(t).toISOString())
}
console.log('ok   eclipses for', Object.keys(PLACES).length, 'places, and both showers')
