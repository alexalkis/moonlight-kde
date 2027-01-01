// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// gallery states|widgets OUT.png [rtl] [big] [--scheme FILE]: what the current style draws, without a screen.
#include "palette.h"
#include <KColorScheme>
#include <KSharedConfig>
#include <algorithm>
#include <QElapsedTimer>
#include <QPainter>
#include <QtWidgets>

using S = QStyle;
struct Case { const char *name; S::State add; bool enabled = true; };
static const Case Cases[] = {
    {"normal", S::State_None}, {"hover", S::State_MouseOver}, {"pressed", S::State_MouseOver | S::State_Sunken},
    {"keyboard focus", S::State_HasFocus | S::State_KeyboardFocusChange}, {"disabled", S::State_None, false}};

/** A real widget whose state is what the page says it is. */
template<class W, class O>
struct Posed : W {
    S::State add;
    S::SubControls active;
    explicit Posed(const Case &c, S::SubControls a = S::SC_None) : add(c.add), active(a) { this->setEnabled(c.enabled); this->setFocusPolicy(Qt::NoFocus); }
    void initStyleOption(O *o) const override
    {
        W::initStyleOption(o);
        o->state &= ~(S::State_MouseOver | S::State_HasFocus);
        o->state |= add;
        if (add & S::State_Sunken) o->state &= ~S::State_Raised;
        if constexpr (std::is_same_v<W, QPushButton>) if (this->property("lamp").toBool()) o->features |= QStyleOptionButton::DefaultButton;
        if constexpr (std::is_base_of_v<QStyleOptionComplex, O>) if (add & (S::State_MouseOver | S::State_Sunken)) o->activeSubControls = active;
    }
};
using Button = Posed<QPushButton, QStyleOptionButton>;
/** A scrollbar works out for itself, as it paints, which part is held. */
struct Bar : Posed<QScrollBar, QStyleOptionSlider> {
    using Posed::Posed;
    void paintEvent(QPaintEvent *) override {
        QPainter p(this); QStyleOptionSlider o; initStyleOption(&o); o.subControls = S::SC_All; o.rect = rect();
        style()->drawComplexControl(S::CC_ScrollBar, &o, &p, this);
    }
};

