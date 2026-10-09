#!/danaco-nexus/danaco-programs/grafika/python-druk/srodowisko/bin/python
"""Kontrola PDF przed wysłaniem do drukarni (preflight w skrócie).
Użycie: kontrola_druku.py plik.pdf [--spad-mm 3] [--min-ppi 250]
Sprawdza: format netto (TrimBox) i spady, osadzenie fontów, rozdzielczość efektywną obrazów,
przestrzeń barw obrazów, OutputIntent (profil drukowy) i wersję PDF/X. Kod 1 = błędy.
Sprawdzone 01.10.2026 na danaco-nexus (poppler-utils, pikepdf 10.13)."""
import sys, subprocess, argparse, re, pikepdf
ap = argparse.ArgumentParser(); ap.add_argument('pdf')
ap.add_argument('--spad-mm', type=float, default=3); ap.add_argument('--min-ppi', type=int, default=250)
a = ap.parse_args()
run = lambda *c: subprocess.run(c, capture_output=True, text=True).stdout
bledy, ostrz = [], []
pt2mm = 25.4 / 72
p = pikepdf.open(a.pdf)
for i, pg in enumerate(p.pages, 1):
    mb = [float(x) for x in pg.MediaBox]
    tb = [float(x) for x in pg.get('/TrimBox', pg.MediaBox)]
    bb = [float(x) for x in pg.get('/BleedBox', pg.MediaBox)]
    w, h = (tb[2] - tb[0]) * pt2mm, (tb[3] - tb[1]) * pt2mm
    spad = min(tb[0] - bb[0], tb[1] - bb[1], bb[2] - tb[2], bb[3] - tb[3]) * pt2mm
    if i == 1 or i == len(p.pages):
        print(f'strona {i}: netto {w:.1f}x{h:.1f} mm, spad {spad:.1f} mm')
    if spad < a.spad_mm - 0.1:
        bledy.append(f'strona {i}: spad {spad:.1f} mm < {a.spad_mm} mm (TrimBox/BleedBox)')
oi = p.Root.get('/OutputIntents')
print('PDF', p.pdf_version, '| PDF/X:', p.docinfo.get('/GTS_PDFXVersion'), '| OutputIntent:',
      [str(o.get('/OutputConditionIdentifier')) for o in oi] if oi else None)
for l in run('pdffonts', a.pdf).splitlines()[2:]:
    kol = l.split()
    if len(kol) >= 5 and 'no' in kol[-5:-4]:
        bledy.append(f'font nieosadzony: {kol[0]}')
print('fontow:', max(0, len(run('pdffonts', a.pdf).splitlines()) - 2))
for l in run('pdfimages', '-list', a.pdf).splitlines()[2:]:
    k = l.split()
    if len(k) < 14 or k[2] not in ('image', 'mask', 'smask'): continue
    strona, szer, wys, kolor, xppi = k[0], k[3], k[4], k[5], int(k[12])
    opis = f'str. {strona} obraz {szer}x{wys} {kolor} {xppi} ppi'
    print(' ', opis)
    if k[2] == 'image' and xppi < a.min_ppi:
        (bledy if xppi < 150 else ostrz).append(f'{opis}: za mała rozdzielczość do druku')
    if kolor == 'rgb' and not oi:
        ostrz.append(f'{opis}: RGB bez OutputIntent — konwersję do CMYK zrobi drukarnia (ryzyko kolorów)')
for o in ostrz: print('OSTRZEZENIE', o)
for b in bledy: print('BLAD', b)
print('wynik:', 'BLEDY' if bledy else ('ok z ostrzezeniami' if ostrz else 'ok'))
sys.exit(1 if bledy else 0)
