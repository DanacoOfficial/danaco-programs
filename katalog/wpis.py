#!/usr/bin/env python3
"""Zapis do rejestru katalogu programów bezpieczny przy pracy wielu agentów naraz.

Każda zmiana: blokada katalog/.blokada-rejestru (flock), kontrola zmienianego wpisu według schematu
(schemat-rejestru.json, pozycja narzedzia.items) i standardu 2 (zbuduj_indeks.sprawdz_standard),
zapis atomowy (plik tymczasowy w tym samym katalogu, potem rename). Plik rejestru jest wczytywany
dopiero pod blokadą, więc równoległe zapisy różnych wpisów tego samego pliku (np. rejestr/kod.json)
nie gubią się. Wpis niezgodny ze schematem jest odrzucany, a pliki zostają bez zmian. Kontrolowany jest
tylko zmieniany wpis: błędy innych wpisów tego samego pliku (okres przejściowy) nie blokują zapisu.

Użycie:
  danaco-rejestr pokaz <polecenie>                          wpis programu (JSON)
  danaco-rejestr ustaw <polecenie> <pole> <wartość> [--json] pole wpisu; --json: wartość jako JSON (lista, liczba)
  danaco-rejestr usun-pole <polecenie> <pole>               usunięcie pola wpisu
  danaco-rejestr zastap <plik.json>                         cały wpis z pliku (polecenie, id i dzial bez zmian;
                                                            skill_opcjonalny przeniesiony, gdy plik go nie podaje)
  danaco-rejestr dodaj <plik.json>                          nowy wpis (pole id = zarezerwowany danaco-id z indeksy.json)
  danaco-rejestr usun <polecenie>                           usunięcie wpisu; indeks dostaje stan "wycofany"
  danaco-rejestr przenies <polecenie> <dział>               przeniesienie wpisu do rejestr/<dział>.json (+ indeksy.json)
  danaco-rejestr alias <nazwa> <alias_of> <rodzaj> [<ścieżka>]  nakładka jako alias w aliasy.json
                                                            (rodzaj: alias | wersja | polecenie-pakietu)
  danaco-rejestr usun-alias <nazwa>                         usunięcie aliasu z aliasy.json
  danaco-rejestr dzial <dział> <opis>                       opis dziedziny w dzialy.json (450–500 znaków)

Kody wyjścia: 0 - zapisano, 1 - odrzucono (powód na stderr), 2 - błędne wywołanie.
"""
import fcntl
import json
import os
import sys
import tempfile

KATALOG = os.path.dirname(os.path.abspath(__file__))
REJESTR = os.path.join(KATALOG, "rejestr")
ALIASY = os.path.join(KATALOG, "aliasy.json")
DZIALY = os.path.join(KATALOG, "dzialy.json")
BLOKADA = os.path.join(KATALOG, ".blokada-rejestru")
BIN = "/danaco-nexus/danaco-programs/bin"
sys.path.insert(0, KATALOG)
import zbuduj_indeks  # noqa: E402  (walidacja według schematu, ta sama co przy budowie indeksu)
import indeksy  # noqa: E402

POLA_STALE = ("polecenie", "id", "dzial")
# Pola ustawiane poza przepisywaniem wpisu (decyzje właściciela): `zastap` przenosi je ze starego wpisu,
# gdy nowy ich nie podaje.
POLA_PRZENOSZONE = ("skill_opcjonalny",)


