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
active window's close button. In icons, keep amber to the small details in the mock-up, such as
the light inside a folder, the heading on a document and the point beside the launcher's crescent.

**The window buttons are phases of the moon.** A crescent minimises, a half moon maximises, a lit
lamp with a cross in it closes. In a window that is not active the lamp is out, until the pointer is
on it. While a window is maximised its half moon is full. They are told apart by shape, not only by
colour.

**A selection is a tint and a lit name,** not a slab of solid amber. A menu is the exception: one
short row, under the pointer, can be solid. Selected files in Dolphin are the other one: they have the
tint, and the current one its edge, but the name is not lit (§6, step 4).

**Surfaces are soft paper.** Title bars, toolbars, sidebars, dialogs, menus and the panel are dark
paper, and the moon lights its bumps from the upper right. Whatever you read or press is smooth: file
lists, editors, the terminal, fields and buttons. The paper is at 35% strength on windows and
the panel. Menus, popups and tooltips use 20% because they are small and full of text.
If you notice the paper before the words, it is too strong.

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
| `INK_DIM` | `#b0bade` | text that can wait |
| `LAMP` | `#ffbe6b` | the accent (§2) |
| `ON_LAMP` | `#2b1a0a` | text on amber |

Links, visited links, good, warning and bad are in the same file, and so are the shades of the panel,
of the controls and of the sky. The brushwork of the hills, the chapel and the city is in
`wallpaper/paint.py`, as it is in the mock-up's painter. The warning orange is redder than
the lamp on purpose, because the lamp is not a warning.

**Text has to be readable.** `build.py` checks the text colours of the colour scheme, the terminal and
the Plasma style against their backgrounds, and stops if any is under 4.5:1. For the application style
it checks 51 pairs, listed in `style/grounds.py`, with the paper at its lightest and the pointer on it;
the tightest is dim text on a chosen tab, 4.98:1. Ordinary text is far over: `INK` is
14.7:1 on `NIGHT` and 13.4:1 on `DUSK`. Disabled text has to be 3:1 in
applications, and is not checked in Plasma, which derives it.

The paper (§2) comes from `paper.py`, as a tile laid over the surface's colour. It is drawn one tile
pixel to one screen pixel, whatever the desktop's scale: scaled, it blurs. At its lightest point on
`DUSK`, `INK` is still 12.47:1 and `INK_DIM` 6.9:1. The pictures here are 1920x1080, half the size of
the screen it was chosen on, so they show the paper a little weaker than it is.

The terminal's black is lifted off the background, or black text would vanish on it. Its bright
black is lighter than usual, because that is what comments and hints are printed in.

## 4. The wallpaper

The mock-up is Athens on Christmas Eve 2026 at 21:00, looking east: Hymettus, the city, the lit Acropolis, and a
chapel and cypresses on the near hill. `mockup/wallpaper.py` paints it, and it comes out the same
every time. That picture is still installed, as an ordinary wallpaper. The live one (§6, step 5) is
the same view with the sky moving.

