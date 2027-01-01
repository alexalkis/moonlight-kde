// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// The night played fast, and the way in and out of it. Build first, as for
// tst_wallpaper.qml, and like that it needs a graphics card.
import QtQuick
import QtTest
import "../../dist/share/plasma/wallpapers/moonlight.sky/contents/ui" as Wallpaper

Item {
    id: stage
    width: 640
    height: 360
    readonly property double then: Date.UTC(2026, 11, 27, 19)
    Wallpaper.Show { id: show }
    Wallpaper.Sky {
        id: sky
        anchors.fill: parent
        now: show.on ? show.now : stage.then
        show: show.what
        catchingUp: show.on
        shootingStars: true
        liveWeather: true
        observation: stage.weather
    }
    property var weather: overcast
    readonly property var clear: ({ cover: 0, haze: 0, speed: 5, direction: 90, rain: 0, snow: 0, storm: false })
    readonly property var overcast: ({ cover: 1, haze: .3, speed: 5, direction: 90, rain: .6, snow: 0, storm: false, wet: 1 })
    Wallpaper.Dissolve { id: dissolve; anchors.fill: parent; picture: sky }
    SignalSpy { id: over; target: show; signalName: "over" }

    TestCase {
        name: "Show"
        when: windowShown
        function init() { show.stop(); dissolve.drop(); over.clear(); wait(50) }
        function cleanup() { sky.visible = true; sky.moving = true }

        function test_play() {
            // Count clock updates independently of how fast a software GPU draws the sky.
            sky.visible = false
            show.start("night", { from: stage.then, to: stage.then + 86400000, seconds: 4 })
            let last = show.now, seen = 0
            compare(last, stage.then)
            while (!over.count) {
                wait(15)
                verify(show.now >= last)
                if (show.now > last) ++seen
                last = show.now
            }
            verify(seen > 60, seen + " clock updates in four seconds")
            compare(show.now, stage.then + 86400000)
            verify(show.on)                     // it waits there to be taken away
            sky.visible = true
            verify(waitForRendering(sky))
            compare(sky.now, show.now)
            show.stop()
            compare(sky.now, stage.then)
            compare(show.now, stage.then + 86400000)    // the clock under the moon fades out with this
            compare(show.last, "night")
        }
        function test_startAgain() {
            show.start("night", { from: 0, to: 86400000, seconds: 30 })
            wait(300)
            show.start("eclipse", { from: 5000, to: 9000, seconds: 15 })
            compare(show.what, "eclipse")
            verify(show.now >= 5000 && show.now < 5100)
            compare(over.count, 0)
        }
        function test_weatherStaysOut() {
            const today = sky.amount("cover")
            verify(sky.amount("rain") > 0)
            show.start("eclipse", { from: stage.then, to: stage.then + 1000, seconds: 15 })
            compare(sky.amount("rain"), 0)
            verify(sky.amount("cover") !== today)
            show.stop()
            compare(sky.amount("cover"), today)
            verify(sky.amount("rain") > 0)
        }
        function test_shower() {
            const from = Date.UTC(2026, 11, 13, 20)
            show.start("shower", { from, to: from + 6 * 3600000, seconds: 20 })
            let streaks = 0, before = 1
            for (let i = 0; i < 200; ++i) {
                wait(20)
                if (sky.flight < before) ++streaks
                before = sky.flight
            }
            verify(streaks >= 3, streaks + " in four seconds")
            show.stop()
            compare(sky.flight, 1)
        }
        function test_dissolve() {
            let changed = 0
            dissolve.into(() => ++changed)
            compare(changed, 0)                 // not before the old picture is kept
            tryVerify(() => changed === 1, 1000)
            verify(dissolve.visible)
            tryVerify(() => !dissolve.visible, 3000)
            compare(dissolve.sourceItem, null)
            compare(changed, 1)
            dissolve.into(() => ++changed)
            dissolve.drop()
            wait(700)
            compare(changed, 1)
            verify(!dissolve.visible)
        }
        // The clouds change by one smooth fade: each frame a little nearer, and no steps.
        function test_newWeather() {
            sky.moving = false     // A passing raindrop must not change a sampled pixel during the fade.
            const spot = image => { let sum = 0; for (let x = 20; x < 620; x += 40) for (let y = 20; y < 150; y += 26) sum += image.blue(x, y); return sum / 75 }
            wait(100)
            const before = spot(grabImage(stage))
            let after = 0
            dissolve.into(() => stage.weather = stage.clear, 1500)
            const way = []
            while (dissolve.visible) { way.push(spot(grabImage(stage))); wait(1) }
            after = spot(grabImage(stage))
            stage.weather = stage.overcast
            const all = Math.abs(after - before)
            verify(all > 3, "the clouds make no difference here: " + before + ", " + after)
            verify(way.length > 15, way.length + " frames")
            for (let i = 1; i < way.length; ++i)
                verify(Math.abs(way[i] - way[i - 1]) < .25 * all, "a jump of " + (way[i] - way[i - 1]) + " of " + all)
        }
        // New weather comes in just as somebody starts a show: neither is lost.
        function test_dissolveBoth() {
            const done = []
            dissolve.into(() => done.push("weather"), 300)
            dissolve.into(() => done.push("show"))
            tryVerify(() => !dissolve.visible, 3000)
            compare(done, ["weather", "show"])
        }
    }
}
