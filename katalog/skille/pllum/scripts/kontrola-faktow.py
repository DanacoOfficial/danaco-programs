# skill: pllum
# danaco-id: danaco-id-0044
# program: pllum
# plik: scripts/kontrola-faktow.py
import re
import sys

MIESIACE = "stycz lut mar kwiet maj czerw lip sierp wrze pazdzier listop grud".split()
ZWROTY = {"Szanowni", "Szanowny", "Szanowna", "Państwo", "Państwa", "Państwu", "Pan", "Pani", "Pana", "Panu", "Panie"}
BEZ_OGONKOW = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")
POCZATEK_ZDANIA = re.compile(r"(?:^|[.!?]\s+|\n)\s*(\w+)")
SLADY = re.compile(r"\[end of text\]|\[[A-Za-ząćęłńóśźżĄĆĘŁŃÓŚŹŻ ]+\]|</?s>|<\|[^|]*\|>")
NAZWA = re.compile(r"\b[A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]+(?:[ \t]+[A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]+)*\b")


def fakty(tekst):
    liczby = set(re.findall(r"\d+(?:[.,/-]\d+)*", tekst))
    nazwy = set(NAZWA.findall(tekst)) | set(re.findall(r"\b[A-ZĄĆĘŁŃÓŚŹŻ]{2,}\b", tekst))
    poczatki = set(POCZATEK_ZDANIA.findall(tekst))
    nazwy = {n for n in nazwy if n not in poczatki and not set(n.split()) <= ZWROTY}
    nazwy = {" ".join(w for w in n.split() if w not in ZWROTY) for n in nazwy}
    bez = tekst.translate(BEZ_OGONKOW)
    miesiace = {m for m in MIESIACE if re.search(m, bez, re.I)}
    return liczby, nazwy, miesiace


def uciety(wynik):
    tresc = re.sub(r"\[end of text\]\s*$", "", wynik.strip()).strip()
    if not tresc or tresc[-1] in ".!?:)»”\"":
        return ""
    if re.search(r"\n\s*\S+(\s+\S+){0,3}$", tresc):
        return ""
    return tresc[-60:]


def main():
    if len(sys.argv) != 3:
        print("użycie: kontrola-faktow.py ŹRÓDŁO.txt WYNIK.txt", file=sys.stderr)
        sys.exit(64)
    with open(sys.argv[1], encoding="utf-8") as plik:
        zrodlo = plik.read()
    with open(sys.argv[2], encoding="utf-8") as plik:
        wynik = plik.read()
    lz, nz, mz = fakty(zrodlo)
    lw, nw, mw = fakty(wynik)
    kod = 0
    zgubione = sorted(lz - lw) + sorted(mz - mw)
    dodane = sorted(lw - lz) + sorted(mw - mz)
    dodane += sorted(n for n in nw - nz if n.lower() not in zrodlo.lower())
    slady = sorted(set(SLADY.findall(wynik)))
    koniec = uciety(wynik)
    if zgubione:
        print("ZGUBIONO:", ", ".join(zgubione))
        kod = 2
    if slady:
        print("ŚLADY MODELU:", ", ".join(slady))
        kod = 2
    if koniec:
        print("UCIĘTE? tekst nie kończy się znakiem końca zdania:", koniec)
        kod = 2
    if dodane:
        print("DODANO (sprawdź, czy nie zmyślone):", ", ".join(dodane))
        kod = kod or 1
    if kod == 0:
        print("OK: liczby, daty i nazwy zgodne")
    sys.exit(kod)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pllum` · danaco-id-0044 · plik `scripts/kontrola-faktow.py`
