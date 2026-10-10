# skill: pyav
# danaco-id: danaco-id-1152
# program: pyav
# plik: scripts/remux.py
# Przepisanie strumieni do innego kontenera bez ponownego kodowania (remux) i opcjonalne przycięcie do przedziału czasu.
# Cięcie bez kodowania zaczyna się od klatki kluczowej przed początkiem, więc obraz może zaczynać się wcześniej niż żądano.
# Użycie: python-animacja remux.py WEJSCIE WYJSCIE [POCZATEK_S] [KONIEC_S]
import sys

import av


def main():
    wejscie, wyjscie = sys.argv[1], sys.argv[2]
    poczatek = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    koniec = float(sys.argv[4]) if len(sys.argv) > 4 else None
    with av.open(wejscie) as we, av.open(wyjscie, "w") as wy:
        mapa = {s.index: wy.add_stream_from_template(s) for s in we.streams if s.type in ("video", "audio")}
        if poczatek > 0:
            we.seek(int(poczatek * av.time_base))
        przesuniecie = {}
        for pakiet in we.demux(*[we.streams[i] for i in mapa]):
            if pakiet.dts is None:
                continue
            czas = float(pakiet.dts * pakiet.time_base)
            if koniec is not None and czas > koniec:
                break
            baza = przesuniecie.setdefault(pakiet.stream.index, pakiet.dts)
            pakiet.dts -= baza
            pakiet.pts -= baza
            pakiet.stream = mapa[pakiet.stream.index]
            wy.mux(pakiet)
    print(f"zapisano {wyjscie}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pyav` · danaco-id-1152 · plik `scripts/remux.py`
