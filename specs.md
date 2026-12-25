# Moonlight

A theme for KDE Plasma 6. The goal is the prettiest one there is. This file says what that
means, what has been decided and why, and how far along it is.

![The desktop at work](mockup/desktop-at-work.png)

**The mock-up is the spec.** `mockup/desktop-at-work.png` and `mockup/desktop-at-rest.png` are
what the finished theme has to look like. Where this text and the pictures disagree, ask; where the
theme and the pictures disagree, the theme is wrong. Nothing ships that is uglier than they are.

## 1. What makes it pretty

1. **One idea, everywhere.** Panel, window frames, buttons, menus and terminal look as if the same
   hand made them. Most themes stop at the panel, and the first settings dialog is plain Breeze.
2. **Light that makes sense.** One light, and everything agrees about where it is.
3. **Restraint.** Quiet neutrals and one accent, which always means something.
4. **The boring parts.** Spacing, disabled text, focus rings, scrollbars. They are what is on the
   screen all day.
5. **Still pretty at six in the evening.** Text is comfortable after eight hours of it. A theme that
   only looks good in a screenshot has failed.

## 2. The rules

**The moon is the only light.** It is at the upper right. An edge is brightest at its top right
corner and fades away from it; shadows fall down and to the left. This holds for windows, menus,
buttons, folders and the panel, whatever wallpaper is behind them.

**Amber is lamplight, and only what is chosen or alive has it:** the selected item, the current
place, a switch that is on, the default button, the running app in front, the text cursor, the
active window's close button. Amber is never decoration. The one exception is the light inside a
folder.

**The window buttons are phases of the moon.** A crescent minimises, a half moon maximises, a lit
lamp with a cross in it closes. In a window that is not active the lamp is out, until the pointer is
on it. While a window is maximised its half moon is full. They are told apart by shape, not only by
colour.

**A selection is a tint and a lit name,** not a slab of solid amber. A menu is the exception: one
short row, under the pointer, can be solid. Selected files in Dolphin are the other one: they have the
tint, and the current one its edge, but the name is not lit (§6, step 4).

**Surfaces are soft paper.** Title bars, toolbars, sidebars, dialogs, menus and the panel are dark
paper, and the moon lights its bumps from the upper right. Whatever you read or press is smooth: file
lists, editors, the terminal, fields and buttons. Menus have it at half the strength of the rest,
because they are small and full of text. If you notice the paper before the words, it is too strong.

**The panel** floats at the bottom and runs the full width. The clock and the tray stay in the
corner the hand expects, and it does not get cramped with ten windows open.

**Type** is IBM Plex Sans, and IBM Plex Mono in the terminal. Plex Sans has Greek of the same quality
as its Latin.

## 3. Colours

`palette.py` is the only place a colour is written down. Everything else is generated from it.

| Name | Colour | For |
|---|---|---|
| `DEEP` | `#0d1022` | the terminal, and wells sunk into a window |
| `NIGHT` | `#141830` | behind everything you read |
| `DUSK` | `#1b203c` | windows |
| `RAISED` | `#252b50` | the top of a title bar, tooltips |
| `RAISED2` | `#1f2445` | the foot of a title bar, and the toolbar that goes on from it |
| `BUTTON` | `#2a3056` | buttons |
| `LINE` | `#333a64` | separators, and edges away from the light |
| `MOON` | `#b4c2fb` | an edge the light falls on |
| `INK` | `#e8ebfb` | text |
| `INK_DIM` | `#a6b0d6` | text that can wait |
| `LAMP` | `#ffbe6b` | the accent (§2) |
| `ON_LAMP` | `#2b1a0a` | text on amber |

Links, visited links, good, warning and bad are in the same file, and so are the shades of the panel
and of the controls. The warning orange is redder than
the lamp on purpose, because the lamp is not a warning.

