// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

#include "../shared/transition.h"
#include <KDecoration3/DecorationButton>

namespace Moonlight
{

/** The moon's phases: a crescent minimises, a half moon maximises (and is full while the
 *  window is), a lit lamp closes. The rest are plain strokes in the same light. */
class Button : public KDecoration3::DecorationButton
{
    Q_OBJECT

public:
    static constexpr qreal Width = 30;
    static constexpr qreal Disc = 26; ///< what lights up under the pointer

    Button(KDecoration3::DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent);

    /** Space that is clickable, but that the picture keeps out of. */
    void setMargins(const QMarginsF &margins) { m_margins = margins; }

    void paint(QPainter *painter, const QRectF &repaintArea) override;

private:
    void paintLamp(QPainter *painter, qreal activity) const;
    void paintGlyph(QPainter *painter, const QColor &colour) const;

    Transition m_hover, m_press;
    QMarginsF m_margins;
};

}
