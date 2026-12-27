// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick

// Separate scene-graph items, over the picture of the sky that Sky.qml keeps: the drops
// fall without the sky being worked out again.
// A fixed hour shows one still frame. Each layer wraps outside the viewport.
Item {
    id: precipitation
    required property real rain
    required property real snow
    required property real wind
    required property bool moving
    readonly property real scaleFactor: height / 1080
    clip: true

    component Shower: Repeater {
        id: shower
        required property bool flakes
        required property real intensity
        readonly property real slant: -Math.max(-3, Math.min(3, precipitation.wind)) * (flakes ? .22 : .07)
        model: Math.round(intensity * (flakes ? 120 : 180) * precipitation.width / Math.max(1, precipitation.height))
        delegate: Rectangle {
            required property int index
            readonly property real depth: .45 + .55 * ((index * .75487766) % 1)
            readonly property real start: Math.abs(Math.sin(index * 17.73) * 43758.5453) % 1
            property real phase: 0
            readonly property real fall: (start + phase) % 1
            width: Math.max(1, (shower.flakes ? 4 : 1.4) * depth * precipitation.scaleFactor)
            height: shower.flakes ? width : 27 * depth * precipitation.scaleFactor
            radius: width / 2
            color: "#c5d6ff"
            opacity: depth * (shower.flakes ? .56 : .23) * Math.min(1, shower.intensity * 5)
            rotation: -Math.atan(shower.slant) * 180 / Math.PI
            y: fall * (precipitation.height + 2 * height) - height
            x: (((index * .414214) + 2 + shower.slant * fall * precipitation.height / Math.max(1, precipitation.width)) % 1)
                * precipitation.width + (shower.flakes ? 14 * Math.sin(fall * 13 + index) : 0)
            NumberAnimation on phase {
                from: 0
                to: 1
                duration: (shower.flakes ? 11000 : 1150) / depth
                loops: Animation.Infinite
                running: precipitation.moving
            }
        }
    }
    Shower { flakes: false; intensity: precipitation.rain }
    Shower { flakes: true; intensity: precipitation.snow }
}
