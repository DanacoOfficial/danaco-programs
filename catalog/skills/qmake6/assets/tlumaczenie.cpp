// skill: qmake6
// danaco-id: danaco-id-0842
// program: qmake6
// plik: assets/tlumaczenie.cpp
#include <QCoreApplication>
#include <QLocale>
#include <QTextStream>
#include <QTranslator>

int main(int argc, char *argv[])
{
    QCoreApplication app(argc, argv);
    QTranslator tlumacz;
    if (tlumacz.load(QLocale(QLocale::Polish), "tlumaczenie", "_", ":/i18n"))
        app.installTranslator(&tlumacz);
    for (int n : {1, 2, 5, 22})
        QTextStream(stdout) << QCoreApplication::translate("main", "%n file(s)", nullptr, n) << "\n";
    return 0;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `qmake6` · danaco-id-0842 · plik `assets/tlumaczenie.cpp`
