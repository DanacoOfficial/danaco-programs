// skill: qmake6
// danaco-id: danaco-id-0842
// program: qmake6
// plik: assets/zasoby.cpp
#include <QFile>
#include <QTextStream>

int main()
{
    QFile plik(":/powitanie.txt");
    if (!plik.open(QIODevice::ReadOnly | QIODevice::Text)) {
        QTextStream(stderr) << "brak zasobu\n";
        return 1;
    }
    QTextStream wejscie(&plik);
    while (!wejscie.atEnd()) {
        const QString wiersz = wejscie.readLine();
        if (wiersz.startsWith("Witaj"))
            QTextStream(stdout) << wiersz << "\n";
    }
    return 0;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `qmake6` · danaco-id-0842 · plik `assets/zasoby.cpp`
