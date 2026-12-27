// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
#include "look.h"

#include <QIcon>
#include <QPainter>
#include <QtMath>

namespace Moonlight
{

QColor over(QRgb colour, qreal alpha)
{
    QColor c(colour);
    c.setAlphaF(alpha);
    return c;
}

QColor mix(const QColor &a, const QColor &b, qreal t)
{
    return QColor::fromRgbF(a.redF() + (b.redF() - a.redF()) * t,
                            a.greenF() + (b.greenF() - a.greenF()) * t,
                            a.blueF() + (b.blueF() - a.blueF()) * t);
}

template<size_t N>
static QGradientStops stops(const Palette::Stop (&from)[N])
{
    QGradientStops out;
    for (const auto &s : from) {
        out << QGradientStop(s.at, QColor(s.colour));
    }
    return out;
}

Look::Look(const QPalette &p)
    : native(p.color(QPalette::Active, QPalette::Button).rgb() == Palette::BUTTON)
{
    using namespace Palette;
    if (native) {
        static const QGradientStops button = stops(BUTTON_EDGE), lampStops = stops(LAMP_EDGE), popup = stops(EDGE);
        window = QColor(DUSK), view = QColor(NIGHT), ink = QColor(INK), dim = QColor(INK_DIM), off = QColor(OFF);
        well = QColor(WELL), line = QColor(LINE), seam = QColor(SEAM), edge = QColor(EDGE[1].colour);
        face1 = QColor(BUTTON1), face2 = QColor(BUTTON2), checked = QColor(CHECKED);
        lamp = QColor(LAMP), lamp1 = QColor(LAMP1), lamp2 = QColor(LAMP2), onLamp = QColor(ON_LAMP), lit = QColor(LIT);
        held = QColor(HELD), thumb = QColor(THUMB), thumbLit = QColor(PHASE_DIM);
        buttonEdge = button, lampEdge = lampStops, popupEdge = popup;
        return;
    }
    const auto c = [&](QPalette::ColorRole role) { return p.color(QPalette::Active, role); };
    window = c(QPalette::Window), view = c(QPalette::Base), ink = c(QPalette::WindowText);
    dim = mix(ink, window, .25), off = mix(ink, window, .5);
    well = view, line = mix(window, ink, .2), seam = mix(window, ink, .15), edge = mix(window, ink, .4);
    const QColor button = c(QPalette::Button);
    face1 = mix(button, Qt::white, .04), face2 = mix(button, Qt::black, .04), checked = mix(button, ink, .15);
    lamp = c(QPalette::Accent), lamp1 = mix(lamp, Qt::white, .1), lamp2 = lamp;
    onLamp = lamp.lightnessF() > .6 ? QColor(Qt::black) : QColor(Qt::white);
    lit = c(QPalette::HighlightedText), held = ink, thumb = mix(window, ink, .35), thumbLit = mix(window, ink, .55);
    buttonEdge = {{0, edge}, {1, line}}, lampEdge = {{0, lamp1}, {1, mix(lamp, Qt::black, .1)}}, popupEdge = buttonEdge;
}

void layPaper(QPainter *painter, const QPainterPath &shape, Sheet sheet)
{
    static const QImage window(QStringLiteral(":/moonlight-style/paper.png"));
    static const QImage menu(QStringLiteral(":/moonlight-style/paper-menu.png"));
    if (sheet == Sheet::None) {
        return;
    }
    QBrush brush(sheet == Sheet::Menu ? menu : window);
    brush.setTransform(painter->deviceTransform().inverted());
    painter->fillPath(shape, brush);
}

qreal hairline(const QPainter *painter)
{
    const qreal scale = painter->device()->devicePixelRatio();
    return std::max(1., std::round(scale)) / scale;
}

QRectF snapped(const QPainter *painter, const QRectF &rect)
{
    const QTransform t = painter->deviceTransform();
    if (t.type() > QTransform::TxScale) {
        return rect;
    }
    const QRectF d = t.mapRect(rect);
    const QPointF from(std::round(d.left()), std::round(d.top())), to(std::round(d.right()), std::round(d.bottom()));
    return t.inverted().mapRect(QRectF(from, to));
}

QPainterPath rounded(const QRectF &rect, qreal radius)
{
    QPainterPath path;
    radius = std::min({radius, rect.width() / 2, rect.height() / 2});
    radius > 0 ? path.addRoundedRect(rect, radius, radius) : path.addRect(rect);
    return path;
}

QLinearGradient across(const QRectF &r, qreal degrees, const QGradientStops &stops)
{
    const qreal a = qDegreesToRadians(degrees);
    const QPointF away(std::sin(a), -std::cos(a));
    const qreal half = (std::abs(r.width() * away.x()) + std::abs(r.height() * away.y())) / 2;
    QLinearGradient out(r.center() - away * half, r.center() + away * half);
    out.setStops(stops);
    return out;
}

QLinearGradient down(const QRectF &r, const QColor &top, const QColor &bottom)
{
    QLinearGradient out(r.topLeft(), r.bottomLeft());
    out.setColorAt(0, top);
    out.setColorAt(1, bottom);
    return out;
}

void box(QPainter *p, const QRectF &rect, qreal radius, const QBrush &fill, const QBrush &edge, qreal lines)
{
    const QRectF r = snapped(p, rect);
    const QPainterPath shape = rounded(r, radius);
    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    if (fill.style() != Qt::NoBrush) {
        p->fillPath(shape, fill);
    }
    if (edge.style() != Qt::NoBrush) {
        const qreal l = hairline(p) * lines;
        p->fillPath(shape.subtracted(rounded(r.adjusted(l, l, -l, -l), radius - l)), edge);
    }
    p->restore();
}

void ruler(QPainter *p, const QRectF &rect, Side side, const QColor &colour)
{
    const QRectF r = snapped(p, rect);
    const qreal l = hairline(p);
    p->save();
    p->setRenderHint(QPainter::Antialiasing, false);
    switch (side) {
    case Side::Left:   p->fillRect(QRectF(r.left(), r.top(), l, r.height()), colour); break;
    case Side::Right:  p->fillRect(QRectF(r.right() - l, r.top(), l, r.height()), colour); break;
    case Side::Top:    p->fillRect(QRectF(r.left(), r.top(), r.width(), l), colour); break;
    case Side::Bottom: p->fillRect(QRectF(r.left(), r.bottom() - l, r.width(), l), colour); break;
    }
    p->restore();
}

static void stroke(QPainter *p, const QPointF &centre, const QColor &colour, const QList<QPolygonF> &lines, qreal width)
{
    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    p->setPen(QPen(colour, width, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
    p->setBrush(Qt::NoBrush);
    p->translate(centre);
    for (const auto &l : lines) {
        p->drawPolyline(l);
    }
    p->restore();
}

void chevron(QPainter *p, const QPointF &centre, Qt::ArrowType to, const QColor &colour, qreal s)
{
    const qreal h = s / 2;
    QPolygonF line;
    switch (to) {
    case Qt::UpArrow:   line = {{-s, h}, {0, -h}, {s, h}}; break;
    case Qt::LeftArrow: line = {{h, -s}, {-h, 0}, {h, s}}; break;
    case Qt::RightArrow: line = {{-h, -s}, {h, 0}, {-h, s}}; break;
    default:            line = {{-s, -h}, {0, h}, {s, -h}}; break;
    }
    stroke(p, centre, colour, {line}, 1.4);
}

void cross(QPainter *p, const QPointF &centre, const QColor &colour, qreal s)
{
    stroke(p, centre, colour, {{{-s, -s}, {s, s}}, {{s, -s}, {-s, s}}}, 1.4);
}

void lampBar(QPainter *p, const QRectF &bar, const Look &look)
{
    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    p->setPen(Qt::NoPen);
    for (const auto [reach, alpha] : {std::pair(4., .07), {2.6, .10}, {1.3, .16}}) {
        QColor c = look.lamp;
        c.setAlphaF(alpha);
        p->setBrush(c);
        const QRectF r = bar.adjusted(-reach, -reach, reach, reach);
        p->drawRoundedRect(r, std::min(r.width(), r.height()) / 2, std::min(r.width(), r.height()) / 2);
    }
    p->setBrush(look.lamp);
    p->drawRoundedRect(bar, 1.25, 1.25);
    p->restore();
}

QPixmap pixmapFor(const QIcon &icon, QSize size, qreal scale, int mode, bool on, const QColor &colour)
{
    QPixmap pixmap = icon.pixmap(size, scale, QIcon::Mode(mode), on ? QIcon::On : QIcon::Off);
    if (!colour.isValid() || pixmap.isNull()) {
        return pixmap;
    }
    QImage image = pixmap.toImage().convertToFormat(QImage::Format_ARGB32);
    int first = -1;
    QRgb seen = 0;
    for (int y = 0; y < image.height(); ++y) {
        const auto *line = reinterpret_cast<const QRgb *>(image.constScanLine(y));
        for (int x = 0; x < image.width(); ++x) {
            if (qAlpha(line[x]) < 160) {
                continue;
            }
            if (first < 0) {
                first = 1, seen = line[x];
            } else if (std::abs(qRed(line[x]) - qRed(seen)) + std::abs(qGreen(line[x]) - qGreen(seen)) + std::abs(qBlue(line[x]) - qBlue(seen)) > 36) {
                return pixmap;
            }
        }
    }
    QPainter p(&pixmap);
    p.setCompositionMode(QPainter::CompositionMode_SourceIn);
    p.fillRect(QRectF(QPointF(), pixmap.deviceIndependentSize()), colour);
    return pixmap;
}

}
