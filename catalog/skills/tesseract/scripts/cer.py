# skill: tesseract · danaco-id: danaco-id-0457 · program: tesseract · plik: scripts/cer.py
"""CER i WER wyniku OCR względem tekstu wzorcowego (odległość Levenshteina, bez zależności).

Użycie: python3 cer.py wzorzec.txt wynik_ocr.txt [--bez-wielkosci] [--bez-interpunkcji]
Normalizacja: białe znaki do pojedynczej spacji, scalone przeniesienia „wy-\\nraz”.
CER = błędne znaki / znaki wzorca; WER = błędne słowa / słowa wzorca; liczy też zgubione polskie litery.
Progi orientacyjne: CER < 1% dobry skan drukowany, 1–3% poprawny, > 5% wymaga poprawy obrazu albo innego OCR.
"""
import re
import sys

POLSKIE = "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ"


def odleglosc(a, b):
    poprzedni = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        biezacy = [i]
        for j, y in enumerate(b, 1):
            biezacy.append(min(poprzedni[j] + 1, biezacy[j - 1] + 1, poprzedni[j - 1] + (x != y)))
        poprzedni = biezacy
    return poprzedni[-1]


def normalizuj(tekst, wielkosc, interpunkcja):
    tekst = re.sub(r"(\w)[-‐]\s*\n\s*(\w)", r"\1\2", tekst)
    tekst = re.sub(r"\s+", " ", tekst).strip()
    if not wielkosc:
        tekst = tekst.lower()
    if not interpunkcja:
        tekst = re.sub(r"[^\w\s]", "", tekst)
    return tekst


def main():
    if len(sys.argv) < 3:
        sys.exit("użycie: cer.py wzorzec.txt wynik_ocr.txt [--bez-wielkosci] [--bez-interpunkcji]")
    wzorzec, wynik = (open(p, encoding="utf-8").read() for p in sys.argv[1:3])
    wielkosc = "--bez-wielkosci" not in sys.argv
    interpunkcja = "--bez-interpunkcji" not in sys.argv
    a, b = normalizuj(wzorzec, wielkosc, interpunkcja), normalizuj(wynik, wielkosc, interpunkcja)
    cer = odleglosc(a, b) / max(1, len(a))
    slowa_a = a.split()
    wer = odleglosc(slowa_a, b.split()) / max(1, len(slowa_a))
    ile_pl = sum(a.count(c) for c in POLSKIE)
    zgubione = max(0, ile_pl - sum(b.count(c) for c in POLSKIE))
    print(f"CER {100 * cer:.2f}%  WER {100 * wer:.2f}%  znakow {len(a)}  polskich liter {ile_pl}, brakuje {zgubione}")


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tesseract` · danaco-id-0457 · plik `scripts/cer.py`
