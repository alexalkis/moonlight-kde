// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

#include "look.h"

#include <QBasicTimer>
#include <QHash>
#include <memory>
#include <QPointer>
#include <kstyle.h>

class QStyleOptionButton;
class QStyleOptionMenuItem;
class QStyleOptionViewItem;

namespace Moonlight
{

/** Moonlight's widget style. style.cpp says how things behave and how big they are, draw.cpp
 *  what they look like. */
class Style : public KStyle
{
    Q_OBJECT
    Q_CLASSINFO("X-KDE-CustomElements", "true")

public:
    Style();

    void polish(QPalette &palette) override;
    void polish(QApplication *application) override;
    void unpolish(QApplication *application) override;
    void polish(QWidget *widget) override;
    void unpolish(QWidget *widget) override;
    bool eventFilter(QObject *object, QEvent *event) override;

    int styleHint(StyleHint hint, const QStyleOption *option, const QWidget *widget, QStyleHintReturn *back) const override;
    int pixelMetric(PixelMetric metric, const QStyleOption *option = nullptr, const QWidget *widget = nullptr) const override;
    QSize sizeFromContents(ContentsType type, const QStyleOption *option, const QSize &size, const QWidget *widget) const override;
    QRect subElementRect(SubElement element, const QStyleOption *option, const QWidget *widget) const override;
    QRect subControlRect(ComplexControl control, const QStyleOptionComplex *option, SubControl part, const QWidget *widget) const override;

    void drawPrimitive(PrimitiveElement element, const QStyleOption *option, QPainter *painter, const QWidget *widget) const override;
    void drawControl(ControlElement element, const QStyleOption *option, QPainter *painter, const QWidget *widget) const override;
    void drawComplexControl(ComplexControl control, const QStyleOptionComplex *option, QPainter *painter, const QWidget *widget) const override;

protected:
    void timerEvent(QTimerEvent *event) override;

private:
    struct Motion;
    struct ButtonLight { qreal hover, press; };
    Motion &motion(const QWidget *widget) const;
    ButtonLight buttonLight(const QStyleOption *option, const QWidget *widget) const;
    mutable QHash<const QWidget *, std::shared_ptr<Motion>> m_motion;

    bool drawWindow(QPainter *painter, const QWidget *widget) const;
    void drawPopup(QPainter *painter, const QRectF &rect, const QPalette &palette, bool tip) const;
    void drawFrame(const QStyleOption *option, QPainter *painter, const QWidget *widget) const;
    void drawField(const QStyleOption *option, QPainter *painter, const QWidget *widget) const;
    void drawButton(const QStyleOptionButton *option, QPainter *painter, const QWidget *widget) const;
    void drawButtonLabel(const QStyleOptionButton *option, QPainter *painter, const QWidget *widget) const;
    void drawToolPanel(const QStyleOption *option, QPainter *painter, const QWidget *widget = nullptr) const;
    void drawMark(const QStyleOption *option, QPainter *painter, bool round, const QWidget *widget = nullptr) const;
    void drawItem(const QStyleOptionViewItem *option, QPainter *painter, const QWidget *widget) const;
    void drawMenuRow(const QStyleOptionMenuItem *option, QPainter *painter, const QWidget *widget) const;
    void drawTab(const QStyleOption *option, QPainter *painter, const QWidget *widget) const;
    void drawProgress(const QStyleOption *option, QPainter *painter, bool capacity) const;
    void drawCombo(const QStyleOptionComplex *option, QPainter *painter, const QWidget *widget) const;
    void drawSpin(const QStyleOptionComplex *option, QPainter *painter, const QWidget *widget) const;
    void drawSlider(const QStyleOptionComplex *option, QPainter *painter, const QWidget *widget) const;
    void drawScrollBar(const QStyleOptionComplex *option, QPainter *painter, const QWidget *widget) const;
    void drawToolButton(const QStyleOptionComplex *option, QPainter *painter, const QWidget *widget) const;
    void drawDial(const QStyleOptionComplex *option, QPainter *painter, const QWidget *widget) const;
    void drawTitleBar(const QStyleOptionComplex *option, QPainter *painter, const QWidget *widget) const;

    void watch(QWidget *widget);
    int mnemonics(const QStyleOption *option, const QWidget *widget) const;

    ControlElement m_capacityBar;
    bool m_everywhere = false; ///< this is the application's style, and filters all its events
    bool m_alt = false; ///< the letters to press with Alt are shown while it is down
    QPointer<QWidget> m_drag;
    QPoint m_dragFrom;
    mutable QList<QPointer<QObject>> m_busy; ///< progress bars that do not know how far they are
    mutable QBasicTimer m_tick;
};

/** The rows of a drop-down list are a menu's. */
bool inDropDown(const QWidget *widget);

}
