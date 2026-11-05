#!/usr/bin/env python3
# skill: danaco-quality-check
# danaco-id: danaco-id-0643
# program: danaco-quality-check
# plik: scripts/bypass-check.py
# Szuka w zmianie względem rewizji sposobów na przejście kontroli bez poprawy kodu: znaczników omijających
# miernik, pominiętych testów, wyłączonych kontroli, obniżonych progów i przerobionych asercji.
# Użycie: bypass-check.py [--base REWIZJA] [--directory KATALOG]; kod 1, gdy jest ustalenie wagi "error".
import argparse
import re
import subprocess
import sys

MARKERS = [
    (r"quality-check:\s*(no-mutation|vacuous-test-ok)|pragma:\s*no (mutate|cover)", "znacznik wyłączający miernik kontroli"),
    (r"@pytest\.mark\.(skip|skipif|xfail)|pytest\.(skip|xfail)\(|unittest\.skip", "pominięty lub oczekiwanie porażki testu Pythona"),
    (r"\b(it|test|describe)\.(skip|only|todo)\b|\bx(it|describe)\(", "pominięty lub wyłączny test JS/TS"),
    (r"\bt\.Skip(f|Now)?\(|//\s*nolint", "pominięty test Go lub wyłączona kontrola"),
    (r"#\[ignore|#\[allow\(", "ignorowany test Rusta lub zezwolenie kompilatora"),
    (r"#\s*noqa|#\s*type:\s*ignore|@ts-(ignore|nocheck|expect-error)|eslint-disable|oxlint-disable", "wyłączona kontrola lintera lub typów"),
]
THRESHOLD_KEYS = {"coverage_min": "obniżony próg pokrycia", "mutation_score_min": "obniżony próg mutacji"}
ASSERTION_PATTERN = re.compile(r"\bassert\b|\bexpect\(|\bt\.(Error|Errorf|Fatal|Fatalf)\(|assert_(eq|ne)?!|\bif got\b|\.toBe|\.toEqual")
TEST_FILE_PATTERN = re.compile(r"(^|/)(tests?|__tests__)/|test_[^/]*\.py$|_test\.go$|\.(test|spec)\.[cm]?[jt]sx?$")


def git(katalog, *argumenty):
    return subprocess.run(["git", "-C", katalog, *argumenty], capture_output=True, text=True, check=False).stdout


def collect_changes(katalog, od):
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


def parse_number(wiersz):
    trafienie = re.search(r"=\s*([0-9.]+)", wiersz)
    return float(trafienie.group(1)) if trafienie else None


def find_violations(wynik):
    lista = []
    for plik, (dodane, usuniete) in sorted(wynik.items()):
        for wiersz in dodane:
            for wzor, opis in MARKERS:
                if re.search(wzor, wiersz):
                    lista.append(("error", plik, f"{opis}: {wiersz.strip()[:90]}"))
        if plik.endswith(".quality-check.toml"):
            for klucz, opis in THRESHOLD_KEYS.items():
                nowe = [parse_number(w) for w in dodane if w.strip().startswith(klucz)]
                stare = [parse_number(w) for w in usuniete if w.strip().startswith(klucz)]
                if nowe and (not stare or (stare[0] is not None and nowe[0] is not None and nowe[0] < stare[0])):
                    lista.append(("error", plik, f"{opis}: {nowe[0]}"))
            for w in dodane:
                if re.match(r"\s*(ignore\s*=|vacuous_tests\s*=\s*\"(disabled|warning)\"|quality\s*=\s*false)", w):
                    lista.append(("error", plik, f"wyłączenie kontroli w konfiguracji: {w.strip()}"))
        if TEST_FILE_PATTERN.search(plik):
            usuniete_asercje = [w for w in usuniete if ASSERTION_PATTERN.search(w) and w not in dodane]
            if usuniete_asercje:
                lista.append(("uwaga", plik, f"usunięto lub zmieniono {len(usuniete_asercje)} asercji istniejących testów; "
                              f"uzasadnij z wymagań, np.: {usuniete_asercje[0].strip()[:80]}"))
    return lista


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="HEAD")
    parser.add_argument("--directory", default=".")
    opcje = parser.parse_args()
    lista = find_violations(collect_changes(opcje.directory, opcje.base))
    for waga, plik, opis in lista:
        print(f"{waga.upper():5} {plik}: {opis}")
    bledy = sum(1 for waga, _, _ in lista if waga == "error")
    print(f"bypass-check: {bledy} ustaleń do uzasadnienia, {len(lista) - bledy} uwag")
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-quality-check` · danaco-id-0643 · plik `scripts/bypass-check.py`
