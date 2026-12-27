// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "places.mjs" as Places

// The page in Plasma's own Desktop and Wallpaper dialog. It puts its values into the
// cfg_ properties, and its labels in line with the ones above.
Kirigami.FormLayout {
    id: root
    twinFormLayouts: parentLayout ? [parentLayout] : []
    property alias formLayout: root
    property var configDialog
    property var parentLayout
    property var wallpaperConfiguration

    property string cfg_Place
    property int cfg_Looking
    property alias cfg_RealTime: realTime.checked
    property int cfg_Hour
    property int cfg_MilkyWay
    property alias cfg_LiveWeather: liveWeather.checked
    property alias cfg_WeatherKey: keyField.text
    property alias cfg_Planets: planets.checked
    property alias cfg_CityLights: cityLights.checked
    property alias cfg_Clouds: clouds.checked
    property alias cfg_ShootingStars: shootingStars.checked
    property alias cfg_LunarHalo: lunarHalo.checked
    property alias cfg_LunarCorona: lunarCorona.checked
    property alias cfg_ForegroundVegetation: vegetation.checked
    property alias cfg_ChapelCandlelight: candlelight.checked
    property alias cfg_DistantLightning: distantLightning.checked
    property alias cfg_Constellations: constellations.checked
    property string cfg_PlaceDefault
    property int cfg_LookingDefault
    property bool cfg_RealTimeDefault
    property int cfg_HourDefault
    property int cfg_MilkyWayDefault
    property bool cfg_LiveWeatherDefault
    property string cfg_WeatherKeyDefault
    property bool cfg_PlanetsDefault
    property bool cfg_CityLightsDefault
    property bool cfg_CloudsDefault
    property bool cfg_ShootingStarsDefault
    property bool cfg_LunarHaloDefault
    property bool cfg_LunarCoronaDefault
    property bool cfg_ForegroundVegetationDefault
    property bool cfg_ChapelCandlelightDefault
    property bool cfg_DistantLightningDefault
    property bool cfg_ConstellationsDefault

    QQC2.ComboBox {
        id: place
        Kirigami.FormData.label: i18n("Sky over:")
        Layout.preferredWidth: Kirigami.Units.gridUnit * 14
        model: Places.all
        textRole: "name"
        currentIndex: Places.index(root.cfg_Place)
        onActivated: index => root.cfg_Place = Places.all[index].zone

        // There are four hundred. The list opens at the one that is chosen, and typing finds
        // another: "syd", not s, then y, then d. An open list has the keyboard, so it hands
        // the keys back.
        property string typed
        function reveal() {
            popup.currentIndex = currentIndex
            popup.contentItem.positionViewAtIndex(currentIndex, ListView.Center)
        }
        Component.onCompleted: popup.contentItem.Keys.forwardTo = [finder]
        Connections { target: place.popup; function onOpened() { place.reveal() } }
        Timer { id: pause; interval: 1200; onTriggered: place.typed = "" }
        Item {
            id: finder
            Keys.onPressed: event => {
                const key = event.text.toLowerCase()
                event.accepted = key > " " && key !== "\x7f" && !(event.modifiers & (Qt.ControlModifier | Qt.AltModifier))
                                 || key === " " && place.typed !== ""
                if (!event.accepted) return
                place.typed += key
                pause.restart()
                const i = Places.all.findIndex(p => p.name.toLowerCase().startsWith(place.typed))
                if (i < 0) return
                root.cfg_Place = Places.all[i].zone
                if (place.popup.visible) place.reveal()
            }
        }
        Keys.forwardTo: [finder]
    }

    RowLayout {
        Kirigami.FormData.label: i18n("Looking:")
        Kirigami.FormData.buddyFor: looking
        spacing: Kirigami.Units.largeSpacing
        QQC2.ComboBox {
            id: looking
            // Compass bearings. Only the bearing is kept, so a custom one that has a name comes
            // back under its name.
            readonly property var bearings: [90, 180, 270, 0]
            readonly property int named: bearings.indexOf(root.cfg_Looking)
            property bool custom
            model: [i18n("East"), i18n("South"), i18n("West"), i18n("North"), i18n("Custom")]
            currentIndex: custom || named < 0 ? 4 : named
            onActivated: index => {
                custom = index === 4
                if (!custom) root.cfg_Looking = bearings[index]
            }
        }
        QQC2.SpinBox {
            visible: looking.currentIndex === 4
            from: 0
            to: 359
            wrap: true
            editable: true
            live: true          // or a number typed just before Apply would be lost
            value: root.cfg_Looking
            onValueModified: {
                looking.custom = true       // also when it passes one that has a name
                root.cfg_Looking = value
            }
            Accessible.name: i18n("Compass bearing in degrees")
        }
        QQC2.Label {
            visible: looking.currentIndex === 4
            text: i18n("° (0 north, 90 east)")
            color: Kirigami.Theme.disabledTextColor
        }
    }

    RowLayout {
        Kirigami.FormData.label: i18n("Real time:")
        Kirigami.FormData.buddyFor: realTime
        spacing: Kirigami.Units.largeSpacing
        QQC2.Switch { id: realTime }
        QQC2.Label {
            text: i18n("Stars and moon as they are now")
            color: Kirigami.Theme.disabledTextColor
            enabled: realTime.checked
        }
    }

    QQC2.ComboBox {
        Kirigami.FormData.label: i18n("Always at:")
        enabled: !realTime.checked
        model: Array.from({ length: 24 }, (_, h) => String(h).padStart(2, "0") + ":00")
        currentIndex: root.cfg_Hour
        onActivated: index => root.cfg_Hour = index
    }

    QQC2.Slider {
        id: milkyWay
        Kirigami.FormData.label: i18n("Milky Way:")
        Layout.preferredWidth: place.width
        from: 0
        to: 100
        value: root.cfg_MilkyWay
        onMoved: root.cfg_MilkyWay = Math.round(value)
        Accessible.name: i18n("How strong the Milky Way is")
    }

    QQC2.CheckBox {
        id: liveWeather
        Kirigami.FormData.label: i18n("Live weather:")
        text: i18n("Use OpenWeatherMap for the selected city")
    }

    Weather {
        id: check
        automatic: false
        place: Places.find(root.cfg_Place)
        apiKey: liveWeather.checked ? keyField.text : ""
    }
    RowLayout {
        visible: liveWeather.checked
        Kirigami.FormData.label: i18n("API key:")
        Kirigami.FormData.buddyFor: keyField
        QQC2.TextField {
            id: keyField
            Layout.preferredWidth: place.width
            echoMode: TextInput.Password
            placeholderText: i18n("OpenWeatherMap key")
        }
        QQC2.Button {
            text: i18n("Check key")
            enabled: check.available && !check.pending
            onClicked: check.refresh()
        }
    }
    QQC2.Label {
        visible: liveWeather.checked
        Layout.preferredWidth: place.width + Kirigami.Units.gridUnit * 5
        wrapMode: Text.WordWrap
        color: check.status === "rejected" ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.textColor
        text: {
            if (!check.available) return i18n("Without a key, manual settings apply. Plasma saves the key locally in plain text.")
            if (check.status === "rejected") return i18n("OpenWeatherMap rejected the key. Check that it is active. Manual settings apply.")
            if (check.status === "checking") return i18n("Checking with OpenWeatherMap…")
            if (check.status === "offline") return i18n("Weather unavailable. A recent observation or manual settings will be used.")
            return (check.status === "ok" ? i18n("Key accepted. ") : "")
                + i18n("Plasma stores the key in plain text. Enable Clouds and Distant lightning below to show them when conditions match.")
        }
    }

    GridLayout {
        Kirigami.FormData.label: i18n("Show:")
        columns: 2
        columnSpacing: Kirigami.Units.gridUnit * 2
        QQC2.CheckBox { id: planets; text: i18n("Planets") }
        QQC2.CheckBox { id: cityLights; text: i18n("City lights") }
        QQC2.CheckBox { id: clouds; text: i18n("Clouds") }
        QQC2.CheckBox { id: constellations; text: i18n("Constellations") }
        QQC2.CheckBox { id: lunarHalo; text: i18n("Lunar halo") }
        QQC2.CheckBox { id: lunarCorona; text: i18n("Lunar corona") }
        QQC2.CheckBox { id: vegetation; text: i18n("Foreground vegetation") }
        QQC2.CheckBox { id: candlelight; text: i18n("Chapel candlelight"); enabled: realTime.checked }
        QQC2.CheckBox { id: distantLightning; text: i18n("Distant lightning"); enabled: realTime.checked }
        QQC2.CheckBox { id: shootingStars; text: i18n("Shooting stars"); enabled: realTime.checked }
    }
}
