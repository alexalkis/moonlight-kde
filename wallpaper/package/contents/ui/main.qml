import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import "sky.mjs" as Astro
import "places.mjs" as Places

WallpaperItem {
    id: root

    readonly property var place: Places.find(configuration.Place)
    readonly property bool resting: covered.on || locked.on || battery.on

    // Each of these leans on a part of Plasma that may be missing or change: if it cannot
    // be loaded, that reason to rest is never given, and the sky goes on.
    component Reason: Loader {
        readonly property bool on: item !== null && item.on
    }
    Reason { id: covered; source: "Covered.qml"; onLoaded: item.screen = Qt.binding(() => Qt.rect(root.Screen.virtualX, root.Screen.virtualY, root.Screen.width, root.Screen.height)) }
    Reason { id: locked; source: "Locked.qml" }
    Reason { id: battery; source: "OnBattery.qml" }
    Loader { id: clock; source: "PlaceClock.qml"
        onLoaded: item.zone = Qt.binding(() => root.configuration.Place) }

    CatchUp { id: shown; still: Kirigami.Units.longDuration <= 1 }

    // How far the place's clock is ahead of UTC, in ms. The city goes to bed by it.
    property real ahead: 0
    function moment() {
        ahead = clock.item ? clock.item.offset() : -new Date().getTimezoneOffset() * 60000
        return Astro.moment(Date.now(), configuration.RealTime, configuration.Hour, ahead)
    }
    function tick() { shown.jump(moment()) }

    // Back in view. In real time the sky turns to where it is now while you look; on battery,
    // or at a fixed hour, it is simply put right. If something still hides it, the moment last
    // seen is kept for when nothing does.
    function wake() {
        if (covered.on || locked.on) return
        if (configuration.RealTime && !battery.on) shown.glide(moment())
        else tick()
    }
    onRestingChanged: {
        if (!resting || !shown.gliding) return
        if (covered.on || locked.on) shown.pause()
        else tick()                     // unplugged on the way: it stands still from here
    }

    // In ten seconds the stars move one pixel of a 4K screen, so nobody sees them do it.
    // The time is read afresh each time: sleep, midnight and a changed clock need no more.
    Timer {
        interval: root.configuration.RealTime ? 10000 : 60000
        running: !root.resting
        repeat: true
        onTriggered: if (!shown.gliding) root.tick()
    }
    // Uncovered, unlocked or plugged in. The first two also on battery, where it otherwise
    // stands still.
    Connections { target: covered; function onOnChanged() { if (!covered.on) root.wake() } }
    Connections { target: locked; function onOnChanged() { if (!locked.on) root.wake() } }
    Connections { target: battery; function onOnChanged() { if (!battery.on) root.wake() } }
    Connections {
        target: root.configuration
        function onValueChanged() { root.tick() }
    }
    Connections { target: clock; function onLoaded() { root.tick() } }
    Connections { target: clock.item; function onChanged() { root.tick() } }
    Component.onCompleted: tick()

    Weather {
        id: weather
        place: root.place
        apiKey: root.configuration.LiveWeather ? root.configuration.WeatherKey : ""
        paused: root.resting
    }

    Sky {
        anchors.fill: parent
        now: shown.now
        catchingUp: shown.gliding
        latitude: root.place.lat
        longitude: root.place.lon
        clockAhead: root.ahead
        looking: root.configuration.Looking
        milkyWay: root.configuration.MilkyWay / 100
        planets: root.configuration.Planets
        cityLights: root.configuration.CityLights
        clouds: root.configuration.Clouds
        liveWeather: weather.available
        observation: weather.report
        moving: live
        resting: root.resting
        lunarHalo: root.configuration.LunarHalo
        lunarCorona: root.configuration.LunarCorona
        vegetation: root.configuration.ForegroundVegetation
        readonly property bool live: root.configuration.RealTime && !root.resting
        candlelight: root.configuration.ChapelCandlelight && live
        shootingStars: root.configuration.ShootingStars && live
        distantLightning: root.configuration.DistantLightning
        constellations: root.configuration.Constellations
    }
}
