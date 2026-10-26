#!/usr/bin/env python3
# skill: ast-grep | danaco-id: danaco-id-0631 | program: ast-grep | plik: scripts/nowa-regula.py
"""Dopisuje do zestawu regułę razem z testem i od razu ją sprawdza.

Reguła bez testu jest zgadywaniem, dlatego skrypt nie dopisze reguły bez co najmniej jednego
przypadku zły (-z, musi zostać zgłoszony) i jednego dobry (-d, nie może zostać zgłoszony).
Po dopisaniu uruchamia ast-grep test; przy porażce przywraca oba pliki do stanu sprzed zmiany.

Użycie: nowa-regula.py KATALOG_ZESTAWU PLIK ID JĘZYK WZORZEC KOMUNIKAT [-f POPRAWKA] [-w error|warning|hint]
                       -z ZŁY [-z ZŁY...] -d DOBRY [-d DOBRY...]
  PLIK: nazwa pliku reguł bez rozszerzenia (np. go, typescript, python), test trafia do PLIK-test.yml.
  JĘZYK: Go, TypeScript, Tsx, Python, Rust i inne z ast-grep.
Po dopisaniu reguły TypeScript uruchom generuj-reguly-tsx.py.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import yaml


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("katalog")
    p.add_argument("plik")
    p.add_argument("id")
    p.add_argument("jezyk")
    p.add_argument("wzorzec")
    p.add_argument("komunikat")
    p.add_argument("-f", "--poprawka")
    p.add_argument("-w", "--waga", default="warning", choices=["error", "warning", "hint", "info"])
    p.add_argument("-z", "--zly", action="append", default=[])
    p.add_argument("-d", "--dobry", action="append", default=[])
    a = p.parse_args()
    if not a.zly or not a.dobry:
        print("BŁĄD: podaj co najmniej jeden przypadek -z (zły) i jeden -d (dobry)")
        return 3
    katalog = Path(a.katalog)
    plik_reguly = katalog / "rules" / f"{a.plik}.yml"
    plik_testu = katalog / "rule-tests" / f"{a.plik}-test.yml"
    stare = {f: (f.read_text() if f.exists() else None) for f in (plik_reguly, plik_testu)}
    regula = {"id": a.id, "language": a.jezyk, "severity": a.waga, "message": a.komunikat, "rule": {"pattern": a.wzorzec}}
    if a.poprawka:
        regula["fix"] = a.poprawka
    test = {"id": a.id, "valid": a.dobry, "invalid": a.zly}
    for f, dok in ((plik_reguly, regula), (plik_testu, test)):
        tresc = f.read_text() if f.exists() else ""
        stopka_poz = tresc.find("\n# ©")
        czesc = tresc[:stopka_poz] if stopka_poz >= 0 else tresc.rstrip("\n")
        stopka = tresc[stopka_poz:] if stopka_poz >= 0 else ""
        nowy = yaml.safe_dump(dok, allow_unicode=True, sort_keys=False, width=120)
        f.write_text((czesc + "\n---\n" if czesc else "") + nowy + stopka)
    wynik = subprocess.run(
        ["ast-grep", "test", "-c", str(katalog / "sgconfig.yml"), "--skip-snapshot-tests", "--filter", f"^{a.id}$"],
        capture_output=True, text=True,
    )
    print((wynik.stdout + wynik.stderr).strip()[-900:])
    if wynik.returncode != 0:
        for f, tresc in stare.items():
            f.write_text(tresc) if tresc is not None else f.unlink()
        print("Test nie przeszedł - pliki przywrócone. Popraw wzorzec (--debug-query=ast) albo przypadki.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ast-grep` · danaco-id-0631 · plik `scripts/nowa-regula.py`
