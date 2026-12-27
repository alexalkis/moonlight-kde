// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import "sky.mjs" as Astro

// The moment on show. Usually it is just put right. When the sky comes back into view after
// a while, `glide` turns it from where it was last seen to where it is now.
Item {
    id: root
    property double now: Date.now()
    property bool still: false          // animations are switched off in System Settings
    readonly property bool gliding: turning.running

    function jump(moment) {
        turning.stop()
        now = moment
    }
    function glide(moment) {
        if (gliding) return
        const way = still ? null : Astro.catchUp(now, moment)
        if (!way) { jump(moment); return }
        turning.from = way.from
        turning.to = moment
        turning.duration = way.duration
        turning.start()
    }
    // Halfway, as if it had only got that far. The next glide takes it from there.
    function pause() { turning.stop() }

    NumberAnimation {
        id: turning
        target: root
        property: "now"
        easing.type: Easing.InOutQuad
    }
}
