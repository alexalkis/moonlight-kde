// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

#include <QSettings>
#include <QStandardPaths>
#include <QVariantAnimation>
#include <algorithm>
#include <cmath>

namespace Moonlight
{

// Read the user's setting before the defaults installed by the global theme.
// Only called on a change of state, never on each frame of an animation.
inline int animationDuration(int ms)
{
    const auto files = QStandardPaths::locateAll(QStandardPaths::GenericConfigLocation, QStringLiteral("kdeglobals"));
    for (const auto &file : files) {
        const QSettings config(file, QSettings::IniFormat);
        bool ok;
        const qreal factor = config.value(QStringLiteral("KDE/AnimationDurationFactor")).toDouble(&ok);
        if (ok && std::isfinite(factor)) {
            return qRound(ms * std::clamp(factor, 0., 100.));
        }
    }
    return ms;
}

/** Start at the first state seen. On reversal, take off from the last frame painted. */
class Transition : public QVariantAnimation
{
public:
    Transition() { setEasingCurve(QEasingCurve::OutQuad); }

    qreal target() const { return m_target; }
    qreal value() const { return state() == Running ? currentValue().toReal() : m_target; }

    qreal to(qreal target, int ms)
    {
        if (target != m_target || (!ms && state() == Running)) {
            const qreal from = value();
            stop();
            m_target = target;
            if (ms && std::isfinite(from) && from != target) {
                const int time = animationDuration(ms);
                if (time > 0) {
                    setDuration(time);
                    setStartValue(from);
                    setEndValue(target);
                    start();
                }
            }
        }
        return value();
    }

private:
    qreal m_target = qQNaN();
};

}
