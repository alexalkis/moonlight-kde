// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtCore
import QtQuick
import QtQuick.Window
import org.kde.kirigami as Kirigami

// The splash screen: the moon alone on black, coming out of a total eclipse while Plasma loads. The desktop
// closes it when it is ready, and it is gone in that moment, so what follows is not done here: KWin still has
// its last picture, and ../../effect flies the moon in it to its place in the wallpaper.
Rectangle {
    id: root
    color: "black"

    // Plasma counts to 6: startplasma, kcminit, ksmserver at 5, and at 6, about a second later, the desktop.
    property int stage
    property real t: 0
    readonly property bool still: Kirigami.Units.longDuration <= 1
    readonly property bool broken: GraphicsInfo.api === GraphicsInfo.Software || moon.status === ShaderEffect.Error

    // It waits with the first sliver of light until only the desktop is left to load.
    FrameAnimation {
        running: !root.still && !root.broken && root.t < 1.5
        onTriggered: {
            const next = root.t + Math.min(frameTime, .05)
            root.t = root.stage < 5 ? Math.min(.42, next) : next
        }
    }

    // How far the shadow is: 0 the moon is deep in it, .2 about to come out, .6 out of the umbra, 1 clear.
    readonly property var way: [[.1, 0], [.42, .2], [1.12, .6], [1.4, 1]]
    function shadowAt(t) {
        if (still || t >= 1.4) return 1
        const i = way.findIndex(w => t < w[0])
        return i < 1 ? 0 : way[i-1][1] + (way[i][1] - way[i-1][1]) * (t - way[i-1][0]) / (way[i][0] - way[i-1][0])
    }

    // The scale of the wallpaper (Sky.qml), whose moon has a radius of 92. The effect works it out the same way.
    readonly property real unit: width / height >= 16 / 9 ? Math.max(height / 2160, width / 7680) : Math.max(width / 3840, height / 2700)
    readonly property real radius: Math.min(92 * 4.5 * unit, .4 * Math.min(width, height))

    // How the wallpaper's moon leans depends on the place and on which way it looks. It keeps that in a file.
    property real lean: 62.02
    Settings {
        location: StandardPaths.writableLocation(StandardPaths.GenericCacheLocation) + "/moonlight/moon.ini"
        Component.onCompleted: {        // not in a binding: that would ask before it knows which file
            const v = Number(value("lean", root.lean))
            if (Math.abs(v) <= 180) root.lean = v
        }
    }

    Image { id: face; source: "moon.jpg"; visible: false; mipmap: true }
    Image {             // without a graphics card: the full moon, standing still
        source: root.broken ? "full.png" : ""
        anchors.centerIn: parent
        width: 2 * root.radius; height: width
        rotation: root.lean
        smooth: true
    }
    ShaderEffect {
        id: moon
        visible: !root.broken
        anchors.centerIn: parent
        width: 2 * root.radius + 4; height: width
        fragmentShader: "moon.frag.qsb"
        property real span: width / 2 / root.radius                          // of this square, in radii of the moon
        property real pixels: root.radius * Screen.devicePixelRatio
        property real shadow: root.shadowAt(root.t)
        property real light: root.still ? 1 : Math.min(1, root.t / .2)
        property real lean: root.lean * Math.PI / 180
        property var moonMap: face
    }

    // For the effect, in the corner, too dark to see: that this is our splash, and how the moon leans.
    readonly property int notch: Math.round((lean + 180) / 360 * 4095)
    Row {
        Rectangle { width: 4; height: 4; color: Qt.rgba(3 / 255, 1 / 255, 4 / 255, 1) }
        Rectangle { width: 4; height: 4; color: Qt.rgba((root.notch >> 8) / 255, (root.notch >> 4 & 15) / 255, (root.notch & 15) / 255, 1) }
    }
}
