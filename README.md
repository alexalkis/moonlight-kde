# Moonlight for KDE Plasma 6

[![Build and test](https://github.com/alexalkis/moonlight-kde/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/alexalkis/moonlight-kde/actions/workflows/build.yml)
![Plasma 6.3 or later](https://img.shields.io/badge/Plasma-6.3%2B-333a64)
[![GPL 2.0 or later](https://img.shields.io/badge/licence-GPL--2.0--or--later-333a64)](LICENSE)

A dark theme for KDE Plasma 6: a moonlit night over Athens, soft paper, and lamps where something is
alive. The moon at the upper right is the only light, so every edge is brightest at its top right corner.
Amber means one thing: this is chosen, or it is running.

![An empty Plasma desktop with a crescent moon above the Acropolis and a floating panel](previews/desktop.jpg)

*A real desktop, under the sky of 1 January 2027.*

## The living sky

![Stars and clouds cross the sky above Athens as lights go out in the city](previews/living-sky.webp)

*Looking south from Athens. Twelve hours in eight seconds, from New Year's Eve into 1 January 2027.*

With the live wallpaper selected, right-click the desktop and choose **Play the Night** to watch a full day of sky in 30 seconds.

## What is in it

- **Live wallpaper:** the real sky over Athens, or over any of some four hundred other places, with the moon's true phase,
  the planets, eclipses and shooting stars. It rests while it is covered, while the screen is locked and on battery.
- **Application style** for Qt programs, and paper for QML windows such as System Settings.
- **Window frames:** a crescent minimises, a half moon maximises, a lamp closes.
- **Plasma style** for the panel and popups, **colours**, **icons**, **cursors**, a **Konsole** colour scheme, a still wallpaper,
  and a **splash screen** in which the moon comes out of an eclipse.

One Global Theme chooses nearly all of it. Konsole has its own setting.

![Dolphin, the Desktop and Wallpaper dialog and System Settings showing Moonlight as the Global Theme](previews/applications.jpg)

## Compatibility

| Environment | Status |
| --- | --- |
| Plasma 6.3 or later | Required. Desktop testing on Plasma 6.6 with Wayland. |
| Kubuntu | Built and tested on 26.04 amd64. An earlier build ran on 26.10 in VirtualBox. |
| X11 and other distributions | Untested. Reports from Fedora KDE and Arch are especially welcome. |
| HDR | A monitor switching into HDR at login can hide the splash. See the HDR notes in [the specification](specs.md). |
| Software rendering | The wallpaper falls back to a still picture. |

## Install

Choose one method. Each installs files without changing your desktop settings.

### Wallpaper only

Download `moonlight-wallpaper.zip` from [Releases](https://github.com/alexalkis/moonlight-kde/releases).
From the download folder, run

```bash
kpackagetool6 -t Plasma/Wallpaper -i moonlight-wallpaper.zip
```

Right-click the desktop, open **Desktop and Wallpaper** and select **Moonlight** as the wallpaper type.
For updates use `-u` in place of `-i`. To remove it, switch wallpapers and run
`kpackagetool6 -t Plasma/Wallpaper -r moonlight.sky`.

### Home theme without compiling

Download `moonlight-home.tar.gz` from [Releases](https://github.com/alexalkis/moonlight-kde/releases).
It includes the live wallpaper and all theme assets. It leaves the system application style, window
frames and title-bar layout alone. Install IBM Plex Sans and Mono for the intended typography.

```bash
tar -xzf moonlight-home.tar.gz
cd moonlight-home
./install-home.sh
```

Keep the extracted folder for removal. To update, extract the new archive into a fresh folder and run its installer.

### Full theme from source

```bash
git clone https://github.com/alexalkis/moonlight-kde.git
cd moonlight-kde
./install.sh
```

Run it as yourself. On Debian and Ubuntu it offers to install the packages that are missing. It asks for your
password for those and for three files, the window frames and the application style. The rest goes in
`~/.local/share`. `./install.sh --home` needs no root. It skips those three files and
omits the application style, window decoration and title-bar button layout from the Global Theme defaults.

### Apply the theme

In System Settings, under Colours & Themes, choose the Global Theme **Moonlight**.
"Desktop and window layout" also brings the live wallpaper, but **it replaces your panels and widgets**. To keep them, leave it
out, then right-click the desktop, open Desktop and Wallpaper, and choose the wallpaper type Moonlight.

For a matching lock screen, open **Screen Locking** in System Settings, choose the wallpaper settings and
select the still image **Moonlight: Lock Screen**. Plasma keeps its own clock and unlock controls.

For source installs, run the same install command again to update, also after an upgrade of Plasma, then log out and in. The
folders it made are replaced whole, so keep nothing of your own in them.

On Wayland, `./try.sh` in a source checkout opens a whole Plasma desktop in a window, with settings of its own. Your files in
there are the real ones.

### Remove the theme

Choose another theme, desktop wallpaper and lock screen background first. For the prebuilt archive, run
`./install-home.sh --uninstall` in the extracted folder. For source installs, use `./install.sh --uninstall --home`
to leave system plugins in place. Plain `./install.sh --uninstall` also removes the shared plugins if your
installed theme selects the native Moonlight style. This affects other users of a full installation.

## Live weather

It is off, and without it the wallpaper uses no network. With it on, the wallpaper sends the coordinates of the
chosen city and your own API key to [OpenWeatherMap](https://openweathermap.org/api/current) over HTTPS. Plasma
keeps the key on your computer in plain text.

## Working on it

[specs.md](specs.md) says what the theme has to look like, why, and what each file is for.
[BUILD-KUBUNTU.md](BUILD-KUBUNTU.md) says how to build it without installing anything.

```bash
./test.sh
```

builds everything and runs the tests in virtual sessions. It leaves your desktop alone. On Kubuntu,
`./install-deps-kubuntu.sh --tests` installs the build and test dependencies. `./package.sh` creates
and verifies the two portable downloads.

## Licence

GPL-2.0-or-later; the text is in [LICENSE](LICENSE). The moon's face and the Milky Way are made from NASA's
pictures, which that licence does not cover, and the stars come from the Yale Bright Star Catalogue: see the
[credits](wallpaper/package/contents/credits.txt). NASA has not endorsed this theme.
