#!/bin/bash
# Builds Moonlight and installs it for you.
#   ./install.sh               full theme, using sudo for missing packages and three plugins
#   ./install.sh --home        no root: all but the window frames and the application style
#   ./install.sh --uninstall   remove the installed theme and, for full installs, its plugins
#   ./install.sh --uninstall --home   only remove this user’s files
# It never switches anything on: at the end it says where to do that. Run it again to update,
# also after an upgrade of Plasma.
# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
set -e
cd "$(dirname "$(readlink -f "$0")")"
die() { echo "$0: $*" >&2; exit 1; }

case $# in
    0) ;;
    1) case $1 in
           --home|--uninstall) ;;
           --help) sed -n '2,8s/^# //p' "$0"; exit ;;
           *) die "unknown argument; see ./install.sh --help" ;;
       esac ;;
    2) [[ $1 == --uninstall && $2 == --home || $1 == --home && $2 == --uninstall ]] ||
           die "expected --uninstall --home" ;;
    *) die "too many arguments; see ./install.sh --help" ;;
esac
[ "$(id -u)" != 0 ] || die "run it as yourself, not as root: most of it goes in your home folder"
share=${XDG_DATA_HOME:-$HOME/.local/share}

# Where Qt looks for plugins. Plasma's own window frames are there already.
plugins=
for lib in /usr/lib/"$(uname -m)"-linux-gnu /usr/lib64 /usr/lib; do
    [ -d "$lib/qt6/plugins/org.kde.kdecoration3" ] && { plugins=$lib/qt6/plugins; break; }
done
frames=org.kde.kdecoration3/moonlight.so
style=styles/moonlightstyle.so
quick=moonlight/quickpaper.so      # paper for QML windows; the style loads it

if [[ $1 == --uninstall || $2 == --uninstall ]]; then
    # A home install can coexist with a full install by another user.
    defaults=$share/plasma/look-and-feel/moonlight/contents/defaults
    if (( $# == 1 )) && grep -qsFx 'widgetStyle=Moonlight' "$defaults"; then
        # Keep the defaults in place if sudo is cancelled, so removal can be retried.
        root=()
        for f in "$frames" "$style" "$quick"; do
            [ -n "$plugins" ] && [ -e "$plugins/$f" ] && root+=("$plugins/$f")
        done
        [ ${#root[@]} = 0 ] || sudo rm -v "${root[@]}"
        [ -z "$plugins" ] || [ ! -d "$plugins/moonlight" ] || sudo rmdir "$plugins/moonlight"
    else
        echo "Leaving system plugins alone."
    fi
    ./install-home.sh --uninstall
    exit
fi

# What it takes to build. try.sh can do with development packages unpacked under build/.
source ./dependencies.sh
need=("${assets[@]}")
if [ "$1" != --home ]; then
    [ -n "$plugins" ] || die "found no window frames of Plasma 6.3 or later; ./install.sh --home does without"
    need+=("${native[@]}")
    [ -d build/kdecoration/usr ] || need+=("${frames_dev[@]}")
    [ -d build/kf6/usr ] || need+=("${style_dev[@]}")
fi
if command -v dpkg-query > /dev/null; then
    missing_packages "${need[@]}"
    if [ ${#missing[@]} != 0 ]; then
        [ "$1" != --home ] || die "first: sudo apt update && sudo apt install ${missing[*]}"
        echo "Missing packages: ${missing[*]}"
        sudo apt-get update
        sudo apt-get install "${missing[@]}"
    fi
else
    echo "Not Debian or Ubuntu, so not checked. It needs what these packages have: ${need[*]}"
fi

# Everything is built before anything is installed.
if [ "$1" = --home ]; then
    python3 build.py --home --install
else
    python3 build.py
    mkdir -p build
    stage=$PWD/build/stage log=$PWD/build/install.log
    rm -rf "$stage"; : > "$log"
    for part in decoration:kdecoration style:kf6; do
        dir=${part%:*}
        echo "building $dir"
        { cmake -S "$dir" -B "build/$dir" -DCMAKE_INSTALL_PREFIX=/usr -DCMAKE_PREFIX_PATH="$PWD/build/${part#*:}/usr" &&
            cmake --build "build/$dir" && DESTDIR=$stage cmake --install "build/$dir"; } >> "$log" 2>&1 ||
            { tail -30 "$log"; die "could not build $dir; nothing was installed"; }
    done
    built() { find "$stage" -path "*/$1"; }
    for f in "$frames" "$style" "$quick"; do
        [ -f "$(built "$f")" ] || die "the build left no $f; see $log"
    done
    echo "installing three files in $plugins"
    sudo install -m 644 "$(built "$frames")" "$plugins/$frames"
    sudo install -m 644 "$(built "$style")" "$plugins/$style"
    sudo install -D -m 644 "$(built "$quick")" "$plugins/$quick"
    python3 build.py --install-built
fi

cat <<END

Moonlight is installed. Nothing is switched on yet. That takes one choice, in System Settings:
  Colours & Themes, Global Theme: Moonlight
It asks what to apply. "Desktop and window layout" brings the live wallpaper, but it also replaces your
panels and widgets with new ones. To keep yours, leave it out and choose the wallpaper by hand:
right-click the desktop, Desktop and Wallpaper, Wallpaper type: Moonlight.
The splash screen, a moon coming out of an eclipse, is there from the next login.
If you had Moonlight on before it had a splash or cursor theme, choose them once under Colours & Themes
(Splash Screen: Moonlight, Cursors: Moonlight), or re-apply the Global Theme.
If your screen is in HDR and stays black instead, the login screen is not in HDR yet: Login Screen (SDDM),
Apply Plasma Settings.
Plasma does not remember what you had. The Global Theme page can save it as a theme of your own first.
Konsole has its own setting: Settings, Edit Current Profile, Appearance: Moonlight.
END
[ "$1" != --home ] || echo "The Global Theme leaves your window decoration and application style unspecified."
[ "$1" = --home ] || echo "After an update, log out and in again to get the new window frames and style."
