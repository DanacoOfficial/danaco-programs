#!/usr/bin/env python3
# skill: ocr-vlm
# danaco-id: danaco-id-0422
# program: ocr-vlm
# plik: scripts/sprawdz-liczby.py
"""Porownuje ciagi cyfr (daty, kwoty, numery spraw, numery telefonow) miedzy
dwoma odczytami OCR tej samej strony (np. ocr-vlm i tesseract) i ostrzega
o rozbieznosciach. Liczby to jedyne miejsce, gdzie model VLM potrafi
"wygladzic" tekst do czegos wiarygodnie wygladajacego, ale BLEDNEGO -
dlatego wymagaja osobnej, doslownej weryfikacji, nie tylko oceny sensu zdania.

Uzycie: sprawdz-liczby.py wynik_a.txt wynik_b.txt
Wyjscie: listy ciagow cyfr z obu plikow (w kolejnosci wystapienia) i
roznica (cyfry obecne tylko w jednym z wynikow).
Kod wyjscia: 0 = identyczne zestawy cyfr, 1 = roznica (wymaga sprawdzenia recznego).
"""
import re
import sys

CYFRY = re.compile(r"\d+")


def wyciagnij(tekst: str) -> list[str]:
    # Celowo NIE laczymy grup cyfr rozdzielonych spacja/kropka/ukosnikiem w jeden
    # token (np. "600 111 222" zostaje trzema tokenami "600","111","222") -
    # dzieki temu porownanie dziala niezaleznie od tego, czy dany silnik OCR
    # zwrocil tabele HTML, tekst rozdzielony spacjami czy CSV: separator inny
    # niz cyfra zawsze konczy token po obu stronach.
    return [t for t in CYFRY.findall(tekst) if t]


def main() -> None:
    if len(sys.argv) != 3 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if len(sys.argv) != 3 else 2)
    a_plik, b_plik = sys.argv[1], sys.argv[2]
    with open(a_plik, encoding="utf-8") as f:
        a = wyciagnij(f.read())
    with open(b_plik, encoding="utf-8") as f:
        b = wyciagnij(f.read())
    sa, sb = set(a), set(b)
    tylko_a = sa - sb
    tylko_b = sb - sa
    print(f"{a_plik}: {len(a)} ciagow cyfr -> {sorted(sa)}")
    print(f"{b_plik}: {len(b)} ciagow cyfr -> {sorted(sb)}")
    if tylko_a or tylko_b:
        print("ROZBIEZNOSC - sprawdz recznie w oryginale:")
        if tylko_a:
            print(f"  tylko w {a_plik}: {sorted(tylko_a)}")
        if tylko_b:
            print(f"  tylko w {b_plik}: {sorted(tylko_b)}")
        sys.exit(1)
    print("Zgodnosc zestawow cyfr (kolejnosc i powtorzenia nie sa sprawdzane).")
    sys.exit(0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ocr-vlm` · danaco-id-0422 · plik `scripts/sprawdz-liczby.py`
