#!/usr/bin/env python3
# skill: lhci
# danaco-id: danaco-id-1033
# program: lhci
# plik: scripts/strony-przed-po.py
"""Zakłada w KATALOG dwie wersje strony oferty do prób Lighthouse CI:
  przed/  obraz PNG z szumem (ok. 1,3 MB) bez wymiarów i alt, skrypt blokujący 600 ms w <head>,
          brak lang i viewport, słaby kontrast, przycisk bez nazwy, długie zadanie i baner po load
  po/     lang, viewport, opis, mały obraz z wymiarami i alt, skrypt z defer, baner w zarezerwowanym miejscu
Obie mają favikonę w data: URI. Użycie: strony-przed-po.py KATALOG"""
import os
import random
import struct
import sys
import zlib


def png(sciezka, szer, wys, szum):
    los = random.Random(7)
    wiersze = bytearray()
    for y in range(wys):
        wiersze.append(0)
        for x in range(szer):
            if szum:
                wiersze += bytes((los.getrandbits(8), los.getrandbits(8), los.getrandbits(8)))
            else:
                wiersze += bytes((x * 255 // szer, y * 255 // wys, 128))

    def blok(typ, dane):
        return struct.pack(">I", len(dane)) + typ + dane + struct.pack(">I", zlib.crc32(typ + dane) & 0xFFFFFFFF)

    with open(sciezka, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", struct.pack(">IIBBBBB", szer, wys, 8, 2, 0, 0, 0))
                + blok(b"IDAT", zlib.compress(bytes(wiersze), 6)) + blok(b"IEND", b""))


PRZED = """<!doctype html>
<html><head><title>Oferta</title><link rel="icon" href="data:,"><script src="ciezki.js"></script>
<style>body{font-family:sans-serif;margin:0} .baner{background:#fd0;padding:1rem} img{width:100%}</style></head>
<body><h1>Oferta</h1><img src="hero.png">
<p style="color:#bbb">Najlepsze produkty w najlepszych cenach. Zamów już dziś.</p>
<button onclick="zamow()"></button>
<script>
addEventListener('load', () => setTimeout(() => {
  const t = Date.now(); while (Date.now() - t < 500) {}
  const b = document.createElement('div'); b.className = 'baner'; b.style.height = '160px';
  b.textContent = 'Promocja -20%!'; document.body.prepend(b);
}, 300));
</script></body></html>
"""
CIEZKI = "(function(){const t=Date.now();let x=0;while(Date.now()-t<600){x+=Math.sqrt(x+1);}window.__x=x;})();\nfunction zamow(){}\n"
PO = """<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Oferta – produkty biurowe z dostawą w 24 h</title><link rel="icon" href="data:,">
<meta name="description" content="Oferta: produkty biurowe w dobrych cenach, dostawa w 24 h.">
<style>body{font-family:system-ui,sans-serif;margin:0} .baner{background:#fd0;padding:1rem;min-height:1.5rem}
img{width:100%;height:auto} p{color:#444}</style></head>
<body><div class="baner" id="baner"></div><main><h1>Oferta</h1>
<img src="hero.png" width="600" height="400" alt="Biuro z produktami" fetchpriority="high">
<p>Najlepsze produkty w najlepszych cenach. Zamów już dziś.</p>
<button type="button" id="zamow">Zamów</button></main>
<script src="lekki.js" defer></script></body></html>
"""
LEKKI = "document.getElementById('baner').textContent='Promocja -20%!';\n"


def main():
    k = sys.argv[1]
    for nazwa, html, js, plik_js, szum in (("przed", PRZED, CIEZKI, "ciezki.js", True),
                                           ("po", PO, LEKKI, "lekki.js", False)):
        d = os.path.join(k, nazwa)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(html)
        with open(os.path.join(d, plik_js), "w", encoding="utf-8") as f:
            f.write(js)
        png(os.path.join(d, "hero.png"), 800 if szum else 600, 560 if szum else 400, szum)
    print(k)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lhci` · danaco-id-1033 · plik `scripts/strony-przed-po.py`