**Text has to be readable.** `build.py` checks the text colours of the colour scheme, the terminal and
the Plasma style against their backgrounds, and stops if any is under 4.5:1. For the application style
it checks 51 pairs, listed in `style/grounds.py`, with the paper at its lightest and the pointer on it;
the tightest is dim text on a chosen tab, 4.9:1. Ordinary text is far over: `INK` is
14.7:1 on `NIGHT` and 13.4:1 on `DUSK`. Disabled text has to be 3:1 in
applications, and is not checked in Plasma, which derives it.

The paper (§2) comes from `paper.py`, as a tile laid over the surface's colour. It is drawn one tile
pixel to one screen pixel, whatever the desktop's scale: scaled, it blurs. At its lightest point on
`DUSK`, `INK` is still 12.4:1 and `INK_DIM` 6.9:1. The pictures here are 1920x1080, half the size of
the screen it was chosen on, so they show the paper a little weaker than it is.

The terminal's black is lifted off the background, or black text would vanish on it. Its bright
black is lighter than usual, because that is what comments and hints are printed in.

## 4. The wallpaper

Athens on Christmas Eve 2026 at 21:00, looking east: Hymettus, the city, the lit Acropolis, and a
chapel and cypresses on the near hill. `mockup/wallpaper.py` paints it, and it comes out the same
every time.

- **The stars are real**, from the Yale catalogue that Mpalitsa already has
  (`../mpalitsa/src/gfx/stars.inc`). Orion is rising on its side and Sirius is over the Acropolis.
