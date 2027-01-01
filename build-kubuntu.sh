#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
set -euo pipefail
if (( $# > 1 )); then echo "Usage: $0 [--clean]" >&2; exit 2; fi
cd -- "$(dirname -- "$(realpath -- "$0")")"
case "${1-}" in
    --clean)
        rm -rf -- build/kubuntu build/cursors build/wallpaper dist/share
        rm -f -- mockup/wallpaper.png mockup/wallpaper.jpg mockup/lock.png
        ;;
    '') ;;
    *) echo "Usage: $0 [--clean]" >&2; exit 2 ;;
esac
export PATH=/usr/bin:/bin
out="$PWD/build/kubuntu"
python3 build.py
cmake -S decoration -B "$out/decoration" -DCMAKE_BUILD_TYPE=Release
cmake --build "$out/decoration" --parallel "${JOBS:-2}"
cmake -S style -B "$out/style" -DCMAKE_BUILD_TYPE=Release -DGALLERY=ON
cmake --build "$out/style" --parallel "${JOBS:-2}"
python3 - "$out" <<'PYTHON'
import ctypes
from pathlib import Path
import sys

out = Path(sys.argv[1])
for plugin in ("decoration/plugins/org.kde.kdecoration3/moonlight.so",
               "style/plugins/styles/moonlightstyle.so",
               "style/plugins/moonlight/quickpaper.so"):
    module = ctypes.CDLL(str(out / plugin))
    if not hasattr(module, "qt_plugin_instance"):
        sys.exit(f"Missing Qt plugin entry point in {plugin}")
    print("Loaded", plugin)
PYTHON
"$out/style/motion"
python3 style/test/check_gallery.py "$out"
