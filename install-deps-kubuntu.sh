#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
set -euo pipefail
# On Kubuntu 26.10 libkf6style-dev pulls in Qt Base, Declarative and KF6 CoreAddons.
packages=(cmake make g++ libkf6style-dev libkf6windowsystem-dev libkdecorations3-dev libkf6colorscheme-dev
          python3 python3-numpy python3-pil librsvg2-bin tzdata)
missing=()
for package in "${packages[@]}"; do
    if [[ $(dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null) != installed ]]; then
        missing+=("$package")
    fi
done
if (( ${#missing[@]} )); then
    sudo apt-get update
    sudo apt-get install -y --no-install-recommends --no-remove "${missing[@]}"
else
    echo "Build dependencies already installed."
fi