- **The moon has its real face**, from NASA's lunar map (LRO, public domain,
  [svs.gsfc.nasa.gov/4720](https://svs.gsfc.nasa.gov/4720)), and leans the way it does at that hour.
  Its place is not real: it has to be where the light comes from (§2).
- **The chapel is to be found, not noticed.** Its lamps are dim and have next to no halo. The
  Acropolis is the warmest thing on the horizon, but it must not pull the eye off the windows.

## 5. Day and night

Moonlight is night at any hour, also at eleven in the morning. People choose it for how it looks,
not for what time it is. When the sky is live (§6, step 5) it goes on following the real time by
day, as if somebody had switched the sun off: those stars are up there, behind the daylight. So
there is no special case, and no jump at sunrise.

Later there may be a daytime twin, **Sunlight**: the same hills in the morning, light surfaces, and
the sun where the moon was, so that every edge and shadow rule still holds. Plasma can already
switch between two themes by the time of day, so we write no switch of our own.

## 6. The steps

Each one is usable without the next.

| | Step | State |
|---|---|---|
| 1 | Colour scheme, Konsole colours, wallpaper as a picture | **built** |
| 2 | Window decoration, with the moon-phase buttons | **built** |
| 3 | Plasma style: panel, popups, tooltips | **built** |
| 4 | Application style in C++ (QStyle): menus, buttons, lists, tabs, scrollbars | **built** |
| 5 | Live wallpaper plugin: the real sky, now | next |

Bundling them as one Global Theme comes when there is enough to bundle.

**Step 1, as built.** The colours were tried on a window of ordinary controls, drawn off-screen in
stock Breeze, and then, with the Konsole colours and the wallpaper, on a whole Plasma desktop in a
window (`try.sh`). With stock Breeze a selected row is a slab of solid amber, against §2; a colour
scheme cannot change that, so it waited for step 4.

**Step 2, as built.** `decoration/` is a KDecoration3 plugin in C++. Its colours and its paper are
generated from `palette.py` and `paper.py` when it is built. The edge is one logical pixel, rounded to
whole screen pixels, and shades from the upper right. The title is on the left; the buttons go where
System Settings puts them, and the kinds the mock-up does not have are plain strokes. In a maximised
window the corner of the screen presses the last button. The border size setting is ignored: there is
always just the edge.

It was tested in a KWin without a screen. At 1.75x: minimise, maximise, close, the screen corner, a
double click on the title, and that hovering leaves no trace. At 1x and 1.75x: that the paper is not
scaled. The strokes for shade, help, all desktops, the application menu and hiding from screen
capture have not been looked at. In the mock-up the file manager's buttons are in its toolbar. That cannot be
done from a decoration, so real windows have a title bar above the toolbar.

It is not installed by `build.py`, because KWin only looks for plugins in Qt's own directories.
`cmake --install` puts it there and needs root and the prefix `/usr`. `try.sh` needs neither.

**Step 3, as built.** `plasma_style.py` draws the SVGs: the panel, popups, tooltips, task buttons,
chosen rows, and the head and foot of a popup. Everything else comes from Plasma's default style in
our colours, such as the amber line on the panel over an applet that is open. The style carries its
own copy of the colour scheme, so it looks the same whatever scheme the applications have.

- **The panel** is 93% opaque while it floats. When a window comes near, Plasma docks it and swaps in
  a solid one. The app in front has a lamp under its icon. Others that run have a dim mark, dimmer if
  minimised, and an app with several windows has a second dot beside its mark. An app that wants
  attention is in the warning orange. With names beside the icons, the lamp is as much longer as the
  button is wider.
- **Popups** have a window's edge and shadow, and paper at a menu's strength, because they are small and
  full of text. Tooltips are the same on `RAISED`, with a small shadow.
- **A chosen row** is a tint. The name is not lit: its colour is not the style's to set. A row is solid
  amber only while it is held down.
- **Right-click menus are not in it.** The menus of the panel, the task buttons, the tray and the
  desktop are ordinary Qt menus, like those in applications. All of them came with step 4.

It was tested in a KWin without a screen, at 1.75x: the panel floating and docked, 44 and 54 high, and
at the left of the screen; the launcher, calendar and tray; tooltips, a notification and the volume
display; and every state of a task button. At eight scales from 1x to 3x, and at every fraction of
a pixel a frame can end on, its sides meet its corners. Not looked at: a panel at the top or the right
of the screen, widgets on the desktop (they have the default background), the lock screen, a task
button with a progress bar in the real panel, and whether anything is slower.

**Step 4, as built.** `style/` is a Qt 6 widget style in C++, called Moonlight. It is our own, on
KDE's `KStyle`, and not a layer over Breeze: Breeze paints some things where a layer cannot reach, such
as the flat strip over a settings page, and its own drawing hardly ever asks the layer. The price is
that every control is ours to look after.

- **Menus** are the popups of step 3, with the row under the pointer in solid amber. That covers the
  right-click menus of the panel, tasks, tray and desktop, and the lists that drop from a button.
- **Surfaces.** Title bar, menu bar, toolbar, sidebar, page and status bar are one sheet of paper: the
  title bar's tile now starts at the corner of the window's contents, where the style's does. The
  toolbar goes on from the foot of the title bar without a seam, and a window can be dragged by it.
- **Controls** have a look for the pointer, for being held down, for keyboard focus (an amber ring) and
  for being disabled. The chosen tab is what the mock-up does not show; it has the panel's lamp under it.
- **Selections** are the tint and the lit name, in lists, trees and sidebars.
- **Enter does what it did in Breeze.** Only the buttons at a dialog's foot can be the default one.
- **Other colour schemes.** Where the palette is not Moonlight's, controls are drawn from that palette
  and have no paper. System Settings needs it for its previews.

What the mock-up shows and a style cannot do:

- **The amber label on a selected file.** Dolphin paints its files itself. It takes one accent colour
  from us, for the tint and the edge, and draws the name in the ordinary text colour. The mock-up is
  wrong there, and this is right.
- **The glow round the default button and the switch.** A widget cannot paint outside itself.
- **QML pages.** System Settings gets our buttons, fields and foot, but its lists have the colour
  scheme's solid amber row, and its pages are flat. QML programs that are not built on widgets do not
  use a widget style at all.
- **The text area in Kate** has Kate's own colour theme, chosen in Kate.

It was tested off-screen, with a page of every control in every state (`style/test/gallery.cpp`) at 1x
and 1.75x, right to left, and in 16 point with long Greek names. Then in a KWin without a screen at
1.75x: Dolphin with icons and details, its settings, Kate, Kate right to left, a file dialog, System
Settings, submenus, and the menus of the desktop, panel, launcher, a task and the tray. In
Dolphin, Kate and a dialog the paper was found to start at the same pixel in the title bar as in the
rest of the window.

Speed, against Breeze, at 1.75x. On the test page a frame of scrolling took 0.7 to 0.8 ms (Breeze 0.8
to 0.9) and one of resizing 6.2 to 6.5 ms (Breeze 6.4 to 7.2). In Dolphin, resizing cost the same
processor time, and scrolling 3.8 ms a step against 3.4. What KWin itself spends was not
measured.

Not tried: dragging a window by its toolbar, `cmake --install`, X11, two screens of different scale, a window in the middle of moving between them,
dock widgets being dragged, toolbars at the side, LibreOffice, a screen reader, and a day's work in it.
Nothing is animated when the pointer comes and goes.

It is not installed by `build.py`, for the same reason as the window frames: `cmake --install`, root.

**The paper** arrived in pieces: title bars with step 2, the panel and popups with step 3, the rest
with step 4. Apps that paint their own backgrounds stay flat: the pages of System Settings and Discover,
which are QML, and Chrome and GTK apps.

A Plasma style can draw the tile unscaled, at any scale, but only with the hint
`hint-compose-over-border`; the ordinary way of tiling scales it. Measured at 1.75x, the docked panel,
the calendar and a tooltip had every pixel within one level of 255 of the tile. Where a popup is not a
whole number of pixels wide, Plasma presses it to fit by less than a pixel: in the launcher 86% of the
pixels were exact and the rest at most 3 levels off.

**Step 5's settings** are a page in Plasma's own Desktop and Wallpaper dialog, as in the mock-up:
whose sky, real time or a fixed hour, how strong the Milky Way is, and whether to show planets, city
lights, clouds and constellations. The astronomy is Mpalitsa's `nightsky`, which has no SDL in it.
Its view is to the south and this one is to the east, so its projection cannot be used as it is.

The theme has no settings program of its own.

## 7. Not decided

- **Icons.** The folders in the mock-up are ours. The plan is to recolour Breeze's folders and leave
  the rest; a whole icon set is hundreds of drawings.
- **Splash, lock screen and cursors.** None is drawn yet.
- **The horizon** may be too purple. It could go bluer and colder.
- **The name.** Moonlight is also a well-known game-streaming program. We know, and like the name
  anyway. Search the KDE Store for it before a release.
- **The licence.**

## 8. Files

```
palette.py            every colour, and the contrast sum
paper.py              the paper, as a tile; needs numpy and Pillow
plasma_style.py       the Plasma style, as SVGs; build.py runs it
build.py              writes the theme into dist/share; --install copies it to ~/.local/share
try.sh                the theme on a whole Plasma desktop, in a window, with its own settings
decoration/           the window frames, in C++; needs libkdecorations3-dev
  generate.py         writes palette.h and paper.png for them
style/                the application style, in C++; needs libkf6style-dev, libkf6windowsystem-dev,
                      libkf6colorscheme-dev and libkf6config-dev
  look.cpp            its colours, and the shapes everything is drawn with
  draw.cpp            every control
  style.cpp           sizes, places and behaviour
  grounds.py          what text ends up on, for build.py to check
  test/gallery.cpp    every control in every state, and how long a frame takes (-DGALLERY=ON)
shared/shadow.h       the shadow of windows and menus
mockup/
  desktop-at-*.png    the spec, as pictures
  build_mockup.py     draws them, as two web pages
  wallpaper.py        paints the wallpaper; needs numpy, Pillow and ../mpalitsa
  moon-map.jpg        NASA's map of the moon
```

`python3 build.py --install` never switches anything on. That is done in System Settings, or with
`plasma-apply-colorscheme Moonlight` and `plasma-apply-desktoptheme moonlight`.
