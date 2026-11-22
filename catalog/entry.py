#!/usr/bin/env python3
# Copyright (c) 2026 Danaco Official | Danaco Holding Group Sp. z o.o. All rights reserved.
# Use is subject to license terms: see the LICENSE file or https://www.danaco-group.pl
# https://github.com/DanacoOfficial | support@danaco-group.pl
"""Zapis do rejestru katalogu programów bezpieczny przy pracy wielu agentów naraz.

Każda zmiana: blokada catalog/.registry-lock (flock), kontrola zmienianego wpisu według schematu
(registry-schema.json, pozycja narzedzia.items) i standardu 2 (build_index.sprawdz_standard),
zapis atomowy (plik tymczasowy w tym samym katalogu, potem rename). Plik rejestru jest wczytywany
dopiero pod blokadą, więc równoległe zapisy różnych wpisów tego samego pliku (np. registry/kod.json)
nie gubią się. Wpis niezgodny ze schematem jest odrzucany, a pliki zostają bez zmian. Kontrolowany jest
tylko zmieniany wpis: błędy innych wpisów tego samego pliku (okres przejściowy) nie blokują zapisu.

Użycie:
  danaco-registry pokaz <polecenie>                          wpis programu (JSON)
  danaco-registry ustaw <polecenie> <pole> <wartość> [--json] pole wpisu; --json: wartość jako JSON (lista, liczba)
  danaco-registry usun-pole <polecenie> <pole>               usunięcie pola wpisu
  danaco-registry zastap <plik.json>                         cały wpis z pliku (polecenie, id i dzial bez zmian;
                                                            skill_optional i skill_required przeniesione, gdy plik ich nie podaje)
  danaco-registry dodaj <plik.json>                          nowy wpis (pole id = zarezerwowany danaco-id z indexes.json)
  danaco-registry usun <polecenie>                           usunięcie wpisu; indeks dostaje stan "retired"
  danaco-registry przenies <polecenie> <dział>               przeniesienie wpisu do registry/<dział>.json (+ indexes.json)
  danaco-registry alias <nazwa> <alias_of> <rodzaj> [<ścieżka>]  nakładka jako alias w aliases.json
                                                            (rodzaj: alias | wersja | polecenie-pakietu)
  danaco-registry usun-alias <nazwa>                         usunięcie aliasu z aliases.json
  danaco-registry dzial <dział> <opis>                       opis dziedziny w categories.json (450–500 znaków)

Kody wyjścia: 0 - zapisano, 1 - odrzucono (powód na stderr), 2 - błędne wywołanie.
"""
import fcntl
import json
import os
import sys
import tempfile

KATALOG = os.path.dirname(os.path.abspath(__file__))
REJESTR = os.path.join(KATALOG, "registry")
ALIASY = os.path.join(KATALOG, "aliases.json")
DZIALY = os.path.join(KATALOG, "categories.json")
BLOKADA = os.path.join(KATALOG, ".registry-lock")
BIN = "/danaco-nexus/danaco-programs/bin"
sys.path.insert(0, KATALOG)
import build_index  # noqa: E402  (walidacja według schematu, ta sama co przy budowie indeksu)
import indexes  # noqa: E402

POLA_STALE = ("command", "id", "category")
# Pola ustawiane poza przepisywaniem wpisu (decyzje właściciela): `zastap` przenosi je ze starego wpisu,
# gdy nowy ich nie podaje. Pola skill_optional i skill_required wykluczają się (kontrola w build_index.waliduj).
POLA_PRZENOSZONE = ("skill_optional", "skill_required")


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
    schemat = build_index.wczytaj_schemat()
    if not schemat:
        return ["nie wczytano schematu"]
    wzor = schemat["properties"]["tools"]["items"]
    bledy = build_index.waliduj(w, wzor, schemat, f"${w.get('command', '?')}")
    if w.get("skill") and not os.path.isfile(os.path.join(build_index.SKILLE, w["skill"], "SKILL.md")):
        bledy.append(f"skill {w['skill']!r} nie ma skills/{w['skill']}/SKILL.md")
    if w.get("standard") == build_index.STANDARD:
        bledy += build_index.sprawdz_standard(w)
    return bledy


