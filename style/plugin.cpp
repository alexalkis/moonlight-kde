// SPDX-FileCopyrightText: 2026 Alex Argiropoulos
// SPDX-License-Identifier: GPL-2.0-or-later
#include "style.h"

#include <QStylePlugin>

namespace Moonlight
{

class Plugin : public QStylePlugin
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QStyleFactoryInterface_iid FILE "moonlight.json")

public:
    QStyle *create(const QString &key) override
    {
        return key.compare(QLatin1String("moonlight"), Qt::CaseInsensitive) == 0 ? new Style : nullptr;
    }
};

}

#include "plugin.moc"
