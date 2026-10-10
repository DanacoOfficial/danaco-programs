#!/usr/bin/env python3
# skill: ast-grep | danaco-id: danaco-id-0631 | program: ast-grep | plik: scripts/generuj-reguly-tsx.py
"""Tworzy reguły i testy dla języka Tsx z reguł TypeScript.

ast-grep traktuje TypeScript i Tsx jako różne języki: reguła z language: TypeScript
nie skanuje plików .tsx, a parser Tsx nie czyta rzutowań <Typ>x z plików .ts. Dlatego
zestaw ma osobne kopie: rules/typescript.yml -> rules/tsx.yml oraz
rule-tests/typescript-test.yml -> rule-tests/tsx-test.yml (id ts-... zmienia się na tsx-...,
język na Tsx). Reguły tylko dla Reacta leżą w rules/react.yml i nie są generowane.

Użycie: generuj-reguly-tsx.py KATALOG_ZESTAWU            zapis kopii
        generuj-reguly-tsx.py KATALOG_ZESTAWU --sprawdz   kod 1, gdy kopie są nieaktualne
"""
import re
import sys
from pathlib import Path

IDENT = "danaco-id-0631"
STOPKA = "© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone."
PARY = (
    ("rules/typescript.yml", "rules/tsx.yml"),
    ("rule-tests/typescript-test.yml", "rule-tests/tsx-test.yml"),
)


def bez_komentarzy(tekst: str) -> str:
    return "\n".join(w for w in tekst.splitlines() if not w.startswith("#")).strip("\n")


def przepisz(tekst: str) -> str:
    tekst = re.sub(r"^id: ts-", "id: tsx-", tekst, flags=re.M)
    return re.sub(r"^language: TypeScript$", "language: Tsx", tekst, flags=re.M)


def zbuduj(zrodlo: str, rel_celu: str) -> str:
    glowa = (
        f"# skill: ast-grep\n# danaco-id: {IDENT}\n# program: ast-grep\n# plik: assets/reguly/{rel_celu}\n"
        "# Plik wygenerowany z wersji TypeScript przez scripts/generuj-reguly-tsx.py - nie edytuj ręcznie.\n"
    )
    stopka = f"\n# {STOPKA}\n# Skill `ast-grep` · {IDENT} · plik `assets/reguly/{rel_celu}`\n"
    return glowa + przepisz(bez_komentarzy(zrodlo)) + "\n" + stopka


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 3
    katalog = Path(sys.argv[1])
    sprawdz = "--sprawdz" in sys.argv
    nieaktualne = 0
    for rel_zrodla, rel_celu in PARY:
        oczekiwany = zbuduj((katalog / rel_zrodla).read_text(), rel_celu)
        cel = katalog / rel_celu
        if cel.exists() and bez_komentarzy(cel.read_text()) == bez_komentarzy(oczekiwany):
            continue
        nieaktualne += 1
        if sprawdz:
            print(f"nieaktualny: {cel}")
        else:
            cel.write_text(oczekiwany)
    if sprawdz:
        return 1 if nieaktualne else 0
    print(f"zapisano plików: {len(PARY)}, zmienionych: {nieaktualne}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ast-grep` · danaco-id-0631 · plik `scripts/generuj-reguly-tsx.py`
