#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Exercise the packaged WallpaperItem in a real, disposable Plasma session.
set -eu
cd "$(dirname "$(realpath "$0")")/../.."
home=$(mktemp -d)
cleanup() {
    # D-Bus services can still flush settings as the private session closes.
    # Retry only removal, and report a persistent failure on the final attempt.
    local delay
    for delay in 0.1 0.2 0.4 0.8; do
        if rm -rf -- "$home" 2>/dev/null; then return 0; fi
        sleep "$delay"
    done
    rm -rf -- "$home"
}
trap cleanup EXIT
mkdir -m 700 "$home/run" "$home/.config"
mkdir -p "$home/.local/share"
cp -r dist/share/plasma "$home/.local/share/"
echo -e '[KDE]\nLookAndFeelPackage=moonlight' > "$home/.config/kdeglobals"
ui=$home/.local/share/plasma/wallpapers/moonlight.sky/contents/ui
# Add a probe to the private copy only. Loading the page in the wallpaper's
# context also supplies Plasma's translation functions and real KConfig values.
sed -i '$d' "$ui/main.qml"
cat >> "$ui/main.qml" <<'QML'
    Loader {
        source: "config.qml"
        onLoaded: Qt.callLater(() => {
            if (!root.begun || picture.broken || !root.configuration.Place || !item.formLayout) {
                console.error("Moonlight startup failed")
                return
            }
            item.cfg_Place = root.configuration.Place
            item.cfg_Looking = root.configuration.Looking
            if (item.cfg_Place === "Europe/Athens" && item.cfg_Looking === 90)
                console.log("Moonlight desktop and settings ready")
        })
    }
}
QML
cat > "$home/start" <<'SH'
#!/bin/bash
set -eu
dbus-update-activation-environment WAYLAND_DISPLAY
plasmashell --no-respawn > "$HOME/log" 2>&1 &
pid=$!
stop_shell() {
    # Give the shell time to save its settings before KWin exits. Some virtual
    # sessions hang on shutdown, so bound the wait for this child only.
    kill "$pid" || return 1
    for _ in {1..50}; do
        if ! kill -0 "$pid" 2>/dev/null; then
            wait "$pid" || [[ $? == 143 ]]  # normal exit or SIGTERM
            return
        fi
        sleep .1
    done
    echo "Stopping unresponsive test plasmashell after 5 seconds" >&2
    kill -KILL "$pid" || return 1
    wait "$pid" || [[ $? == 137 ]]
}
trap 'stop_shell || true' EXIT
for i in {1..150}; do
    kill -0 "$pid" || exit 1
    if grep -q 'Moonlight desktop and settings ready' "$HOME/log"; then
        sleep 1
        trap - EXIT
        stop_shell
        touch "$HOME/passed"
        exit 0
    fi
    sleep .2
done
exit 1
SH
chmod +x "$home/start"
env -i HOME="$home" PATH=/usr/bin:/bin LANG=C.UTF-8 QT_QPA_PLATFORM=wayland XDG_MENU_PREFIX=plasma- XDG_RUNTIME_DIR="$home/run" \
    dbus-run-session -- kwin_wayland --virtual --no-lockscreen --no-global-shortcuts \
    --exit-with-session "$home/start" || { cat "$home/log"; exit 1; }
cat "$home/log"
test -f "$home/passed"
if grep -E 'moonlight.sky/.*(Error:|is not installed|is not a type|is unavailable|Cannot assign)' "$home/log"; then exit 1; fi
