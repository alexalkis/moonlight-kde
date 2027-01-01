# SPDX-License-Identifier: GPL-2.0-or-later
# Debian package names shared by the installer, Kubuntu builds and CI.
assets=(python3 python3-numpy python3-pil librsvg2-bin tzdata fonts-ibm-plex)
native=(cmake make g++ qt6-base-dev qt6-declarative-dev)
frames_dev=(libkdecorations3-dev libkf6coreaddons-dev)
style_dev=(libkf6style-dev libkf6windowsystem-dev libkf6colorscheme-dev libkf6config-dev)
tests=(nodejs python3-astropy dbus-bin dbus-daemon kwin-wayland kwin-style-breeze
       libgl1-mesa-dri libegl-mesa0 qt6-wayland qt6-declarative-dev-tools
       qml6-module-qtcore qml6-module-qtquick qml6-module-qtquick-window
       qml6-module-qtqml-workerscript qml6-module-qttest plasma-desktop plasma-workspace
       kactivitymanagerd kpackagetool6)
missing_packages() {
    local package
    missing=()
    for package in "$@"; do
        if [[ $(dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null) != installed ]]; then
            missing+=("$package")
        fi
    done
}
