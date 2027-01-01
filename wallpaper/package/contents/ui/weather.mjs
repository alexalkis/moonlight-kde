// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// The clock here is wall time, even when the stars are set to a fixed hour.
export const refresh = 15 * 60000
// After a request that failed, as when the network is not up yet: 1, 2 and 5 minutes, then the usual wait.
export function retry(failures) { return failures > 3 ? refresh : [1, 2, 5][failures - 1] * 60000 }
export const lifetime = 3 * 3600000
const clamp = x => Math.max(0, Math.min(1, x))

export function url(place, key) {
    return "https://api.openweathermap.org/data/2.5/weather?lat=" + place.lat
        + "&lon=" + place.lon + "&units=metric&appid=" + encodeURIComponent(key.trim())
}

export function fresh(report, now) {
    return report && Number.isFinite(report.time) && report.time <= now + 300000
        && now - report.time < lifetime
}

export function valid(report) {
    return ["cover", "haze", "rain", "snow"].every(k => Number.isFinite(report[k])
        && report[k] >= 0 && report[k] <= 1) && Number.isFinite(report.direction)
        && Number.isFinite(report.speed) && report.speed >= 0 && report.speed <= 30
        && typeof report.storm === "boolean"
        && ["wet", "depth"].every(k => report[k] === undefined || Number.isFinite(report[k]) && report[k] >= 0)
}

// Nobody reports what lies on the ground, so it is worked out from one report to the next:
// `wet`, 0 to 1, and `depth`, of snow in cm. `before` is the last report from the same place,
// however old. Without one, whatever falls has been falling for an hour.
export function ground(report, before) {
    const hours = before ? Math.max(0, (report.time - before.time) / 3600000) : 1
    const falling = Math.min(1, hours)          // a rate says nothing of the hours before that
    const rain = 8 * report.rain * report.rain, snow = 8 * report.snow * report.snow       // mm/h
    const warm = Math.max(0, Number.isFinite(report.temperature) ? report.temperature : report.snow > 0 ? 0 : 10)
    let depth = (before && before.depth || 0) + snow * falling             // a mm of water is a cm of snow
    const melted = Math.min(depth, .17 * warm * hours + .1 * rain * falling)
    depth -= melted
    let wet = before && before.wet || 0
    if (rain > 0) wet += falling * (3 + rain)
    else wet -= hours / (6 - .1 * Math.min(30, warm) - .15 * Math.min(10, report.speed))   // hours to dry
    if (melted > .02) wet = Math.max(wet, .6)
    return Object.assign({}, report, { wet: clamp(wet), depth: Math.min(60, depth) })
}

// Whether two reports, or none, give the same picture.
export function same(a, b) {
    return a === b || Boolean(a && b) && ["cover", "haze", "speed", "direction", "rain", "snow", "storm", "wet", "depth"]
        .every(k => (a[k] || 0) === (b[k] || 0))
}

// Retain only fields that affect the picture. Rates in mm/h can be missing
// even when the condition code reports precipitation.
export function read(data, now) {
    if (!data || !data.clouds || !Number.isFinite(data.clouds.all)
        || !Array.isArray(data.weather) || !data.weather.length || !data.weather.every(w => w)) return null
    const codes = data.weather.map(w => w.id)
    if (!codes.every(Number.isInteger)) return null
    const has = (a, b) => codes.some(c => c >= a && c <= b)
    const rate = (field, fallback) => field && Number.isFinite(field["1h"])
        ? clamp(Math.sqrt(Math.max(0, field["1h"]) / 8)) : fallback
    const wind = data.wind || {}
    const report = {
        time: data.dt * 1000,
        cover: clamp(data.clouds.all / 100),
        haze: Math.max(Number.isFinite(data.visibility) ? clamp(1 - data.visibility / 10000) : 0,
                       has(741, 741) ? .8 : has(701, 781) ? .35 : 0),
        speed: Number.isFinite(wind.speed) ? Math.min(30, Math.max(0, wind.speed)) : 0,
        direction: Number.isFinite(wind.deg) ? wind.deg : 0,
        rain: rate(data.rain, has(200, 202) || has(230, 531) || has(615, 616) ? .25 : 0),
        snow: rate(data.snow, has(600, 622) ? .3 : 0),
        storm: has(200, 232)
    }
    if (data.main && Number.isFinite(data.main.temp)) report.temperature = data.main.temp
    return fresh(report, now) ? report : null
}

// Manual effects are available whenever their individual switches are on.
export const manual = { clouds: 1, cover: .35, haze: 0, drift: 1, rain: 0, snow: 0, wet: 0, snowed: 0, storm: true }

// Positive across the picture is right. Wind bearings point towards the source.
export function target(report, bearing) {
    return {
        clouds: clamp(report.cover * 2), cover: report.cover, haze: report.haze,
        drift: Math.sin((report.direction - bearing) * Math.PI / 180) * report.speed / 4,
        rain: report.rain, snow: report.snow, storm: report.storm,
        wet: report.wet || 0, snowed: Math.sqrt(clamp((report.depth || 0) / 4))
    }
}
