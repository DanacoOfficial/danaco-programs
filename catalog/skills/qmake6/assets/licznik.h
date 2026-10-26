// skill: qmake6
// danaco-id: danaco-id-0842
// program: qmake6
// plik: assets/licznik.h
#ifndef LICZNIK_H
#define LICZNIK_H

#include <QObject>

class Licznik : public QObject
{
    Q_OBJECT
public:
    int wartosc() const { return m_wartosc; }

public slots:
    void zwieksz()
    {
        ++m_wartosc;
        emit zmieniono(m_wartosc);
    }

signals:
    void zmieniono(int nowa);

private:
    int m_wartosc = 0;
};

#endif

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `qmake6` · danaco-id-0842 · plik `assets/licznik.h`
