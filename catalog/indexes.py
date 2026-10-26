#!/usr/bin/env python3
"""Indeksy zasobów katalogu programów: danaco-id-NNNN dla każdego programu i maszyny wirtualnej.

Plik catalog/indexes.json jest jedynym źródłem numerów. Numer nadaje się raz i nigdy nie używa
ponownie, także po usunięciu zasobu (wpis dostaje wtedy "stan": "wycofany"). Programy rejestru
mają ten sam numer w polu "id" swojego wpisu w catalog/registry/<dzial>.json.

Uruchomienie (pod blokadą rejestru):
  flock /danaco-nexus/danaco-programs/catalog/.blokada-rejestru python3 /danaco-nexus/danaco-programs/catalog/indexes.py nadaj
  python3 /danaco-nexus/danaco-programs/catalog/indexes.py zarezerwuj <typ> <nazwa> [--category D] [--zrodlo SKILL]
  python3 /danaco-nexus/danaco-programs/catalog/indexes.py sprawdz
  python3 /danaco-nexus/danaco-programs/catalog/indexes.py pokaz <nazwa|danaco-id-NNNN>

Kody wyjścia: 0 - zgodne, 1 - niezgodności (wypisane), 2 - błędne wywołanie.
"""
import argparse
import json
import os
import re
import sys
import tempfile

KATALOG = os.path.dirname(os.path.abspath(__file__))
REJESTR = os.path.join(KATALOG, "registry")
INDEKSY = os.path.join(KATALOG, "indexes.json")
WZOR_ID = re.compile(r"^danaco-id-\d{4}$")
TYPY = ("program", "maszyna")
STANY = ("aktywny", "do-rejestracji", "wycofany")
OPIS = ("Indeksy zasobów katalogu programów (danaco-id-NNNN). Numer nadaje się raz i nigdy nie używa "
        "ponownie. Zmiany wyłącznie przez catalog/indexes.py.")


def numer(identyfikator):
    return int(identyfikator.rsplit("-", 1)[1])


def identyfikator(n):
    return f"danaco-id-{n:04d}"


