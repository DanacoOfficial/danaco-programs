// skill: qmake6
// danaco-id: danaco-id-0842
// program: qmake6
// plik: assets/test_licznik.cpp
#include <QtTest>

#include "licznik.h"

class TestLicznik : public QObject
{
    Q_OBJECT
private slots:
    void zwieksza()
    {
        Licznik licznik;
        QSignalSpy spy(&licznik, &Licznik::zmieniono);
        licznik.zwieksz();
        licznik.zwieksz();
        QCOMPARE(licznik.wartosc(), 2);
        QCOMPARE(spy.count(), 2);
        QCOMPARE(spy.last().at(0).toInt(), 2);
    }

    void poczatkowaWartosc()
    {
        Licznik licznik;
        QCOMPARE(licznik.wartosc(), 0);
    }
};

QTEST_MAIN(TestLicznik)
#include "test_licznik.moc"

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `qmake6` · danaco-id-0842 · plik `assets/test_licznik.cpp`