def wczytaj_json(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return json.load(f)


def zapisz_atomowo(sciezka, dane):
    fd, tymczasowy = tempfile.mkstemp(dir=os.path.dirname(sciezka), prefix=".wpis-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(dane, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.chmod(tymczasowy, 0o664)
    os.replace(tymczasowy, sciezka)


def bledy_wpisu(w):
    schemat = zbuduj_indeks.wczytaj_schemat()
    if not schemat:
        return ["nie wczytano schematu"]
    wzor = schemat["properties"]["narzedzia"]["items"]
    bledy = zbuduj_indeks.waliduj(w, wzor, schemat, f"${w.get('polecenie', '?')}")
    if w.get("skill") and not os.path.isfile(os.path.join(zbuduj_indeks.SKILLE, w["skill"], "SKILL.md")):
        bledy.append(f"skill {w['skill']!r} nie ma skille/{w['skill']}/SKILL.md")
    if w.get("standard") == zbuduj_indeks.STANDARD:
        bledy += zbuduj_indeks.sprawdz_standard(w)
    return bledy


def znajdz(polecenie):
    for nazwa in sorted(os.listdir(REJESTR)):
        if not nazwa.endswith(".json"):
            continue
        sciezka = os.path.join(REJESTR, nazwa)
        dane = wczytaj_json(sciezka)
        for i, w in enumerate(dane["narzedzia"]):
            if w["polecenie"] == polecenie:
                return sciezka, dane, i
    return None, None, None


def odrzuc(tekst):
    print(f"odrzucono: {tekst}", file=sys.stderr)
    return 1


def zapisz_wpis(sciezka, dane, i, nowy):
    bledy = bledy_wpisu(nowy)
    if bledy:
        return odrzuc("; ".join(bledy[:5]))
    dane["narzedzia"][i] = nowy
    zapisz_atomowo(sciezka, dane)
    return 0


def ustaw(polecenie, pole, wartosc, jako_json):
    sciezka, dane, i = znajdz(polecenie)
    if sciezka is None:
        return odrzuc(f"brak programu {polecenie!r} w rejestrze")
    if pole in POLA_STALE:
        return odrzuc(f"pola {pole} nie zmienia się tym poleceniem (przeniesienie: przenies)")
    if jako_json:
        try:
            wartosc = json.loads(wartosc)
        except ValueError as e:
            return odrzuc(f"wartość nie jest poprawnym JSON: {e}")
    nowy = dict(dane["narzedzia"][i], **{pole: wartosc})
    if zapisz_wpis(sciezka, dane, i, nowy):
        return 1
    print(f"{polecenie}: {pole} zapisane")
    return 0


def usun_pole(polecenie, pole):
    sciezka, dane, i = znajdz(polecenie)
    if sciezka is None:
        return odrzuc(f"brak programu {polecenie!r} w rejestrze")
    if pole in POLA_STALE:
        return odrzuc(f"pola {pole} nie można usunąć")
    nowy = {k: v for k, v in dane["narzedzia"][i].items() if k != pole}
    if zapisz_wpis(sciezka, dane, i, nowy):
        return 1
    print(f"{polecenie}: pole {pole} usunięte")
    return 0


def zastap(plik):
    nowy = wczytaj_json(plik)
    sciezka, dane, i = znajdz(nowy.get("polecenie"))
    if sciezka is None:
        return odrzuc(f"brak programu {nowy.get('polecenie')!r} w rejestrze (nowy wpis: dodaj)")
    stary = dane["narzedzia"][i]
    for pole in POLA_STALE:
        if nowy.get(pole) != stary.get(pole):
            return odrzuc(f"pole {pole} różni się od wpisu w rejestrze ({stary.get(pole)!r})")
    for pole in POLA_PRZENOSZONE:
        if pole in stary and pole not in nowy:
            nowy[pole] = stary[pole]
    if zapisz_wpis(sciezka, dane, i, nowy):
        return 1
    print(f"{nowy['polecenie']}: wpis zastąpiony")
    return 0


def dodaj(plik):
    wpis = wczytaj_json(plik)
    polecenie, ident, dzial = wpis.get("polecenie"), wpis.get("id"), wpis.get("dzial")
    if znajdz(polecenie)[0]:
        return odrzuc(f"program {polecenie!r} już jest w rejestrze")
    ind = indeksy.wczytaj_indeksy()
    zasob = ind["indeksy"].get(ident)
    if not zasob or zasob.get("typ") != "program" or zasob.get("stan") != "do-rejestracji":
        return odrzuc(f"{ident} nie jest zarezerwowanym indeksem zasobu do rejestracji")
    sciezka = os.path.join(REJESTR, f"{dzial}.json")
    if not os.path.isfile(sciezka):
        return odrzuc(f"nieznany dział {dzial!r}")
    bledy = bledy_wpisu(wpis)
    if bledy:
        return odrzuc("; ".join(bledy[:5]))
    dane = wczytaj_json(sciezka)
    dane["narzedzia"].append(wpis)
    dane["narzedzia"].sort(key=lambda x: x["polecenie"].encode())
    zapisz_atomowo(sciezka, dane)
    zasob.update({"nazwa": polecenie, "dzial": dzial, "stan": "aktywny"})
    zapisz_atomowo(indeksy.INDEKSY, ind)
    print(f"{polecenie}: dodany do rejestr/{dzial}.json jako {ident}")
    return 0


def usun(polecenie):
    sciezka, dane, i = znajdz(polecenie)
    if sciezka is None:
        return odrzuc(f"brak programu {polecenie!r} w rejestrze")
    aliasy = [n for n, a in wczytaj_json(ALIASY)["aliasy"].items() if a.get("alias_of") == polecenie]
    if aliasy:
        return odrzuc(f"aliasy.json wskazuje ten program ({', '.join(aliasy)}) - najpierw usun-alias albo alias na inny program")
    ident = dane["narzedzia"][i].get("id")
    del dane["narzedzia"][i]
    zapisz_atomowo(sciezka, dane)
    ind = indeksy.wczytaj_indeksy()
    if ident in ind["indeksy"]:
        ind["indeksy"][ident]["stan"] = "wycofany"
        zapisz_atomowo(indeksy.INDEKSY, ind)
    print(f"{polecenie}: usunięty z {os.path.basename(sciezka)}, {ident} wycofany")
    return 0


def przenies(polecenie, dzial):
    sciezka, dane, i = znajdz(polecenie)
    if sciezka is None:
        return odrzuc(f"brak programu {polecenie!r} w rejestrze")
    cel = os.path.join(REJESTR, f"{dzial}.json")
    if not os.path.isfile(cel):
        return odrzuc(f"brak pliku rejestr/{dzial}.json (nowy dział: najpierw schemat i dzialy.json)")
    if cel == sciezka:
        return odrzuc(f"{polecenie} już jest w dziale {dzial}")
    wpis = dict(dane["narzedzia"][i], dzial=dzial)
    bledy = bledy_wpisu(wpis)
    if bledy:
        return odrzuc("; ".join(bledy[:5]))
    docelowy = wczytaj_json(cel)
    docelowy["narzedzia"].append(wpis)
    docelowy["narzedzia"].sort(key=lambda x: x["polecenie"].encode())
    zapisz_atomowo(cel, docelowy)
    del dane["narzedzia"][i]
    zapisz_atomowo(sciezka, dane)
    ind = indeksy.wczytaj_indeksy()
    if wpis.get("id") in ind["indeksy"]:
        ind["indeksy"][wpis["id"]]["dzial"] = dzial
        zapisz_atomowo(indeksy.INDEKSY, ind)
    print(f"{polecenie}: przeniesiony z {os.path.basename(sciezka)} do {dzial}.json")
    return 0


def alias(nazwa, alias_of, rodzaj, sciezka_aliasu=None):
    sciezka_aliasu = sciezka_aliasu or os.path.join(BIN, nazwa)
    if znajdz(nazwa)[0]:
        return odrzuc(f"{nazwa} ma własny wpis w rejestrze - najpierw usun {nazwa}")
    sciezka, dane, i = znajdz(alias_of)
    if sciezka is None:
        return odrzuc(f"alias_of {alias_of!r} nie jest pozycją rejestru")
    if not os.path.exists(sciezka_aliasu):
        return odrzuc(f"brak ścieżki {sciezka_aliasu}")
    wpis_aliasu = {"alias_of": alias_of, "sciezka": sciezka_aliasu, "rodzaj": rodzaj}
    schemat = zbuduj_indeks.wczytaj_schemat()
    bledy = zbuduj_indeks.waliduj(wpis_aliasu, schemat["$defs"]["alias"], schemat, nazwa)
    if bledy:
        return odrzuc("; ".join(bledy))
    glowny = dane["narzedzia"][i]
    lista = sorted(set(glowny.get("aliasy", [])) | {nazwa}, key=str.lower)
    nowy = dict(glowny, aliasy=lista)
    bledy = bledy_wpisu(nowy)
    if bledy:
        return odrzuc("; ".join(bledy[:5]))
    wszystkie = wczytaj_json(ALIASY)
    wszystkie["aliasy"][nazwa] = wpis_aliasu
    wszystkie["aliasy"] = dict(sorted(wszystkie["aliasy"].items(), key=lambda x: x[0].lower()))
    zapisz_atomowo(ALIASY, wszystkie)
    dane["narzedzia"][i] = nowy
    zapisz_atomowo(sciezka, dane)
    print(f"{nazwa}: alias ({rodzaj}) programu {alias_of}")
    return 0


def usun_alias(nazwa):
    wszystkie = wczytaj_json(ALIASY)
    a = wszystkie["aliasy"].pop(nazwa, None)
    if a is None:
        return odrzuc(f"brak aliasu {nazwa!r} w aliasy.json")
    zapisz_atomowo(ALIASY, wszystkie)
    sciezka, dane, i = znajdz(a.get("alias_of"))
    if sciezka is not None and nazwa in dane["narzedzia"][i].get("aliasy", []):
        glowny = dane["narzedzia"][i]
        lista = [x for x in glowny["aliasy"] if x != nazwa]
        dane["narzedzia"][i] = dict(glowny, aliasy=lista) if lista else {k: v for k, v in glowny.items() if k != "aliasy"}
        zapisz_atomowo(sciezka, dane)
    print(f"{nazwa}: alias usunięty")
    return 0


def dzial(nazwa, opis):
    dane = wczytaj_json(DZIALY)
    if nazwa not in dane:
        return odrzuc(f"nieznany dział {nazwa!r}")
    od, do = zbuduj_indeks.DLUGOSC_OPISU_DZIALU
    if not od <= len(opis) <= do or "\n" in opis:
        return odrzuc(f"opis ma {len(opis)} znaków, wymagane {od}–{do} w jednym wierszu")
    dane[nazwa] = opis
    zapisz_atomowo(DZIALY, dane)
    print(f"dział {nazwa}: opis zapisany")
    return 0


POLECENIA = {
    "ustaw": (ustaw, (3,)), "usun-pole": (usun_pole, (2,)), "zastap": (zastap, (1,)), "dodaj": (dodaj, (1,)),
    "usun": (usun, (1,)), "przenies": (przenies, (2,)), "alias": (alias, (3, 4)), "usun-alias": (usun_alias, (1,)),
    "dzial": (dzial, (2,)),
}


def main():
    a = sys.argv[1:]
    if a and a[0] == "pokaz" and len(a) == 2:
        sciezka, dane, i = znajdz(a[1])
        print(json.dumps(dane["narzedzia"][i], ensure_ascii=False, indent=2) if sciezka else "")
        return 0 if sciezka else 1
    if not a or a[0] not in POLECENIA:
        print(__doc__, file=sys.stderr)
        return 2
    funkcja, liczby = POLECENIA[a[0]]
    argumenty = [x for x in a[1:] if x != "--json"]
    if len(argumenty) not in liczby or ("--json" in a and a[0] != "ustaw"):
        print(__doc__, file=sys.stderr)
        return 2
    if a[0] == "ustaw":
        argumenty.append("--json" in a)
    with open(BLOKADA, "a") as blokada:
        fcntl.flock(blokada, fcntl.LOCK_EX)
        return funkcja(*argumenty)


if __name__ == "__main__":
    sys.exit(main())
