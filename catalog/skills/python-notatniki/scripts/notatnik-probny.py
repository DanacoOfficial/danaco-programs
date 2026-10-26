#!/danaco-nexus/danaco-programs/code/python-notatniki/srodowisko/bin/python
# skill: python-notatniki
# danaco-id: danaco-id-0200
# program: python-notatniki
# plik: scripts/notatnik-probny.py
"""Zapisuje notatnik próbny do prób wykonania, parametryzacji i konwersji.

Użycie: notatnik-probny.py [PLIK.ipynb] — domyślnie raport.ipynb w katalogu bieżącym.
Komórki: tytuł w Markdown; parametry z tagiem parameters (miasto = 'Łódź', prog = 100); obliczenie
sumy liczb poniżej progu z wydrukiem „miasto: suma”; komórka techniczna z tagiem ukryj, która dzieli
przez zero, gdy prog < 0 (do prób obsługi błędu); pauza prog/1000 s (do prób limitu czasu).
Jądro w metadanych: python3 środowiska notatników.
"""
import sys

import nbformat as nbf


def zbuduj():
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    parametry = nbf.v4.new_code_cell("miasto = 'Łódź'\nprog = 100")
    parametry.metadata["tags"] = ["parameters"]
    techniczna = nbf.v4.new_code_cell("# kontrola techniczna\nwskaznik = 1 / (prog if prog >= 0 else 0)")
    techniczna.metadata["tags"] = ["ukryj"]
    nb.cells = [
        nbf.v4.new_markdown_cell("# Raport sprzedaży"),
        parametry,
        nbf.v4.new_code_cell("suma = sum(range(prog))\nprint(f'{miasto}: {suma}')"),
        techniczna,
        nbf.v4.new_code_cell("import time\ntime.sleep(prog / 1000)"),
    ]
    return nb


if __name__ == "__main__":
    nbf.write(zbuduj(), sys.argv[1] if len(sys.argv) > 1 else "raport.ipynb")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-notatniki` · danaco-id-0200 · plik `scripts/notatnik-probny.py`
