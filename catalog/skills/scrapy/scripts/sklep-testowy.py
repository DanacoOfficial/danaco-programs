# skill: scrapy
# danaco-id: danaco-id-0211
# program: scrapy
# plik: scripts/sklep-testowy.py
"""Tworzy w podanym katalogu sklep testowy do prób pająka: 3 strony listy z odnośnikiem
„Następna”, 25 produktów; produkt 13 bez ceny, produktu 7 brak (404), robots.txt blokuje p2.
Użycie: python3 sklep-testowy.py KATALOG"""
import pathlib
import sys

kat = pathlib.Path(sys.argv[1])
(kat / "sklep").mkdir(parents=True, exist_ok=True)
(kat / "robots.txt").write_text("User-agent: *\nDisallow: /sklep/p2.html\n", encoding="utf-8")
for s in range(1, 4):
    nr = range((s - 1) * 10 + 1, min(s * 10, 25) + 1)
    pozycje = "".join(f'<li class="produkt"><a href="p{i}.html">Produkt {i}</a></li>' for i in nr)
    dalej = f'<a class="dalej" href="strona{s + 1}.html">Następna</a>' if s < 3 else ""
    (kat / "sklep" / f"strona{s}.html").write_text(
        f"<html><body><ul>{pozycje}</ul>{dalej}</body></html>", encoding="utf-8")
for i in range(1, 26):
    if i == 7:
        continue
    cena = "" if i == 13 else f'<span class="cena">{i * 7 + 6},49 zł</span>'
    (kat / "sklep" / f"p{i}.html").write_text(
        f'<html><head><meta charset="utf-8"><title>Kubek {i}</title></head><body>'
        f'<h1>Kubek Łódź nr {i}</h1>{cena}<p class="sku">SKU-{i:03d}</p></body></html>', encoding="utf-8")
print(f"sklep testowy: {kat}/sklep/strona1.html")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scrapy` · danaco-id-0211 · plik `scripts/sklep-testowy.py`
