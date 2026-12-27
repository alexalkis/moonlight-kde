// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick

// Lies over a picture. `into` keeps what it looks like, changes it, and lets the old fade
// away. Between times it holds no copy. Called again before that, it does both changes.
ShaderEffectSource {
    id: root
    property Item picture
    property var change: null
    live: false
    visible: sourceItem !== null

    function into(what, ms = 900) {
        const before = change
        fade.stop()
        fade.duration = ms
        change = before ? () => { before(); what() } : what
        opacity = 1
        sourceItem = picture
        scheduleUpdate()
        late.restart()
    }
    // Nobody is looking: whatever was to change is somebody else's business now.
    function drop() {
        late.stop()
        fade.stop()
        change = null
        sourceItem = null
    }
    function go() {
        late.stop()
        if (!change) return
        const now = change
        change = null
        now()
        fade.start()
    }
    onScheduledUpdateCompleted: go()
    Timer { id: late; interval: 500; onTriggered: root.go() }      // if no picture was drawn
    NumberAnimation {
        id: fade
        target: root
        property: "opacity"
        from: 1
        to: 0
        easing.type: Easing.InOutQuad
        onFinished: root.sourceItem = null
    }
}
