// skill: qmake6
// danaco-id: danaco-id-0842
// program: qmake6
// plik: assets/okno.cpp
#include <QApplication>
#include <QLabel>
#include <QPixmap>
#include <QTimer>

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);
    QLabel etykieta("Okno Qt pod wirtualnym ekranem");
    etykieta.resize(320, 80);
    etykieta.show();
    QTimer::singleShot(300, [&etykieta]() {
        etykieta.grab().save("zrzut.png");
        QApplication::quit();
    });
    return app.exec();
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `qmake6` · danaco-id-0842 · plik `assets/okno.cpp`