def znajdz(polecenie):
    for nazwa in sorted(os.listdir(REJESTR)):
        if not nazwa.endswith(".json"):
            continue
        sciezka = os.path.join(REJESTR, nazwa)
        dane = wczytaj_json(sciezka)
        for i, w in enumerate(dane["tools"]):
            if w["command"] == polecenie:
                return sciezka, dane, i
    return None, None, None


def odrzuc(tekst):
    print(f"odrzucono: {tekst}", file=sys.stderr)
    return 1


def zapisz_wpis(sciezka, dane, i, nowy):
    bledy = bledy_wpisu(nowy)
    if bledy:
        return odrzuc("; ".join(bledy[:5]))
    dane["tools"][i] = nowy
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
    nowy = dict(dane["tools"][i], **{pole: wartosc})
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
    nowy = {k: v for k, v in dane["tools"][i].items() if k != pole}
    if zapisz_wpis(sciezka, dane, i, nowy):
        return 1
    print(f"{polecenie}: pole {pole} usunięte")
    return 0


def zastap(plik):
    nowy = wczytaj_json(plik)
    sciezka, dane, i = znajdz(nowy.get("command"))
    if sciezka is None:
        return odrzuc(f"brak programu {nowy.get('command')!r} w rejestrze (nowy wpis: dodaj)")
    stary = dane["tools"][i]
    for pole in POLA_STALE:
        if nowy.get(pole) != stary.get(pole):
            return odrzuc(f"pole {pole} różni się od wpisu w rejestrze ({stary.get(pole)!r})")
    for pole in POLA_PRZENOSZONE:
        if pole in stary and pole not in nowy:
            nowy[pole] = stary[pole]
    if zapisz_wpis(sciezka, dane, i, nowy):
        return 1
    print(f"{nowy['command']}: wpis zastąpiony")
    return 0


def dodaj(plik):
    wpis = wczytaj_json(plik)
    polecenie, ident, dzial = wpis.get("command"), wpis.get("id"), wpis.get("category")
    if znajdz(polecenie)[0]:
        return odrzuc(f"program {polecenie!r} już jest w rejestrze")
    ind = indexes.load_indexes()
    zasob = ind["indexes"].get(ident)
    if not zasob or zasob.get("type") != "program" or zasob.get("state") != "pending-registration":
        return odrzuc(f"{ident} nie jest zarezerwowanym indeksem zasobu do rejestracji")
    sciezka = os.path.join(REJESTR, f"{dzial}.json")
    if not os.path.isfile(sciezka):
        return odrzuc(f"nieznany dział {dzial!r}")
    bledy = bledy_wpisu(wpis)
    if bledy:
        return odrzuc("; ".join(bledy[:5]))
    dane = wczytaj_json(sciezka)
    dane["tools"].append(wpis)
    dane["tools"].sort(key=lambda x: x["command"].encode())
    zapisz_atomowo(sciezka, dane)
    zasob.update({"name": polecenie, "category": dzial, "state": "active"})
    zapisz_atomowo(indexes.INDEXES_FILE, ind)
    print(f"{polecenie}: dodany do registry/{dzial}.json jako {ident}")
    return 0


def usun(polecenie):
    sciezka, dane, i = znajdz(polecenie)
    if sciezka is None:
        return odrzuc(f"brak programu {polecenie!r} w rejestrze")
    aliasy = [n for n, a in wczytaj_json(ALIASY)["aliases"].items() if a.get("alias_of") == polecenie]
    if aliasy:
        return odrzuc(f"aliases.json wskazuje ten program ({', '.join(aliasy)}) - najpierw usun-alias albo alias na inny program")
    ident = dane["tools"][i].get("id")
    del dane["tools"][i]
    zapisz_atomowo(sciezka, dane)
    ind = indexes.load_indexes()
    if ident in ind["indexes"]:
        ind["indexes"][ident]["state"] = "retired"
        zapisz_atomowo(indexes.INDEXES_FILE, ind)
    print(f"{polecenie}: usunięty z {os.path.basename(sciezka)}, {ident} wycofany")
    return 0


