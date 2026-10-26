// skill: qmake6
// danaco-id: danaco-id-0842
// program: qmake6
// plik: assets/konsola.cpp
#include <QCoreApplication>
#include <QStringList>
#include <QTextStream>

int main(int argc, char *argv[])
{
    QCoreApplication app(argc, argv);
    QStringList lista{"jeden", "dwa", "trzy"};
    QTextStream(stdout) << "Elementow: " << lista.size() << " (" << lista.join(", ") << ")\n";
    return 0;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `qmake6` · danaco-id-0842 · plik `assets/konsola.cpp`
