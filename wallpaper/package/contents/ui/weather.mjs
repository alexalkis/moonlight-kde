// The clock here is wall time, even when the stars are set to a fixed hour.
export const refresh = 15 * 60000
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
    return fresh(report, now) ? report : null
}

// Manual effects are available whenever their individual switches are on.
export const manual = { clouds: 1, cover: .35, haze: 0, drift: 1, rain: 0, snow: 0, storm: true }

// Positive across the picture is right. Wind bearings point towards the source.
export function target(report, bearing) {
    return {
        clouds: clamp(report.cover * 2), cover: report.cover, haze: report.haze,
        drift: Math.sin((report.direction - bearing) * Math.PI / 180) * report.speed / 4,
        rain: report.rain, snow: report.snow, storm: report.storm
    }
}
