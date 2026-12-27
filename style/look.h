// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// The colours and the few shapes everything else is drawn with.

#include "palette.h"

#include <QGradient>
#include <QPainterPath>
#include <QPalette>

class QPainter;
class QIcon;

namespace Moonlight
{

QColor over(QRgb colour, qreal alpha);
QColor mix(const QColor &a, const QColor &b, qreal t);

/** Moonlight's own colours where the palette is Moonlight's. An application can have another
 *  palette, or a preview of one: there everything is made from that palette, and has no paper. */
struct Look {
    explicit Look(const QPalette &palette);

    bool native;
    QColor window, view, ink, dim, off;
    QColor well, line, seam, edge; ///< edge: a line that is nearer to the light
    QColor face1, face2, checked;
    QColor lamp, lamp1, lamp2, onLamp, lit, held, thumb, thumbLit;
    QGradientStops buttonEdge, lampEdge, popupEdge;
};

enum class Sheet { None, Window, Menu };

/** One tile pixel to one screen pixel. The sheet starts at the corner of what is painted on:
 *  for all widgets of a window that is the window, so it is the same sheet. */
void layPaper(QPainter *painter, const QPainterPath &shape, Sheet sheet);

qreal hairline(const QPainter *painter); ///< a logical pixel, in whole screen pixels
QRectF snapped(const QPainter *painter, const QRectF &rect);
QPainterPath rounded(const QRectF &rect, qreal radius);
/** A gradient across the rect, at an angle as CSS counts it. */
QLinearGradient across(const QRectF &rect, qreal degrees, const QGradientStops &stops);
QLinearGradient down(const QRectF &rect, const QColor &top, const QColor &bottom);

/** A rounded box and its edge, on whole screen pixels. */
void box(QPainter *painter, const QRectF &rect, qreal radius, const QBrush &fill, const QBrush &edge, qreal lines = 1);
enum class Side { Left, Top, Right, Bottom };
/** A line along the inside of one side of rect. */
void ruler(QPainter *painter, const QRectF &rect, Side side, const QColor &colour);
void chevron(QPainter *painter, const QPointF &centre, Qt::ArrowType to, const QColor &colour, qreal size = 4);
void cross(QPainter *painter, const QPointF &centre, const QColor &colour, qreal size = 3.2);
/** The lamp under what is in front, as on the panel. */
void lampBar(QPainter *painter, const QRectF &bar, const Look &look);

/** An icon in one colour, if it was in one colour. Folders and photographs stay as they are. */
QPixmap pixmapFor(const QIcon &icon, QSize size, qreal scale, int mode, bool on, const QColor &colour = {});

}
