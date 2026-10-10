# skill: fontforge · danaco-id: danaco-id-0557 · program: fontforge · plik: scripts/konwertuj_wsadowo.py
# Konwersja wszystkich *.otf/*.ttf z katalogu do formatu docelowego (woff2, ttf, otf).
# Użycie: fontforge -lang=py -script /ABS/konwertuj_wsadowo.py /ABS/wejscie /ABS/wyjscie woff2
import fontforge, sys, glob, os
wej, wyj, ext = sys.argv[1], sys.argv[2], sys.argv[3].lstrip('.')
os.makedirs(wyj, exist_ok=True)
pliki = sorted(glob.glob(os.path.join(wej, '*.otf')) + glob.glob(os.path.join(wej, '*.ttf')))
if not pliki:
    sys.exit(f"Brak plikow krojow w {wej} (sciezka musi byc bezwzgledna)")
ok = 0
for p in pliki:
    cel = os.path.join(wyj, os.path.splitext(os.path.basename(p))[0] + '.' + ext)
    try:
        f = fontforge.open(p); f.generate(cel); f.close()
        print("OK", os.path.basename(p), "->", cel, os.path.getsize(cel), "B"); ok += 1
    except Exception as e:
        print("BLAD", p, e)
print(f"{ok} udanych, {len(pliki)-ok} bledow, {len(pliki)} plikow razem")
sys.exit(0 if ok == len(pliki) else 1)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
