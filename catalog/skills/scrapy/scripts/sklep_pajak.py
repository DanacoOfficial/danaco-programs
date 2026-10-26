# skill: scrapy
# danaco-id: danaco-id-0211
# program: scrapy
# plik: scripts/sklep_pajak.py
"""Pająk listy produktów z paginacją, walidacją w potoku i rozliczeniem każdej strony.
Użycie: scrapy runspider sklep_pajak.py -a start=URL_PIERWSZEJ_STRONY_LISTY -O produkty.jsonl
Na końcu wypisuje wiersz: zapisane=N odrzucone=N robots=N bledy=N."""
import re

import scrapy
from scrapy.exceptions import DropItem


class Walidacja:
    def __init__(self):
        self.widziane = set()

    def process_item(self, item):
        if item["cena"] is None:
            raise DropItem(f"brak ceny: {item['url']}")
        if item["sku"] in self.widziane:
            raise DropItem(f"duplikat {item['sku']}")
        self.widziane.add(item["sku"])
        return item


class SklepSpider(scrapy.Spider):
    name = "sklep"
    custom_settings = {
        "ROBOTSTXT_OBEY": True,
        "USER_AGENT": "DanacoBot/1.0 (+kontakt@przyklad.pl)",
        "AUTOTHROTTLE_ENABLED": True,
        "AUTOTHROTTLE_START_DELAY": 0.1,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 4,
        "DEPTH_LIMIT": 5,
        "CLOSESPIDER_PAGECOUNT": 500,
        "ITEM_PIPELINES": {__name__ + ".Walidacja": 100},
        "FEED_EXPORT_ENCODING": "utf-8",
        "LOG_LEVEL": "WARNING",
    }

    def __init__(self, start=None, **kw):
        super().__init__(**kw)
        self.start_urls = [start]

    def parse(self, response):
        for a in response.css("li.produkt a"):
            yield response.follow(a, self.produkt, errback=self.blad)
        yield from response.follow_all(css="a.dalej", callback=self.parse)

    def produkt(self, response):
        tekst = response.css("span.cena::text").get()
        cena = float(re.sub(r"[^\d,]", "", tekst).replace(",", ".")) if tekst else None
        yield {"url": response.url, "nazwa": response.css("h1::text").get("").strip(),
               "cena": cena, "sku": response.css("p.sku::text").get()}

    def blad(self, failure):
        self.crawler.stats.inc_value("bledy/" + type(failure.value).__name__)

    def closed(self, reason):
        s = self.crawler.stats.get_stats()
        print(f"zapisane={s.get('item_scraped_count', 0)} odrzucone={s.get('item_dropped_count', 0)} "
              f"robots={s.get('robotstxt/forbidden', 0)} "
              f"bledy={s.get('downloader/response_status_count/404', 0)}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scrapy` · danaco-id-0211 · plik `scripts/sklep_pajak.py`
