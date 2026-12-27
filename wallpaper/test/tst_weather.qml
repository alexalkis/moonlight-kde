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
