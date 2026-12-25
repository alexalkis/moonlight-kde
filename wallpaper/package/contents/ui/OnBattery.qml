import QtQuick
import org.kde.plasma.private.battery

Item {
    readonly property bool on: control.hasInternalBatteries && !control.pluggedIn
    BatteryControlModel { id: control }
}