def zapisz_json(sciezka, dane):
    katalog = os.path.dirname(sciezka)
    fd, tymczasowy = tempfile.mkstemp(dir=katalog, prefix=".indeksy-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(dane, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.chmod(tymczasowy, 0o664)
    os.replace(tymczasowy, sciezka)


def wczytaj_indeksy():
    if not os.path.exists(INDEKSY):
        return {"_opis": OPIS, "nastepny": 1, "indeksy": {}}
    with open(INDEKSY, encoding="utf-8") as f:
        return json.load(f)


def wczytaj_rejestr():
    pliki = {}
    for nazwa in sorted(os.listdir(REJESTR)):
        if nazwa.endswith(".json"):
            with open(os.path.join(REJESTR, nazwa), encoding="utf-8") as f:
                pliki[nazwa] = json.load(f)
    return pliki


def po_nazwie(indeksy, typ, nazwa):
    for ident, wpis in indeksy["indeksy"].items():
        if wpis.get("typ") == typ and wpis.get("nazwa") == nazwa and wpis.get("stan") != "wycofany":
            return ident
    return None


def nowy(indeksy, wpis):
    ident = identyfikator(indeksy["nastepny"])
    if ident in indeksy["indeksy"]:
        raise SystemExit(f"indexes.json: {ident} już istnieje, a 'nastepny' wskazuje na niego")
    indeksy["indeksy"][ident] = wpis
    indeksy["nastepny"] += 1
    return ident


def nadaj(_args):
    """Nadaje numery wpisom rejestru bez pola id (kolejność: dział, potem polecenie bajtowo)."""
    indeksy = wczytaj_indeksy()
    rejestr = wczytaj_rejestr()
    wpisy = sorted(((plik, w) for plik, d in rejestr.items() for w in d["tools"]),
                   key=lambda pw: (pw[1]["category"], pw[1]["command"].encode()))
    nadane = 0
    for _plik, w in wpisy:
        if w.get("id"):
            continue
        ident = po_nazwie(indeksy, "program", w["command"])
        if ident:
            indeksy["indeksy"][ident].update({"category": w["category"], "stan": "aktywny"})
        else:
            ident = nowy(indeksy, {"typ": "program", "nazwa": w["command"], "category": w["category"], "stan": "aktywny"})
        w["id"] = ident
        nadane += 1
    for plik, dane in rejestr.items():
        for w in dane["tools"]:
            ident = w.get("id")
            if ident:
                # pole id stoi zaraz po poleceniu - czytelny wpis
                uporzadkowany = {"command": w["command"], "id": ident}
                uporzadkowany.update({k: v for k, v in w.items() if k not in ("command", "id")})
                w.clear()
                w.update(uporzadkowany)
        zapisz_json(os.path.join(REJESTR, plik), dane)
    zapisz_json(INDEKSY, indeksy)
    print(f"nadano: {nadane}, następny wolny: {identyfikator(indeksy['nastepny'])}")
    return sprawdz(None)


def zarezerwuj(args):
    indeksy = wczytaj_indeksy()
    if args.typ not in TYPY:
        print(f"typ musi być jednym z: {', '.join(TYPY)}", file=sys.stderr)
        return 2
    ident = po_nazwie(indeksy, args.typ, args.nazwa)
    if not ident:
        wpis = {"typ": args.typ, "nazwa": args.nazwa, "category": args.category,
                "stan": "do-rejestracji" if args.typ == "program" else "aktywny"}
        if args.zrodlo:
            wpis["zrodlo_skilla"] = args.zrodlo
        ident = nowy(indeksy, wpis)
        zapisz_json(INDEKSY, indeksy)
    print(ident)
    return 0


def sprawdz(_args):
    indeksy = wczytaj_indeksy()
    rejestr = wczytaj_rejestr()
    bledy = []
    max_numer = 0
    for ident, wpis in indeksy["indeksy"].items():
        if not WZOR_ID.match(ident):
            bledy.append(f"indexes.json: zły format numeru {ident}")
            continue
        max_numer = max(max_numer, numer(ident))
        if wpis.get("typ") not in TYPY:
            bledy.append(f"indexes.json: {ident}: typ {wpis.get('typ')!r}")
        if wpis.get("stan") not in STANY:
            bledy.append(f"indexes.json: {ident}: stan {wpis.get('stan')!r}")
    if indeksy["nastepny"] <= max_numer:
        bledy.append(f"indexes.json: nastepny={indeksy['nastepny']} nie jest większy od najwyższego numeru {max_numer}")
    widziane = {}
    for plik, dane in rejestr.items():
        for w in dane["tools"]:
            ident = w.get("id")
            if not ident:
                bledy.append(f"registry/{plik}: {w['command']}: brak pola id")
                continue
            if ident in widziane:
                bledy.append(f"rejestr: {ident} powtórzony ({widziane[ident]} i {w['command']})")
            widziane[ident] = w["command"]
            wpis = indeksy["indeksy"].get(ident)
            if not wpis:
                bledy.append(f"registry/{plik}: {w['command']}: {ident} nie istnieje w indexes.json")
            elif wpis.get("nazwa") != w["command"] or wpis.get("typ") != "program":
                bledy.append(f"registry/{plik}: {w['command']}: {ident} w indexes.json to {wpis.get('typ')} {wpis.get('nazwa')!r}")
            elif wpis.get("stan") != "aktywny":
                bledy.append(f"registry/{plik}: {w['command']}: {ident} ma w indexes.json stan {wpis.get('stan')!r}")
    for ident, wpis in indeksy["indeksy"].items():
        if wpis.get("typ") == "program" and wpis.get("stan") == "aktywny" and ident not in widziane:
            bledy.append(f"indexes.json: {ident} ({wpis.get('nazwa')}) aktywny, ale brak go w rejestrze")
    for b in bledy:
        print(b)
    programy = sum(1 for w in indeksy["indeksy"].values() if w.get("typ") == "program" and w.get("stan") == "aktywny")
    print(f"programy w rejestrze: {len(widziane)}, aktywne indeksy programów: {programy}, niezgodności: {len(bledy)}")
    return 1 if bledy else 0


def pokaz(args):
    indeksy = wczytaj_indeksy()
    for ident, wpis in indeksy["indeksy"].items():
        if args.klucz in (ident, wpis.get("nazwa")):
            print(json.dumps({ident: wpis}, ensure_ascii=False))
            return 0
    return 1


def main():
    p = argparse.ArgumentParser(description="Indeksy danaco-id zasobów katalogu programów.")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("nadaj", help="nadaj numery wpisom rejestru bez pola id").set_defaults(f=nadaj)
    z = sub.add_parser("zarezerwuj", help="zarezerwuj numer dla zasobu spoza rejestru")
    z.add_argument("typ")
    z.add_argument("nazwa")
    z.add_argument("--category")
    z.add_argument("--zrodlo", help="istniejący skill, z którego powstanie skill zasobu")
    z.set_defaults(f=zarezerwuj)
    sub.add_parser("sprawdz", help="zgodność indexes.json z rejestrem").set_defaults(f=sprawdz)
    s = sub.add_parser("pokaz", help="wpis po nazwie albo numerze")
    s.add_argument("klucz")
    s.set_defaults(f=pokaz)
    args = p.parse_args()
    sys.exit(args.f(args))


if __name__ == "__main__":
    main()
