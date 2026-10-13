# skill: osadzenia-pl | danaco-id: danaco-id-0043 | program: osadzenia-pl | plik: scripts/strony-z-crawla.py
"""Z pliku crawla advertools (JSON Lines) buduje wiersz na stronę: „adres | title | H1 | początek treści”.

Bierze tylko strony ze statusem 200. Treść skraca do 300 znaków po złączeniu białych znaków, a kolejne
nagłówki H1 (advertools łączy je znakami @@) rozdziela ukośnikiem. Wynik to plik tekstowy do osadzeń.

Użycie: strony-z-crawla.py crawl.jl strony.txt
"""
import json
import sys

if len(sys.argv) != 3:
    sys.exit("użycie: strony-z-crawla.py crawl.jl strony.txt")
wiersze = []
with open(sys.argv[1], encoding="utf-8") as f:
    for linia in f:
        s = json.loads(linia)
        if str(s.get("status")) != "200":
            continue
        tekst = " ".join(str(s.get("body_text") or "").split())[:300]
        h1 = str(s.get("h1") or "").replace("@@", " / ")
        wiersze.append(f"{s.get('url')} | {s.get('title') or ''} | {h1} | {tekst}")
with open(sys.argv[2], "w", encoding="utf-8") as f:
    f.write("\n".join(wiersze) + "\n")
print(f"stron: {len(wiersze)} -> {sys.argv[2]}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
