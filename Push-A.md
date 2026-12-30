# Moonlight — pushing the visual design towards 10/10

The [original desktop-at-work mockup](mockup/desktop-at-work.png) comes closer to a 10/10 than the [implemented desktop preview](previews/fullscreenpreview.jpg). The clearest difference is in Dolphin. In the mockup, a thin line of warm light peeks out of each indigo folder. In the preview, six bright amber folders compete with the selection for attention.

**Start with the icons.** Then judge the result with the wallpaper completely covered. With a maximised file manager, a settings dialog and a context menu open, the desktop should still be unmistakably Moonlight.

The following changes are design experiments. The [project specification](specs.md) remains the reference for the current design.

## 1. Give Moonlight its own icons

Draw the folders from the mockup, including the shape of the flap, the moonlit upper edge and the warm strip inside. Give special folders pale line symbols of consistent weight. Check that the symbols and the strip of light remain distinct at small sizes.

Use muted colours for document icons, with a restrained accent to distinguish file types. Give the application launcher the crescent from the mockup. Start with the 30–50 most frequently encountered icons and inherit the remainder from Breeze.

Open a folder full of folders and select one. The eye should go straight to the selection.

## 2. Give the interface more room

The mockup feels spacious. Dolphin in the desktop preview feels slightly cramped, especially in the Places sidebar. Try these adjustments against the current layout, keeping the font size and display scale fixed.

| Element | Experiment |
|---|---|
| Sidebar rows | Add 4–6 px to the row height |
| Toolbar | Add 4 px to the height |
| Sidebar margins | Add 6–8 px of horizontal padding |
| Icon grid | Increase the gap between neighbouring items slightly |
| Panel | Increase the height slightly and leave more space around icons |
| Menus | Increase vertical padding between entries |

Check a narrow Dolphin window with long Greek labels and a dense list of files. Keep the extra space where it improves scanning without hiding useful information.

## 3. Refine the paper texture

The paper gives Moonlight much of its character. Across large surfaces in the widget gallery, the relief sometimes looks like embossed leather. Try reducing its strength in [paper.py](paper.py).

| Surface | Current | Experiment |
|---|---:|---:|
| General paper (`SOFT`) | 0.50 | 0.40 |
| Menu paper (`MENU`) | 0.25 | 0.22 |

Try slightly finer fibres as a separate experiment. Compare a broad settings dialog, a narrow toolbar and a menu at both 1× and 1.75×. The texture should reward a closer look and recede while reading.

## 4. Refine the lighting

Keep the moon in the upper right as the single source of cool light.

- Concentrate the active window’s highlight near its upper-right corner and let it fade along both edges.
- Soften the highlights on inactive windows and cool their surfaces slightly.
- Reverse the edge lighting on pressed buttons to suggest a physical depression.
- Try a fine amber reflection inside focused fields.
- For overlapping windows, pair a tight contact shadow with a broader, softer ambient shadow.

Judge the result with two windows overlapping. It should be easy to tell which one is active even when the title buttons are out of view.

## 5. Introduce restrained microanimations

The wallpaper feels alive while the controls are comparatively still. Start with the close button. Let it warm up like a tiny incandescent lamp when the pointer enters.

| Interaction | Starting duration |
|---|---:|
| Button hover | 100 ms |
| Button press | 50 ms |
| Checkbox transition | 120 ms |
| Tab indicator movement | 160 ms |
| Window activation lighting | 180 ms |
| Close-button illumination | 140 ms |

Respect Plasma’s animation settings, including disabled animations. Try moving rapidly across several controls. The highlights should keep up with the pointer.

## 6. Polish the panel

Bring back the mockup’s crescent launcher, slightly rounder corners and generous spacing around the icons. Use a consistent stroke weight for monochrome tray symbols. Give the time more visual weight than the date and keep the active application’s amber light small and local.

Compare the panel with three applications open and then with ten. Preserve the full-width layout and the familiar position of the clock and tray.

## 7. Give the landscape a final artistic pass

The wallpaper is already the strongest part of the project. Keep its painterly character and try subtle refinements individually.

- Increase atmospheric separation between successive mountain ridges.
- Reduce purple saturation near the horizon slightly.
- Vary the density of city lights to suggest neighbourhoods and streets.
- Let a little warm light spill from the chapel windows.
- Refine the silhouettes of the nearest cypress trees.

Compare each change at full desktop size, both at rest and behind open windows. Keep the quiet parts of the sky quiet.

## What to preserve

Moonlight’s restraint gives the amber accent its meaning. Avoid broad areas of blur or glass, glowing borders everywhere, decorative moons and stars on ordinary controls, excessive rounding, additional accent colours and motion that serves no purpose.

## Suggested allocation of design effort

| Improvement | Share |
|---|---:|
| Custom icons | 40% |
| Spacing and typography | 20% |
| Lighting and material refinement | 15% |
| Microanimations | 10% |
| Panel refinement | 10% |
| Wallpaper finishing touches | 5% |