- **The stars are real**, from the Yale catalogue
  (`mockup/stars.inc`, a copy of Mpalitsa's table, so that Moonlight builds on its own). Orion is rising on its side and Sirius is over the Acropolis.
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
| 5 | Live wallpaper plugin: the real sky, now | **built** |

All five are bundled as one Global Theme, below.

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

The highlight falls away the same distance down the right edge as along the top. On an inactive
window it fades to a fifth of its strength, and the title bar and toolbar cool together. The
shadow has a narrow contact layer (four pixels of blur, two left and three down) and a softer
layer that reaches well beyond it (36 pixels of blur, 18 left and 32 down).

It was tested in a KWin without a screen. At 1.75x: minimise, maximise, close, the screen corner, a
double click on the title, and that hovering leaves no trace. At 1x and 1.75x: that the paper is not
scaled. The strokes for shade, help, all desktops, the application menu and hiding from screen
capture have not been looked at. In the mock-up the file manager's buttons are in its toolbar. That cannot be
done from a decoration, so real windows have a title bar above the toolbar.

It is not installed by `build.py`, because KWin only looks for plugins in Qt's own directories.
`install.sh` puts it there, with sudo. `try.sh` needs no root.

**Step 3, as built.** `plasma_style.py` draws the SVGs: the panel, popups, tooltips, task buttons,
chosen rows, and the head and foot of a popup. Everything else comes from Plasma's default style in
our colours, such as the amber line on the panel over an applet that is open. The style carries its
own copy of the colour scheme, so it looks the same whatever scheme the applications have.

- **The panel** is 93% opaque while it floats. When a window comes near, Plasma docks it and swaps in
  a solid one. The app in front has a lamp under its icon. Others that run have a dim mark, dimmer if
  minimised, and an app with several windows has a second dot beside its mark. An app that wants
  attention is in the warning orange. With names beside the icons, the lamp is as much longer as the
  button is wider. The panel has 16-pixel corners and eight pixels of space at each end.
  The Moonlight layout adds eight pixels to Plasma's default height and keeps tray spacing
  at Normal. Digital Clock uses IBM Plex Sans Medium at 14 pt with the smaller date below it
  (`ddd d MMM`). Plasma shares the weight between the two lines. Updating the theme keeps
  an existing panel's height and widget settings.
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
- **Spacing.** A sidebar row has five more pixels of height than an ordinary text row.
  Dolphin's Places dock has six extra pixels on either side. The toolbar has seven pixels
  around its contents, and menu rows allow eight above and below the text. Details and compact
  lists keep their density. Qt icon grids get four extra pixels per cell in both directions.
- **Enter does what it did in Breeze.** Only the buttons at a dialog's foot can be the default one.
- **Other colour schemes.** Where the palette is not Moonlight's, controls are drawn from that palette
  and have no paper. System Settings needs it for its previews.

What the mock-up shows and a style cannot do:

- **The amber label on a selected file.** Dolphin paints its files itself. It takes one accent colour
  from us, for the tint and the edge, and draws the name in the ordinary text colour. The mock-up is
  wrong there, and this is right.
- **Dolphin's grid spacing.** Dolphin chooses its own cell sizes. The medium and large Moonlight
  folder and document drawings leave a little space inside the icon. Thumbnails keep their size.
- **The glow round the default button and the switch.** A widget cannot paint outside itself.
- **QML pages.** System Settings gets our buttons, fields and foot, but its lists have the colour
  scheme's solid amber row. Its pages have paper by other means (below). QML programs that are not built on widgets do not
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

Not tried: dragging a window by its toolbar, X11, two screens of different scale, a window in the middle of moving between them,
dock widgets being dragged, toolbars at the side, LibreOffice, a screen reader, and a day's work in it.

**Light and motion.** Pressing a button lights the opposite lip of the rim. A focused field
reflects a little amber just inside its outline. At normal speed, button hover takes 100 ms,
press and release 50 ms, a tick or radio dot 120 ms, and the lamp travelling under the tabs
160 ms. Window activation takes 180 ms. The close lamp warms up under the pointer in 140 ms,
even on an inactive window. A change of direction starts where the last frame left off.
The application style and the decoration both read Plasma's `KDE/AnimationDurationFactor`
from `kdeglobals` when a transition starts. Zero makes changes immediate.

`test.sh` runs `style/test/motion.cpp`, which checks the lighting,
shadow falloff, transitions, reversals and disabled animations off-screen. It uses its own
temporary settings.

It is not installed by `build.py`, for the same reason as the window frames; `install.sh` does it.

**The paper** arrived in pieces: title bars with step 2, the panel and popups with step 3, the rest
with step 4, and QML windows after step 5. Chrome and GTK apps paint their own backgrounds and stay flat.

QML windows (System Settings, Discover, Plasma's own settings dialogs) fill their backgrounds with plain
rectangles and ask no style about it. `style/quickpaper.cpp` looks through such a window before each
frame, finds the large rectangles in a window's colour and lays the tile on them, under what they hold.
Lists stay smooth, and so do the dark sidebars, which have a list's colour. It is a plugin of its own,
which the style loads when the first QML window comes up; the panel, the desktop, popups and KWin are
left alone, and with Qt's software renderer the pages stay flat. It goes by Qt's name for a rectangle and
by our exact colours, so an update of Qt or Plasma can make the pages flat again. To do without it, and
then start the program again:

    kwriteconfig6 --file moonlightrc --group Style --key QmlPaper false

Tested in a KWin without a screen at 1.75x. In Plasma's wallpaper dialog the paper starts at the corner of
the window's contents, and 99.5% of the pixels compared were the tile's. The dialog was opened, clicked through and
closed nine times, in three sessions, without a crash. Another colour scheme takes the paper away and
Moonlight brings it back. Looking through the window typically took 0.05 ms a frame in that dialog and
0.1 ms in Discover, 0.4 ms at worst; what the graphics card spends was not measured. Not tried: scrolling
long pages, resizing, and two screens of different scale.

A Plasma style can draw the tile unscaled, at any scale, but only with the hint
`hint-compose-over-border`; the ordinary way of tiling scales it. Measured at 1.75x, the docked panel,
the calendar and a tooltip had every pixel within one level of 255 of the tile. Where a popup is not a
whole number of pixels wide, Plasma presses it to fit by less than a pixel: in the launcher 86% of the
pixels were exact and the rest at most 3 levels off.

**Step 5, as built.** `wallpaper/` is a Plasma wallpaper called Moonlight, in QML with one fragment
shader. There is no C++ in it, so `build.py --install` puts all of it in the home folder and nothing
needs root. The land, the city, the clouds and the moon's face are pictures, painted by `build.py`.
The sky is worked out: 9,095 stars of the whole sky from the Yale catalogue, five planets, the Milky Way
and 81 constellation figures.

- **The sky** is the one over the chosen place, looking east, south, west or north, or along any compass
  bearing from 0 to 359. East is the default. The land is the same whichever way it is: only the sky
  turns. Mpalitsa's title looks south, so that is the choice that resembles it. The mock-up looks a
  little north of east: at 78, on its date, this is its sky, with one difference: the Milky Way is where
  it really is, and the bright patch the mock-up had over the Acropolis is gone. Naked-eye deep-sky
  objects sit in their true places — the Orion Nebula, Pleiades, Andromeda Galaxy, Lagoon and Carina
  nebulae, the Large and Small Magellanic Clouds, Omega Centauri, 47 Tucanae, the Beehive and the
  Perseus Double Cluster — and follow the Milky Way slider and moonlight washout.
  The Milky Way itself is the real one, with its dust: the Great Rift, the Pipe Nebula, the bright cloud in
  Sagittarius. It is NASA's Deep Star Maps of 2012, with the stars taken out; `make_milky.py` says how. Only
  the brightness is theirs, because the colours have the survey's plates in them, as squares. Ours are from
  the palette, warm about the centre and blue along the arms. The centre is lifted a little: the
  catalogue misses stars in the crowd there.
  The slider defaults to 22%. At 80% lunar illumination or higher, the strength drops
  to 12% by default. As Earth's umbra covers 0%, 25%, 50%, 80% and 100% of the Moon,
  strength rises through 12%, 22%, 32%, 45% and 62%, interpolating linearly between
  points and retracing them as the shadow retreats. Custom settings scale proportionally
  up to 100%, and zero stays off.
- **The moon** stays at the upper right (§2). Its phase is real, and the dark side has earthshine.
  The sunlit face shifts smoothly from pale champagne at full moon to gold at crescent,
  leaving the earthshine and surrounding glow cool. The tint fades in Earth's shadow.
  Tangent slopes packed into `moon.png` give craters and highland scarps grazing relief along crescent
  and quarter terminators while fading away at full moon. During real penumbral, partial and total
  lunar eclipses, Earth's curved shadow sweeps across the disc in copper-amber with a faint ozone
  fringe, warming the lunar glow and letting the stars and Milky Way emerge during totality. At new
  moon a thin crescent is left, and the glow never falls under 60%, because the theme's light has to
  come from somewhere. Its tilt depends on the latitude and on which way the sky looks: as it rises,
  looking east; as it sets, looking west; upright between. In Sydney it is the other way up.
- **Clouds** controls two layers. The lower one has thickness: a slab of cloud above the hill, seen in
  perspective from below and lit from where the moon is, so that edges turn silver, thin cloud glows and
  the bodies stay indigo. It covers 35% of the sky, or what live weather reports. The moon shines
  through thin cloud, blurs behind thicker, and is lost in rain. In an eclipse the clouds go copper
  and dim. They drift and slowly change shape, some two pixels of a 4K screen at a time, and
  come round after eight days. Higher, thinner cirrus catches silver light at its edges, veils
  the moon and spreads its halo.
- **What the clouds cost.** They are drawn by a shader of their own at half the size of the screen, once
  for every time the sky moves: 2 to 3 ms at the usual 35% and about 13 at 95%, on an RTX 3080
  at 3840x2160. While the sky catches up they are drawn at a quarter, about 5 ms at 95%. The picture of
  them takes 16 MB. No slower card has been tried; there, switching Clouds off saves all of it.
- **Lunar halo** adds a faint ring outside the ordinary glow, with a warm inner rim and a
  diffuse blue outer edge. It follows the moon's phase and the drifting cirrus, and also works
  at a fixed hour. It is off by default.
- **Lunar corona** adds two soft coloured bands close to the moon, blue along the inner edges
  and warm on the outside. Thin cirrus brings them out. The corona and the larger halo can
  be used separately or together. Both work at a fixed hour and are off by default.
- **Foreground vegetation** adds patches of scrub and grass on the nearest ridge. The leaves
  and tips facing the moon pick up its light. It is off by default.
- **Chapel candlelight** lets the light behind the warm panes flutter briefly and spill onto the
  walls. It is off by default and needs real time. A flutter lasts about 1.65 seconds, with a
  frame every 110 ms. The timer stops between flutters and when the chapel is outside the picture.
- **Distant lightning** is off by default and available in real time. A silent violet glow rises
  behind the hills for 140 ms and fades over 850 ms. The first pulse comes after 1 to 3 minutes
  of visible sky and the next after 12 to 28 minutes. It works independently of shooting stars
  and clouds. When clouds are on, they light up from behind.
- **Moonlight on the land** lights the ridges, exposed rock, cypress edges, chapel dome and
  cross, and the tips of the foreground vegetation together. Four samples across the lunar
  disc measure how much light passes through the visible cloud layers. A passing cloud
  softens the silver edges even at constant weather coverage. They disappear at new moon
  and during totality. The chapel lamps, city lights and Acropolis floodlights stay warm.
- **The city lives.** It is a plain in perspective, with districts that each have a street grid of their own, some
  lively and some quiet, long avenues, and parks where nobody lives. The street lamps burn all night. Every window
  has a time of its own to go dark and another to light up: nearly all are lit at nine in the evening, about a third
  at one, one in twenty at four, and from five they come back. The cars on the avenues follow the same
  day, and the glow on the horizon sinks a little when the city sleeps. It is always night here, so by day a bit over
  half the windows are lit. It goes by the clock of the chosen place, or by the fixed hour, and comes with City
  lights. The chapel's lamp never goes out: somebody is in.
- **How a window is switched.** Each is alone in a cell of 8 by 7 pixels of the picture, and its light ends inside it. The
  shader makes two hours out of the number of the cell. So one picture is enough, with lamps, windows and cars one above
  the other: 21 MB of the card's memory at 3840x2160, where it was 7. The time it takes could not be told from none.
- **The land answers the sky.** In rain the city's lights stretch out on wet streets, and the chapel's door and
  window lie on the ground in front of it. Snow gathers on the mountain and the near hill first, then on
  roofs, the walls of the Acropolis, rock ledges and cypresses; the chapel lights it at the door. Lightning shows the ravines of the mountain
  for as long as it lasts, on the slopes that face it. In a total eclipse the land turns copper, less so
  behind cloud. The lamps, windows and floodlights keep their own colour. There are no switches: wet and snow
  need live weather, lightning its own switch, and the eclipse nothing. On any other night not a pixel is
  different.
- **What makes it possible** is `relief.png`, painted with the land: how each point faces, to the right and up,
  and how readily something lies on it. The ravines were cut by letting water run down a rough slope 140
  times. The picture is loaded only on the nights that need it: about 30 ms once, and some 15 MB of the card's memory
  at 3840x2160. The drawing costs at most 1 to 2 ms more on an RTX 3080, too little to measure well.
- **Shooting stars** are on by default in real time. A streak lasts 0.9 to 1.5 seconds and sometimes
  sheds a fragment. Thin cloud softens it. Behind thicker cloud only a moving glow is left,
  and dense cloud hides it altogether. Normally there is one every 8 to 20 minutes of visible sky. Within two days
  of August 13 and December 14 the rate quadruples while the corresponding Perseid or Geminid
  radiant is above the horizon. The dates and directions are approximate, from the
  [IMO calendar](https://www.imo.net/files/meteor-shower/cal2026.pdf#page=25). Individual
  streaks are simulated. The fixed-hour setting keeps the sky still.
- **Between animations it draws once in ten seconds**, in which a star moves one pixel of a 4K
  screen, and once a minute
  when it is set to a fixed hour, if there is anything new. The stars stay steady. Twinkling was measured in
  the prototype: at 10 frames a second about 1% of a processor core, at 60 about 4%, always.
- **It stops** while a maximised or full-screen window covers its screen, while the session is locked,
  and on battery. It is put right the moment it is uncovered or unlocked, on battery too. KWin asks a
  covered wallpaper for frames all the same, so it finds out by itself, from Plasma's own QML modules.
  If one of those is missing, that reason to stop is lost and the rest works.
- **A screen that is off needs no check of its own.** The wallpaper is not told and its timers go on, but it is hardly
  asked for frames any more. Measured for a minute each with the desktop in view, at 3840x2160 on an RTX 3080 under
  Wayland (KWin 6.6.7): the whole of plasmashell took 1.63 ms of processor time a second with the screen on and 0.46
  with it off, about 0.05% of a core, and its drawing thread woke 7.1 times a second and then 0.1. The live weather
  is not paused by it.
- **It plays.** The desktop's right-click menu has three entries. *Play the Night* runs the next 24 hours in 30
  seconds, from the picture that is there. *Show the Next Eclipse* finds the next total eclipse of the moon that the
  chosen place sees at its deepest, and plays its four and a half hours in 15 seconds. *Show the Geminids* or *the
  Perseids*, in the week before and after their best night, plays that night in 20. The entry of what is playing says
  Stop Playing. A maximised or full-screen window or the lock screen ends it too. The present goes on underneath, and at the end the
  picture dissolves into it, as the clouds are elsewhere by then. The time stands under the moon and not in a corner,
  because desktop icons begin at the top left. During an eclipse it also says where the real moon stands, as the one in
  the picture never moves: that it is not up yet and when it rises, how high it is and in which direction, or when it
  set. On New Year's Eve 2028 it rises over Athens a minute before the shadow reaches it. A show has the usual clouds and no live weather: it could hide the
  eclipse, and is not that night's anyway. At 3840x2160 it keeps 60 frames a second on an RTX 3080, at 70 to 80 W
  where the card takes 31 at rest; afterwards nothing runs. One thing it cannot know: summer time in another year and another
  zone. It takes the place's present offset, so there an eclipse may be given an hour off.
- **It catches up.** Uncovered, unlocked or plugged in after ten minutes or more, the sky turns from where
  it was last seen to where it is now: 1.8 seconds, and 0.12 more for every hour. After days it starts
  with the stars where they were and goes round once at most. It jumps instead on battery, at a fixed
  hour, and when animations are switched off in System Settings. Covered again on the way, it stops
  there and takes the rest the next time. A monitor that wakes from sleep may be gone for a few seconds, and Plasma then
  makes a new wallpaper, often still behind the lock. So a new one asks whether the session is locked, and `seen.mjs`
  remembers what each screen showed last, for as long as plasmashell runs.
- **The picture is kept** in a texture, 32 MB at 3840x2160. Qt draws a whole window again when
  anything in it moves, and rain, snow and widgets used to make it work out the sky each time: 0.6 ms on an RTX 3080
  at that size, now 0.07.
- **Screens.** A taller screen gets more sky, a wider one more hills, up to 32:9. A narrow one keeps the
  right side, with the moon and the Acropolis.
- **The settings** are a page in Plasma's own Desktop and Wallpaper dialog, as in the mock-up: whose sky,
  which way it looks, real time or a fixed hour, how strong the Milky Way is, and planets, city lights,
  clouds, lunar halo, lunar corona, foreground vegetation, chapel candlelight, distant lightning,
  shooting stars and constellations. The places are the
  418 of the system's time zone list. Typing finds one. The sky works offline by default.
- **Live weather** is optional. In Desktop and Wallpaper, enable Live weather, paste an
  OpenWeatherMap key, choose Check key and Apply. Plasma saves the key in plain text
  in its per-user wallpaper settings. Checking the key and live updates send the selected
  city's coordinates and key over HTTPS to [OpenWeatherMap](https://openweathermap.org/api/current).
  Each active wallpaper requests current conditions every 15 minutes. A fixed hour fixes
  the sky and freezes precipitation motion, but the weather is still current.
  Clouds and Distant lightning switch their effects on or off immediately in either mode.
  With live observations, enabled clouds follow reported coverage and enabled lightning
  occurs only during thunderstorms in real time. Haze, rain and snow are independent of
  the Clouds switch. Rain and snow animate only while the sky is running.
  During precipitation the display updates more often.
  Turning off Live weather or clearing the key immediately restores manual settings.
  OpenWeatherMap does not say what lies on the ground, so `ground()` in `weather.mjs` works it out from one
  report to the next. Rain wets it within half an hour and it dries in 2 to 6 hours, sooner when warm or windy. A millimetre of
  water makes a centimetre of snow, 4 cm cover everything, and it melts by the temperature. This
  is kept with the last observation, so snow is still there after a frosty day with the computer off. What fell
  while it was off is not known, nor what lay there before the first report. The rates are
  rules of thumb.
  Automatic changes to cloud cover, wind, visibility, rain, snow and the ground dissolve in, in
  three seconds, for which the sky is drawn once. It used to be a minute, in steps of two seconds, and they could be seen.
  In the first three seconds in view they are there at once, as nobody saw what was before.
  A rejected key or an observation reaching three hours old triggers a fade back to
  manual settings. A failed request uses the last observation for that city until then,
  and is tried again after 1, 2 and 5 minutes, then every 15; a rejected key or a rate limit waits the usual 15. Observations
  are cached without keys under `$XDG_CACHE_HOME/moonlight/weather.ini` (normally
  `~/.cache/moonlight/weather.ini`). No KDE weather service is required.
- **Without a graphics card** it shows the mock-up's picture, standing still.

The astronomy was ported from Mpalitsa's `nightsky` with precession added; Mpalitsa was not touched.
`wallpaper/test/check_sky.py` holds it against astropy, which shares nothing with it, for nine dates
from 2001 to 2049 and six places from Tromsø to Ushuaia. Worst errors: stars 0.01°, Mercury, Venus and
Mars 0.03°, Jupiter 0.07°, Saturn 0.14° (the moon is 0.5° wide), and the moon's lit share 0.2 points in
a hundred.

It was tested in a KWin without a screen, with plasmashell, at 3840x2160 and 1.75x: the settings page, with
the mouse and the keyboard; every setting changed while it ran; covered, full screen, minimised, "show
desktop", locked and unlocked; the clock put forward and back; plasmashell stopped and started again
with the clock moved, as after sleep; and midnight. Two screens at 1.75x and 1x stop separately. The
picture alone was looked at in 1920x1080, 16:10, 3:2, 5:4, 21:9, 32:9 and portrait, and over Sydney.
Desktop icon labels, the panel and windows in front of it read well.

Measurements before the extra atmospheric effects, landscape lighting, meteors and the kept picture, against
Plasma's own picture wallpaper and a plain colour, side by side at 3840x2160 for four minutes
with nobody at the desktop:

| | Moonlight | Picture | Plain colour |
|---|---|---|---|
| plasmashell, in a quiet minute | 80 to 90 ms | 80 to 90 ms | 80 ms |
| KWin, in a quiet minute | 0 to 20 ms | 0 ms | 0 ms |
| memory of its own | 285 MB | 238 MB | 231 MB |
| graphics memory, no icons on the desktop | 218 to 284 MB | 151 MB | 119 MB |
| graphics memory, 140 icons on the desktop | 300 MB | 299 MB | |

In the third minute plasmashell did about two seconds of work of its own, under all three alike. The
graphics memory is a 64 MB sheet Qt keeps for small pictures: the wallpaper's need it, and so does the
first icon on the desktop. One drawing took the graphics card about 0.4 ms in the prototype; the
finished one was not timed.

A real lock of twenty minutes, in which the monitor slept and was gone for a moment, showed that the new wallpaper
did not catch up. That was replayed with two screens, one taken away and given back behind a stand-in for the lock, and mended.

**Laptop measurements, 2 January 2027.** On Kubuntu 26.10 running from a live USB, KWin reported
the integrated AMD Radeon Graphics (`radeonsi`, Renoir, ACO, DRM 3.64, kernel 7.3.0-9-generic).
With the desktop visible, we sampled `gpu_busy_percent` 60 times at half-second intervals per run.

| Wallpaper | Power | Average GPU use | Peak GPU use |
|---|---|---:|---:|
| Normal, animation paused automatically | Battery | 0.00% | 0% |
| Normal, live | AC | 0.80% | 23% |
| Play the Night | Battery | 69.83% | 99% |

Play the Night ran smoothly on battery with no visible stutter. In a separate check, `top` showed
`plasmashell` at 0.3–0.7% CPU with the desktop visible and up to about 25% during Play the Night.

The GPU readings cover the whole GPU and the CPU readings cover all of Plasma Shell. We did
not measure a static wallpaper on this laptop, so we cannot isolate Moonlight's share. Brief
bursts can fall between samples.

Still untested are a real sleep, the mended wallpaper in a real lock, graphics cards other than
the NVIDIA RTX 3080 and AMD Renoir, X11, and turning a screen while it runs.

Known limits: windows that cover the desktop between them without being maximised do not stop it. In
the overview a covered desktop shows the sky from when it was covered.

**The Global Theme** is one entry in System Settings that chooses all the rest; `build.py` writes it. It
brings the colours, both styles, the window frames, the icons and the fonts. The Moonlight icon
theme gives the default application launcher a silver crescent with a point of amber and Peek at Desktop a moonlit
horizon on the panel (`user-desktop-symbolic`) and in its menu (`desktop-symbolic`).
The bell, volume, Bluetooth, wired network, Wi-Fi and battery symbols share one stroke width.
Their lines follow the text colour, with separate colours for warnings and critical levels.
Other uses of those icon names share the artwork.

**Icons.** Folders are indigo with a moonlit rim and a strip of lamplight inside. The special
folders have a pale line drawing on the flap. Documents are folded sheets with a mark for the
file type. At 24 pixels and below the lines thicken and fine details drop out. From 25 to 48
pixels the marks are still a little larger than in the full-size drawings. The remaining icons
come from Breeze Dark. The names follow KDE's icon requests. For an ordinary directory like
Recipes or Projects the drawing can be chosen in Dolphin's Properties as `folder-recipes` or
`folder-projects`. The theme doesn't choose a drawing by the directory's name.

To change just the icons on an existing desktop, select Moonlight under Colours & Themes →
Icons. A launcher with a custom icon keeps it until reset to the default.

**Cursors.** `cursors.py` builds the Moonlight cursor theme (`moonlight_cursors`) in lamplight amber,
lit from the upper right in a `DEEP` indigo casing so it stays legible over dark surfaces, solid amber
selections and light web pages. It writes both Plasma 6 scalable SVGs (`cursors_scalable/`) and
multi-size Xcursor binaries (`cursors/`, 24 to 72 nominal) for XWayland, GTK and legacy applications,
covering all 47 canonical Breeze cursors and their aliases, with a 24-frame orbiting lunar ring for
`wait` and `progress`. It inherits `breeze_cursors` as a fallback and is selected by the Global Theme
automatically (`kcminputrc`/`Mouse`/`cursorTheme`). The splash is ours too.

Plasma treats the live wallpaper and the order of the window buttons as layout. Applying the layout is a
separate choice there, and it replaces the panels and widgets with a new floating panel. Without it,
the wallpaper is chosen by hand. Plasma does not remember the settings it replaces, but the same page
can first save them as a theme.

It was tested in a KWin without a screen: on a Breeze desktop in use, without the layout and then with
it; on a new desktop; and without the two C++ parts, where Breeze's stay. It is listed in System Settings,
but was applied with `plasma-apply-lookandfeel`, not by clicking there. `try.sh` uses it. It showed two
faults in the window frames, now mended: in windows already open, the buttons went missing when the
frames were switched on, and were misplaced when their order was changed.

The theme has no settings program of its own.

**The splash screen** is the moon alone on black, four and a half times the size of the wallpaper's. It begins in
a total eclipse, and the shadow leaves it while Plasma loads. Then it flies to its place in the wallpaper, wanes to
tonight's phase on the way, and the black lifts: far from the moon first, and around it only when it has landed, or
there would be two moons.

The splash cannot do that flight. On four logins it was up for 1.3 to 1.5 seconds; the desktop closes it when
it is ready, and it is gone in the same millisecond. But KWin keeps the last picture of a closed window for its
effects, so an effect of ours, `moonlight_login`, flies the moon in that picture. KWin finds it in the home
folder and has it on from the next login; KDE's own Login effect can stay on. The splash tells the effect two things
in its top left corner, in colours too dark to see: that it is ours, and how the moon leans. Any other splash
fades in half a second, as with KDE's effect. The lean depends on the wallpaper's place and direction; the wallpaper keeps it in
`~/.cache/moonlight/moon.ini` for the next login.

The shadow waits with the first sliver of light until only the desktop is left to load, and then needs a second. If
the desktop is quicker, the rest of the shadow goes during the flight. With animations switched off in Plasma, and
without a graphics card, a full moon stands still. With another wallpaper the moon flies to the same place and fades.

It was filmed in a KWin without a screen, with the splash's stages sent by hand: at 3840x2160 with a scale of 1.75, on two
screens looking another way, at 2560x1080, on a portrait screen, with a desktop that was too quick, without a graphics card, and with Breeze's
splash. When the stages come was measured on a whole login there. Real logins were tried on one screen, 3840x2160 in HDR. Not
tried: X11, and screens of different sizes together.

**HDR hides the splash, unless the login screen is in HDR too.** SDDM's login screen has display settings of its own. If
it is not in HDR and the desktop is, the monitor changes over just as the splash starts, and the one we tried stayed
black for about four seconds, longer than the whole eclipse. This goes for any splash. System Settings, Login
Screen (SDDM), Apply Plasma Settings gives the login screen the desktop's settings, and then the eclipse was seen from
the start. The effect could have waited for the monitor instead, but that makes every login longer.

**The licence** is GPL-2.0-or-later, for the code and for the pictures the code paints: the text is in `LICENSE`,
and `build.py` puts a copy in every folder it makes.
Like much of KDE, whoever passes on a changed version passes on its source too. Not under it is what came from others:
NASA's pictures (the moon, the Milky Way) are generally not under
copyright in the United States; NASA asks to be named and not to seem to endorse. The credits are in
`wallpaper/package/contents/credits.txt`, and `build.py` writes shorter ones for the splash and the still wallpaper. NASA's newer star map of 2020 is not used, because
its Milky Way is ESA's Gaia data, which is for non-commercial use (CC BY-NC 3.0 IGO).

**Lock screen.** Moonlight: Lock Screen is an optional still background. The same renderer paints
Athens with a darker centre for Plasma's clock and unlock controls. Selecting a Global Theme
leaves the lock screen choice alone.

**Local eclipses.** In everyday use the shadow appears only while the real Moon is above the
selected place's horizon. As the disc rises or sets, the shadow moves between first contact
and its true position over one lunar diameter. The light on the land and the Milky Way
follow the visible shadow. Shows keep the entire eclipse and give the local rise and set times.

## 7. Not decided

- **The horizon** may be too purple. It could go bluer and colder.
- **The name.** Moonlight is also a well-known game-streaming program. We know, and like the name
  anyway. Search the KDE Store for it before a release.

## 8. Files

```
README.md             what it is, and how to install it
BUILD-KUBUNTU.md      building and testing it on Kubuntu 26.04, step by step
LICENSE               GPL-2.0-or-later
palette.py            every colour, and the contrast sum
paper.py              the paper, as a tile; needs numpy and Pillow
icons.py              the folders, documents and panel icons in three size ranges
cursors.py            the amber cursor theme: Plasma 6 scalable SVGs and Xcursor binaries; needs librsvg2-bin
plasma_style.py       the Plasma style, as SVGs; build.py runs it
build.py              writes the theme into dist/share; --install copies it to ~/.local/share
dependencies.sh       Debian package lists for installs, development and CI
install-home.sh       installs the ready-made home archive and removes per-user files
package.sh            makes and verifies both portable archives
install.sh            builds and installs all of it; --home does without root, --uninstall undoes it
previews/             what System Settings shows of the Global Theme: a real desktop
test.sh               builds it and runs every test below, each QML one in a KWin without a screen
try.sh                the theme on a whole Plasma desktop, in a window, with its own settings
decoration/           the window frames, in C++; needs libkdecorations3-dev
  generate.py         writes palette.h and paper.png for them
style/                the application style, in C++; needs libkf6style-dev, libkf6windowsystem-dev,
                      libkf6colorscheme-dev and libkf6config-dev
  look.cpp            its colours, and the shapes everything is drawn with
  draw.cpp            every control
  style.cpp           sizes, places and behaviour
  quickpaper.cpp      paper for QML windows, a plugin of its own; needs qt6-declarative-dev
  grounds.py          what text ends up on, for build.py to check
  test/gallery.cpp    every control in every state, and how long a frame takes (-DGALLERY=ON)
  test/motion.cpp     lighting and motion checks (-DGALLERY=ON)
shared/light.h        colour mixing for the decoration and application style
shared/transition.h   reversible transitions at Plasma's animation speed
shared/shadow.h       the shadow of windows and menus
wallpaper/            the live wallpaper
  package/            what Plasma loads: main.qml (when to draw), Sky.qml (the picture),
                      CatchUp.qml (turning to the present), seen.mjs (what each screen showed last), Show.qml (playing), Dissolve.qml, sky.mjs (the astronomy),
                      meteors.mjs (shooting stars), city.mjs (the city's hours), config.qml (the settings page)
  city.py             the lights of the city, for paint.py: streets, windows, cars
  sky.frag            the shader of the picture; `build.py --shader` compiles all three, and needs qt6-shader-baker
  clouds.frag         the shader of the clouds, which sky.frag lays over the stars
  paint.py            paints the land and its relief, the city, the clouds and the moon; build.py runs it
  make_data.py        made data/stars.png and data/figures.png from the Yale catalogue, once
  make_milky.py       made data/milky.png from NASA's star map, once; needs scipy
  data/               those three and the compiled shaders, committed
  test/tst_wallpaper.qml  candle timing, screen crops and optional layers in the built wallpaper
  test/tst_weather.qml    reading reports, keeping them, and what lies on the ground
  test/tst_show.qml       playing, its shooting stars, and the dissolve; needs the graphics card
  test/check_shows.mjs    eclipses and showers found for the menu, run with node
  test/tst_catchup.qml    the sky turning to the present, and stopping on the way
  test/check_meteors.mjs  shower directions and paths across different screens, run with node
  test/check_city.mjs     the city's hours run smoothly round the clock, run with node
  test/check_sky.py   the astronomy against astropy; needs node and python3-astropy
splash/               the splash screen, part of the Global Theme
  Splash.qml          the eclipse, and when it goes on
  moon.frag           its shader; `build.py --shader` compiles it
  effect/             the KWin effect that flies the moon to the wallpaper: main.js, and fly.glsl, which
                      build.py makes into two shaders
  make_moon.py        made data/moon.jpg from NASA's map, once
  data/               that and the compiled shader, committed
mockup/
  desktop-at-*.png    the spec, as pictures
  build_mockup.py     draws them, as two web pages
  wallpaper.py        paints the wallpaper; needs numpy and Pillow
  stars.inc           the stars it paints, copied from Mpalitsa
  moon-map.jpg        NASA's map of the moon
```

`./install.sh` is the way to install it. Only three files need root: the window frames, the application
style, and the paper for QML windows, which the style loads. All the rest goes in `~/.local/share`. On Debian and Ubuntu it offers to install the packages it
is missing. Sandbox tests used a stand-in for sudo to check installation, updates, removal,
`--home` and a fresh copy without the packages.

On the Kubuntu 26.10 live USB used for the laptop measurements, the first run of `./install.sh`
failed. It succeeded after `sudo apt update && sudo apt dist-upgrade`. On a fresh boot from
the same USB, `sudo apt update` alone was enough for the install to succeed. The full installer
now runs `sudo apt-get update` before installing missing packages and skips APT when all the
dependencies are present.

Neither it nor `build.py --install` ever switches anything on. That is done in System Settings, under
Global Theme, or with `plasma-apply-lookandfeel --apply moonlight`; `--resetLayout` adds the layout.
