// skill: qmake6
// danaco-id: danaco-id-0842
// program: qmake6
// plik: assets/glowny_licznik.cpp
#include <QCoreApplication>
#include <QTextStream>

#include "licznik.h"

int main(int argc, char *argv[])
{
    QCoreApplication app(argc, argv);
    Licznik licznik;
    QObject::connect(&licznik, &Licznik::zmieniono, [](int n) { QTextStream(stdout) << "wartosc: " << n << "\n"; });
    licznik.zwieksz();
    licznik.zwieksz();
    return 0;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `qmake6` · danaco-id-0842 · plik `assets/glowny_licznik.cpp`
