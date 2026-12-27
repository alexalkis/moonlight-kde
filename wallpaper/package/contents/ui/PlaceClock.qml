// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.plasma.clock

// How far the clock of a place is ahead of UTC. JavaScript in QML knows no time zones but
// the computer's own. Plasma's clock does, and gives the place's time as if it were ours.
Item {
    id: root
    property string zone
    signal changed                      // another place, or its clock was put forward or back
    function offset() {
        const quarter = 900000, ours = -new Date().getTimezoneOffset() * 60000
        return ours + Math.round((clock.dateTime.getTime() - Date.now()) / quarter) * quarter
    }
    Clock {
        id: clock
        timeZone: root.zone             // not parent.zone: a Clock is no Item and has no parent here
        onTimeZoneChanged: root.changed()
    }
}
