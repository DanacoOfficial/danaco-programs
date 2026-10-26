#!/usr/bin/env python3
# skill: pybabel
# danaco-id: danaco-id-0826
# program: pybabel
# plik: scripts/wypelnij-po.py
"""Wpisuje tłumaczenia do pliku .po bez edytora i zdejmuje z nich znacznik fuzzy.

Użycie: wypelnij-po.py PLIK.po 'źródło=tłumaczenie' ['źródło=forma0|forma1|forma2' ...]
Dla wpisu z liczbą mnogą źródłem jest msgid (forma pojedyncza), formy rozdziela znak |.
Kod wyjścia 1, gdy któregoś źródła nie ma w pliku.
"""
import re
import sys


def cytat(tekst: str) -> str:
    return '"' + tekst.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main() -> int:
    if len(sys.argv) < 3:
        sys.exit("użycie: wypelnij-po.py PLIK.po 'źródło=tłumaczenie' ...")
    plik = sys.argv[1]
    tresc = open(plik, encoding="utf-8").read()
    bloki = tresc.split("\n\n")
    brak = []
    for para in sys.argv[2:]:
        zrodlo, _, tlumaczenie = para.partition("=")
        znacznik = f"msgid {cytat(zrodlo)}\n"
        for i, blok in enumerate(bloki):
            if znacznik not in blok + "\n":
                continue
            formy = tlumaczenie.split("|")
            if "msgid_plural" in blok:
                for n, forma in enumerate(formy):
                    blok = re.sub(rf"msgstr\[{n}\] .*", f"msgstr[{n}] {cytat(forma)}", blok)
            else:
                blok = re.sub(r'msgstr ".*"(\n".*")*', f"msgstr {cytat(formy[0])}", blok)
            bloki[i] = re.sub(r"#, fuzzy, ", "#, ", re.sub(r"#, fuzzy\n", "", blok))
            break
        else:
            brak.append(zrodlo)
    open(plik, "w", encoding="utf-8").write("\n\n".join(bloki))
    for zrodlo in brak:
        print(f"brak wpisu: {zrodlo}", file=sys.stderr)
    return 1 if brak else 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pybabel` · danaco-id-0826 · plik `scripts/wypelnij-po.py`
