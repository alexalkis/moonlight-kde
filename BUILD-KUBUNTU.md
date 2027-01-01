# Build Moonlight on Kubuntu

The build produces a Plasma theme, a KWin decoration, a Qt Widgets style and a Qt Quick paper plugin. The clean build and full test suite have run on Kubuntu 26.04 amd64. An earlier build was also tested on Kubuntu 26.10 in VirtualBox.

## Start from a checkout

Run these commands as your desktop user. If you already have the repository, start in its root directory and skip the first two commands.

```bash
git clone https://github.com/alexalkis/moonlight-kde.git
cd moonlight-kde
./install-deps-kubuntu.sh
./build-kubuntu.sh --clean
```

Only the dependency script uses sudo. It checks installed packages and runs APT with the missing names. Enable the Ubuntu universe repository if APT cannot find the KDE packages. The build leaves your desktop settings and installed themes alone.

For a faster rebuild, run `./build-kubuntu.sh`. Use `JOBS=1 ./build-kubuntu.sh` to reduce compiler memory use. Every build replaces `dist/share`. Clean mode also removes `build/kubuntu`, `build/cursors`, `build/wallpaper` and the generated `mockup/wallpaper.png`, `mockup/wallpaper.jpg` and `mockup/lock.png` before rebuilding.

## Dependencies

- Python 3, NumPy, Pillow, tzdata and rsvg-convert generate the assets.
- CMake, Make and G++ build the C++20 plugins. The KDE development packages supply KDecoration3, KStyle, KWindowSystem and KColorScheme. Qt 6 Base, Qt Declarative, KF6 CoreAddons and KF6 Config development files are also needed. The installer requests these explicitly. The package lists live in `dependencies.sh`.
- IBM Plex Sans and Mono give the intended appearance. The dependency script includes `fonts-ibm-plex`.

Keep the images and compiled shaders from the checkout. Only shader authors need `qt6-shader-baker` for `python3 build.py --shader`. SciPy is only needed to regenerate the Milky Way image with `wallpaper/make_milky.py`.

## Check the build

Plasma assets go in `dist/share`. The build script loads each plugin under `build/kubuntu` and checks its Qt entry point.

- `decoration/plugins/org.kde.kdecoration3/moonlight.so`
- `style/plugins/styles/moonlightstyle.so`
- `style/plugins/moonlight/quickpaper.so`

It also runs the motion tests and renders two galleries offscreen in a temporary home. Open `build/kubuntu/widgets.png` to inspect the generated Moonlight colour scheme and `build/kubuntu/widgets-light.png` for the light fallback. The checks allow small variations in fonts and animation while looking for navy surfaces, amber controls and light text in the dark render.

To repeat just these checks from the repository root, run

```bash
build/kubuntu/style/motion
python3 style/test/check_gallery.py build/kubuntu
```

To interact with the widgets in a desktop session, run

```bash
XDG_DATA_HOME="$PWD/dist/share" QT_PLUGIN_PATH="$PWD/build/kubuntu/style/plugins" \
    QT_STYLE_OVERRIDE=moonlight build/kubuntu/style/gallery live \
    --scheme "$PWD/dist/share/color-schemes/Moonlight.colors"
```

## Run the full suite

The full suite also tests the sky calculations, weather and wallpaper. Install the extra test dependencies once, then run the suite from the repository root.

```bash
./install-deps-kubuntu.sh --tests
./test.sh
```

The suite builds into `build/test`, regenerates `dist/share` and writes logs under `build/test/logs`. The QML tests start virtual KWin sessions and need permission to create local D-Bus and Wayland sockets.

The Plasma smoke test starts a disposable shell, loads the built wallpaper and opens its settings component inside the wallpaper context. It checks the initial place and direction. The test modifies only its temporary copy of the package.

## Portable packages

With the test dependencies installed, run `./package.sh`. It rebuilds `dist/share` in home-only mode, packages the theme and the standalone wallpaper, and verifies both installations in a temporary home. The downloads and `SHA256SUMS` are in `dist/release`. To check downloaded files, run `sha256sum -c SHA256SUMS --ignore-missing` in the download directory.

## Preview or install

On Plasma Wayland, `./try.sh` opens a nested desktop with separate settings. It still has access to your files. See the [installation instructions](README.md#install) for the full and home-only options and how to keep your panels and widgets.

## GitHub Actions

[Build and test](https://github.com/alexalkis/moonlight-kde/actions/workflows/build.yml) runs on pushes to `main` and on pull requests. It skips changes confined to Markdown files and issue templates. Changes to `LICENSE` or preview images still trigger a build. You can always start a run from the Actions tab. A newer run on the same ref cancels the previous one.

Each run starts on Ubuntu 26.04, builds from a fresh checkout with `./test.sh`, then checks `./install.sh --home` in a temporary home directory. It verifies that removing a second user’s home installation preserves all three shared plugins, removes the full installation and tests both portable packages. Open the run and download `moonlight-test-results` for the logs and both widget galleries. The workflow keeps available results for seven days, including those from failed tests.

## Draft a release

Set `KPlugin.Version` in `wallpaper/package/metadata.json` before committing. Push the changes to
`main` and check that the build passes. From the clean checkout of the commit you want to release,
tag it with the same version prefixed by `v`. For the first beta, run

```bash
git tag -a v0.9.0-beta.1 -m "Moonlight 0.9.0 Beta 1"
git push origin v0.9.0-beta.1
```

The tag is visible immediately. Its push starts a fresh **Build and test** run. The workflow checks
the version, runs the full suite and packages the tagged commit. Only after those checks pass does
the **draft** job create a GitHub release with `moonlight-home.tar.gz`, `moonlight-wallpaper.zip`
and `SHA256SUMS`. Tags with a suffix such as `-beta.1` mark the draft as a pre-release.
Stable tags such as `v1.0.0` also produce drafts. Ordinary commits and manual runs never create releases.

Open [Releases](https://github.com/alexalkis/moonlight-kde/releases), edit the draft, add release
notes above the installation link, check all three downloads and the pre-release setting, then
click **Publish release** when ready.

If a run fails, check the Actions log and Releases before retrying. The workflow stops if a draft
or published release already exists for the tag. If an upload failed partway through, save any notes,
discard only the incomplete draft and rerun the failed job while the build files are available
(seven days). For fixes that change the code, use a new version and tag.
