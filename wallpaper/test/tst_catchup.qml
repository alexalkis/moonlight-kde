// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// The sky turning to the present when it comes back into view. Build first, as for
// tst_wallpaper.qml; this one needs no graphics card.
import QtQuick
import QtTest
import "../../dist/share/plasma/wallpapers/moonlight.sky/contents/ui" as Wallpaper
import "../../dist/share/plasma/wallpapers/moonlight.sky/contents/ui/sky.mjs" as Astro

Item {
    width: 100
    height: 100
    Wallpaper.CatchUp { id: shown }

    TestCase {
        name: "CatchUp"
        when: windowShown
        readonly property double hour: 3600000
        readonly property double then: Date.UTC(2026, 11, 27, 19)
        function init() { shown.still = false; shown.jump(then) }

        function test_worthIt() {
            compare(Astro.catchUp(then, then + 9 * 60000), null)
            compare(Astro.catchUp(then, then - 5 * hour), null)     // the clock was put back
            const night = Astro.catchUp(then, then + 8 * hour)
            compare(night.from, then)
            verify(night.duration > 2000 && night.duration < 3500)
            // After days it still starts with the stars where they were, and turns once at most.
            const later = then + 75 * hour, days = Astro.catchUp(then, later)
            verify(later - days.from < 24 * hour)
            const a = Astro.view(then, 38, 24, 180).ahead, b = Astro.view(days.from, 38, 24, 180).ahead
            for (let i = 0; i < 3; ++i) fuzzyCompare(a[i], b[i], 0.0001)
        }
        function test_glide() {
            shown.glide(then + hour)
            verify(shown.gliding)
            let last = shown.now, seen = 0
            while (shown.gliding) {
                wait(30)
                verify(shown.now >= last)
                if (shown.now > last) ++seen
                last = shown.now
            }
            verify(seen > 10)
            compare(shown.now, then + hour)
        }
        function test_coveredOnTheWay() {
            shown.glide(then + 6 * hour)
            wait(1000)
            shown.pause()
            const reached = shown.now
            verify(reached > then && reached < then + 6 * hour)
            wait(100)
            compare(shown.now, reached)
            shown.glide(then + 6 * hour)
            verify(shown.gliding && shown.now >= reached)
            tryCompare(shown, "now", then + 6 * hour, 5000)
        }
        function test_atOnce() {
            shown.glide(then + 60000)
            verify(!shown.gliding)
            compare(shown.now, then + 60000)
            shown.still = true
            shown.glide(then + 8 * hour)
            verify(!shown.gliding)
            compare(shown.now, then + 8 * hour)
        }
    }
}
