// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtTest
import QtCore
import "../../dist/share/plasma/wallpapers/moonlight.sky/contents/ui" as Wallpaper
import "../../dist/share/plasma/wallpapers/moonlight.sky/contents/ui/weather.mjs" as Weather

Item {
    Wallpaper.Weather {
        id: feed
        place: ({lat: 37.98, lon: 23.73})
        apiKey: ""
        paused: true
        cacheFile: StandardPaths.writableLocation(StandardPaths.TempLocation) + "/moonlight-test-" + Date.now() + ".ini"
    }
    TestCase {
        name: "Weather"
        when: windowShown
        function sample() {
            return {dt: Math.floor(Date.now() / 1000), weather: [{id: 201}], clouds: {all: 86},
                    visibility: 3500, rain: {"1h": 2}, wind: {speed: 8, deg: 90}}
        }

        function test_same() {
            const report = Weather.read(sample(), Date.now())
            verify(Weather.same(null, null) && !Weather.same(null, report) && !Weather.same(report, null))
            verify(Weather.same(report, Object.assign({}, report, {time: report.time + 900000, wet: 0})))
            verify(!Weather.same(report, Object.assign({}, report, {cover: .2})))
            verify(!Weather.same(report, Object.assign({}, report, {depth: 1})))
        }
        function test_conditions() {
            const now = Date.now()
            const data = sample()
            const report = Weather.read(data, now)
            compare(report.cover, .86)
            compare(report.haze, .65)
            compare(report.rain, .5)
            verify(report.storm)
            compare(Weather.target(report, 0).drift, 2)
            compare(Weather.target(report, 180).drift, -2)
            verify(!Weather.fresh(report, report.time + 10800000))
            verify(Weather.fresh(report, report.time + 10799999))
            data.weather = [{id: 601}]
            delete data.rain
            verify(Weather.read(data, now).snow > 0)
            data.weather = [{id: 741}]
            data.visibility = 10000
            verify(Weather.read(data, now).haze >= .8)
            data.weather = [{id: 800}]
            data.clouds.all = 0
            const clear = Weather.target(Weather.read(data, now), 0)
            compare(clear.clouds, 0)
            verify(!clear.storm)
            compare(Weather.read({}, now), null)
        }

        function test_ground() {
            const hour = 3600000
            const at = (h, more) => Object.assign({time: h * hour, rain: 0, snow: 0, speed: 3, temperature: 10}, more)
            // Rain wets it within the hour, and it takes some hours to dry.
            let g = Weather.ground(at(0, {rain: .3}), null)
            compare(g.wet, 1)
            g = Weather.ground(at(1), g)
            verify(g.wet > .5 && g.wet < 1)
            compare(Weather.ground(at(1), g).wet, g.wet)       // the same report again changes nothing
            for (let h = 2; h < 8; ++h) g = Weather.ground(at(h), g)
            compare(g.wet, 0)
            compare(g.depth, 0)
            // Snow gathers, stays through a day of frost with the computer off, and melts.
            for (let h = 8; h < 12; ++h) g = Weather.ground(at(h, {snow: .4, temperature: -1}), g)
            verify(g.depth > 4 && g.depth < 7, g.depth)
            compare(Weather.target(Object.assign({direction: 0, cover: 0}, g), 0).snowed, 1)
            const lay = g.depth
            g = Weather.ground(at(36, {temperature: -3}), g)
            compare(g.depth, lay)
            g = Weather.ground(at(37, {temperature: 4}), g)
            verify(g.depth < lay && g.depth > 0)
            verify(g.wet >= .6)
            g = Weather.ground(at(60, {temperature: 6}), g)
            compare(g.depth, 0)
            // A report kept by an older version knows nothing of the ground.
            compare(Weather.target(at(0, {direction: 0, cover: 0}), 0).snowed, 0)
            compare(Weather.target(at(0, {direction: 0, cover: 0}), 0).wet, 0)
            verify(Weather.valid(at(0, {direction: 0, cover: 0, haze: 0, storm: false})))
            verify(!Weather.valid(at(0, {direction: 0, cover: 0, haze: 0, storm: false, depth: -1})))
        }

        function test_groundIsKept() {
            feed.apiKey = "example"
            feed.place = {lat: 60.17, lon: 24.94}
            feed.reset()
            const data = sample()
            data.weather = [{id: 601}]; delete data.rain; data.snow = {"1h": 2}; data.main = {temp: -4}
            data.dt -= 5 * 3600                                 // too old to show, not to remember
            feed.before = Weather.ground(Object.assign(Weather.read(data, data.dt * 1000)), null)
            const deep = feed.before.depth
            verify(deep > 1)
            data.dt += 5 * 3600; data.weather = [{id: 800}]; delete data.snow
            feed.accept(200, JSON.stringify(data))
            compare(feed.report.depth, deep)
            feed.reset()                                        // and from the file
            compare(feed.report.depth, deep)
            feed.place = {lat: 37.98, lon: 23.73}
            feed.reset()
            feed.accept(200, JSON.stringify(sample()))
            compare(feed.report.depth, 0)
        }

        function test_retry() {
            feed.apiKey = "example"
            feed.reset()
            const usual = Date.now() + Weather.refresh
            const minutes = () => Math.round((feed.nextFetch - Date.now()) / 60000)
            for (const wait of [1, 2, 5, 15, 15]) {
                feed.nextFetch = usual
                feed.accept(0, "")
                compare(feed.status, "offline")
                compare(minutes(), wait)
            }
            for (const code of [429, 401]) {                    // asking again soon would not help
                feed.nextFetch = usual
                feed.accept(code, "")
                compare(feed.nextFetch, usual)
            }
            feed.accept(200, JSON.stringify(sample()))
            compare(feed.nextFetch, usual)
            feed.accept(500, "")                                // and it starts over
            compare(minutes(), 1)
        }

        function test_fallback() {
            feed.apiKey = " "
            feed.refresh()
            verify(!feed.pending)
            feed.apiKey = "example"
            feed.reset()
            const city = feed.place
            feed.accept(200, JSON.stringify(sample()))
            compare(feed.status, "ok")
            feed.accept(429, "")
            compare(feed.status, "offline")
            compare(feed.report.cover, .86)
            feed.accept(200, "broken")
            compare(feed.report.cover, .86)
            feed.place = {lat: -33.87, lon: 151.2}
            feed.reset()
            compare(feed.report, null)
            feed.place = city
            feed.reset()
            compare(feed.report.cover, .86)
            feed.accept(401, "")
            feed.reset()
            compare(feed.report, null)
            compare(feed.status, "rejected")
            feed.apiKey = ""
            feed.reset()
            compare(feed.status, "")
        }
    }
}
