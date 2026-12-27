// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick

// A stretch of the sky, played fast: `now` runs from one moment to another, gathers speed
// at first and slows down at the end. The present goes on meanwhile, and is not in here.
Item {
    id: root
    property string what: ""            // night, eclipse, shower, or nothing
    readonly property bool on: what !== ""
    property string last: ""            // and what it was, for as long as it takes to fade away
    property var stretch: null          // what `start` was given
    property double from: 0
    property double to: 0
    readonly property double now: from + (to - from) * way(run.duration / 1000, played)
    property real played: 0             // seconds
    signal over                         // it stands at its last picture until somebody stops it

    function way(whole, t) {
        const soft = 1.5, speed = 1 / (whole - soft), left = whole - t
        return t < soft ? speed * t * t / (2 * soft)
             : left < soft ? 1 - speed * left * left / (2 * soft) : speed * (t - soft / 2)
    }
    function start(name, its) {
        run.stop()
        stretch = its
        played = 0
        from = stretch.from
        to = stretch.to
        run.duration = stretch.seconds * 1000
        run.to = stretch.seconds
        what = last = name
        run.start()
    }
    function stop() {
        run.stop()
        what = ""
    }
    NumberAnimation {
        id: run
        target: root
        property: "played"
        from: 0
        duration: 30000
        onFinished: root.over()
    }
}
