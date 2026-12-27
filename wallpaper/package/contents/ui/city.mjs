// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// The hours of a city: how many windows are still lit from the evening, how many are lit
// again in the morning, and how many cars there are. 1 is all of them.
const day = [[0, .62, 0, .45], [1, .36, 0, .28], [2, .20, 0, .16], [3, .11, 0, .09], [4, .06, 0, .06], [5, .04, .06, .12],
             [6, .02, .22, .45], [7, 0, .48, .9], [8.5, 0, .62, 1], [15, 0, .55, .9], [18, .80, .30, 1], [20, .97, 0, .95],
             [22, 1, 0, .8], [23, .86, 0, .62], [24, .62, 0, .45]]

// `now` in ms, UTC; `ahead` is how far the city's clock is ahead of that.
export function life(now, ahead) {
    const hour = (((now + ahead) / 3600000) % 24 + 24) % 24
    const i = day.findIndex(d => hour < d[0]), a = day[i - 1], b = day[i], f = (hour - a[0]) / (b[0] - a[0])
    const at = k => a[k] + (b[k] - a[k]) * f
    return { awake: at(1), risen: at(2), cars: at(3) }
}
