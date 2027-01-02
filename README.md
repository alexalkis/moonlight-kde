# Moonlight for KDE Plasma 6

[![Download Moonlight 0.9.0 Beta 1](https://img.shields.io/badge/Download-Moonlight%200.9.0%20Beta%201-3868a8)](https://github.com/alexalkis/moonlight-kde/releases/tag/v0.9.0-beta.1)
[![Build and test](https://github.com/alexalkis/moonlight-kde/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/alexalkis/moonlight-kde/actions/workflows/build.yml)
![Plasma 6.3 or later](https://img.shields.io/badge/Plasma-6.3%2B-333a64)
[![GPL 2.0 or later](https://img.shields.io/badge/licence-GPL--2.0--or--later-333a64)](LICENSE)

Moonlight is a dark theme for KDE Plasma 6, inspired by a moonlit night over Athens.

The live wallpaper follows the stars, the planets and the phases of the moon. Windows and panels
have the subtle texture of paper, lit from the upper right. Warm amber highlights mark selections
and running applications.

The same moon that lights your desktop emerges from an eclipse as you log in.

![An empty Plasma desktop with a crescent moon above the Acropolis and a floating panel](previews/desktop.jpg)

*Desktop screenshot, 1 January 2027.*

## The living sky

![Stars and clouds cross the sky above Athens as lights go out in the city](previews/living-sky.webp)

*Looking south from Athens. Twelve hours in eight seconds, from New Year's Eve into 1 January 2027.*

With the live wallpaper active, right-click the desktop and choose **Play the Night** to watch
24 hours pass in 30 seconds.

## What's included

- **Live wallpaper** — Watch the sky over Athens or choose from around 400 locations worldwide.
  Look out for lunar eclipses and shooting stars. Animation pauses when the desktop is hidden,
  the screen is locked or the computer is running on battery power.
- **Application style** — Native styling for Qt applications and textured backgrounds for
  Qt Quick applications such as System Settings.
- **Window frames** — A crescent minimises, a half moon maximises, a lamp closes.
- **Plasma style** — Matching panels, pop-ups, colours, icons and cursors.
- **Login and lock screen** — An animated splash screen and still backgrounds for the desktop
  and lock screen.
- **Konsole** — A matching terminal colour scheme.

You can apply most of Moonlight through a single Global Theme. The lock screen background and
Konsole colour scheme are separate choices.

![Dolphin, the Desktop and Wallpaper dialogue and System Settings showing Moonlight as the Global Theme](previews/applications.jpg)

## Compatibility

| Environment | Status |
| --- | --- |
| KDE Plasma | Requires 6.3 or later. Tested on Plasma 6.6 with Wayland. |
| Kubuntu | Built and tested on 26.04 amd64. An earlier build also ran on 26.10 in VirtualBox. |
| X11 and other distributions | Untested. |
| HDR | If your monitor switches to HDR at login, you may miss the splash screen. See the [HDR notes](specs.md). |
| Software rendering | The wallpaper falls back to a still image. |

<a id="install"></a>

## Installation

Choose one of the three options below. Installation leaves your current desktop settings unchanged.

### Live wallpaper only

Choose this option to keep your current theme. Download `moonlight-wallpaper.zip` from
[Releases](https://github.com/alexalkis/moonlight-kde/releases) and run the following command
in your downloads folder.

```bash
kpackagetool6 -t Plasma/Wallpaper -i moonlight-wallpaper.zip
```

Right-click the desktop, open **Desktop and Wallpaper** and select **Moonlight** as the wallpaper type.

### Prebuilt theme (no root required)

This package includes the live wallpaper and the Global Theme. It keeps your existing application
style, window frames and title-bar button layout. For the intended typography, install IBM Plex Sans
and IBM Plex Mono.

Download `moonlight-home.tar.gz` from [Releases](https://github.com/alexalkis/moonlight-kde/releases)
and run these commands in your downloads folder.

```bash
tar -xzf moonlight-home.tar.gz
cd moonlight-home
./install-home.sh
```

Keep the extracted folder. You'll need the installer to remove the theme.

### Full theme from source

Choose this option for Moonlight's Qt application style and KWin window frames.
Run the installer as your regular user.

```bash
git clone https://github.com/alexalkis/moonlight-kde.git
cd moonlight-kde
./install.sh
```

On Debian and Ubuntu, if dependencies are missing, the installer refreshes the APT package lists
and offers to install those packages. It uses `sudo` for these steps and for three system-wide
plugins. The remaining files go in `~/.local/share` by default.

To build the equivalent of the prebuilt theme from source, run `./install.sh --home` instead.
This requires the build dependencies but no administrator privileges.

#### Building on other distributions

Outside Debian and Ubuntu, install the equivalent packages before running `./install.sh`.
Use the names in the left column to search your distribution's package manager. For Qt and KDE,
look for packages that include the development headers and CMake files.

The table lists the packages the installer requests directly on Kubuntu 26.04.
APT may install additional dependencies. The installer reads its package lists from
[`dependencies.sh`](dependencies.sh).

| Dependency | Kubuntu 26.04 packages |
| --- | --- |
| C++20 compiler and build tools | `g++`, `cmake`, `make` |
| Qt 6 Widgets and Qt Quick | `qt6-base-dev`, `qt6-declarative-dev` |
| KDE Frameworks 6 | `libkf6coreaddons-dev`, `libkf6style-dev`, `libkf6windowsystem-dev`, `libkf6colorscheme-dev`, `libkf6config-dev` |
| KWin window decorations (KDecoration3) | `libkdecorations3-dev` |
| Python 3, NumPy and Pillow | `python3`, `python3-numpy`, `python3-pil` |
| SVG rendering (`rsvg-convert`) | `librsvg2-bin` |
| Time zone database | `tzdata` |
| IBM Plex Sans and Mono | `fonts-ibm-plex` |

### Preview on Wayland

To try Moonlight before installing it, run `./try.sh` from the source directory with the
[build dependencies](BUILD-KUBUNTU.md#dependencies) installed. It opens a Plasma desktop
in a window with its own settings. **The preview shares your personal files with your regular
desktop.** Deleting a file in the preview also deletes it from your computer.

## Applying the theme

1. Open **System Settings → Colours & Themes → Global Theme** and select **Moonlight**.
2. **Leave Desktop and window layout unchecked to keep your panels and widgets.**
   Selecting it replaces them with Moonlight's layout and enables the live wallpaper.
3. If you kept your layout, right-click the desktop, open **Desktop and Wallpaper** and
   select **Moonlight** as the wallpaper type.

For the matching lock screen background, open **Screen Locking** in System Settings, go to
the wallpaper settings and select **Moonlight: Lock Screen**. Plasma keeps its own clock
and unlock controls.

In Konsole, open **Settings → Edit Current Profile → Appearance** and select **Moonlight**.

## Live weather

Live weather is disabled by default. The wallpaper works entirely offline unless you enable it.

To enable live weather, open **Desktop and Wallpaper**, select **Use OpenWeatherMap for the
selected city**, enter your API key and choose **Check key**. Click **Apply** to save your settings.

The wallpaper sends your chosen city's coordinates and your API key to
[OpenWeatherMap](https://openweathermap.org/api/current) over HTTPS. **Plasma stores the key
on your computer in plain text.**

## Updating and uninstalling

### Updating

Updates replace the existing theme directories. Keep any personal files or customisations elsewhere.

- **Live wallpaper only** — Download the new ZIP file and run
  `kpackagetool6 -t Plasma/Wallpaper -u moonlight-wallpaper.zip`.
- **Prebuilt theme** — Extract the new archive into a fresh folder and run `./install-home.sh` there.
- **From source** — Update your checkout and repeat the original install command.
  Rebuild after a Plasma upgrade as well. Log out and back in to load the updated plugins.

### Uninstalling

Switch to another wallpaper first. If you also use the Moonlight theme or lock screen background,
choose replacements for those too.

| Installation | Removal command |
| --- | --- |
| Live wallpaper only | `kpackagetool6 -t Plasma/Wallpaper -r moonlight.sky` |
| Prebuilt theme | `./install-home.sh --uninstall` in the extracted folder |
| Home-only build from source | `./install.sh --uninstall --home` in the source directory |
| Full theme from source | `./install.sh --uninstall` in the source directory |

**Removing the full theme also removes the shared plugins for all users.** To remove only your
own theme files and keep those plugins, use `./install.sh --uninstall --home`.

## Development

The [design specification](specs.md) explains the visual design and the purpose of each file.
The [Kubuntu build guide](BUILD-KUBUNTU.md) covers building and testing Moonlight without
installing the theme.

On Kubuntu, install the build and test dependencies once, then run the test suite.

```bash
./install-deps-kubuntu.sh --tests
./test.sh
```

The tests use virtual desktop sessions and leave your desktop settings unchanged.
Run `./package.sh` to build and verify both downloadable packages.

## LLMs

Moonlight was developed with assistance from Opus 5.6, Astra 6.3 and Gemini Neon.

## Licence

Moonlight is licensed under [GPL-2.0-or-later](LICENSE).

The lunar surface and Milky Way use NASA imagery, which falls outside this licence.
The star data comes from the Yale Bright Star Catalogue. See the
[credits](wallpaper/package/contents/credits.txt) for details. NASA has not endorsed this theme.
