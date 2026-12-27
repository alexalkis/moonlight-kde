// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// Paper for QML windows. They fill their backgrounds with plain rectangles and ask no style about
// it, so this finds the rectangles that have a window's colour and lays the sheet on them, under
// whatever else they hold. It is a plugin of its own so that programs without QML do not load
// Qt Quick; style.cpp loads it when the first QML window comes up.

#include "palette.h"

#include <QImage>
#include <QPointer>
#include <QQuickItem>
#include <QQuickRenderControl>
#include <QQuickWidget>
#include <QQuickWindow>
#include <QSGGeometryNode>
#include <QSGTexture>
#include <QSGTextureMaterial>
#include <memory>

namespace Moonlight
{

class Watcher;

/** The paper on one rectangle: its first child. It has no size, so that a childrenRect does not
 *  see it; it paints as far as its parent reaches. */
class Paper : public QQuickItem
{
    Q_OBJECT

public:
    Paper(QQuickItem *on, Watcher *watcher);
    void follow(const QPointF &offset, qreal scale);

protected:
    QSGNode *updatePaintNode(QSGNode *old, UpdatePaintNodeData *) override;

private:
    QPointer<Watcher> m_watcher;
    QSizeF m_size;
    QRectF m_pixels; ///< where that is in the window, in screen pixels
};

/** Looks through one window before each of its frames, and has the tile for it. */
class Watcher : public QObject
{
    Q_OBJECT

public:
    explicit Watcher(QQuickWindow *window)
        : QObject(window)
        , m_window(window)
    {
        connect(window, &QQuickWindow::afterAnimating, this, &Watcher::look);
        // On the thread that draws, while its graphics context is still there.
        connect(window, &QQuickWindow::sceneGraphInvalidated, this, [this] { m_tile.reset(); }, Qt::DirectConnection);
        window->update();
    }

    QQuickWindow *window() const { return m_window; }

    /** Only while drawing. */
    QSGTexture *tile()
    {
        if (!m_tile) {
            static const QImage paper(QStringLiteral(":/moonlight-quick/paper.png"));
            m_tile.reset(m_window->createTextureFromImage(paper));
        }
        return m_tile.get();
    }

private:
    static bool isPaper(const QColor &c)
    {
        const QRgb rgb = c.rgba();
        return rgb == Palette::DUSK || rgb == Palette::RAISED || rgb == Palette::RAISED2;
    }

    static bool isA(const QObject *o, const char *name, const QMetaObject *&known)
    {
        for (auto *m = o->metaObject(); m; m = m->superClass()) {
            if (known ? m == known : qstrcmp(m->className(), name) == 0) {
                known = m;
                return true;
            }
        }
        return false;
    }

    static bool wantsPaper(const QQuickItem *item)
    {
        static const QMetaObject *rectangle = nullptr;
        return item->width() >= 100 && item->height() >= 24 && isA(item, "QQuickRectangle", rectangle)
            && isPaper(item->property("color").value<QColor>()) && item->property("radius").toReal() == 0;
    }

    void look()
    {
        if (m_window->rendererInterface()->graphicsApi() == QSGRendererInterface::Software) {
            return; // it cannot draw our node
        }
        m_scale = m_window->effectiveDevicePixelRatio();
        QPoint in; // a QQuickWidget is part of a larger window, and of its sheet
        QQuickRenderControl::renderWindowFor(m_window, &in);
        m_offset = QPointF(in) * m_scale;
        m_offset = m_offset.toPoint();
        visit(m_window->contentItem(), isPaper(m_window->color()));
    }

    void visit(QQuickItem *item, bool wanted)
    {
        static const QMetaObject *view = nullptr;
        Paper *paper = nullptr;
        const auto children = item->childItems();
        // What is in a list is read or pressed, and there can be a lot of it.
        const bool list = isA(item, "QQuickItemView", view);
        for (auto *child : children) {
            if (auto *p = qobject_cast<Paper *>(child)) {
                paper = p;
            } else if (!list && child->isVisible()) {
                visit(child, wantsPaper(child));
            }
        }
        if (wanted && !paper) {
            paper = new Paper(item, this);
            if (!children.isEmpty()) {
                paper->stackBefore(children.first());
            }
        }
        if (paper) {
            paper->setVisible(wanted);
            if (wanted) {
                paper->follow(m_offset, m_scale);
            }
        }
    }

    QQuickWindow *m_window;
    std::unique_ptr<QSGTexture> m_tile;
    QPointF m_offset;
    qreal m_scale = 1;
};

Paper::Paper(QQuickItem *on, Watcher *watcher)
    : QQuickItem(on)
    , m_watcher(watcher)
{
    setFlag(ItemHasContents);
}

void Paper::follow(const QPointF &offset, qreal scale)
{
    const QSizeF size = parentItem()->size();
    const QPointF from = mapToScene({}) * scale + offset;
    const QPointF to = mapToScene({size.width(), size.height()}) * scale + offset;
    const QRectF pixels(from, to);
    if (size != m_size || pixels != m_pixels) {
        m_size = size, m_pixels = pixels;
        update();
    }
}

QSGNode *Paper::updatePaintNode(QSGNode *old, UpdatePaintNodeData *)
{
    auto *node = static_cast<QSGGeometryNode *>(old);
    // The tile belongs to a window, and QML can move an item to another one.
    QSGTexture *tile = m_watcher && m_watcher->window() == window() && !m_size.isEmpty() ? m_watcher->tile() : nullptr;
    if (!tile) {
        delete node;
        return nullptr;
    }
    if (!node) {
        node = new QSGGeometryNode;
        node->setGeometry(new QSGGeometry(QSGGeometry::defaultAttributes_TexturedPoint2D(), 4));
        node->setMaterial(new QSGTextureMaterial);
        node->setFlags(QSGNode::OwnsGeometry | QSGNode::OwnsMaterial);
    }
    auto *material = static_cast<QSGTextureMaterial *>(node->material());
    material->setTexture(tile);
    material->setFiltering(QSGTexture::Nearest);
    material->setHorizontalWrapMode(QSGTexture::Repeat);
    material->setVerticalWrapMode(QSGTexture::Repeat);
    material->setFlag(QSGMaterial::Blending);
    const QSizeF n = tile->textureSize();
    QSGGeometry::updateTexturedRectGeometry(node->geometry(), QRectF(QPointF(), m_size),
                                            QRectF(m_pixels.x() / n.width(), m_pixels.y() / n.height(),
                                                   m_pixels.width() / n.width(), m_pixels.height() / n.height()));
    node->markDirty(QSGNode::DirtyGeometry | QSGNode::DirtyMaterial);
    return node;
}

class QuickPaper : public QObject
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID "moonlight.quickpaper")

public:
    /** A QQuickWindow or a QQuickWidget. */
    Q_INVOKABLE void watch(QObject *object)
    {
        auto *widget = qobject_cast<QQuickWidget *>(object);
        auto *window = widget ? widget->quickWindow() : qobject_cast<QQuickWindow *>(object);
        if (window && !window->findChild<Watcher *>(Qt::FindDirectChildrenOnly)) {
            new Watcher(window);
        }
    }
};

}

#include "quickpaper.moc"
