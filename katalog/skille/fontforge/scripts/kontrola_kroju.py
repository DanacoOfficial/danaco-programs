# skill: fontforge · danaco-id: danaco-id-0557 · program: fontforge · plik: scripts/kontrola_kroju.py
# Raport kroju przed użyciem w projekcie: pokrycie polskich znaków, metryki pionowe, walidacja konturów.
# Użycie: fontforge -lang=py -script /ABS/kontrola_kroju.py /ABS/krój.otf [/ABS/inny.ttf ...]
# Kod wyjścia 1, gdy brakuje polskich znaków albo są kontury otwarte/odwrócone. Sprawdzone 01.10.2026.
import fontforge, sys
PL = "ĄąĆćĘęŁłŃńÓóŚśŹźŻż„”–—…"
BITY = {0x2: 'kontur otwarty', 0x4: 'samoprzeciecie', 0x8: 'zly kierunek', 0x10: 'odwrocone odwolanie',
        0x20: 'brak ekstremow', 0x80000: 'wspolrzedne niecalkowite', 0x100000: 'brak kotwicy'}
KRYTYCZNE = 0x2 | 0x8 | 0x10
blad = 0
for p in sys.argv[1:]:
    f = fontforge.open(p)
    braki = [c for c in PL if ord(c) not in f]
    print(f"== {p.split('/')[-1]}: {f.familyname} / {f.weight}, glifow {sum(1 for _ in f.glyphs())} (len(f)={len(f)} to sloty kodowania), em {f.em}")
    print("  braki PL/typografia:", ''.join(braki) or '-')
    print(f"  metryki: typo {f.os2_typoascent}/{f.os2_typodescent} gap {f.os2_typolinegap}, "
          f"hhea {f.hhea_ascent}/{f.hhea_descent} gap {f.hhea_linegap}, "
          f"win {f.os2_winascent}/{f.os2_windescent}, USE_TYPO_METRICS={bool(f.os2_use_typo_metrics)}")
    licz = {}
    for g in f.glyphs():
        v = g.validate(True)
        for b, n in BITY.items():
            if v & b:
                licz.setdefault(n, []).append(g.glyphname)
        if v & KRYTYCZNE:
            blad = 1
    for n, lst in licz.items():
        print(f"  {n}: {len(lst)} np. {' '.join(lst[:6])}")
    if braki:
        blad = 1
    f.close()
sys.exit(blad)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
