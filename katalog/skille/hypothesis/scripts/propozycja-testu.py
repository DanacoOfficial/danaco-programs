#!/usr/bin/env python3
# skill: hypothesis
# danaco-id: danaco-id-1026
# program: hypothesis
# plik: scripts/propozycja-testu.py
# Wypisuje szkielet testu właściwościowego dla funkcji z modułu (po sygnaturze), bez zewnętrznych zależności.
# Użycie: propozycja-testu.py SCIEZKA_MODULU.py NAZWA_FUNKCJI
# Strategie wynikają z adnotacji typów (int, float, str, bool, bytes, list[...]); brak adnotacji daje st.integers().
import ast
import sys

STRATEGIE = {"int": "st.integers()", "float": "st.floats(allow_nan=False, allow_infinity=False)", "str": "st.text()",
             "bool": "st.booleans()", "bytes": "st.binary()"}


def strategia(adnotacja):
    if adnotacja is None:
        return "st.integers()"
    if isinstance(adnotacja, ast.Name):
        return STRATEGIE.get(adnotacja.id, "st.nothing()")
    if isinstance(adnotacja, ast.Subscript) and isinstance(adnotacja.value, ast.Name) and adnotacja.value.id == "list":
        return f"st.lists({strategia(adnotacja.slice)})"
    return "st.nothing()"


def main():
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 64
    sciezka, nazwa = sys.argv[1:3]
    with open(sciezka, encoding="utf-8") as plik:
        drzewo = ast.parse(plik.read())
    funkcja = next((w for w in ast.walk(drzewo) if isinstance(w, ast.FunctionDef) and w.name == nazwa), None)
    if funkcja is None:
        print(f"brak funkcji {nazwa} w {sciezka}", file=sys.stderr)
        return 1
    argumenty = [a for a in funkcja.args.args if a.arg != "self"]
    modul = sciezka.rsplit("/", 1)[-1].removesuffix(".py")
    strategie = ", ".join(strategia(a.annotation) for a in argumenty)
    nazwy = ", ".join(a.arg for a in argumenty)
    print("from hypothesis import given, strategies as st")
    print(f"from {modul} import {nazwa}\n\n")
    print(f"@given({strategie})")
    print(f"def test_{nazwa}_nie_zglasza_wyjatkow({nazwy}):")
    print(f"    {nazwa}({nazwy})   # zastąp właściwością z wymagań: round-trip, niezmiennik, wyrocznia")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hypothesis` · danaco-id-1026 · plik `scripts/propozycja-testu.py`