static QWidget *states()
{
    auto *page = new QDialog;
    auto *g = new QGridLayout(page);
    g->setHorizontalSpacing(22); g->setVerticalSpacing(9);
    int row = 0, col = 1;
    for (const Case &c : Cases) g->addWidget(new QLabel(QLatin1String(c.name)), 0, col++);
    const auto add = [&](const char *name, auto make) {
        g->addWidget(new QLabel(QLatin1String(name)), ++row, 0, Qt::AlignRight | Qt::AlignVCenter);
        int at = 1;
        for (const Case &c : Cases) g->addWidget(make(c), row, at++);
    };
    const auto tool = [](const Case &c, bool on, bool raise) {
        auto *b = new Posed<QToolButton, QStyleOptionToolButton>(c, S::SC_ToolButton);
        b->setIcon(QIcon::fromTheme("view-list-icons")); b->setIconSize({22, 22}); b->setAutoRaise(raise); b->setCheckable(on); b->setChecked(on); return b; };
    add("Button", [](const Case &c) { auto *b = new Button(c); b->setText("Apply"); return b; });
    add("Default button", [](const Case &c) { auto *b = new Button(c); b->setText("OK"); b->setIcon(QIcon::fromTheme("dialog-ok")); b->setProperty("lamp", true); return b; });
    add("Checked, with a menu", [page](const Case &c) { auto *b = new Button(c); b->setText("Sort"); b->setCheckable(true); b->setChecked(true); b->setMenu(new QMenu(page)); return b; });
    add("Tool button", [&](const Case &c) { return tool(c, false, true); });
    add("Tool button, on", [&](const Case &c) { return tool(c, true, true); });
    add("Tool, split", [page, &tool](const Case &c) { auto *b = tool(c, false, true); b->setPopupMode(QToolButton::MenuButtonPopup); b->setMenu(new QMenu(page)); b->setText("New"); b->setToolButtonStyle(Qt::ToolButtonTextBesideIcon); return b; });
    add("Field", [](const Case &c) { auto *e = new Posed<QLineEdit, QStyleOptionFrame>(c); e->setText("Hymettus"); return e; });
    add("Drop-down list", [](const Case &c) { auto *b = new Posed<QComboBox, QStyleOptionComboBox>(c, S::SC_ComboBoxArrow); b->addItems({"Folder View"}); return b; });
    add("Editable list", [](const Case &c) { auto *b = new Posed<QComboBox, QStyleOptionComboBox>(c, S::SC_ComboBoxArrow); b->setEditable(true); b->addItems({"Athens"}); return b; });
    add("Spin box", [](const Case &c) { auto *b = new Posed<QSpinBox, QStyleOptionSpinBox>(c, S::SC_SpinBoxUp); b->setRange(0, 99); b->setValue(21); return b; });
    add("Check box", [](const Case &c) { auto *b = new Posed<QCheckBox, QStyleOptionButton>(c); b->setText("Clouds"); return b; });
    add("Check box, on", [](const Case &c) { auto *b = new Posed<QCheckBox, QStyleOptionButton>(c); b->setText("Planets"); b->setChecked(true); return b; });
    add("Check box, partly", [](const Case &c) { auto *b = new Posed<QCheckBox, QStyleOptionButton>(c); b->setText("Some"); b->setTristate(true); b->setCheckState(Qt::PartiallyChecked); return b; });
    add("Radio button", [](const Case &c) { auto *b = new Posed<QRadioButton, QStyleOptionButton>(c); b->setText("Fixed hour"); b->setAutoExclusive(false); return b; });
    add("Radio button, on", [](const Case &c) { auto *b = new Posed<QRadioButton, QStyleOptionButton>(c); b->setText("Real time"); b->setAutoExclusive(false); b->setChecked(true); return b; });
    add("Slider", [](const Case &c) { auto *b = new Posed<QSlider, QStyleOptionSlider>(c, S::SC_SliderHandle); b->setOrientation(Qt::Horizontal); b->setValue(62); b->setMinimumWidth(130); return b; });
    add("Scrollbar", [](const Case &c) { auto *b = new Bar(c, S::SC_ScrollBarSlider); b->setOrientation(Qt::Horizontal); b->setRange(0, 100); b->setPageStep(60); b->setValue(25); return b; });
    add("Progress", [](const Case &c) { auto *b = new Posed<QProgressBar, QStyleOptionProgressBar>(c); b->setValue(42); return b; });
    return page;
}

/** Tabs take their state one tab at a time. */
struct Tabs : QTabBar {
    void initStyleOption(QStyleOptionTab *o, int i) const override
    {
        QTabBar::initStyleOption(o, i);
        if (i == 1) o->state |= S::State_MouseOver;
        if (i == 2) o->state |= S::State_HasFocus | S::State_KeyboardFocusChange;
    }
};

