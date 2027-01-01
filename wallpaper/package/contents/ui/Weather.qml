// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtCore
import "weather.mjs" as Weather

// One request at a time. Neither credentials nor response bodies go into
// the cache or diagnostics. A pending reply belongs only to its original place.
Item {
    id: feed
    visible: false
    required property var place
    required property string apiKey
    property bool automatic: true
    property bool paused: false
    property var report: null
    property var before: null           // the last report from here, however old: what fell then may still lie
    property var pending: null
    property string status: ""
    property double nextFetch: 0
    property int failures: 0            // in a row
    readonly property string station: "city_" + place.lat + "_" + place.lon
    readonly property bool available: apiKey.trim().length > 0
    property url cacheFile: StandardPaths.writableLocation(StandardPaths.GenericCacheLocation) + "/moonlight/weather.ini"
    Settings { id: cache; location: feed.cacheFile }

    function cancel() {
        const old = pending
        pending = null
        timeout.stop()
        if (old) old.abort()
    }

    function reset() {
        cancel()
        status = ""
        report = null
        before = null
        nextFetch = 0
        failures = 0
        if (!available) return
        cache.sync()
        try {
            const saved = JSON.parse(cache.value(station, "null"))
            if (saved && Weather.valid(saved)) before = saved
            if (before && Weather.fresh(before, Date.now())) report = before
        } catch (_) {}
        if (String(cache.value(station + "_rejected", false)) === "true") status = "rejected"
        if (automatic) refresh()
    }

    function refresh() {
        const now = Date.now()
        if (!Weather.fresh(report, now)) report = null
        if (paused || !available || pending || (automatic && now < nextFetch && nextFetch - now <= Weather.refresh)) return
        nextFetch = now + Weather.refresh
        const request = new XMLHttpRequest()
        pending = request
        status = "checking"
        request.onreadystatechange = function() {
            if (request !== feed.pending || request.readyState !== XMLHttpRequest.DONE) return
            timeout.stop()
            feed.pending = null
            feed.accept(request.status, request.responseText)
        }
        timeout.start()
        request.open("GET", Weather.url(place, apiKey))
        request.send()
    }

    // refresh() has set the usual wait already. A rate limit keeps it.
    function failed(code) {
        status = "offline"
        if (code === 429) return
        nextFetch = Date.now() + Weather.retry(++failures)
    }

    function accept(code, body) {
        if (code === 401 || code === 403) {
            failures = 0
            report = null
            status = "rejected"
        } else {
            let result = null
            if (code === 200) {
                try { result = Weather.read(JSON.parse(body), Date.now()) } catch (_) {}
            }
            if (!result) {
                failed(code)
                return
            }
            before = Weather.ground(result, before)
            report = before
            status = "ok"
            failures = 0
        }
        // Testing an unsaved key in the dialog must not clear a working cache.
        if (!automatic) return
        cache.setValue(station, JSON.stringify(report))
        cache.setValue(station + "_rejected", status === "rejected")
        cache.sync()
    }

    Timer {
        id: timeout
        interval: 15000
        onTriggered: { feed.cancel(); feed.failed(0) }
    }
    Timer {
        interval: 30000
        repeat: true
        running: feed.automatic && feed.available && !feed.paused
        onTriggered: feed.refresh()
    }
    onPausedChanged: if (!paused && automatic) Qt.callLater(refresh)
    onStationChanged: { cancel(); Qt.callLater(reset) }
    onApiKeyChanged: { cancel(); Qt.callLater(reset) }
    Component.onCompleted: Qt.callLater(reset)
    Component.onDestruction: cancel()
}
