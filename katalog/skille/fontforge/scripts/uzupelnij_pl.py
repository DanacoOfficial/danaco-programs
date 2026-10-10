# skill: fontforge · danaco-id: danaco-id-0557 · program: fontforge · plik: scripts/uzupelnij_pl.py
# Dobudowuje brakujące polskie litery z bazy + znaku diakrytycznego (g.build()), czyści kontury
# (removeOverlap, correctDirection, addExtrema, round) i zapisuje wynik.
# Użycie: fontforge -lang=py -script /ABS/uzupelnij_pl.py /ABS/wejscie.otf /ABS/wyjscie.otf
import fontforge, sys
src, out = sys.argv[1], sys.argv[2]
f = fontforge.open(src)
nowe = []
for c in "ĄąĆćĘęŁłŃńÓóŚśŹźŻż":
    if ord(c) in f:
        continue
    g = f.createChar(ord(c), fontforge.nameFromUnicode(ord(c)))
    g.build()
    if len(g.references) + len(g.foreground) == 0:
        print("NIE DA SIE ZBUDOWAC", c, "- brak bazy albo znaku diakrytycznego w kroju")
    else:
        nowe.append(c)
for g in f.glyphs():
    if g.validate(True) & (0x4 | 0x8 | 0x20):
        g.removeOverlap(); g.correctDirection(); g.addExtrema(); g.round()
print("dobudowano:", ''.join(nowe) or '-')
f.generate(out)
f.close()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
