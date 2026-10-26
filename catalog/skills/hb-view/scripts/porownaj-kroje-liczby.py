#!/danaco-nexus/danaco-programs/code/narzedzia/fonttools/srodowisko/bin/python
# skill: hb-view
# danaco-id: danaco-id-0569
# program: hb-view
# plik: scripts/porownaj-kroje-liczby.py
"""Porównanie krojów-kandydatów liczbami (HarfBuzz + fontTools), zanim ktoś je obejrzy.
Użycie: porownaj-kroje-liczby.py KRÓJ [KRÓJ ...] [--tekst "Zażółć gęślą jaźń"] [--wariant wght=700]
Kolumny: glifów PL z cmap / składanych przez HarfBuzz z kotwic / składanych bez pozycji akcentu / brak (.notdef), szerokość tekstu w em
(ekonomia składu), x/H (wysokość x do wersalików), kerning AV/To/Ty/LT w ‰ em."""
import sys, json, subprocess, argparse
from fontTools.ttLib import TTFont
ap = argparse.ArgumentParser(); ap.add_argument('kroje', nargs='+')
ap.add_argument('--tekst', default='Zażółć gęślą jaźń. Przestrzeń marki 2026')
ap.add_argument('--wariant', default='')
a = ap.parse_args()
PL = "ĄąĆćĘęŁłŃńÓóŚśŹźŻż"
def shape(font, txt, feat=''):
    cmd = ['hb-shape', '--output-format=json', font, txt]
    if a.wariant: cmd.insert(1, f'--variations={a.wariant}')
    if feat: cmd.insert(1, f'--features={feat}')
    return json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)
print('kroj\tPL_cmap\tPL_skladane\tPL_akcent_zle\tPL_brak\tszer_em\tx/H\tkern_AV\tkern_To\tkern_Ty\tkern_LT')
for k in a.kroje:
    f = TTFont(k, fontNumber=0); upem = f['head'].unitsPerEm; cmap = f.getBestCmap()
    w_cmap = sum(ord(c) in cmap for c in PL)
    skl = brak = zle = 0
    for c in PL:
        if ord(c) in cmap: continue
        g = shape(k, c)
        if any(x['g'] == '.notdef' for x in g): brak += 1
        elif all(x['dx'] == 0 and x['dy'] == 0 for x in g[1:]): zle += 1   # akcent bez pozycjonowania
        else: skl += 1
    szer = sum(x['ax'] for x in shape(k, a.tekst)) / upem
    os2 = f['OS/2']; xh = getattr(os2, 'sxHeight', 0); ch = getattr(os2, 'sCapHeight', 0)
    kern = []
    for para in ('AV', 'To', 'Ty', 'LT'):
        z = sum(x['ax'] for x in shape(k, para)); bez = sum(x['ax'] for x in shape(k, para, '-kern'))
        kern.append(round((z - bez) / upem * 1000))
    nazwa = k.rsplit('/', 1)[-1]
    print(nazwa, w_cmap, skl, zle, brak, f'{szer:.2f}', f'{xh/ch:.2f}' if ch else '?', *kern, sep='\t')

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hb-view` · danaco-id-0569 · plik `scripts/porownaj-kroje-liczby.py`
