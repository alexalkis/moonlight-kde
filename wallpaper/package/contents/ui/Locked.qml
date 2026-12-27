// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.plasma.workspace.dbus as DBus

// Whether the session is locked. Plasma makes a new wallpaper when a screen comes back, and a
// monitor that wakes up does that behind the lock: the signal is long past by then, so ask. Until
// the answer is there it counts as locked.
Item {
    id: root
    property bool on: true
    DBus.SignalWatcher {
        busType: DBus.BusType.Session
        service: "org.freedesktop.ScreenSaver"
        path: "/org/freedesktop/ScreenSaver"
        iface: "org.freedesktop.ScreenSaver"
        function dbusActiveChanged(active) { root.on = Boolean(active) }
    }
    Component.onCompleted: DBus.SessionBus.asyncCall({
        service: "org.freedesktop.ScreenSaver",
        path: "/org/freedesktop/ScreenSaver",
        iface: "org.freedesktop.ScreenSaver",
        member: "GetActive"
    }, reply => root.on = Boolean(reply.value), () => root.on = false)
}
