#!/danaco-nexus/danaco-programs/kod/narzedzia/fonttools/srodowisko/bin/python
"""Sprawdza, czy font (TTF/OTF/WOFF/WOFF2) ma glify dla wszystkich znaków użytych w plikach tekstu/HTML.
Użycie: pokrycie.py FONT PLIK [PLIK ...]   -> kod 0 = pełne pokrycie, 1 = braki (lista na stdout).
Sprawdzone 01.10.2026 na danaco-nexus (fontTools 4.66, brotli w tym środowisku)."""
import sys, re, html, unicodedata
from fontTools.ttLib import TTFont
font, pliki = sys.argv[1], sys.argv[2:]
cmap = TTFont(font).getBestCmap()
znaki = set()
for p in pliki:
    t = open(p, encoding='utf-8').read()
    if p.endswith(('.html', '.htm')):
        t = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', t)
        t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    znaki |= {c for c in t if not c.isspace() or c == ' '}
braki = sorted(c for c in znaki if ord(c) not in cmap and unicodedata.category(c)[0] != 'C')
print(f'znakow w tekscie: {len(znaki)}, brakow w foncie: {len(braki)}')
for c in braki:
    print(f'U+{ord(c):04X}\t{c}\t{unicodedata.name(c, "?")}')
sys.exit(1 if braki else 0)
