// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.taskmanager as TaskManager
import org.kde.plasma.workspace.dbus as DBus

// Whether a maximised or full-screen window hides this screen's desktop. KWin goes on
// asking a hidden wallpaper for frames, so it has to find out by itself.
Item {
    id: root
    property alias screen: tasks.screenGeometry
    readonly property bool on: hidden && !peeking
    property bool hidden: false
    property bool peeking: false        // "show desktop"

    function look() {
        const M = TaskManager.AbstractTasksModel
        for (let i = 0; i < tasks.count; ++i) {
            const at = tasks.index(i, 0), is = role => tasks.data(at, role) === true
            if (is(M.IsWindow) && !is(M.IsMinimized) && !is(M.IsHidden) && (is(M.IsMaximized) || is(M.IsFullScreen))) {
                hidden = true
                return
            }
        }
        hidden = false
    }

    TaskManager.VirtualDesktopInfo { id: desktops }
    TaskManager.ActivityInfo { id: activities }
    TaskManager.TasksModel {
        id: tasks
        groupMode: TaskManager.TasksModel.GroupDisabled
        sortMode: TaskManager.TasksModel.SortDisabled
        filterByScreen: true
        filterByVirtualDesktop: true
        filterByActivity: true
        virtualDesktop: desktops.currentDesktop
        activity: activities.currentActivity
        onDataChanged: Qt.callLater(root.look)
        onCountChanged: Qt.callLater(root.look)
        onModelReset: Qt.callLater(root.look)
        onLayoutChanged: Qt.callLater(root.look)
    }
    DBus.SignalWatcher {
        busType: DBus.BusType.Session
        service: "org.kde.KWin"
        path: "/KWin"
        iface: "org.kde.KWin"
        function dbusshowingDesktopChanged(showing) { root.peeking = Boolean(showing) }
    }
}
