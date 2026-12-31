// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
#include "style.h"
#include "../shared/shadow.h"

#include <KWindowShadow>
#include <QAbstractItemView>
#include <QAbstractScrollArea>
#include <QApplication>
#include <QCheckBox>
#include <QComboBox>
#include <QDial>
#include <QDialog>
#include <QDialogButtonBox>
#include <QDockWidget>
#include <QFormLayout>
#include <QGroupBox>
#include <QKeyEvent>
#include <QLineEdit>
#include <QListView>
#include <QMainWindow>
#include <QMenu>
#include <QMenuBar>
#include <QPainter>
#include <QPlatformSurfaceEvent>
#include <QPluginLoader>
#include <QProgressBar>
#include <QPushButton>
#include <QRadioButton>
#include <QScrollBar>
#include <QSettings>
#include <QSlider>
#include <QSpinBox>
#include <QSplitterHandle>
#include <QStandardPaths>
#include <QStatusBar>
#include <QStyleOption>
#include <QTabBar>
#include <QToolBar>
#include <QToolButton>
#include <QTreeView>
#include <QWindow>
#include <cmath>

namespace Moonlight
{

static constexpr int Pad = 12;     // from a field's or a button's edge to its text
static constexpr int Arrow = 28;   // the part of a drop-down list or a spin box with the arrow
static constexpr int Mark = 18;    // a tick box
static constexpr int PopupRadius = 10;
static constexpr int SidebarInset = 6;
static constexpr int MenuPadding = 16; // above and below the text together

static int lineHeight(const QStyleOption *o)
{
    return o ? o->fontMetrics.height() : QFontMetrics(QApplication::font()).height();
}

/** Buttons, fields and drop-down lists are all this high, so that a row of them is even. */
static int controlHeight(const QStyleOption *o)
{
    return std::max(32, lineHeight(o) + 14);
}

bool inDropDown(const QWidget *w)
{
    for (int i = 0; w && i < 3; ++i, w = w->parentWidget()) {
        if (w->inherits("QComboBoxPrivateContainer")) {
            return true;
        }
    }
    return false;
}

static bool isTip(const QWidget *w)
{
    return w->inherits("QTipLabel");
}

static bool isPopup(const QWidget *w)
{
    return qobject_cast<const QMenu *>(w) || w->inherits("QComboBoxPrivateContainer") || isTip(w);
}

/** A window with a frame round it, or something that is painted like one. */
static bool isSheet(const QWidget *w)
{
    const auto type = w->windowType();
    return w->isWindow() && (type == Qt::Window || type == Qt::Dialog || type == Qt::Tool || type == Qt::Sheet)
        && !w->testAttribute(Qt::WA_TranslucentBackground) && !w->testAttribute(Qt::WA_NoSystemBackground)
        && !w->testAttribute(Qt::WA_OpaquePaintEvent);
}

static void castShadow(QWindow *window, const Shadow::Kind &kind)
{
    // KWin takes the tiles' pixels for logical ones, at any scale.
    const auto cut = [](const Shadow::Kind &kind) {
        const int inner = &kind == &Shadow::Far ? 130 : 12; // how much of the popup's own length a corner takes in
        const QImage all = Shadow::cast(kind, 2 * inner + 1, PopupRadius);
        const int xs[] = {0, kind.padding.left() + inner, kind.padding.left() + inner + 1, all.width()};
        const int ys[] = {0, kind.padding.top() + inner, kind.padding.top() + inner + 1, all.height()};
        QList<KWindowShadowTile::Ptr> out;
        for (int j = 0; j < 3; ++j) {
            for (int i = 0; i < 3; ++i) {
                auto tile = KWindowShadowTile::Ptr::create();
                tile->setImage(all.copy(xs[i], ys[j], xs[i + 1] - xs[i], ys[j + 1] - ys[j]));
                out << tile;
            }
        }
        return out;
    };
    static const auto far = cut(Shadow::Far), near = cut(Shadow::Near);
    const auto &tiles = &kind == &Shadow::Far ? far : near;

    auto *shadow = window->findChild<KWindowShadow *>(QString(), Qt::FindDirectChildrenOnly);
    if (!shadow) {
        shadow = new KWindowShadow(window);
    }
    if (shadow->isCreated()) {
        shadow->destroy();
    }
    shadow->setTopLeftTile(tiles[0]);
    shadow->setTopTile(tiles[1]);
    shadow->setTopRightTile(tiles[2]);
    shadow->setLeftTile(tiles[3]);
    shadow->setRightTile(tiles[5]);
    shadow->setBottomLeftTile(tiles[6]);
    shadow->setBottomTile(tiles[7]);
    shadow->setBottomRightTile(tiles[8]);
    shadow->setPadding(kind.padding);
    shadow->setWindow(window);
    shadow->create();
}

/** What is filled with the window's colour is see-through instead, so that the window's paper
 *  shows. It also has to be: Qt scrolls what is opaque by moving its pixels, paper and all. */
static void letPaperThrough(QAbstractScrollArea *area)
{
    QWidget *view = area->viewport();
    if (!view || !view->styleSheet().isEmpty()) {
        return;
    }
    if (inDropDown(area)) { // a menu by another name
        view->setAutoFillBackground(false);
        return;
    }
    if (view->backgroundRole() != QPalette::Window) {
        return;
    }
    view->setAutoFillBackground(false);
    for (auto *child : view->findChildren<QWidget *>(Qt::FindDirectChildrenOnly)) {
        if (child->backgroundRole() == QPalette::Window && !child->testAttribute(Qt::WA_SetPalette)) {
            child->setAutoFillBackground(false);
        }
    }
}

/** Paper for a QML window, or a widget with QML in it: quickpaper.cpp. To do without:
 *  kwriteconfig6 --file moonlightrc --group Style --key QmlPaper false */
static void layQuickPaper(QObject *object)
{
    static QObject *const layer = [] () -> QObject * {
        const QSettings settings(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + QStringLiteral("/moonlightrc"),
                                 QSettings::IniFormat);
        if (!settings.value(QStringLiteral("Style/QmlPaper"), true).toBool()
            || QCoreApplication::applicationName().startsWith(QLatin1String("kwin"))) {
            return nullptr;
        }
        return QPluginLoader(QStringLiteral("moonlight/quickpaper")).instance();
    }();
    if (layer) {
        QMetaObject::invokeMethod(layer, "watch", Qt::DirectConnection, Q_ARG(QObject *, object));
    }
}

/** With a frame round it. The panel, the desktop and popups are the Plasma style's. */
static bool isQuickSheet(QObject *object)
{
    const auto *window = static_cast<QWindow *>(object);
    return (window->type() == Qt::Window || window->type() == Qt::Dialog) && !(window->flags() & Qt::FramelessWindowHint)
        && window->inherits("QQuickWindow") && !window->inherits("PlasmaQuick::ContainmentView");
}

// ---- Behaviour ----------------------------------------------------------------------

Style::Style()
    : m_capacityBar(newControlElement(QStringLiteral("CE_CapacityBar")))
{
    setObjectName(QStringLiteral("moonlight"));
}

void Style::polish(QPalette &palette)
{
    // A selection is a tint and a lit name. Applications that paint their own rows take both
    // colours from here.
    if (Look(palette).native) {
        palette.setColor(QPalette::Highlight, mix(QColor(Palette::NIGHT), QColor(Palette::LAMP), Palette::TINT_TEXT));
        palette.setColor(QPalette::HighlightedText, QColor(Palette::LIT));
        palette.setColor(QPalette::Accent, QColor(Palette::LAMP));
        for (const auto role : {QPalette::WindowText, QPalette::Text, QPalette::ButtonText}) {
            palette.setColor(QPalette::Disabled, role, QColor(Palette::OFF));
        }
    }
}

void Style::polish(QApplication *application)
{
    KStyle::polish(application);
    application->installEventFilter(this);
    m_everywhere = true;
}

void Style::unpolish(QApplication *application)
{
    application->removeEventFilter(this);
    m_everywhere = false;
    KStyle::unpolish(application);
}

/** The application's filter sees what happens to every widget, and a second one would do it all
 *  twice. But this can be the style of one widget only, in an application that has another. */
void Style::watch(QWidget *w)
{
    if (!m_everywhere) {
        w->installEventFilter(this);
    }
}

void Style::polish(QWidget *w)
{
    KStyle::polish(w);

    if (w->inherits("QQuickWidget")) {
        layQuickPaper(w);
        return;
    }
    if (qobject_cast<QAbstractButton *>(w) || qobject_cast<QComboBox *>(w) || qobject_cast<QAbstractSpinBox *>(w)
        || qobject_cast<QAbstractSlider *>(w) || qobject_cast<QLineEdit *>(w) || qobject_cast<QTabBar *>(w)
        || qobject_cast<QSplitterHandle *>(w) || qobject_cast<QGroupBox *>(w)) {
        w->setAttribute(Qt::WA_Hover);
    }

    if (isPopup(w)) {
        w->setAttribute(Qt::WA_TranslucentBackground);
        watch(w);
    } else if (isSheet(w)) {
        w->setAttribute(Qt::WA_StyledBackground);
        watch(w);
    } else if (qobject_cast<QToolBar *>(w) || qobject_cast<QMenuBar *>(w) || qobject_cast<QStatusBar *>(w)) {
        w->setAutoFillBackground(false);
        watch(w);
    } else if (auto *area = qobject_cast<QAbstractScrollArea *>(w)) {
        area->viewport()->setAttribute(Qt::WA_Hover);
        watch(w);
        // Dolphin's Places delegate positions both the headings and the icons itself.
        // Give the whole view a gutter, including the scrollbar, in its dock.
        if (w->inherits("KFilePlacesView")) {
            if (auto *dock = qobject_cast<QDockWidget *>(w->parentWidget()); dock && dock->contentsMargins().isNull()) {
                dock->setContentsMargins(SidebarInset, 0, SidebarInset, 0);
                dock->setProperty("_moonlightPlacesInset", true);
            }
        }
        if (w->inherits("KItemListContainer")) {
            // Dolphin lays the accent colour over the view itself, at 32% behind a file that is
            // selected and whole round the current one. With this one that is a tint, and a dim edge.
            if (Look(w->palette()).native) {
                QPalette own;
                own.setColor(QPalette::Accent, mix(QColor(Palette::NIGHT), QColor(Palette::LAMP), Palette::TINT / .32));
                w->setPalette(own);
            }
            if (area->frameShape() == QFrame::NoFrame && w->parentWidget() && w->parentWidget()->inherits("Panel")) {
                area->viewport()->setBackgroundRole(QPalette::Window);
                area->viewport()->setForegroundRole(QPalette::WindowText);
            }
        }
        if (w->inherits("KDEPrivate::KPageListView")) {
            QFont font = w->font(); // it asks for bold
            font.setBold(false);
            w->setFont(font);
            area->viewport()->setBackgroundRole(QPalette::Window); // a sidebar, not a list of things to read
            area->viewport()->setForegroundRole(QPalette::WindowText);
        }
        letPaperThrough(area);
    } else if (auto *button = qobject_cast<QPushButton *>(w)) {
        // Only the buttons at a dialog's foot take turns being the one that Enter presses. As in Breeze,
        // and as there it is said outright: this button may not have been put in its dialog yet.
        bool dialog = false;
        for (const auto *p = w->parentWidget(); p && !dialog; p = p->isWindow() ? nullptr : p->parentWidget()) {
            dialog = qobject_cast<const QDialog *>(p);
        }
        button->setAutoDefault(button->autoDefault() && (!dialog || qobject_cast<QDialogButtonBox *>(w->parentWidget())));
    } else if (qobject_cast<QToolButton *>(w)) {
        if (static_cast<QToolButton *>(w)->autoRaise()) {
            w->setBackgroundRole(QPalette::NoRole);
            w->setForegroundRole(QPalette::WindowText);
        }
    } else if (w->autoFillBackground() && w->backgroundRole() == QPalette::Window) {
        w->setAttribute(Qt::WA_StyledBackground); // painted again in drawWindow(), with paper
    }
    if (qobject_cast<QScrollBar *>(w)) {
        w->setAttribute(Qt::WA_OpaquePaintEvent, false);
    }
}

void Style::unpolish(QWidget *w)
{
    m_motion.remove(w);
    w->removeEventFilter(this);
    if (qobject_cast<QDockWidget *>(w) && w->property("_moonlightPlacesInset").toBool()) {
        if (w->contentsMargins() == QMargins(SidebarInset, 0, SidebarInset, 0)) {
            w->setContentsMargins(0, 0, 0, 0);
        }
        w->setProperty("_moonlightPlacesInset", QVariant());
    }
    if (isPopup(w)) {
        w->setAttribute(Qt::WA_TranslucentBackground, false);
    }
    if (w->inherits("KItemListContainer")) {
        w->setPalette(QPalette());
    }
    KStyle::unpolish(w);
}

bool Style::eventFilter(QObject *object, QEvent *event)
{
    if (object == qApp) {
        return false;
    }
    const auto type = event->type();
    if (type == QEvent::KeyPress || type == QEvent::KeyRelease || type == QEvent::ApplicationDeactivate || type == QEvent::WindowDeactivate) {
        const bool alt = type == QEvent::KeyPress ? static_cast<QKeyEvent *>(event)->key() == Qt::Key_Alt || m_alt : false;
        const bool over = type != QEvent::KeyRelease || static_cast<QKeyEvent *>(event)->key() == Qt::Key_Alt;
        if (over && alt != m_alt) {
            m_alt = alt;
            for (auto *window : QApplication::topLevelWidgets()) {
                if (window->isVisible()) {
                    window->update();
                    for (auto *child : window->findChildren<QWidget *>()) {
                        child->update();
                    }
                }
            }
        }
    }
    if (type == QEvent::Show && object->isWindowType() && isQuickSheet(object)) {
        layQuickPaper(object);
    }
    if (!object->isWidgetType()) {
        return false;
    }
    auto *w = static_cast<QWidget *>(object);

    switch (type) {
    case QEvent::Hide:
        m_motion.remove(w); // changes made while hidden start in their final state
        break;
    case QEvent::Show:
        if (auto *area = qobject_cast<QAbstractScrollArea *>(w)) {
            letPaperThrough(area); // its contents may have come after it was polished
        }
        [[fallthrough]];
    case QEvent::PlatformSurface:
        if (w->isWindow() && isPopup(w) && w->windowHandle()
            && (type == QEvent::Show
                || static_cast<QPlatformSurfaceEvent *>(event)->surfaceEventType() == QPlatformSurfaceEvent::SurfaceCreated)) {
            castShadow(w->windowHandle(), isTip(w) ? Shadow::Near : Shadow::Far);
        }
        break;
    case QEvent::WindowActivate:
    case QEvent::WindowDeactivate:
        if (w->isWindow() && w->testAttribute(Qt::WA_StyledBackground)) {
            w->update(); // the toolbar goes on from a title bar that has just changed
        }
        break;
    case QEvent::Paint:
        if (w->inherits("QComboBoxPrivateContainer")) {
            QPainter p(w);
            drawPopup(&p, w->rect(), w->palette(), false);
        } else if (auto *area = qobject_cast<QAbstractScrollArea *>(w); area && area->viewport()->autoFillBackground()) {
            // Behind the scrollbars it is still the view.
            QPainter p(w);
            for (const char *name : {"qt_scrollarea_vcontainer", "qt_scrollarea_hcontainer"}) {
                if (auto *bar = w->findChild<QWidget *>(QLatin1String(name), Qt::FindDirectChildrenOnly); bar && bar->isVisible()) {
                    p.fillRect(bar->geometry(), area->viewport()->palette().brush(area->viewport()->backgroundRole()));
                }
            }
        }
        break;

    // A window can be moved by its bars.
    case QEvent::MouseButtonPress: {
        const auto *mouse = static_cast<QMouseEvent *>(event);
        const auto *menus = qobject_cast<QMenuBar *>(w);
        const bool bar = qobject_cast<QToolBar *>(w) ? !static_cast<QToolBar *>(w)->isMovable() && !static_cast<QToolBar *>(w)->isFloating()
                                                     : menus && !menus->actionAt(mouse->position().toPoint());
        if (bar && mouse->button() == Qt::LeftButton) {
            m_drag = w;
            m_dragFrom = mouse->position().toPoint();
        }
        break;
    }
    case QEvent::MouseMove:
        if (m_drag == w
            && (static_cast<QMouseEvent *>(event)->position().toPoint() - m_dragFrom).manhattanLength() >= QApplication::startDragDistance()) {
            m_drag = nullptr;
            if (auto *window = w->window()->windowHandle()) {
                window->startSystemMove();
                return true;
            }
        }
        break;
    case QEvent::MouseButtonRelease:
        m_drag = nullptr;
        break;
    default:
        break;
    }
    return false;
}

void Style::timerEvent(QTimerEvent *event)
{
    if (event->timerId() != m_tick.timerId()) {
        return KStyle::timerEvent(event);
    }
    // Whoever is still busy asks for the next step when it paints this one.
    const auto busy = std::exchange(m_busy, {});
    for (const auto &object : busy) {
        if (object) {
            QEvent step(QEvent::StyleAnimationUpdate);
            QCoreApplication::sendEvent(object, &step);
        }
    }
    if (busy.isEmpty()) {
        m_tick.stop();
    }
}

int Style::mnemonics(const QStyleOption *option, const QWidget *widget) const
{
    return styleHint(SH_UnderlineShortcut, option, widget, nullptr) ? Qt::TextShowMnemonic : Qt::TextHideMnemonic;
}

int Style::styleHint(StyleHint hint, const QStyleOption *option, const QWidget *widget, QStyleHintReturn *back) const
{
    switch (hint) {
    case SH_UnderlineShortcut:
        return m_alt;
    case SH_Menu_MouseTracking:
    case SH_MenuBar_MouseTracking:
    case SH_ComboBox_ListMouseTracking:
    case SH_Menu_SupportsSections:
    case SH_Menu_SloppySubMenus:
    case SH_TitleBar_NoBorder:
    case SH_ItemView_ShowDecorationSelected:
    case SH_Slider_SnapToValue:
    case SH_ToolBox_SelectedPageTitleBold:
    case SH_ScrollBar_MiddleClickAbsolutePosition:
        return true;
    case SH_ComboBox_Popup:
    case SH_EtchDisabledText:
    case SH_DitherDisabledText:
    case SH_ScrollView_FrameOnlyAroundContents:
    case SH_MessageBox_CenterButtons:
        return false;
    case SH_FormLayoutFormAlignment:
        return int(Qt::AlignLeft | Qt::AlignTop);
    case SH_FormLayoutLabelAlignment:
        return int(Qt::AlignRight | Qt::AlignVCenter);
    case SH_FormLayoutFieldGrowthPolicy:
        return QFormLayout::ExpandingFieldsGrow;
    case SH_FormLayoutWrapPolicy:
        return QFormLayout::DontWrapRows;
    case SH_GroupBox_TextLabelVerticalAlignment:
        return Qt::AlignTop;
    case SH_GroupBox_TextLabelColor:
        return int(Look(option ? option->palette : QApplication::palette()).dim.rgba());
    case SH_TabBar_Alignment:
        return Qt::AlignLeft;
    case SH_ToolTipLabel_Opacity:
        return 255;
    case SH_RubberBand_Mask:
        return false;
    case SH_ComboBox_PopupFrameStyle:
        return QFrame::StyledPanel | QFrame::Plain;
    case SH_Table_GridLineColor:
        return int(Look(option ? option->palette : QApplication::palette()).seam.rgba());
    default:
        return KStyle::styleHint(hint, option, widget, back);
    }
}

// ---- How big things are -------------------------------------------------------------

int Style::pixelMetric(PixelMetric metric, const QStyleOption *option, const QWidget *widget) const
{
    switch (metric) {
    case PM_DefaultFrameWidth:
        if (widget && (qobject_cast<const QMenu *>(widget) || widget->inherits("QComboBoxPrivateContainer"))) {
            return 6;
        }
        return qobject_cast<const QLineEdit *>(widget) ? 6 : 2;
    case PM_ComboBoxFrameWidth:
    case PM_SpinBoxFrameWidth:
        return 2;
    case PM_MenuHMargin:
    case PM_MenuVMargin:
        return 6;
    case PM_MenuPanelWidth:
    case PM_MenuBarPanelWidth:
    case PM_ButtonShiftHorizontal:
    case PM_ButtonShiftVertical:
    case PM_ButtonDefaultIndicator:
    case PM_TabBarTabShiftHorizontal:
    case PM_TabBarTabShiftVertical:
    case PM_TabBarBaseOverlap:
    case PM_TabBarTabOverlap:
    case PM_ToolBarFrameWidth:
    case PM_ScrollView_ScrollBarSpacing:
    case PM_ScrollView_ScrollBarOverlap:
    case PM_DockWidgetTitleBarButtonMargin:
    case PM_SubMenuOverlap:
        return 0;
    case PM_MenuBarHMargin:
    case PM_MenuBarVMargin:
        return 2;
    case PM_MenuBarItemSpacing:
        return 2;
    case PM_MenuButtonIndicator:
        return 18;
    case PM_ButtonMargin:
        return Pad;
    case PM_FocusFrameHMargin:
        return 4;
    case PM_FocusFrameVMargin:
        return 2;
    // One pixel: Qt then takes hold of it a few pixels to either side.
    case PM_SplitterWidth:
    case PM_DockWidgetSeparatorExtent:
        return 1;
    case PM_ToolBarItemMargin:
        return 7;
    case PM_ToolBarItemSpacing:
        return 4;
    case PM_ToolBarSeparatorExtent:
        return 9;
    case PM_ToolBarHandleExtent:
        return 10;
    case PM_IndicatorWidth:
    case PM_IndicatorHeight:
    case PM_ExclusiveIndicatorWidth:
    case PM_ExclusiveIndicatorHeight:
        return Mark;
    case PM_CheckBoxLabelSpacing:
    case PM_RadioButtonLabelSpacing:
        return 8;
    case PM_SliderThickness:
    case PM_SliderControlThickness:
        return 20;
    case PM_SliderLength:
        return 18;
    case PM_ScrollBarExtent:
        return 12;
    case PM_ScrollBarSliderMin:
        return 32;
    case PM_ProgressBarChunkWidth:
        return 1;
    case PM_TabBarTabHSpace:
        return 28;
    case PM_TabBarTabVSpace:
        return 16;
    case PM_TabBarScrollButtonWidth:
        return 24;
    case PM_TabCloseIndicatorWidth:
    case PM_TabCloseIndicatorHeight:
        return 18;
    case PM_HeaderMargin:
        return 6;
    case PM_HeaderMarkSize:
        return 10;
    case PM_TreeViewIndentation:
        return 20;
    case PM_ToolTipLabelFrameWidth:
        return 7;
    case PM_DockWidgetTitleMargin:
        return 5;
    case PM_LayoutLeftMargin:
    case PM_LayoutTopMargin:
    case PM_LayoutRightMargin:
    case PM_LayoutBottomMargin:
        return (option && option->state & State_Window) || (widget && widget->isWindow()) ? 12 : 8;
    case PM_LayoutHorizontalSpacing:
    case PM_LayoutVerticalSpacing:
        return 8;
    default:
        return KStyle::pixelMetric(metric, option, widget);
    }
}

struct ItemSpacing {
    int inset;   // on each side
    int padding; // above and below the text together
};

static ItemSpacing itemSpacing(const QWidget *w)
{
    const auto *list = qobject_cast<const QListView *>(w);
    if (list && list->viewMode() == QListView::ListMode) {
        if (list->flow() == QListView::LeftToRight) {
            return {0, 8}; // Kate measures its breadcrumb path with no room to spare
        }
        if (list->inherits("KFilePlacesView")) {
            return {6, 13}; // the dock provides the extra inset
        }
        if (list->frameShape() == QFrame::NoFrame && list->viewport()->backgroundRole() == QPalette::Window && !inDropDown(w)) {
            return {6 + SidebarInset, 13};
        }
    }
    return {6, 8};
}

QSize Style::sizeFromContents(ContentsType type, const QStyleOption *option, const QSize &size, const QWidget *widget) const
{
    switch (type) {
    case CT_PushButton:
        if (const auto *b = qstyleoption_cast<const QStyleOptionButton *>(option)) {
            QSize s = size;
            if (!b->text.isEmpty()) {
                // Buttons are set a little heavier than the font they are measured in.
                QFont font = widget ? widget->font() : QApplication::font();
                font.setWeight(QFont::DemiBold);
                s.rwidth() += std::max(0, QFontMetrics(font).size(Qt::TextShowMnemonic, b->text).width()
                                              - b->fontMetrics.size(Qt::TextShowMnemonic, b->text).width());
            }
            const int height = std::max(controlHeight(b), s.height() + 10);
            const bool menu = b->features & QStyleOptionButton::HasMenu;
            const int width = s.width() + 2 * Pad + 4 + (menu ? 14 : 0);
            return QSize(b->text.isEmpty() ? std::max(height, s.width() + 14 + (menu ? 14 : 0)) : std::max(width, 72), height);
        }
        break;
    case CT_LineEdit:
        return QSize(size.width() + 2 * 6, std::max(controlHeight(option), size.height()));
    case CT_ComboBox:
        return QSize(size.width() + Pad + Arrow + 6, std::max(controlHeight(option), size.height() + 8));
    case CT_SpinBox:
        return QSize(size.width() + 8 + 24, std::max(controlHeight(option), size.height()));
    case CT_CheckBox:
    case CT_RadioButton: {
        const QSize s = KStyle::sizeFromContents(type, option, size, widget);
        return QSize(s.width() + 4, std::max(s.height(), Mark + 6));
    }
    case CT_ToolButton: {
        QSize s = size + QSize(10, 10);
        const auto *b = qstyleoption_cast<const QStyleOptionToolButton *>(option);
        if (b && b->toolButtonStyle != Qt::ToolButtonIconOnly && !b->text.isEmpty()) {
            s.rwidth() += 2;
        }
        if (b && b->features & QStyleOptionToolButton::HasMenu && !(b->features & QStyleOptionToolButton::MenuButtonPopup)) {
            s.rwidth() += 6;
        }
        return s;
    }
    case CT_MenuItem:
        if (const auto *m = qstyleoption_cast<const QStyleOptionMenuItem *>(option)) {
            if (m->menuItemType == QStyleOptionMenuItem::Separator) {
                return m->text.isEmpty() ? QSize(20, 11) : QSize(m->fontMetrics.horizontalAdvance(m->text) + 24, lineHeight(m) + 12);
            }
            const int columns = (m->menuHasCheckableItems ? Mark + 9 : 0) + (m->maxIconWidth ? 16 + 11 : 0);
            return QSize(size.width() + 10 + columns + 34, std::max({lineHeight(m) + MenuPadding, 32, size.height()}));
        }
        break;
    case CT_MenuBarItem:
        return size + QSize(18, 10);
    case CT_ItemViewItem: {
        const QSize s = KStyle::sizeFromContents(type, option, size, widget);
        const auto spacing = itemSpacing(widget);
        const int padding = inDropDown(widget) ? MenuPadding : spacing.padding;
        QSize cell(s.width() + 2 * spacing.inset, std::max(s.height(), lineHeight(option) + padding));
        if (const auto *list = qobject_cast<const QListView *>(widget); list && list->viewMode() == QListView::IconMode) {
            cell += QSize(4, 4);
        }
        return cell;
    }
    case CT_HeaderSection: {
        const QSize s = KStyle::sizeFromContents(type, option, size, widget);
        return QSize(s.width() + 6, std::max(s.height(), lineHeight(option) + 12));
    }
    case CT_ProgressBar:
        return QSize(size.width(), std::max(size.height(), lineHeight(option)));
    default:
        break;
    }
    return KStyle::sizeFromContents(type, option, size, widget);
}

QRect Style::subElementRect(SubElement element, const QStyleOption *option, const QWidget *widget) const
{
    const QRect r = option->rect;
    const auto mirrored = [&](const QRect &rect) { return visualRect(option->direction, r, rect); };
    switch (element) {
    case SE_LineEditContents:
        if (const auto *f = qstyleoption_cast<const QStyleOptionFrame *>(option)) {
            return f->lineWidth > 0 ? r.adjusted(6, 0, -6, 0) : r;
        }
        break;
    case SE_PushButtonContents:
    case SE_PushButtonFocusRect:
        return r.adjusted(8, 2, -8, -2);
    case SE_ProgressBarGroove:
    case SE_ProgressBarContents:
    case SE_ProgressBarLabel:
        if (const auto *b = qstyleoption_cast<const QStyleOptionProgressBar *>(option)) {
            // The text stands beside the bar, where it can be read.
            const bool flat = b->state & State_Horizontal;
            const int text = flat && b->textVisible ? std::max(b->fontMetrics.horizontalAdvance(b->text),
                                                              b->fontMetrics.horizontalAdvance(QStringLiteral("100%"))) + 8 : 0;
            if (element == SE_ProgressBarLabel) {
                return mirrored(QRect(r.right() + 1 - text, r.top(), text, r.height()));
            }
            const QRect rest = mirrored(r.adjusted(0, 0, -text, 0));
            return flat ? QRect(rest.left(), rest.center().y() - 2, rest.width(), 6) : QRect(r.center().x() - 2, r.top(), 6, r.height());
        }
        break;
    case SE_ItemViewItemCheckIndicator:
    case SE_ItemViewItemDecoration:
    case SE_ItemViewItemText:
    case SE_ItemViewItemFocusRect: {
        // A little air inside the rounded row.
        QStyleOptionViewItem in(*qstyleoption_cast<const QStyleOptionViewItem *>(option));
        if (element != SE_ItemViewItemFocusRect && in.decorationPosition != QStyleOptionViewItem::Top) {
            const int inset = itemSpacing(widget).inset;
            in.rect.adjust(inset, 0, -inset, 0);
        }
        return KStyle::subElementRect(element, &in, widget);
    }
    case SE_HeaderArrow:
    case SE_HeaderLabel:
        if (const auto *h = qstyleoption_cast<const QStyleOptionHeader *>(option)) {
            const int arrow = h->sortIndicator != QStyleOptionHeader::None ? 14 : 0;
            return element == SE_HeaderArrow ? mirrored(QRect(r.right() - 5 - arrow, r.top(), arrow, r.height()))
                                             : mirrored(r.adjusted(8, 0, -4 - (arrow ? arrow + 4 : 0), 0));
        }
        break;
    case SE_TabWidgetTabContents:
        return KStyle::subElementRect(element, option, widget).adjusted(1, 1, -1, -1);
    default:
        break;
    }
    return KStyle::subElementRect(element, option, widget);
}

QRect Style::subControlRect(ComplexControl control, const QStyleOptionComplex *option, SubControl part, const QWidget *widget) const
{
    const QRect r = option->rect;
    const auto mirrored = [&](const QRect &rect) { return visualRect(option->direction, r, rect); };
    switch (control) {
    case CC_ComboBox:
        switch (part) {
        case SC_ComboBoxArrow:
            return mirrored(QRect(r.right() + 1 - Arrow, r.top(), Arrow, r.height()));
        case SC_ComboBoxEditField: {
            const auto *c = qstyleoption_cast<const QStyleOptionComboBox *>(option);
            const int left = c && c->editable ? 6 : Pad;
            return mirrored(r.adjusted(left, 2, -Arrow, -2));
        }
        case SC_ComboBoxListBoxPopup:
            return r.adjusted(0, 3, 0, 3);
        default:
            return r;
        }
    case CC_SpinBox: {
        const auto *s = qstyleoption_cast<const QStyleOptionSpinBox *>(option);
        const bool arrows = s && s->buttonSymbols != QAbstractSpinBox::NoButtons;
        const int column = arrows ? 24 : 0, half = r.height() / 2;
        switch (part) {
        case SC_SpinBoxUp:
            return mirrored(QRect(r.right() + 1 - column, r.top(), column, half));
        case SC_SpinBoxDown:
            return mirrored(QRect(r.right() + 1 - column, r.top() + half, column, r.height() - half));
        case SC_SpinBoxEditField:
            return mirrored(r.adjusted(8, 2, arrows ? -column : -8, -2));
        default:
            return r;
        }
    }
    case CC_ScrollBar:
        if (const auto *s = qstyleoption_cast<const QStyleOptionSlider *>(option)) {
            const bool flat = s->orientation == Qt::Horizontal;
            const int length = flat ? r.width() : r.height();
            const qint64 range = qint64(s->maximum) - s->minimum;
            const int thumb = range ? std::clamp<int>(length * s->pageStep / std::max<qint64>(1, range + s->pageStep),
                                                      std::min(length, pixelMetric(PM_ScrollBarSliderMin, s, widget)), length) : length;
            const int at = sliderPositionFromValue(s->minimum, s->maximum, s->sliderPosition, length - thumb, s->upsideDown);
            const auto span = [&](int from, int to) {
                return flat ? mirrored(QRect(r.left() + from, r.top(), to - from, r.height())) : QRect(r.left(), r.top() + from, r.width(), to - from);
            };
            switch (part) {
            case SC_ScrollBarSubPage: return span(0, at);
            case SC_ScrollBarAddPage: return span(at + thumb, length);
            case SC_ScrollBarSlider:  return span(at, at + thumb);
            case SC_ScrollBarGroove:  return r;
            default:                  return QRect();
            }
        }
        break;
    case CC_GroupBox:
        if (const auto *g = qstyleoption_cast<const QStyleOptionGroupBox *>(option)) {
            const bool title = !g->text.isEmpty() || g->subControls & SC_GroupBoxCheckBox;
            const int head = title ? std::max(lineHeight(g), g->subControls & SC_GroupBoxCheckBox ? Mark : 0) + 6 : 0;
            const int mark = g->subControls & SC_GroupBoxCheckBox ? Mark : 0;
            switch (part) {
            case SC_GroupBoxFrame:
                return r.adjusted(0, head, 0, 0);
            case SC_GroupBoxContents:
                return g->features & QStyleOptionFrame::Flat ? r.adjusted(0, head, 0, 0) : r.adjusted(4, head + 4, -4, -4);
            case SC_GroupBoxCheckBox:
                return mirrored(QRect(r.left() + 2, r.top() + (head - 6 - Mark) / 2, Mark, Mark));
            case SC_GroupBoxLabel: {
                QFont font = widget ? widget->font() : QApplication::font();
                font.setWeight(QFont::DemiBold);
                const int width = QFontMetrics(font).size(Qt::TextShowMnemonic, g->text).width() + 2;
                return mirrored(QRect(r.left() + 2 + (mark ? mark + 8 : 0), r.top(), width, head - 6));
            }
            default:
                break;
            }
        }
        break;
    default:
        break;
    }
    return KStyle::subControlRect(control, option, part, widget);
}

}
