// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// The moment each screen showed last. Plasma throws the wallpaper away with its screen, and a
// monitor that goes to sleep may count as gone; this stays for as long as plasmashell runs.
const moments = {}
export function keep(screen, moment) { if (screen) moments[screen] = moment }
export function last(screen) { return moments[screen] || 0 }
