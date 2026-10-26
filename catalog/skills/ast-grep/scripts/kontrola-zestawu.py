#!/usr/bin/env python3
# skill: ast-grep | danaco-id: danaco-id-0631 | program: ast-grep | plik: scripts/kontrola-zestawu.py
"""Kontrola zestawu reguł ast-grep przed użyciem: czy każda reguła ma test, czy poprawki są stabilne.

Sprawdza zestaw w katalogu z sgconfig.yml (rules/*.yml, rule-tests/*.yml):
  1. każda reguła ma id, language, severity, message (co jest źle i co zrobić) i rule;
  2. id są unikalne, a każde id ma test z co najmniej jednym przypadkiem valid i jednym invalid;
  3. test nie wskazuje nieistniejącej reguły;
  4. reguła z polem fix: po zastosowaniu poprawki do każdego przypadku invalid reguła nie trafia
     ponownie (poprawka jest idempotentna, nie owija własnego wyniku);
  5. kopie Tsx są aktualne względem reguł TypeScript (generuj-reguly-tsx.py --sprawdz);
  6. ast-grep test --skip-snapshot-tests przechodzi.
Użycie: kontrola-zestawu.py KATALOG_ZESTAWU [--bez-poprawek]
Kod wyjścia: 0 zestaw w porządku, 1 są błędy, 3 błędne wywołanie.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROZSZERZENIA = {"Go": "go", "TypeScript": "ts", "Tsx": "tsx", "Python": "py", "Rust": "rs", "JavaScript": "js"}
WYMAGANE = ("id", "language", "severity", "message", "rule")
MIN_KOMUNIKAT = 30


def wczytaj(katalog: Path, podkatalog: str) -> list[tuple[Path, dict]]:
    wynik = []
    for plik in sorted((katalog / podkatalog).glob("*.yml")):
        for dok in yaml.safe_load_all(plik.read_text()):
            if dok:
                wynik.append((plik, dok))
    return wynik


def kontrola_poprawki(regula: dict, przypadek: str, blad) -> None:
    rozszerzenie = ROZSZERZENIA.get(regula["language"])
    if not rozszerzenie:
        return
    with tempfile.TemporaryDirectory() as tmp:
        kat = Path(tmp)
        plik_reguly = kat / "regula.yml"
        plik_reguly.write_text(yaml.safe_dump(regula, allow_unicode=True))
        kod = kat / f"przypadek.{rozszerzenie}"
        kod.write_text(przypadek)
        for numer in range(1, 4):
            wynik = subprocess.run(
                ["ast-grep", "scan", "-r", str(plik_reguly), "--json=stream", str(kod)],
                capture_output=True, text=True,
            )
            if not wynik.stdout.strip():
                return
            if numer == 3:
                blad(f"{regula['id']}: poprawka nie ustala się po 3 przebiegach dla przypadku {przypadek[:60]!r}")
                return
            subprocess.run(["ast-grep", "scan", "-r", str(plik_reguly), "-U", str(kod)], capture_output=True, text=True)
            if numer == 2:
                blad(f"{regula['id']}: po poprawce reguła trafia ponownie (nieidempotentna) w {przypadek[:60]!r}")
                return


def main() -> int:
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(argumenty) != 1:
        print(__doc__)
        return 3
    katalog = Path(argumenty[0])
    bez_poprawek = "--bez-poprawek" in sys.argv
    bledy: list[str] = []
    blad = bledy.append

    reguly = wczytaj(katalog, "rules")
    testy = {d.get("id"): d for _, d in wczytaj(katalog, "rule-tests")}
    identyfikatory: set[str] = set()
    for plik, regula in reguly:
        nazwa = regula.get("id", f"(bez id w {plik.name})")
        for pole in WYMAGANE:
            if pole not in regula:
                blad(f"{nazwa}: brak pola {pole}")
        if nazwa in identyfikatory:
            blad(f"{nazwa}: id występuje dwa razy")
        identyfikatory.add(nazwa)
        if len(str(regula.get("message", ""))) < MIN_KOMUNIKAT:
            blad(f"{nazwa}: komunikat krótszy niż {MIN_KOMUNIKAT} znaków (ma mówić, co jest źle i co zrobić)")
        test = testy.get(nazwa)
        if not test:
            blad(f"{nazwa}: brak testu w rule-tests")
            continue
        if not test.get("valid") or not test.get("invalid"):
            blad(f"{nazwa}: test wymaga przypadków valid i invalid")
        if "fix" in regula and not bez_poprawek:
            for przypadek in test.get("invalid", []):
                kontrola_poprawki(regula, przypadek, blad)
    for nazwa in testy:
        if nazwa not in identyfikatory:
            blad(f"{nazwa}: test wskazuje nieistniejącą regułę")

    skrypt = Path(__file__).resolve().parent / "generuj-reguly-tsx.py"
    kopie = subprocess.run([sys.executable, "-I", str(skrypt), str(katalog), "--sprawdz"], capture_output=True, text=True)
    if kopie.returncode != 0:
        blad("kopie Tsx nieaktualne: uruchom generuj-reguly-tsx.py\n" + kopie.stdout.strip())

    test = subprocess.run(
        ["ast-grep", "test", "-c", str(katalog / "sgconfig.yml"), "--skip-snapshot-tests"],
        capture_output=True, text=True,
    )
    if test.returncode != 0:
        blad("ast-grep test nie przechodzi:\n" + (test.stdout + test.stderr)[-800:])

    for b in bledy:
        print(f"BŁĄD: {b}")
    print(f"reguł: {len(reguly)}, testów: {len(testy)}, błędów: {len(bledy)}")
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ast-grep` · danaco-id-0631 · plik `scripts/kontrola-zestawu.py`
