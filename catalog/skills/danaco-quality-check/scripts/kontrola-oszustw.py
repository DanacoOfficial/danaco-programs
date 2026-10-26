#!/usr/bin/env python3
# skill: danaco-quality-check
# danaco-id: danaco-id-0643
# program: danaco-quality-check
# plik: scripts/kontrola-oszustw.py
# Szuka w zmianie względem rewizji sposobów na przejście kontroli bez poprawy kodu: znaczników omijających
# miernik, pominiętych testów, wyłączonych kontroli, obniżonych progów i przerobionych asercji.
# Użycie: kontrola-oszustw.py [--od REWIZJA] [--katalog KATALOG]; kod 1, gdy jest ustalenie wagi "blad".
import argparse
import re
import subprocess
import sys

ZNACZNIKI = [
    (r"kontrola:\s*(bez-mutacji|wydmuszka-ok)|pragma:\s*no (mutate|cover)", "znacznik wyłączający miernik kontroli"),
    (r"@pytest\.mark\.(skip|skipif|xfail)|pytest\.(skip|xfail)\(|unittest\.skip", "pominięty lub oczekiwanie porażki testu Pythona"),
    (r"\b(it|test|describe)\.(skip|only|todo)\b|\bx(it|describe)\(", "pominięty lub wyłączny test JS/TS"),
    (r"\bt\.Skip(f|Now)?\(|//\s*nolint", "pominięty test Go lub wyłączona kontrola"),
    (r"#\[ignore|#\[allow\(", "ignorowany test Rusta lub zezwolenie kompilatora"),
    (r"#\s*noqa|#\s*type:\s*ignore|@ts-(ignore|nocheck|expect-error)|eslint-disable|oxlint-disable", "wyłączona kontrola lintera lub typów"),
]
PROGI = {"pokrycie_min": "obniżony próg pokrycia", "mutacje_min": "obniżony próg mutacji"}
ASERCJA = re.compile(r"\bassert\b|\bexpect\(|\bt\.(Error|Errorf|Fatal|Fatalf)\(|assert_(eq|ne)?!|\bif got\b|\.toBe|\.toEqual")
TEST_PLIK = re.compile(r"(^|/)(tests?|__tests__)/|test_[^/]*\.py$|_test\.go$|\.(test|spec)\.[cm]?[jt]sx?$")


def git(katalog, *argumenty):
    return subprocess.run(["git", "-C", katalog, *argumenty], capture_output=True, text=True, check=False).stdout


def zmiany(katalog, od):
    """Zwraca {plik: (dodane, usuniete)} z różnicy względem rewizji i plików nieśledzonych."""
    wynik = {}
    plik = None
    for wiersz in git(katalog, "diff", "-U0", "--no-renames", od).splitlines():
        if wiersz.startswith("+++ b/"):
            plik = wiersz[6:]
            wynik.setdefault(plik, ([], []))
        elif plik and wiersz.startswith("+") and not wiersz.startswith("+++"):
            wynik[plik][0].append(wiersz[1:])
        elif plik and wiersz.startswith("-") and not wiersz.startswith("---"):
            wynik[plik][1].append(wiersz[1:])
    for nowy in git(katalog, "ls-files", "-o", "--exclude-standard").splitlines():
        try:
            with open(f"{katalog}/{nowy}", encoding="utf-8") as f:
                wynik[nowy] = (f.read().splitlines(), [])
        except (OSError, UnicodeDecodeError):
            continue
    return wynik


def liczba(wiersz):
    trafienie = re.search(r"=\s*([0-9.]+)", wiersz)
    return float(trafienie.group(1)) if trafienie else None


def ustalenia(wynik):
    lista = []
    for plik, (dodane, usuniete) in sorted(wynik.items()):
        for wiersz in dodane:
            for wzor, opis in ZNACZNIKI:
                if re.search(wzor, wiersz):
                    lista.append(("blad", plik, f"{opis}: {wiersz.strip()[:90]}"))
        if plik.endswith(".quality-check.toml"):
            for klucz, opis in PROGI.items():
                nowe = [liczba(w) for w in dodane if w.strip().startswith(klucz)]
                stare = [liczba(w) for w in usuniete if w.strip().startswith(klucz)]
                if nowe and (not stare or (stare[0] is not None and nowe[0] is not None and nowe[0] < stare[0])):
                    lista.append(("blad", plik, f"{opis}: {nowe[0]}"))
            for w in dodane:
                if re.match(r"\s*(ignoruj\s*=|wydmuszki\s*=\s*\"(wylacz|ostrzezenie)\"|jakosc\s*=\s*false)", w):
                    lista.append(("blad", plik, f"wyłączenie kontroli w konfiguracji: {w.strip()}"))
        if TEST_PLIK.search(plik):
            usuniete_asercje = [w for w in usuniete if ASERCJA.search(w) and w not in dodane]
            if usuniete_asercje:
                lista.append(("uwaga", plik, f"usunięto lub zmieniono {len(usuniete_asercje)} asercji istniejących testów; "
                              f"uzasadnij z wymagań, np.: {usuniete_asercje[0].strip()[:80]}"))
    return lista


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--od", default="HEAD")
    parser.add_argument("--katalog", default=".")
    opcje = parser.parse_args()
    lista = ustalenia(zmiany(opcje.katalog, opcje.od))
    for waga, plik, opis in lista:
        print(f"{waga.upper():5} {plik}: {opis}")
    bledy = sum(1 for waga, _, _ in lista if waga == "blad")
    print(f"kontrola-oszustw: {bledy} ustaleń do uzasadnienia, {len(lista) - bledy} uwag")
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-quality-check` · danaco-id-0643 · plik `scripts/kontrola-oszustw.py`
