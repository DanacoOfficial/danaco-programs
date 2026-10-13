#!/usr/bin/env python3
# skill: lighthouse
# danaco-id: danaco-id-1034
# program: lighthouse
# plik: scripts/sklep-wydajnosc.py
"""Zakłada w KATALOG/przed i KATALOG/po dwie wersje tej samej strony sklepu do pętli
„zmierz, popraw, zmierz”. Wersja przed ma trzy typowe wady, każda psuje inną metrykę:
  LCP  zdjęcie główne 1100x520 (ok. 1,7 MB, szum) bez wymiarów, priorytetu i formatu skrótowego
  CLS  pasek informacyjny wstawiany skryptem nad treścią w drugiej klatce po DOMContentLoaded (po pierwszym
       malowaniu, przed load, więc zawsze w oknie pomiaru) bez zarezerwowanego miejsca
  TBT  obliczenie ok. 450 ms w jednym zadaniu po pierwszym malowaniu
Wersja po ma te same treść i wygląd: małe zdjęcie z wymiarami i fetchpriority, miejsce na pasek
zarezerwowane w CSS, praca skryptu pocięta na porcje po 8 ms (przy dławieniu procesora 4x to 32 ms, poniżej progu 50 ms długiego zadania).
Użycie: sklep-wydajnosc.py KATALOG"""
import os
import random
import struct
import sys
import zlib

STRONA = """<!doctype html><html lang="pl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Ceramika ręcznie formowana w Bolesławcu: kubki, miski i talerze z dostawą w 48 godzin.">
<link rel="icon" href="data:,"><title>Ceramika Bolesławiec</title>
<style>
:root{--tlo:#faf6f0;--tekst:#2b2118;--akcent:#9c3d1d;--linia:#d9cdbd}
*{box-sizing:border-box}
body{margin:0;font:1rem/1.55 Georgia,serif;background:var(--tlo);color:var(--tekst)}
header{display:flex;justify-content:space-between;align-items:center;padding:1rem clamp(1rem,4vw,3rem);border-bottom:1px solid var(--linia)}
header a{color:var(--akcent);text-decoration:none;font-weight:700}
%(miejsce)s
main{max-width:70rem;margin:0 auto;padding:1.5rem clamp(1rem,4vw,3rem)}
.glowne{display:block;width:100%%;%(proporcje)s;object-fit:cover}
h1{font-size:clamp(1.8rem,5vw,3rem);margin:1.5rem 0 .5rem}
.siatka{display:grid;grid-template-columns:repeat(auto-fit,minmax(11rem,1fr));gap:1rem;margin-top:1.5rem}
.karta{border:1px solid var(--linia);padding:.75rem;background:#fff}
.karta img{display:block;width:100%%;height:auto}
.karta p{margin:.5rem 0 0}
</style>
%(skrypt_glowa)s
</head><body>
%(pasek_stale)s
<header><a href="/">Ceramika Bolesławiec</a><nav><a href="#kubki">Kubki</a></nav></header>
<main>
<img class="glowne" src="%(glowne)s" alt="Zastawa stołowa w kolorze rdzy na drewnianym stole" %(atrybuty_glowne)s>
<h1>Naczynia, które się używa</h1>
<p>Każdy kubek formowany ręcznie i wypalany w 1240 stopniach.</p>
<div class="siatka" id="kubki">
%(karty)s
</div></main>
%(skrypt_koniec)s
</body></html>
"""

SKRYPT_PRZED = """<script>
addEventListener('DOMContentLoaded',function(){requestAnimationFrame(function(){requestAnimationFrame(function(){
var p=document.createElement('div');p.className='pasek';
p.textContent='Darmowa dostawa od 200 zł';document.body.insertBefore(p,document.body.firstChild)})})});
setTimeout(function(){var k=Date.now()+450;while(Date.now()<k){}},1500);
</script>"""

SKRYPT_PO = """<script defer>
(function porcja(licznik){var k=Date.now()+8;while(Date.now()<k){}
if(licznik<20){setTimeout(function(){porcja(licznik+1)},0)}})(0);
</script>"""

CSS_PASEK = ".pasek{background:var(--akcent);color:#fff;padding:3rem 1rem;text-align:center;font:600 .95rem system-ui,sans-serif}"


def zapisz_png(sciezka, szer, wys, szum):
    los = random.Random(szer * wys)
    if szum:
        wiersze = b"".join(b"\x00" + bytes(los.getrandbits(8) for _ in range(szer * 3)) for _ in range(wys))
    else:
        wiersze = b"".join(b"\x00" + bytes((140 + (x * 40) // szer, 60 + (y * 30) // wys, 30) [i % 3] for x in range(szer) for i in range(3)) for y in range(wys))

    def blok(typ, dane):
        return struct.pack(">I", len(dane)) + typ + dane + struct.pack(">I", zlib.crc32(typ + dane) & 0xFFFFFFFF)

    with open(sciezka, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", struct.pack(">IIBBBBB", szer, wys, 8, 2, 0, 0, 0))
                + blok(b"IDAT", zlib.compress(wiersze, 6)) + blok(b"IEND", b""))


def zaloz(katalog, wersja):
    przed = wersja == "przed"
    os.makedirs(katalog, exist_ok=True)
    zapisz_png(os.path.join(katalog, "glowne.png"), 1100 if przed else 1100, 520 if przed else 520, przed)
    karty = []
    for i, nazwa in enumerate(["Kubek 300 ml", "Miska 18 cm", "Talerz 26 cm", "Dzbanek 1 l"]):
        plik = f"karta{i}.png"
        zapisz_png(os.path.join(katalog, plik), 160, 120, False)
        wymiary = "" if przed else ' width="160" height="120" loading="lazy"'
        karty.append(f'<div class="karta"><img src="{plik}" alt="{nazwa}"{wymiary}><p>{nazwa}</p></div>')
    html = STRONA % {
        "miejsce": CSS_PASEK if przed else CSS_PASEK + "\n.rezerwa{min-height:7.5rem}",
        "proporcje": "height:auto" if przed else "aspect-ratio:1100/520;height:auto",
        "skrypt_glowa": SKRYPT_PRZED if przed else "",
        "pasek_stale": "" if przed else '<div class="pasek rezerwa">Darmowa dostawa od 200 zł</div>',
        "glowne": "glowne.png",
        "atrybuty_glowne": "" if przed else 'width="1100" height="520" fetchpriority="high"',
        "karty": "\n".join(karty),
        "skrypt_koniec": "" if przed else SKRYPT_PO,
    }
    with open(os.path.join(katalog, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


def main():
    k = sys.argv[1]
    for w in ("przed", "po"):
        zaloz(os.path.join(k, w), w)
    print(k)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lighthouse` · danaco-id-1034 · plik `scripts/sklep-wydajnosc.py`
