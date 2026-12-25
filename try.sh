#!/bin/bash
# Moonlight in a window: a whole Plasma desktop, nested in the one you are using.
#   ./try.sh [WIDTHxHEIGHT]      default 1600x900; close the window to end it
# It has its own settings, data, runtime directory and D-Bus under build/try, made
# afresh each time, so nothing in the real desktop is switched or written to. Your
# files are the real ones, though: a file deleted in there is deleted.
set -e
cd "$(dirname "$(readlink -f "$0")")"

if [ "$1" = --session ]; then            # inside the new D-Bus session
    QT_QPA_PLATFORM=offscreen plasma-apply-colorscheme Moonlight
    exec kwin_wayland --wayland-display "$HOST_DISPLAY" --socket wayland-moonlight \
        --width "$W" --height "$H" --xwayland --no-lockscreen --no-global-shortcuts \
        --exit-with-session "$PWD/try.sh --desktop"
fi

if [ "$1" = --desktop ]; then            # inside the new KWin
    # Services D-Bus starts have to open on this desktop too.
    dbus-update-activation-environment WAYLAND_DISPLAY DISPLAY XAUTHORITY QT_QPA_PLATFORM
    plasmashell --no-respawn &
    shell=$!
    # It can't take a wallpaper until it is up. And Kubuntu's own panel does not float; the
    # mock-up's does.
    for _ in $(seq 40); do
        busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s '
            for (const d of desktops()) d.wallpaperPlugin = "moonlight.sky"
            for (const p of panels()) p.floating = true
            print(panels().length && desktops().map(d => d.wallpaperPlugin))' | grep moonlight.sky && break
        sleep .5
    done
    dolphin "$THEME_DIR" &
    konsole --workdir "$THEME_DIR" &
    wait $shell
    exit
fi

size=${1:-1600x900}
[[ $size =~ ^[0-9]+x[0-9]+$ ]] || { echo "usage: $0 [WIDTHxHEIGHT]" >&2; exit 1; }
[ -n "$WAYLAND_DISPLAY" ] || { echo "$0: needs a Wayland desktop to open a window on" >&2; exit 1; }
export W=${size%x*} H=${size#*x} THEME_DIR=$PWD
case $WAYLAND_DISPLAY in
    /*) export HOST_DISPLAY=$WAYLAND_DISPLAY ;;
    *)  export HOST_DISPLAY=$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY ;;
esac

try=$PWD/build/try
exec 9>"$PWD/.try.lock"
flock -n 9 || { echo "$0: already running" >&2; exit 1; }
rm -rf "$try"
mkdir -p "$try"/{config,data,cache,state}
mkdir -m 700 "$try/run"
python3 build.py
[ -d /usr/include/KDecoration3 ] || [ -d build/kdecoration ] || {
    echo "$0: the window frames need libkdecorations3-dev" >&2; exit 1; }
cmake -S decoration -B build/decoration -DCMAKE_PREFIX_PATH="$PWD/build/kdecoration/usr" > "$try/build.log" &&
    cmake --build build/decoration >> "$try/build.log" || { tail -30 "$try/build.log"; exit 1; }
[ -d /usr/include/KF6/KStyle ] || [ -d build/kf6 ] || {
    echo "$0: the application style needs libkf6style-dev, libkf6windowsystem-dev," \
         "libkf6colorscheme-dev and libkf6config-dev" >&2; exit 1; }
cmake -S style -B build/style -DCMAKE_PREFIX_PATH="$PWD/build/kf6/usr" >> "$try/build.log" &&
    cmake --build build/style >> "$try/build.log" || { tail -30 "$try/build.log"; exit 1; }
cp -r dist/share/. "$try/data/"

cat > "$try/data/konsole/Moonlight.profile" <<END
[Appearance]
ColorScheme=Moonlight
Font=IBM Plex Mono,11
[General]
Name=Moonlight
Parent=FALLBACK/
END
printf '[Desktop Entry]\nDefaultProfile=Moonlight.profile\n' > "$try/config/konsolerc"
printf '[Icons]\nTheme=breeze-dark\n[General]\nfont=IBM Plex Sans,10\nmenuFont=IBM Plex Sans,10\ntoolBarFont=IBM Plex Sans,10\nsmallestReadableFont=IBM Plex Sans,8\n[WM]\nactiveFont=IBM Plex Sans,10\n[KDE]\nwidgetStyle=Moonlight\n' > "$try/config/kdeglobals"
printf '[org.kde.kdecoration2]\nlibrary=moonlight\nButtonsOnLeft=\nButtonsOnRight=HIAX\n' > "$try/config/kwinrc"

printf '[Theme]\nname=moonlight\n' > "$try/config/plasmarc"
# The Welcome Center opens unless it has been seen in this version.
printf '[General]\nLastSeenVersion=%s\n' "$(plasmashell --version 2>/dev/null | cut -d' ' -f2)" > "$try/config/plasma-welcomerc"

export XDG_CONFIG_HOME=$try/config XDG_DATA_HOME=$try/data XDG_CACHE_HOME=$try/cache \
       XDG_STATE_HOME=$try/state XDG_RUNTIME_DIR=$try/run QT_PLUGIN_PATH=$PWD/build/decoration/plugins:$PWD/build/style/plugins
unset DISPLAY WAYLAND_DISPLAY XAUTHORITY SESSION_MANAGER DBUS_SESSION_BUS_ADDRESS QT_QPA_PLATFORM
dbus-run-session -- "$PWD/try.sh" --session > "$try/log" 2>&1 9>&- || { tail -20 "$try/log"; exit 1; }
