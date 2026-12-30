// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
#include "button.h"
#include "decoration.h"
#include "../shared/light.h"
#include "palette.h"

#include <KDecoration3/DecoratedWindow>
#include <KDecoration3/Decoration>
#include <QIcon>
#include <QPainter>
#include <QPainterPath>

using KDecoration3::DecorationButtonType;

namespace Moonlight
{

static QColor withAlpha(QRgb c, qreal alpha)
{
    QColor out(c);
    out.setAlphaF(alpha);
    return out;
}

Button::Button(DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent)
    : DecorationButton(type, decoration, parent)
{
    const auto *window = decoration->window();
    using Window = KDecoration3::DecoratedWindow;
    // The whole bar, not the button alone. KWin keeps what to repaint in whole logical pixels,
    // and at 1.75 a patch that does not start at 0 is drawn a fraction of a pixel off.
    const auto repaint = [decoration] { decoration->update(decoration->titleBar()); };
    m_hover.to(isHovered(), 0);
    m_press.to(isPressed(), 0);
    connect(&m_hover, &Transition::valueChanged, this, repaint);
    connect(&m_press, &Transition::valueChanged, this, repaint);
    connect(this, &DecorationButton::hoveredChanged, this, [this, repaint](bool hovered) {
        m_hover.to(hovered, this->type() == DecorationButtonType::Close ? 140 : 100);
        repaint();
    });
    connect(this, &DecorationButton::pressedChanged, this, [this, repaint](bool pressed) {
        m_press.to(pressed, 50);
        repaint();
    });
    connect(this, &DecorationButton::checkedChanged, this, repaint);
    if (type == DecorationButtonType::Menu) {
        connect(window, &Window::iconChanged, this, repaint);
    }
}

void Button::paint(QPainter *painter, const QRectF &repaintArea)
{
    if (!isVisible() || !geometry().intersects(repaintArea)) {
        return;
    }
    const qreal activity = static_cast<Decoration *>(decoration())->activity();

    painter->save();
    painter->setRenderHint(QPainter::Antialiasing);
    painter->translate(geometry().marginsRemoved(m_margins).center());
    if (!isEnabled()) {
        painter->setOpacity(.4);
    }

    if (type() == DecorationButtonType::Menu) {
        decoration()->window()->icon().paint(painter, QRect(-8, -8, 16, 16));
    } else if (type() == DecorationButtonType::Close) {
        paintLamp(painter, activity);
    } else if (type() != DecorationButtonType::Spacer) {
        if (m_hover.value() || m_press.value()) {
            painter->setPen(Qt::NoPen);
            painter->setBrush(withAlpha(Palette::MOON, .15 * m_hover.value() * (1 - m_press.value()) + .28 * m_press.value()));
            painter->drawEllipse(QPointF(), Disc / 2, Disc / 2);
        }
        const bool on = isChecked() && type() != DecorationButtonType::Maximize;
        const QColor phase = mix(QColor(Palette::PHASE_DIM), QColor(Palette::PHASE), activity);
        paintGlyph(painter, on ? QColor(Palette::LAMP) : mix(phase, QColor(Palette::INK), m_hover.value()));
    }
    painter->restore();
}

void Button::paintLamp(QPainter *painter, qreal activity) const
{
    // In a window that is not active the lamp is out, until you reach for it.
    const qreal hover = m_hover.value();
    const qreal lit = activity + (1 - activity) * hover;
    painter->setPen(Qt::NoPen);
    if (lit) {
        const qreal reach = 18;
        QRadialGradient glow(QPointF(), reach);
        const qreal most = .4 * lit + .15 * hover;
        for (const auto [at, share] : {std::pair(.3, 1.), {.47, .62}, {.65, .26}, {.82, .07}, {1., 0.}}) {
            glow.setColorAt(at, withAlpha(Palette::GLOW, most * share));
        }
        painter->setBrush(glow);
        painter->drawEllipse(QPointF(), reach, reach);
    }
    const QColor lamp = mix(QColor(Palette::LAMP_OUT), QColor(Palette::LAMP), lit);
    const QColor warm = mix(lamp, QColor(Palette::LIT), .55 * hover);
    painter->setBrush(mix(warm, lamp.darker(118), m_press.value()));
    painter->drawEllipse(QPointF(), 7.4, 7.4);

    painter->setPen(QPen(QColor(Palette::WICK), 1.6, Qt::SolidLine, Qt::RoundCap));
    painter->drawLine(QPointF(-2.45, -2.45), QPointF(2.45, 2.45));
    painter->drawLine(QPointF(2.45, -2.45), QPointF(-2.45, 2.45));
}

void Button::paintGlyph(QPainter *painter, const QColor &colour) const
{
    const QPen pen(colour, 1.5, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin);
    painter->scale(15. / 16, 15. / 16);
    painter->setBrush(Qt::NoBrush);
    painter->setPen(pen);

    const auto fill = [&](const QPainterPath &path) {
        painter->fillPath(path, colour);
    };
    const auto chevron = [&](qreal y, qreal rise) {
        painter->drawPolyline(QPolygonF({{-4.5, y + rise}, {0, y}, {4.5, y + rise}}));
    };

    switch (type()) {
    case DecorationButtonType::Minimize: {
        QPainterPath moon, shadow;
        moon.addEllipse(QPointF(.52, -.05), 6.8, 6.8);
        shadow.addEllipse(QPointF(7.55, -2.62), 5.7, 5.7);
        fill(moon.subtracted(shadow));
        break;
    }
    case DecorationButtonType::Maximize: {
        QPainterPath lit;
        if (isChecked()) {
            lit.addEllipse(QPointF(), 6, 6);
        } else {
            lit.moveTo(0, -6);
            lit.arcTo(QRectF(-6, -6, 12, 12), 90, -180);
            lit.closeSubpath();
        }
        fill(lit);
        painter->drawEllipse(QPointF(), 6, 6);
        break;
    }
    case DecorationButtonType::OnAllDesktops:
        painter->drawEllipse(QPointF(), 6, 6);
        painter->setBrush(colour);
        painter->drawEllipse(QPointF(), 1.6, 1.6);
        break;
    case DecorationButtonType::KeepAbove:
        chevron(-5, 4.5);
        chevron(0, 4.5);
        break;
    case DecorationButtonType::KeepBelow:
        chevron(0, -4.5);
        chevron(5, -4.5);
        break;
    case DecorationButtonType::Shade:
        painter->drawLine(QPointF(-4.5, -5), QPointF(4.5, -5));
        isChecked() ? chevron(4, -4.5) : chevron(-1, 4.5);
        break;
    case DecorationButtonType::ApplicationMenu:
        for (const qreal y : {-4.5, 0., 4.5}) {
            painter->drawLine(QPointF(-5.5, y), QPointF(5.5, y));
        }
        break;
    case DecorationButtonType::ContextHelp: {
        QPainterPath hook(QPointF(-3, -3.2));
        hook.cubicTo(-3, -7.6, 3.6, -7.4, 3.2, -3);
        hook.cubicTo(3, -.8, 0, -.6, 0, 2);
        painter->drawPath(hook);
        painter->drawPoint(QPointF(0, 5.8));
        break;
    }
    case DecorationButtonType::ExcludeFromCapture: {
        QPainterPath eye(QPointF(-6.5, 0));
        eye.quadTo(0, -8, 6.5, 0);
        eye.quadTo(0, 8, -6.5, 0);
        painter->drawPath(eye);
        painter->drawLine(QPointF(-5, 5.5), QPointF(5, -5.5));
        break;
    }
    default:
        break;
    }
}

}

#include "moc_button.cpp"
