// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtCore
import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import "sky.mjs" as Astro
import "meteors.mjs" as Meteors
import "places.mjs" as Places
import "seen.mjs" as Seen
import "weather.mjs" as Reports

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

    CatchUp {
        id: shown
        still: Kirigami.Units.longDuration <= 1
        onNowChanged: if (root.begun) Seen.keep(root.Screen.name, now)
    }
    property bool begun: false

    // How far the place's clock is ahead of UTC, in ms. The city goes to bed by it.
    property real ahead: 0
    function moment() {
        ahead = clock.item ? clock.item.offset() : -new Date().getTimezoneOffset() * 60000
        return Astro.moment(Date.now(), configuration.RealTime, configuration.Hour, ahead)
    }
    function tick() {
        const at = moment()
        if (begun && !hidden) shown.jump(at)        // hidden, it keeps what was last seen, for wake()
    }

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
    // A new wallpaper on a screen that had one before takes up where that left off.
    Component.onCompleted: {
        const at = moment()
        shown.jump(configuration.RealTime && Seen.last(Screen.name) || at)
        begun = true
        if (!Seen.last(Screen.name)) Seen.keep(Screen.name, shown.now)
        wake()
    }

    // The right-click menu of the desktop. What is playing can be stopped there.
    Show { id: show; onOver: root.finish() }
    readonly property bool hidden: covered.on || locked.on
    onHiddenChanged: {
        if (!hidden) return
        dissolve.drop()
        show.stop()
        observation = weather.report    // if that was on its way in
        fresh = true
    }
    // Just come into view: nobody has seen the weather change, so it need not fade.
    property bool fresh: true
    Timer { interval: 3000; running: root.fresh && !root.resting; onTriggered: root.fresh = false }
    property var showerNight: null      // when there is one about
    function lookForShower() {
        showerNight = Meteors.showerNight(Date.now(), ahead, t => Astro.view(t, place.lat, place.lon, 0))
    }
    onPlaceChanged: lookForShower()
    onAheadChanged: lookForShower()
    Timer { interval: 3600000; repeat: true; running: true; triggeredOnStart: true; onTriggered: root.lookForShower() }

    function onClock(moment) {          // of the place
        const there = new Date(moment + ahead)
        return new Date(there.getUTCFullYear(), there.getUTCMonth(), there.getUTCDate(), there.getUTCHours(), there.getUTCMinutes())
    }
    function shortTime(moment) { return onClock(moment).toLocaleTimeString(Qt.locale(), Locale.ShortFormat) }
    readonly property var winds: [i18n("north"), i18n("north-east"), i18n("east"), i18n("south-east"),
                                  i18n("south"), i18n("south-west"), i18n("west"), i18n("north-west")]
    function whereMoon(moment, eclipse) {
        if (moment < eclipse.rises) return i18n("Moon not up yet\nrises at %1", shortTime(eclipse.rises))
        if (eclipse.sets && moment >= eclipse.sets) return i18n("Moon has set\nat %1", shortTime(eclipse.sets))
        const moon = Astro.moonPlace(moment, place.lat, place.lon)
        return i18n("Moon %1° up\nin the %2", Math.max(0, Math.round(moon.height)), winds[Math.round(moon.azimuth / 45) % 8])
    }

    function finish() { dissolve.into(() => show.stop()) }
    function play(what) {
        if (show.what === what) { finish(); return }
        const from = shown.now
        const stretch = what === "eclipse" ? Astro.nextEclipse(Date.now(), place.lat, place.lon)
                      : what === "shower" ? showerNight : { from, to: from + 86400000, seconds: 30 }
        if (!stretch) return
        // The night sets out from the picture that is there, unless that has today's weather.
        if (what === "night" && !show.on && !weather.available) show.start(what, stretch)
        else dissolve.into(() => show.start(what, stretch))
    }
    component Entry: PlasmaCore.Action {
        property string what
        property string name
        text: show.what === what ? i18n("Stop Playing") : name
        icon.name: show.what === what ? "media-playback-stop" : "media-playback-start"
        onTriggered: root.play(what)
    }
    Entry { id: night; what: "night"; name: i18n("Play the Night") }
    Entry { id: eclipse; what: "eclipse"; name: i18n("Show the Next Eclipse") }
    Entry { id: shower; what: "shower"; name: i18n("Show the %1", root.showerNight ? root.showerNight.name : "") }
    contextualActions: picture.broken ? [] : showerNight ? [night, eclipse, shower] : [night, eclipse]

    Weather {
        id: weather
        place: root.place
        apiKey: root.configuration.LiveWeather ? root.configuration.WeatherKey : ""
        paused: root.resting
        onReportChanged: root.changeWeather()
    }
    // New weather, as the picture has it: it dissolves in, and the sky is drawn once for that.
    // During a show the picture has no live weather, and the end of the show dissolves anyway.
    property var observation: null
    function changeWeather() {
        const put = () => { observation = weather.report }
        if (fresh || resting || show.on || shown.still || !weather.available || Reports.same(observation, weather.report)) put()
        else dissolve.into(put, 3000)
    }

    Sky {
        id: picture
        anchors.fill: parent
        now: show.on ? show.now : shown.now
        show: show.what
        catchingUp: shown.gliding || show.on
        latitude: root.place.lat
        longitude: root.place.lon
        clockAhead: root.ahead
        looking: root.configuration.Looking
        milkyWay: root.configuration.MilkyWay / 100
        planets: root.configuration.Planets
        cityLights: root.configuration.CityLights
        clouds: root.configuration.Clouds
        liveWeather: weather.available
        observation: root.observation
        moving: live
        lunarHalo: root.configuration.LunarHalo
        lunarCorona: root.configuration.LunarCorona
        vegetation: root.configuration.ForegroundVegetation
        readonly property bool live: root.configuration.RealTime && !root.resting
        candlelight: root.configuration.ChapelCandlelight && live
        shootingStars: root.configuration.ShootingStars && (live || show.on)
        distantLightning: root.configuration.DistantLightning
        constellations: root.configuration.Constellations
    }
    Dissolve { id: dissolve; anchors.fill: parent; picture: picture }

    // For the splash screen of the next login, whose moon turns into this one.
    Settings { id: kept; location: StandardPaths.writableLocation(StandardPaths.GenericCacheLocation) + "/moonlight/moon.ini"
        Component.onCompleted: setValue("lean", root.lean) }
    readonly property real lean: Astro.moonLean(place.lat, configuration.Looking)
    onLeanChanged: kept.setValue("lean", lean)

    // What time it is in the show: under the moon, where desktop icons seldom are.
    Text {
        readonly property real unit: picture.unit / picture.pixels
        x: (picture.wide - 340) * unit - width / 2
        y: 500 * unit
        horizontalAlignment: Text.AlignHCenter
        text: root.shortTime(show.now)
              + (show.last === "night" ? "" : "\n" + root.onClock(show.now).toLocaleDateString(Qt.locale(), "d MMMM yyyy"))
        color: "#dfe4ff"
        style: Text.Outline
        styleColor: "#500b1030"
        font.pixelSize: Math.max(14, 46 * unit)
        opacity: show.on && dissolve.change === null ? .85 : 0

        // The moon of the picture never moves, so during an eclipse this says where the real
        // one stands, and whether it can be seen at all.
        Text {
            anchors { top: parent.bottom; topMargin: font.pixelSize * .3; horizontalCenter: parent.horizontalCenter }
            visible: show.last === "eclipse"
            horizontalAlignment: Text.AlignHCenter
            text: visible ? root.whereMoon(show.now, show.stretch) : ""
            color: parent.color
            style: parent.style
            styleColor: parent.styleColor
            font.pixelSize: Math.max(12, parent.font.pixelSize * .72)
        }
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 600 } }
    }
}
