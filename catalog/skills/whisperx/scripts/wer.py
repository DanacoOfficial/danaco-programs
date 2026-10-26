#!/usr/bin/env python3
# skill: whisperx
# danaco-id: danaco-id-0535
# program: whisperx
# plik: scripts/wer.py
"""WER (odsetek błędnych słów) transkrypcji względem wzorca po normalizacji.

Użycie: python3 wer.py WZORZEC.txt TRANSKRYPCJA.txt
Normalizacja: małe litery, bez interpunkcji. Liczby zapisane cyframi i słownie liczą się jako błąd,
więc wzorzec pisz tak, jak model zapisuje liczby (zwykle cyframi).
"""
import re
import sys


def slowa(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return re.findall(r"\w+", plik.read().lower())


def main():
    if len(sys.argv) != 3:
        sys.exit("Użycie: wer.py WZORZEC.txt TRANSKRYPCJA.txt")
    wzorzec, wynik = slowa(sys.argv[1]), slowa(sys.argv[2])
    if not wzorzec:
        sys.exit("pusty wzorzec")
    odl = list(range(len(wynik) + 1))
    for i in range(1, len(wzorzec) + 1):
        poprzednia, odl[0] = odl[0], i
        for j in range(1, len(wynik) + 1):
            koszt = poprzednia + (wzorzec[i - 1] != wynik[j - 1])
            poprzednia, odl[j] = odl[j], min(odl[j] + 1, odl[j - 1] + 1, koszt)
    print(f"WER {100 * odl[-1] / len(wzorzec):.1f}% ({odl[-1]} błędów / {len(wzorzec)} słów)")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `whisperx` · danaco-id-0535 · plik `scripts/wer.py`
