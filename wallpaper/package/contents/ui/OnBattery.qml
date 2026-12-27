// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.plasma.private.battery

Item {
    readonly property bool on: control.hasInternalBatteries && !control.pluggedIn
    BatteryControlModel { id: control }
}
