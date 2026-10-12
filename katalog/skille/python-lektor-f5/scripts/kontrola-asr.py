# skill: python-lektor-f5
# danaco-id: danaco-id-0523
# program: python-lektor-f5
# plik: scripts/kontrola-asr.py
"""Porównuje tekst wejściowy lektora z transkrypcją ASR jego nagrania: lista słów brakujących i nadmiarowych,
oraz odsetek błędów słów (WER). Oba pliki powinny mieć liczby zapisane słownie; transkrypcję z cyframi
rozwiń najpierw przez przygotuj-tekst.py. Kod 0, gdy WER <= próg (domyślnie 0,10), 1 przy przekroczeniu, 2 przy błędzie użycia.
Użycie: python3 kontrola-asr.py TEKST.txt ASR.txt [PRÓG]"""
import re
import sys


def slowa(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return re.findall(r"\w+", f.read().lower())


def odleglosc(a, b):
    poprzedni = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        biezacy = [i]
        for j, y in enumerate(b, 1):
            biezacy.append(min(poprzedni[j] + 1, biezacy[j - 1] + 1, poprzedni[j - 1] + (x != y)))
        poprzedni = biezacy
    return poprzedni[-1]


if len(sys.argv) not in (3, 4):
    sys.exit(2)
wzorzec, asr = slowa(sys.argv[1]), slowa(sys.argv[2])
prog = float(sys.argv[3]) if len(sys.argv) == 4 else 0.10
if not wzorzec:
    print("pusty tekst wejściowy", file=sys.stderr)
    sys.exit(2)
wer = odleglosc(wzorzec, asr) / len(wzorzec)
print("brak w ASR:", [w for w in wzorzec if w not in asr])
print("nadmiar w ASR:", [w for w in asr if w not in wzorzec])
print(f"WER: {wer:.3f} (słów w tekście {len(wzorzec)}, w ASR {len(asr)})")
sys.exit(0 if wer <= prog else 1)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
