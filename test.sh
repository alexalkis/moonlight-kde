#!/bin/bash
# Builds Moonlight and runs every test there is. Nothing is installed and no window opens.
#   ./test.sh
# It ends with 0 only if all of them ran and passed: one that could not run counts as failed.
# The C++ parts are built in build/test, where the logs are too; build.py replaces dist/share.
# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
cd "$(dirname "$(readlink -f "$0")")" || exit 1
[ $# = 0 ] || { sed -n '2,6s/^# //p' "$0"; [ "$1" = --help ]; exit; }
out=$PWD/build/test logs=$PWD/build/test/logs
rm -rf "$logs"; mkdir -p "$logs"
run=$(mktemp -d) || exit 1                  # short, as the path of a socket has to be
trap 'rm -rf "$run"' EXIT

qmltest=
for f in "$(command -v qmltestrunner6)" /usr/lib/qt6/bin/qmltestrunner /usr/lib64/qt6/bin/qmltestrunner; do
    [ -x "$f" ] && { qmltest=$f; break; }
done
missing=()
need() { [ -n "$1" ] || missing+=("$2"); }
need "$(command -v cmake)" cmake
need "$(command -v node)" nodejs
need "$(command -v kwin_wayland)" kwin-wayland
need "$(command -v dbus-run-session)" dbus-daemon
need "$qmltest" qt6-declarative-dev-tools
need "$(python3 -c 'import astropy; print(1)' 2>/dev/null)" python3-astropy
[ ${#missing[@]} = 0 ] || { echo "$0: first install ${missing[*]}" >&2; exit 1; }

# check NAME COMMAND...: in the background, its output in a log and how it ended in another file.
names=()
check() {
    local name=$1; shift
    names+=("$name")
    { timeout -k 5 120 "$@" > "$logs/$name.log" 2>&1; echo $? > "$logs/$name.exit"; } &
}
# Waits for all of them, and says how each went.
failed=0
report() {
    wait
    local name
    for name in "${names[@]}"; do
        if [ "$(cat "$logs/$name.exit" 2>/dev/null)" = 0 ]; then
            echo "ok    $name"
        else
            echo "FAIL  $name: build/test/logs/$name.log"
            tail -n 15 "$logs/$name.log" | sed 's/^/      /'
            failed=$((failed + 1))
        fi
    done
    names=()
}

build() {   # DIR, and the folder under build/ where its development packages may be unpacked
    cmake -S "$1" -B "$out/$1" -DGALLERY=ON -DCMAKE_PREFIX_PATH="$PWD/build/$2/usr" --no-warn-unused-cli &&
        cmake --build "$out/$1" --parallel 4
}
plugins() { # each loads, and is a plugin of Qt
    python3 - "$out/decoration/plugins/org.kde.kdecoration3/moonlight.so" "$out/style/plugins/styles/moonlightstyle.so" \
              "$out/style/plugins/moonlight/quickpaper.so" <<'PYTHON'
import ctypes, sys
for f in sys.argv[1:]:
    ctypes.CDLL(f).qt_plugin_instance
    print('loaded', f)
PYTHON
}
gallery() { # every control is drawn, by our style, and there is something to see
    rm -f "$out/widgets.png"; mkdir -p "$run/gallery"
    env -i PATH=/usr/bin:/bin HOME="$run/gallery" LANG=C.UTF-8 QT_PLUGIN_PATH="$out/style/plugins" \
        QT_QPA_PLATFORM=offscreen QT_STYLE_OVERRIDE=moonlight "$out/style/gallery" widgets "$out/widgets.png" > "$run/gallery/said"
    cat "$run/gallery/said"
    grep -qFx Moonlight::Style "$run/gallery/said" &&
        python3 -c 'import sys; from PIL import Image; sys.exit(Image.open(sys.argv[1]).convert("RGB").getcolors(32) is not None)' "$out/widgets.png"
}
qml() {     # NAME: on the graphics card, in a KWin of its own without a screen
    local home=$run/$1
    mkdir -p "$home/home"; mkdir -m 700 "$home/run"
    env -i PATH=/usr/bin:/bin HOME="$home/home" XDG_RUNTIME_DIR="$home/run" LANG=C.UTF-8 \
        dbus-run-session -- kwin_wayland --virtual --socket wayland-test --no-lockscreen --no-global-shortcuts \
        --exit-with-session "$qmltest -input $PWD/wallpaper/test/$1.qml -o $home/result,txt"
    # KWin's own exit code says nothing about the tests.
    cat "$home/result" && grep -qE '^Totals: [1-9][0-9]* passed, 0 failed, 0 skipped' "$home/result"
}
export -f build plugins gallery qml
export out run qmltest

check build-theme python3 build.py
check build-decoration bash -c 'build decoration kdecoration'
check build-style bash -c 'build style kf6'
report
[ $failed = 0 ] || { echo "It does not build, so nothing was tested."; exit 1; }

check plugins bash -c plugins
check gallery bash -c gallery
check motion "$out/style/motion"
for f in wallpaper/test/check_*.mjs; do check "$(basename "$f" .mjs)" node "$f"; done
for f in wallpaper/test/check_*.py; do check "$(basename "$f" .py)" python3 "$f"; done
for f in wallpaper/test/tst_*.qml; do check "$(basename "$f" .qml)" bash -c 'qml "$1"' qml "$(basename "$f" .qml)"; done
report
[ $failed = 0 ] && echo "All tests passed." || echo "$failed failed."
[ $failed = 0 ]
