#include "decoration.h"
#include "button.h"
#include "palette.h"

#include <KDecoration3/DecoratedWindow>
#include <KDecoration3/DecorationSettings>
#include <KDecoration3/DecorationShadow>
#include <KDecoration3/ScaleHelpers>
#include <KPluginFactory>
#include <QPainter>
#include <QPainterPath>
#include <cmath>
#include <vector>

K_PLUGIN_FACTORY_WITH_JSON(MoonlightFactory, "moonlight.json", registerPlugin<Moonlight::Decoration>();)

namespace Moonlight
{

using KDecoration3::DecorationButtonType;

static constexpr qreal Radius = 12;
static constexpr qreal ButtonInset = 10; // from the frame to the nearest button's box
static constexpr qreal TextInset = 16;

// ---- Shadow: down and to the left, away from the moon -------------------------------

struct Cast {
    QPointF offset;
    qreal sigma;
    qreal alpha;
};
static constexpr Cast Casts[] = {{{-3, 5}, 6, .42}, {{-18, 32}, 36, .58}};
static const QMarginsF Padding(108, 60, 72, 122); // three sigma, give or take the offset
static constexpr int Box = 340;                   // the window that casts it; its middle is stretched

static std::vector<float> castBy(const Cast &cast, QSize size, const QRectF &box)
{
    QImage mask(size, QImage::Format_Grayscale8);
    mask.fill(0);
    {
        QPainter p(&mask);
        p.setRenderHint(QPainter::Antialiasing);
        p.setPen(Qt::NoPen);
        p.setBrush(Qt::white);
        p.drawRoundedRect(box.translated(cast.offset), Radius, Radius);
    }
    const int w = size.width(), h = size.height(), reach = std::ceil(3 * cast.sigma);
    std::vector<float> kernel(2 * reach + 1), a(w * h), b(w * h);
    float sum = 0;
    for (int i = -reach; i <= reach; ++i) {
        sum += kernel[i + reach] = std::exp(-i * i / (2 * cast.sigma * cast.sigma));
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

static std::shared_ptr<KDecoration3::DecorationShadow> moonShadow()
{
    static std::weak_ptr<KDecoration3::DecorationShadow> shared;
    if (auto shadow = shared.lock()) {
        return shadow;
    }
    const QSize size(Box + Padding.left() + Padding.right(), Box + Padding.top() + Padding.bottom());
    const QRectF box(Padding.left(), Padding.top(), Box, Box);
    const auto near = castBy(Casts[0], size, box);
    const auto far = castBy(Casts[1], size, box);

    QImage image(size, QImage::Format_ARGB32_Premultiplied);
    const QColor shade(Palette::SHADE);
    for (int y = 0; y < size.height(); ++y) {
        auto *line = reinterpret_cast<QRgb *>(image.scanLine(y));
        for (int x = 0; x < size.width(); ++x) {
            const int i = y * size.width() + x;
            const qreal alpha = 1 - (1 - near[i] * Casts[0].alpha) * (1 - far[i] * Casts[1].alpha);
            line[x] = qPremultiply(qRgba(shade.red(), shade.green(), shade.blue(), std::lround(alpha * 255)));
        }
    }
    {
        // Nothing under the window itself, or a see-through one would look dirty.
        QPainter p(&image);
        p.setRenderHint(QPainter::Antialiasing);
        p.setCompositionMode(QPainter::CompositionMode_DestinationOut);
        p.setPen(Qt::NoPen);
        p.setBrush(Qt::black);
        p.drawRoundedRect(box.adjusted(1, 1, -1, -1), Radius, Radius);
    }

    auto shadow = std::make_shared<KDecoration3::DecorationShadow>();
    shadow->setPadding(Padding);
    shadow->setInnerShadowRect(QRectF(box.center(), QSizeF(1, 1)));
    shadow->setShadow(image);
    shared = shadow;
    return shadow;
}

static QPainterPath rounded(const QRectF &f, qreal tl, qreal tr, qreal br, qreal bl)
{
    // The lines are for corners that are square: Qt skips an arc of no size.
    QPainterPath p(QPointF(f.left() + tl, f.top()));
    p.lineTo(f.right() - tr, f.top());
    p.arcTo(f.right() - 2 * tr, f.top(), 2 * tr, 2 * tr, 90, -90);
    p.lineTo(f.right(), f.bottom() - br);
    p.arcTo(f.right() - 2 * br, f.bottom() - 2 * br, 2 * br, 2 * br, 0, -90);
    p.lineTo(f.left() + bl, f.bottom());
    p.arcTo(f.left(), f.bottom() - 2 * bl, 2 * bl, 2 * bl, -90, -90);
    p.lineTo(f.left(), f.top() + tl);
    p.arcTo(f.left(), f.top(), 2 * tl, 2 * tl, 180, -90);
    p.closeSubpath();
    return p;
}

// ---- Decoration ---------------------------------------------------------------------

Decoration::Decoration(QObject *parent, const QVariantList &args)
    : KDecoration3::Decoration(parent, args)
{
}

bool Decoration::init()
{
    using Window = KDecoration3::DecoratedWindow;
    using Settings = KDecoration3::DecorationSettings;
    using Group = KDecoration3::DecorationButtonGroup;

    const auto make = [](DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent) {
        auto *button = new Button(type, decoration, parent);
        button->setGeometry(QRectF(0, 0, Button::Width, static_cast<Decoration *>(decoration)->titleHeight()));
        return button;
    };
    m_left = std::make_unique<Group>(Group::Position::Left, this, make);
    m_right = std::make_unique<Group>(Group::Position::Right, this, make);

    const auto relayout = [this] { layout(); };
    const auto repaint = [this] { update(); };
    auto *w = window();
    connect(w, &Window::sizeChanged, this, relayout);
    connect(w, &Window::maximizedChanged, this, relayout);
    connect(w, &Window::adjacentScreenEdgesChanged, this, relayout);
    connect(w, &Window::shadedChanged, this, relayout);
    connect(w, &Window::nextScaleChanged, this, relayout);
    connect(w, &Window::activeChanged, this, repaint);
    connect(w, &Window::captionChanged, this, repaint);
    connect(settings().get(), &Settings::reconfigured, this, relayout);
    connect(settings().get(), &Settings::fontChanged, this, relayout);
    connect(m_left.get(), &Group::geometryChanged, this, repaint);
    // A button that comes or goes moves the ones to its left.
    connect(m_right.get(), &Group::geometryChanged, this, [this] {
        placeButtons();
        update();
    });

    layout();
    return true;
}

qreal Decoration::titleHeight() const
{
    return std::max(38., std::ceil(settings()->fontMetrics().height()) + 14);
}

void Decoration::layout()
{
    const auto *w = window();
    const qreal scale = w->nextScale();
    // One logical pixel of edge, in whole screen pixels. None where the screen ends.
    const qreal line = std::max(1., std::round(scale)) / scale;
    const bool maximized = w->isMaximized();
    const Qt::Edges at = maximized ? Qt::Edges(Qt::LeftEdge | Qt::RightEdge | Qt::TopEdge | Qt::BottomEdge)
                                   : w->adjacentScreenEdges();
    const auto edge = [&](Qt::Edge e) { return at.testFlag(e) ? 0. : line; };
    const auto corner = [&](Qt::Edge a, Qt::Edge b) { return at.testFlag(a) || at.testFlag(b) ? 0. : Radius; };

    const QMarginsF borders(edge(Qt::LeftEdge),
                            edge(Qt::TopEdge) + KDecoration3::snapToPixelGrid(titleHeight(), scale),
                            edge(Qt::RightEdge),
                            w->isShaded() ? 0 : edge(Qt::BottomEdge));
    const KDecoration3::BorderRadius radius(corner(Qt::TopEdge, Qt::LeftEdge),
                                            corner(Qt::TopEdge, Qt::RightEdge),
                                            corner(Qt::BottomEdge, Qt::RightEdge),
                                            corner(Qt::BottomEdge, Qt::LeftEdge));
    setState([&](KDecoration3::DecorationState *state) {
        state->setBorders(borders);
        state->setBorderRadius(radius);
    });

    const qreal grab = settings()->largeSpacing();
    const auto reach = [&](Qt::Edge e) { return at.testFlag(e) ? 0. : grab; };
    setResizeOnlyBorders(QMarginsF(reach(Qt::LeftEdge), 0, reach(Qt::RightEdge), reach(Qt::BottomEdge)));
    setTitleBar(QRectF(0, 0, w->width() + borders.left() + borders.right(), borders.top()));
    setShadow(maximized ? nullptr : moonShadow());
    placeButtons();
    update();
}

void Decoration::placeButtons()
{
    // In a maximised window the corner of the screen presses the last button.
    const bool maximized = window()->isMaximized();
    const qreal width = window()->width() + borderLeft() + borderRight();
    // On whole screen pixels, so that each is drawn as sharp as the next.
    const qreal scale = window()->nextScale();
    const auto snap = [scale](qreal v) { return KDecoration3::snapToPixelGrid(v, scale); };
    const qreal height = snap(titleHeight());
    const qreal gap = snap(ButtonInset);
    const auto prepare = [&](KDecoration3::DecorationButtonGroup *group, bool right) {
        const auto buttons = group->buttons();
        for (auto *button : buttons) {
            const bool last = maximized && button == (right ? buttons.last() : buttons.first());
            const QMarginsF extra = !last ? QMarginsF() : right ? QMarginsF(0, 0, gap, 0) : QMarginsF(gap, 0, 0, 0);
            static_cast<Button *>(button)->setMargins(extra);
            const QSizeF size = QSizeF(snap(Button::Width), height).grownBy(extra);
            if (button->size() != size) {
                button->setGeometry(QRectF(button->geometry().topLeft(), size));
            }
        }
    };
    const QSignalBlocker quietLeft(m_left.get()), quietRight(m_right.get());
    prepare(m_left.get(), false);
    prepare(m_right.get(), true);
    const qreal top = borderTop() - height;
    const qreal inset = maximized ? 0 : gap;
    m_left->setPos(QPointF(inset, top));
    m_right->setPos(QPointF(snap(width - inset - m_right->geometry().width()), top));
}

void Decoration::paint(QPainter *painter, const QRectF &repaintArea)
{
    const QRectF frame = rect();
    painter->save();
    painter->setClipRect(repaintArea, Qt::IntersectClip);

    // KWin rounds the bottom corners, on the window's content. The top ones are ours.
    const QRectF bar(0, 0, frame.width(), borderTop());
    const QPainterPath shape = rounded(bar, borderRadius().topLeft(), borderRadius().topRight(), 0, 0);
    painter->setRenderHint(QPainter::Antialiasing);
    if (window()->isActive()) {
        QLinearGradient moonlit(bar.topLeft(), bar.bottomLeft());
        moonlit.setColorAt(0, QColor(Palette::RAISED));
        moonlit.setColorAt(1, QColor(Palette::RAISED2));
        painter->fillPath(shape, moonlit);
    } else {
        painter->fillPath(shape, QColor(Palette::DUSK));
    }

    // One pixel of paper to one of the screen, whatever the scale, or it blurs.
    static const QImage paper(QStringLiteral(":/moonlight/paper.png"));
    const qreal scale = painter->device()->devicePixelRatio();
    QBrush sheet(paper);
    sheet.setTransform(QTransform::fromScale(1 / scale, 1 / scale));
    painter->fillPath(shape, sheet);

    if (!window()->isMaximized()) {
        paintEdge(painter, frame);
    }
    paintTitle(painter);
    m_left->paint(painter, repaintArea);
    m_right->paint(painter, repaintArea);
    painter->restore();
}

void Decoration::paintEdge(QPainter *painter, const QRectF &frame) const
{
    const auto r = borderRadius();
    const qreal line = std::max({borderLeft(), borderRight(), borderBottom()});
    const auto less = [&](qreal corner) { return std::max(0., corner - line); };
    const bool top = !window()->adjacentScreenEdges().testFlag(Qt::TopEdge);
    const QPainterPath outer = rounded(frame, r.topLeft(), r.topRight(), r.bottomRight(), r.bottomLeft());
    const QPainterPath inner = rounded(frame.adjusted(borderLeft(), top ? line : 0, -borderRight(), -borderBottom()),
                                       less(r.topLeft()), less(r.topRight()), less(r.bottomRight()), less(r.bottomLeft()));

    // From the upper right to the lower left, as a CSS gradient of 222 degrees.
    const qreal angle = 222 * M_PI / 180;
    const QPointF away(std::sin(angle), -std::cos(angle));
    const qreal half = (std::abs(frame.width() * away.x()) + std::abs(frame.height() * away.y())) / 2;
    QLinearGradient moon(frame.center() - away * half, frame.center() + away * half);
    for (const auto &stop : Palette::EDGE) {
        moon.setColorAt(stop.at, QColor(stop.colour));
    }
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing);
    painter->fillPath(outer.subtracted(inner), moon);
    painter->restore();
}

void Decoration::paintTitle(QPainter *painter) const
{
    const auto end = [](qreal buttons, qreal text) { return buttons > 0 ? buttons + 8 : text; };
    const qreal left = end(m_left->geometry().width() > 0 ? m_left->geometry().right() : 0, TextInset);
    const qreal right = end(m_right->geometry().width() > 0 ? rect().width() - m_right->geometry().left() : 0, TextInset);
    const QRectF room(left, borderTop() - titleHeight(), rect().width() - left - right, titleHeight());
    if (room.width() < 1) {
        return;
    }
    const bool active = window()->isActive();
    QFont font = settings()->font();
    if (active) {
        font.setWeight(QFont::DemiBold);
    }
    painter->setFont(font);
    painter->setPen(QColor(active ? Palette::INK : Palette::INK_DIM));
    const QString text = QFontMetricsF(font).elidedText(window()->caption(), Qt::ElideRight, room.width());
    painter->drawText(room, Qt::AlignLeft | Qt::AlignVCenter | Qt::TextSingleLine, text);
}

}

#include "decoration.moc"
#include "moc_decoration.cpp"
