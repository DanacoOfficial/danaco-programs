#!/danaco-nexus/danaco-programs/code/narzedzia/fonttools/srodowisko/bin/python
# skill: pyftsubset
# danaco-id: danaco-id-0598
# program: pyftsubset
# plik: scripts/pokrycie.py
"""Sprawdza, czy krój (TTF, OTF, WOFF, WOFF2) ma znaki użyte w plikach tekstu lub HTML.

Użycie: pokrycie.py KRÓJ PLIK [PLIK ...]

Pliki .html i .htm są oczyszczane z bloków script i style oraz ze znaczników, a encje (&nbsp;,
&bdquo;) zamieniane na znaki, więc liczy się wyłącznie widoczna treść. Spacja jest sprawdzana,
pozostałe białe znaki i znaki sterujące nie. Krój jest czytany przez fontTools (cmap wybrany
metodą getBestCmap), dlatego WOFF2 nie wymaga rozpakowania.

Wyjście: wiersz podsumowania, potem po jednym wierszu na brakujący znak: kod U+XXXX, znak
i nazwa Unicode. Kod wyjścia: 0 = krój pokrywa wszystkie znaki, 1 = są braki, 2 = złe wywołanie.
"""
import html
import re
import sys
import unicodedata

from fontTools.ttLib import TTFont

if len(sys.argv) < 3:
    print("użycie: pokrycie.py KRÓJ PLIK [PLIK ...]", file=sys.stderr)
    sys.exit(2)
kroj, pliki = sys.argv[1], sys.argv[2:]
cmap = TTFont(kroj).getBestCmap()
znaki = set()
for sciezka in pliki:
    with open(sciezka, encoding="utf-8") as f:
        tekst = f.read()
    if sciezka.endswith((".html", ".htm")):
        tekst = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", tekst)
        tekst = html.unescape(re.sub(r"<[^>]+>", " ", tekst))
    znaki |= {c for c in tekst if not c.isspace() or c == " "}
braki = sorted(c for c in znaki if ord(c) not in cmap and unicodedata.category(c)[0] != "C")
print(f"znaków w tekście: {len(znaki)}, braków w kroju: {len(braki)}")
for c in braki:
    print(f"U+{ord(c):04X}\t{c}\t{unicodedata.name(c, '?')}")
sys.exit(1 if braki else 0)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pyftsubset` · danaco-id-0598 · plik `scripts/pokrycie.py`
