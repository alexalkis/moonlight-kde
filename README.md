# Moonlight

A dark theme for KDE Plasma 6: a moonlit night over Athens, soft paper, and lamps where something is
alive. The moon at the upper right is the only light, so every edge is brightest at its top right corner.
Amber means one thing: this is chosen, or it is running.

![The desktop](previews/fullscreenpreview.jpg)

*A real desktop on 25 December 2026. The folders and documents have had icons of their own since.*

## What is in it

- **Live wallpaper:** the real sky over Athens, or over any of some four hundred other places, with the moon's true phase,
  the planets, eclipses and shooting stars. It rests while it is covered, while the screen is locked and on battery.
- **Application style** for Qt programs, and paper for QML windows such as System Settings.
- **Window frames:** a crescent minimises, a half moon maximises, a lamp closes.
- **Plasma style** for the panel and popups, **colours**, **icons**, **cursors**, a **Konsole** colour scheme, a still wallpaper,
  and a **splash screen** in which the moon comes out of an eclipse.

One Global Theme chooses nearly all of it. Konsole has its own setting.

## Install

It needs Plasma 6.3 or later. It has been used on Kubuntu with Plasma 6.6, on Wayland. X11 and other
distributions have not been tried.

```bash
./install.sh
```

Run it as yourself. On Debian and Ubuntu it offers to install the packages that are missing. It asks for your
password for those and for three files, the window frames and the application style; the rest goes in
`~/.local/share`. `./install.sh --home` leaves those three out and needs no root.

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
[BUILD-KUBUNTU.md](BUILD-KUBUNTU.md) says how to build it and test the C++ parts without installing anything. The wallpaper's tests
need Node.js, python3-astropy and Qt's `qmltestrunner`, and the last a graphics card:

```bash
python3 build.py
for t in wallpaper/test/check_*.mjs; do node "$t"; done
python3 wallpaper/test/check_sky.py
/usr/lib/qt6/bin/qmltestrunner -input wallpaper/test
```

## Licence

GPL-2.0-or-later; the text is in [LICENSE](LICENSE). The moon's face and the Milky Way are made from NASA's
pictures, which that licence does not cover, and the stars come from the Yale Bright Star Catalogue: see the
[credits](wallpaper/package/contents/credits.txt). NASA has not endorsed this theme.