def przenies(polecenie, dzial):
    sciezka, dane, i = znajdz(polecenie)
    if sciezka is None:
        return odrzuc(f"brak programu {polecenie!r} w rejestrze")
    cel = os.path.join(REJESTR, f"{dzial}.json")
    if not os.path.isfile(cel):
        return odrzuc(f"brak pliku registry/{dzial}.json (nowy dział: najpierw schemat i categories.json)")
    if cel == sciezka:
        return odrzuc(f"{polecenie} już jest w dziale {dzial}")
    wpis = dict(dane["tools"][i], category=dzial)
    bledy = bledy_wpisu(wpis)
    if bledy:
        return odrzuc("; ".join(bledy[:5]))
    docelowy = wczytaj_json(cel)
    docelowy["tools"].append(wpis)
    docelowy["tools"].sort(key=lambda x: x["command"].encode())
    zapisz_atomowo(cel, docelowy)
    del dane["tools"][i]
    zapisz_atomowo(sciezka, dane)
    ind = indexes.load_indexes()
    if wpis.get("id") in ind["indexes"]:
        ind["indexes"][wpis["id"]]["category"] = dzial
        zapisz_atomowo(indexes.INDEXES_FILE, ind)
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
    wpis_aliasu = {"alias_of": alias_of, "path": sciezka_aliasu, "kind": rodzaj}
    schemat = build_index.wczytaj_schemat()
    bledy = build_index.waliduj(wpis_aliasu, schemat["$defs"]["alias"], schemat, nazwa)
    if bledy:
        return odrzuc("; ".join(bledy))
    glowny = dane["tools"][i]
    lista = sorted(set(glowny.get("aliases", [])) | {nazwa}, key=str.lower)
    nowy = dict(glowny, aliasy=lista)
    bledy = bledy_wpisu(nowy)
    if bledy:
        return odrzuc("; ".join(bledy[:5]))
    wszystkie = wczytaj_json(ALIASY)
    wszystkie["aliases"][nazwa] = wpis_aliasu
    wszystkie["aliases"] = dict(sorted(wszystkie["aliases"].items(), key=lambda x: x[0].lower()))
    zapisz_atomowo(ALIASY, wszystkie)
    dane["tools"][i] = nowy
    zapisz_atomowo(sciezka, dane)
    print(f"{nazwa}: alias ({rodzaj}) programu {alias_of}")
    return 0


def usun_alias(nazwa):
    wszystkie = wczytaj_json(ALIASY)
    a = wszystkie["aliases"].pop(nazwa, None)
    if a is None:
        return odrzuc(f"brak aliasu {nazwa!r} w aliases.json")
    zapisz_atomowo(ALIASY, wszystkie)
    sciezka, dane, i = znajdz(a.get("alias_of"))
    if sciezka is not None and nazwa in dane["tools"][i].get("aliases", []):
        glowny = dane["tools"][i]
        lista = [x for x in glowny["aliases"] if x != nazwa]
        dane["tools"][i] = dict(glowny, aliasy=lista) if lista else {k: v for k, v in glowny.items() if k != "aliases"}
        zapisz_atomowo(sciezka, dane)
    print(f"{nazwa}: alias usunięty")
    return 0


def dzial(nazwa, opis):
    dane = wczytaj_json(DZIALY)
    if nazwa not in dane:
        return odrzuc(f"nieznany dział {nazwa!r}")
    od, do = build_index.DLUGOSC_OPISU_DZIALU
    if not od <= len(opis) <= do or "\n" in opis:
        return odrzuc(f"opis ma {len(opis)} znaków, wymagane {od}–{do} w jednym wierszu")
    dane[nazwa] = opis
    zapisz_atomowo(DZIALY, dane)
    print(f"dział {nazwa}: opis zapisany")
    return 0


POLECENIA = {
    "ustaw": (ustaw, (3,)), "usun-pole": (usun_pole, (2,)), "zastap": (zastap, (1,)), "dodaj": (dodaj, (1,)),
    "usun": (usun, (1,)), "przenies": (przenies, (2,)), "alias": (alias, (3, 4)), "usun-alias": (usun_alias, (1,)),
    "category": (dzial, (2,)),
}


def main():
    a = sys.argv[1:]
    if a and a[0] == "pokaz" and len(a) == 2:
        sciezka, dane, i = znajdz(a[1])
        print(json.dumps(dane["tools"][i], ensure_ascii=False, indent=2) if sciezka else "")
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
