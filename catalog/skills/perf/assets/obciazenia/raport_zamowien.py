# skill: perf
# danaco-id: danaco-id-0812
# program: perf
# plik: assets/obciazenia/raport_zamowien.py
import sys


def unikalne_klienci(zamowienia):
    unikalni = []
    for klient in zamowienia:
        if klient not in unikalni:
            unikalni.append(klient)
    return unikalni


def main():
    wolny = len(sys.argv) > 1 and sys.argv[1] == "wolny"
    zamowienia = [f"klient-{i % 6000}" for i in range(60000)]
    if wolny:
        wynik = unikalne_klienci(zamowienia)
    else:
        wynik = list(dict.fromkeys(zamowienia))
    print("wolny" if wolny else "szybki", len(wynik))


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `perf` · danaco-id-0812 · plik `assets/obciazenia/raport_zamowien.py`
