# skill: python-przegladarka
# danaco-id: danaco-id-0201
# program: python-przegladarka
# plik: scripts/markdown_wielu.py
"""Zamienia wiele adresów na Markdown w jednym procesie Crawl4AI (jedna przeglądarka dla wszystkich).
Adresy czyta ze standardowego wejścia, po jednym w wierszu; zapisuje KATALOG/NNN.md i wypisuje
wiersz "status adres plik" w kolejności wejścia (arun_many oddaje wyniki w kolejności ukończenia).
Użycie: python-przegladarka markdown_wielu.py KATALOG < adresy.txt"""
import asyncio
import pathlib
import sys

from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig


async def main(katalog):
    adresy = [w.strip() for w in sys.stdin if w.strip()]
    katalog.mkdir(parents=True, exist_ok=True)
    async with AsyncWebCrawler(config=BrowserConfig(verbose=False)) as crawler:
        wyniki = {w.url: w for w in await crawler.arun_many(adresy, config=CrawlerRunConfig(verbose=False))}
        for nr, adres in enumerate(adresy, 1):
            w = wyniki[adres]
            plik = katalog / f"{nr:03d}.md"
            plik.write_text(str(w.markdown or ""), encoding="utf-8")
            print(w.status_code, w.url[:60], plik)


asyncio.run(main(pathlib.Path(sys.argv[1])))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-przegladarka` · danaco-id-0201 · plik `scripts/markdown_wielu.py`
