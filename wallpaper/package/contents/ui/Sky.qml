// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import "meteors.mjs" as Meteors
import "sky.mjs" as Astro
import "colours.mjs" as Colours
import "weather.mjs" as Weather
import "city.mjs" as City

// The picture, for one moment and one place. It draws when something it shows changes and
// at no other time. Nothing in here needs Plasma.
Item {
    id: sky

    property double now                 // ms since 1970, UTC
    property real latitude: 37.98
    property real longitude: 23.73
    property real clockAhead: longitude * 240000    // of UTC, in ms: the city's hours; by the sun if nobody says
    property real looking: 90           // which way: 0 north, 90 east
    property real milkyWay: 0.22        // base strength, 0 to 1
    property bool planets: true
    property bool cityLights: true
    property bool clouds: true
    property bool liveWeather: false
    property var observation: null
    property bool moving: true
    property bool resting: false
    property bool fresh: false          // just come into view: new weather is there at once
    property bool catchingUp: false     // turning quickly from an earlier moment to now
    // What is being played, if anything: night, eclipse or shower. It has the usual clouds,
    // where the clock puts them: today's weather might hide it, and is not that night's.
    property string show: ""
    property string lastShow: ""
    readonly property var targetWeather: liveWeather && observation && !show
                                         ? Weather.target(observation, looking) : Weather.manual
    property var priorWeather: null
    property real blend: 1
    property double blendStart: 0
    property real windOffset: 0
    readonly property real blown: show ? 0 : windOffset
    function amount(field) {
        if (!clouds && (field === "clouds" || field === "cover")) return 0
        return blend === 1 ? targetWeather[field]
                           : priorWeather[field] * (1 - blend) + targetWeather[field] * blend
    }
    // Sample a minute-long dissolve without running the entire sky at screen refresh rate.
    property var lastWeather: null
    // Switching off must also finish a fade already returning to manual weather.
    onLiveWeatherChanged: if (!liveWeather) blend = 1
    onTargetWeatherChanged: {
        if (show !== lastShow || fresh) blend = 1       // the picture dissolves already, or nobody saw the old
        else if (liveWeather && lastWeather) {
            const previous = {}
            for (const field of ["clouds", "cover", "haze", "drift", "rain", "snow", "wet", "snowed"])
                previous[field] = blend === 1 ? lastWeather[field]
                    : priorWeather[field] * (1 - blend) + lastWeather[field] * blend
            priorWeather = previous
            blendStart = Date.now()
            blend = 0
        }
        lastWeather = targetWeather
        lastShow = show
    }
    Timer {
        running: sky.blend < 1 && !sky.resting
        repeat: true
        interval: 2000
        onTriggered: sky.blend = Math.min(1, Math.max(0, (Date.now() - sky.blendStart) / 60000))
    }
    property bool shootingStars: false
    property bool lunarHalo: false
    property bool lunarCorona: false
    property bool vegetation: false
    property bool candlelight: false
    property bool distantLightning: false
    property bool constellations: false
    readonly property bool broken: GraphicsInfo.api === GraphicsInfo.Software || effect.status === ShaderEffect.Error

    // How the mock-up, 3840x2160, lies on this screen. Taller screens get more sky. Where
    // there is no room for its whole width it keeps the right, with the moon and the
    // Acropolis; wider screens get more hills, which are painted out to twice the width.
    readonly property real pixels: Screen.devicePixelRatio
    readonly property real across: Math.max(1, width * pixels)
    readonly property real down: Math.max(1, height * pixels)
    readonly property real unit: across / down >= 16 / 9 ? Math.max(down / 2160, across / 7680)
                                                         : Math.max(across / 3840, down / 2700)
    readonly property real wide: across / unit
    readonly property real fromX: wide >= 3840 ? 1920 - wide / 2 : 3840 - wide
    readonly property real fromY: 2160 - down / unit
    readonly property bool panorama: wide > 3840.5

    readonly property var view: Astro.view(now, latitude, longitude, looking)
    readonly property var wanderers: planets ? Astro.planets(now) : null
    readonly property var life: City.life(now, clockAhead)
    readonly property real age: Astro.moonAge(now)
    readonly property real illumination: Astro.moonLit(age)
    readonly property var eclipse: Astro.lunarEclipse(now)

    readonly property real effectiveMilkyWay: milkyWayStrength(illumination, eclipse.blood)

    function milkyWayStrength(lit, coverage = 0) {
        if (lit < 0.8) return milkyWay
        // Interpolate by the fraction of the Moon inside Earth's umbra.
        // The 25% point (22) falls halfway along the first segment.
        let percent
        if (coverage <= 0.5)
            percent = 12 + (32 - 12) * coverage / 0.5
        else if (coverage <= 0.8)
            percent = 32 + (45 - 32) * (coverage - 0.5) / 0.3
        else
            percent = 45 + (62 - 45) * (coverage - 0.8) / 0.2
        return Math.min(1, milkyWay * percent / 22)
    }

    function direction(v) { return Qt.vector3d(v[0], v[1], v[2]) }
    function wanderer(i) { return wanderers ? Qt.vector4d(...wanderers[i]) : Qt.vector4d(0, 0, 0, 9) }

    // Count only visible sky updates. Hiding the desktop suspends the wait
    // and cancels current effects. No animation clock runs between events.
    property real waitSeconds: 480 + Math.random() * 720
    property double previousTime: 0
    property real flight: 1
    property vector4d track
    property bool fragment: false
    readonly property bool observing: shootingStars && !broken && visible
    readonly property bool storm: distantLightning && targetWeather.storm && moving && !broken && visible
    property real lightningWait: 60 + Math.random() * 120
    property real lightningX: 0
    property real pulse: 0
    // Narrow screens crop the chapel out. Only wake the timer for a short
    // flutter while the chapel is in view, then leave the windows steady.
    readonly property bool chapelVisible: candlelight && !broken && visible && fromX < 780
    property int candleStep: 0
    property real candleSeed: 0
    property real candleWait: 0
    onChapelVisibleChanged: if (!chapelVisible) candleStep = 0
    Timer {
        interval: 110
        repeat: true
        running: sky.chapelVisible && sky.candleStep > 0
        onTriggered: sky.candleStep = (sky.candleStep + 1) % 16
    }
    onStormChanged: if (!storm) flash.stop()
    onObservingChanged: if (!observing) streak.stop()
    onNowChanged: {
        const elapsed = (now - previousTime) / 1000
        previousTime = now
        if (catchingUp || elapsed <= 0 || elapsed > 15) return
        // Integrate the difference from the usual drift. A new wind must not
        // multiply the Unix timestamp and teleport the cloud pattern.
        if (moving && liveWeather && (observation || blend < 1))
            windOffset = (windOffset + elapsed * (amount("drift") - 1)) % 30100000
        if (chapelVisible && !candleStep) {
            candleWait -= elapsed
            if (candleWait <= 0) {
                candleWait = 15 + Math.random() * 25
                candleSeed = Math.random() * 6.283185
                candleStep = 1
            }
        }
        if (storm) {
            lightningWait -= elapsed
            if (lightningWait <= 0 && !streak.running) {
                lightningWait = 720 + Math.random() * 960
                lightningX = fromX + wide * (.18 + .52 * Math.random())
                flash.start()
                return
            }
        }
        if (!observing || flash.running) return
        const radiant = Meteors.shower(now, view)
        waitSeconds -= elapsed * (radiant ? 4 : 1)
        if (waitSeconds > 0) return
        if (shoot(radiant, 900 + 600 * Math.random())) waitSeconds = 480 + Math.random() * 720
    }
    function shoot(radiant, ms) {
        const path = Meteors.track(fromX, fromY, wide, radiant)
        if (!path) return false
        track = Qt.vector4d(...path)
        fragment = Math.random() < .18
        streak.duration = Math.round(ms)
        streak.start()
        return true
    }
    // In a show they come by the clock on the wall: a few in a night, or a shower.
    readonly property bool showering: show === "shower"
    Timer {
        running: !sky.broken && sky.visible && (sky.showering || sky.show === "night" && sky.shootingStars)
        repeat: true
        interval: sky.showering ? 150 : 5000
        onRunningChanged: if (!running) streak.stop()
        onTriggered: {
            if (!sky.showering) interval = 4000 + 3500 * Math.random()
            else if (streak.running || Math.random() < .5) return
            sky.shoot(Meteors.shower(sky.now, sky.view), sky.showering ? 450 + 350 * Math.random() : 1100)
        }
    }
    // One muted sheet of light with a slower afterglow, behind the hills.
    SequentialAnimation {
        id: flash
        NumberAnimation { target: sky; property: "pulse"; from: 0; to: 1; duration: 140; easing.type: Easing.OutQuad }
        NumberAnimation { target: sky; property: "pulse"; from: 1; to: 0; duration: 850; easing.type: Easing.OutCubic }
        onStopped: sky.pulse = 0
    }
    NumberAnimation {
        id: streak
        target: sky
        property: "flight"
        from: 0
        to: 1
        onStopped: sky.flight = 1
    }

    Image { id: stars; source: "../images/stars.png"; visible: false; smooth: false }
    Image { id: milky; source: "../images/milky.png"; visible: false }
    Image { id: moonFace; source: "../images/moon.png"; visible: false; mipmap: true }
    Image { id: cloudBank; source: "../images/clouds.png"; visible: false }
    Image { id: puffCube; source: "../images/puff.png"; visible: false }
    Image { id: land; source: sky.panorama ? "../images/land-wide.png" : "../images/land.png"; visible: false; mipmap: true }
    Image { id: silver; source: sky.panorama ? "../images/silver-wide.png" : "../images/silver.png"; visible: false; mipmap: true }
    // How the land faces and what can lie on it: only on nights when that shows.
    readonly property bool answering: !broken && (amount("wet") > 0 || amount("snowed") > 0 || storm || eclipse.blood > 0
                                                  || show === "eclipse")     // before it begins, or it would stutter
    Image { id: relief; source: !sky.answering ? "" : sky.panorama ? "../images/relief-wide.png" : "../images/relief.png"; visible: false; mipmap: true }
    Image { id: city; source: !sky.cityLights ? "" : sky.panorama ? "../images/lights-wide.png" : "../images/lights.png"; visible: false; mipmap: true }
    Image { id: lines; source: sky.constellations ? "../images/figures.png" : ""; visible: false; smooth: false }

    // The clouds take the graphics card longer than all the rest, and are soft: so they are
    // drawn at half the size, once for every time the sky moves. While it turns to catch up it
    // moves sixty times a second, and nobody can look closely: a quarter will do.
    ShaderEffect {
        id: cloudLayer
        readonly property bool on: !sky.broken && cover > 0
        readonly property int coarse: sky.catchingUp ? 4 : 2
        anchors.fill: parent
        visible: false
        blending: false
        layer.enabled: on
        layer.smooth: true
        layer.format: ShaderEffectSource.RGBA16F        // in eight bits the dark ones have steps
        layer.textureSize: Qt.size(Math.ceil(sky.across / coarse), Math.ceil(sky.down / coarse))
        fragmentShader: "clouds.frag.qsb"

        property size size: effect.size
        property point origin: effect.origin
        property real unit: effect.unit
        property point moonAt: effect.moonAt
        property real moonLight: effect.moonLight
        property real eclipseBlood: effect.eclipseBlood
        property real cover: effect.cover
        property real wet: Math.min(1, 3 * Math.max(sky.amount("rain"), sky.amount("snow")))
        // Across the zenith in some hours: two pixels of a 4K screen each time it is drawn.
        property real drift: ((sky.now / 1000 + sky.blown) / 700000) % 1
        property real lights: effect.lights
        property color halo: Colours.halo
        property color eclipseColour: Colours.eclipse
        property color cloud: Colours.cloud
        property color haze: Colours.haze
        property color sky2: Colours.sky[2]
        property var puffMap: puffCube
        property var cloudMap: cloudBank
    }

    ShaderEffect {
        id: effect
        anchors.fill: parent
        visible: !sky.broken
        blending: false
        // Keep the picture. Anything else that moves in the window, a raindrop or a widget,
        // makes Qt draw all of it again, and without this that means the whole sky.
        layer.enabled: true
        layer.textureSize: Qt.size(Math.round(sky.across), Math.round(sky.down))
        fragmentShader: "sky.frag.qsb"

        property size size: Qt.size(sky.across, sky.down)
        property point origin: Qt.point(sky.fromX, sky.fromY)
        property real unit: sky.unit
        property vector3d rightward: sky.direction(sky.view.right)
        property vector3d upward: sky.direction(sky.view.up)
        property vector3d onward: sky.direction(sky.view.ahead)
        property point landSpan: sky.panorama ? Qt.point(-1920, 7680) : Qt.point(0, 3840)

        property color sky0: Colours.sky[0]
        property color sky1: Colours.sky[1]
        property color sky2: Colours.sky[2]
        property color sky3: Colours.sky[3]
        property color sky4: Colours.sky[4]
        property color sky5: Colours.sky[5]
        property color halo: Colours.halo
        property color milkyColour: Colours.milky
        property color haze: Colours.haze
        property color flood: Colours.flood
        property color cloud: Colours.cloud
        property color cold: Colours.cold
        property color warm: Colours.warm
        property color earthshine: Colours.earthshine
        property color figure: Colours.figure
        property color eclipseColour: Colours.eclipse
        property color nebulaColour: Colours.nebula

        property vector4d planet0: sky.wanderer(0)
        property vector4d planet1: sky.wanderer(1)
        property vector4d planet2: sky.wanderer(2)
        property vector4d planet3: sky.wanderer(3)
        property vector4d planet4: sky.wanderer(4)
        property color planetColour0: Colours.planets[0]
        property color planetColour1: Colours.planets[1]
        property color planetColour2: Colours.planets[2]
        property color planetColour3: Colours.planets[3]
        property color planetColour4: Colours.planets[4]

        // The moon stays at the upper right: it is where the theme's light comes from. Its
        // phase is real, but it never wanes past a thread or takes all its light with it.
        readonly property real thread: 24
        property point moonAt: Qt.point(sky.fromX + sky.wide - 340, sky.fromY + 330)
        property real moonAge: Math.max(thread, Math.min(360 - thread, sky.age)) * Math.PI / 180
        property real moonLight: 0.6 + 0.4 * sky.illumination * (1 - 0.85 * sky.eclipse.dim)
        property real moonLean: Astro.moonLean(sky.latitude, sky.looking) * Math.PI / 180

        property real phaseLight: sky.illumination * (1 - 0.88 * sky.eclipse.dim)
        property vector4d eclipseShadow: Qt.vector4d(sky.eclipse.x, sky.eclipse.y, sky.eclipse.umbra, sky.eclipse.penumbra)
        property real eclipseBlood: sky.eclipse.blood
        property real highDrift: ((sky.now / 1000 + sky.blown) / 43000) % 1
        property vector4d meteor: sky.track
        property real flight: sky.flight
        property real fragment: sky.fragment ? 1 : 0
        property real lunarRing: sky.lunarHalo ? 1 : 0
        property real corona: sky.lunarCorona ? 1 : 0
        property real foliage: sky.vegetation ? 1 : 0
        property real flame: sky.candleStep / 16
        property real seed: sky.candleSeed
        property real pulse: sky.storm ? sky.pulse : 0
        property real lightningX: sky.lightningX
        property real milky: sky.effectiveMilkyWay * 1.35
        property real clouds: sky.amount("clouds")
        property real cover: sky.amount("cover")
        property real mist: sky.amount("haze")
        property real wet: sky.amount("wet")
        property real awake: sky.life.awake
        property real risen: sky.life.risen
        property real cars: sky.life.cars
        property real snowed: sky.amount("snowed")
        property real planets: sky.planets ? 1 : 0
        property real lights: sky.cityLights ? 1 : 0
        property real figures: sky.constellations ? 0.34 : 0

        property var starMap: stars
        property var puffs: cloudLayer.on ? cloudLayer : stars
        property var milkyMap: milky
        property var moonMap: moonFace
        property var cloudMap: cloudBank
        property var silverMap: silver
        property var landMap: land
        property var reliefMap: sky.answering ? relief : stars
        property var lightsMap: sky.cityLights ? city : stars
        property var figureMap: sky.constellations ? lines : stars
    }

    Precipitation {
        anchors.fill: parent
        rain: sky.broken ? 0 : sky.amount("rain")
        snow: sky.broken ? 0 : sky.amount("snow")
        wind: sky.amount("drift")
        moving: sky.moving && sky.visible
    }

    // Without a graphics card there is no shader: the mock-up's own picture, then.
    Image {
        anchors.fill: parent
        visible: sky.broken
        source: sky.broken ? "../images/still.jpg" : ""
        fillMode: Image.PreserveAspectCrop
        horizontalAlignment: Image.AlignRight
    }
}
