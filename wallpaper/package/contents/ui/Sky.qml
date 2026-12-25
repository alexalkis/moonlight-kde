import QtQuick
import "sky.mjs" as Astro
import "colours.mjs" as Colours

// The picture, for one moment and one place. It draws when something it shows changes and
// at no other time. Nothing in here needs Plasma.
Item {
    id: sky

    property double now                 // ms since 1970, UTC
    property real latitude: 37.98
    property real longitude: 23.73
    property real looking: 90           // which way: 0 north, 90 east
    property real milkyWay: 0.62        // 0 to 1
    property bool planets: true
    property bool cityLights: true
    property bool clouds: true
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
    readonly property real age: Astro.moonAge(now)

    function direction(v) { return Qt.vector3d(v[0], v[1], v[2]) }
    function wanderer(i) { return wanderers ? Qt.vector4d(...wanderers[i]) : Qt.vector4d(0, 0, 0, 9) }

    Image { id: stars; source: "../images/stars.png"; visible: false; smooth: false }
    Image { id: milky; source: "../images/milky.png"; visible: false }
    Image { id: moonFace; source: "../images/moon.png"; visible: false; mipmap: true }
    Image { id: cloudBank; source: "../images/clouds.png"; visible: false }
    Image { id: land; source: sky.panorama ? "../images/land-wide.png" : "../images/land.png"; visible: false; mipmap: true }
    Image { id: city; source: !sky.cityLights ? "" : sky.panorama ? "../images/lights-wide.png" : "../images/lights.png"; visible: false; mipmap: true }
    Image { id: lines; source: sky.constellations ? "../images/figures.png" : ""; visible: false; smooth: false }

    ShaderEffect {
        id: effect
        anchors.fill: parent
        visible: !sky.broken
        blending: false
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
        property real moonLight: 0.6 + 0.4 * Astro.moonLit(sky.age)
        property real moonLean: Astro.moonLean(sky.latitude, sky.looking) * Math.PI / 180

        property real milky: sky.milkyWay * 1.35
        property real clouds: sky.clouds ? 1 : 0
        // They move only when the sky does: some 6 pixels of a 4K screen a minute.
        property real drift: (sky.now / 70e6) % 1
        property real planets: sky.planets ? 1 : 0
        property real lights: sky.cityLights ? 1 : 0
        property real figures: sky.constellations ? 0.34 : 0

        property var starMap: stars
        property var milkyMap: milky
        property var moonMap: moonFace
        property var cloudMap: cloudBank
        property var landMap: land
        property var lightsMap: sky.cityLights ? city : stars
        property var figureMap: sky.constellations ? lines : stars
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