static QWidget *widgets()
{
    auto *w = new QMainWindow;
    w->setWindowTitle("Moonlight");
    for (const char *m : {"&File", "&Edit", "Προβολή"}) w->menuBar()->addMenu(QString::fromUtf8(m))->addAction("x");
    auto *bar = w->addToolBar("Main"); bar->setMovable(false); bar->setIconSize({22, 22}); bar->setToolButtonStyle(Qt::ToolButtonTextBesideIcon);
    bar->addAction(QIcon::fromTheme("go-previous"), "Back"); bar->addAction(QIcon::fromTheme("go-next"), "Forward")->setEnabled(false); bar->addSeparator();
    auto *on = bar->addAction(QIcon::fromTheme("view-list-icons"), "Icons"); on->setCheckable(true); on->setChecked(true);
    bar->addAction(QIcon::fromTheme("view-list-details"), "Λεπτομέρειες"); auto *find = new QLineEdit; find->setPlaceholderText("Search…"); bar->addWidget(find);
    w->statusBar()->showMessage("athens.jpg, 3840 × 2160"); auto *full = new QProgressBar; full->setValue(58); full->setMaximumWidth(150); w->statusBar()->addPermanentWidget(full);

    auto *split = new QSplitter; w->setCentralWidget(split);
    auto *places = new QListWidget; places->setFrameShape(QFrame::NoFrame); places->setBackgroundRole(QPalette::Window); places->viewport()->setBackgroundRole(QPalette::Window);
    const char *names[] = {"Home", "Documents", "Εκατοντάδες φωτογραφίες", "Music", "Trash"}; const char *icons[] = {"go-home", "folder-documents-symbolic", "folder-download-symbolic", "folder-music-symbolic", "user-trash"};
    for (int i = 0; i < 5; ++i) new QListWidgetItem(QIcon::fromTheme(icons[i]), QString::fromUtf8(names[i]), places);
    places->setCurrentRow(0); split->addWidget(places);
    auto *right = new QWidget; split->addWidget(right); auto *v = new QVBoxLayout(right); split->setStretchFactor(1, 1);
    auto *tabs = new Tabs; for (const char *t : {"Wallpaper", "Hover", "Focus", "Κατηγορίες ειδοποιήσεων"}) tabs->addTab(QString::fromUtf8(t)); tabs->setTabsClosable(true); tabs->setExpanding(false); v->addWidget(tabs);
    auto *h = new QHBoxLayout; v->addLayout(h);
    auto *tree = new QTreeWidget; tree->setHeaderLabels({"Name", "Μέγεθος", "Date"}); tree->setAlternatingRowColors(true); tree->setSortingEnabled(true);
    for (const char *n : {"Desktop", "Projects", "stars.csv", "Καλά Χριστούγεννα.odt"}) { auto *i = new QTreeWidgetItem(tree, {QString::fromUtf8(n), "12 KiB", "24 Dec"}); if (*n == 'P') { new QTreeWidgetItem(i, {"moonlight", "4 KiB", "25 Dec"}); i->setExpanded(true); i->setSelected(true); } if (*n == 's') { i->setCheckState(0, Qt::Checked); } }
    h->addWidget(tree, 1);
    auto *text = new QTextEdit("Selected text, and the rest of it.\n\nThe moon is the only light."); QTextCursor c = text->textCursor(); c.setPosition(0); c.setPosition(13, QTextCursor::KeepAnchor); text->setTextCursor(c); h->addWidget(text, 1);
    auto *form = new QHBoxLayout; v->addLayout(form);
    auto *g1 = new QGroupBox(QString::fromUtf8("Ουρανός")); auto *f = new QFormLayout(g1);
    auto *combo = new QComboBox; combo->addItems({QString::fromUtf8("Αθήνα, Ελλάδα και γύρω περιοχές"), "Oslo"}); f->addRow(QString::fromUtf8("Πάνω από:"), combo);
    auto *slider = new QSlider(Qt::Horizontal); slider->setValue(62); slider->setTickPosition(QSlider::TicksBelow); slider->setTickInterval(20); f->addRow("Milky Way:", slider);
    auto *row = new QHBoxLayout; auto *a = new QCheckBox("Planets"); a->setChecked(true); row->addWidget(a); row->addWidget(new QCheckBox("Constellations")); f->addRow("Show:", row);
    auto *time = new QTimeEdit(QTime(21, 0)); time->setEnabled(false); f->addRow("Always at:", time); form->addWidget(g1, 1);
    auto *g2 = new QGroupBox("Checkable"); g2->setCheckable(true); auto *v2 = new QVBoxLayout(g2); v2->addWidget(new QRadioButton("One")); auto *two = new QRadioButton("Two"); two->setChecked(true); v2->addWidget(two); auto *dial = new QDial; dial->setValue(40); v2->addWidget(dial); form->addWidget(g2);
    auto *t2 = new QTabWidget; auto *inside = new QWidget; auto *v3 = new QVBoxLayout(inside); auto *busy = new QProgressBar; busy->setRange(0, 0); v3->addWidget(busy); v3->addWidget(new QLabel("<a href='x'>A link</a> in a tab")); v3->addWidget(new QSpinBox); v3->addStretch(); t2->addTab(inside, "One"); t2->addTab(new QWidget, "Two"); form->addWidget(t2, 1);
    auto *box = new QDialogButtonBox(QDialogButtonBox::Ok | QDialogButtonBox::Apply | QDialogButtonBox::Cancel); box->button(QDialogButtonBox::Ok)->setDefault(true); v->addWidget(box);
    return w;
}

