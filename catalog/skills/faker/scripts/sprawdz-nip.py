# skill: faker
# danaco-id: danaco-id-0133
# program: faker
# plik: scripts/sprawdz-nip.py
"""Sprawdza sumę kontrolną numerów NIP czytanych ze standardowego wejścia.

Jeden numer w wierszu. Wagi: 6, 5, 7, 2, 3, 4, 5, 6, 7; suma modulo 11 równa ostatniej cyfrze.
Użycie: faker -l pl_PL -r 20 -s '' nip | python3 sprawdz-nip.py
Wynik: wiersz "poprawne: N z M"; kod wyjścia 0, gdy wszystkie są poprawne, inaczej 1.
Pusty strumień wejściowy kończy się kodem 1, bo nie ma czego potwierdzić.
Skrypt sprawdza wyłącznie sumę kontrolną; nie sprawdza, czy numer należy do istniejącego podmiotu.
"""
import sys

WAGI = (6, 5, 7, 2, 3, 4, 5, 6, 7)


def nip_poprawny(numer):
    if len(numer) != 10 or not numer.isdigit():
        return False
    suma = sum(int(cyfra) * waga for cyfra, waga in zip(numer, WAGI))
    reszta = suma % 11
    return reszta != 10 and reszta == int(numer[9])


numery = [wiersz.strip() for wiersz in sys.stdin if wiersz.strip()]
poprawne = sum(1 for numer in numery if nip_poprawny(numer))
print("poprawne: %d z %d" % (poprawne, len(numery)))
sys.exit(0 if numery and poprawne == len(numery) else 1)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `faker` · danaco-id-0133 · plik `scripts/sprawdz-nip.py`
