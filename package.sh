#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Build the two portable downloads and exercise each in a fresh home.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
export PATH=/usr/bin:/bin
python3 build.py --home
out=$PWD/dist/release
mkdir -p "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/moonlight-home"
cp -a dist/share install-home.sh LICENSE "$tmp/moonlight-home/"
cat > "$tmp/moonlight-home/README.txt" <<'END'
Moonlight for KDE Plasma 6.3 or later

Run ./install-home.sh as your desktop user. The installer replaces Moonlight
folders under your local data directory. IBM Plex Sans and Mono are optional.
Select Moonlight in System Settings > Global Theme. To keep your panels and
widgets, leave Desktop and window layout unchecked. Right-click the desktop
and choose Moonlight under Desktop and Wallpaper. For the lock screen choose
Moonlight: Lock Screen in the Screen Locking settings.

To remove, choose another theme and desktop and lock screen wallpapers,
then run ./install-home.sh --uninstall from this folder.

Source and documentation: https://github.com/alexalkis/moonlight-kde
END
tar -C "$tmp" --owner=0 --group=0 -czf "$out/moonlight-home.tar.gz" moonlight-home
(cd dist/share/plasma/wallpapers/moonlight.sky && python3 -m zipfile -c "$out/moonlight-wallpaper.zip" metadata.json contents LICENSE)
(cd "$out" && sha256sum moonlight-home.tar.gz moonlight-wallpaper.zip > SHA256SUMS)

export HOME="$tmp/home"
export XDG_DATA_HOME="$HOME/.local/share" XDG_CONFIG_HOME="$HOME/.config" XDG_CACHE_HOME="$HOME/.cache"
mkdir -p "$HOME"
tar -C "$HOME" -xzf "$out/moonlight-home.tar.gz"
"$HOME/moonlight-home/install-home.sh"
diff -qr --no-dereference dist/share "$XDG_DATA_HOME"
"$HOME/moonlight-home/install-home.sh" --uninstall
test -z "$(find "$XDG_DATA_HOME" ! -type d -print -quit)"
kpackagetool6 -t Plasma/Wallpaper -i "$out/moonlight-wallpaper.zip"
diff -qr dist/share/plasma/wallpapers/moonlight.sky "$XDG_DATA_HOME/plasma/wallpapers/moonlight.sky"
echo "Verified both downloads in $out"
