#!/usr/bin/env python3
"""Zapis do rejestru katalogu programów bezpieczny przy pracy wielu agentów naraz.

Każda zmiana: blokada katalog/.blokada-rejestru, kontrola schematu (schemat-rejestru.json),
zapis atomowy (plik tymczasowy w tym samym katalogu, potem rename). Wpis niezgodny ze schematem
jest odrzucany, a plik rejestru zostaje bez zmian.

Użycie:
  danaco-rejestr ustaw <polecenie> <pole> <wartość>     pole wpisu programu (np. opis_wykaz, opis_pelny)
  danaco-rejestr dodaj <plik.json>                       nowy wpis (pole id = zarezerwowany danaco-id z indeksy.json)
  danaco-rejestr dzial <dział> <opis>                    opis dziedziny w dzialy.json
  danaco-rejestr pokaz <polecenie>                       wpis programu (JSON)

Kody wyjścia: 0 - zapisano, 1 - odrzucono (powód na stderr), 2 - błędne wywołanie.
"""
import fcntl
import json
import os
import sys
import tempfile

KATALOG = os.path.dirname(os.path.abspath(__file__))
REJESTR = os.path.join(KATALOG, "rejestr")
BLOKADA = os.path.join(KATALOG, ".blokada-rejestru")
sys.path.insert(0, KATALOG)
import zbuduj_indeks  # noqa: E402  (walidacja według schematu, ta sama co przy budowie indeksu)
import indeksy  # noqa: E402


def zapisz_atomowo(sciezka, dane):
    fd, tymczasowy = tempfile.mkstemp(dir=os.path.dirname(sciezka), prefix=".wpis-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(dane, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.chmod(tymczasowy, 0o664)
    os.replace(tymczasowy, sciezka)


def bledy_schematu(dane):
    schemat = zbuduj_indeks.wczytaj_schemat()
    return zbuduj_indeks.waliduj(dane, schemat, schemat) if schemat else []


def znajdz(polecenie):
    for nazwa in sorted(os.listdir(REJESTR)):
        if not nazwa.endswith(".json"):
            continue
        sciezka = os.path.join(REJESTR, nazwa)
        with open(sciezka, encoding="utf-8") as f:
            dane = json.load(f)
        for w in dane["narzedzia"]:
            if w["polecenie"] == polecenie:
                return sciezka, dane, w
    return None, None, None


def odrzuc(tekst):
    print(f"odrzucono: {tekst}", file=sys.stderr)
    return 1


def ustaw(polecenie, pole, wartosc):
    sciezka, dane, w = znajdz(polecenie)
    if not w:
        return odrzuc(f"brak programu {polecenie!r} w rejestrze")
    if pole in ("polecenie", "id", "dzial"):
        return odrzuc(f"pola {pole} nie zmienia się tym poleceniem")
    w[pole] = wartosc
    bledy = bledy_schematu(dane)
    if bledy:
        return odrzuc("; ".join(bledy[:5]))
    zapisz_atomowo(sciezka, dane)
    print(f"{polecenie}: {pole} zapisane")
    return 0


def dodaj(plik):
    with open(plik, encoding="utf-8") as f:
        wpis = json.load(f)
    polecenie, ident, dzial = wpis.get("polecenie"), wpis.get("id"), wpis.get("dzial")
    if znajdz(polecenie)[2]:
        return odrzuc(f"program {polecenie!r} już jest w rejestrze")
    ind = indeksy.wczytaj_indeksy()
    zasob = ind["indeksy"].get(ident)
    if not zasob or zasob.get("typ") != "program" or zasob.get("stan") != "do-rejestracji":
        return odrzuc(f"{ident} nie jest zarezerwowanym indeksem zasobu do rejestracji")
    sciezka = os.path.join(REJESTR, f"{dzial}.json")
    if not os.path.isfile(sciezka):
        return odrzuc(f"nieznany dział {dzial!r}")
    with open(sciezka, encoding="utf-8") as f:
        dane = json.load(f)
    dane["narzedzia"].append(wpis)
    dane["narzedzia"].sort(key=lambda x: x["polecenie"].encode())
    bledy = bledy_schematu(dane)
    if bledy:
        return odrzuc("; ".join(bledy[:5]))
    zapisz_atomowo(sciezka, dane)
    zasob.update({"nazwa": polecenie, "dzial": dzial, "stan": "aktywny"})
    zapisz_atomowo(indeksy.INDEKSY, ind)
    print(f"{polecenie}: dodany do rejestr/{dzial}.json jako {ident}")
    return 0


def dzial(nazwa, opis):
    sciezka = os.path.join(KATALOG, "dzialy.json")
    with open(sciezka, encoding="utf-8") as f:
        dane = json.load(f)
    if nazwa not in dane:
        return odrzuc(f"nieznany dział {nazwa!r}")
    dane[nazwa] = opis
    zapisz_atomowo(sciezka, dane)
    print(f"dział {nazwa}: opis zapisany")
    return 0


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("ustaw", "dodaj", "dzial", "pokaz"):
        print(__doc__, file=sys.stderr)
        return 2
    if a[0] == "pokaz" and len(a) == 2:
        w = znajdz(a[1])[2]
        print(json.dumps(w, ensure_ascii=False, indent=2) if w else "")
        return 0 if w else 1
    with open(BLOKADA, "a") as blokada:
        fcntl.flock(blokada, fcntl.LOCK_EX)
        if a[0] == "ustaw" and len(a) == 4:
            return ustaw(a[1], a[2], a[3])
        if a[0] == "dodaj" and len(a) == 2:
            return dodaj(a[1])
        if a[0] == "dzial" and len(a) == 3:
            return dzial(a[1], a[2])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