/** Milliseconds a frame takes, for scrolling a list, scrolling a sidebar made of paper, and
 *  dragging the corner of the window. */
static void speed(QWidget *page)
{
    page->resize(1080, 760); qApp->processEvents();
    const auto time = [](const char *what, auto step) {
        QList<qreal> all;
        for (int round = 0; round < 7; ++round) {
            QElapsedTimer t; t.start();
            for (int i = 0; i < 60; ++i) { step(i); qApp->processEvents(); }
            all << t.nsecsElapsed() / 6e7;
        }
        std::sort(all.begin(), all.end());
        std::printf("%-8s %.2f ms (%.2f to %.2f)\n", what, all[3], all.first(), all.last());
    };
    const auto scroll = [&](QAbstractItemView *view) {
        view->setVerticalScrollMode(QAbstractItemView::ScrollPerPixel);
        return [bar = view->verticalScrollBar()](int i) { bar->setValue(i < 30 ? i * 7 : (60 - i) * 7); };
    };
    auto *tree = page->findChild<QTreeWidget *>(); auto *side = page->findChild<QListWidget *>();
    for (int i = 0; i < 200; ++i) { new QTreeWidgetItem(tree, {QString("Name %1").arg(i), "12 KiB", "24 Dec"}); side->addItem(QString("Place %1").arg(i)); }
    qApp->processEvents();
    time("list", scroll(tree)); time("sidebar", scroll(side));
    time("resize", [&](int i) { page->resize(1000 + 6 * (i < 30 ? i : 60 - i), 700 + 4 * (i < 30 ? i : 60 - i)); });
}

int main(int argc, char **argv)
{
    QApplication app(argc, argv);
    const QStringList args = app.arguments();
    const int scheme = args.indexOf("--scheme");
    if (scheme >= 0) {
        const QFileInfo file(args.value(scheme + 1));
        if (!file.isFile()) {
            qCritical() << "Missing colour scheme" << file.filePath();
            return 1;
        }
        const auto config = KSharedConfig::openConfig(file.absoluteFilePath(), KConfig::SimpleConfig);
        auto colours = KColorScheme::createApplicationPalette(config);
        app.style()->polish(colours);
        app.setPalette(colours);
        QIcon::setThemeName("moonlight");
        // The style recognises Moonlight by its button colour and polishes the selection.
        const auto palette = app.palette();
        if (palette.color(QPalette::Active, QPalette::Button).rgb() != Palette::BUTTON
            || palette.color(QPalette::Active, QPalette::HighlightedText).rgb() != Palette::LIT) {
            qCritical() << "Moonlight palette was not applied";
            return 1;
        }
    }
    QFont font("IBM Plex Sans"); font.setPointSizeF(args.contains("big") ? 16 : 10); app.setFont(font);
    if (args.contains("rtl")) app.setLayoutDirection(Qt::RightToLeft);
    QWidget *page = args.value(1) == "states" ? states() : widgets();
    page->setAttribute(Qt::WA_DontShowOnScreen, false); page->show();
    if (args.value(1) == "widgets" && !args.contains("big")) page->resize(1080, 760);
    if (args.value(1) == "speed") { speed(page); return 0; }
    if (args.value(1) != "live") // "live" stays open, to be clicked
        QTimer::singleShot(150, &app, [&] { page->grab().save(args.value(2)); app.quit(); });
    app.exec();
    std::puts(app.style()->metaObject()->className());
    return 0;
}
