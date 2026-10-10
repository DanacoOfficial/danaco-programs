#!/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python
# skill: latex2mathml
# danaco-id: danaco-id-0411
# program: latex2mathml
# plik: scripts/wzor.py
"""Zamienia wzór LaTeX na MathML, scala polski przecinek dziesiętny i zgłasza podejrzane miejsca.

Użycie: wzor.py [-b] 'WZÓR'   albo   echo 'WZÓR' | wzor.py [-b] -
-b  wzór blokowy (display="block"); bez niej wzór w tekście (display="inline").
Liczby zapisane w źródle jako 3{,}14 dają jedno <mn>3,14</mn> zamiast dwóch liczb z przecinkiem.
Kod wyjścia: 0 wynik czysty, 2 wynik zawiera nieznane makro (<mi>\\…</mi>) albo znak & z aligned.
Ostrzeżenia idą na stderr, MathML na stdout, więc wynik można przekierować do pliku HTML.
"""
import re
import sys

from latex2mathml.converter import convert

PRZECINEK = re.compile(r"<mn>(\d+)</mn>(?:<mrow>)?<mo>&#x0002C;</mo>(?:</mrow>)?<mn>(\d+)</mn>")
PODEJRZANE = re.compile(r"<mi>(\\[A-Za-z]+|&amp;|&)</mi>")


def main():
    argumenty = sys.argv[1:]
    blok = "-b" in argumenty
    argumenty = [a for a in argumenty if a != "-b"]
    if len(argumenty) != 1:
        sys.exit("użycie: wzor.py [-b] 'WZÓR' | -")
    wzor = sys.stdin.read().strip() if argumenty[0] == "-" else argumenty[0]
    mathml = convert(wzor, display="block" if blok else "inline")
    mathml = PRZECINEK.sub(r"<mn>\1,\2</mn>", mathml)
    print(mathml)
    bledy = sorted(set(PODEJRZANE.findall(mathml)))
    if bledy:
        print("UWAGA: do poprawy w źródle: " + ", ".join(bledy), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `latex2mathml` · danaco-id-0411 · plik `scripts/wzor.py`
