# skill: pyav
# danaco-id: danaco-id-1152
# program: pyav
# plik: scripts/miniatury.py
# Miniatury filmu co N sekund: seek do najbliższej klatki kluczowej przed czasem, dekodowanie do żądanej sekundy, zapis PNG.
# Szybsze niż dekodowanie całego filmu, gdy klatek potrzeba kilka. Wymaga PyAV i Pillow (python-animacja).
# Użycie: python-animacja miniatury.py FILM KATALOG [CO_ILE_SEKUND=1] [SZEROKOSC=320]
import sys
from pathlib import Path

import av


def klatka_w_czasie(kontener, strumien, sekunda):
    kontener.seek(int(sekunda / strumien.time_base), stream=strumien)
    for klatka in kontener.decode(strumien):
        if klatka.time is not None and klatka.time >= sekunda - 1e-3:
            return klatka
    return None


def main():
    film, katalog = sys.argv[1], Path(sys.argv[2])
    krok = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    szerokosc = int(sys.argv[4]) if len(sys.argv) > 4 else 320
    katalog.mkdir(parents=True, exist_ok=True)
    with av.open(film) as kontener:
        strumien = kontener.streams.video[0]
        czas = float(strumien.duration * strumien.time_base) if strumien.duration else kontener.duration / av.time_base
        zapisane = 0
        sekunda = 0.0
        while sekunda < czas:
            klatka = klatka_w_czasie(kontener, strumien, sekunda)
            if klatka is not None:
                obraz = klatka.to_image()
                wysokosc = round(obraz.height * szerokosc / obraz.width)
                obraz.resize((szerokosc, wysokosc)).save(katalog / f"m-{zapisane:04d}.png")
                zapisane += 1
            sekunda += krok
    print(f"zapisano {zapisane} miniatur w {katalog}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pyav` · danaco-id-1152 · plik `scripts/miniatury.py`
