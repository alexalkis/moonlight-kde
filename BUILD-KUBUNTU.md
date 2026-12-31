# Moonlight on Kubuntu 26.10

This directory builds a Plasma theme, a KWin decoration, a Qt Widgets style and a Qt Quick paper plugin. The runnable targets are the gallery and motion tests. There is no standalone Moonlight application.

## Build and test without installing

Tested on amd64 Kubuntu 26.10 (Stonking) in VirtualBox, monorepo revision
`7ebf12fe56bdbff5910883fbc96bd84258fdf909`. Keep the complete checkout including the images and compiled shaders. From the monorepo root, as the normal desktop user, run

```bash
cd linux/moonlight
./install-deps-kubuntu.sh
./build-kubuntu.sh --clean
```

The installer uses sudo and the configured Ubuntu archives (including universe). It skips installed packages to preserve APT marks. When anything is missing it runs `sudo apt-get update` and `sudo apt-get install -y --no-install-recommends --no-remove` with only the missing names. It does not pin versions. The original VM inventory and logs are kept locally in `dependency-report.txt` and are optional.

The build runs without sudo. Omit `--clean` to reuse caches. Clean mode deletes build/kubuntu, build/cursors, build/wallpaper, dist/share and mockup/wallpaper.{jpg,png} before generating them again. Even an incremental build replaces dist/share. No theme files are installed or activated.

## Dependencies

The eight additional APT requests on this image were

- `python3-numpy librsvg2-bin` for image generation and rsvg-convert for cursors.
- `cmake make g++` for CMake's Makefiles and C++20.
- `libkdecorations3-dev libkf6style-dev libkf6windowsystem-dev` for the KDE plugins.

Python 3, python3-pil (Pillow), tzdata (including zone.tab and iso3166.tab) and fonts-ibm-plex were present. The dependency script checks Python, Pillow and tzdata too. The fonts match the intended appearance. Qt 6 Base and Declarative development files, KF6 CoreAddons, ColorScheme and Config arrive through APT dependencies on this release. Declarative enables quickpaper, which CMake otherwise silently skips. The eight requests reflect the packages missing on this particular desktop image.

No PPA, pip, external source archive or system upgrade is needed. The checked-in .qsb shaders avoid qt6-shader-baker. SciPy is for regenerating the supplied Milky Way image with wallpaper/make_milky.py, outside the normal build.

## Build and verification

The script sets PATH to /usr/bin:/bin for Ubuntu's Python and toolchain. The build commands from this directory are

```bash
out="$PWD/build/kubuntu"
python3 build.py
cmake -S decoration -B "$out/decoration" -DCMAKE_BUILD_TYPE=Release
cmake --build "$out/decoration" --parallel "${JOBS:-2}"
cmake -S style -B "$out/style" -DCMAKE_BUILD_TYPE=Release -DGALLERY=ON
cmake --build "$out/style" --parallel "${JOBS:-2}"
```

Use `JOBS=1 ./build-kubuntu.sh` to reduce compiler memory use. Generated Plasma assets are in dist/share. Under build/kubuntu expect

- `decoration/plugins/org.kde.kdecoration3/moonlight.so`
- `style/plugins/styles/moonlightstyle.so`
- `style/plugins/moonlight/quickpaper.so`
- `style/gallery`, `style/motion` and `widgets.png`

The script loads each shared library and checks for the Qt entry point `qt_plugin_instance`, runs motion (which selects offscreen Qt and temporary settings internally), then renders the gallery with process-local settings. To repeat the executable checks independently, run

```bash
out="$PWD/build/kubuntu"
"$out/style/motion"
mkdir -p "$out/gallery-home"
timeout 30s env -i PATH=/usr/bin:/bin HOME="$out/gallery-home" LANG=C.UTF-8 \
    QT_PLUGIN_PATH="$out/style/plugins" QT_QPA_PLATFORM=offscreen QT_STYLE_OVERRIDE=moonlight \
    "$out/style/gallery" widgets "$out/widgets.png"
```

Look for `Motion checks passed` and `Moonlight::Style`. The build script checks the reported style and decodes the PNG with Pillow to reject blank output. For interactive use in a graphical desktop session, run

```bash
QT_PLUGIN_PATH="$PWD/build/kubuntu/style/plugins" QT_STYLE_OVERRIDE=moonlight \
    build/kubuntu/style/gallery live
```

## Every test

`./test.sh` builds into build/test and runs these checks and the wallpaper's tests together. It also needs `nodejs`, `python3-astropy`, `qt6-declarative-dev-tools` and `kwin-wayland`, which `install-deps-kubuntu.sh` does not install.

## Preview or install

From a Plasma Wayland desktop, run `./try.sh` for a nested preview with separate Plasma settings. It still has access to your files.

To install Moonlight, run `./install.sh` as your desktop user. You can go straight to this step if you only want to use the theme. The installer checks its own dependencies, including IBM Plex fonts, and rebuilds in `build/decoration` and `build/style`. It uses sudo for missing packages and the three system Qt plugins. It installs the theme assets under `~/.local/share` by default.

In **System Settings → Colours & Themes → Global Theme**, choose **Moonlight**.
Leave **Desktop and window layout** unchecked to keep your panels and widgets.
In that case, right-click the desktop and choose **Desktop and Wallpaper → Wallpaper type → Moonlight** for the animated sky.

To remove Moonlight, switch back to another theme and wallpaper first, then run `./install.sh --uninstall`. Uninstalling does not restore a previous panel layout.

## Kubuntu 26.10 test record

The VM started with 2,177 packages. APT added 8 explicitly requested packages and 96 automatic dependencies, bringing the total to 2,281. No packages were upgraded or removed. Repeating the dependency installer skipped APT.

The clean rebuild passed the motion tests. All three plugins loaded and exported the Qt entry point. The gallery reported `Moonlight::Style` both offscreen and over forwarded X11. The offscreen image measured 1080 × 760.

A subsequent desktop test confirmed installation, theme activation and live wallpaper playback. “Play the Night” ran at roughly 3 FPS in VirtualBox without Guest Additions. The desktop session type and hardware acceleration were not confirmed.

The offscreen gallery runs with a private home directory and a clean environment. In a restricted shell, inheriting the desktop session settings caused a timeout even with the offscreen platform selected. The Qt warning about `propagateSizeHints` was harmless in this test.
