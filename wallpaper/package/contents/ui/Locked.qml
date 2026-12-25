import QtQuick
import org.kde.plasma.workspace.dbus as DBus

Item {
    id: root
    property bool on: false
    DBus.SignalWatcher {
        busType: DBus.BusType.Session
        service: "org.freedesktop.ScreenSaver"
        path: "/org/freedesktop/ScreenSaver"
        iface: "org.freedesktop.ScreenSaver"
        function dbusActiveChanged(active) { root.on = Boolean(active) }
    }
}
