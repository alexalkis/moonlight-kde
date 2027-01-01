# Moonlight

A dark theme for KDE Plasma 6: a moonlit night over Athens, soft paper, and lamps where something is
alive. The moon at the upper right is the only light, so every edge is brightest at its top right corner.
Amber means one thing: this is chosen, or it is running.

![An empty Plasma desktop with a crescent moon above the Acropolis and a floating panel](previews/desktop.jpg)

*A real desktop, under the sky of 1 January 2027.*

## What is in it

- **Live wallpaper:** the real sky over Athens, or over any of some four hundred other places, with the moon's true phase,
  the planets, eclipses and shooting stars. It rests while it is covered, while the screen is locked and on battery.
- **Application style** for Qt programs, and paper for QML windows such as System Settings.
- **Window frames:** a crescent minimises, a half moon maximises, a lamp closes.
- **Plasma style** for the panel and popups, **colours**, **icons**, **cursors**, a **Konsole** colour scheme, a still wallpaper,
  and a **splash screen** in which the moon comes out of an eclipse.

One Global Theme chooses nearly all of it. Konsole has its own setting.

![Dolphin, the Desktop and Wallpaper dialog and System Settings showing Moonlight as the Global Theme](previews/applications.jpg)

## The living sky

![Stars and clouds cross the sky above Athens as lights go out in the city](previews/living-sky.webp)

*Looking south from Athens. Twelve hours in eight seconds, from New Year's Eve into 1 January 2027.*

With the live wallpaper selected, right-click the desktop and choose **Play the Night** to watch a full day of sky in 30 seconds.

## Install

It needs Plasma 6.3 or later. It has been used on Kubuntu with Plasma 6.6, on Wayland. X11 and other
distributions have not been tried.

```bash
git clone https://github.com/alexalkis/moonlight-kde.git
cd moonlight-kde
./install.sh
```

Run it as yourself. On Debian and Ubuntu it offers to install the packages that are missing. It asks for your
password for those and for three files, the window frames and the application style; the rest goes in
`~/.local/share`. `./install.sh --home` needs no root. It skips those three files and
omits the application style, window decoration and title-bar button layout from the Global Theme defaults.

Nothing is switched on yet. In System Settings, under Colours & Themes, choose the Global Theme **Moonlight**.
"Desktop and window layout" also brings the live wallpaper, but **it replaces your panels and widgets**. To keep them, leave it
out, then right-click the desktop, open Desktop and Wallpaper, and choose the wallpaper type Moonlight.

Run `./install.sh` again to update, also after an upgrade of Plasma, then log out and in. The
folders it made are replaced whole, so keep nothing of your own in them.

To try it first, `./try.sh` opens a whole Plasma desktop in a window, with settings of its own. Your files in
there are the real ones.

To remove it, choose another theme and wallpaper, then run `./install.sh --uninstall`.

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

builds everything and runs every test, in about half a minute. It installs nothing and opens no window. Besides
what building takes it needs Node.js, python3-astropy, KWin and Qt's `qmltestrunner`, and says so if one is missing.

## Licence

GPL-2.0-or-later; the text is in [LICENSE](LICENSE). The moon's face and the Milky Way are made from NASA's
pictures, which that licence does not cover, and the stars come from the Yale Bright Star Catalogue: see the
[credits](wallpaper/package/contents/credits.txt). NASA has not endorsed this theme.
