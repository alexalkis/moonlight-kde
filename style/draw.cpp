// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
#include "style.h"
#include "../shared/transition.h"

#include <QAbstractButton>
#include <QTreeView>
#include <QHeaderView>
#include <QAbstractItemView>
#include <QApplication>
#include <QComboBox>
#include <QDateTime>
#include <QDockWidget>
#include <QLineEdit>
#include <QMainWindow>
#include <QMenuBar>
#include <QPainter>
#include <QStyleOption>
#include <QTabBar>
#include <QToolBar>
#include <cmath>

namespace Moonlight
{

static constexpr qreal ButtonRadius = 7, RowRadius = 6, PopupRadius = 10, FrameRadius = 4;

static QColor alpha(QColor c, qreal a)
{
    c.setAlphaF(a);
    return c;
}

static bool usable(const QStyleOption *o)
{
    return o->state & QStyle::State_Enabled;
}

static bool under(const QStyleOption *o)
{
    return usable(o) && o->state & QStyle::State_MouseOver;
}

/** Shown to somebody who is using the keyboard, not to who has just clicked. */
static bool keyed(const QStyleOption *o)
{
    return usable(o) && o->state & QStyle::State_HasFocus && o->state & QStyle::State_KeyboardFocusChange;
}

static Sheet sheetFor(const Look &look, const QColor &colour)
{
    const QRgb c = colour.rgb();
    return look.native && (c == Palette::DUSK || c == Palette::RAISED || c == Palette::RAISED2) ? Sheet::Window : Sheet::None;
}

static QPainterPath path(const QRectF &r)
{
    QPainterPath out;
    out.addRect(r);
    return out;
}

// ---- Surfaces -----------------------------------------------------------------------

/** How far down the bars at the top of a window reach. */
static int footOfBars(const QMainWindow *w)
{
    int foot = 0;
    if (const auto *menu = w->menuWidget(); menu && menu->isVisible()) {
        foot = menu->geometry().bottom() + 1;
    }
    for (const auto *bar : w->findChildren<QToolBar *>(Qt::FindDirectChildrenOnly)) {
        if (bar->isVisible() && !bar->isFloating() && w->toolBarArea(bar) == Qt::TopToolBarArea) {
            foot = std::max(foot, bar->geometry().bottom() + 1);
        }
    }
    return foot;
}

// A delegate can paint hundreds of items through one widget. Only real controls
// get transitions, and only after their first paint. Qt stops ticking at rest.
struct Style::Motion {
    Transition primary, press, check; // primary is hover, the tab position or window activity
    int tab = -1;
};

Style::Motion &Style::motion(const QWidget *w) const
{
    auto &entry = m_motion[w];
    if (!entry) {
        entry = std::make_shared<Motion>();
        // Using a member as context disconnects this on unpolish as well.
        connect(w, &QObject::destroyed, &entry->primary, [this, w] { m_motion.remove(w); });
        for (auto *step : {&entry->primary, &entry->press, &entry->check}) {
            connect(step, &Transition::valueChanged, w, [widget = const_cast<QWidget *>(w)] {
                // Activity only changes the bars. Leave the document alone.
                if (auto *main = qobject_cast<QMainWindow *>(widget)) {
                    main->update(0, 0, main->width(), footOfBars(main));
                } else {
                    widget->update();
                }
            });
        }
    }
    return *entry;
}

Style::ButtonLight Style::buttonLight(const QStyleOption *o, const QWidget *w) const
{
    const bool hover = under(o), pressed = usable(o) && o->state & State_Sunken;
    if (!w || (!qobject_cast<const QAbstractButton *>(w) && !qobject_cast<const QComboBox *>(w))) {
        return {qreal(hover), qreal(pressed)};
    }
    Motion &m = motion(w);
    const bool animate = usable(o) && w->isVisible();
    return {m.primary.to(hover, animate ? 100 : 0), m.press.to(pressed, animate ? 50 : 0)};
}

/** Paper, on a window or on a part of it that has to be opaque. */
bool Style::drawWindow(QPainter *p, const QWidget *w) const
{
    if (!w || !(w->isWindow() || w->autoFillBackground())) {
        return false;
    }
    const QColor colour = w->palette().color(w->backgroundRole());
    const Look look(w->palette());
    const Sheet sheet = sheetFor(look, colour);
    if (sheet == Sheet::None && !w->isWindow()) {
        return true; // Qt has filled it already
    }
    p->fillRect(w->rect(), colour);
    if (w->isWindow()) {
        const auto *main = qobject_cast<const QMainWindow *>(w);
        const int foot = main ? footOfBars(main) : 0;
        if (foot > 0) {
            // The toolbar goes on from the foot of the title bar.
            if (look.native) {
                const qreal active = motion(w).primary.to(w->isActiveWindow(), 180);
                p->fillRect(QRect(0, 0, w->width(), foot), mix(QColor(Palette::INACTIVE), QColor(Palette::RAISED2), active));
            }
        } else if (!w->isFullScreen()) {
            layPaper(p, path(w->rect()), sheet);
            ruler(p, w->rect(), Side::Top, look.seam);
            return true;
        }
    }
    layPaper(p, path(w->rect()), sheet);
    return true;
}

void Style::drawPopup(QPainter *p, const QRectF &rect, const QPalette &palette, bool tip) const
{
    const Look look(palette);
    const QColor colour = tip ? (look.native ? QColor(Palette::RAISED) : palette.color(QPalette::ToolTipBase)) : look.window;
    const QRectF r = snapped(p, rect);
    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    const QPainterPath shape = rounded(r, PopupRadius);
    p->fillPath(shape, colour);
    layPaper(p, shape, look.native ? Sheet::Menu : Sheet::None);
    p->restore();
    box(p, r, PopupRadius, Qt::NoBrush, across(r, 222, look.popupEdge));
}

/** The frame round a list, an editor or a scroll area. Where it runs along the side of its
 *  window there is no line: the window has one. */
void Style::drawFrame(const QStyleOption *o, QPainter *p, const QWidget *w) const
{
    if (inDropDown(w)) {
        return;
    }
    const Look look(o->palette);
    const auto *area = qobject_cast<const QAbstractScrollArea *>(w);
    const bool filled = area && area->viewport()->autoFillBackground();
    if (area && !w->isWindow()) {
        const QRect at(w->mapTo(w->window(), QPoint()), w->size()), all = w->window()->rect();
        const bool left = at.left() <= all.left(), right = at.right() >= all.right(), foot = at.bottom() >= all.bottom();
        if (left || right || foot) {
            if (filled) {
                p->fillRect(o->rect, area->viewport()->palette().brush(area->viewport()->backgroundRole()));
            }
            const bool inDialog = !qobject_cast<const QMainWindow *>(w->window());
            if (!left && !(right && inDialog)) {
                ruler(p, o->rect, Side::Left, look.seam);
            }
            if (!right) {
                ruler(p, o->rect, Side::Right, look.seam);
            }
            if (at.top() > all.top()) {
                ruler(p, o->rect, Side::Top, look.seam);
            }
            if (!foot) {
                ruler(p, o->rect, Side::Bottom, look.seam);
            }
            return;
        }
    }
    const bool focus = area && filled && keyed(o);
    box(p, o->rect, FrameRadius, filled ? area->viewport()->palette().brush(area->viewport()->backgroundRole()) : QBrush(Qt::NoBrush),
        focus ? alpha(look.lamp, .7) : look.line);
}

void Style::drawField(const QStyleOption *o, QPainter *p, const QWidget *w) const
{
    const Look look(o->palette);
    const bool on = usable(o) || (w && w->isEnabled()); // Dolphin's location bar gives no state at all
    const QColor base = o->palette.color(QPalette::Base);
    // KDE colours a field to say that what is in it is wrong, or right.
    const bool plain = look.native && (base.rgb() == Palette::NIGHT || base.rgb() == Palette::NIGHT2);
    const QColor fill = !on ? (look.native ? alpha(look.well, .35) : alpha(base, .5)) : plain ? look.well : base;
    const bool focus = on && o->state & State_HasFocus;
    const QRectF r = snapped(p, o->rect);
    box(p, r, ButtonRadius, fill, Qt::NoBrush);
    if (on && look.native) {
        QLinearGradient sunk(r.topLeft(), r.topLeft() + QPointF(0, 4));
        sunk.setColorAt(0, over(Palette::SHADE, .5));
        sunk.setColorAt(1, over(Palette::SHADE, 0));
        box(p, r, ButtonRadius, sunk, Qt::NoBrush);
    }
    if (focus && look.native) {
        const qreal line = hairline(p);
        const auto reflection = across(r, 42, {{0, alpha(look.lamp, .32)}, {.65, alpha(look.lamp, .04)}, {1, alpha(look.lamp, 0)}});
        box(p, r.adjusted(line, line, -line, -line), ButtonRadius - line, Qt::NoBrush, reflection);
    }
    box(p, r, ButtonRadius, Qt::NoBrush, !on ? look.seam : focus ? look.lamp : o->state & State_MouseOver ? look.edge : look.line);
}

// ---- What you press -----------------------------------------------------------------

// A raised rim catches the light at the top right. A depression catches it
// on the opposite lip. Cross-fade those two edges without rotating the light.
static QLinearGradient rim(const QRectF &r, QGradientStops stops, qreal press)
{
    if (press > 0) {
        const auto raised = stops;
        for (int i = 0; i < stops.size(); ++i) {
            stops[i].second = mix(raised[i].second, raised[stops.size() - 1 - i].second, press);
        }
    }
    return across(r, 200, stops);
}

void Style::drawButton(const QStyleOptionButton *o, QPainter *p, const QWidget *w) const
{
    const Look look(o->palette);
    const bool on = usable(o), checked = o->state & State_On;
    const bool lamp = on && o->features & QStyleOptionButton::DefaultButton;
    const auto [hover, press] = buttonLight(o, w);
    const QRectF r = snapped(p, o->rect);

    if (o->features & QStyleOptionButton::Flat) {
        if (press || hover || checked) {
            const qreal tint = checked ? .28 : .16 * hover * (1 - press) + .28 * press;
            const auto edge = across(r, 20, {{0, alpha(look.edge, press)}, {1, alpha(look.well, press)}});
            box(p, r, ButtonRadius, alpha(look.held, tint), press ? QBrush(edge) : Qt::NoBrush);
        }
    } else if (!on) {
        box(p, r, ButtonRadius, checked ? alpha(look.checked, .5) : alpha(look.window, .6), look.seam);
    } else if (lamp) {
        const QColor low = mix(look.lamp2, Qt::black, .12);
        const auto face = [&](const QColor &c) { return mix(mix(c, Qt::white, .14 * hover), low, press); };
        box(p, r, ButtonRadius, down(r, face(look.lamp1), face(look.lamp2)), rim(r, look.lampEdge, press));
    } else {
        const QColor low = mix(look.face2, look.well, .45);
        const auto face = [&](const QColor &c) {
            return mix(checked ? mix(look.checked, look.ink, .07 * hover) : mix(c, look.held, .18 * hover), low, press);
        };
        box(p, r, ButtonRadius, down(r, face(look.face1), face(look.face2)), rim(r, look.buttonEdge, press));
    }
    if (keyed(o)) {
        lamp ? box(p, r.adjusted(3, 3, -3, -3), ButtonRadius - 3, Qt::NoBrush, alpha(look.onLamp, .8))
             : box(p, r, ButtonRadius, Qt::NoBrush, look.lamp);
    }
}

void Style::drawButtonLabel(const QStyleOptionButton *o, QPainter *p, const QWidget *w) const
{
    const Look look(o->palette);
    const bool on = usable(o), flat = o->features & QStyleOptionButton::Flat;
    const bool lamp = on && !flat && o->features & QStyleOptionButton::DefaultButton;
    const QColor ink = !on ? look.off : lamp ? look.onLamp : o->state & State_On ? look.lit : o->palette.color(QPalette::ButtonText);
    QRect r = o->rect;
    if (o->features & QStyleOptionButton::HasMenu) {
        const QRect at = visualRect(o->direction, r, QRect(r.right() - 15, r.top(), 14, r.height()));
        chevron(p, QRectF(at).center(), Qt::DownArrow, ink, 3.5);
        r = visualRect(o->direction, r, r.adjusted(0, 0, -14, 0));
    }
    p->save();
    QFont font = p->font();
    if (!flat) {
        font.setWeight(lamp ? QFont::DemiBold : QFont::Medium);
    }
    p->setFont(font);
    const int flags = Qt::AlignCenter | Qt::TextSingleLine | mnemonics(o, w);
    const QFontMetrics metrics(font);
    const int text = o->text.isEmpty() ? 0 : metrics.size(flags, o->text).width();
    const bool lines = o->text.contains(QLatin1Char('\n'));
    if (!o->icon.isNull()) {
        const int gap = text ? 7 : 0;
        const int width = o->iconSize.width() + gap + text;
        const QRect both(r.left() + (r.width() - width) / 2, r.top(), width, r.height());
        const QRect icon = visualRect(o->direction, both, QRect(both.left(), r.top() + (r.height() - o->iconSize.height()) / 2, o->iconSize.width(), o->iconSize.height()));
        const QPixmap pixmap = pixmapFor(o->icon, o->iconSize, p->device()->devicePixelRatio(), on ? QIcon::Normal : QIcon::Disabled,
                                         o->state & State_On, lamp || o->state & State_On ? ink : QColor());
        drawItemPixmap(p, icon, Qt::AlignCenter, pixmap);
        r = visualRect(o->direction, both, both.adjusted(o->iconSize.width() + gap, 0, 2, 0));
    }
    p->setPen(ink);
    p->drawText(r, lines ? flags & ~Qt::TextSingleLine : flags, o->text);
    p->restore();
}

void Style::drawToolPanel(const QStyleOption *o, QPainter *p, const QWidget *w) const
{
    const Look look(o->palette);
    const auto [hover, press] = buttonLight(o, w);
    const QRectF r = snapped(p, o->rect);
    if (o->state & State_On) {
        box(p, r, ButtonRadius, usable(o) ? mix(look.checked, look.ink, .08 * hover) : alpha(look.checked, .5), Qt::NoBrush);
    } else if (press || hover) {
        box(p, r, ButtonRadius, alpha(look.held, .18 * hover * (1 - press) + .30 * press), Qt::NoBrush);
    }
    if (press) {
        box(p, r, ButtonRadius, Qt::NoBrush, across(r, 20, {{0, alpha(look.edge, press)}, {1, alpha(look.well, press)}}));
    }
    if (keyed(o)) {
        box(p, r, ButtonRadius, Qt::NoBrush, look.lamp);
    }
}

/** A box to tick, or a round one. */
void Style::drawMark(const QStyleOption *o, QPainter *p, bool round, const QWidget *w) const
{
    const Look look(o->palette);
    const bool on = usable(o), ticked = o->state & State_On, half = o->state & State_NoChange;
    const qreal side = std::min({o->rect.width(), o->rect.height(), 18});
    const QRectF r = snapped(p, QRectF(o->rect.x() + (o->rect.width() - side) / 2, o->rect.y() + (o->rect.height() - side) / 2, side, side));
    const qreal radius = round ? side / 2 : 4;
    const bool lit = (ticked || half) && on;
    const auto [hover, press] = buttonLight(o, w);
    const bool control = qobject_cast<const QAbstractButton *>(w);
    const qreal amount = control ? motion(w).check.to(ticked || half, on && w->isVisible() ? 120 : 0) : qreal(ticked || half);
    if (amount < 1 || !on) {
        box(p, r, radius, on ? mix(look.well, look.checked, press) : alpha(look.well, .35),
            on ? mix(look.edge, look.thumbLit, hover) : look.seam);
    }
    if (amount && on) {
        const auto face = [&](const QColor &c) { return mix(mix(c, Qt::white, .16 * hover), mix(c, Qt::black, .15), press); };
        p->save();
        p->setOpacity(p->opacity() * amount);
        box(p, r, radius, down(r, face(look.lamp1), face(look.lamp2)), rim(r, look.lampEdge, press));
        p->restore();
    }
    if (amount) {
        const QColor ink = on ? look.onLamp : look.off;
        p->save();
        p->setRenderHint(QPainter::Antialiasing);
        p->translate(r.center());
        p->scale(amount * side / 18, amount * side / 18);
        if (round) {
            p->setPen(Qt::NoPen);
            p->setBrush(ink);
            p->drawEllipse(QPointF(), 3.6, 3.6);
        } else {
            p->setPen(QPen(ink, 2, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
            half ? p->drawLine(QPointF(-4, 0), QPointF(4, 0)) : p->drawPolyline(QPolygonF({{-4.2, .2}, {-1.3, 3.2}, {4.4, -3.4}}));
        }
        p->restore();
    }
    if (keyed(o)) {
        lit ? box(p, r.adjusted(1.5, 1.5, -1.5, -1.5), radius - 1.5, Qt::NoBrush, alpha(look.onLamp, .75)) : box(p, r, radius, Qt::NoBrush, look.lamp);
    }
}

// ---- What you choose ----------------------------------------------------------------

/** Whether an item of a tree has arrows, or room for them, before it. */
static bool branches(const QStyleOption *o, const QWidget *w)
{
    const auto *tree = qobject_cast<const QTreeView *>(w);
    if (!tree || !tree->header()) {
        return false;
    }
    const int column = tree->treePosition() < 0 ? tree->header()->logicalIndex(0) : tree->treePosition();
    const int left = tree->header()->sectionViewportPosition(column), right = left + tree->header()->sectionSize(column);
    return o->direction == Qt::RightToLeft ? o->rect.right() + 1 < right && o->rect.left() >= left : o->rect.left() > left && o->rect.right() < right;
}

static qreal tintOf(const QStyleOption *o)
{
    return Palette::TINT + (under(o) ? .05 : 0) - (o->state & QStyle::State_Active ? 0 : .02);
}

void Style::drawItem(const QStyleOptionViewItem *o, QPainter *p, const QWidget *w) const
{
    const Look look(o->palette);
    const bool chosen = o->state & State_Selected, hover = under(o);
    if (o->backgroundBrush.style() != Qt::NoBrush) {
        const QPointF origin = p->brushOrigin();
        p->setBrushOrigin(o->rect.topLeft());
        p->fillRect(o->rect, o->backgroundBrush);
        p->setBrushOrigin(origin);
    }
    if (!chosen && !hover) {
        return;
    }
    if (inDropDown(w)) {
        if (chosen) {
            box(p, o->rect, RowRadius, across(o->rect, 90, {{0, look.lamp1}, {1, look.lamp2}}), Qt::NoBrush);
        }
        return;
    }
    // A row of a table is several items, and one tint.
    QRectF r = o->rect;
    const QRectF clip = r;
    const auto position = o->viewItemPosition;
    const bool mirrored = o->direction == Qt::RightToLeft;
    bool begins = position != QStyleOptionViewItem::Middle && position != (mirrored ? QStyleOptionViewItem::Beginning : QStyleOptionViewItem::End);
    bool ends = position != QStyleOptionViewItem::Middle && position != (mirrored ? QStyleOptionViewItem::End : QStyleOptionViewItem::Beginning);
    if (position == QStyleOptionViewItem::OnlyOne || position == QStyleOptionViewItem::Invalid) {
        r.adjust(3, .5, -3, -.5);
    }
    if (chosen && branches(o, w)) { // the tint began under the arrow
        (mirrored ? ends : begins) = false;
        mirrored ? r.setRight(o->rect.right() + 1) : r.setLeft(o->rect.left());
    }
    if (!begins) {
        r.setLeft(r.left() - 2 * RowRadius);
    }
    if (!ends) {
        r.setRight(r.right() + 2 * RowRadius);
    }
    p->save();
    p->setClipRect(clip, Qt::IntersectClip);
    box(p, r, RowRadius, chosen ? alpha(look.lamp, tintOf(o)) : alpha(look.held, .12), Qt::NoBrush);
    p->restore();
}

void Style::drawMenuRow(const QStyleOptionMenuItem *m, QPainter *p, const QWidget *w) const
{
    const Look look(m->palette);
    const QRect r = m->rect;
    const auto at = [&](const QRect &rect) { return visualRect(m->direction, r, rect); };
    if (m->menuItemType == QStyleOptionMenuItem::Separator) {
        if (m->text.isEmpty()) {
            ruler(p, QRectF(r.left() + 8, r.top() + r.height() / 2, r.width() - 16, 2), Side::Top, look.line);
        } else {
            QFont font = m->font;
            font.setWeight(QFont::DemiBold);
            p->setFont(font);
            p->setPen(look.dim);
            p->drawText(at(r.adjusted(10, 4, -10, 0)), int(visualAlignment(m->direction, Qt::AlignLeft) | Qt::AlignVCenter | Qt::TextSingleLine), m->text);
        }
        return;
    }
    const bool on = usable(m), hot = on && m->state & State_Selected;
    if (hot) {
        const QGradientStops row = look.native ? QGradientStops{{0, QColor(Palette::ROW1)}, {1, QColor(Palette::ROW2)}}
                                               : QGradientStops{{0, look.lamp1}, {1, look.lamp2}};
        box(p, r, RowRadius, across(r, m->direction == Qt::RightToLeft ? 270 : 90, row), Qt::NoBrush);
    }
    const QColor ink = hot ? look.onLamp : on ? look.ink : look.off;
    int left = r.left() + 10;
    if (m->menuHasCheckableItems) {
        if (m->checkType != QStyleOptionMenuItem::NotCheckable) {
            const QRect box = at(QRect(left, r.top() + (r.height() - 18) / 2, 18, 18));
            if (hot) { // a lamp on a lamp would not be seen
                p->save();
                p->setRenderHint(QPainter::Antialiasing);
                p->setPen(QPen(alpha(ink, .55), 1.2));
                const QRectF ring = QRectF(box).adjusted(1, 1, -1, -1);
                m->checkType == QStyleOptionMenuItem::Exclusive ? p->drawEllipse(ring) : p->drawRoundedRect(ring, 4, 4);
                if (m->checked) {
                    p->translate(ring.center());
                    if (m->checkType == QStyleOptionMenuItem::Exclusive) {
                        p->setPen(Qt::NoPen);
                        p->setBrush(ink);
                        p->drawEllipse(QPointF(), 3.6, 3.6);
                    } else {
                        p->setPen(QPen(ink, 2, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
                        p->drawPolyline(QPolygonF({{-4.2, .2}, {-1.3, 3.2}, {4.4, -3.4}}));
                    }
                }
                p->restore();
            } else {
                QStyleOption mark(*m);
                mark.rect = box;
                mark.state = (on ? State_Enabled : State_None) | (m->checked ? State_On : State_Off);
                drawMark(&mark, p, m->checkType == QStyleOptionMenuItem::Exclusive);
            }
        }
        left += 18 + 9;
    }
    if (m->maxIconWidth) {
        if (!m->icon.isNull()) {
            const QRect icon = at(QRect(left, r.top() + (r.height() - 16) / 2, 16, 16));
            drawItemPixmap(p, icon, Qt::AlignCenter,
                           pixmapFor(m->icon, icon.size(), p->device()->devicePixelRatio(), on ? QIcon::Normal : QIcon::Disabled, m->checked, hot ? ink : QColor()));
        }
        left += 16 + 11;
    }
    const QRect text(left, r.top(), r.right() - 10 - left, r.height());
    const auto words = m->text.split(QLatin1Char('\t'));
    const auto align = [&](Qt::Alignment to) { return int(visualAlignment(m->direction, to) | Qt::AlignVCenter | Qt::TextSingleLine); };
    p->save();
    QFont font = m->font;
    if (hot && font.weight() < QFont::Medium) {
        font.setWeight(QFont::Medium);
    }
    p->setFont(font);
    p->setPen(ink);
    p->drawText(at(text), align(Qt::AlignLeft) | mnemonics(m, w), words.value(0));
    p->setFont(m->font);
    if (words.size() > 1) {
        p->setPen(hot ? mix(look.onLamp, look.lamp2, .15) : on ? look.dim : look.off);
        p->drawText(at(text), align(Qt::AlignRight), words.value(1));
    }
    if (m->menuItemType == QStyleOptionMenuItem::SubMenu) {
        const bool back = m->direction == Qt::RightToLeft;
        chevron(p, QRectF(at(QRect(r.right() - 18, r.top(), 10, r.height()))).center(), back ? Qt::LeftArrow : Qt::RightArrow, hot ? ink : on ? look.dim : look.off, 3.5);
    }
    p->restore();
}

/** As on the panel: what is in front is held a little nearer to the light, over its lamp. */
void Style::drawTab(const QStyleOption *option, QPainter *p, const QWidget *w) const
{
    const auto *t = qstyleoption_cast<const QStyleOptionTab *>(option);
    if (!t) {
        return;
    }
    const Look look(t->palette);
    const bool chosen = t->state & State_Selected;
    const QRectF r = QRectF(t->rect).adjusted(2, 3, -2, -3);
    if (chosen || under(t)) {
        box(p, r, ButtonRadius, alpha(look.held, chosen ? .22 : .12), Qt::NoBrush);
    }
    if (chosen && usable(t)) {
        const QPointF c = r.center();
        const qreal half = 9, thick = 2.5;
        QRectF bar;
        switch (t->shape) {
        case QTabBar::RoundedSouth: case QTabBar::TriangularSouth: bar = {c.x() - half, r.top() + 1.5, 2 * half, thick}; break;
        case QTabBar::RoundedWest: case QTabBar::TriangularWest: bar = {r.right() - 1.5 - thick, c.y() - half, thick, 2 * half}; break;
        case QTabBar::RoundedEast: case QTabBar::TriangularEast: bar = {r.left() + 1.5, c.y() - half, thick, 2 * half}; break;
        default: bar = {c.x() - half, r.bottom() - 1.5 - thick, 2 * half, thick}; break;
        }
        if (const auto *tabs = qobject_cast<const QTabBar *>(w)) {
            Motion &m = motion(w);
            const bool vertical = bar.height() > bar.width();
            const qreal target = vertical ? bar.center().y() : bar.center().x();
            // A resize or a scroll moves the whole tab, with its lamp.
            const bool changed = m.tab != tabs->currentIndex();
            m.tab = tabs->currentIndex();
            const bool layoutMoved = !changed && m.primary.target() != target;
            const qreal at = m.primary.to(target, layoutMoved ? 0 : 160);
            bar.translate(vertical ? 0 : at - target, vertical ? at - target : 0);
        }
        lampBar(p, bar, look);
    }
    if (keyed(t)) {
        box(p, r, ButtonRadius, Qt::NoBrush, look.lamp);
    }
}

// ---- How far, and how much ----------------------------------------------------------

void Style::drawProgress(const QStyleOption *option, QPainter *p, bool capacity) const
{
    const auto *b = qstyleoption_cast<const QStyleOptionProgressBar *>(option);
    if (!b) {
        return;
    }
    const Look look(b->palette);
    const QRectF r = b->rect;
    const bool flat = b->state & State_Horizontal || capacity;
    const QBrush light = !usable(b) ? QBrush(look.off) : capacity ? QBrush(look.native ? QColor(Palette::CAPACITY) : look.lamp)
        : flat ? QBrush(across(r, b->direction == Qt::RightToLeft ? 270 : 90, {{0, look.native ? QColor(Palette::EMBER) : look.lamp2}, {1, look.lamp}}))
               : QBrush(across(r, 0, {{0, look.native ? QColor(Palette::EMBER) : look.lamp2}, {1, look.lamp}}));
    const qreal length = flat ? r.width() : r.height(), thick = flat ? r.height() : r.width();
    QRectF part = r;
    if (b->minimum == b->maximum && !capacity) {
        // It goes to and fro, slowly at the ends.
        const qreal phase = (QDateTime::currentMSecsSinceEpoch() % 2400) / 2400.;
        const qreal at = (1 - std::cos(phase * 2 * M_PI)) / 2, size = length * .28;
        flat ? part.setRect(r.left() + at * (length - size), r.top(), size, thick) : part.setRect(r.left(), r.top() + at * (length - size), thick, size);
        if (b->styleObject && usable(b)) {
            m_busy << QPointer<QObject>(b->styleObject);
            if (!m_tick.isActive()) {
                m_tick.start(33, const_cast<Style *>(this));
            }
        }
    } else {
        const qreal share = std::clamp((qreal(b->progress) - b->minimum) / std::max<qreal>(1, qreal(b->maximum) - b->minimum), 0., 1.);
        if (share <= 0) {
            return;
        }
        const qreal size = std::max(thick, share * length);
        const bool back = (flat && b->direction == Qt::RightToLeft) != b->invertedAppearance;
        flat ? part.setRect(back ? r.right() - size : r.left(), r.top(), size, thick)
             : part.setRect(r.left(), b->invertedAppearance ? r.top() : r.bottom() - size, thick, size);
    }
    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    p->setPen(Qt::NoPen);
    p->setBrush(light);
    p->drawRoundedRect(part, thick / 2, thick / 2);
    p->restore();
}

static void groove(QPainter *p, const QRectF &r, const Look &look, bool on)
{
    box(p, r, std::min(r.width(), r.height()) / 2, on ? look.well : alpha(look.well, .5), on ? look.line : look.seam);
}

void Style::drawSlider(const QStyleOptionComplex *option, QPainter *p, const QWidget *w) const
{
    const auto *s = qstyleoption_cast<const QStyleOptionSlider *>(option);
    if (!s) {
        return;
    }
    const Look look(s->palette);
    const bool flat = s->orientation == Qt::Horizontal, on = usable(s);
    const QRectF all = subControlRect(CC_Slider, s, SC_SliderGroove, w);
    const QRectF knob = subControlRect(CC_Slider, s, SC_SliderHandle, w);
    if (s->subControls & SC_SliderTickmarks) {
        QStyleOptionSlider ticks(*s);
        ticks.subControls = SC_SliderTickmarks;
        ticks.palette.setColor(QPalette::WindowText, look.edge);
        KStyle::drawComplexControl(CC_Slider, &ticks, p, w);
    }
    if (s->subControls & SC_SliderGroove) {
        const QPointF c = knob.center();
        const QRectF track = flat ? QRectF(all.left() + 1, c.y() - 2.5, all.width() - 2, 5) : QRectF(c.x() - 2.5, all.top() + 1, 5, all.height() - 2);
        groove(p, track, look, on);
        const QRectF before = flat ? (s->upsideDown ? QRectF(c.x(), track.top(), track.right() - c.x(), 5) : QRectF(track.left(), track.top(), c.x() - track.left(), 5))
                                   : (s->upsideDown ? QRectF(track.left(), c.y(), 5, track.bottom() - c.y()) : QRectF(track.left(), track.top(), 5, c.y() - track.top()));
        if (before.width() > 1 && before.height() > 1) {
            const int angle = flat ? (s->upsideDown ? 270 : 90) : (s->upsideDown ? 0 : 180);
            box(p, before, 2.5, on ? QBrush(across(before, angle, {{0, look.native ? QColor(Palette::EMBER) : look.lamp2}, {1, look.lamp}})) : QBrush(look.off), Qt::NoBrush);
        }
    }
    if (s->subControls & SC_SliderHandle) {
        const QRectF r = snapped(p, QRectF(knob.center().x() - 8.5, knob.center().y() - 8.5, 17, 17));
        const bool held = on && s->state & State_Sunken && s->activeSubControls & SC_SliderHandle;
        const bool hover = under(s) && s->activeSubControls & SC_SliderHandle;
        p->save();
        p->setRenderHint(QPainter::Antialiasing);
        p->setPen(Qt::NoPen);
        if (on) {
            p->setBrush(over(Palette::SHADE, .22));
            p->drawEllipse(r.translated(-.8, 1.6).adjusted(-1, -1, 1, 1));
            p->drawEllipse(r.translated(-.6, 1.2));
        }
        if (keyed(s)) {
            p->setBrush(look.lamp);
            p->drawEllipse(r.adjusted(-1.5, -1.5, 1.5, 1.5));
        } else if (held || hover) {
            p->setBrush(alpha(look.lamp, held ? .45 : .28));
            p->drawEllipse(r.adjusted(-1.5, -1.5, 1.5, 1.5));
        }
        p->restore();
        const QColor one = look.native ? QColor(Palette::KNOB1) : mix(look.face1, Qt::white, .5), two = look.native ? QColor(Palette::KNOB2) : look.face2;
        box(p, r, 8.5, on ? QBrush(across(r, 210, {{0, one}, {1, two}})) : QBrush(look.native ? QColor(Palette::THUMB) : look.thumb),
            on && !look.native ? QBrush(look.edge) : QBrush(Qt::NoBrush));
    }
}

void Style::drawScrollBar(const QStyleOptionComplex *option, QPainter *p, const QWidget *w) const
{
    const auto *s = qstyleoption_cast<const QStyleOptionSlider *>(option);
    if (!s || s->minimum == s->maximum) {
        return;
    }
    const Look look(s->palette);
    const bool flat = s->orientation == Qt::Horizontal, held = usable(s) && s->state & State_Sunken && s->activeSubControls & SC_ScrollBarSlider;
    const bool near = under(s) || held;
    const qreal thin = near ? 8 : 5;
    const QRectF thumb = subControlRect(CC_ScrollBar, s, SC_ScrollBarSlider, w);
    const QPointF c = thumb.center();
    if (near) {
        const QRectF all = s->rect;
        box(p, flat ? QRectF(all.left() + 2, c.y() - 4, all.width() - 4, 8) : QRectF(c.x() - 4, all.top() + 2, 8, all.height() - 4), 4, alpha(look.held, .10), Qt::NoBrush);
    }
    const QRectF bar = flat ? QRectF(thumb.left() + 2, c.y() - thin / 2, thumb.width() - 4, thin) : QRectF(c.x() - thin / 2, thumb.top() + 2, thin, thumb.height() - 4);
    const bool on = near && s->activeSubControls & SC_ScrollBarSlider;
    box(p, bar, thin / 2, !usable(s) ? alpha(look.thumb, .4) : held ? look.thumbLit : on ? mix(look.thumb, look.thumbLit, .5) : look.thumb, Qt::NoBrush);
}

// ---- What is made of several parts --------------------------------------------------

void Style::drawCombo(const QStyleOptionComplex *option, QPainter *p, const QWidget *w) const
{
    const auto *c = qstyleoption_cast<const QStyleOptionComboBox *>(option);
    if (!c) {
        return;
    }
    const Look look(c->palette);
    if (c->editable) {
        if (c->frame) {
            drawField(c, p, w);
        }
    } else {
        QStyleOptionButton b;
        b.QStyleOption::operator=(*c);
        b.features = c->frame ? QStyleOptionButton::None : QStyleOptionButton::Flat;
        b.state &= ~State_On;
        if (c->state & State_On) {
            b.state |= State_Sunken; // its list is open
        }
        drawButton(&b, p, w);
    }
    const QRectF arrow = subControlRect(CC_ComboBox, c, SC_ComboBoxArrow, w);
    chevron(p, arrow.center(), Qt::DownArrow, !usable(c) ? look.off : under(c) ? look.ink : look.dim);
}

void Style::drawSpin(const QStyleOptionComplex *option, QPainter *p, const QWidget *w) const
{
    const auto *s = qstyleoption_cast<const QStyleOptionSpinBox *>(option);
    if (!s) {
        return;
    }
    const Look look(s->palette);
    if (s->frame && s->subControls & SC_SpinBoxFrame) {
        drawField(s, p, w);
    }
    if (s->buttonSymbols == QAbstractSpinBox::NoButtons) {
        return;
    }
    for (const auto part : {SC_SpinBoxUp, SC_SpinBoxDown}) {
        const bool up = part == SC_SpinBoxUp;
        const QRectF r = subControlRect(CC_SpinBox, s, part, w);
        const bool can = usable(s) && s->stepEnabled & (up ? QAbstractSpinBox::StepUpEnabled : QAbstractSpinBox::StepDownEnabled);
        const bool active = can && s->activeSubControls & part;
        if (active && s->state & (State_MouseOver | State_Sunken)) {
            box(p, r.adjusted(2, up ? 3 : 0, -3, up ? 0 : -3), 4, alpha(look.held, s->state & State_Sunken ? .34 : .20), Qt::NoBrush);
        }
        if (s->buttonSymbols == QAbstractSpinBox::PlusMinus) {
            p->save();
            p->setPen(QPen(can ? look.dim : look.off, 1.4, Qt::SolidLine, Qt::RoundCap));
            const QPointF c = r.center() + QPointF(-.5, up ? 1 : -1);
            p->drawLine(c - QPointF(3, 0), c + QPointF(3, 0));
            if (up) {
                p->drawLine(c - QPointF(0, 3), c + QPointF(0, 3));
            }
            p->restore();
        } else {
            chevron(p, r.center() + QPointF(-.5, up ? 1.5 : -1.5), up ? Qt::UpArrow : Qt::DownArrow, !can ? alpha(look.off, .6) : active ? look.ink : look.dim, 3.2);
        }
    }
}

void Style::drawToolButton(const QStyleOptionComplex *option, QPainter *p, const QWidget *w) const
{
    const auto *b = qstyleoption_cast<const QStyleOptionToolButton *>(option);
    if (!b) {
        return;
    }
    const Look look(b->palette);
    const bool split = b->features & QStyleOptionToolButton::MenuButtonPopup;
    const QRect face = subControlRect(CC_ToolButton, b, SC_ToolButton, w), menu = subControlRect(CC_ToolButton, b, SC_ToolButtonMenu, w);
    QStyleOptionToolButton all(*b);
    all.rect = split ? face | menu : face;
    const bool pressed = b->state & State_Sunken && b->activeSubControls;
    all.state.setFlag(State_Sunken, pressed);
    // The close button and the like are given a frame by whoever wants one.
    if (b->state & State_AutoRaise || w == nullptr || w->inherits("QDockWidgetTitleButton")) {
        drawToolPanel(&all, p, w);
    } else {
        QStyleOptionButton button;
        button.QStyleOption::operator=(all);
        drawButton(&button, p, w);
    }
    if (split && (under(b) || pressed)) {
        ruler(p, QRectF(menu).adjusted(0, 7, 0, -7), b->direction == Qt::RightToLeft ? Side::Right : Side::Left, look.edge);
    }

    QStyleOptionToolButton label(*b);
    label.rect = face.adjusted(3, 3, -3, -3);
    if (b->toolButtonStyle == Qt::ToolButtonTextBesideIcon && !b->icon.isNull()) {
        label.rect = visualRect(b->direction, face, label.rect.adjusted(3, 0, 0, 0));
    }
    label.state.setFlag(State_Sunken, false); // nothing jumps when it is pressed
    const bool drops = !split && b->features & QStyleOptionToolButton::HasMenu;
    if (drops && b->toolButtonStyle != Qt::ToolButtonIconOnly) {
        label.rect = visualRect(b->direction, face, label.rect.adjusted(0, 0, -8, 0));
    }
    const bool checked = b->state & State_On;
    const QColor ink = !usable(b) ? look.off : checked ? (look.native ? QColor(Palette::LAMP) : look.ink) : b->palette.color(w ? w->foregroundRole() : QPalette::ButtonText);
    if (checked && usable(b) && !b->icon.isNull()) {
        label.icon = QIcon(pixmapFor(b->icon, b->iconSize, p->device()->devicePixelRatio(), QIcon::Normal, true, ink));
    }
    for (const auto role : {QPalette::ButtonText, QPalette::WindowText, QPalette::Text}) {
        label.palette.setColor(role, ink);
    }
    label.features &= ~QStyleOptionToolButton::HasMenu;
    drawControl(CE_ToolButtonLabel, &label, p, w);

    const QColor dim = !usable(b) ? alpha(look.off, .7) : under(b) ? look.ink : look.dim;
    if (split) {
        chevron(p, QRectF(menu).center(), Qt::DownArrow, dim, 3);
    } else if (drops) {
        const QRectF r = visualRect(b->direction, face, QRect(face.right() - 9, b->toolButtonStyle == Qt::ToolButtonIconOnly ? face.bottom() - 9 : face.center().y() - 3, 7, 7));
        chevron(p, r.center(), Qt::DownArrow, dim, 2.3);
    }
}

void Style::drawDial(const QStyleOptionComplex *option, QPainter *p, const QWidget *) const
{
    const auto *s = qstyleoption_cast<const QStyleOptionSlider *>(option);
    if (!s) {
        return;
    }
    const Look look(s->palette);
    const qreal side = std::min(s->rect.width(), s->rect.height()) - 8;
    const QRectF r(QRectF(s->rect).center() - QPointF(side / 2, side / 2), QSizeF(side, side));
    const qreal share = (qreal(s->sliderPosition) - s->minimum) / std::max(1, s->maximum - s->minimum);
    const qreal sweep = s->dialWrapping ? 360 : 300, from = s->dialWrapping ? 270 : 240;
    const qreal turn = (s->upsideDown ? share : 1 - share) * sweep;
    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    p->setPen(QPen(look.well, 5, Qt::SolidLine, Qt::RoundCap));
    p->drawArc(r, int(from * 16), int(-sweep * 16));
    p->setPen(QPen(usable(s) ? look.lamp : look.off, 4, Qt::SolidLine, Qt::RoundCap));
    p->drawArc(r, int(from * 16), int(-turn * 16));
    p->restore();
    const QRectF face = r.adjusted(8, 8, -8, -8);
    box(p, face, face.width() / 2, Moonlight::down(face, look.face1, look.face2), keyed(s) ? QBrush(look.lamp) : QBrush(across(face, 200, look.buttonEdge)));
    const qreal a = (from - turn) * M_PI / 180, reach = face.width() / 2 - 7;
    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    p->setPen(Qt::NoPen);
    p->setBrush(usable(s) ? look.ink : look.off);
    p->drawEllipse(face.center() + QPointF(std::cos(a) * reach, -std::sin(a) * reach), 2.5, 2.5);
    p->restore();
}

void Style::drawTitleBar(const QStyleOptionComplex *option, QPainter *p, const QWidget *w) const
{
    const auto *tb = qstyleoption_cast<const QStyleOptionTitleBar *>(option);
    if (!tb) {
        return;
    }
    const Look look(tb->palette);
    const bool active = tb->titleBarState & State_Active;
    if (tb->subControls & SC_TitleBarLabel) {
        const QRectF r = tb->rect;
        const QColor top = look.native ? QColor(active ? Palette::RAISED : Palette::DUSK)
                                       : active ? mix(look.window, look.ink, .06) : look.window;
        const QColor foot = look.native ? QColor(active ? Palette::RAISED2 : Palette::INACTIVE)
                                        : active ? mix(look.window, look.ink, .02) : mix(look.window, Qt::black, .04);
        p->fillRect(r, down(r, top, foot));
        layPaper(p, path(r), look.native ? Sheet::Window : Sheet::None);
        if (!tb->text.isEmpty()) {
            const QRect text = subControlRect(CC_TitleBar, tb, SC_TitleBarLabel, w).adjusted(6, 0, -6, 0);
            p->save();
            QFont font = p->font();
            if (active) {
                font.setWeight(QFont::DemiBold);
            }
            p->setFont(font);
            p->setPen(active ? look.ink : look.dim);
            const QString elided = QFontMetrics(font).elidedText(tb->text, Qt::ElideRight, text.width());
            p->drawText(text, int(visualAlignment(tb->direction, Qt::AlignLeft) | Qt::AlignVCenter | Qt::TextSingleLine), elided);
            p->restore();
        }
    }
    if (tb->subControls & ~SC_TitleBarLabel) {
        QStyleOptionTitleBar rest(*tb);
        rest.subControls &= ~SC_TitleBarLabel;
        KStyle::drawComplexControl(CC_TitleBar, &rest, p, w);
    }
}

// ---- Qt's names for all of it -------------------------------------------------------

void Style::drawPrimitive(PrimitiveElement element, const QStyleOption *o, QPainter *p, const QWidget *w) const
{
    const Look look(o->palette);
    const QRectF r = o->rect;
    const QColor mark = !usable(o) ? look.off : under(o) ? look.ink : look.dim;
    switch (element) {
    case PE_Widget:
        if (drawWindow(p, w)) {
            return;
        }
        break;
    case PE_PanelMenu:
        return drawPopup(p, r, o->palette, false);
    case PE_PanelTipLabel:
        return drawPopup(p, r, o->palette, true);
    case PE_FrameMenu:
    case PE_FrameStatusBarItem:
    case PE_FrameDefaultButton:
    case PE_FrameButtonTool:
    case PE_FrameButtonBevel:
    case PE_PanelScrollAreaCorner:
    case PE_PanelToolBar:
    case PE_PanelMenuBar:
        return;
    case PE_PanelStatusBar:
        return ruler(p, r, Side::Top, look.seam);
    case PE_Frame:
        return drawFrame(o, p, w);
    case PE_FrameWindow:
        return box(p, r, 0, Qt::NoBrush, look.line);
    case PE_FrameDockWidget:
        return box(p, r, 0, Qt::NoBrush, look.line);
    case PE_FrameGroupBox:
        if (const auto *f = qstyleoption_cast<const QStyleOptionFrame *>(o); f && f->features & QStyleOptionFrame::Flat) {
            return ruler(p, r, Side::Top, look.seam);
        }
        return box(p, r, ButtonRadius, alpha(look.held, .05), look.line);
    case PE_FrameTabWidget:
        return box(p, r, ButtonRadius, alpha(look.held, .04), look.line);
    case PE_FrameTabBarBase:
        if (const auto *b = qstyleoption_cast<const QStyleOptionTabBarBase *>(o)) {
            switch (b->shape) {
            case QTabBar::RoundedSouth: case QTabBar::TriangularSouth: return ruler(p, r, Side::Top, look.seam);
            case QTabBar::RoundedWest: case QTabBar::TriangularWest: return ruler(p, r, Side::Right, look.seam);
            case QTabBar::RoundedEast: case QTabBar::TriangularEast: return ruler(p, r, Side::Left, look.seam);
            default: return ruler(p, r, Side::Bottom, look.seam);
            }
        }
        return;
    case PE_PanelLineEdit:
        if (const auto *f = qstyleoption_cast<const QStyleOptionFrame *>(o); f && f->lineWidth > 0) {
            drawField(o, p, w);
        }
        return;
    case PE_FrameLineEdit:
        return drawField(o, p, w);
    case PE_PanelButtonCommand:
        if (const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o)) {
            QStyleOptionButton button(*b);
            if (w && w->inherits("KUrlNavigatorButtonBase")) {
                button.features |= QStyleOptionButton::Flat; // the places in a location bar
                button.rect.adjust(0, 3, 0, -3);
                button.state.setFlag(State_On, false);
            }
            return drawButton(&button, p, w);
        }
        break;
    case PE_PanelButtonBevel:
    case PE_PanelButtonTool:
    case PE_IndicatorButtonDropDown:
        return drawToolPanel(o, p, w);
    case PE_IndicatorCheckBox:
        return drawMark(o, p, false, w);
    case PE_IndicatorItemViewItemCheck:
    case PE_IndicatorMenuCheckMark:
        return drawMark(o, p, false);
    case PE_IndicatorRadioButton:
        return drawMark(o, p, true, w);
    case PE_PanelItemViewItem:
        if (const auto *v = qstyleoption_cast<const QStyleOptionViewItem *>(o)) {
            return drawItem(v, p, w);
        }
        break;
    case PE_PanelItemViewRow:
        if (const auto *v = qstyleoption_cast<const QStyleOptionViewItem *>(o)) {
            if (v->features & QStyleOptionViewItem::Alternate) {
                p->fillRect(o->rect, o->palette.brush(QPalette::AlternateBase));
            }
            return;
        }
        break;
    case PE_IndicatorBranch:
        if (o->state & State_Selected) {
            const auto *tree = qobject_cast<const QTreeView *>(w);
            const int column = !tree ? 0 : tree->treePosition() < 0 ? tree->header()->logicalIndex(0) : tree->treePosition();
            const int from = tree ? tree->header()->sectionViewportPosition(column) : 0;
            const bool mirrored = o->direction == Qt::RightToLeft;
            const bool first = tree && (mirrored ? o->rect.right() + 1 >= from + tree->header()->sectionSize(column) : o->rect.left() <= from);
            const qreal more = 2 * RowRadius;
            QRectF row = mirrored ? r.adjusted(-more, 0, first ? 0 : more, 0) : r.adjusted(first ? 0 : -more, 0, more, 0);
            p->save();
            p->setClipRect(o->rect, Qt::IntersectClip);
            box(p, row, RowRadius, alpha(look.lamp, tintOf(o)), Qt::NoBrush);
            p->restore();
        }
        if (o->state & State_Children) {
            const Qt::ArrowType to = o->state & State_Open ? Qt::DownArrow : o->direction == Qt::RightToLeft ? Qt::LeftArrow : Qt::RightArrow;
            chevron(p, r.center(), to, o->state & State_Selected ? look.lit : mark, 3.2);
        }
        return;
    case PE_IndicatorItemViewItemDrop:
        if (o->rect.height() == 0) {
            p->fillRect(QRectF(r.left(), r.top() - 1, r.width(), 2), look.lamp);
        } else {
            box(p, r, RowRadius, alpha(look.lamp, .12), look.lamp);
        }
        return;
    case PE_IndicatorArrowUp:    return chevron(p, r.center(), Qt::UpArrow, mark, std::min(4., std::min(r.width(), r.height()) / 3));
    case PE_IndicatorArrowDown:  return chevron(p, r.center(), Qt::DownArrow, mark, std::min(4., std::min(r.width(), r.height()) / 3));
    case PE_IndicatorArrowLeft:  return chevron(p, r.center(), Qt::LeftArrow, mark, std::min(4., std::min(r.width(), r.height()) / 3));
    case PE_IndicatorArrowRight: return chevron(p, r.center(), Qt::RightArrow, mark, std::min(4., std::min(r.width(), r.height()) / 3));
    case PE_IndicatorHeaderArrow:
        if (const auto *h = qstyleoption_cast<const QStyleOptionHeader *>(o)) {
            chevron(p, r.center(), h->sortIndicator == QStyleOptionHeader::SortUp ? Qt::UpArrow : Qt::DownArrow, look.dim, 3.2);
        }
        return;
    case PE_IndicatorTabClose: {
        if (under(o)) {
            box(p, QRectF(r.center() - QPointF(8, 8), QSizeF(16, 16)), 8, alpha(look.held, o->state & State_Sunken ? .4 : .28), Qt::NoBrush);
        }
        return cross(p, r.center(), under(o) ? look.ink : look.dim);
    }
    case PE_IndicatorToolBarSeparator: {
        const QPointF c = r.center();
        return o->state & State_Horizontal ? ruler(p, QRectF(c.x(), r.top() + 7, 2, r.height() - 14), Side::Left, look.line)
                                           : ruler(p, QRectF(r.left() + 7, c.y(), r.width() - 14, 2), Side::Top, look.line);
    }
    case PE_IndicatorToolBarHandle: {
        p->save();
        p->setRenderHint(QPainter::Antialiasing);
        p->setPen(Qt::NoPen);
        p->setBrush(look.edge);
        const bool flat = o->state & State_Horizontal;
        for (const int i : {-1, 0, 1}) {
            p->drawEllipse(r.center() + (flat ? QPointF(0, 5 * i) : QPointF(5 * i, 0)), 1.2, 1.2);
        }
        p->restore();
        return;
    }
    case PE_IndicatorDockWidgetResizeHandle:
        return ruler(p, r, o->state & State_Horizontal ? Side::Left : Side::Top, look.seam);
    case PE_FrameFocusRect:
        if (o->state & State_KeyboardFocusChange && !qobject_cast<const QAbstractButton *>(w)) { // a button shows it itself
            box(p, r, RowRadius, Qt::NoBrush, alpha(look.lamp, .7));
        }
        return;
    default:
        break;
    }
    KStyle::drawPrimitive(element, o, p, w);
}

void Style::drawControl(ControlElement element, const QStyleOption *o, QPainter *p, const QWidget *w) const
{
    const Look look(o->palette);
    const QRectF r = o->rect;
    if (element == m_capacityBar) {
        const QRectF bar(r.left(), r.center().y() - 3, r.width(), 6);
        groove(p, bar, look, usable(o));
        if (const auto *b = qstyleoption_cast<const QStyleOptionProgressBar *>(o)) {
            QStyleOptionProgressBar part(*b);
            part.rect = bar.toRect();
            drawProgress(&part, p, true);
        }
        return;
    }
    switch (element) {
    case CE_PushButtonBevel:
        if (const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o)) {
            return drawButton(b, p, w);
        }
        break;
    case CE_PushButton:
        if (const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o)) {
            drawButton(b, p, w);
            QStyleOptionButton label(*b);
            label.rect = subElementRect(SE_PushButtonContents, b, w);
            return drawControl(CE_PushButtonLabel, &label, p, w);
        }
        break;
    case CE_PushButtonLabel:
        if (const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o)) {
            return drawButtonLabel(b, p, w);
        }
        break;
    case CE_CheckBoxLabel:
    case CE_RadioButtonLabel:
        if (const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o)) {
            // With nothing to read, the focus is on the mark alone; with something, there too.
            QRect text = o->rect;
            if (!b->icon.isNull()) {
                const QRect icon = visualRect(o->direction, text, QRect(text.topLeft(), QSize(b->iconSize.width(), text.height())));
                drawItemPixmap(p, icon, Qt::AlignCenter, b->icon.pixmap(b->iconSize, p->device()->devicePixelRatio(), usable(o) ? QIcon::Normal : QIcon::Disabled));
                text = visualRect(o->direction, text, text.adjusted(b->iconSize.width() + 6, 0, 0, 0));
            }
            p->setPen(usable(o) ? o->palette.color(QPalette::WindowText) : look.off);
            p->drawText(text, int(visualAlignment(o->direction, Qt::AlignLeft) | Qt::AlignVCenter) | mnemonics(o, w), b->text);
            return;
        }
        break;
    case CE_MenuItem:
        if (const auto *m = qstyleoption_cast<const QStyleOptionMenuItem *>(o)) {
            return drawMenuRow(m, p, w);
        }
        break;
    case CE_MenuEmptyArea:
    case CE_MenuHMargin:
    case CE_MenuVMargin:
    case CE_ToolBar:
    case CE_MenuBarEmptyArea:
    case CE_SizeGrip:
        return;
    case CE_MenuBarItem:
        if (const auto *m = qstyleoption_cast<const QStyleOptionMenuItem *>(o)) {
            const bool open = usable(o) && o->state & State_Sunken, hot = usable(o) && o->state & State_Selected;
            if (open || hot) {
                box(p, r, RowRadius, alpha(look.held, open ? .30 : .18), Qt::NoBrush);
            }
            p->setPen(usable(o) ? look.ink : look.off);
            p->drawText(o->rect, Qt::AlignCenter | Qt::TextSingleLine | mnemonics(o, w), m->text);
            return;
        }
        break;
    case CE_ItemViewItem:
        if (const auto *v = qstyleoption_cast<const QStyleOptionViewItem *>(o)) {
            QStyleOptionViewItem item(*v);
            if (inDropDown(w)) {
                item.palette.setColor(QPalette::HighlightedText, look.onLamp);
                item.state &= ~State_HasFocus;
                if (item.state & State_Selected && !item.icon.isNull()) {
                    item.icon = QIcon(pixmapFor(item.icon, item.decorationSize, p->device()->devicePixelRatio(), QIcon::Normal, false, look.onLamp));
                }
            } else if (look.native && item.palette.color(QPalette::HighlightedText).rgb() == Palette::ON_LAMP) {
                item.palette.setColor(QPalette::HighlightedText, look.lit); // a view with a palette of its own
            }
            return KStyle::drawControl(element, &item, p, w);
        }
        break;
    case CE_TabBarTabShape:
        return drawTab(o, p, w);
    case CE_TabBarTabLabel:
        if (const auto *t = qstyleoption_cast<const QStyleOptionTab *>(o)) {
            QStyleOptionTab tab(*t);
            const QColor own = t->palette.color(QPalette::WindowText);
            const bool plain = !look.native || own.rgb() == Palette::INK;
            const QColor ink = !usable(o) ? look.off : !plain ? own : o->state & State_Selected ? look.ink : look.dim;
            tab.palette.setColor(QPalette::WindowText, ink);
            tab.state &= ~State_HasFocus;
            return KStyle::drawControl(element, &tab, p, w);
        }
        break;
    case CE_ProgressBarGroove:
        return groove(p, r, look, usable(o));
    case CE_ProgressBarContents:
        return drawProgress(o, p, false);
    case CE_ProgressBarLabel:
        if (const auto *b = qstyleoption_cast<const QStyleOptionProgressBar *>(o); b && b->textVisible && b->state & State_Horizontal) {
            p->setPen(usable(o) ? o->palette.color(o->state & State_Selected ? QPalette::HighlightedText : QPalette::WindowText) : look.off);
            p->drawText(o->rect, int(visualAlignment(o->direction, Qt::AlignRight) | Qt::AlignVCenter | Qt::TextSingleLine), b->text);
        }
        return;
    case CE_HeaderSection:
    case CE_HeaderEmptyArea: {
        const bool flat = element == CE_HeaderEmptyArea || o->state & State_Horizontal;
        p->fillRect(o->rect, look.native ? QColor(Palette::NIGHT2) : mix(look.view, look.window, .5));
        if (element == CE_HeaderSection && (under(o) || o->state & State_Sunken) && usable(o)) {
            p->fillRect(o->rect, alpha(look.held, o->state & State_Sunken ? .22 : .10));
        }
        ruler(p, r, flat ? Side::Bottom : o->direction == Qt::RightToLeft ? Side::Left : Side::Right, look.seam);
        if (const auto *h = qstyleoption_cast<const QStyleOptionHeader *>(o); h && element == CE_HeaderSection
            && h->position != (o->direction == Qt::RightToLeft ? QStyleOptionHeader::Beginning : QStyleOptionHeader::End) && h->position != QStyleOptionHeader::OnlyOneSection) {
            flat ? ruler(p, r.adjusted(0, 5, 0, -5), o->direction == Qt::RightToLeft ? Side::Left : Side::Right, look.line)
                 : ruler(p, r.adjusted(5, 0, -5, 0), Side::Bottom, look.line);
        }
        return;
    }
    case CE_HeaderLabel:
        if (const auto *h = qstyleoption_cast<const QStyleOptionHeader *>(o)) {
            QStyleOptionHeaderV2 header;
            if (const auto *two = qstyleoption_cast<const QStyleOptionHeaderV2 *>(o)) {
                header = *two;
            } else {
                static_cast<QStyleOptionHeader &>(header) = *h;
                header.version = QStyleOptionHeader::Version;
            }
            if (!(header.textAlignment & Qt::AlignVertical_Mask)) {
                header.textAlignment |= Qt::AlignVCenter; // Dolphin says nothing about it
            }
            header.state &= ~State_On; // Qt would set the names of selected columns in bold
            header.palette.setColor(QPalette::ButtonText, usable(o) ? look.dim : look.off);
            return KStyle::drawControl(element, &header, p, w);
        }
        break;
    case CE_ComboBoxLabel:
        if (const auto *c = qstyleoption_cast<const QStyleOptionComboBox *>(o)) {
            QRect text = subControlRect(CC_ComboBox, c, SC_ComboBoxEditField, w);
            if (c->editable) {
                text = visualRect(o->direction, text, text.adjusted(4, 0, 0, 0));
            }
            if (!c->currentIcon.isNull()) {
                const QRect icon = visualRect(o->direction, text, QRect(text.left(), text.top(), c->iconSize.width(), text.height()));
                drawItemPixmap(p, icon, Qt::AlignCenter, c->currentIcon.pixmap(c->iconSize, p->device()->devicePixelRatio(), usable(o) ? QIcon::Normal : QIcon::Disabled));
                text = visualRect(o->direction, text, text.adjusted(c->iconSize.width() + 6, 0, 0, 0));
            }
            if (!c->currentText.isEmpty() && !c->editable) {
                p->setPen(usable(o) ? o->palette.color(QPalette::ButtonText) : look.off);
                p->drawText(text, int(visualAlignment(o->direction, c->textAlignment) | Qt::AlignVCenter | Qt::TextSingleLine),
                            c->fontMetrics.elidedText(c->currentText, Qt::ElideRight, text.width()));
            }
            return;
        }
        break;
    case CE_ShapedFrame:
        if (const auto *f = qstyleoption_cast<const QStyleOptionFrame *>(o)) {
            if (f->frameShape == QFrame::HLine) {
                return ruler(p, QRectF(r.left(), r.center().y(), r.width(), 2), Side::Top, look.seam);
            }
            if (f->frameShape == QFrame::VLine) {
                return ruler(p, QRectF(r.center().x(), r.top(), 2, r.height()), Side::Left, look.seam);
            }
        }
        break;
    case CE_Splitter:
        return ruler(p, r, o->state & State_Horizontal ? Side::Left : Side::Top, look.seam);
    case CE_RubberBand:
        return box(p, r, 3, alpha(look.lamp, .10), alpha(look.lamp, .55));
    case CE_DockWidgetTitle:
        if (const auto *d = qstyleoption_cast<const QStyleOptionDockWidget *>(o)) {
            QRect text = subElementRect(SE_DockWidgetTitleBarText, o, w).adjusted(4, 0, -4, 0);
            p->save();
            if (d->verticalTitleBar) {
                p->translate(r.left(), r.bottom());
                p->rotate(-90);
                text = QRect(6, 0, o->rect.height() - 12, o->rect.width());
            }
            p->setPen(usable(o) ? look.dim : look.off);
            p->drawText(text, int(visualAlignment(o->direction, Qt::AlignLeft) | Qt::AlignVCenter | Qt::TextSingleLine) | mnemonics(o, w),
                        o->fontMetrics.elidedText(d->title, Qt::ElideRight, text.width()));
            p->restore();
            return;
        }
        break;
    case CE_ToolBoxTabShape: {
        QStyleOption row(*o);
        row.rect.adjust(0, 1, 0, -1);
        row.state.setFlag(State_On, o->state & State_Selected);
        return drawToolPanel(&row, p);
    }
    default:
        break;
    }
    KStyle::drawControl(element, o, p, w);
}

void Style::drawComplexControl(ComplexControl control, const QStyleOptionComplex *o, QPainter *p, const QWidget *w) const
{
    switch (control) {
    case CC_ComboBox:   return drawCombo(o, p, w);
    case CC_SpinBox:    return drawSpin(o, p, w);
    case CC_Slider:     return drawSlider(o, p, w);
    case CC_ScrollBar:  return drawScrollBar(o, p, w);
    case CC_ToolButton: return drawToolButton(o, p, w);
    case CC_Dial:       return drawDial(o, p, w);
    case CC_TitleBar:   return drawTitleBar(o, p, w);
    case CC_GroupBox:
        if (const auto *g = qstyleoption_cast<const QStyleOptionGroupBox *>(o); g && !g->text.isEmpty()) {
            QFont font = p->font();
            font.setWeight(QFont::DemiBold);
            p->save();
            p->setFont(font);
            KStyle::drawComplexControl(control, o, p, w);
            p->restore();
            return;
        }
        break;
    default:
        break;
    }
    KStyle::drawComplexControl(control, o, p, w);
}

}
