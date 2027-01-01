// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// Build with python3 build.py first. Run with qmltestrunner -input wallpaper/test
// on a Qt Quick graphics backend that supports ShaderEffect.
import QtQuick
import QtTest
import "../../dist/share/plasma/wallpapers/moonlight.sky/contents/ui" as Wallpaper

Item {
    width: 960
    height: 540

    Wallpaper.Sky {
        id: sky
        anchors.fill: parent
        now: Date.UTC(2026, 11, 24, 19)
        looking: 78
    }

    TestCase {
        name: "Wallpaper"
        when: windowShown

        function initTestCase() {
            if (sky.broken) skip("ShaderEffect unavailable")
            // It may be drawn already, and it stands still: ask for a frame before waiting for one.
            sky.now += 1000
            verify(waitForRendering(sky))
            sky.now -= 1000
        }

        function test_milkyWay() {
            compare(sky.milkyWayStrength(0), 0.22)
            compare(sky.milkyWayStrength(0.79999), 0.22)
            compare(sky.milkyWayStrength(0.8), 0.12)
            compare(sky.milkyWayStrength(1), 0.12)
            sky.milkyWay = 0
            compare(sky.milkyWayStrength(1), 0)
            sky.milkyWay = 0.22
        }

        function test_milkyWayEclipse() {
            for (const [coverage, strength] of [[0, 0.12], [0.25, 0.22], [0.5, 0.32],
                    [0.65, 0.385], [0.8, 0.45], [0.9, 0.535], [1, 0.62]]) {
                fuzzyCompare(sky.milkyWayStrength(1, coverage), strength, 0.000001)
            }
            const originalTime = sky.now
            try {
                sky.now = Date.UTC(2025, 8, 7, 18, 11)
                compare(sky.effectiveMilkyWay, 0.62)
                sky.milkyWay = 0
                compare(sky.effectiveMilkyWay, 0)
                sky.milkyWay = 1
                compare(sky.effectiveMilkyWay, 1)
            } finally {
                sky.milkyWay = 0.22
                sky.now = originalTime
            }
        }

        function test_localEclipse() {
            const original = sky.now
            try {
                // In Athens the Moon rises partly eclipsed and sets in totality.
                sky.now = Date.UTC(2028, 6, 6, 17, 48)
                compare(sky.eclipse.dim, 0)
                compare(sky.eclipse.x, 99)
                sky.show = "eclipse"
                verify(sky.eclipse.blood > 0.2)
                sky.show = ""
                sky.now += 4 * 60000
                verify(sky.eclipse.blood > 0 && sky.eclipse.blood < 0.2)
                sky.now += 60000
                verify(sky.eclipse.blood > 0.2)
                sky.now = Date.UTC(2029, 5, 26, 3, 4)
                compare(sky.eclipse.blood, 1)
                sky.now += 2 * 60000
                verify(sky.eclipse.blood > 0 && sky.eclipse.blood < 1)
                sky.now += 3 * 60000
                compare(sky.eclipse.dim, 0)
                sky.show = "night"
                compare(sky.eclipse.blood, 1)
            } finally {
                sky.show = ""
                sky.now = original
            }
        }

        function test_candlelight() {
            sky.candlelight = true
            sky.now += 10000
            compare(sky.candleStep, 1)
            tryVerify(() => sky.candleStep > 1)
            sky.candlelight = false
            compare(sky.candleStep, 0)
            sky.candleWait = 0
            sky.candlelight = true
            sky.parent.width = 300
            sky.now += 10000
            compare(sky.candleStep, 0)
            sky.parent.width = 960
            sky.now += 10000
            compare(sky.candleStep, 1)
            tryCompare(sky, "candleStep", 0, 3000)
            sky.candlelight = false
        }

        function test_precipitation() {
            sky.moving = false
            sky.liveWeather = true
            const dry = grabImage(sky)
            for (const field of ["rain", "snow"]) {
                const report = {cover: 0, haze: 0, speed: 0, direction: 0, rain: 0, snow: 0, storm: false}
                sky.observation = report
                wait(60)
                const clear = grabImage(sky)
                const wet = Object.assign({}, report)
                wet[field] = .8
                sky.observation = wet
                wait(60)
                verify(!clear.equals(grabImage(sky)), field)
            }
            sky.liveWeather = false
            sky.observation = null
            sky.moving = true
            wait(60)
            verify(dry.equals(grabImage(sky)))
        }

        function test_weather() {
            const original = grabImage(sky)
            sky.liveWeather = true
            sky.observation = {cover: 1, haze: .6, speed: 5, direction: 0, rain: .3, snow: .1, storm: true}
            verify(!sky.storm)
            sky.distantLightning = true
            verify(sky.storm)
            sky.distantLightning = false
            compare(sky.amount("cover"), 1)
            verify(waitForRendering(sky))
            verify(!original.equals(grabImage(sky)))
            sky.observation = null
            verify(!sky.storm)
            compare(sky.amount("cover"), .35)                   // what it has by itself
            sky.liveWeather = false
            verify(waitForRendering(sky))
            verify(original.equals(grabImage(sky)))
        }

        function test_weatherSwitches() {
            const manual = grabImage(sky)
            sky.clouds = false
            verify(waitForRendering(sky))
            const clear = grabImage(sky)
            verify(!clear.equals(manual))
            sky.clouds = true
            sky.liveWeather = true
            sky.observation = {cover: .4, haze: 0, speed: 4, direction: 0, rain: 0, snow: 0, storm: false}
            sky.distantLightning = true
            verify(!sky.storm)
            sky.observation = Object.assign({}, sky.observation, {cover: 1, storm: true})
            verify(sky.storm)
            sky.clouds = false
            sky.distantLightning = false
            verify(!sky.storm)
            compare(sky.amount("cover"), 0)
            compare(sky.amount("clouds"), 0)
            verify(waitForRendering(sky))
            verify(clear.equals(grabImage(sky)))
            sky.clouds = true
            compare(sky.amount("cover"), 1)
            verify(waitForRendering(sky))
            verify(!clear.equals(grabImage(sky)))

            // The feed may still hold its last report until the next event loop.
            sky.liveWeather = false
            sky.clouds = false
            verify(waitForRendering(sky))
            verify(clear.equals(grabImage(sky)))
            sky.observation = null
            sky.clouds = true
            sky.distantLightning = true
            verify(sky.storm)
            sky.distantLightning = false
            verify(waitForRendering(sky))
            verify(manual.equals(grabImage(sky)))
        }

        function test_moonlitEdges() {
            const originalTime = sky.now
            function render(hour, cover) {
                sky.now = Date.UTC(2026, 11, 24, hour)
                sky.observation = {cover, haze: 0, speed: 0, direction: 0, rain: 0, snow: 0, storm: false}
                verify(waitForRendering(sky))
                return grabImage(sky)
            }
            function px(value) {
                return Math.floor((value + .5) * sky.pixels)
            }
            try {
                sky.vegetation = true
                sky.liveWeather = true
                sky.moving = false
                const clear = render(19, 0)
                const dark = render(19, 1)
                // Cross, dome, cypress and foreground leaves at 960 x 540.
                for (const [x, y] of [[171, 415], [181, 427], [39, 420], [101, 454]]) {
                    verify(clear.blue(px(x), px(y)) > dark.blue(px(x), px(y)) + 10, "moonlit edge " + x + "," + y)
                }
                // Warm window and floodlit Parthenon.
                for (const [x, y] of [[158, 454], [817, 392]])
                    compare(clear.pixel(px(x), px(y)), dark.pixel(px(x), px(y)))

                // Nearly full moon at both hours, with the same reported cover.
                // The drifting bank has moved away from the disc by 23:00 UTC.
                const bank = render(15, .5)
                const gap = render(23, .5)
                verify(gap.blue(px(171), px(415)) > bank.blue(px(171), px(415)) + 20)
            } finally {
                sky.liveWeather = false
                sky.observation = null
                sky.vegetation = false
                sky.now = originalTime
                sky.moving = true
                waitForRendering(sky)
            }
        }

        function test_cloudsComeRound() {
            // Their drift starts again after 700,000 seconds. Nobody may see it.
            const originalTime = sky.now, turn = 700000000
            const again = Math.ceil(sky.now / turn) * turn
            try {
                sky.now = again - 1
                verify(waitForRendering(sky))
                const before = grabImage(sky)
                sky.now = again + 1
                verify(waitForRendering(sky))
                const after = grabImage(sky)
                let cloudy = 0
                sky.clouds = false
                verify(waitForRendering(sky))
                const clear = grabImage(sky)
                for (let y = 10; y < 380; y += 10)
                    for (let x = 10; x < 950; x += 10) {
                        const px = Math.floor(x * sky.pixels), py = Math.floor(y * sky.pixels)
                        verify(Math.abs(before.blue(px, py) - after.blue(px, py)) < 12, x + "," + y)
                        if (Math.abs(clear.blue(px, py) - after.blue(px, py)) > 12) ++cloudy
                    }
                verify(cloudy > 100)
            } finally {
                sky.clouds = true
                sky.now = originalTime
                waitForRendering(sky)
            }
        }

        function test_meteorClouds() {
            // Freeze the head at (480.5, 100.5) and subtract the same sky without it.
            function sample(cover) {
                sky.flight = 1
                sky.observation = {cover, haze: 0, speed: 0, direction: 0, rain: 0, snow: 0, storm: false}
                verify(waitForRendering(sky))
                const before = grabImage(sky)
                sky.flight = .34
                verify(waitForRendering(sky))
                const after = grabImage(sky)
                function light(x, y) {
                    const px = Math.floor(x * sky.pixels), py = Math.floor(y * sky.pixels)
                    return after.blue(px, py) - before.blue(px, py)
                }
                return {head: light(480.5, 100.5), glow: light(480.5, 104.5),
                        trail: light(450.5, 100.5), hidden: before.equals(after)}
            }
            try {
                sky.liveWeather = true
                sky.moving = false
                sky.track = Qt.vector4d(1522, 402, 800, 0)
                const clear = sample(0), cloud = sample(.75), dense = sample(1)
                verify(clear.head > 150 && clear.trail > 30)
                verify(cloud.head > 5 && cloud.head < clear.head / 2)
                // More of the remaining light lies away from the centre of the streak.
                verify(cloud.glow / cloud.head > clear.glow / clear.head + .1)
                verify(cloud.trail < clear.trail / 4)
                verify(dense.hidden)
            } finally {
                sky.flight = 1
                sky.track = Qt.vector4d(0, 0, 0, 0)
                sky.liveWeather = false
                sky.observation = null
                sky.moving = true
                waitForRendering(sky)
            }
        }

        function test_nothingShinesThroughFarClouds() {
            // Low clouds go into the haze, but what is beyond them must not come through.
            const originalTime = sky.now, originalMilky = sky.milkyWay, originalLooking = sky.looking
            function difference(cover) {
                sky.observation = {cover, haze: 0, speed: 0, direction: 0, rain: 0, snow: 0, storm: false}
                sky.milkyWay = 0
                verify(waitForRendering(sky))
                const without = grabImage(sky)
                sky.milkyWay = 1
                verify(waitForRendering(sky))
                const with_ = grabImage(sky)
                let most = 0
                for (let y = 310; y < 385; y += 3)
                    for (let x = 400; x < 680; x += 4) {
                        const px = Math.floor(x * sky.pixels), py = Math.floor(y * sky.pixels)
                        most = Math.max(most, Math.abs(with_.blue(px, py) - without.blue(px, py)))
                    }
                return most
            }
            try {
                sky.now = Date.UTC(2027, 7, 2, 20)
                sky.looking = 180
                sky.liveWeather = true
                sky.moving = false
                const open = difference(0), overcast = difference(1)
                console.log("Milky Way low in the south: open sky", open, "overcast", overcast)
                verify(open > 40)
                verify(overcast < 6)
            } finally {
                sky.liveWeather = false
                sky.observation = null
                sky.moving = true
                sky.looking = originalLooking
                sky.milkyWay = originalMilky
                sky.now = originalTime
                waitForRendering(sky)
            }
        }

        function test_landAnswers() {
            // The relief is only there on nights that need it, and takes a moment to load.
            const originalTime = sky.now, originalMilky = sky.milkyWay
            const calm = {cover: 0, haze: 0, speed: 0, direction: 0, rain: 0, snow: 0, storm: false}
            function render(more) {
                sky.observation = Object.assign({}, calm, more)
                verify(waitForRendering(sky))
                return grabImage(sky)
            }
            const at = (image, x, y) => {
                const px = Math.floor((x + .5) * sky.pixels), py = Math.floor((y + .5) * sky.pixels)
                return [image.red(px, py), image.green(px, py), image.blue(px, py)]
            }
            const sum = c => c[0] + c[1] + c[2]
            try {
                sky.moving = false
                sky.liveWeather = true
                verify(!sky.answering)
                const dry = render({cover: .01})
                const snowy = render({cover: .01, depth: 4})
                verify(sky.answering)
                verify(sum(at(snowy, 480, 530)) > sum(at(dry, 480, 530)) + 120, "the near hill")
                verify(sum(at(snowy, 330, 385)) > sum(at(dry, 330, 385)) + 60, "the mountain")
                compare(at(snowy, 480, 100), at(dry, 480, 100))                // the sky is as it was
                const damp = render({cover: .01, wet: 1})
                verify(at(damp, 171, 475)[0] > at(dry, 171, 475)[0] + 20, "the chapel's door on the ground")
                verify(at(damp, 171, 475)[0] > at(damp, 171, 475)[2] + 20, "and it is warm")
                verify(render({cover: .01}).equals(dry), "and nothing of it is left")
                verify(!sky.answering)

                // Lightning: the mountain's slopes that face it.
                sky.distantLightning = true
                sky.moving = true
                sky.lightningX = 1700
                const dark = render({cover: .02, storm: true})
                sky.pulse = 1
                verify(waitForRendering(sky))
                const flash = grabImage(sky)
                let least = 999, most = 0
                for (let x = 380; x < 480; ++x) {
                    const more = sum(at(flash, x, 400)) - sum(at(dark, x, 400))
                    least = Math.min(least, more)
                    most = Math.max(most, more)
                }
                verify(least >= 0 && most > least + 30, "relief " + least + " to " + most)
                sky.pulse = 0
                sky.distantLightning = false
                sky.moving = false

                // Totality: copper on the hills, where there was silver.
                sky.now = Date.UTC(2025, 8, 7, 18, 11)
                const red = render({cover: .01})
                const warmth = c => c[0] / c[2]
                verify(warmth(at(red, 330, 385)) > warmth(at(dry, 330, 385)) * 1.15, at(red, 330, 385) + " was " + at(dry, 330, 385))
            } finally {
                sky.pulse = 0
                sky.distantLightning = false
                sky.liveWeather = false
                sky.observation = null
                sky.now = originalTime
                sky.milkyWay = originalMilky
                sky.moving = true
                waitForRendering(sky)
            }
        }

        function test_cityLives() {
            const originalTime = sky.now, originalAhead = sky.clockAhead
            function city(hour) {
                sky.now = Date.UTC(2026, 11, 24) + hour * 3600000
                verify(waitForRendering(sky))
                const image = grabImage(sky), light = []
                for (let y = 450; y < 508; ++y)
                    for (let x = 340; x < 640; ++x) {
                        const px = Math.floor((x + .5) * sky.pixels), py = Math.floor((y + .5) * sky.pixels)
                        light.push(image.red(px, py) + image.green(px, py) + image.blue(px, py))
                    }
                return light
            }
            const bright = light => light.filter(v => v > 330).length
            try {
                sky.clockAhead = 0
                const evening = city(21.5), midnight = city(24.5), night = city(28), morning = city(31.5)
                const counts = [evening, midnight, night, morning].map(bright)
                console.log("bright points at 21:30, 0:30, 4:00, 7:30:", counts)
                verify(counts[0] > counts[1] * 1.3 && counts[1] > counts[2] * 1.5, counts)
                verify(counts[3] > counts[2] * 1.5, counts)
                // One by one: what is lit at half past midnight was lit in the evening.
                let lit = 0
                for (let i = 0; i < evening.length; ++i) if (midnight[i] > evening[i] + 60) ++lit
                verify(lit < 5, lit)
                // And what goes dark leaves nothing behind: no window gives a little light for ever.
                verify(night.filter((v, i) => v > midnight[i] + 25).length < 5)
                // The clock is the city's, not ours.
                sky.clockAhead = 7 * 3600000
                verify(Math.abs(bright(city(21)) - counts[2]) < counts[2] * .4)
            } finally {
                sky.now = originalTime
                sky.clockAhead = originalAhead
                waitForRendering(sky)
            }
        }

        function test_layers() {
            const original = grabImage(sky)
            sky.lunarCorona = true
            verify(waitForRendering(sky))
            const corona = grabImage(sky)
            verify(!original.equals(corona))
            sky.vegetation = true
            verify(waitForRendering(sky))
            const both = grabImage(sky)
            verify(!corona.equals(both))
            sky.lunarCorona = false
            verify(waitForRendering(sky))
            const scrub = grabImage(sky)
            verify(!original.equals(scrub))
            verify(!both.equals(scrub))
            sky.vegetation = false
            verify(waitForRendering(sky))
            verify(original.equals(grabImage(sky)))
        }
    }
}
