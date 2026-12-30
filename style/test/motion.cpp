// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
// Built with -DGALLERY=ON. Run "motion" alongside the plugins/ directory.
#include "../../shared/transition.h"
#include "../../shared/shadow.h"
#include <QtWidgets>

static void check(bool ok, const char *what)
{
    if (!ok) {
        qFatal("%s", what);
    }
}

static void waitForFrames(int ms)
{
    QEventLoop loop;
    QTimer::singleShot(ms, &loop, &QEventLoop::quit);
    loop.exec();
}

static void checkLighting()
{
    auto sample = [](QStyle::PrimitiveElement part, QStyle::State state) {
        QImage image(120, 32, QImage::Format_ARGB32_Premultiplied);
        image.fill(Qt::transparent);
        QPainter painter(&image);
        QStyleOptionButton button;
        button.rect = image.rect();
        button.state = state | QStyle::State_Enabled;
        button.palette = qApp->palette();
        qApp->style()->drawPrimitive(part, &button, &painter);
        painter.end();
        return image;
    };
    const auto rim = [&](QStyle::State state) {
        const auto image = sample(QStyle::PE_PanelButtonCommand, state);
        return qGray(image.pixel(110, 0)) - qGray(image.pixel(9, 31));
    };
    check(rim(QStyle::State_Raised) > 0 && rim(QStyle::State_Sunken) < 0, "button rim did not reverse");
    const auto field = sample(QStyle::PE_FrameLineEdit, QStyle::State_None);
    const auto focus = sample(QStyle::PE_FrameLineEdit, QStyle::State_HasFocus);
    check(focus.pixelColor(10, 30).red() > field.pixelColor(10, 30).red()
        && focus.pixel(60, 16) == field.pixel(60, 16), "reflection outside the inner rim");

    const auto &kind = Moonlight::Shadow::Far;
    const auto tile = Moonlight::Shadow::cast(kind, 340, 12);
    const auto below = [&](int distance) {
        return qAlpha(tile.pixel(kind.padding.left() + 170, kind.padding.top() + 340 + distance));
    };
    check(below(-20) == 0 && below(0) > below(10) && below(10) > below(50) && below(50) > 0, "shadow falloff");
}

// One amber lamp, including when it crosses an unselected tab.
static qreal lamp(QTabBar &bar)
{
    const QImage view = bar.grab().toImage();
    int count = 0, sum = 0;
    for (int y = 0; y < view.height(); ++y) {
        for (int x = 0; x < view.width(); ++x) {
            const QColor c = view.pixelColor(x, y);
            if (c.rgb() == Palette::LAMP) {
                ++count;
                sum += x;
            }
        }
    }
    check(count > 0, "missing tab lamp");
    return qreal(sum) / count / view.devicePixelRatio();
}

int main(int argc, char **argv)
{
    QTemporaryDir config;
    check(config.isValid(), "temporary directory");
    qputenv("XDG_CONFIG_HOME", config.path().toUtf8());
    qputenv("QT_QPA_PLATFORM", "offscreen");
    qputenv("QT_QPA_PLATFORMTHEME", "generic");
    qputenv("XDG_CURRENT_DESKTOP", "generic");
    qputenv("QT_PLUGIN_PATH", QFile::encodeName(QFileInfo(argv[0]).absolutePath() + "/plugins"));
    QApplication app(argc, argv);
    check(app.setStyle("moonlight"), "style missing");
    QPalette palette = app.palette();
    palette.setColor(QPalette::Button, QColor(Palette::BUTTON));
    palette.setColor(QPalette::Base, QColor(Palette::NIGHT));
    app.setPalette(palette);
    checkLighting();

    QSettings globals(config.filePath("kdeglobals"), QSettings::IniFormat);
    auto speed = [&](qreal factor) {
        globals.setValue("KDE/AnimationDurationFactor", factor);
        globals.sync();
    };
    speed(2);
    Moonlight::Transition light;
    check(light.to(0, 100) == 0 && light.state() == QAbstractAnimation::Stopped, "initial paint");
    check(light.to(1, 100) == 0 && light.duration() == 200, "duration scale");
    light.setCurrentTime(70);
    const qreal midway = light.value();
    check(midway > 0 && midway < 1 && light.to(0, 100) == midway, "reversal jumped");
    light.setCurrentTime(200);
    check(light.value() == 0, "reversal did not finish");

    QWidget window;
    auto *layout = new QVBoxLayout(&window);
    auto *tabs = new QTabBar;
    for (auto label : {"One", "Two", "Three"}) tabs->addTab(label);
    tabs->setFocusPolicy(Qt::NoFocus);
    layout->addWidget(tabs);
    auto *tick = new QCheckBox("Clouds");
    layout->addWidget(tick);
    auto *button = new QPushButton("Apply");
    layout->addWidget(button);
    window.resize(420, 160);
    window.show();
    app.processEvents();
    const qreal start = lamp(*tabs);
    const QImage off = tick->grab().toImage(), up = button->grab().toImage();
    tick->setChecked(true);
    button->setDown(true);
    tabs->setCurrentIndex(2);
    check(lamp(*tabs) == start, "tab jumped");
    waitForFrames(70);
    const qreal between = lamp(*tabs);
    check(between > start && between < tabs->tabRect(2).center().x() - 2, "tab did not move");
    const QImage changing = tick->grab().toImage();
    check(changing != off && button->grab().toImage() != up, "controls did not respond");
    tabs->setCurrentIndex(0);
    check(std::abs(lamp(*tabs) - between) < 1, "tab reversal jumped");
    waitForFrames(380);
    check(lamp(*tabs) == start && tick->grab().toImage() != changing, "controls did not settle");

    speed(0);
    check(light.to(1, 140) == 1 && light.state() == QAbstractAnimation::Stopped, "motion disabled");
    tabs->setCurrentIndex(2);
    tick->setChecked(false);
    button->setDown(false);
    check(std::abs(lamp(*tabs) - tabs->tabRect(2).center().x()) < 2, "tab still animating");
    check(tick->grab().toImage() == off && button->grab().toImage() == up, "controls still animating");
    speed(1);
    // Move on before the hover has finished, then leave the control mid-press.
    button->setAttribute(Qt::WA_UnderMouse, true);
    button->grab();
    waitForFrames(40);
    const QImage warm = button->grab().toImage();
    check(warm != up, "no hover lighting");
    button->setAttribute(Qt::WA_UnderMouse, false);
    check(button->grab().toImage() == warm, "hover reversal jumped");
    waitForFrames(150);
    check(button->grab().toImage() == up, "hover left a trace");
    button->setDown(true);
    button->grab();
    delete button;
    waitForFrames(75);
    qInfo("Motion checks passed");
}
