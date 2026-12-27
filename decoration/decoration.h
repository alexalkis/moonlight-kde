// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

#include <KDecoration3/Decoration>
#include <KDecoration3/DecorationButtonGroup>
#include <QVariantList>
#include <memory>

namespace Moonlight
{

class Decoration : public KDecoration3::Decoration
{
    Q_OBJECT

public:
    explicit Decoration(QObject *parent = nullptr, const QVariantList &args = {});

    bool init() override;
    void paint(QPainter *painter, const QRectF &repaintArea) override;

    qreal titleHeight() const;

private:
    void layout();
    void placeButtons();
    void paintEdge(QPainter *painter, const QRectF &frame) const;
    void paintTitle(QPainter *painter) const;

    std::unique_ptr<KDecoration3::DecorationButtonGroup> m_left;
    std::unique_ptr<KDecoration3::DecorationButtonGroup> m_right;
};

}
