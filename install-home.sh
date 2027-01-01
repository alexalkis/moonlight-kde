#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# The prebuilt archive and source installer share this list for removal.
set -eu
cd "$(dirname "$(realpath "$0")")"
(( EUID != 0 )) || { echo "Run this as your desktop user." >&2; exit 1; }
share=${XDG_DATA_HOME:-${HOME:?}/.local/share}
files=(plasma/look-and-feel/moonlight plasma/desktoptheme/moonlight plasma/wallpapers/moonlight.sky
       wallpapers/MoonlightAthens wallpapers/MoonlightLock icons/moonlight icons/moonlight_cursors
       color-schemes/Moonlight.colors konsole/Moonlight.colorscheme kwin/effects/moonlight_login)
if (( $# == 0 )); then
    for f in "${files[@]}"; do
        [[ -e share/$f ]] || { echo "Missing share/$f. From source use ./install.sh --home." >&2; exit 1; }
    done
elif [[ $# != 1 || $1 != --uninstall ]]; then
    echo "Usage: $0 [--uninstall]" >&2
    exit 2
fi
for f in "${files[@]}"; do
    target=$share/$f
    if [[ -e $target || -L $target ]]; then rm -r -- "$target"; fi
    if (( $# == 0 )); then
        mkdir -p "${target%/*}"
        cp -a "share/$f" "$target"
    fi
done
if (( $# == 0 )); then
    echo "Installed in $share. Select Moonlight in Global Theme. Leave Desktop and window layout unchecked to keep panels and widgets."
else
    echo "Removed Moonlight from $share."
fi
