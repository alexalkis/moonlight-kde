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
            verify(waitForRendering(sky))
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
