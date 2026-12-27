// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// The shadow of a window frame or a popup: down and to the left, away from the moon.

#include "palette.h"

#include <QColor>
#include <QImage>
#include <QMargins>
#include <QPainter>
#include <cmath>
#include <vector>

namespace Moonlight::Shadow
{

struct Part {
    QPointF offset;
    qreal sigma;
    qreal alpha;
};
struct Kind {
    std::vector<Part> parts;
    QMargins padding; ///< how far it reaches: three sigma, give or take the offset
};
inline const Kind Far{{{{-3, 5}, 6, .42}, {{-18, 32}, 36, .58}}, {108, 60, 72, 122}};
inline const Kind Near{{{{-3, 5}, 6, .5}}, {21, 13, 15, 23}}; // under small things

inline std::vector<float> blurred(const Part &part, QSize size, const QRectF &box, qreal radius)
{
    QImage mask(size, QImage::Format_Grayscale8);
    mask.fill(0);
    {
        QPainter p(&mask);
        p.setRenderHint(QPainter::Antialiasing);
        p.setPen(Qt::NoPen);
        p.setBrush(Qt::white);
        p.drawRoundedRect(box.translated(part.offset), radius, radius);
    }
    const int w = size.width(), h = size.height(), reach = std::ceil(3 * part.sigma);
    std::vector<float> kernel(2 * reach + 1), a(w * h), b(w * h);
    float sum = 0;
    for (int i = -reach; i <= reach; ++i) {
        sum += kernel[i + reach] = std::exp(-i * i / (2 * part.sigma * part.sigma));
    }
    for (float &k : kernel) {
        k /= sum;
    }
    for (int y = 0; y < h; ++y) {
        const uchar *line = mask.constScanLine(y);
        for (int x = 0; x < w; ++x) {
            float v = 0;
            for (int i = std::max(-reach, -x); i <= std::min(reach, w - 1 - x); ++i) {
                v += kernel[i + reach] * line[x + i];
            }
            a[y * w + x] = v / 255;
        }
    }
    for (int y = 0; y < h; ++y) {
        for (int i = std::max(-reach, -y); i <= std::min(reach, h - 1 - y); ++i) {
            const float k = kernel[i + reach];
            for (int x = 0; x < w; ++x) {
                b[y * w + x] += k * a[(y + i) * w + x];
            }
        }
    }
    return b;
}

/** The shadow of a square with sides of box, with its padding round it. */
inline QImage cast(const Kind &kind, int box, qreal radius)
{
    const QMargins &pad = kind.padding;
    const QRectF at(pad.left(), pad.top(), box, box);
    QImage image(box + pad.left() + pad.right(), box + pad.top() + pad.bottom(), QImage::Format_ARGB32_Premultiplied);
    std::vector<float> clear(image.width() * image.height(), 1);
    for (const Part &part : kind.parts) {
        const auto dark = blurred(part, image.size(), at, radius);
        for (size_t i = 0; i < clear.size(); ++i) {
            clear[i] *= 1 - dark[i] * part.alpha;
        }
    }
    const QColor shade(Palette::SHADE);
    for (int y = 0; y < image.height(); ++y) {
        auto *line = reinterpret_cast<QRgb *>(image.scanLine(y));
        for (int x = 0; x < image.width(); ++x) {
            const int alpha = std::lround((1 - clear[y * image.width() + x]) * 255);
            line[x] = qPremultiply(qRgba(shade.red(), shade.green(), shade.blue(), alpha));
        }
    }
    // Nothing under the window itself, or a see-through one would look dirty.
    QPainter p(&image);
    p.setRenderHint(QPainter::Antialiasing);
    p.setCompositionMode(QPainter::CompositionMode_DestinationOut);
    p.setPen(Qt::NoPen);
    p.setBrush(Qt::black);
    p.drawRoundedRect(at.adjusted(1, 1, -1, -1), radius, radius);
    return image;
}

}
