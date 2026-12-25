import QtQuick
import org.kde.plasma.clock

// How far the clock of a place is ahead of UTC. JavaScript in QML knows no time zones but
// the computer's own. Plasma's clock does, and gives the place's time as if it were ours.
Item {
    property string zone
    function offset() {
        const quarter = 900000, ours = -new Date().getTimezoneOffset() * 60000
        return ours + Math.round((clock.dateTime.getTime() - Date.now()) / quarter) * quarter
    }
    Clock { id: clock; timeZone: parent.zone }
}
